---
title: Data in time
subtitle: Stationary processes, limit theorems under dependence, and sequential tests
notes: |
  The undergraduate tier treated dependence as a correction factor and checked stationarity by eye. Today we replace that working picture with the formal one: stationary processes as curves in a Hilbert space, limit theorems that need no independence, non-standard limits at a unit root, and tests that decide as the data arrive.
---

# Introduction

Where the working picture breaks, and what replaces it.

Note:
We start with three questions the undergraduate tools cannot answer, recall what we may assume, and lay out the session.

### Three questions the working picture cannot answer {#three-questions book=s-what-you-already-know}

- What guarantees a general stationary process decomposes into shocks at all?
- What replaces the law of large numbers once independence is gone?
- Why does testing $\phi = 1$ need machinery no earlier chapter supplied?

> [!KEY]
> Dependence is a structure to model, with its own limit theorems, not a defect to apologise for.

Note:
The undergraduate tier worked with AR and MA models written down by hand, and checked stationarity by looking at a correlogram. That holds together only for simple processes. Three questions break it. Is every stationary process secretly a filter of shocks? What law of large numbers holds for one long dependent path? And why does a test at a unit root not use the t table? Each section of today answers one of these, and the last builds tests that never fix a sample size.

### What you already know {#already-know book=s-what-you-already-know}

- Weak stationarity: constant mean and variance, $\operatorname{Cov}(X_t, X_{t+k}) = \gamma_k$
- AR(1): stationary iff $|\phi| < 1$, $\rho_k = \phi^k$, $\gamma_0 = \sigma_\varepsilon^2/(1-\phi^2)$
- $\operatorname{Var}(\bar X) = (\sigma^2/n)[1 + 2\sum_{k}(1 - k/n)\rho_k]$
- Two independent random walks regress to a spurious slope

> [!QUESTION] Is the undergraduate inflation factor still right?
> Yes. It reappears as the long-run variance, $\sigma_{LR}^2 = \gamma_0 + 2\sum_k \gamma_k$.

Note:
These four facts are our starting point. The variance formula with its bracket is the one to keep in view, because the long-run variance in the third section is its limit, and its estimation is where the subtle problems live. The spurious regression result motivates the unit-root section. Next, the plan.

### The road ahead {#roadmap}

The session moves from representation to inference.

```mermaid
flowchart LR
  A["Processes in L²: Herglotz, Wold"] --> B["Ergodic theorem and mixing CLT"]
  B --> C["Unit roots and cointegration"]
  C --> D["SPRT and CUSUM"]
  D --> E["Summary"]
```

Note:
First, representation: the spectral theorem and Wold's decomposition. Second, the limit theorems: Birkhoff's ergodic theorem replacing the law of large numbers, a mixing central limit theorem, and how to estimate its variance. Third, what breaks at a unit root and when two wandering series are genuinely linked. Fourth, sequential tests and change detection. The summary collects where each theorem's conditions bite.

# Stationary processes in L²

Geometry turns prediction into projection.

Note:
This section puts a weakly stationary process into a Hilbert space and states the two representation theorems that follow: one in frequency, one in time.

## Two representations

### A process as a curve in a Hilbert space {#hilbert book=s-stationary-processes-in-l-2-the-spectral-representation-and-the-wold-decomposition video=hilbert}

Work in $L^2(\Omega, \mathcal F, P)$ with $\langle X, Y\rangle = \mathbb{E}[XY]$.

- Weakly stationary: $\gamma_k = \langle X_t - \mu, X_{t+k} - \mu\rangle$ depends on $k$ only
- $H_{t-1}$: closed linear span of the past $\{X_s : s < t\}$
- Best linear predictor: the orthogonal projection $P_{t-1}X_t$
- Innovation: $\varepsilon_t = X_t - P_{t-1}X_t$

> [!QUESTION] Why bother with a Hilbert space?
> Projection gives existence and uniqueness of the best linear predictor for free, and orthogonality does the algebra.

