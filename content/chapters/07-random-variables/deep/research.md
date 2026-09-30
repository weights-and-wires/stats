---
tier: research
minutes: 26
sources:
  - title: "Mohamed, Rosca, Figurnov, and Mnih (2020), Monte Carlo Gradient Estimation in Machine Learning"
    url: "https://arxiv.org/abs/1906.10652"
  - title: "Maddison, Mnih, and Teh (2017), The Concrete Distribution: A Continuous Relaxation of Discrete Random Variables"
    url: "https://arxiv.org/abs/1611.00712"
  - title: "Figurnov, Mohamed, and Mnih (2018), Implicit Reparameterization Gradients"
    url: "https://arxiv.org/abs/1805.08498"
  - title: "Grathwohl, Chen, Bettencourt, Sutskever, and Duvenaud (2019), FFJORD: Free-form Continuous Dynamics for Scalable Reversible Generative Models"
    url: "https://arxiv.org/abs/1810.01367"
  - title: "Loaiza-Ganem, Ross, Cresswell, and Caterini (2022), Diagnosing and Fixing Manifold Overfitting in Deep Generative Models"
    url: "https://arxiv.org/abs/2204.07172"
  - title: "Weed and Bach (2019), Sharp asymptotic and finite-sample rates of convergence of empirical measures in Wasserstein distance"
    url: "https://arxiv.org/abs/1707.00087"
  - title: "Hütter and Rigollet (2021), Minimax estimation of smooth optimal transport maps"
    url: "https://arxiv.org/abs/1905.05828"
  - title: "Muzellec, Vacher, Bach, Vialard, and Rudi (2021), Near-optimal estimation of smooth transport maps with kernel sums-of-squares"
    url: "https://arxiv.org/abs/2112.01907"
  - title: "Tran, Vafa, Agrawal, Dinh, and Poole (2019), Discrete Flows: Invertible Generative Models of Discrete Data"
    url: "https://arxiv.org/abs/1905.10347"
---

## Three ways to differentiate an expectation, on one example

Almost every use of a random variable inside a trained model reduces to one
computation: the gradient of $J(\theta) = \mathbb{E}_{Z \sim p_\theta}[f(Z)]$.
The core tier named the reparameterisation trick and Gumbel-Softmax. This
section derives the three estimator families, states the condition each
needs, and gives a concrete failure for each condition.

**Score function.** If $p_\theta$ is a density with respect to a fixed
measure $\mu$, and differentiation may pass under the integral,

$$\nabla_\theta J = \int f(z)\,\nabla_\theta p_\theta(z)\,\mu(dz) = \mathbb{E}\bigl[f(Z)\,\nabla_\theta \log p_\theta(Z)\bigr]$$

This is REINFORCE, or the likelihood-ratio estimator. It needs nothing of
$f$, which may be discrete, discontinuous, or a black box. It needs the
dominating measure $\mu$ to be free of $\theta$, which is the postgraduate
tier's Radon-Nikodym picture doing real work. For a counterexample, take
$Z \sim \text{Uniform}(0, \theta)$. Then
$J(\theta) = \theta^{-1}\int_0^\theta f$ and
$J'(\theta) = f(\theta)/\theta - \theta^{-2}\int_0^\theta f$. The score
$\partial_\theta \log p_\theta(z) = -1/\theta$ on the support gives only the
second term. The boundary term is lost, because the support moves with
$\theta$ and no fixed $\mu$ makes the family smooth.

**Pathwise.** If $Z = g(\theta, \varepsilon)$ for noise $\varepsilon$ with a
$\theta$-free law, and $f$ is differentiable,

$$\nabla_\theta J = \mathbb{E}\bigl[\nabla_z f(g(\theta, \varepsilon))\,\partial_\theta g(\theta, \varepsilon)\bigr]$$

For a scalar $Z$ with continuous cdf $F_\theta$, the quantile map
$g(\theta, u) = F_\theta^{-1}(u)$ is always available, which is the
probability integral transform from the undergraduate tier. Implicit
differentiation of $F_\theta(z) = u$ gives
$\partial_\theta z = -\partial_\theta F_\theta(z)/p_\theta(z)$ without
inverting anything. That observation is the implicit reparameterisation
of Figurnov, Mohamed, and Mnih, and it extends the pathwise estimator to
gamma, beta, and von Mises laws. The pathwise estimator needs $f$ to be
differentiable almost everywhere and the exchange of derivative and
expectation to be legitimate. For a counterexample, let
$Z = \theta + \varepsilon$ with $\varepsilon \sim N(0, 1)$ and
$f = \mathbf{1}\{z > 0\}$. Then $J(\theta) = \Phi(\theta)$ and
$J'(\theta) = \phi(\theta) > 0$. But $f' = 0$ almost everywhere, so the
pathwise estimator returns 0. The derivative lives on a set of measure
zero, the jump, and the pathwise formula cannot see it.

