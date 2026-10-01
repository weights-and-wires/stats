---
tier: postgrad
minutes: 22
sources:
  - "Casella & Berger §2.2–2.3"
  - "Marden §2.1–2.5"
questions:
  - q: "State the general definition of E[X] as a Lebesgue integral, and say exactly when it is defined versus when it exists."
    a: "Write X = X⁺ − X⁻ for the positive and negative parts, each non-negative. E[X⁺] and E[X⁻] are each defined as the supremum, over simple functions dominated by X⁺ or X⁻ respectively, of the expectation of that simple function. E[X] = E[X⁺] − E[X⁻] is defined whenever at least one of E[X⁺], E[X⁻] is finite, avoiding an ∞ − ∞ subtraction. E[X] exists as a genuine finite number precisely when both are finite, which is exactly the condition E|X| = E[X⁺] + E[X⁻] < ∞."
  - q: "State the dominated convergence theorem and explain what the dominating function buys you that pointwise convergence alone does not."
    a: "If X_n → X almost surely and there is an integrable Y with |X_n| ≤ Y for every n, then E[X_n] → E[X]. Pointwise or almost-sure convergence of X_n to X says nothing about E[X_n] on its own, because mass can escape to infinity along the sequence, as in a spike of height n on an interval of width 1/n: the spikes converge to zero pointwise but each has expectation 1. The dominating function Y rules this out, because it caps how much mass any single X_n can carry, which is precisely the uniform integrability that licenses swapping the limit and the expectation."
  - q: "Why does a characteristic function always exist for every random variable, when a moment generating function can fail to?"
    a: "The characteristic function is φ_X(t) = E[e^{itX}], and |e^{itX}| = 1 for every real t and every outcome, so |φ_X(t)| ≤ E[1] = 1 always, regardless of the tail behaviour of X. The moment generating function M_X(t) = E[e^{tX}] has no such bound, because e^{tX} is unbounded for real t ≠ 0, so its expectation can diverge for a heavy-tailed X. Boundedness of the integrand is the entire reason φ_X is universal and M_X is not."
  - q: "What does it mean for a distribution to be moment-indeterminate, and what does the lognormal example show?"
    a: "A distribution is moment-indeterminate when every moment E[X^k] is finite, yet there exists a different distribution with exactly the same sequence of moments for every k. Heyde (1963) exhibited a family of densities, obtained by modulating the lognormal density with a bounded periodic perturbation, that share every integer moment with the standard lognormal distribution while being different distributions. It shows that the full list of moments, even when every one of them exists, is strictly weaker information than the distribution itself, unless an extra condition such as Carleman's is imposed."
---

The undergraduate tier built expectation twice, once as a sum and once as an
integral, and treated the moment generating function as expectation's
all-purpose tool. Neither habit survives contact with a general probability
space. A random variable can take values in a space with no natural sum or
integral of its own, and plenty of distributions that matter, in survival
analysis, in finance, in the tails of any heavy-tailed model, have no moment
generating function at all. This tier replaces both with the machinery that
covers every case at once.

## What you already know

- $\mathbb{E}[X] = \sum_x x\,p(x)$ or $\int x f(x)\,dx$, and this requires
  $\mathbb{E}|X| < \infty$.
- The law of the unconscious statistician: $\mathbb{E}[g(X)]$ is computed by
  weighting $g(x)$ against the density or mass function of $X$ directly.
- A moment generating function, when it exists on an open interval around
  zero, determines the distribution uniquely, and factorises over sums of
  independent variables.
- Markov's, Chebyshev's, and Jensen's inequalities bound a tail or an
  expectation using only a mean, or a mean and variance.
- A probability space is a triple $(\Omega, \mathcal{F}, P)$.

## Expectation as an integral against a measure