Note:
Every random variable with a finite second moment is a point in this space, and the inner product is the expectation of the product. A stationary process is a curve whose inner products depend only on the time gap. The past up to time t minus one spans a closed subspace; projecting onto it gives the best linear predictor, and the residual is the innovation. Hold on to that innovation: Wold's theorem builds the whole process from it.

### Herglotz's theorem {#herglotz book=s-stationary-processes-in-l-2-the-spectral-representation-and-the-wold-decomposition video=herglotz}

Every autocovariance function of a weakly stationary process has the form

$$\gamma_k = \int_{-\pi}^{\pi} e^{ik\lambda}\, dF(\lambda)$$

for a unique, non-decreasing, bounded **spectral distribution** $F$ on $[-\pi, \pi]$.

- With a density $f$: $\gamma_0 = \int_{-\pi}^{\pi} f(\lambda)\,d\lambda$ splits the variance over frequencies
- A peak near $\lambda_0$: a strong periodic component there

Note:
Herglotz's theorem is the frequency-domain representation. Positive semi-definiteness of the autocovariance function is exactly what forces it to be the Fourier transform of a non-negative measure. When that measure has a density, the density tells you how much of the variance sits at each frequency. A seasonal series shows a peak at its seasonal frequency; a persistent one piles its variance near zero, which the next slide shows for the AR(1).

### The AR(1) spectrum {#ar1-spectrum book=s-stationary-processes-in-l-2-the-spectral-representation-and-the-wold-decomposition}

$f(\lambda) = \sigma_\varepsilon^2 / (2\pi|1 - \phi e^{i\lambda}|^2)$, here $\phi = 0.6$, $\sigma_\varepsilon^2 = 1$:

```mermaid
xychart-beta
  title "AR(1) spectral density, φ = 0.6"
  x-axis "λ / π" [0, 0.08, 0.17, 0.25, 0.33, 0.42, 0.5, 0.58, 0.67, 0.75, 0.83, 0.92, 1]
  y-axis "f(λ)" 0 --> 1.1
  line [0.995, 0.792, 0.496, 0.311, 0.209, 0.152, 0.117, 0.095, 0.081, 0.072, 0.066, 0.063, 0.062]
```

> [!QUESTION] What happens as $\phi \to 1$?
> The mass piles up at $\lambda = 0$: $f(0)$ is 15.9 at $\phi = 0.9$. A persistent AR(1) looks like a slow trend.

Note:
Here is the density for phi equal to 0.6. It is largest at frequency zero, about one, and falls to about 0.06 at the highest frequency. Most of the variance sits at low frequencies, meaning slow swings. Push phi to 0.9 and the density at zero jumps to about 15.9. That is the frequency-domain statement of a sentence from the undergraduate tier: a persistent AR(1) behaves like a slow trend. Keep f at zero in mind; it returns as the long-run variance.

## Wold's decomposition

### Wold's decomposition {#wold book=s-stationary-processes-in-l-2-the-spectral-representation-and-the-wold-decomposition video=wold}

If the one-step prediction error variance $\sigma^2 > 0$, then

$$X_t = \sum_{j=0}^{\infty}\psi_j \varepsilon_{t-j} + V_t, \qquad \psi_0 = 1, \quad \sum_{j}\psi_j^2 < \infty$$

- $\varepsilon_t$: white noise, the one-step innovations
- $V_t$: deterministic, perfectly predictable from the remote past
- Purely non-deterministic iff $V_t \equiv 0$

> [!KEY]
> AR and MA models are truncations of the one representation every purely non-deterministic process admits.

Note:
Wold's theorem is the time-domain representation. Every weakly stationary process with positive prediction error is a square-summable linear filter of its own innovations, plus a part that is perfectly predictable. The shocks are not arbitrary: they are the prediction errors from the projection on the previous slide. The consequence for modelling is structural. Fitting an ARMA model is approximating the Wold filter with a few parameters, not an arbitrary modelling choice.

### Wold's theorem: the proof in four steps {#wold-proof book=d-wold-s-theorem-proved}