**A worked comparison.** Take $Z = \theta + \varepsilon$ and $f(z) = z^2$.
Then $J(\theta) = \theta^2 + 1$ and $J'(\theta) = 2\theta$. The score is
$\partial_\theta \log p_\theta(Z) = Z - \theta = \varepsilon$. Both
estimators are unbiased, and their variances follow from the Gaussian
moments $\mathbb{E}\varepsilon^2 = 1$, $\mathbb{E}\varepsilon^4 = 3$, and
$\mathbb{E}\varepsilon^6 = 15$:

$$\operatorname{Var}\bigl[(\theta + \varepsilon)^2\,\varepsilon\bigr] = \theta^4 + 14\theta^2 + 15, \qquad \operatorname{Var}\bigl[2(\theta + \varepsilon)\bigr] = 4$$

At $\theta = 1$, the score estimator's variance is 30 and the pathwise
estimator's is 4. A constant baseline $b$, giving the estimator
$(f(Z) - b)\varepsilon$, stays unbiased because
$\mathbb{E}[\varepsilon] = 0$. The variance-minimising constant is
$b^\star = \mathbb{E}[f\varepsilon^2]/\mathbb{E}[\varepsilon^2] =
\theta^2 + 3$, and it brings the variance down to $8\theta^2 + 6$, which
is 14 at $\theta = 1$. The baseline helps, but the pathwise estimator
stays ahead because it uses the derivative of $f$, information the score
estimator never touches. The general lesson matches what Mohamed and
colleagues document across many models. When $f$ is smooth and the
distribution can be reparameterised, pathwise estimators win. Score
estimators are the fallback, and their variance is managed by control
variates.

**Discrete $Z$.** The Gumbel-max trick is a reparameterisation of a
categorical variable, and its proof is short. Let $G_1, \dots, G_K$ be
independent standard Gumbel, so $e^{-G_k}$ is Exponential(1). Then
$E_k = \exp(-(\log \pi_k + G_k)) = e^{-G_k}/\pi_k$ is exponential with rate
$\pi_k$. The index maximising $\log \pi_k + G_k$ is the index minimising
$E_k$, and the minimum of independent exponentials falls on index $k$ with
probability $\pi_k / \sum_j \pi_j = \pi_k$. So
$\operatorname*{arg\,max}_k(\log \pi_k + G_k)$ is exactly categorical with
probabilities $\pi$. The map from $(\pi, G)$ to the sample is piecewise
constant in $\pi$, so its derivative is zero almost everywhere, the
indicator counterexample again. The Concrete or Gumbel-Softmax relaxation
replaces the argmax by $\operatorname{softmax}((\log \pi + G)/\tau)$. It is
differentiable for every $\tau > 0$ and converges to the one-hot sample as
$\tau \to 0$. The gradient it delivers is a gradient of a different
objective. Its bias shrinks as $\tau \to 0$ while its variance grows,
because the relaxed sample approaches a step function. REBAR uses the
relaxation only as a control variate inside a score-function estimator,
which restores unbiasedness, and RELAX replaces the relaxation by a
learned surrogate that plays the same role.

## What a flow must compute

The change-of-variables formula from the undergraduate tier, in $d$
dimensions, reads as follows for a diffeomorphism $T$ with $Y = T(X)$:

$$\log p_Y(y) = \log p_X\bigl(T^{-1}(y)\bigr) + \log\bigl|\det J_{T^{-1}}(y)\bigr|$$

A generic determinant costs $O(d^3)$, which is prohibitive for an image
with $d$ in the hundreds of thousands. Every practical flow architecture
is a device for making the log-determinant cheap. Two devices dominate.

