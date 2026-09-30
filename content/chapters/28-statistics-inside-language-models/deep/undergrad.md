---
tier: undergrad
minutes: 20
sources:
  - title: "Jurafsky and Martin, Speech and Language Processing (3rd ed. draft), chapter 3: N-gram language models"
    url: "https://web.stanford.edu/~jurafsky/slp3/3.pdf"
  - title: "Holtzman, Buys, Du, Forbes, and Choi (2019), The curious case of neural text degeneration"
    url: "https://arxiv.org/abs/1904.09751"
  - title: "Hoffmann and colleagues (2022), Training compute-optimal large language models"
    url: "https://arxiv.org/abs/2203.15556"
  - title: "Besiroglu, Erdil, Barnett, and You (2024), Chinchilla scaling: a replication attempt"
    url: "https://arxiv.org/abs/2404.10102"
  - title: "Guo, Pleiss, Sun, and Weinberger (2017), On calibration of modern neural networks"
    url: "https://arxiv.org/abs/1706.04599"
  - title: "Miller (2024), Adding error bars to evals: a statistical approach to language model evaluations"
    url: "https://arxiv.org/abs/2411.00640"
---

The core tier identified cross-entropy with negative log-likelihood, gave the
formulas for temperature and top-$p$, fitted a scaling law as a straight line,
and compared two models with a paired standard error. This page proves why
cross-entropy is minimised by the true distribution, derives the gradient
that training follows, shows with a simulation why the straight-line scaling
fit is biased, derives the compute-optimal allocation, and treats calibration
and benchmark variance with the care the formulas deserve.

## Cross-entropy, entropy, and KL divergence

Let $p$ be the true next-token distribution in some context and $q$ the
model's. The expected surprise of the model, averaged over tokens drawn from
$p$, is the cross-entropy $H(p, q) = -\sum_w p(w)\log q(w)$. Adding and
subtracting $\sum_w p(w)\log p(w)$ splits it into two parts:

$$H(p, q) = \underbrace{-\sum_w p(w)\log p(w)}_{H(p)} + \underbrace{\sum_w p(w)\log\frac{p(w)}{q(w)}}_{\mathrm{KL}(p\,\Vert\,q)}$$

The first term, the entropy of $p$, does not involve the model. The second,
the Kullback-Leibler divergence, is never negative.

**Gibbs' inequality.** $\mathrm{KL}(p\,\Vert\,q) \ge 0$, with equality only
when $q = p$. *Proof.* The logarithm is concave, so Jensen's inequality gives
$-\mathrm{KL}(p\,\Vert\,q) = \sum_w p(w)\log\{q(w)/p(w)\} \le \log\sum_w p(w)\{q(w)/p(w)\} = \log\sum_{w: p(w)>0} q(w) \le \log 1 = 0$.
Equality in Jensen needs $q/p$ constant on the support of $p$, and then the
constant must be 1. $\square$

Three consequences follow.

- **The population minimiser is the truth.** Averaged over a large corpus,
  training loss estimates $\mathbb{E}[H(p, q_\theta)]$. If some $\theta$ has
  $q_\theta = p$, it minimises the loss. That is why maximum likelihood is
  consistent when the model family contains the truth, given identifiability
  and uniform convergence of the average loss, the conditions in
  [Likelihood](/book/14-likelihood).
- **The loss has a floor.** Even a perfect model pays $H(p)$ per token,
  because language is uncertain. No scaling of models or data pushes the
  loss below the entropy of text, and the scaling-law section returns to
  this.
- **Under misspecification, training finds the closest model in one
  direction.** When no $\theta$ gives $q_\theta = p$, minimising cross-entropy
  minimises $\mathrm{KL}(p\,\Vert\,q_\theta)$. This divergence is infinite if
  $q_\theta(w) = 0$ anywhere that $p(w) > 0$. So the fitted model spreads
  probability over everything the data contains, at the cost of also putting
  probability on things the data does not contain. That is one statistical
  reason models trained this way sometimes generate implausible text.

For a model with free probabilities per context, as in a counting model, the
maximum likelihood estimate follows from maximising $\sum_w n_w\log q_w$
subject to $\sum_w q_w = 1$. With a Lagrange multiplier $\lambda$, the
stationarity condition is $n_w/q_w = \lambda$, so $q_w \propto n_w$ and
$\hat q_w = n_w/n$. A zero count gives $\hat q_w = 0$ and an infinite loss on
any test text containing $w$. The Bayesian repair from
[The Bayesian account](/book/17-the-bayesian-account) puts a Dirichlet prior
with parameter $a$ on the probabilities. The posterior mean is
$(n_w + a)/(n + Va)$ for a vocabulary of size $V$, and $a = 1$ is add-one
smoothing.