Stationarity gives a unitary shift $U$ with $U H_{t-1} = H_t$.

1. **Innovations are orthogonal:** $\varepsilon_s \in H_{t-1} \perp \varepsilon_t$ for $s < t$
2. **Coefficients square-summable:** $\psi_j = \langle X_t, \varepsilon_{t-j}\rangle/\sigma^2$; Bessel gives $\sigma^2\sum_j\psi_j^2 \le \gamma_0$
3. **Remainder orthogonal to every innovation:** $V_t = X_t - \sum_j \psi_j\varepsilon_{t-j}$
4. **Remainder in the remote past:** $V_t \in H_{t-k}$ for all $k$, so $V_t \in H_{-\infty}$

Note:
The proof is short once the shift is unitary, which is where stationarity does all its work. Step one: each innovation is orthogonal to the past, hence to every earlier innovation. Step two: the innovations, rescaled, are orthonormal, so Bessel's inequality bounds the coefficients. Step three: the remainder is orthogonal to past innovations because the Wold sum is a projection onto their span, and to future ones because it lies in the past. Step four: induction pushes the remainder into every past subspace.

### Where Wold's theorem is sharp {#wold-edges book=d-wold-s-theorem-proved}

- **Deterministic yet stationary:** $X_t = A\cos\lambda t + B\sin\lambda t$ obeys $X_t = 2\cos\lambda\,X_{t-1} - X_{t-2}$, so $\sigma^2 = 0$
- **A density is not enough:** band-limited $f$ gives $\int \log f = -\infty$, so $\sigma^2 = 0$ by Kolmogorov-Szegő
- **Uncorrelated is not independent:** $X_t = e_te_{t-1}$ is white noise with correlated squares

> [!QUESTION] Does that last case matter in practice?
> Yes. There $\sqrt n\,\hat\rho_1 \to N(0, 3)$, so the $\pm 1.96/\sqrt n$ band is crossed 25.8% of the time, not 5%.

Note:
Three examples mark the edges. A random-phase cosine is stationary but perfectly predictable from two past values, so the Wold sum is empty. A band-limited process has a spectral density and is still deterministic, by the Kolmogorov-Szegő formula. The third is the one with practical bite: the Wold shocks are only uncorrelated. With X t equal to e t times e t minus one, the usual correlogram band is wrong by a factor of root three, and a simulation confirms about 26% false crossings.

# Limit theorems under dependence

An ergodic law of large numbers, a mixing CLT, and its variance.

Note:
Independence gave us the law of large numbers and the central limit theorem. This section replaces each with a version for dependent data, then faces the practical problem of estimating the limiting variance.

## Ergodicity

### Ergodic processes {#ergodic book=s-ergodic-theorems-replacing-the-law-of-large-numbers video=ergodic}

- A strictly stationary process is a shift-invariant measure on $\mathbb{R}^{\mathbb Z}$
- Invariant set: $T^{-1}A = A$, with $T$ the shift
- **Ergodic:** every invariant set has probability 0 or 1

**Birkhoff.** If the process is stationary and ergodic with $\mathbb{E}|X_t| < \infty$,

$$\bar X_n \xrightarrow{a.s.} \mathbb{E}[X_0]$$

Note:
A single realisation of a dependent process might never explore all the behaviour the process is capable of. Ergodicity rules that out: there is no non-trivial way to split sample paths into distinct long-run behaviours. Under ergodicity, the time average along one path converges almost surely to the ensemble mean. That is the law of large numbers we need for a single long time series, which is all an analyst usually has.

### Birkhoff from the maximal ergodic lemma {#birkhoff-proof book=d-birkhoff-s-theorem-from-the-maximal-ergodic-lemma}

**Lemma.** With $S_k = \sum_{i<k} f\circ T^i$ and $M_n = \max(0, S_1, \dots, S_n)$, $\int_{\{M_n > 0\}} f\,dP \ge 0$.