For a random variable $X$ on $(\Omega, \mathcal{F}, P)$, define
$\mathbb{E}[X] = \int_\Omega X\, dP$, built up in three stages. For a
**simple function** $X = \sum_{i=1}^n c_i \mathbf{1}_{A_i}$ taking finitely
many values $c_i$ on measurable sets $A_i$, set
$\mathbb{E}[X] = \sum_i c_i P(A_i)$. For a non-negative $X$, set
$\mathbb{E}[X] = \sup\{\mathbb{E}[Y] : Y \text{ simple}, 0 \le Y \le X\}$,
approximating $X$ from below by simple functions. For general $X$, write
$X = X^+ - X^-$ and set $\mathbb{E}[X] = \mathbb{E}[X^+] - \mathbb{E}[X^-]$
whenever at least one term is finite.

This single construction specialises to a sum when $P$ concentrates on
countably many points, and to $\int x f(x)\,dx$ when $P$ has density $f$
against Lebesgue measure, because in each case the supremum over simple
functions collapses to the familiar formula. Discrete and continuous were
never two different theories; they were the same integral against two
different kinds of measure.

## Three theorems about swapping limits and expectations

A recurring question in every branch of the subject is when
$\lim_n \mathbb{E}[X_n] = \mathbb{E}[\lim_n X_n]$. Three theorems answer it
under different conditions, and each is close to sharp.

**Monotone convergence.** If $0 \le X_n \uparrow X$ pointwise, then
$\mathbb{E}[X_n] \uparrow \mathbb{E}[X]$, including the case where both sides
are infinite. Monotonicity is what lets the supremum defining $\mathbb{E}[X]$
be approached along the specific sequence $X_n$ rather than an arbitrary
simple function.

**Fatou's lemma.** For non-negative $X_n$,
$\mathbb{E}[\liminf_n X_n] \le \liminf_n \mathbb{E}[X_n]$. The inequality can
be strict: a spike of height $n$ on an interval of width $1/n$ converges
pointwise to zero while each term has expectation 1, so the left side is 0
and the right side is 1. Fatou gives a one-directional guarantee for free,
with no assumption beyond non-negativity, at the cost of only an inequality.

**Dominated convergence.** If $X_n \to X$ almost surely and
$|X_n| \le Y$ for some fixed integrable $Y$, then $\mathbb{E}[X_n] \to
\mathbb{E}[X]$. The dominating function is doing exactly the work monotonicity
did above: it prevents mass from escaping to infinity along the sequence, the
failure mode the spike example exhibits.

## $L^p$ spaces and the inequalities that order them

Write $\|X\|_p = \left(\mathbb{E}|X|^p\right)^{1/p}$ for $p \ge 1$, and let
$L^p$ denote the random variables with $\|X\|_p < \infty$.

**Hölder's inequality.** For conjugate exponents $1/p + 1/q = 1$,

$$\mathbb{E}|XY| \le \|X\|_p \, \|Y\|_q$$

with the Cauchy-Schwarz inequality as the case $p = q = 2$.

**Minkowski's inequality.** $\|X + Y\|_p \le \|X\|_p + \|Y\|_p$, which is the
triangle inequality that makes $\|\cdot\|_p$ a genuine norm on $L^p$.

On a probability space, where $P(\Omega) = 1$, Jensen's inequality applied to
the convex function $x \mapsto x^{q/p}$ for $q \ge p \ge 1$ shows
$\|X\|_p \le \|X\|_q$, so $L^q \subseteq L^p$: a finite measure space nests
its $L^p$ spaces in the opposite order to what you would expect from a space
with infinite measure, because there is no room for a function to be large
on a set too small to matter. Finite variance is a stronger condition than a
finite mean for exactly this reason: $L^2 \subseteq L^1$ here.

## Uniform integrability

The Fatou example shows that pointwise or almost-sure convergence alone does
not control $\mathbb{E}[X_n]$. The condition that does is **uniform
integrability**: a family $\{X_n\}$ is uniformly integrable when

$$\sup_n \mathbb{E}\!\left[|X_n|\,\mathbf{1}\{|X_n| > M\}\right] \to 0 \text{ as } M \to \infty$$