**Triangular Jacobians.** Split $x = (x_1, x_2)$ and set $y_1 = x_1$ and
$y_2 = x_2 \odot \exp(s(x_1)) + t(x_1)$, where $s$ and $t$ are arbitrary
networks and $\odot$ is the elementwise product. This is the affine
coupling layer of RealNVP. The Jacobian is block lower triangular, with the
identity in one diagonal block and $\operatorname{diag}(\exp s(x_1))$ in
the other. So $\log|\det J| = \sum_j s_j(x_1)$, computed in $O(d)$, and
$s$ itself never needs to be inverted. The inverse is explicit:
$x_2 = (y_2 - t(y_1)) \odot \exp(-s(y_1))$.

**Continuous time.** Let $z_t$ solve $\dot z_t = v(t, z_t)$ and let
$p_t$ be the law of $z_t$. The continuity equation
$\partial_t p + \nabla \cdot (p v) = 0$ gives, along a trajectory,

$$\frac{d}{dt}\log p_t(z_t) = \frac{\partial_t p_t + \nabla p_t \cdot v}{p_t} = \frac{-\nabla \cdot (p_t v) + \nabla p_t \cdot v}{p_t} = -\nabla \cdot v(t, z_t)$$

The log-determinant becomes an integral of a trace,
$-\int_0^1 \operatorname{tr}(\partial v / \partial z)\,dt$. A trace is an
expectation: for any random vector $\varepsilon$ with
$\mathbb{E}[\varepsilon\varepsilon^\top] = I$,
$\mathbb{E}[\varepsilon^\top A \varepsilon] = \operatorname{tr}(A)$. This
is Hutchinson's estimator. It needs one vector-Jacobian product per
sample, which automatic differentiation supplies at the cost of one
backward pass. FFJORD combines the two facts into an unbiased
log-likelihood estimator for unrestricted $v$. Flow matching, cited in the
core tier, goes further and never computes the likelihood during
training. It regresses $v$ onto conditional velocity fields whose
probability paths are known in closed form.

## When the data law is singular

The postgraduate tier's Lebesgue decomposition has a sharp consequence for
generative modelling, and it is worth deriving. Suppose the data lie on a
$k$-dimensional smooth manifold $\mathcal{M} \subset \mathbb{R}^D$ with
$k < D$, the manifold hypothesis. Then $\lambda_D(\mathcal{M}) = 0$, so the
data law $P$ is singular with respect to Lebesgue measure on
$\mathbb{R}^D$. It may be atomless and smooth along $\mathcal{M}$, and it
still has no density in the ambient space.

Three consequences follow in a few lines each.

1. **A flow cannot represent $P$ exactly.** A diffeomorphism $T$ of
   $\mathbb{R}^D$ pushes an absolutely continuous base law to an absolutely
   continuous law, by the change-of-variables formula. So every model a
   flow can produce is $\ll \lambda_D$, and $P$ is not.
2. **The Kullback-Leibler divergence is infinite.** For any model $Q$ with
   an everywhere positive density, $Q(\mathcal{M}) = 0 < 1 = P(\mathcal{M})$,
   so $P \not\ll Q$ and $\operatorname{KL}(P \,\|\, Q) = \infty$. The
   Kullback-Leibler objective that usually justifies maximum likelihood
   is infinite, so the usual consistency argument has nothing to work
   with. Item 3 shows what happens instead.
3. **The likelihood is unbounded.** A sequence of Gaussians
   concentrating on $\mathcal{M}$, with covariance shrinking in the $D - k$
   normal directions, drives the density on $\mathcal{M}$ to infinity.
   Loaiza-Ganem and colleagues call the resulting failure manifold
   overfitting. The likelihood grows without bound while the model's
   distribution along $\mathcal{M}$ can remain wrong.

The postgraduate tier's convolution lemma gives the standard repair.
Adding independent Gaussian noise, $P * N(0, \sigma^2 I)$, produces an
absolutely continuous law with a smooth, everywhere positive density. So
the divergences can be finite, given compatible tails, and the
estimation problem becomes well posed at each noise level $\sigma > 0$. Denoising score matching and diffusion
models learn a whole family of these smoothed laws and anneal $\sigma$
towards zero. Seen from this chapter, the noise is not a trick. It is
the cheapest map from a singular law to an absolutely continuous one.

## Transport on the line, and the curse of dimension

The postgraduate tier showed that on $\mathbb{R}$ the quantile coupling is
optimal for convex costs, so
$W_p(P, Q)^p = \int_0^1 |F_P^{-1}(u) - F_Q^{-1}(u)|^p\,du$. Two
consequences give a feel for the statistical questions the core tier
raised.