- Garsia: $f \ge \max_k S_k - M_n\circ T$, then integrate; $T$ preserves $P$
- Theorem: $\limsup$ and $\liminf$ of $S_n/n$ are invariant
- Apply the lemma on $\{\underline f < a < b < \bar f\}$: probability 0
- Limit is $\mathbb{E}[f \mid \mathcal I]$; ergodicity makes it constant

> [!QUESTION] Where did independence go?
> Nowhere: the proof uses only that the shift preserves the law.

Note:
Garsia's proof of the lemma is three lines: compare f with the running maximum shifted by one step, integrate, and use measure preservation. For the theorem, the upper and lower limits of the averages are invariant. On the set where they straddle two rationals, the lemma applied twice gives a contradiction unless the set has probability zero. So the limit exists, and it is the conditional expectation given the invariant sigma-field. Ergodicity enters only at the last line, making that limit a constant.

### Stationary is not ergodic {#not-ergodic book=d-birkhoff-s-theorem-from-the-maximal-ergodic-lemma}

- **Regime mixture:** choose one of two ergodic regimes once, never revisit; $\bar X_n$ converges to a random limit
- **Random-phase cosine:** $A, B \sim N(0,1)$; $n^{-1}\sum X_t \to 0$ but $n^{-1}\sum X_t^2 \to (A^2 + B^2)/2$
- **Maruyama:** a stationary Gaussian process is ergodic iff its spectral measure has no atoms

> [!WARNING]
> One long series from a non-ergodic process tells you about this run, not about the process.

Note:
Two examples show the gap. A process that picks a regime once and stays in it is stationary, but its mean converges to the mean of whichever regime was drawn. The random-phase cosine is subtler: the averages of X look fine, but the averages of X squared converge to a random amplitude. Ergodicity must hold for every function, not only for the identity. For Gaussian processes Maruyama's rule settles it: no atoms in the spectral measure. The cosine has two.

## Mixing and the central limit theorem

### A CLT needs decaying dependence {#mixing-clt book=s-mixing-the-central-limit-theorem-and-the-long-run-variance video=long-run}

**$\alpha$-mixing:** dependence between events $k$ steps apart, $\alpha(k)$, tends to 0.

Under summable mixing coefficients and a moment condition,

$$\sqrt{n}(\bar X_n - \mu) \xrightarrow{d} N(0, \sigma_{LR}^2), \qquad \sigma_{LR}^2 = \gamma_0 + 2\sum_{k=1}^{\infty}\gamma_k$$

- $\sigma_{LR}^2$, the **long-run variance**, equals $2\pi f(0)$
- It is the undergraduate inflation factor times $\gamma_0$

Note:
Ergodicity gives convergence but says nothing about the rate or the shape of the error. For a central limit theorem the dependence must decay, and alpha-mixing measures that decay as the largest gap between joint and product probabilities for events k steps apart. The limiting variance is the long-run variance, the sum of all autocovariances. It is also two pi times the spectral density at zero, tying this slide to the AR(1) spectrum we saw earlier.

### A CLT for linear processes in one paragraph {#linear-clt book=d-a-central-limit-theorem-for-linear-processes}

$X_t = \mu + \sum_j \psi_j\varepsilon_{t-j}$, i.i.d. shocks, $\sum_j j|\psi_j| < \infty$. Beveridge-Nelson:

$$X_t - \mu = \psi(1)\varepsilon_t - (\tilde e_t - \tilde e_{t-1}), \qquad \tilde e_t = \tilde\psi(L)\varepsilon_t$$

- Sum over $t$: the second term telescopes to $\tilde e_n - \tilde e_0$
- i.i.d. CLT on the first term; Slutsky kills the second
- Limit variance $\sigma^2\psi(1)^2 = \sigma_{LR}^2$

> [!QUESTION] What is $\sigma_{LR}^2$ for Bright Springs' AR(1)?
> $\psi(1) = 1/(1-\phi)$, so $4/0.4^2 = 25 = 6.25 \times 4$: process variance times the inflation factor.

