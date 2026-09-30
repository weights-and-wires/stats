---
tier: research
minutes: 26
sources:
  - title: "Falck, Wang, and Holmes (2024), Is in-context learning in large language models Bayesian? A martingale perspective"
    url: "https://arxiv.org/abs/2406.00793"
  - title: "Fong, Holmes, and Walker (2023), Martingale posterior distributions"
    url: "https://arxiv.org/abs/2103.15671"
  - title: "Müller, Hollmann, Pineda Arango, Grabocka, and Hutter (2022), Transformers can do Bayesian inference"
    url: "https://arxiv.org/abs/2112.10510"
  - title: "Xie, Raghunathan, Liang, and Ma (2021), An explanation of in-context learning as implicit Bayesian inference"
    url: "https://arxiv.org/abs/2111.02080"
  - title: "Russo and Van Roy (2014), Learning to optimize via posterior sampling"
    url: "https://arxiv.org/abs/1301.2609"
  - title: "Russo and Van Roy (2016), An information-theoretic analysis of Thompson sampling"
    url: "https://arxiv.org/abs/1403.5341"
  - title: "Phan, Abbasi-Yadkori, and Domke (2019), Thompson sampling with approximate inference"
    url: "https://arxiv.org/abs/1908.04970"
  - title: "Vempala and Wibisono (2019), Rapid convergence of the unadjusted Langevin algorithm: isoperimetry suffices"
    url: "https://arxiv.org/abs/1903.08568"
  - title: "Beskos, Pillai, Roberts, Sanz-Serna, and Stuart (2013), Optimal tuning of the hybrid Monte Carlo algorithm"
    url: "https://arxiv.org/abs/1001.4460"
  - title: "Talts, Betancourt, Simpson, Vehtari, and Gelman (2018), Validating Bayesian inference algorithms with simulation-based calibration"
    url: "https://arxiv.org/abs/1804.06788"
  - title: "Wang and Blei (2019), Frequentist consistency of variational Bayes"
    url: "https://arxiv.org/abs/1705.03439"
---

## Posterior concentration by likelihood ratios

Most arguments that a Bayesian procedure "learns" reduce to one move: write
the posterior odds as prior odds times a product of likelihood ratios, take
logarithms, and apply a law of large numbers. The move is worth seeing in its
simplest complete form.

**Setting.** A finite parameter set $\Theta = \{\theta_1, \dots, \theta_K\}$
with prior $\pi$, data $X_1, X_2, \dots$ independent with density
$p_{\theta^*}$ for some $\theta^* \in \Theta$ with $\pi(\theta^*) > 0$. For any
$\theta_j$,

$$\log \frac{\pi(\theta_j \mid X_{1:n})}{\pi(\theta^* \mid X_{1:n})} = \log \frac{\pi(\theta_j)}{\pi(\theta^*)} + \sum_{i=1}^{n} \log \frac{p_{\theta_j}(X_i)}{p_{\theta^*}(X_i)}$$

**Claim.** If $\mathrm{KL}(p_{\theta^*} \,\|\, p_{\theta_j}) > 0$ for every
$\theta_j \ne \theta^*$, then $\pi(\theta^* \mid X_{1:n}) \to 1$ almost
surely, and each wrong $\theta_j$ loses posterior mass at the exponential
rate $\mathrm{KL}(p_{\theta^*} \,\|\, p_{\theta_j})$.

**Proof.** The summands are independent with mean
$-\mathrm{KL}(p_{\theta^*} \,\|\, p_{\theta_j}) < 0$, so the strong law gives
$n^{-1}$ times the log odds tending to that negative number, and the odds
tend to 0. With finitely many $\theta_j$, the posterior mass off $\theta^*$
tends to 0. If the divergence is infinite the strong law holds in the
extended sense and the conclusion is faster. $\blacksquare$

