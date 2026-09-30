---
tier: research
minutes: 28
sources:
  - title: "Vershynin, High-Dimensional Probability, chapters 2 and 5"
    url: "https://www.math.uci.edu/~rvershyn/papers/HDP-book/HDP-book.pdf"
  - title: "Devroye, Lerasle, Lugosi, and Oliveira (2016), Sub-Gaussian mean estimators"
    url: "https://arxiv.org/abs/1509.05845"
  - title: "Lee and Valiant (2021), Optimal Sub-Gaussian Mean Estimation in R"
    url: "https://arxiv.org/abs/2011.08384"
  - title: "Bandeira, Boedihardjo, and van Handel (2023), Matrix Concentration Inequalities and Free Probability"
    url: "https://arxiv.org/abs/2108.06312"
  - title: "Greensmith, Bartlett, and Baxter (2004), Variance Reduction Techniques for Gradient Estimates in Reinforcement Learning"
    url: "https://jmlr.org/papers/v5/greensmith04a.html"
  - title: "Ahmadian and colleagues (2024), Back to Basics: Revisiting REINFORCE Style Optimization for Learning from Human Feedback in LLMs"
    url: "https://arxiv.org/abs/2402.14740"
  - title: "Liu and colleagues (2025), Understanding R1-Zero-Like Training: A Critical Perspective"
    url: "https://arxiv.org/abs/2503.20783"
  - title: "Davis and Recht (2025), What is the objective of reasoning with reinforcement learning?"
    url: "https://arxiv.org/abs/2510.13651"
  - title: "Kool, van Hoof, and Welling (2019), Buy 4 REINFORCE Samples, Get a Baseline for Free!"
    url: "https://mlanthology.org/iclrw/2019/kool2019iclrw-buy/"
  - title: "McCandlish, Kaplan, Amodei, and the OpenAI Dota team (2018), An Empirical Model of Large-Batch Training"
    url: "https://arxiv.org/abs/1812.06162"
---

## The Cramér-Chernoff method and the sub-Gaussian calculus

The core tier named sub-Gaussian tails and Bernstein's inequality. This
section derives them, because the derivation is the technique: nearly every
concentration inequality in the literature is the same three moves.

**Move 1: exponentiate and apply Markov.** For a random variable $X$ with
mean $\mu$, let $\psi(\lambda) = \log \mathbb{E}[e^{\lambda(X - \mu)}]$,
the centred cumulant generating function. For every $\lambda > 0$,

$$P(X - \mu \ge t) \le e^{-\lambda t + \psi(\lambda)}, \qquad \text{so} \qquad P(X - \mu \ge t) \le \exp\bigl(-\psi^*(t)\bigr)$$

where $\psi^*(t) = \sup_{\lambda > 0}(\lambda t - \psi(\lambda))$ is the
Legendre transform.

**Move 2: bound $\psi$ by a quadratic.** Call $X$ sub-Gaussian with
variance proxy $\sigma^2$ if $\psi(\lambda) \le \lambda^2\sigma^2/2$ for all
real $\lambda$. Then $\psi^*(t) \ge t^2/(2\sigma^2)$ and
$P(X - \mu \ge t) \le e^{-t^2/(2\sigma^2)}$.

**Move 3: use additivity over independent sums.** For independent $X_i$,
$\psi_{\sum X_i} = \sum_i \psi_{X_i}$, so variance proxies add. A sum of
$n$ independent $\sigma^2$-sub-Gaussian variables is
$n\sigma^2$-sub-Gaussian, and its mean deviates by $t$ with probability at
most $e^{-nt^2/(2\sigma^2)}$.

**Hoeffding's lemma, the worked instance.** A variable with values in
$[a, b]$ is sub-Gaussian with $\sigma^2 = (b - a)^2/4$. The proof is a
Taylor expansion with an interpretable second derivative. By definition
$\psi(0) = 0$ and $\psi'(0) = 0$. Differentiating twice,
$\psi''(\lambda)$ is the variance of $X$ under the tilted law
$dQ_\lambda \propto e^{\lambda X}\,dP$. That law still lives on $[a, b]$,
and any law on $[a, b]$ has variance at most
$\mathbb{E}_Q[(X - (a + b)/2)^2] \le (b - a)^2/4$. Taylor's theorem with a
second-order remainder gives $\psi(\lambda) \le \lambda^2(b - a)^2/8$.
Combined with Moves 1 to 3, this is Hoeffding's inequality,
$P(\bar X_n - \mu \ge t) \le \exp(-2nt^2/(b - a)^2)$.