Losses are quoted in nats when they use natural logarithms and in bits when
they use base 2. One nat is $1/\ln 2 = 1.443$ bits. A loss in bits per
character or per byte removes the dependence on the tokeniser, which is why
comparisons across tokenisers use it.

## The gradient of the softmax loss, and what temperature does to entropy

The model produces logits $z \in \mathbb{R}^V$ and probabilities
$q_w = e^{z_w}/\sum_v e^{z_v}$. The loss on an observed token $y$ is
$\ell(z) = -z_y + \log\sum_v e^{z_v}$. Differentiating,

$$\frac{\partial\ell}{\partial z_w} = \frac{e^{z_w}}{\sum_v e^{z_v}} - \mathbf 1\{w = y\} = q_w - \mathbf 1\{w = y\}$$

The gradient is predicted probability minus observed indicator. With two
classes and $\eta = z_1 - z_2$, $q_1 = 1/(1 + e^{-\eta})$ and the gradient is
$q_1 - y$, the score of logistic regression from
[Generalised linear models](/book/23-generalised-linear-models). Setting the
summed gradient to zero says that, if the output layer has a bias for each
token, the average predicted probability of each token over the data equals
its observed frequency. That is the
moment-matching property of every canonical generalised linear model. A
language model is a multinomial logistic regression whose features are
computed by a network.

Temperature has a clean effect on the entropy of the sampled distribution.
Write $\lambda = 1/\tau$ and $q^{(\lambda)}_w = e^{\lambda z_w}/Z(\lambda)$. Then the
entropy is $H(\lambda) = \log Z(\lambda) - \lambda\,\mathbb{E}_{q}[z]$. The two
derivatives needed are $\frac{d}{d\lambda}\log Z = \mathbb{E}_q[z]$ and
$\frac{d}{d\lambda}\mathbb{E}_q[z] = \operatorname{Var}_q(z)$. So

$$\frac{dH}{d\lambda} = -\lambda\operatorname{Var}_q(z), \qquad \frac{dH}{d\tau} = \frac{\operatorname{Var}_q(z)}{\tau^3} \ge 0$$

Entropy rises strictly with temperature unless all logits are equal. For
logits $(2, 1, 0, -1)$, the entropy is 0.455 nats at $\tau = 0.5$, 0.948 at
$\tau = 1$, and 1.245 at $\tau = 2$, rising towards $\log 4 = 1.386$. As
$\tau \to 0$, the distribution concentrates on the largest logit, if it is
unique.

Top-$p$ sampling truncates instead of reshaping. With probabilities
$(0.45, 0.25, 0.15, 0.10, 0.05)$ and $p = 0.8$, the smallest set reaching 0.8
is the first three words, with mass 0.85. Renormalising gives
$(0.529, 0.294, 0.176)$, and the two rarest words can never be drawn.
Holtzman and coauthors introduced it because sampling from the full
distribution, at any temperature, occasionally draws from the long tail of
unlikely tokens, and over a long generation those rare draws accumulate into
incoherent text.

## Fitting a scaling law, and the floor the straight line ignores

The core tier fitted $L(N) = (N_c/N)^\alpha$ as a line on log-log axes. The
entropy floor from the first section says that form cannot be right for
large $N$: the loss cannot fall below $H(p)$. Hoffmann and coauthors used a
form with an explicit floor,

$$L(N, D) = E + \frac{A}{N^\alpha} + \frac{B}{D^\beta}$$

where $N$ is parameters, $D$ is training tokens, and $E$ estimates the
irreducible loss. Here $\alpha$ and $\beta$ are the paper's fitted exponents,
not the error rates of the hypothesis-testing chapters. The following simulation shows what fitting a straight line
does when the truth has a floor. It generates six model sizes from
$L = 1.7 + 400N^{-0.34}$ with 0.5% noise, fits the naive line, then fits
again with the floor subtracted.

```python
import numpy as np

rng = np.random.default_rng(28)
E, A, alpha = 1.7, 400.0, 0.34
N = np.logspace(7, 9, 6)                      # six model sizes
loss = (E + A * N**-alpha) * np.exp(rng.normal(0, 0.005, N.size))

slope, icpt = np.polyfit(np.log(N), np.log(loss), 1)
print(round(-slope, 3))                       # exponent, floor ignored

X = np.column_stack([np.ones(N.size), np.log(N)])
y = np.log(loss - E)                          # floor known
b = np.linalg.lstsq(X, y, rcond=None)[0]
resid = y - X @ b
se = np.sqrt(resid @ resid / (N.size - 2) * np.linalg.inv(X.T @ X)[1, 1])
print(round(-b[1], 3), round(se, 3))

N_big = 1e11                                  # 100 times the largest fit
print(round(np.exp(icpt) * N_big**slope, 3), round(E + A * N_big**-alpha, 3))
```

