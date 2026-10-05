---
tier: postgrad
minutes: 23
sources:
  - "Brockwell & Davis, Time Series: Theory and Methods, ch. 2–7"
  - "Hamilton, Time Series Analysis, ch. 15–17"
questions:
  - q: "State the Wold decomposition and say what its deterministic component $V_t$ represents."
    a: "Every weakly stationary process whose one-step prediction error variance is positive can be written as $X_t = \\sum_{j=0}^{\\infty}\\psi_j \\varepsilon_{t-j} + V_t$, with $\\{\\varepsilon_t\\}$ white noise and $\\sum_j \\psi_j^2 < \\infty$. $V_t$ is a component that is perfectly predictable, in the $L^2$ sense, from the process's own past: its best linear predictor given the past has zero forecast error. A process with no such component, $V_t \\equiv 0$, is exactly what 'purely non-deterministic' means."
  - q: "Why does testing $\\phi = 1$ in an AR(1) need a different limiting distribution than testing any other fixed value of $\\phi$?"
    a: "Away from $\\phi = 1$ the process is stationary with finite variance, the ordinary central limit theorem applies to the least-squares estimator of $\\phi$, and the usual t-statistic converges to a standard normal or t distribution. At $\\phi = 1$ the process is a random walk, its variance grows with $t$ instead of settling at a constant, and the estimator and its test statistic converge instead to functionals of a Wiener process, the Dickey-Fuller distribution, with critical values more negative than those in the standard tables, so using the standard tables rejects a true unit root too often."
  - q: "State the Wald-Wolfowitz optimality property of the sequential probability ratio test, and say what class of tests it is optimal against."
    a: "Among every test, sequential or fixed-sample, that achieves error rates no worse than a target $\\alpha$ and $\\beta$ for a simple null against a simple alternative, the SPRT minimises the expected sample size under both hypotheses simultaneously. The comparison class is every valid test at those error rates, not only other sequential tests, which is what makes the optimality result strong: no fixed-sample design can beat the SPRT's expected sample size at either hypothesis without also failing to control $\\alpha$ or $\\beta$."
  - q: "Why is the sample autocovariance a poor building block for estimating the long-run variance $\\sigma_{LR}^2$ without a kernel, and what does the Newey-West estimator do about it?"
    a: "$\\sigma_{LR}^2 = \\gamma_0 + 2\\sum_{k=1}^{\\infty}\\gamma_k$ is an infinite sum, and truncating it abruptly at some lag, or summing too many noisy high-lag sample autocovariances, can produce an estimate that is not even positive semi-definite. The Newey-West estimator downweights higher lags smoothly with a kernel, such as the Bartlett kernel $1 - k/(L+1)$, and lets the bandwidth $L$ grow with $n$ but slower than $n$, which is what makes the resulting estimator both consistent and guaranteed non-negative."
---

The undergraduate tier treated a stationary process as an object you check by
inspecting its ACF, and dependence as a correction factor applied to the
variance of a mean. That picture holds together only for processes simple
enough to write down by hand, and it breaks as soon as you ask what
guarantees a general stationary process can be decomposed at all, what
replaces the law of large numbers once independence is gone entirely, or why
testing for a unit root needs machinery no earlier chapter supplied. This
tier replaces the working picture with the formal one.

## What you already know

- A series is weakly stationary when its mean is constant, its variance is
  finite and constant, and $\operatorname{Cov}(X_t, X_{t+k}) = \gamma_k$
  depends only on $k$.
- An AR(1) process is stationary exactly when $|\phi| < 1$, with $\rho_k = \phi^k$ and $\operatorname{Var}(X_t) = \sigma_\varepsilon^2/(1-\phi^2)$.
- $\operatorname{Var}(\bar X) = (\sigma^2/n)[1 + 2\sum_{k=1}^{n-1}(1-k/n)\rho_k]$,
  which exceeds $\sigma^2/n$ under positive autocorrelation.
- Regressing one independent random walk on another produces a misleadingly
  significant-looking slope, because the errors are not stationary.
- $\operatorname{MSE} = \operatorname{Var} + \operatorname{Bias}^2$ for an
  estimator, regardless of dependence in the data used to build it.

## Stationary processes in $L^2$, the spectral representation, and the Wold decomposition

Work in the Hilbert space $L^2(\Omega, \mathcal F, P)$ of random variables
with finite second moment, with inner product $\langle X, Y \rangle = \mathbb{E}[XY]$. A process $\{X_t\}$ is weakly stationary exactly when it is
a curve in this space whose autocovariance $\gamma_k = \langle X_t - \mu, X_{t+k} - \mu\rangle$ depends only on $k$; the Hilbert space structure is
what makes projection, and hence prediction, a geometric operation rather
than an ad hoc calculation.

**Herglotz's theorem** states that every autocovariance function of a weakly
stationary process can be written as

$$\gamma_k = \int_{-\pi}^{\pi} e^{ik\lambda}\, dF(\lambda)$$

