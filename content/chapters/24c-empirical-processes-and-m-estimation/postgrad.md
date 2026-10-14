---
tier: postgrad
minutes: 28
sources:
  - "van der Vaart, Asymptotic Statistics, ch. 5, 19, 20"
  - "van der Vaart & Wellner, Weak Convergence and Empirical Processes, ch. 2.1–2.6"
  - "Kosorok, Introduction to Empirical Processes and Semiparametric Inference, ch. 2"
  - "Wainwright, High-Dimensional Statistics, ch. 4"
questions:
  - q: "Prove the Glivenko–Cantelli theorem for a continuous $F$ in two steps, and say which step generalises to bracketing."
    a: "Fix $\\varepsilon > 0$ and choose points $-\\infty = t_0 < t_1 < \\dots < t_k = \\infty$ with $F(t_j) - F(t_{j-1}) \\le \\varepsilon$, which needs about $1/\\varepsilon$ points. For $x$ in $[t_{j-1}, t_j]$, monotonicity of $\\hat F_n$ and $F$ gives $\\hat F_n(x) - F(x) \\le \\hat F_n(t_j) - F(t_j) + \\varepsilon$ and a matching lower bound, so $\\sup_x|\\hat F_n - F| \\le \\max_j|\\hat F_n(t_j) - F(t_j)| + \\varepsilon$. The strong law at the finitely many $t_j$ makes the maximum vanish almost surely, and $\\varepsilon$ is arbitrary. The pairs $[\\mathbf 1\\{\\cdot \\le t_{j-1}\\}, \\mathbf 1\\{\\cdot \\le t_j\\}]$ are brackets of size $\\varepsilon$, and the same sandwich argument proves that any class with finitely many $\\varepsilon$-brackets for every $\\varepsilon$ is Glivenko–Cantelli."
  - q: "State the argmax consistency theorem and explain why uniform convergence alone isn't enough."
    a: "If $\\sup_\\theta|M_n(\\theta) - M(\\theta)| \\xrightarrow{p} 0$, the maximum of $M$ at $\\theta_0$ is well separated, meaning $\\sup_{d(\\theta,\\theta_0)\\ge\\varepsilon}M(\\theta) < M(\\theta_0)$ for every $\\varepsilon > 0$, and $M_n(\\hat\\theta_n) \\ge M_n(\\theta_0) - o_p(1)$, then $\\hat\\theta_n \\xrightarrow{p} \\theta_0$. Uniform convergence only forces $M(\\hat\\theta_n) \\to M(\\theta_0)$. If $M$ comes arbitrarily close to its maximum far from $\\theta_0$, as $-\\theta^2e^{-\\theta^2}$ does when $\\theta \\to \\infty$, a perturbation of size $1/n$ out there can carry the maximiser of $M_n$ away, so having a nearly maximal criterion value does not force $\\hat\\theta_n$ to be near $\\theta_0$."
  - q: "Derive the sandwich variance of a Z-estimator and say where each factor comes from."
    a: "Let $\\hat\\theta_n$ solve $\\mathbb{P}_n\\psi_\\theta = 0$, let $\\theta_0$ solve $P\\psi_\\theta = 0$, and let $A$ be the derivative of $\\theta \\mapsto P\\psi_\\theta$ at $\\theta_0$. Expanding gives $0 = \\sqrt n\\,\\mathbb{P}_n\\psi_{\\theta_0} + A\\sqrt n(\\hat\\theta_n - \\theta_0) + o_p(1)$, so $\\sqrt n(\\hat\\theta_n - \\theta_0) = -A^{-1}\\sqrt n\\,\\mathbb{P}_n\\psi_{\\theta_0} + o_p(1)$. The central limit theorem gives the middle factor $B = P\\psi_{\\theta_0}\\psi_{\\theta_0}^\\top$, and the linear map $-A^{-1}$ applied on both sides gives $A^{-1}BA^{-\\top}$. $A$ measures how fast the estimating equation moves as $\\theta$ moves, and $B$ measures how noisy it is at the target."
  - q: "You fit an exponential model by maximum likelihood to data that are really Gamma with shape $1/2$ and rate 1. What does $\\hat\\lambda$ converge to, and how wrong is the model-based standard error?"
    a: "The MLE is $1/\\bar X$, which converges to $\\lambda^\\star = 1/\\mathbb{E}X = 2$, the exponential closest to the truth in Kullback–Leibler divergence. The model says $\\sqrt n(\\hat\\lambda - \\lambda^\\star)$ has variance $\\lambda^{\\star2} = 4$. The sandwich gives $\\operatorname{Var}(X)/(\\mathbb{E}X)^4 = 0.5/0.0625 = 8$. The model-based standard error is too small by a factor $\\sqrt 2$, and its nominal 95% interval covers $\\lambda^\\star$ only about 83% of the time."
  - q: "How does the functional delta method turn an influence function into an asymptotic variance?"
    a: "If $T$ is Hadamard differentiable at $F$ and $\\sqrt n(\\hat F_n - F)$ converges to the $F$-Brownian bridge $\\mathbb{G}_F$, then $\\sqrt n(T(\\hat F_n) - T(F))$ converges to $T'_F(\\mathbb{G}_F)$. When the derivative is the linear map $h \\mapsto \\int \\mathrm{IF}\\,dh$, the limit is $\\int \\mathrm{IF}\\,d\\mathbb{G}_F$, which is normal with mean zero and variance $\\mathbb{E}_F[\\mathrm{IF}(X)^2]$ because the influence function has mean zero. For the median, $\\mathrm{IF} = \\operatorname{sign}(x - \\theta)/(2f(\\theta))$, so the variance is $1/(4f(\\theta)^2)$."