Uniform integrability says no single $X_n$ is allowed to hide an
unbounded amount of its expectation out in its own tail, uniformly across
the whole family. If $X_n \to X$ in probability and $\{X_n\}$ is uniformly
integrable, then $\mathbb{E}|X_n - X| \to 0$, so in particular
$\mathbb{E}[X_n] \to \mathbb{E}[X]$. Given convergence in probability,
uniform integrability is necessary and sufficient for this $L^1$
convergence (Vitali's theorem). It is not necessary for the means alone to
converge: two spikes of opposite sign can cancel in the mean without the
family being uniformly integrable. This is close to a
converse of dominated convergence: a single dominating $Y$ is sufficient for
uniform integrability but not necessary, so uniform integrability is the
sharper, more general condition underneath all three convergence theorems
above.

## Characteristic functions and the moment problem

Replace $M_X(t) = \mathbb{E}[e^{tX}]$ with the **characteristic function**

$$\varphi_X(t) = \mathbb{E}\!\left[e^{itX}\right]$$

Because $|e^{itX}| = 1$ for every real $t$, $|\varphi_X(t)| \le 1$
regardless of the tail of $X$, so $\varphi_X$ exists for every random
variable without exception, and it inherits the derivative property and the
product-over-independent-sums property that made $M_X$ useful. Two further
facts complete the picture. The **uniqueness theorem** says $\varphi_X$
determines $X$'s distribution, exactly as $M_X$ did when it existed.
**Lévy's continuity theorem** says $X_n \xrightarrow{d} X$ if and only if
$\varphi_{X_n}(t) \to \varphi_X(t)$ for every $t$, with the limit itself
continuous at zero, which turns convergence in distribution, a statement
about an entire distribution, into pointwise convergence of ordinary
complex-valued functions.

A separate question is whether the moments themselves, when every one of
them is finite, determine the distribution. They need not. A distribution is
**moment-indeterminate** when a different distribution shares every one of
its integer moments. Heyde (1963) exhibited such a family for the lognormal
distribution: modulating the lognormal density by a bounded periodic
perturbation produces infinitely many distinct densities with exactly the
lognormal's moments at every order. **Carleman's condition**,
$\sum_k (\mathbb{E}[X^{2k}])^{-1/(2k)} = \infty$, is sufficient for moment
determinacy and the lognormal fails it, which is consistent with, though it
does not by itself prove, the indeterminacy Heyde established directly.

## Where the conditions bite

**Monotone convergence needs monotonicity, not only non-negativity.** The
spike example is non-negative, non-monotone, and its expectations do not
converge to the expectation of the limit; Fatou's inequality is strict there,
not an equality.

**Dominated convergence needs an integrable dominating function, and finding
one is the actual content of most applications.** In sequences arising from
truncation or thresholding arguments, the natural bound is often $|X_n| \le
|X_1|$ or a similar quantity that is only integrable under an extra moment
assumption you have to check and state, not assume.

**A finite moment generating function is a strong, checkable condition, and
its absence does not mean expectations are somehow unavailable, only that
this particular route to them is closed.** A distribution can have every
moment finite, as the lognormal does, and no moment generating function on
any interval around zero, because the moments grow too fast for the series
$\sum_k \mathbb{E}[X^k]t^k/k!$ to converge.

**The moment sequence alone is not the distribution, unless Carleman's
condition or an equivalent holds.** Method-of-moments estimation implicitly
assumes moment determinacy; fitting a lognormal-like model by matching a
finite list of sample moments can leave a genuine ambiguity about which
distribution generated the data, not merely a finite-sample estimation
error.

## Stepping up

Every inequality in this tier, Chebyshev included, is built from a mean and
a variance and gives up a great deal of precision to ask for nothing more.
The research tier replaces this coarse machinery with concentration
inequalities that exploit more structure, sub-Gaussian and sub-exponential
tail conditions, Bernstein's inequality, and their extensions to random
matrices, buying exponentially tighter tail bounds in exchange for
assumptions stronger than a bare second moment. It also turns the question
around: when a variable's tail is heavier than Chebyshev can handle at all,
estimators such as the median-of-means recover a sub-Gaussian-quality
guarantee from nothing more than a finite variance, and the same tension
between tail weight and the estimator you can trust reappears, under
different names, in the variance of gradient estimates used to train large
models.