for a unique, non-decreasing, bounded function $F$ on $[-\pi, \pi]$, the
**spectral distribution function**. When $F$ has a density $f$, the
**spectral density** decomposes the process's variance across frequencies:
$\gamma_0 = \operatorname{Var}(X_t) = \int_{-\pi}^{\pi} f(\lambda)\, d\lambda$,
and a peak near a frequency $\lambda_0$ says the series has a strong periodic
component there. The AR(1) process has spectral density $f(\lambda) = \sigma_\varepsilon^2 / (2\pi |1 - \phi e^{i\lambda}|^2)$, concentrated near
$\lambda = 0$ when $\phi$ is close to 1: the frequency-domain statement of "a
persistent AR(1) looks like a slow trend."

**Wold's decomposition theorem** states that every weakly stationary process
whose one-step prediction error variance $\sigma^2$ is positive can be written
as

$$X_t = \sum_{j=0}^{\infty}\psi_j \varepsilon_{t-j} + V_t, \qquad \sum_{j=0}^{\infty}\psi_j^2 < \infty$$

where $\{\varepsilon_t\}$ is white noise, specifically the one-step-ahead
prediction errors from the best linear predictor of $X_t$ given its own past,
and $V_t$ is a deterministic component perfectly predictable, in the $L^2$
sense, from the process's own past. The process is purely non-deterministic
exactly when $V_t \equiv 0$. The proof projects $X_t$ onto the closed
linear span of $\{X_s : s < t\}$, defines $\varepsilon_t$ as the residual,
and iterates; Brockwell and Davis give the full argument. The consequence
for this chapter is structural: an AR(1) or an MA(1) is a truncation of the
one representation every purely non-deterministic stationary process admits,
not an arbitrary modelling choice.

## Ergodic theorems replacing the law of large numbers

Independence is what let the ordinary law of large numbers say $\bar X_n \to \mu$ almost surely. A stationary but dependent process needs a different
argument, because a single realisation might never explore the full range of
behaviour the process is capable of.

A stationary process is **ergodic** when every event that is invariant under
the time shift has probability 0 or 1: there is no non-trivial way to split
the sample paths into distinct long-run behaviours. **Birkhoff's ergodic
theorem** states that for a stationary ergodic process with $\mathbb{E}|X_t| < \infty$,

$$\bar X_n \xrightarrow{a.s.} \mathbb{E}[X_0]$$

The idea behind the proof is that time averages along a single path and
space averages across the process's invariant sets agree exactly when there
are no non-trivial invariant sets, which is what ergodicity supplies. A
stationary process that is a fixed mixture of two ergodic regimes, chosen
once and never revisited, is not ergodic: its time average converges, but to
a random quantity that depends on which regime was drawn, not to a single
constant $\mu$.

## Mixing, the central limit theorem, and the long-run variance

Ergodicity is enough for a law of large numbers, but a central limit theorem
needs the dependence to decay, not merely to average out. A process is
**$\alpha$-mixing** (strongly mixing) with coefficients $\alpha(k) \to 0$
when the dependence between events separated by $k$ time steps, measured by
the largest possible gap between their joint and product probabilities,
vanishes as $k$ grows. Under summability of the mixing coefficients and a
moment condition, a central limit theorem holds:

$$\sqrt{n}(\bar X_n - \mu) \xrightarrow{d} N(0, \sigma_{LR}^2), \qquad \sigma_{LR}^2 = \gamma_0 + 2\sum_{k=1}^{\infty}\gamma_k$$

$\sigma_{LR}^2$, the **long-run variance**, is the same quantity the
undergraduate tier's inflation factor was approximating with a finite sum.
Estimating it from data is not a matter of plugging in sample autocovariances
up to some cutoff, because truncating the infinite sum abruptly, or including
too many noisy high-lag terms, can produce an estimate that is not even
positive semi-definite. The **Newey-West estimator** fixes this with a
kernel that downweights higher lags smoothly:

$$\hat\sigma_{LR}^2 = \hat\gamma_0 + 2\sum_{k=1}^{L}\left(1 - \frac{k}{L+1}\right)\hat\gamma_k$$

with a bandwidth $L$ that grows with $n$ but slower than $n$ itself, which is
what makes the estimator both consistent and guaranteed non-negative.

## Unit roots, cointegration, and non-standard limits

Testing whether an AR(1)'s $\phi$ equals exactly 1, rather than some value
below it, cannot use the ordinary t-distribution, because at $\phi = 1$ the
process is a random walk, its variance grows with $t$, and the central limit
theorem above does not apply. Under the null $\phi = 1$, the least-squares
estimator of $\phi$ and its associated test statistic converge instead to
functionals of a **Wiener process** (Brownian motion), a limit first derived
by Dickey and Fuller. Its critical values are more negative than the
standard normal or t ones, so the standard tables reject a true unit root
too often.