**A worked instance.** A coin has bias 0.5 or 0.6, with prior $1/2$ each,
and the truth is 0.6. The divergence is
$0.6 \log 1.2 + 0.4 \log 0.8 \approx 0.0201$ nats per toss, so after 200
tosses the expected log odds in favour of the truth are about 4.03, posterior
odds of about 56 and a posterior probability of about 0.98. The log odds are
random, though. They fall below zero exactly when the number of heads is at
most 110, which has probability about 0.086 under the truth. One run in twelve
of 200 tosses still leaves the posterior favouring the wrong coin, which is
what a rate of 0.02 nats per observation means in practice.

**Misspecification.** If $\theta^* \notin \Theta$, the same argument sends the
posterior to the $\theta_j$ minimising $\mathrm{KL}(p_{\text{true}} \,\|\,
p_{\theta_j})$, provided that minimiser is unique and the divergences
involved are finite. This is the structure of
[Xie and colleagues' account](https://arxiv.org/abs/2111.02080) of in-context
learning. Pretraining documents are generated from latent concepts, a prompt
of $n$ examples plays the role of $X_{1:n}$, and the model's implicit
posterior concentrates on the concept closest to the prompt in divergence.
Their distinguishability condition is the requirement that this divergence
gap beats the error introduced because a prompt, a concatenation of short
examples, is not itself a draw from any single pretraining concept.

## The martingale test of a Bayesian predictor

A Bayesian's predictive probabilities obey an identity that can be checked
without knowing the prior. That makes it a test of whether a black-box
predictor, such as a language model reading examples in its context, is
behaving like a Bayesian.

**The identity.** Let $X_1, X_2, \dots$ be exchangeable under a Bayesian joint
law $P$, and for an event $A$ let $\hat p_n(A) = P(X_{n+1} \in A \mid
X_{1:n})$. Then

$$\mathbb{E}\big[\hat p_{n+1}(A) \mid X_{1:n}\big] = \hat p_n(A)$$

**Proof.** By definition $\hat p_{n+1}(A) = P(X_{n+2} \in A \mid X_{1:n+1})$.
The tower property gives $\mathbb{E}[\hat p_{n+1}(A) \mid X_{1:n}] =
P(X_{n+2} \in A \mid X_{1:n})$. Exchangeability lets you swap $X_{n+1}$ and
$X_{n+2}$, so this equals $P(X_{n+1} \in A \mid X_{1:n}) = \hat p_n(A)$.
$\blacksquare$

The expectation is taken under the predictor's own law: draw $X_{n+1}$ from
$\hat p_n$, update, and average. So the test needs only samples from the
predictor. For the Beta-Bernoulli model with prior $\mathrm{Beta}(a, b)$ and
$s$ successes in $n$ trials, $\hat p_n = (a + s)/(a + b + n)$, and

$$\hat p_n \cdot \frac{a + s + 1}{a + b + n + 1} + (1 - \hat p_n) \cdot \frac{a + s}{a + b + n + 1} = \frac{(a + s)(a + b + n + 1)}{(a + b + n)(a + b + n + 1)} = \hat p_n$$

as the identity requires. A bounded martingale converges almost surely, so a
Bayesian's predictions settle down as data accumulate. Doob's argument turns
this around: the limit of the predictive is a random distribution whose law
is the posterior. [Fong, Holmes, and Walker](https://arxiv.org/abs/2103.15671)
take this as a foundation, defining a **martingale posterior** from any
predictive rule with the martingale property.

[Falck, Wang, and Holmes](https://arxiv.org/abs/2406.00793) apply the test to
large language models doing in-context learning on exchangeable synthetic
data. They sample continuations from the model, feed them back, and compare
the average updated prediction with the original one. They find systematic
violations, and uncertainty that does not shrink at the rate a Bayesian's
would. On the evidence of that test, those models' in-context predictions are
not Bayesian predictive distributions, whatever else they are.

## Cross-entropy training targets the posterior predictive

The most direct bridge from conditioning to machine learning is a one-line
decomposition. It explains why a network trained on the right synthetic data
approximates a posterior, and it shows where that explanation stops.

**Setting.** Draw $\theta \sim \pi$, a dataset $D = X_{1:n}$ and a query $X$
independently from $p_\theta$. Train a conditional model $q(x \mid D)$ to
minimise $\mathcal{L}(q) = \mathbb{E}[-\log q(X \mid D)]$ over this whole
generative process.

**Claim.** The minimiser is the posterior predictive
$p(x \mid D) = \int p_\theta(x) \, \pi(d\theta \mid D)$.

**Proof.** Condition on $D$. Given $D$, the query $X$ has law $p(\cdot \mid
D)$, so

$$\mathbb{E}[-\log q(X \mid D) \mid D] = H\big(p(\cdot \mid D)\big) + \mathrm{KL}\big(p(\cdot \mid D) \,\|\, q(\cdot \mid D)\big)$$

The entropy does not depend on $q$, and the divergence is nonnegative and
zero only at $q = p(\cdot \mid D)$. Averaging over $D$ proves the claim.
$\blacksquare$

Three lines of work are this argument in different clothes.
[Prior-fitted networks](https://arxiv.org/abs/2112.10510) train a Transformer
on datasets simulated from a prior and use it as an amortised posterior
predictive. Neural posterior estimation in simulation-based inference swaps
the roles of $\theta$ and $X$ and trains $q(\theta \mid x)$, whose minimiser
is the posterior. And a language model pretrained on a mixture of latent
concepts has, as its exact cross-entropy minimiser, the mixture's conditional
next-token law, which is the Bayesian predictive over concepts. That last
fact is the formal core of the in-context-learning-as-Bayes reading.

The argument also marks the limits of that reading. The minimiser is
determined only for $D$ in the support of the training process, and only in
the limit of exact minimisation. A prompt that is rare in pretraining, which
few-shot prompts often are, falls where the loss barely constrains $q$. The
violations Falck and colleagues find are consistent with this: when the
training process is exchangeable, an exact minimiser would satisfy the
martingale identity on-distribution, and nothing
forces an approximate one to satisfy it elsewhere.

## Thompson sampling and the probability-matching identity

Thompson sampling acts by drawing $\tilde\theta$ from the posterior and
playing the action that is optimal if $\tilde\theta$ were true. Its analysis
rests on one identity. Write $H_t$ for the history before round $t$, $A_t$
for the action played, and $A^*$ for the optimal action under the true
$\theta$. Because $\tilde\theta$ and $\theta$ have the same law given $H_t$,

$$P(A_t = a \mid H_t) = P(A^* = a \mid H_t) \quad \text{for every action } a$$

**The regret decomposition.** Let $\mu(a)$ be the mean reward of action $a$
and let $U_t(a)$ be any functions determined by $H_t$, for example
upper confidence bounds. Given $H_t$, the action $A_t$ is independent of
$\theta$ and has the same law as $A^*$, so $\mathbb{E}[U_t(A_t) \mid H_t] =
\mathbb{E}[U_t(A^*) \mid H_t]$, and

$$\mathbb{E}\big[\mu(A^*) - \mu(A_t)\big] = \mathbb{E}\big[U_t(A_t) - \mu(A_t)\big] + \mathbb{E}\big[\mu(A^*) - U_t(A^*)\big]$$

The algorithm never computes $U_t$. The bounds exist only in the proof, and
any valid choice may be plugged in. With the confidence bounds of an upper
confidence bound algorithm, the second term is small because the true mean
rarely exceeds its bound, and the first sums to the total confidence width.
This is how [Russo and Van Roy](https://arxiv.org/abs/1301.2609) convert
upper-confidence-bound regret bounds into Bayesian regret bounds for
Thompson sampling, of order $\sqrt{KT \log T}$ for $K$ arms and $T$ rounds.
Their [information-theoretic analysis](https://arxiv.org/abs/1403.5341)
sharpens this to $\sqrt{\bar\Gamma \, H(A^*) \, T}$, where $\bar\Gamma$ bounds
the information ratio and $H(A^*)$ is the prior entropy of the optimal
action. For $K$ arms, $\bar\Gamma \le K/2$ and $H(A^*) \le \log K$, which gives
$\sqrt{\tfrac12 K T \log K}$, about 339 for $K = 10$ and $T = 10{,}000$.

The identity is exact only for exact posterior samples.
[Phan, Abbasi-Yadkori, and Domke](https://arxiv.org/abs/1908.04970) show that
a constant error in $\alpha$-divergence can already cause linear regret,
through under-exploration for $\alpha < 1$ or over-exploration for
$\alpha > 0$. For $\alpha > 0$ the linear regret is unavoidable, and for
$\alpha \le 0$ a small amount of forced exploration repairs it. Posterior sampling from
a variational or ensemble approximation is therefore not a free substitute.

## A map of Bayesian computation and what each line proved

The core tier described the computational methods. The lines of work behind
them, and what each one settled, are as follows:

- **Markov chain Monte Carlo.** Metropolis and colleagues (1953) and Hastings
  (1970) gave the accept-reject construction of a chain with a prescribed
  stationary law, and Gelfand and Smith (1990) made Gibbs sampling the
  working tool of Bayesian statistics. Exactness in the limit is settled.
  Speed is the live question.
- **Hamiltonian Monte Carlo.** Duane and colleagues (1987) introduced it in
  lattice physics, [Neal](https://arxiv.org/abs/1206.1901) set it out for
  statistics, and the [no-U-turn sampler](https://arxiv.org/abs/1111.4246)
  removed the hand tuning of path length. The dimension scaling below is
  the theoretical case for it.
- **Variational inference.** Work on graphical models in the late 1990s
  recast inference as optimisation, and
  [Blei and colleagues](https://arxiv.org/abs/1601.00670) survey it for
  statisticians. Consistency is proved. Honest uncertainty is not.
- **Simulation-based inference.** Approximate Bayesian computation, developed
  in population genetics around 2000, accepts simulations close to the data.
  Neural estimators replaced the accept step with a learned conditional
  density, surveyed by [Cranmer and colleagues](https://arxiv.org/abs/1911.01429).
  The Borel-Kolmogorov section of the postgraduate deep tier explains why the
  choice of summary statistic matters in the limit.
- **In-context learning as inference.** Xie and colleagues gave the latent
  concept model, [Garg and colleagues](https://arxiv.org/abs/2208.01066)
  showed Transformers trained on regression tasks match the optimal
  estimator in context, [Panwar and colleagues](https://arxiv.org/abs/2306.04891)
  compared trained models with the Bayes predictor across mixtures of function
  classes, and Falck and colleagues tested the martingale property directly.

The following results are the precise statements behind three of those
entries.

**Dimension scaling of samplers.** For target densities that are products of
$d$ identical factors, optimal tuning gives a clean hierarchy. The random-walk
Metropolis proposal needs order $d$ steps to move an order-one distance,
Metropolis-adjusted Langevin needs order $d^{1/3}$, and Hamiltonian Monte
Carlo needs order $d^{1/4}$, with limiting optimal acceptance rates 0.234,
0.574, and 0.651. The HMC result is
[Beskos and colleagues](https://arxiv.org/abs/1001.4460). Gradients buy a
better exponent, and the exponent is the formal content of "HMC scales to
high dimensions".

**Mean-field variational inference underestimates variance, exactly.** Let the
target be $N(0, \Sigma)$ with precision $\Lambda = \Sigma^{-1}$, and minimise
$\mathrm{KL}(q \,\|\, p)$ over product Gaussians
$q = \prod_i N(m_i, s_i^2)$. Up to constants the objective is

$$\tfrac12 \sum_i \Lambda_{ii}(s_i^2 + m_i^2) + \tfrac12 \sum_{i \ne j} \Lambda_{ij} m_i m_j - \tfrac12 \sum_i \log s_i^2$$

Setting the derivative in $s_i^2$ to zero gives $s_i^2 = 1/\Lambda_{ii}$, and
$m = 0$. By the Schur complement, $1/\Lambda_{ii}$ is the conditional variance
of coordinate $i$ given the others, which is at most $\Sigma_{ii}$. For two
coordinates with unit variances and correlation 0.9, each variational variance
is $1 - 0.9^2 = 0.19$. The approximation reports a fifth of the true
variance, and the error grows with the correlation, not with the sample size.
[Wang and Blei](https://arxiv.org/abs/1705.03439) show that as data
accumulate the variational posterior concentrates at the truth, consistent
with this picture: the location is right, and for mean-field families the
spread inherits this underdispersion relative to the limiting normal
posterior.

**Simulation-based calibration rests on one symmetry.** Draw
$\tilde\theta \sim \pi$, then $x \sim p(x \mid \tilde\theta)$, then
$\theta_1, \dots, \theta_L$ from the posterior $p(\theta \mid x)$. The joint
law of $(\tilde\theta, x)$ is $p(x)\,p(\theta \mid x)$, so given $x$ the
value $\tilde\theta$ is one more independent draw from the posterior. The
$L + 1$ values are then independent and identically distributed given $x$,
and the rank of $\tilde\theta$ among them is uniform on $\{0, \dots, L\}$. A
sampler producing the $\theta_l$ from anything other than the exact posterior
breaks the symmetry, and the rank histogram shows it.
[Talts and colleagues](https://arxiv.org/abs/1804.06788) turn this into a
standard check. A Beta-binomial simulation with $L = 9$ and 20,000 replicates
gives ten rank frequencies between 0.097 and 0.102.

## Open problems, stated precisely

**Bayesian behaviour off the pretraining distribution.** The cross-entropy
decomposition makes an exact minimiser Bayesian on the support of the training
process. What is missing is a model of pretraining in which in-context prompts
have small but positive probability, together with a bound on how far a
predictor with excess loss $\varepsilon$ can violate the martingale identity on
such prompts. The difficulty is that excess loss averages over the training
distribution and says nothing pointwise about low-probability contexts, which
is where in-context learning happens.

**Mixing guarantees beyond log-concavity.** Polynomial mixing-time bounds for
Hamiltonian Monte Carlo and Langevin methods are available for strongly
log-concave targets, and for Langevin methods they extend to targets
satisfying isoperimetric inequalities such as log-Sobolev, as
[Vempala and Wibisono](https://arxiv.org/abs/1903.08568) show. Posteriors of
mixture models and neural networks are multimodal, and moving between
well-separated modes can take time exponential in the height of the barrier
between them, which makes the isoperimetric constants exponentially bad. The
open question is which realistic multimodal posteriors satisfy such
inequalities with constants polynomial in the dimension.

**Calibration of variational credible sets.** Mean-field families are
provably underdispersed. For richer families, such as normalising flows, it is
open under what conditions variational credible sets have close to nominal
frequentist coverage in finite samples, and how to certify that without
running an exact sampler for comparison.

**Regret with approximate posteriors.** Phan and colleagues show linear regret
is possible under constant approximation error. The open problem is the
positive direction: a condition on the approximation, checkable from the
approximate posterior itself, that guarantees sublinear regret for Thompson
sampling with ensembles or variational posteriors in structured problems.

## Further reading

- [Falck, Wang, and Holmes, Is in-context learning in large language models Bayesian? A martingale perspective](https://arxiv.org/abs/2406.00793).
  The martingale test of a predictor, its statistical implementation, and the
  evidence against a Bayesian reading of in-context learning.
- [Fong, Holmes, and Walker, Martingale posterior distributions](https://arxiv.org/abs/2103.15671).
  Bayesian inference rebuilt from predictive distributions, with Doob's
  martingale argument as the foundation.
- [Müller and colleagues, Transformers can do Bayesian inference](https://arxiv.org/abs/2112.10510).
  The cross-entropy-to-posterior-predictive argument made into a practical
  method, with experiments on tabular and regression tasks.
- [Russo and Van Roy, Learning to optimize via posterior sampling](https://arxiv.org/abs/1301.2609).
  The probability-matching identity and the regret decomposition that
  reduces Thompson sampling to upper confidence bounds.
- [Beskos and colleagues, Optimal tuning of the hybrid Monte Carlo algorithm](https://arxiv.org/abs/1001.4460).
  The dimension scaling of HMC and its 0.651 optimal acceptance rate.
- [Talts and colleagues, Validating Bayesian inference algorithms with simulation-based calibration](https://arxiv.org/abs/1804.06788).
  The rank-uniformity check and how to read its failures.