The output shows three problems.

- **The naive exponent is 0.106**, less than a third of the true 0.34. The
  log of $E + AN^{-\alpha}$ is not linear in $\log N$, and the line averages
  its curvature into a shallow slope.
- **With the floor known, the exponent is 0.334** with a standard error of
  0.003, close to the truth. In practice $E$ is estimated too, so the model is
  nonlinear in its parameters. Its standard errors come from the curvature of
  the least-squares objective, and they are much wider than this.
- **The naive line extrapolated to $N = 10^{11}$ predicts a loss of 1.222**,
  below the floor of 1.7 and far from the true 1.773. Extrapolation is where a
  scaling law earns its keep, and where the wrong functional form fails.

Given a fitted law, the compute-optimal split follows from calculus. Training
compute is approximately $C = 6ND$. Substitute $D = C/(6N)$ and minimise
$f(N) = AN^{-\alpha} + B(6N/C)^\beta$ over $N$. Setting
$f'(N) = -\alpha AN^{-\alpha-1} + \beta B\,6^\beta C^{-\beta}N^{\beta-1} = 0$
gives

$$N_{\text{opt}} = \Big(\frac{\alpha A}{\beta B}\Big)^{1/(\alpha+\beta)}\Big(\frac{C}{6}\Big)^{\beta/(\alpha+\beta)}, \qquad D_{\text{opt}} \propto \Big(\frac C6\Big)^{\alpha/(\alpha+\beta)}$$

With Hoffmann and coauthors' published values $\alpha = 0.34$ and
$\beta = 0.28$, the exponent on compute is $0.28/0.62 = 0.45$ for parameters
and 0.55 for tokens. Both grow at similar rates. The earlier Kaplan fit had
put far more of the growth into parameters. The exponents are ratios of
estimated quantities, so their uncertainty compounds. Besiroglu and
coauthors, refitting data reconstructed from Hoffmann and coauthors' plots,
found the reported parametric estimates inconsistent with the paper's other
two methods. They also found the reported confidence intervals implausibly
narrow for the number of training runs involved.

## Measuring calibration properly

The expected calibration error bins $n$ predictions into bins $B_1, \dots, B_M$
by stated confidence and computes

$$\mathrm{ECE} = \sum_{m=1}^M\frac{|B_m|}{n}\,\big|\operatorname{acc}(B_m) - \operatorname{conf}(B_m)\big|$$

It has two statistical weaknesses. It depends on the bins. It is also biased
upwards, because each bin's accuracy is a noisy proportion and the absolute
value turns noise into a positive gap. For the school tier's example, 300
answers in bins of 50, 100, and 150 at confidences 0.6, 0.8, and 0.95, a
perfectly calibrated model has an expected ECE of 0.027 by simulation. The
observed 0.105 is well above that, but a reported ECE of 0.03 on 300
predictions would say nothing.

A scoring rule avoids binning. It scores each prediction $q$ against the
outcome $Y \in \{0, 1\}$. A scoring rule is **proper** if a forecaster whose
true belief is $p$ minimises the expected score by reporting $q = p$.

- **The Brier score $(q - Y)^2$ is proper.** Its expectation is
  $p(1-q)^2 + (1-p)q^2 = (q-p)^2 + p(1-p)$, minimised at $q = p$. The
  constant $p(1-p)$ is the part no forecaster can remove.
- **The log score $-Y\log q - (1-Y)\log(1-q)$ is proper**, by Gibbs'
  inequality. It is the cross-entropy that trains the model.
- **The absolute error $|q - Y|$ is not proper.** Its expectation is
  $p(1-q) + (1-p)q = p + q(1-2p)$, linear in $q$. If $p > 1/2$, it is
  minimised at $q = 1$. A model scored this way learns to overstate its
  confidence.

The practical repair for a miscalibrated classifier is temperature scaling.
Guo and coauthors fit a single temperature $\tau$ on held-out data by
maximising the likelihood of the labels under $\operatorname{softmax}(z/\tau)$.
It is one-parameter maximum likelihood. Because dividing the logits by $\tau$
never changes their order, accuracy is unchanged and only the confidences
move.

## Benchmark variance: pairing, clustering, and repeated sampling