Two individually non-stationary, unit-root series can still move together in
the long run. Series $X_t$ and $Y_t$ are **cointegrated** when each has a
unit root but some linear combination $X_t - \beta Y_t$ is itself stationary;
the Engle-Granger framework tests for this by checking whether the residuals
of a regression of $X_t$ on $Y_t$ are stationary. Cointegration is the formal
answer to the undergraduate tier's spurious-regression warning: a regression
between two unit-root series is spurious in general, but if the series are
cointegrated, the regression is estimating a genuine, stable long-run
relationship, and the apparently pathological non-standard asymptotics
become a feature rather than an artefact.

## Sequential analysis: the sequential probability ratio test and CUSUM

Every test considered so far, including the school tier's control chart
rule, fixes a sample size or a subgroup schedule in advance. **Wald's
sequential probability ratio test** (SPRT) does not: to test a simple null
$H_0: \theta = \theta_0$ against a simple alternative $H_1: \theta = \theta_1$, compute the likelihood ratio after each new observation,

$$\Lambda_n = \prod_{i=1}^{n} \frac{f(x_i \mid \theta_1)}{f(x_i \mid \theta_0)}$$

and continue sampling while $B < \Lambda_n < A$, stopping to reject $H_0$
when $\Lambda_n \ge A$ and to accept it when $\Lambda_n \le B$, where $A \approx (1-\beta)/\alpha$ and $B \approx \beta/(1-\alpha)$ for target error
rates $\alpha, \beta$. The **Wald-Wolfowitz theorem** states that among every
test, sequential or fixed-sample, that achieves error rates no worse than
$\alpha$ and $\beta$, the SPRT minimises the expected sample size under both
$H_0$ and $H_1$ simultaneously; the proof works through a likelihood-ratio
identity and an application of Wald's identity for the expected value of a
randomly stopped sum.

**CUSUM**, the cumulative sum procedure, adapts this idea to detecting a
shift in a process mean rather than choosing between two fixed hypotheses.
The one-sided upper CUSUM statistic

$$S_n = \max(0,\; S_{n-1} + (X_n - \mu_0) - k)$$

accumulates evidence of an upward shift, with a reference value $k$ set near
half the shift size worth detecting, and signals when $S_n$ exceeds a
threshold $h$ chosen to give a target **average run length** between false
alarms. This is the formal object the school tier's control chart was an
approximation to: a control chart's three-sigma rule flags a large shift
immediately but is slow to notice a small, persistent one, while CUSUM
accumulates small deviations and is tuned, through $k$ and $h$, to a specific
trade-off between the average run length under no shift and the average
delay in detecting a real one.

## Where the conditions bite

- **Ergodicity is not implied by stationarity alone.** A process that is a
  stationary mixture of two ergodic regimes, with the regime chosen once at
  random and never revisited, has a well-defined stationary distribution and
  still fails the law of large numbers in the form stated above, because its
  sample mean converges to a random limit rather than to a constant.
- **Mixing coefficients may not decay fast enough.** Long-memory processes,
  such as fractionally integrated ARFIMA models, have autocorrelations that
  decay too slowly for $\sigma_{LR}^2$ to be finite, and the $\sqrt{n}$
  normalisation above is the wrong one; a different, slower rate is needed,
  and the ordinary Newey-West estimator is not consistent for it.
- **The Newey-West bandwidth is a bias-variance trade-off with no
  universally safe answer.** A bandwidth $L$ too small leaves residual
  autocorrelation unaccounted for and understates $\sigma_{LR}^2$,
  reproducing the undergraduate tier's original problem; too large a
  bandwidth adds estimation noise. Only a rate condition, $L \to \infty$
  with $L/n \to 0$, is guaranteed, not a specific value.
- **Unit-root tests have low power near the boundary.** A stationary AR(1)
  with $\phi = 0.98$ and a true random walk are close to indistinguishable in
  a finite sample, a fact made precise by local-to-unity asymptotics, in
  which $\phi_n = 1 - c/n$ for a fixed $c$ yields a different, tunable,
  non-standard limiting distribution for every value of $c$.
- **Wald-Wolfowitz optimality is only for simple-versus-simple hypotheses.**
  Extending the SPRT's exact optimality property to a composite null or
  alternative, such as $\theta \ne \theta_0$ rather than $\theta = \theta_1$,
  does not go through unchanged, and the generalised likelihood-ratio
  sequential tests used in practice for composite hypotheses do not inherit
  the same clean optimality guarantee.

## Stepping up

This tier assumed you could name the target $\theta_0$ or $\theta_1$, or the
shift size worth detecting, before designing a test, exactly as Wald's
optimality theorem requires. The research tier asks what happens when a
monitoring system cannot commit to that in advance: when the alternative is
unknown, the sample size is not fixed even implicitly, and the guarantee
needed is that a false-alarm rate holds no matter when, or how often, the
process is checked. It also follows this chapter's central assumption,
exchangeability broken by time, into settings where a model's predictions
must be trusted under drift rather than under stationarity.
