---
tier: research
minutes: 26
sources:
  - title: "Sur, Chen, and Candès (2019), The likelihood ratio test in high-dimensional logistic regression is asymptotically a rescaled chi-square"
    url: "https://arxiv.org/abs/1706.01191"
  - title: "Candès and Sur (2020), The phase transition for the existence of the maximum likelihood estimate in high-dimensional logistic regression"
    url: "https://arxiv.org/abs/1804.09753"
  - title: "Hyvärinen (2005), Estimation of non-normalized statistical models by score matching"
    url: "https://jmlr.org/papers/v6/hyvarinen05a.html"
  - title: "Theis, van den Oord, and Bethge (2016), A note on the evaluation of generative models"
    url: "https://arxiv.org/abs/1511.01844"
  - title: "Rafailov and colleagues (2023), Direct preference optimization: your language model is secretly a reward model"
    url: "https://arxiv.org/abs/2305.18290"
  - title: "Ross and Bagnell (2010), Efficient reductions for imitation learning"
    url: "https://proceedings.mlr.press/v9/ross10a.html"
---

## Local asymptotic normality: the expansion behind the classical theory

Every result the postgraduate tier proved is a consequence of one property of
the log-likelihood near the truth. Stating it separately is the main proof
technique of modern asymptotic statistics, because it replaces model-specific
Taylor arguments with a single comparison to a Gaussian experiment.

A model is **locally asymptotically normal** at $\theta_0$ if, for every fixed
$h$,

$$\ell_n\!\left(\theta_0 + \frac{h}{\sqrt n}\right) - \ell_n(\theta_0) = h\,\Delta_n - \frac12 h^2 I(\theta_0) + o_{P_{\theta_0}}(1), \qquad \Delta_n \xrightarrow{d} N\big(0, I(\theta_0)\big)$$

**A worked instance.** For the exponential model,
$\ell_n(\lambda) = n\ln\lambda - \lambda S$ with $S = \sum_i X_i$. Expanding the
logarithm,

$$\ell_n\!\left(\lambda_0 + \frac{h}{\sqrt n}\right) - \ell_n(\lambda_0) = n\ln\!\left(1 + \frac{h}{\lambda_0\sqrt n}\right) - \frac{hS}{\sqrt n} = h\sqrt n\left(\frac{1}{\lambda_0} - \bar X\right) - \frac{h^2}{2\lambda_0^2} + O(n^{-1/2})$$

So $\Delta_n = \sqrt n(1/\lambda_0 - \bar X)$, which tends to
$N(0, 1/\lambda_0^2) = N(0, I(\lambda_0))$ by the central limit theorem, and the
remainder is deterministic. Every regular parametric model behaves this way,
under differentiability in quadratic mean and nothing more.

**What the expansion buys.** The right side is, up to $o(1)$, the
log-likelihood ratio of the Gaussian shift experiment: observe one
$Y \sim N(h, I^{-1})$ and estimate $h$. Le Cam's theory makes this precise.
The first lemma gives contiguity, so events of vanishing probability under
$\theta_0$ vanish under $\theta_0 + h/\sqrt n$ too. The third lemma gives the
law of $\Delta_n$ under the local alternative, $N(hI, I)$. Together they reduce
the three classical optimality results to facts about one normal observation:

- The convolution theorem: every regular estimator's limit law is
  $N(0, I^{-1})$ convolved with some other law, so $I^{-1}$ is the best
  variance.
- The local asymptotic minimax theorem, which the previous chapter's deeper
  postgraduate section used against Hodges' estimator.
- The efficiency of the likelihood ratio test, whose statistic converges to the
  Gaussian shift's own ratio.

A result in this style proves the expansion for a model where it was not
known, or identifies the limit experiment when the expansion fails. At a
boundary point the limit is a Gaussian shift restricted to a cone, which is
Chernoff's mixture. In some change-point and irregular models the limit is a
Poisson process instead, and the rate becomes $n$.

## Proportional asymptotics, in formulas

Local asymptotic normality holds for fixed dimension $p$. The core tier cited
Sur and Candès for the regime $p/n \to \kappa > 0$. The simplest exact case
shows what changes.