**A closed form.** For $P = N(m_1, s_1^2)$ and $Q = N(m_2, s_2^2)$, the
quantile functions are $m_i + s_i \Phi^{-1}(u)$. Their difference is
$(m_1 - m_2) + (s_1 - s_2)\Phi^{-1}(u)$. Squaring and integrating, with
$\int_0^1 \Phi^{-1} = 0$ and $\int_0^1 (\Phi^{-1})^2 = 1$,

$$W_2(P, Q)^2 = (m_1 - m_2)^2 + (s_1 - s_2)^2$$

Location and scale separate, and the distance is Euclidean in
$(m, s)$. That geometry, and not the Kullback-Leibler geometry, is what a
Wasserstein-trained model sees.

**A parametric rate in one dimension.** Let $P_n$ be the empirical law of
$n$ independent draws from $P$, with empirical cdf $F_n$. Since
$W_1 = \int |F_n - F|\,dx$, Tonelli's theorem and Jensen's inequality give

$$\mathbb{E}\,W_1(P_n, P) = \int \mathbb{E}\,|F_n(x) - F(x)|\,dx \le \frac{1}{\sqrt{n}} \int \sqrt{F(x)\bigl(1 - F(x)\bigr)}\,dx$$

because $nF_n(x)$ is Binomial($n, F(x)$). Whenever the last integral is
finite, a condition slightly stronger than a finite second moment, the rate
is $n^{-1/2}$.

**The rate in $d$ dimensions.** No quantile function exists in
$\mathbb{R}^d$, and the rate collapses. For $d \ge 3$ and $P$ with a
density on a bounded set, $\mathbb{E}\,W_1(P_n, P)$ is of order
$n^{-1/d}$. The lower bound is a covering argument: $n$ points leave most
of the space at distance about $n^{-1/d}$ from the nearest sample.
Weed and Bach sharpen this by replacing $d$ with an intrinsic dimension of
$P$. A law on a $k$-dimensional manifold with $k \ge 3$ gives the rate
$n^{-1/k}$, which
is the positive side of the singularity discussed in the preceding
section. For the transport map rather than the distance, Brenier's
theorem supplies the object: for quadratic cost and $P \ll \lambda_d$,
the optimal map is the gradient of a convex function. That map is the
multivariate replacement for $F_Q^{-1} \circ F_P$. Hütter and Rigollet
show that if the map is $\alpha$-smooth, it can be estimated at a minimax
rate that improves with $\alpha$, so smoothness buys back what dimension
took away.

## A map of the literature

Three lines of work meet in this chapter's research questions. Each has a
recognisable question and a recognisable proof style.