Note:
For the linear processes that Wold produces, the proof is a paragraph. Split the filter into its value at one, applied to the shocks, plus a difference of a stationary process. Summing, the difference telescopes, so after dividing by root n it vanishes. The i.i.d. central limit theorem handles the rest. The callout reconnects with the undergraduate worked example: phi 0.6, shock variance 4, long-run variance 25, exactly 6.25 times the inflation factor of 4.

### Where the linear CLT breaks {#linear-clt-edges book=d-a-central-limit-theorem-for-linear-processes}

- **Degenerate:** $X_t = \varepsilon_t - \varepsilon_{t-1}$ has $\psi(1) = 0$; $n\bar X_n = \varepsilon_n - \varepsilon_0$, so the right scale is $n$
- **Long memory:** $\psi_j \sim c\,j^{d-1}$, $0 < d < 1/2$; $\sum|\psi_j| = \infty$
- Then $\operatorname{Var}(\sum_{t \le n} X_t) \sim n^{1+2d}$ and the normalisation is $n^{1/2+d}$
- The conclusion survives under $\sum_j|\psi_j| < \infty$ by truncation

Note:
Two edges. The over-differenced series from the undergraduate tier has long-run variance zero; the theorem still holds, but its limit is a point mass, and the mean converges at rate n rather than root n. Long-memory processes go the other way: coefficients square-summable but not summable, so the long-run variance is infinite and root n is the wrong normalisation. Both cases mean that a standard error computed the usual way is not even of the right order.

## The long-run variance in practice

### Truncation can go negative {#truncation book=s-mixing-the-central-limit-theorem-and-the-long-run-variance video=newey-west}

Take $x = (1, -1, 1, -1)$: $\hat\gamma_0 = 1$, $\hat\gamma_1 = -3/4$.

| Estimator, $L = 1$ | Formula | Value |
|---|---|---|
| Truncated | $\hat\gamma_0 + 2\hat\gamma_1$ | $-1/2$ |
| Bartlett (Newey-West) | $\hat\gamma_0 + 2 \cdot \tfrac12 \hat\gamma_1$ | $1/4$ |

$$\hat\sigma_{LR}^2 = \hat\gamma_0 + 2\sum_{k=1}^{L}\left(1 - \frac{k}{L+1}\right)\hat\gamma_k$$

Note:
Estimating the long-run variance looks like plugging sample autocovariances into the sum up to some cutoff. A four-point series shows why that fails: the truncated estimate is minus a half, a negative variance. The Newey-West estimator downweights higher lags with Bartlett weights, one minus k over L plus one, and here it gives a quarter. The next slide shows the downweighting guarantees a non-negative answer in general, not only in this example.

### Why Bartlett weights cannot go negative {#bartlett-psd book=d-estimating-the-long-run-variance-without-a-negative-answer}

- With divisor $n$, $\hat\Gamma_m = [\hat\gamma_{|i-j|}]$ is positive semi-definite
- $\hat\sigma_{NW}^2 = \mathbf 1^\top \hat\Gamma_{L+1} \mathbf 1/(L+1) \ge 0$
- Bias about $-(L+1)^{-1}\sum_k |k|\gamma_k$; variance grows like $L/n$
- Andrews' rate: $L \propto n^{1/3}$

> [!QUESTION] So how do I pick $L$?
> No universally safe value exists; only $L \to \infty$, $L/n \to 0$ is guaranteed. Fixed-$b$ asymptotics give better test size.

Note:
The proof is a single quadratic form. With divisor n, the sample autocovariance matrix is n inverse Y Y transpose, so it is positive semi-definite. The Bartlett estimator is that matrix sandwiched between vectors of ones, divided by L plus one: the variance of a moving sum, which cannot be negative. Positivity is not consistency, though. Balancing bias against variance gives a bandwidth growing like n to the one third, and Kiefer and Vogelsang's fixed-b approach gives tests with size closer to nominal.

# Unit roots and cointegration

When the central limit theorem does not apply.