**Where sub-Gaussian bounds waste information.** Hoeffding uses the range
and ignores the variance. For rare events this is ruinous. Take $n =
10{,}000$ independent Bernoulli($0.01$) variables, so the sum $S$ has mean
100 and variance 99, and bound $P(S \ge 150)$. Hoeffding gives
$\exp(-2 \cdot 50^2/10{,}000) = e^{-0.5} \approx 0.61$. The exact
probability is about $1.7 \times 10^{-6}$.

**Sub-exponential tails and Bernstein.** The repair keeps the variance.
If $|X_i - \mu| \le b$ and $\operatorname{Var}(X_i) = \sigma^2$, expanding
$e^{\lambda(X - \mu)}$ and bounding the $k$th term by $\sigma^2 b^{k-2}$
gives $\psi(\lambda) \le \lambda^2\sigma^2/(2(1 - b\lambda/3))$ for
$0 < \lambda < 3/b$. That quadratic-then-linear shape defines a
sub-exponential variable, and optimising over $\lambda$ gives Bernstein's
inequality:

$$P\bigl(S_n - n\mu \ge t\bigr) \le \exp\!\left(-\frac{t^2}{2(n\sigma^2 + bt/3)}\right)$$

For small $t$ the bound behaves like a Gaussian with the true variance
$n\sigma^2$. For large $t$ it decays like $e^{-3t/(2b)}$, the exponential
regime. In the Bernoulli example, $n\sigma^2 = 99$, $b = 1$, and $t = 50$
give $\exp(-2500/231.3) \approx 2.0 \times 10^{-5}$, within a factor of
about 12 of the truth. The exact Chernoff bound for the binomial, the
undergraduate tier's Kullback-Leibler exponent, gives about
$1.8 \times 10^{-5}$. The variance-sensitive bound captures nearly all of
what the full moment generating function knows. Maurer and Pontil's
[empirical Bernstein bounds](https://arxiv.org/abs/0907.3740) replace
$\sigma^2$ by the sample variance, at a small cost, which is what a
practitioner who does not know $\sigma^2$ can use.

## Median-of-means, proved, and what it costs

The core tier said median-of-means recovers a sub-Gaussian guarantee from
a finite variance. The proof combines the two inequalities this chapter
has met, Chebyshev for each block and Hoeffding across blocks, and it is
worth knowing by heart.

**Theorem.** Let $X_1, \dots, X_n$ be independent with mean $\mu$ and
variance $\sigma^2$. Split them into $k$ blocks of $m = n/k$, let
$\bar Y_j$ be the block means, and let $\hat\mu$ be their median. Then

$$P\left(|\hat\mu - \mu| > 2\sigma\sqrt{k/n}\right) \le e^{-k/8}$$

*Proof.* By Chebyshev, each block mean satisfies
$P(|\bar Y_j - \mu| > 2\sigma/\sqrt{m}) \le (\sigma^2/m)/(4\sigma^2/m) =
1/4$. If the median is more than $2\sigma/\sqrt{m}$ from $\mu$, then at
least $k/2$ block means are. The number of failing blocks $B$ is a sum of
$k$ independent indicators, each with mean at most $1/4$. Hoeffding
gives $P(B \ge k/2) \le \exp(-2k(1/2 - 1/4)^2) = e^{-k/8}$. Finally,
$2\sigma/\sqrt{m} = 2\sigma\sqrt{k/n}$. $\square$

Choosing $k = \lceil 8\log(1/\delta)\rceil$ gives, with probability at
least $1 - \delta$,

$$|\hat\mu - \mu| \le \sigma\sqrt{\frac{32\log(1/\delta)}{n}}$$

up to rounding of $k$. Compare the sample mean. Chebyshev gives only
$\sigma/\sqrt{n\delta}$, and Catoni shows that for some finite-variance
laws the sample mean really does deviate at that polynomial rate. A
Gaussian sample mean achieves $\sigma\sqrt{2\log(1/\delta)/n}$
asymptotically. So median-of-means matches the Gaussian rate in its
dependence on $\delta$, with a constant $\sqrt{32}$ in place of
$\sqrt{2}$. No estimator can beat the Gaussian rate over all
finite-variance laws, since the Gaussian is one of them. Devroye, Lerasle,
Lugosi, and Oliveira prove sharper impossibility results. Among them, over
all finite-variance laws, no single estimator attains the sub-Gaussian
bound across a wide range of confidence levels at once, while a known
bound on the kurtosis makes such an estimator possible. Lee and Valiant close the constant gap in one dimension, reaching
$\sigma\sqrt{2\log(1/\delta)/n}$ up to a factor $1 + o(1)$.

**What it costs in practice.** The following simulation compares the two
estimators on Student-$t$ data with 2.5 degrees of freedom, whose variance
is finite but whose tails are heavy:

```python
import numpy as np

rng = np.random.default_rng(seed=0)
n, k, reps = 1200, 24, 20_000            # k blocks of m = n / k = 50
x = rng.standard_t(df=2.5, size=(reps, n))   # mean 0, variance 5, heavy tails

sample_mean = x.mean(axis=1)
block_means = x.reshape(reps, k, n // k).mean(axis=2)
median_of_means = np.median(block_means, axis=1)

for level in [0.9, 0.99, 0.999]:
    print(level,
          round(np.quantile(np.abs(sample_mean), level), 3),
          round(np.quantile(np.abs(median_of_means), level), 3))
```

At the 90th percentile of absolute error, the sample mean is slightly
better, 0.101 against 0.107. At the 99th they tie at about 0.167. At the
99.9th, the sample mean's error is 0.307 and median-of-means' is 0.209.
Median-of-means trades a little efficiency in typical cases for much
better control of rare ones, which is the trade the theory describes.

## Matrix concentration: what changes and what the dimension factor means

Tropp's matrix Bernstein inequality, cited in the core tier, reads as
follows for independent, mean-zero, symmetric $d \times d$ random matrices
$A_k$ with $\|A_k\| \le L$ and variance parameter
$v = \|\sum_k \mathbb{E}[A_k^2]\|$:

$$P\left(\Bigl\|\sum_k A_k\Bigr\| \ge t\right) \le 2d\,\exp\!\left(-\frac{t^2/2}{v + Lt/3}\right)$$

The scalar proof breaks at Move 3. For matrices,
$e^{A + B} \ne e^A e^B$ unless $A$ and $B$ commute, so the matrix moment
generating function $\mathbb{E}\operatorname{tr} e^{\lambda \sum A_k}$ does
not factor. Ahlswede and Winter used the Golden-Thompson inequality,
$\operatorname{tr} e^{A + B} \le \operatorname{tr}(e^A e^B)$, which peels
off one summand at a time with a loss. Tropp used Lieb's concavity
theorem, which shows $A \mapsto \operatorname{tr}\exp(H + \log A)$ is
concave, to peel them off without that loss. The factor $d$ enters
because the trace of a positive matrix bounds its largest eigenvalue only
up to a factor of the dimension.

**The dimension factor is sometimes necessary.** Let $g_1, \dots, g_d$ be
independent standard normal and let $E_{kk}$ have a single 1 in diagonal
position $k$. The Gaussian series $\sum_k g_k E_{kk}$ is a diagonal matrix
of independent normals, with $v = \|\sum_k E_{kk}^2\| = \|I\| = 1$. Its
norm is $\max_k |g_k|$, which grows like $\sqrt{2\log d}$. Tropp's
expectation bound for Gaussian series, $\mathbb{E}\|\sum_k g_k E_{kk}\| \le
\sqrt{2v\log(2d)}$, is sharp here to leading order.

**The dimension factor is sometimes wasteful.** For a symmetric $d \times
d$ matrix with independent standard normal entries on and above the
diagonal, $v = d$, and the bound gives $\sqrt{2d\log(2d)}$. The true
norm is about $2\sqrt{d}$, with no logarithm. In both examples the bound
is $\sqrt{2v\log(2d)}$. It is sharp in the first and off by a factor of
order $\sqrt{\log d}$ in the second, so $v$ alone cannot decide whether
the logarithm is needed. Bandeira, Boedihardjo, and van Handel identify
the missing quantity. Comparing the random matrix with a free-probability
model removes the logarithm whenever the matrix is far from commutative,
in a sense their paper makes precise.

## Gradient noise and baselines, worked

The core tier connected this chapter to the gradient noise scale and to
group-relative baselines. Both connections can be derived in a few lines,
and the derivations sharpen the open questions.

**The noise scale from a quadratic model.** Let $G$ be the true gradient
of the loss $L$ at the current parameters, $H$ its Hessian, and $\Sigma$
the covariance of a single-example gradient. A minibatch of size $B$ gives
an unbiased estimate $g$ with covariance $\Sigma/B$. A step of size
$\varepsilon$ changes the loss, to second order and in expectation, by

$$\mathbb{E}\bigl[L(\theta - \varepsilon g)\bigr] - L(\theta) \approx -\varepsilon\|G\|^2 + \frac{\varepsilon^2}{2}\left(G^\top H G + \frac{\operatorname{tr}(H\Sigma)}{B}\right)$$

using $\mathbb{E}[g^\top H g] = G^\top H G + \operatorname{tr}(H\Sigma)/B$,
the matrix form of $\mathbb{E}[X^2] = \mu^2 + \sigma^2$. Minimising over
$\varepsilon$ gives

$$\varepsilon_{\text{opt}}(B) = \frac{\varepsilon_{\max}}{1 + \mathcal{B}_{\text{noise}}/B}, \qquad \mathcal{B}_{\text{noise}} = \frac{\operatorname{tr}(H\Sigma)}{G^\top H G}, \qquad \varepsilon_{\max} = \frac{\|G\|^2}{G^\top H G}$$

and the best achievable improvement is $\Delta L_{\max}/(1 +
\mathcal{B}_{\text{noise}}/B)$. With steps $S \propto 1 +
\mathcal{B}_{\text{noise}}/B$ and examples $E = SB \propto B +
\mathcal{B}_{\text{noise}}$, one finds
$(S/S_{\min} - 1)(E/E_{\min} - 1) = 1$. That is the steps-against-examples
trade-off McCandlish and colleagues report in
[An empirical model of large-batch training](https://arxiv.org/abs/1812.06162)
(2018). Every quantity in it is a
second moment. If the per-example gradient law has infinite variance, as
the tail-index analysis in the core tier suggests it sometimes may, then
$\operatorname{tr}(H\Sigma)$ is infinite and the derivation has no
content. That is the precise sense in which the two papers are in tension.

**Control variates and the optimal baseline.** For an estimator $g$ and a
control variate $h$ with known mean, $g - c(h - \mathbb{E}h)$ is unbiased
for every $c$, with variance minimised at $c^\star =
\operatorname{Cov}(g, h)/\operatorname{Var}(h)$ and reduced by the factor
$1 - \rho^2$, where $\rho$ is the correlation. In a policy gradient, the
score $\nabla\log\pi$ has mean zero, so a baseline $b$ that does not depend
on the sampled action leaves $\mathbb{E}[(R - b)\nabla\log\pi]$ unchanged.
The variance-minimising constant baseline is
$b^\star = \mathbb{E}[R\,\|\nabla\log\pi\|^2]/\mathbb{E}[\|\nabla\log\pi\|^2]$,
a score-weighted mean reward, as Greensmith, Bartlett, and Baxter
derive. The previous chapter's research-tier deep dive computes the same
quantity for a Gaussian example.

**Group baselines, exactly.** Sample $k$ responses to one prompt with
rewards $R_1, \dots, R_k$. The leave-one-out baseline
$\bar R_{-i} = \frac{1}{k-1}\sum_{j \ne i} R_j$ is independent of response
$i$, so the estimator $\frac1k\sum_i (R_i - \bar R_{-i})\nabla\log\pi_i$
is unbiased. That is the RLOO estimator of Kool, van Hoof, and Welling's
[Buy 4 REINFORCE samples, get a baseline for free!](https://mlanthology.org/iclrw/2019/kool2019iclrw-buy/)
(2019), revisited for language models by Ahmadian and colleagues. Kool
and colleagues also observe that centring at the full group mean $\bar R$
is only a rescaling, because

$$R_i - \bar R = \frac{k - 1}{k}\bigl(R_i - \bar R_{-i}\bigr)$$

So for an on-policy, unclipped update, mean-centring introduces no bias
beyond the factor $(k - 1)/k$. The coupling between the baseline and the
sampled group that the core tier discusses starts to matter once GRPO's
other ingredients enter: division by the group standard deviation,
reuse of samples off-policy with clipping, and per-token length
normalisation.

The first of these can be computed exactly for binary rewards, and Davis
and Recht, in
[What is the objective of reasoning with reinforcement learning?](https://arxiv.org/abs/2510.13651)
(2025), do so. Let $p$ be the prompt's success probability. Since
$\mathbb{E}[\nabla\log\pi \mid R = 1] = \nabla p/p$ and
$\mathbb{E}[\nabla\log\pi \mid R = 0] = -\nabla p/(1 - p)$, the expected
GRPO direction for the prompt is $c_k(p)\,\nabla p$ for a scalar weight
$c_k(p)$. This ignores clipping, the KL term, the small constant usually
added to the denominator, and length normalisation. Using the population
standard deviation, and giving zero advantage to groups whose rewards are
all equal, enumeration over the number $j$ of successes among the other
$k - 1$ responses gives

$$c_k(p) = \sum_{j=0}^{k-1}\binom{k-1}{j}p^j(1 - p)^{k-1-j}\left(\sqrt{\frac{k-1-j}{j+1}} + \sqrt{\frac{j}{k-j}}\right)$$

As $k \to \infty$, $\bar R \to p$ and $s \to \sqrt{p(1 - p)}$, so

$$c_\infty(p) = \frac{1}{\sqrt{p(1 - p)}}, \qquad c_\infty(p)\,\nabla p = 2\,\nabla \arcsin\sqrt{p}$$

In the large-group limit, as Davis and Recht show, GRPO ascends the
arcsine of the square root of the success rate, the classical
variance-stabilising transform for a binomial proportion, rather than
the success rate itself. At finite $k$ the weight is a different
function. The formula gives $c_2(p) = 1$ for every $p$,
$c_4(0.5) \approx 1.62$ against $c_\infty(0.5) = 2$, and
$c_4(0.1) \approx 1.69$ against $c_\infty(0.1) \approx 3.33$, all
confirmed by simulation. At the edges, $c_k(p) \to \sqrt{k - 1}$ as
$p \to 0$ or $p \to 1$. So the large weight on prompts the model almost
always or almost never solves is bounded by $\sqrt{k - 1}$ at any finite
group size, and becomes unbounded only as $k \to \infty$. Using the
sample standard deviation with divisor $k - 1$, as some libraries do,
multiplies $c_k$ by $\sqrt{(k - 1)/k}$, giving $c_2 \equiv 0.707$ and
$c_4(0.5) \approx 1.40$. The implied objective depends on the group size
and on this convention. Liu and colleagues'
[Dr. GRPO](https://arxiv.org/abs/2503.20783) identifies the
standard-deviation reweighting, together with the response-length
normalisation, as biases and removes both.

## A map of the literature

Four lines of work meet in this chapter's research questions. Each has a
recognisable question and a recognisable proof style.

**Scalar concentration.** Hoeffding (1963) and Bernstein give the
bounded-variable inequalities. Boucheron, Lugosi, and Massart's monograph
and Vershynin's book systematise the Cramér-Chernoff method, the entropy
method, and Orlicz-norm characterisations of sub-Gaussian and
sub-exponential tails. Results are upper bounds with explicit constants,
and the craft is in the choice of which moment information to keep.

**Heavy-tailed mean estimation.** Median-of-means appears in complexity
theory and streaming algorithms before statistics took it up.
[Catoni](https://arxiv.org/abs/1009.2048) (2012) gave a
soft-truncation M-estimator with near-optimal constants and showed the
sample mean's deviations can be polynomial. Devroye, Lerasle, Lugosi, and
Oliveira characterised what is achievable. For vectors,
[Lugosi and Mendelson](https://arxiv.org/abs/1702.00482) (2019) obtained
the optimal rate, $\sqrt{\operatorname{tr}\Sigma/n} +
\sqrt{\|\Sigma\|\log(1/\delta)/n}$ up to constants, with a
median-of-means tournament, and [Hopkins](https://arxiv.org/abs/1809.07425)
made it computable in polynomial time. Without a finite variance,
[Bubeck, Cesa-Bianchi, and Lugosi](https://arxiv.org/abs/1209.1727) show
that a finite moment of order $1 + \alpha$ gives the rate
$n^{-\alpha/(1+\alpha)}$, and use it for bandits. Results pair an
estimator with a matching minimax lower bound.

**Matrix concentration.** Ahlswede and Winter (2002) and Tropp's
[monograph](https://arxiv.org/abs/1501.01571) give the dimensional
inequalities. Bandeira, Boedihardjo, and van Handel remove the dimension
factor under non-commutativity. Van Werde and Sanders, cited in the core
tier, handle Markov dependence. Results are sharp norm bounds, judged by
examples like the two in the preceding section.

**Stochastic gradients.** Greensmith, Bartlett, and Baxter treat
baselines as control variates. Mohamed and colleagues' survey, cited in
the previous chapter's research tier, covers gradient estimators
generally. McCandlish and colleagues give the noise scale. Simsekli and
colleagues and [Zhang and colleagues](https://arxiv.org/abs/1912.03194)
argue that heavy-tailed gradient noise explains when gradient clipping
and adaptive methods help. Kool and colleagues introduce the
leave-one-out baseline. Ahmadian and colleagues and Liu and colleagues
return to baselines for language model reinforcement learning, and Davis
and Recht identify the objectives these updates ascend. Results
here mix exact variance identities with large-scale experiments.

## Open problems at a finer grain

The core tier listed four open questions. Each can be sharpened into a
statement a thesis could attack.

**Constants and computation for vector mean estimation.** Lee and Valiant
settle the one-dimensional constant. In $\mathbb{R}^d$, the optimal rate is
known up to constants and computable in polynomial time. An estimator that
achieves the Gaussian constant in high dimension, runs in near-linear
time, and needs no knowledge of $\Sigma$ is not known, as far as the
literature surveyed here shows.

**When is the logarithm in matrix concentration needed?** The two
examples in the matrix section bracket the answer. The free-probability
comparison gives a sufficient condition for removing the logarithm.
Extending such sharp bounds from Gaussian series to bounded, heavy-tailed,
and Markov-dependent summands, the settings statistics and reinforcement
learning produce, is open in general.

**A noise scale for infinite-variance gradients.** The quadratic model
above needs $\operatorname{tr}(H\Sigma) < \infty$. If per-example gradients
have a tail index below 2, the natural replacement is a scale built from a
lower-order moment or from a clipped second moment. Which replacement
predicts the critical batch size in practice, and whether clipping itself
restores the finite-variance theory, is unresolved.

**The implied objective of normalised group baselines.** For binary
rewards, the preceding section gives the weight $c_k(p)$ in closed form,
and Davis and Recht identify the objective it ascends. For continuous or
multi-level rewards, with clipping, KL
regularisation, and token-level normalisation, the expected update is not
known to be the gradient of any objective, let alone a named one.
Characterising it, and deciding which reweighting of prompts is desirable
for reasoning performance, is a clean question at the boundary of
statistics and language model training.

## Further reading

- [Vershynin, *High-Dimensional Probability*](https://www.math.uci.edu/~rvershyn/papers/HDP-book/HDP-book.pdf),
  chapters 2 and 5. Sub-Gaussian and sub-exponential variables with
  every equivalent definition, Hoeffding and Bernstein, and matrix
  concentration, all at the level of this page.
- [Devroye, Lerasle, Lugosi, and Oliveira, *Sub-Gaussian mean estimators*](https://arxiv.org/abs/1509.05845).
  What can and cannot be achieved for heavy-tailed means, with the
  median-of-means analysis and its lower bounds.
- [Lee and Valiant, *Optimal Sub-Gaussian Mean Estimation in R*](https://arxiv.org/abs/2011.08384).
  The estimator that closes the constant gap in one dimension, with a
  readable account of why the gap existed.
- [Bandeira, Boedihardjo, and van Handel, *Matrix Concentration Inequalities and Free Probability*](https://arxiv.org/abs/2108.06312).
  When and why the dimension factor in matrix Bernstein can be removed.
- [Greensmith, Bartlett, and Baxter, *Variance Reduction Techniques for Gradient Estimates in Reinforcement Learning*](https://jmlr.org/papers/v5/greensmith04a.html).
  Baselines and control variates for policy gradients, with the optimal
  baseline derived.
- [Davis and Recht, *What is the objective of reasoning with reinforcement learning?*](https://arxiv.org/abs/2510.13651).
  The objectives that binary-reward algorithms ascend, including the
  finite-group GRPO weight and its arcsine limit.