---

Earlier tiers used three facts without proof: the empirical distribution
function converges uniformly, its fluctuations have a Gaussian limit, and an
estimator defined by an estimating equation has a sandwich variance. This
tier proves the first, states the second and its general form, and derives
the third. The common thread is the empirical process, a sample average
viewed as a function of what is being averaged.

## What you already know

- Glivenko–Cantelli, and the influence functions of the mean and median, from [Summarising one variable](/book/02-summarising-one-variable).
- Consistency and asymptotic normality of the MLE under a correct model, and the sandwich $A^{-1}BA^{-1}$ under misspecification, from [Likelihood](/book/14-likelihood).
- The functional delta method as the reason the bootstrap works, from [Resampling and rank methods](/book/24-resampling-and-rank-methods).
- The strong law, the multivariate central limit theorem, and Slutsky's theorem.
- Hoeffding's inequality for averages of bounded independent variables.

## Glivenko–Cantelli and the DKW inequality

Write $\mathbb{P}_n f = n^{-1}\sum_i f(X_i)$ and $Pf = \mathbb{E}f(X)$, so
$\hat F_n(x) = \mathbb{P}_n\mathbf 1\{\cdot \le x\}$.

**Theorem (Glivenko–Cantelli).** For i.i.d. $X_i$ with any distribution
function $F$, $\sup_x|\hat F_n(x) - F(x)| \to 0$ almost surely.

The step that carries the proof is a finite grid. Given $\varepsilon$, pick
$t_0 < \dots < t_k$ with $F(t_j-) - F(t_{j-1}) \le \varepsilon$, using about
$1/\varepsilon$ points. Both functions are nondecreasing, so for $x$ between
two grid points

$$\hat F_n(t_{j-1}) - F(t_j-) \le \hat F_n(x) - F(x) \le \hat F_n(t_j-) - F(t_{j-1}),$$

and the supremum is within $\varepsilon$ of a maximum over $2k$ fixed points,
where the strong law applies. Each pair of neighbouring indicators is a
**bracket** of $L_1(P)$ size at most $\varepsilon$, and that observation
generalises.