**The linear model.** Let $y = X\beta + \varepsilon$ with $N$ observations, $p$
coefficients, full-rank $X$, and $\varepsilon \sim N(0, \sigma^2 I_N)$. The
residual sum of squares is $\sigma^2\chi^2_{N - p}$, so the maximum likelihood
estimate $\hat\sigma^2 = \text{RSS}/N$ has mean $\sigma^2(1 - p/N)$. As
$p/N \to \kappa$, $\hat\sigma^2 \to (1 - \kappa)\sigma^2$. The Neyman-Scott
example is this model with the pair means as dummy regressors, $N = 2n$ and
$p = n$, so $\kappa = \tfrac12$. The incidental parameter problem is the first
instance of proportional asymptotics, and its bias factor is a function of
$\kappa$ alone.

**Logistic regression.** The same regime is harder, because the maximum
likelihood estimate need not exist. If the responses are independent of
Gaussian covariates, the estimate exists exactly when the data are not linearly
separable, and [Cover's counting argument](https://isl.stanford.edu/~cover/papers/paper2.pdf) puts that threshold at $\kappa = \tfrac12$.
Candès and Sur extend this to a sharp boundary $\kappa = h(\gamma)$, where
$\gamma^2$ is the variance of the linear predictor $x^\top\beta$. Below the
boundary, the estimate exists with probability tending to 1. Above it, it fails
to exist.

Below the boundary, the classical approximations fail by computable amounts.
The coordinates of $\hat\beta$ are inflated by a factor $\alpha_\star > 1$ and
fluctuate with a standard deviation larger than the inverse-information
formula gives. The constants solve a system of three nonlinear equations in
$\kappa$ and $\gamma$. Under the global null, Sur, Chen, and Candès show that
the likelihood ratio statistic for $k$ coefficients converges to
$\alpha(\kappa)\chi^2_k$ rather than $\chi^2_k$, with $\alpha(0.3) \approx 1.5$.
A nominal 5% test of one coefficient at $\kappa = 0.3$ therefore rejects a true
null about 11% of the time, since $P(\chi^2_1 > 3.841/1.5) \approx 0.11$.

The proof technique replaces the Taylor expansion. Approximate message passing
gives a recursion whose fixed point encodes $(\alpha_\star, \sigma_\star)$, and a
leave-one-out argument shows the estimator tracks the recursion: removing one
observation changes $\hat\beta$ by a controlled amount, which linearises the
effect of each data point without expanding around the truth.

## Likelihood substitutes: composite, pseudo, and score matching

The core tier described composite likelihood. It belongs to a family of
objectives that keep the estimating-equation structure of the score while
dropping the parts of the likelihood you cannot compute.

**The general variance.** Let $c\ell_n(\theta) = \sum_k w_k \ln f_k(y_{(k)};\theta)$
be a weighted sum of log-likelihoods of low-dimensional pieces. Each piece has
a mean-zero score, so the sum is an unbiased estimating equation. The
postgraduate tier's sandwich argument gives
$\sqrt n(\hat\theta - \theta_0) \to N(0, G^{-1})$, where the Godambe
information is $G = HJ^{-1}H$ with $H = -\mathbb{E}[\nabla^2 c\ell]$ and
$J = \operatorname{Var}(\nabla c\ell)$. The information equality $H = J$ fails
because the pieces overlap. [Besag's pseudo-likelihood](https://www.jstor.org/stable/2987782) for a Markov random
field, $\prod_i f(x_i \mid x_{-i};\theta)$, is the special case built from full
conditionals, and it avoids the normalising constant of the joint law.

**Score matching.** Hyvärinen's 2005 objective removes the normalising
constant differently. For a density $p_\theta(x) = q_\theta(x)/Z(\theta)$ on
$\mathbb{R}^d$, the gradient $\nabla_x \ln p_\theta = \nabla_x \ln q_\theta$ does
not involve $Z$. Minimise

$$J(\theta) = \tfrac12\,\mathbb{E}_p\,\big\lVert \nabla_x \ln p_\theta(X) - \nabla_x \ln p(X)\big\rVert^2$$

The unknown data score $\nabla_x \ln p$ disappears after integration by parts,
the same step as Stein's identity, under tail conditions. The result is
$J(\theta) = \mathbb{E}_p\big[\tfrac12\lVert\nabla_x \ln q_\theta\rVert^2 + \Delta_x \ln q_\theta\big] + \text{const}$,
which you can estimate from data. For $N(\mu, v)$ in one dimension,
$\nabla_x \ln q = -(x - \mu)/v$ and $\Delta_x \ln q = -1/v$, so the empirical
objective is $\tfrac{1}{2v^2}\cdot\tfrac1n\sum_i (x_i - \mu)^2 - \tfrac1v$. Minimising
gives $\hat\mu = \bar x$ and $\hat v = n^{-1}\sum_i (x_i - \bar x)^2$, exactly the
maximum likelihood estimates. In general score matching is consistent and less
efficient than maximum likelihood. A variant that matches the score of
noise-perturbed data is what
[Song and Ermon](https://arxiv.org/abs/1907.05600) use across a range of noise
levels to train score-based generative models. That line of work was later
unified with the diffusion models of
[Sohl-Dickstein and colleagues](https://arxiv.org/abs/1503.03585), which came
first.

Two more substitutes dominate machine learning. Noise-contrastive estimation,
from [Gutmann and Hyvärinen](https://proceedings.mlr.press/v9/gutmann10a.html),
treats the normalising constant as one more parameter and fits it, with
$\theta$, by logistic regression that separates data from samples of a known
noise distribution. With enough noise samples per data point it approaches the
efficiency of maximum likelihood. The variational lower bound handles the
opposite difficulty, a likelihood $p_\theta(x) = \int p_\theta(x, z)\,dz$ with an
intractable integral over a latent $z$. For any distribution $q(z \mid x)$,
Jensen's inequality gives
$\ln p_\theta(x) \ge \mathbb{E}_q[\ln p_\theta(x, z) - \ln q(z \mid x)]$, with
a gap equal to $\operatorname{KL}\big(q(\cdot \mid x) \,\|\, p_\theta(\cdot \mid x)\big)$.
[Kingma and Welling](https://arxiv.org/abs/1312.6114) maximise this bound
jointly over $\theta$ and a parameterised $q$, so the estimator maximises a lower
bound on the likelihood, not the likelihood itself. Unless the family of $q$
contains the true posterior, the maximiser is in general biased for $\theta$
even as $n$ grows.

The word *score* changes meaning here. In this chapter it is
$\nabla_\theta \ln f$. In score matching and diffusion it is $\nabla_x \ln p$, a
function of the data. The two are related only through the integration-by-parts
identity that makes both mean-zero objects useful.

## Next-token cross-entropy as maximum likelihood, worked through

The core tier stated that language model training is maximum likelihood. The
derivation, and three consequences with numbers, follow.

**The identity.** An autoregressive model factorises a sequence probability as
$p_\theta(x_{1:T}) = \prod_{t=1}^T p_\theta(x_t \mid x_{<t})$. The training loss
on a corpus of $N$ tokens is

$$\mathcal L(\theta) = -\frac1N\sum_{\text{sequences}}\sum_{t} \ln p_\theta(x_t \mid x_{<t}) = -\frac1N\,\ell(\theta)$$

so minimising cross-entropy is maximising the log-likelihood, and perplexity is
$e^{\mathcal L}$. At the population level,
$\mathbb{E}_{p}[-\ln p_\theta(X)] = H(p) + \operatorname{KL}(p \,\|\, p_\theta)$.
The postgraduate tier's misspecification result applies directly: the fitted
model converges to the Kullback-Leibler projection of the data distribution onto
the model class, in the *forward* direction.

**Consequence 1: forward KL covers mass.** The forward divergence is infinite
whenever $p_\theta$ assigns zero probability to something $p$ can produce, so
the fit spreads mass over every continuation the data might contain. Sampling
faithfully from the fitted model therefore produces the low-probability tail
too, and truncated decoding rules such as nucleus sampling deliberately sample
from a different distribution from the one maximum likelihood fitted.

**Consequence 2: likelihood barely registers sample quality.** Theis, van den
Oord, and Bethge give the following argument. Let $p$ be a good model and $q$ a
useless one, and consider the mixture $0.01p + 0.99q$. Then

$$\ln\big(0.01\,p(x) + 0.99\,q(x)\big) \ge \ln p(x) - \ln 100$$

so the mixture's log-likelihood is at most $\ln 100 \approx 4.61$ nats worse per
sequence, while 99% of its samples are useless. Spread over a sequence of
$T = 1000$ tokens, that is at most $0.0046$ nats per token, a change in
perplexity of under 0.5%. Held-out cross-entropy cannot, by itself, certify
generation quality.

**Consequence 3: errors compound.** Teacher-forced maximum likelihood is
behaviour cloning: each prediction conditions on the true history. Ross and
Bagnell show that a per-step error rate $\varepsilon$ under the training
distribution can compound to an expected cost of order $T^2\varepsilon$ over a
horizon $T$ when the policy runs on its own outputs, while the iterative
methods they propose, which train on the states the learned policy visits,
reduce the dependence on $T$.
Exposure bias is this quadratic factor.

**Preference tuning is likelihood again, for a different model.** Write
$\eta > 0$ for the weight on the divergence, to keep it apart from the
regression coefficients $\beta$ earlier on this page. The reinforcement
learning objective
$\max_\pi \mathbb{E}_{y \sim \pi}[r(x, y)] - \eta\operatorname{KL}(\pi \,\|\, \pi_{\text{ref}})$
has, by a Lagrange multiplier on $\sum_y \pi(y) = 1$, the solution
$\pi^\star(y \mid x) \propto \pi_{\text{ref}}(y \mid x)\,e^{r(x,y)/\eta}$. That
solution uses the *reverse* divergence, which seeks modes rather than covering
mass, and this is consistent with perplexity on pretraining data rising after
tuning. Solving for the reward,
$r = \eta\ln(\pi^\star/\pi_{\text{ref}}) + \text{const}$, and substituting into
the Bradley-Terry model for a preferred response $y_w$ over $y_l$ gives the
direct preference optimisation loss

$$-\ln\Lambda\!\left(\eta\ln\frac{\pi(y_w \mid x)}{\pi_{\text{ref}}(y_w \mid x)} - \eta\ln\frac{\pi(y_l \mid x)}{\pi_{\text{ref}}(y_l \mid x)}\right)$$

where $\Lambda(u) = 1/(1 + e^{-u})$ is the logistic function of the postgraduate
tier. The constant in the reward, which depends on $x$ only, cancels in the
difference. The loss is a negative log-likelihood of the comparison data.
Pretraining fits the likelihood of text, and this step fits the likelihood of
preferences. The gap between perplexity and human preference is the gap between
two likelihoods of two different models.

## Open problems, stated precisely

Four problems sharpen the core tier's list.

- **Universality in proportional asymptotics.** The exact logistic results
  assume Gaussian covariates. [Montanari and Saeed](https://arxiv.org/abs/2202.08832) prove universality of
  empirical risk minimisation for a class of designs, and the open question is
  which non-Gaussian, heavy-tailed, or structured designs preserve the
  constants $(\alpha_\star, \sigma_\star)$, and what replaces them for
  multinomial likelihoods with a growing number of classes.
- **Optimal composite likelihoods.** For a fixed family of pieces, the
  weights $w_k$ minimising $G^{-1}$ solve an estimating-equation problem whose
  solution involves the unknown $J$. No general theory says when a finite set
  of pieces attains full efficiency, or how fast efficiency is lost as the
  pieces shrink.
- **A bound from cross-entropy to rollouts.** Consequence 2 shows cross-entropy
  alone cannot control generation quality. The open question is which extra,
  measurable condition on $p_\theta$, such as a bound on per-step divergence
  under the model's own rollouts, makes a non-vacuous bound possible.
- **Calibration after preference tuning.** Cross-entropy is a strictly proper
  scoring rule, so its population minimiser is calibrated. The reverse-KL
  objective is not proper for the data distribution. Characterising how much
  calibration survives tuning, as a function of $\beta$ and the reward model's
  error, is open.

## Further reading

- [Sur, Chen, and Candès, The likelihood ratio test in high-dimensional logistic regression is asymptotically a rescaled chi-square](https://arxiv.org/abs/1706.01191).
  The rescaling factor $\alpha(\kappa)$, its defining equations, and the
  approximate message passing proof.
- [Candès and Sur, The phase transition for the existence of the maximum likelihood estimate in high-dimensional logistic regression](https://arxiv.org/abs/1804.09753).
  The boundary $\kappa = h(\gamma)$ between the regimes where the estimate
  exists and where it does not, with the geometric argument behind it.
- [Hyvärinen, Estimation of non-normalized statistical models by score matching](https://jmlr.org/papers/v6/hyvarinen05a.html).
  The integration-by-parts trick and its consistency proof, the starting point
  for score-based generative models.
- [Theis, van den Oord, and Bethge, A note on the evaluation of generative models](https://arxiv.org/abs/1511.01844).
  The mixture argument and its converse: good likelihood with poor samples, and
  good samples with poor likelihood.
- [Rafailov and colleagues, Direct preference optimization](https://arxiv.org/abs/2305.18290).
  The derivation of the preference loss from the reverse-KL objective and the
  Bradley-Terry likelihood.
- [Ross and Bagnell, Efficient reductions for imitation learning](https://proceedings.mlr.press/v9/ross10a.html).
  The quadratic compounding bound for behaviour cloning, the formal core of
  exposure bias.