Note:
At phi equal to one, everything in the previous section fails: the variance grows with time and no mixing condition holds. This section derives the limit that replaces the normal, then shows when two wandering series are genuinely linked.

### The Dickey-Fuller limit {#dickey-fuller book=d-the-dickey-fuller-limit-derived video=unit-root}

$X_t = X_{t-1} + \varepsilon_t$, $X_0 = 0$, $\hat\phi = \sum X_{t-1}X_t / \sum X_{t-1}^2$. Then

$$n(\hat\phi - 1) \xrightarrow{d} \frac{W(1)^2 - 1}{2\int_0^1 W(r)^2\,dr}$$

- Numerator: $\sum X_{t-1}\varepsilon_t = \tfrac12(X_n^2 - \sum \varepsilon_t^2)$
- Denominator: $n^{-2}\sigma^{-2}\sum X_{t-1}^2 = \int_0^1 W_n^2$; Donsker plus continuous mapping
- Joint convergence: both are functionals of one partial-sum process

Note:
Under a unit root the least-squares estimator converges to a ratio of Brownian functionals, not to a normal. Squaring the recursion turns the numerator into half of X n squared minus the sum of squared shocks, which the ordinary central limit theorem and law of large numbers handle. The denominator is exactly the integral of a rescaled step function, and Donsker's theorem with the continuous mapping theorem sends it to the integral of W squared. Both come from the same process, so they converge jointly.

### What the limit looks like {#df-critical book=d-the-dickey-fuller-limit-derived}

Rate $n$, not $\sqrt n$: **superconsistency**. The limit is skewed: $P(\hat\phi < 1) \to P(\chi^2_1 < 1) = 0.683$.

```mermaid
xychart-beta
  title "Size of the 5% critical value of the t-statistic"
  x-axis ["Normal table", "DF, no intercept", "DF, intercept"]
  y-axis "Absolute critical value" 0 --> 3
  bar [1.645, 1.95, 2.86]
```

> [!QUESTION] Why rate $n$?
> A random walk's variance grows with $t$, so $\sum X_{t-1}^2$ grows like $n^2$.

Note:
Two features distinguish the limit. The rate is n: the regressor's variance grows over time, so information accumulates at rate n squared. And the distribution is skewed to the left; about 68% of the time the estimate falls below one even when the truth is exactly one. The critical values reflect that. The 5% value of the t-statistic is minus 1.95 without an intercept and about minus 2.86 with one, against minus 1.645 from the normal table. Using the normal table over-rejects the unit root.

### Cointegration {#cointegration book=s-unit-roots-cointegration-and-non-standard-limits video=cointegration}

$X_t$, $Y_t$ each have a unit root, but $X_t - \beta Y_t$ is stationary.

```mermaid
flowchart TD
  A["Two unit-root series"] --> B["Regress X on Y"]
  B --> C{"Residuals stationary?"}
  C -->|Yes| D["Cointegrated: a stable long-run link"]
  C -->|No| E["Spurious regression"]
```

> [!QUESTION] Is the Engle-Granger residual test an ordinary unit-root test?
> No. β is estimated, so the residual test has its own non-standard critical values.

Note:
Two series can each wander without settling and still move together, because they share a single stochastic trend. Then some linear combination is stationary, and that is cointegration. The Engle-Granger framework regresses one on the other and tests the residuals for stationarity. This is the formal answer to the undergraduate spurious-regression warning: the same regression is spurious in general but estimates a real long-run relationship when the series are cointegrated.

# Sequential analysis

Tests that decide as the data arrive.

Note:
Every test so far, including the school tier's control chart, fixes a sample size or schedule in advance. This section builds tests that look after every observation and stop when the evidence is enough.

## The sequential probability ratio test

### Wald's sequential probability ratio test {#sprt book=s-sequential-analysis-the-sequential-probability-ratio-test-and-cusum video=sprt}

Test $H_0: \theta = \theta_0$ against $H_1: \theta = \theta_1$; after each observation,