**Theorem (Dvoretzky–Kiefer–Wolfowitz, with Massart's constant).** For every
$n$, every $\varepsilon > 0$, and every $F$,

$$P\Big(\sup_x|\hat F_n(x) - F(x)| > \varepsilon\Big) \le 2e^{-2n\varepsilon^2}.$$

This is Hoeffding's bound for one point, holding uniformly at no cost. It
gives a confidence band $\hat F_n \pm \sqrt{\ln(2/\alpha)/(2n)}$ for the
whole curve. For $\varepsilon = 0.05$ and $\alpha = 0.05$ you need
$n \ge \ln 40/0.005 = 737.8$, so 738 observations, for any $F$.

## Donsker's theorem and the Kolmogorov–Smirnov limit

DKW says the deviation is of order $n^{-1/2}$. Donsker's theorem gives its
shape.

**Theorem (Donsker).** The process $\sqrt n(\hat F_n - F)$ converges in
distribution in $\ell^\infty(\mathbb{R})$ to $\mathbb{B}\circ F$, where
$\mathbb{B}$ is a Brownian bridge on $[0,1]$: a mean-zero Gaussian process
with continuous paths, $\mathbb{B}(0) = \mathbb{B}(1) = 0$, and

$$\operatorname{Cov}(\mathbb{B}(s), \mathbb{B}(t)) = \min(s,t) - st.$$

The finite-dimensional limits are the multivariate central limit theorem for
indicators, which have exactly this covariance. The work is tightness, which
in van der Vaart ch. 19 again comes from brackets. The continuous mapping
theorem then gives the Kolmogorov–Smirnov limit for continuous $F$:

$$\sqrt n\sup_x|\hat F_n(x) - F(x)| \xrightarrow{d} \sup_{t}|\mathbb{B}(t)|, \qquad P\Big(\sup_t|\mathbb{B}(t)| > x\Big) = 2\sum_{k\ge1}(-1)^{k-1}e^{-2k^2x^2}.$$

The upper 5% and 1% points are 1.358 and 1.628. The limit is free of $F$
because $F(X_i)$ is uniform, which is why one table serves every continuous
null.

## Uniform laws over classes of functions

Replace indicators of half-lines by a class $\mathcal F$ of functions. The
class is **Glivenko–Cantelli** if
$\sup_{f\in\mathcal F}|\mathbb{P}_n f - Pf| \to 0$ almost surely, and
**Donsker** if $\mathbb{G}_n = \sqrt n(\mathbb{P}_n - P)$ converges in
$\ell^\infty(\mathcal F)$ to a tight Gaussian process. Two measures of size
decide both, and this tier states the results without proof.

**VC classes.** A class of sets **shatters** $n$ points if it picks out all
$2^n$ subsets. The VC dimension $V$ is the largest $n$ shattered. Half-lines
have $V = 1$, intervals $V = 2$, half-planes in $\mathbb{R}^2$ $V = 3$.
Sauer's lemma bounds the number of subsets picked out of $n$ points by
$\sum_{j\le V}\binom nj \le (n+1)^V$, which is polynomial rather than $2^n$.
Symmetrisation, which compares the sample with an independent copy and
attaches random signs, then gives
$\mathbb{E}\sup_C|\mathbb{P}_n(C) - P(C)|$ of order $\sqrt{V\log n/n}$. A
VC class is Glivenko–Cantelli and, under measurability conditions, Donsker.

**Bracketing.** Let $N_{[\,]}(\varepsilon, \mathcal F, L_r(P))$ be the least
number of brackets $[l, u]$ with $\lVert u - l\rVert_{P,r} \le \varepsilon$
covering $\mathcal F$. If it is finite for every $\varepsilon$ with $r = 1$,
the class is Glivenko–Cantelli. If
$\int_0^1\sqrt{\log N_{[\,]}(\varepsilon, \mathcal F, L_2(P))}\,d\varepsilon < \infty$,
it is Donsker. The case statisticians use most is a parametric class
$\{m_\theta : \theta \in \Theta\}$, $\Theta \subset \mathbb{R}^d$ bounded,
with $|m_{\theta_1}(x) - m_{\theta_2}(x)| \le \dot m(x)\lVert\theta_1 - \theta_2\rVert$
and $P\dot m^2 < \infty$. It needs about $\varepsilon^{-d}$ brackets, so
it is Donsker.

## M-estimators and the argmax theorem

An **M-estimator** maximises $M_n(\theta) = \mathbb{P}_n m_\theta$, and its
target maximises $M(\theta) = Pm_\theta$. A **Z-estimator** solves
$\Psi_n(\theta) = \mathbb{P}_n\psi_\theta = 0$, with target solving
$P\psi_\theta = 0$.

**Theorem (argmax consistency).** Suppose
$\sup_\theta|M_n(\theta) - M(\theta)| \xrightarrow{p} 0$, the maximum is
well separated, $\sup_{d(\theta,\theta_0)\ge\varepsilon}M(\theta) < M(\theta_0)$
for every $\varepsilon > 0$, and $M_n(\hat\theta_n) \ge M_n(\theta_0) - o_p(1)$.
Then $\hat\theta_n \xrightarrow{p} \theta_0$.

The proof is one chain:
$0 \le M(\theta_0) - M(\hat\theta_n) \le M_n(\theta_0) - M_n(\hat\theta_n) + 2\sup_\theta|M_n - M| \le o_p(1)$.
With probability tending to one, being within $o_p(1)$ of the maximum value
forces $\hat\theta_n$ into any fixed neighbourhood of $\theta_0$, by
separation. The uniform convergence comes from
the previous section: a Glivenko–Cantelli class $\{m_\theta\}$.

## Asymptotic normality and the sandwich

**Theorem.** Let $P\psi_{\theta_0} = 0$ and $\hat\theta_n \xrightarrow{p} \theta_0$ with
$\mathbb{P}_n\psi_{\hat\theta_n} = o_p(n^{-1/2})$. Suppose
$\{\psi_\theta : \lVert\theta - \theta_0\rVert < \delta\}$ is Donsker,
$P\lVert\psi_\theta - \psi_{\theta_0}\rVert^2 \to 0$ as $\theta \to \theta_0$,
and $\theta \mapsto P\psi_\theta$ is differentiable at $\theta_0$ with
nonsingular derivative $A$. Then, with $B = P\psi_{\theta_0}\psi_{\theta_0}^\top$,

$$\sqrt n(\hat\theta_n - \theta_0) = -A^{-1}\mathbb{G}_n\psi_{\theta_0} + o_p(1) \xrightarrow{d} N\big(0,\; A^{-1}BA^{-\top}\big).$$

The step that carries the proof is asymptotic equicontinuity: a Donsker class
gives $\mathbb{G}_n(\psi_{\hat\theta_n} - \psi_{\theta_0}) \xrightarrow{p} 0$.
Then
$0 \approx \sqrt n\,\mathbb{P}_n\psi_{\hat\theta_n} = \mathbb{G}_n\psi_{\theta_0} + \sqrt n(P\psi_{\hat\theta_n} - P\psi_{\theta_0}) + o_p(1)$,
and the last difference is $A\sqrt n(\hat\theta_n - \theta_0)$ to first order.
Only the population map $\theta \mapsto P\psi_\theta$ needs a derivative.
That is why the theorem covers the median, whose $\psi_\theta(x) = \operatorname{sign}(x - \theta)$
jumps but whose $P\psi_\theta = 1 - 2F(\theta)$ has derivative $-2f(\theta_0)$. There
$B = 1$, so the variance is $1/(4f(\theta_0)^2)$, which is $\pi/2 = 1.571$ at
the standard normal.

**Huber's estimator.** With $\psi_k(x - \theta)$ from
[Summarising one variable](/book/02-summarising-one-variable) and symmetric
$F$, $A = -P(|X - \theta_0| \le k)$ and $B = \mathbb{E}\psi_k^2$. At $N(0,1)$
with $k = 1.345$, $B = 0.7102$ and $|A| = 0.8214$, so the variance is
$0.7102/0.8214^2 = 1.053$. Relative to the mean's variance 1, that is the
familiar 95% efficiency.

## Misspecified maximum likelihood

Take $m_\theta = \log p_\theta$ when the data come from some $P$ outside the
model. Then $M(\theta) = P\log p_\theta$, and maximising it minimises
$\operatorname{KL}(P\,\|\,P_\theta)$. The argmax theorem gives
$\hat\theta_n \to \theta^\star$, the **Kullback–Leibler projection** of $P$
onto the model. The sandwich theorem with $\psi = \dot\ell_\theta$ gives
$A = P\ddot\ell_{\theta^\star}$ and $B = P\dot\ell_{\theta^\star}\dot\ell_{\theta^\star}^\top$.
Under a correct model $A = -B = -I(\theta_0)$ and the sandwich collapses to
$I(\theta_0)^{-1}$. Under misspecification it doesn't.

Fit the exponential model $p_\lambda(x) = \lambda e^{-\lambda x}$ to data
with mean $\mu$ and variance $\sigma^2$. Then $\hat\lambda = 1/\bar X$,
$\lambda^\star = 1/\mu$, $\psi = 1/\lambda - x$, $A = -\mu^2$, and $B = \sigma^2$:

$$\text{model: } \frac{1}{I(\lambda^\star)} = \frac{1}{\mu^2}, \qquad \text{sandwich: } \frac{\sigma^2}{\mu^4}.$$

Their ratio is the squared coefficient of variation $\sigma^2/\mu^2$. For
Gamma data with shape $1/2$ and rate 1, $\mu = \sigma^2 = 0.5$, so
$\lambda^\star = 2$, the model variance is 4, and the sandwich is 8. A
model-based 95% interval covers $\lambda^\star$ with probability
$2\Phi(1.96/\sqrt2) - 1 = 0.834$. A simulation with $n = 400$ gives 0.839
for the model interval and 0.948 for the sandwich interval.

## The functional delta method and influence functions

Many estimators are $T(\hat F_n)$ for a functional $T$. Call $T$
**Hadamard differentiable** at $F$, tangentially to a set $\mathbb{D}_0$, if
there is a continuous linear map $T'_F$ with
$\{T(F + th_t) - T(F)\}/t \to T'_F(h)$ for every $h_t \to h \in \mathbb{D}_0$
as $t \downarrow 0$.

**Theorem (functional delta method).** If $T$ is Hadamard differentiable at
$F$ tangentially to a set containing the paths of $\mathbb{B}\circ F$, then

$$\sqrt n\big(T(\hat F_n) - T(F)\big) \xrightarrow{d} T'_F(\mathbb{B}\circ F).$$

The proof is Donsker's theorem plus a chain rule. Uniformity over $h_t \to h$
is what lets the random direction $\sqrt n(\hat F_n - F)$ stand in for $h$.
When $T'_F(h) = \int\mathrm{IF}\,dh$, the derivative is the influence function
from [Summarising one variable](/book/02-summarising-one-variable), $T$ is
asymptotically linear,

$$T(\hat F_n) - T(F) = \frac1n\sum_{i=1}^n\mathrm{IF}(X_i) + o_p(n^{-1/2}),$$

and the asymptotic variance is $\mathbb{E}\,\mathrm{IF}(X)^2$. For a
Z-estimator, $\mathrm{IF} = -A^{-1}\psi_{\theta_0}$, which reproduces the
sandwich. For the $p$th quantile with $f(\xi_p) > 0$, the derivative is
$h \mapsto -h(\xi_p)/f(\xi_p)$, and $\operatorname{Var}\mathbb{B}(p) = p(1-p)$
gives the familiar $p(1-p)/f(\xi_p)^2$. Applied conditionally on the data,
the same derivative proves the bootstrap consistent, as
[Resampling and rank methods](/book/24-resampling-and-rank-methods) used.

## Where the conditions bite

**A class can be too rich.** Let $\mathcal C$ be all finite subsets of
$\mathbb{R}$ and $P$ continuous. The sample itself is in $\mathcal C$, with
$\mathbb{P}_n = 1$ and $P = 0$, so the supremum is 1 for every $n$. Each
$\mathbb{P}_n(C) \to P(C)$ separately, yet the class shatters every finite
set and has no uniform law.

**Uniform convergence without separation fails.** Take
$M(\theta) = -\theta^2e^{-\theta^2}$, maximised at 0 with $M(\theta) \to 0$
as $\theta \to \infty$. Adding a tent of height $1/n$ on $[n-1, n+1]$ gives
$\sup|M_n - M| = 1/n$, yet every maximiser of $M_n$ lies in $[n-1, n+1]$,
because $M_n(n) > 0 \ge M_n$ outside the tent.

**Estimated parameters change the limit.** Testing normality with
$\hat F_n$ against $\Phi((x - \bar X)/S)$ changes the limit process, because
the fitted curve chases the data. The 95% point drops to about 0.9, so
using 1.358 rejects a true null far less than 5% of the time. This is the
Lilliefors problem.

**A singular $A$ or a non-differentiable functional.** A quantile where
$f(\xi_p) = 0$ makes $A$ singular, and the rate is no longer $\sqrt n$. The
sample maximum is not Hadamard differentiable, its limit is not Gaussian,
and the bootstrap fails: the resample's maximum equals the sample's with
probability $1 - (1 - 1/n)^n \to 1 - e^{-1} = 0.632$.

## Stepping up

This tier proved uniform laws for fixed classes and a $\sqrt n$ rate.
Research on empirical processes pushes past both. Chaining, Talagrand's
concentration inequality, and local Rademacher complexities give rates for
M-estimators over nonparametric classes, where the modulus of continuity of
$\mathbb{G}_n$ near the target sets a rate slower than $\sqrt n$. Semiparametric
theory uses the efficient influence function to set the variance bound when
a nuisance parameter is infinite-dimensional, which is where
[Causal questions](/book/26-causal-questions) and double machine learning
begin. The same symmetrisation bounds are generalisation bounds for learning
algorithms.