**Gradient estimators.** The score-function estimator dates to the
likelihood-ratio method of simulation and to Williams's
[REINFORCE](https://link.springer.com/article/10.1007/BF00992696) (1992).
The pathwise estimator entered deep learning with Kingma and Welling's
[Auto-Encoding Variational Bayes](https://arxiv.org/abs/1312.6114) and
Rezende, Mohamed, and Wierstra's
[Stochastic Backpropagation](https://arxiv.org/abs/1401.4082) (both 2014).
Relaxations for discrete variables followed in
[the Concrete distribution](https://arxiv.org/abs/1611.00712) and
Gumbel-Softmax (2017). [REBAR](https://arxiv.org/abs/1703.07370) and
[RELAX](https://arxiv.org/abs/1711.00123) turned relaxations into control
variates. Bengio, Léonard, and Courville's
[straight-through estimator](https://arxiv.org/abs/1308.3432) is biased and
widely used. Results here are variance identities and unbiasedness
proofs. Lower bounds are rare.

**Flows and transport-based generative models.** [Rezende and Mohamed
(2015)](https://arxiv.org/abs/1505.05770) introduced normalising flows for
variational inference, [RealNVP](https://arxiv.org/abs/1605.08803) made the
coupling layer standard, and [neural ordinary differential
equations](https://arxiv.org/abs/1806.07366) and FFJORD moved to continuous
time. [Discrete flows](https://arxiv.org/abs/1905.10347) attack finite
spaces, where a bijection has no Jacobian and the change of variables
reduces to relabelling. Results here are architectures with proofs of
invertibility and tractable determinants, and universality theorems about
which laws the architectures can approximate.

**Statistical optimal transport.** Rates for empirical measures run from
Dudley's covering bounds through
[Fournier and Guillin](https://arxiv.org/abs/1312.2128) to Weed and Bach.
Map estimation runs through Hütter and Rigollet to the survey notes by
Chewi, Niles-Weed, and Rigollet cited in the core tier.
[Peyré and Cuturi](https://arxiv.org/abs/1803.00567) cover the computation,
including entropic regularisation. Results here are minimax upper and
lower bounds with matching exponents.

## Open problems at a finer grain

The core tier listed four open questions. Each can be sharpened into a
statement a thesis could attack.

**Variance lower bounds for discrete gradient estimation.** For
$Z \in \{0, 1\}^d$ with independent Bernoulli($\theta_i$) coordinates, the
exact partial derivative is
$\partial_i J = \mathbb{E}[f(Z^{(i \to 1)}) - f(Z^{(i \to 0)})]$, where
$Z^{(i \to b)}$ sets coordinate $i$ to $b$. Estimating the full gradient
this way costs $d + 1$ evaluations of $f$. The question is how small the
variance of an unbiased estimator can be with a budget of $m$ evaluations,
as a function of $d$, $m$, and a smoothness measure of $f$, such as its
total influence. The literature has many estimators and empirical
comparisons, and few matching lower bounds.

**Densities without a canonical reference.** On a finite set with $N$
elements, counting measure is canonical, and the problem is computational:
$N$ is astronomically large for graphs or sequences. Discrete flows show
that invertible maps on such sets can model some structure, and they also
inherit a limitation, since a bijection of a finite set only permutes
probabilities and cannot change their multiset. Which classes of laws on
such spaces admit tractable, trainable representations with exact
likelihoods is open.

**Rates for manifold-supported generative models.** With data on an
unknown $k$-dimensional manifold, the transport rate $n^{-1/k}$ is
available in principle. Whether a diffusion or flow-matching estimator
trained by stochastic gradient descent attains a rate that depends on $k$
rather than $D$, and under what smoothness of the manifold and the density
along it, is under active study. The answer decides whether the manifold
hypothesis explains the sample efficiency of these models.

**Efficient estimation of smooth transport maps.** The estimators behind
the Hütter and Rigollet minimax rates are hard to compute. Two lines of
work have narrowed the gap. Muzellec, Vacher, Bach, Vialard, and Rudi's
[kernel sums-of-squares estimator](https://arxiv.org/abs/2112.01907) is
tractable and near-optimal, and Manole, Balakrishnan, Niles-Weed, and
Wasserman's [plug-in estimators](https://arxiv.org/abs/2107.12364) reach
the minimax rate in some smoothness regimes. What remains open is an
estimator whose constants do not grow exponentially in $d$, whose running
time is polynomial in both $n$ and $d$, which adapts to unknown
smoothness, and which works without compact support.

## Further reading

- [Mohamed, Rosca, Figurnov, and Mnih, *Monte Carlo Gradient Estimation in Machine Learning*](https://arxiv.org/abs/1906.10652).
  A long, careful survey of score-function, pathwise, and measure-valued
  estimators, with the conditions each needs and variance comparisons.
- [Figurnov, Mohamed, and Mnih, *Implicit Reparameterization Gradients*](https://arxiv.org/abs/1805.08498).
  Short, and the cleanest example of the probability integral transform
  turned into a gradient estimator.
- [Grathwohl and colleagues, *FFJORD*](https://arxiv.org/abs/1810.01367).
  The instantaneous change of variables combined with Hutchinson's trace
  estimator, in a few pages.
- [Loaiza-Ganem, Ross, Cresswell, and Caterini, *Diagnosing and Fixing Manifold Overfitting*](https://arxiv.org/abs/2204.07172).
  A precise statement of what goes wrong when a density model meets a
  singular data law, and a two-step remedy.
- [Weed and Bach, *Sharp rates of convergence of empirical measures in Wasserstein distance*](https://arxiv.org/abs/1707.00087).
  Intrinsic-dimension rates, with the covering arguments laid out in full.
- [Hütter and Rigollet, *Minimax estimation of smooth optimal transport maps*](https://arxiv.org/abs/1905.05828).
  The minimax theory for Brenier maps, and the source of the
  computational gap in the last open problem.