$$\Lambda_n = \prod_{i=1}^{n} \frac{f(x_i \mid \theta_1)}{f(x_i \mid \theta_0)}$$

- Continue while $B < \Lambda_n < A$
- Reject $H_0$ at $\Lambda_n \ge A \approx (1-\beta)/\alpha$
- Accept $H_0$ at $\Lambda_n \le B \approx \beta/(1-\alpha)$

> [!QUESTION] Are the boundaries exact?
> Conservative in total: Wald's inequalities give $\alpha' + \beta' \le \alpha + \beta$.

Note:
The SPRT computes the likelihood ratio after every observation and keeps sampling while it sits between two boundaries. The boundaries come from Wald's inequalities, a change-of-measure argument on the stopping event. Ignoring the overshoot of the boundary, they hit the target error rates; with overshoot, the total error is no larger than intended, although one rate alone can exceed its target slightly. Next, how much sampling the SPRT saves.

### How many observations does it save? {#sprt-efficiency book=d-wald-s-inequalities-wald-s-identity-and-the-run-length-of-cusum video=sprt-efficiency}

$N(0,1)$ against $N(1,1)$, $\alpha = \beta = 0.05$, so $A = 19$:

```mermaid
xychart-beta
  title "Expected sample size under either hypothesis"
  x-axis ["Fixed z-test", "SPRT, Wald approx", "SPRT, simulated"]
  y-axis "Observations" 0 --> 12
  bar [11, 5.3, 6.9]
```

Simulated error rates: 0.029 each. **Wald-Wolfowitz:** no test with error rates as small has a smaller expected sample size under either hypothesis.

Note:
Wald's identity, expected stopped sum equals expected stopping time times expected increment, gives the approximation 5.3. The fixed-sample z-test needs 11. A simulation with 40,000 runs gives 6.9, larger than the approximation because the overshoot is not negligible, and error rates of 0.029, better than the 0.05 targeted. So the SPRT uses about 37% fewer observations with smaller errors. The Wald-Wolfowitz proof shows the SPRT is a Bayes rule for some prior and sampling cost, so nothing can beat it under both hypotheses.

## Change detection

### CUSUM: detecting a shift {#cusum book=s-sequential-analysis-the-sequential-probability-ratio-test-and-cusum video=cusum}

$$S_n = \max(0,\; S_{n-1} + (X_n - \mu_0) - k)$$

- Reference value $k$: about half the shift worth detecting
- Signal when $S_n > h$; $h$ sets the **average run length** (ARL) between false alarms
- With $Z_i = X_i - \mu_0 - k$: $S_n = \max_{1 \le j \le n+1} \sum_{i=j}^n Z_i$, a maximum of SPRTs over the change time

> [!QUESTION] Why not a three-sigma chart?
> It flags a large shift at once but is slow on a small persistent one. CUSUM accumulates small deviations.

Note:
CUSUM adapts the SPRT to detecting a change at an unknown time. The statistic adds each excess over target, less a reference value, and resets at zero. Unrolling the recursion shows it is the largest log likelihood ratio over all possible change points, so it is the generalised likelihood ratio for a change. This is the formal object the school tier's control chart approximated, and it is tuned through k and h to a chosen trade-off.

### The run-length trade-off {#cusum-arl book=d-wald-s-inequalities-wald-s-identity-and-the-run-length-of-cusum}

Normal mean shift of size $\delta = 1$, simulated:

| Threshold $h$ | ARL, no shift | Lorden bound $e^h$ | Detection delay |
|---|---|---|---|
| 3 | 119 | 20 | 6.4 |
| 4 | 342 | 55 | 8.4 |

- Lorden: worst-case delay at least about $\log\gamma/\mathrm{KL}$ for false-alarm ARL $\gamma$
- CUSUM attains it; Moustakides: exactly optimal at every $\gamma$