Let $A_i, B_i \in \{0, 1\}$ record whether each model answered question $i$
correctly, and $D_i = B_i - A_i$. Then

$$\operatorname{Var}(\bar D) = \frac{\operatorname{Var}(A_i) + \operatorname{Var}(B_i) - 2\operatorname{Cov}(A_i, B_i)}{n}$$

The unpaired calculation drops the covariance. In the school tier's table,
$p_A = 0.60$, $p_B = 0.65$, and $P(A_i = B_i = 1) = 112/200 = 0.56$. So
$\operatorname{Cov}(A_i, B_i) = 0.56 - 0.60 \times 0.65 = 0.17$, a
correlation of 0.73, and
$\operatorname{Var}(D_i) = 0.24 + 0.2275 - 0.34 = 0.1275$. That matches the
school tier's direct calculation. Only the 26 discordant questions carry
information. The statistic $(c - b)^2/(b + c) = 10^2/26 = 3.85$, with
$b = 8$ and $c = 18$ the discordant counts, is McNemar's test from
[Counts and categories](/book/20-counts-and-categories). Its square root,
1.96, is the paired $z$-statistic up to a small difference in the variance
estimate.

**Clustering.** Benchmarks often ask several questions about one passage. If
questions come in clusters of size $m$ with intra-cluster correlation $\rho$,
the variance of the mean is inflated by the design effect $1 + (m-1)\rho$.
With five questions per passage and $\rho = 0.3$, the factor is 2.2, and the
naive standard error is too small by $\sqrt{2.2} = 1.48$. This is the same
formula survey statisticians use for cluster samples, and it is Miller's main
correction.

**Repeated sampling.** When a model is sampled $K$ times per question at
positive temperature, let $p_i$ be its probability of solving question $i$.
The law of total variance gives

$$\operatorname{Var}(\hat p) = \frac1n\Big[\operatorname{Var}(p_i) + \frac{\mathbb{E}[p_i(1-p_i)]}{K}\Big]$$

The first term comes from which questions were chosen and does not shrink
with $K$. The second comes from sampling noise within a question. With
$n = 500$, $\operatorname{Var}(p_i) = 0.15$, and $\mathbb{E}[p_i(1-p_i)] = 0.08$,
the standard error is 0.0214 at $K = 1$, 0.0178 at $K = 10$, and 0.0173 as
$K \to \infty$. Beyond about ten samples, more sampling buys almost nothing.
Only more questions can shrink the first term.

## Connections across the book

Nearly every chapter has a role in a language model's life. The following
list names the ones this chapter leans on most:

- [Likelihood](/book/14-likelihood): training is maximum likelihood, and
  Gibbs' inequality is the reason the maximum sits at the truth.
- [Sufficiency and data reduction](/book/15-sufficiency-and-data-reduction):
  for a counting model, the table of counts is sufficient for the
  probabilities.
- [Confidence intervals](/book/16-confidence-intervals): calibration asks of a
  model's confidence what coverage asks of an interval.
- [Many tests at once](/book/21-many-tests-at-once): a leaderboard that
  reports the best of many tried variants has the selection problem that
  chapter treats.
- [Resampling and rank methods](/book/24-resampling-and-rank-methods):
  bootstrapping over questions, or over passages for clustered benchmarks, is
  the nonparametric route to the standard errors in the last section.
- [Data in time](/book/27-data-in-time): the product of next-token
  conditionals is an autoregressive model, and the exposure-bias problem is
  the forecasting chapter's warning that errors compound over the horizon.

## Further reading

- [Jurafsky and Martin, chapter 3](https://web.stanford.edu/~jurafsky/slp3/3.pdf)
  derives maximum likelihood for counting models, perplexity, and smoothing,
  including the connection between perplexity and cross-entropy.
- [Holtzman and coauthors (2019)](https://arxiv.org/abs/1904.09751) analyse
  why sampling from the full distribution degrades long texts and introduce
  top-$p$ sampling.
- [Hoffmann and coauthors (2022)](https://arxiv.org/abs/2203.15556) fit the
  scaling law with an irreducible term by three methods and derive the
  compute-optimal allocation.
- [Besiroglu and coauthors (2024)](https://arxiv.org/abs/2404.10102) refit
  one of those methods and show how sensitive the published exponents and
  intervals are to the fitting procedure.
- [Guo and coauthors (2017)](https://arxiv.org/abs/1706.04599) document
  miscalibration in deep classifiers and introduce temperature scaling.
- [Miller (2024)](https://arxiv.org/abs/2411.00640) sets out clustered,
  paired, and resampled standard errors for language model evaluations.