Note:
Raising the threshold from 3 to 4 nearly triples the run length between false alarms, from 119 to 342, at the cost of two more observations of delay when a real shift happens. Lorden's bound, e to the h, is loose but of the right order, and the delays sit close to h over the Kullback-Leibler divergence, 6 and 8. CUSUM attains Lorden's asymptotic lower bound on worst-case delay, and Moustakides proved it exactly optimal for every false-alarm level.

# Summary

Where the conditions bite, and what to keep.

Note:
We close with the conditions each theorem needs, a comparison of independent and dependent tools, and what the research tier picks up.

### Where the conditions bite {#where-bite book=s-where-the-conditions-bite video=where-bite}

- **Stationary is not ergodic:** a regime chosen once gives a random limit
- **Slow mixing:** ARFIMA long memory makes $\sigma_{LR}^2$ infinite
- **Bandwidth:** too small understates $\sigma_{LR}^2$; too large adds noise
- **Near the unit root:** $\phi = 0.98$ and a random walk are hard to tell apart; local-to-unity $\phi_n = 1 - c/n$
- **SPRT optimality:** only for simple-versus-simple hypotheses

Note:
Each theorem has a condition that bites. Ergodicity is extra to stationarity. Long memory breaks the root-n rate and the Newey-West estimator. The bandwidth choice reintroduces the undergraduate problem if L is too small. Unit-root tests have low power near the boundary, made precise by local-to-unity asymptotics, where every value of c gives its own non-standard limit. And the SPRT's clean optimality does not carry over to composite hypotheses.

### From independent tools to dependent ones {#comparison}

The following table pairs each independent-data tool with its replacement.

| Question | Under independence | Under dependence |
|---|---|---|
| Representation | i.i.d. draws | Wold: filter of innovations |
| Law of large numbers | Kolmogorov SLLN | Birkhoff, needs ergodicity |
| Central limit theorem | Variance $\gamma_0$ | Mixing CLT, variance $\sigma_{LR}^2$ |
| Variance estimate | $s^2$ | Newey-West, bandwidth $L$ |
| Testing $\phi = 1$ | t table | Dickey-Fuller tables |
| Fixed versus sequential | Fixed $n$ | SPRT, CUSUM |

Note:
This table is the session on one page. Read across each row: the left column is what earlier chapters used, the right is what replaces it once observations depend on each other. Ask the room which row affects their work. For most analysts it is the variance estimate: any standard error on time-ordered data should be a long-run variance estimate, with a stated bandwidth.

### Key results to remember {#key-results}

- Prediction is projection; Wold writes $X_t$ as a filter of innovations
- Herglotz: $\gamma_k$ is the Fourier transform of a spectral measure
- Birkhoff: ergodicity replaces independence in the law of large numbers
- $\sigma_{LR}^2 = \gamma_0 + 2\sum_k\gamma_k = 2\pi f(0)$; estimate with Bartlett weights
- At a unit root: rate $n$, Brownian functional limits
- SPRT minimises expected sample size (simple hypotheses); CUSUM is optimal under Lorden's criterion

Note:
Six results carry the session. The first two are representation: what a stationary process is. The next two are inference for a mean under dependence. The fifth is the exception, where the central limit theorem fails and its replacement is a Brownian functional. The last is sequential: decide as the data arrive, with optimality guarantees for simple hypotheses.

### What comes next {#whats-next book=s-stepping-up video=where-next}

- This tier assumed you could name $\theta_1$ or the shift size in advance
- The research tier: monitoring with no fixed alternative and no fixed sample size
- Guarantees that hold no matter when, or how often, you look
- Next chapter, *Statistics inside language models*: where these ideas went once machines took over the estimating

> [!QUESTION] Can a false-alarm guarantee survive peeking at every observation?
> Yes, with confidence sequences and e-processes, the research tier's subject.

Note:
Wald's optimality needed a named alternative. The research tier asks what happens when a monitoring system cannot commit to one: unknown alternative, no fixed sample size even implicitly, and a false-alarm guarantee that holds however often you check. It also follows exchangeability broken by time into model predictions under drift. The book's last chapter then asks where all these ideas went once machines started doing most of the estimating. Thank the room and take questions.
