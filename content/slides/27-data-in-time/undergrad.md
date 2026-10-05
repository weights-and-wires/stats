---
title: Data in time
subtitle: Dependence, stationarity, and what it costs
notes: |
  Every standard error you have computed so far leaned on one assumption: the observations were independent. Data that arrive in order break that assumption by construction. Today we measure exactly what the break costs, build the simplest models of dependence, and see a regression that looks significant between two series with nothing in common.
---

# Introduction

What independence was doing for you, and what happens without it.

Note:
We start from a bottling line, recall the identity that every standard error rested on, and lay out the session.

### A hundred readings, how much information? {#hundred-readings book=s-what-you-already-know}

- Bright Springs logs its fill deviation from target every hour
- After 100 hours: $\bar x$ and a standard error $s/\sqrt{100}$
- Consecutive hours share a valve setting, a temperature, a batch of caps

> [!KEY]
> If neighbouring readings resemble each other, 100 readings carry less information than 100 independent ones.

Note:
Picture a bottling line's hourly fill deviations from target. A quality engineer collects a hundred of them and reports a mean with the usual standard error. But hour 37 and hour 38 share the same valve, the same room temperature, often the same batch of caps. They are not independent draws. Ask the room: is the standard error too big or too small? By the end of the first section we can answer with a number: here it is too small by a factor of two.

### What you already know {#already-know book=s-what-you-already-know}

$$\operatorname{Var}\Big(\sum_i X_i\Big) = \sum_i \operatorname{Var}(X_i) + 2\sum_{i<j}\operatorname{Cov}(X_i, X_j)$$

- $\operatorname{Var}(\bar X) = \sigma^2/n$ came from setting every covariance to zero
- Correlation standardises a covariance to $[-1, 1]$
- The law of large numbers replaced an average with a fixed limit

> [!QUESTION] So the earlier formulas were wrong?
> No. They were right for independent data. Keep every covariance term and you get today's formulas.

Note:
This identity is the hinge of the session. Every earlier chapter used it with independence, which made the whole covariance sum vanish and left sigma squared over n. Nothing in the identity needs independence. Today we keep the covariance terms, organise them by how far apart in time the two observations are, and see what they add up to.

### The road ahead {#roadmap}

The session builds from the cost of dependence to forecasting.

```mermaid
flowchart LR
  A["Cost of dependence"] --> B["Stationarity and ACF"]
  B --> C["AR and MA models"]
  C --> D["Trends and spurious regression"]
  D --> E["Forecasting"]
  E --> F["Worked example"]
```

Note:
Here is the plan. First, how much positive autocorrelation inflates the variance of a mean. Second, the condition, stationarity, under which a series can be analysed at all, and the correlogram that diagnoses it. Third, the two simplest models of dependence. Fourth, trends, and the regression trap they set. Fifth, forecasts whose intervals widen honestly. We finish on Bright Springs' numbers.

# The cost of dependence

Keep the covariance terms and count them.

Note:
This section derives the variance of a mean when observations are correlated, then turns it into one practical number, the effective sample size.

## The variance of a mean

### The covariance grid {#covariance-grid book=d-deriving-the-variance-of-a-mean-under-dependence video=covariance-grid}

Write $\gamma_k = \operatorname{Cov}(X_t, X_{t+k})$, the **autocovariance at lag $k$**, and $\rho_k = \gamma_k/\gamma_0$.

| | $X_1$ | $X_2$ | $X_3$ | $X_4$ |
|---|---|---|---|---|
| $X_1$ | $\gamma_0$ | $\gamma_1$ | $\gamma_2$ | $\gamma_3$ |
| $X_2$ | $\gamma_1$ | $\gamma_0$ | $\gamma_1$ | $\gamma_2$ |
| $X_3$ | $\gamma_2$ | $\gamma_1$ | $\gamma_0$ | $\gamma_1$ |
| $X_4$ | $\gamma_3$ | $\gamma_2$ | $\gamma_1$ | $\gamma_0$ |

- $\operatorname{Var}(\sum X_t)$ is the sum of every cell
- Each diagonal is constant: $n - k$ cells hold $\gamma_k$ on each side

Note:
The variance of a sum is the sum of every entry of the covariance matrix. Suppose the covariance between two readings depends only on how far apart they are. Then the matrix is constant along each diagonal. The main diagonal has n copies of gamma zero. The diagonals at distance k have n minus k copies of gamma k, once above and once below. Independence wipes out everything off the diagonal; dependence keeps it.

### The variance of a mean, with dependence {#variance-of-mean book=s-why-independence-fails-and-what-it-costs video=variance-of-mean}

Sum the grid and divide by $n^2$:

$$\operatorname{Var}(\bar X) = \frac{\sigma^2}{n}\left[1 + 2\sum_{k=1}^{n-1}\left(1 - \frac{k}{n}\right)\rho_k\right]$$

- Every $\rho_k = 0$: the bracket is 1 and you recover $\sigma^2/n$
- Positive $\rho_k$: the bracket exceeds 1
- $1 - k/n$ is the fraction of pairs at lag $k$

> [!WARNING]
> The independent formula then understates the variance and overstates what you know.

Note:
Collect the grid: n gamma zero, plus twice the sum of n minus k times gamma k. Divide by n squared and factor out sigma squared over n, and this is the formula. Stress the reading. With positive autocorrelation, which is the usual case for things measured close together in time, the bracket is bigger than one. A standard error that ignores it is too small, and every interval and p-value built on it is overconfident.

## Effective sample size

### Effective sample size {#effective-n book=s-why-independence-fails-and-what-it-costs}

$$n_{\text{eff}} \approx \frac{n}{1 + 2\sum_{k=1}^{\infty}\rho_k}, \qquad \text{AR(1): } 1 + 2\sum_k \phi^k = \frac{1+\phi}{1-\phi}$$

```mermaid
xychart-beta
  title "Inflation factor, AR(1) with ρₖ = φᵏ"
  x-axis "φ" [0, 0.2, 0.4, 0.6, 0.8, 0.9]
  y-axis "Factor" 0 --> 20
  bar [1, 1.5, 2.33, 4, 9, 19]
```

> [!QUESTION] Does dependence always cost?
> No. At $\phi = -0.5$ the factor is $1/3$, so $n_{\text{eff}} \approx 3n$.

Note:
The effective sample size is the number of independent readings that would carry the same information as your n dependent ones. For a process whose autocorrelations decay like phi to the k, the bracket sums to one plus phi over one minus phi. At phi equal to 0.6 the factor is 4; at 0.9 it is 19, so a thousand readings are worth about fifty. The callout is a point people find surprising: a series that alternates around its mean cancels its own errors, and its mean is more precise than an independent sample's.

### When correlation never decays {#never-decays book=d-deriving-the-variance-of-a-mean-under-dependence}

Every reading shares one random level $Z$: $X_t = Z + e_t$, with $\operatorname{Var}(Z) = c\sigma^2$.

$$\rho_k = c \text{ for all } k \ge 1, \qquad \operatorname{Var}(\bar X) = \sigma^2\left[c + \frac{1-c}{n}\right] \to c\,\sigma^2$$

- The variance of the mean never reaches zero
- $\bar X \to \mu + Z$, the level of this run, not $\mu$
- The formula needs $\sum_k |\rho_k| < \infty$

> [!QUESTION] Where would I meet this?
> A line recalibrated once per shift. No amount of within-shift sampling reveals that shift's offset.

Note:
Here is dependence at its worst. If every reading shares one random offset, every pair is correlated by the same amount, however far apart. The variance of the mean tends to c sigma squared, not to zero, and the sample mean converges to this run's level rather than the true mean. The law of large numbers has failed. This is why the effective-sample-size formula needs the autocorrelations to be summable, and it motivates the next section: we need conditions on how the series behaves over time.

# Stationarity and the correlogram

The condition that makes a series analysable, and the plot that checks it.

Note:
The variance formula needed the series' behaviour not to drift with time. This section names that condition and builds the diagnostic plot every time-series analysis starts with.

### Strict and weak stationarity {#stationarity book=s-stationarity-weak-and-strict video=stationarity}

**Strict:** shifting every time index by $h$ leaves every joint distribution unchanged.

**Weak** (covariance stationary): for every $t$,

- $\mathbb{E}[X_t] = \mu$, constant
- $\operatorname{Var}(X_t) = \gamma_0$, finite and constant
- $\operatorname{Cov}(X_t, X_{t+k}) = \gamma_k$ depends on $k$ only

> [!QUESTION] Why work with the weaker one?
> Means and covariances are all the variance formula uses, and they can be checked from data.

Note:
Strict stationarity asks for every joint distribution to be unchanged by a time shift, which is a strong requirement and impossible to verify from one series. Weak stationarity asks only for the first two moments: a constant mean, a constant finite variance, and covariances that depend only on the lag. That is exactly what the covariance grid needed to have constant diagonals, and it is what every model in the rest of the session assumes.

### The autocorrelation function {#acf book=s-the-autocorrelation-function-and-the-correlogram video=correlogram}

The ACF is $\rho_0 = 1, \rho_1, \rho_2, \dots$, estimated by

$$\hat\rho_k = \frac{\sum_{t=1}^{n-k}(x_t - \bar x)(x_{t+k} - \bar x)}{\sum_{t=1}^{n}(x_t - \bar x)^2}$$

- Plot $\hat\rho_k$ against $k$: the **correlogram**
- Reference band for independence: $\pm 1.96/\sqrt n$, so $\pm 0.196$ at $n = 100$

> [!QUESTION] What does the band test?
> Independence, lag by lag. About one lag in twenty crosses it by chance.

Note:
The sample autocorrelation at lag k compares the series with a copy of itself shifted k steps. Plot those against the lag and you have the correlogram. The usual band comes from the fact that, for independent data, each estimate is roughly normal with variance one over n. Stress what the band is for: it tests independence, not whether a particular model fits, and with twenty lags you expect about one false crossing.

### Reading a correlogram {#read-correlogram book=s-the-autocorrelation-function-and-the-correlogram}

The shape of the correlogram points to what is going on:

```mermaid
flowchart TD
  A["Sample ACF"] --> B["Decays quickly"]
  A --> C["Decays slowly, almost linearly"]
  A --> D["Spikes at a fixed lag"]
  B --> E["Short-range dependence"]
  C --> F["Strong dependence or an unremoved trend"]
  D --> G["Seasonal pattern at that period"]
```

Note:
Three shapes cover most cases. Fast decay suggests short-range dependence, the kind the AR and MA models handle. Slow, almost linear decay is the signature of a trend left in: a pure linear trend of length 100 has sample autocorrelation 0.97 at lag 1 and still 0.70 at lag 10. Spikes at lag 12 in monthly data, or lag 7 in daily data, point to a season. Next we write down models that produce the first shape.

# AR and MA models

The two simplest ways to build dependence from independent shocks.

Note:
We build the first-order autoregressive model, derive its variance and autocorrelations, then contrast it with the moving-average model, whose correlogram looks completely different.

## The AR(1) process

### Each value built from the last {#ar-one book=s-autoregressive-and-moving-average-models video=ar-one}

$$X_t = \phi X_{t-1} + \varepsilon_t, \qquad \varepsilon_t \text{ i.i.d., mean } 0, \text{ variance } \sigma_\varepsilon^2$$

Substitute the recursion into itself:

$$X_t = \sum_{j=0}^{\infty} \phi^j \varepsilon_{t-j}$$

- Finite variance, hence stationary, only when $|\phi| < 1$
- At $\phi = 1$: a random walk, not stationary at all

Note:
The first-order autoregressive model says each value is a fraction phi of the previous one, plus a fresh shock that the past cannot predict. Unroll it and each value is a weighted sum of every past shock, with weights phi to the j. That sum has a finite variance only when the weights shrink, so the absolute value of phi must be below one. At phi equal to one the weights never shrink: that is the random walk, which returns in the trends section.

### Variance and autocorrelations {#ar-moments book=d-the-ar-1-process-from-four-directions}

**Variance.** Stationarity gives $\gamma_0 = \phi^2\gamma_0 + \sigma_\varepsilon^2$.

**Autocorrelations (Yule-Walker).** Multiply by $X_{t-k}$ and take expectations: $\gamma_k = \phi\gamma_{k-1}$.

$$\operatorname{Var}(X_t) = \frac{\sigma_\varepsilon^2}{1 - \phi^2}, \qquad \rho_k = \phi^k$$

- $\hat\phi = \hat\rho_1$ is a natural estimator
- Its standard error is about $\sqrt{(1-\phi^2)/n}$: 0.08 at $\phi = 0.6$, $n = 100$

Note:
Two derivations, each one line. For the variance, take variances of both sides; the shock is uncorrelated with the previous value, so gamma zero equals phi squared gamma zero plus the shock variance. A variance must be positive, which forces phi squared below one, the stationarity condition by a second route. For the autocorrelations, multiply by an earlier value and take expectations; the shock term vanishes, leaving gamma k equal to phi times gamma k minus one. So the autocorrelation decays geometrically at rate phi.

## The MA(1) process

### Decay against cut-off {#ar-vs-ma book=s-autoregressive-and-moving-average-models video=ar-vs-ma}

MA(1): $X_t = \varepsilon_t + \theta\varepsilon_{t-1}$, stationary for every $\theta$, with $\rho_1 = \theta/(1+\theta^2)$ and $\rho_k = 0$ for $k \ge 2$.

```mermaid
xychart-beta
  title "ACF: AR(1) φ = 0.6 line, MA(1) θ = 0.6 bars"
  x-axis "Lag k" [1, 2, 3, 4, 5, 6]
  y-axis "ρₖ" 0 --> 0.7
  line [0.6, 0.36, 0.216, 0.13, 0.078, 0.047]
  bar [0.441, 0, 0, 0, 0, 0]
```

Note:
The moving-average model is built the other way round: each value is the current shock plus a fraction of the previous one. Two values more than one step apart share no shock, so the autocorrelation is exactly zero beyond lag 1. Compare the shapes. The AR(1) line decays geometrically and never quite reaches zero. The MA(1) bar is 0.44 at lag 1 and then cuts off. That contrast is how a correlogram tells the two apart.

### Identifying the order {#identify-order book=d-identifying-the-order-of-a-model}

The ACF and the partial autocorrelation function (PACF) mirror each other:

| Model | ACF | PACF |
|---|---|---|
| AR($p$) | Decays | Cuts off after lag $p$ |
| MA($q$) | Cuts off after lag $q$ | Decays |

- Fit, then check residuals: Ljung-Box $Q$ on $h - p - q$ degrees of freedom
- Combining both gives ARMA models; Chatfield takes fitting further

> [!QUESTION] Could $\hat\rho_1 = 0.7$ with a sharp cut-off be an MA(1)?
> No. $1 + \theta^2 \ge 2|\theta|$, so an MA(1) has $|\rho_1| \le 1/2$.

Note:
The PACF at lag k is the last coefficient when you fit an AR of order k; it measures the correlation between values k apart after removing the effect of those in between. An AR of order p has a PACF that cuts off at p, the mirror of the MA's ACF. After fitting, the residuals should look like white noise, and the Ljung-Box statistic pools the first h lags into one test. The callout gives a quick sanity check that rules out an MA(1) in seconds.

# Trends and spurious regression

Removing a trend, and the regression that fools everyone.

Note:
A series with a trend is not stationary, so none of the tools so far apply until the trend is dealt with. This section shows how, and what goes wrong if you skip it.

### Differencing {#differencing book=s-differencing-to-remove-a-trend video=differencing}

$\nabla X_t = X_t - X_{t-1}$ often restores stationarity.

| Trend type | Model | After differencing |
|---|---|---|
| Stochastic | $X_t = \delta + X_{t-1} + \varepsilon_t$ | $\delta + \varepsilon_t$ |
| Deterministic | $X_t = \alpha + \beta t + \varepsilon_t$ | $\beta + \varepsilon_t - \varepsilon_{t-1}$ |

> [!QUESTION] How do I know I differenced once too often?
> Check $\hat\rho_1$ of the differenced series: near 0 suggests a unit root removed; near $-0.5$ means you manufactured an MA(1).

Note:
Differencing subtracts each value from the next. A random walk with drift differences to a constant plus noise, which is stationary: the unit root has been removed. A deterministic linear trend also differences to something stationary, but for a different reason, and it leaves an MA(1) with theta equal to minus one, whose lag-1 autocorrelation is exactly minus a half. The distinction matters for forecasting, because a random walk's future is not pinned to any fitted line.

### Two unrelated random walks {#spurious book=s-spurious-regression-between-two-independent-random-walks video=spurious}

- Generate $X$ and $Y$: two independent random walks of length 100
- Regress $Y$ on $X$ and test $H_0: \beta = 0$ at 5%
- No relationship exists, so the test should reject 5% of the time

> [!WARNING]
> The residuals inherit the walks' wandering. They are non-stationary, so the t-distribution used to judge significance does not apply.

Note:
Here is the chapter's most practical warning, first shown by Granger and Newbold. Take two random walks generated completely separately and regress one on the other. Classical theory says a slope of zero should be usual and the t-test should reject at about its nominal rate. Ask the room to guess the rejection rate before you show the next slide. The mechanism is in the warning: least squares assumed stationary, weakly dependent errors, and these errors are neither.

### The simulation result {#spurious-result book=d-two-computations-to-run}

5,000 pairs of independent random walks, $n = 100$:

```mermaid
xychart-beta
  title "Rejection rate of slope = 0 at 5%"
  x-axis ["Levels", "Differences", "Nominal"]
  y-axis "Percent rejected" 0 --> 80
  bar [76, 4.8, 5]
```

Median $R^2$ in levels: 0.18.

> [!QUESTION] How do I catch this at work?
> Check the residuals: Durbin-Watson near 0, or a slowly decaying ACF. Difference and refit.

Note:
In levels, the regression declares a significant relationship 76% of the time, against a nominal 5%, and the median R squared is 0.18 for two series with nothing in common. After differencing, the rejection rate returns to 4.8%. Durbin-Watson is roughly two times one minus the lag-1 residual autocorrelation, so a value near zero flags the problem. Any strong-looking regression between two trending series is not evidence until the residuals are stationary.

# Forecasting

Weighted averages of the past, and intervals that widen.

Note:
Dependence is a cost for estimating a mean, but it is the whole reason forecasting works. This section builds the simplest forecast and shows how its uncertainty grows with the horizon.

### Simple exponential smoothing {#ses book=s-exponential-smoothing-and-forecasting-with-intervals-that-widen video=smoothing}

$$\hat X_{t+1} = \alpha X_t + (1 - \alpha)\hat X_t, \qquad 0 < \alpha < 1$$

```mermaid
xychart-beta
  title "Weights α(1 − α)ʲ on past values, α = 0.3"
  x-axis "Steps back j" [0, 1, 2, 3, 4, 5]
  y-axis "Weight" 0 --> 0.35
  bar [0.3, 0.21, 0.147, 0.103, 0.072, 0.05]
```

Recent values count most; old ones never vanish entirely.

Note:
The forecast is a weighted average of the latest observation and the latest forecast. Unroll the recursion and every past observation gets a weight of alpha times one minus alpha to the j, decaying geometrically into the past. A large alpha reacts fast and forgets fast; a small alpha smooths heavily. The next slide shows this is more than a sensible-looking recipe.

### Smoothing is a model's forecast {#ses-model book=d-exponential-smoothing-as-the-forecast-of-a-model}

If $X_t - X_{t-1} = \varepsilon_t + \theta\varepsilon_{t-1}$ with $-1 < \theta < 0$, the best forecast is

$$\hat X_{t+1} = (1+\theta)X_t - \theta\hat X_t, \qquad \alpha = 1 + \theta$$

- $\alpha = 1$: forecast the last value, optimal for a random walk
- $\alpha \to 0$: forecast the long-run average, optimal for noise around a fixed mean

> [!QUESTION] When should I trust exponential smoothing?
> When the series behaves like a wandering level observed with noise, the ARIMA(0,1,1) model it is optimal for.

Note:
Write the ARIMA(0,1,1) model one step ahead. The next shock is unpredictable, and the current shock is the one-step forecast error. Substitute, and the smoothing recursion falls out with alpha equal to one plus theta. So fitting alpha by minimising squared one-step errors is least-squares estimation of theta. The two extremes of alpha recover the random walk and independent noise. Knowing the model tells you when the method is the right one.

### Forecast intervals widen {#widening book=s-exponential-smoothing-and-forecasting-with-intervals-that-widen video=widening}

AR(1), $\phi = 0.6$, $\sigma_\varepsilon^2 = 4$: the $h$-step error variance is $\sigma_\varepsilon^2(1-\phi^{2h})/(1-\phi^2)$.

```mermaid
xychart-beta
  title "h-step forecast error variance"
  x-axis "Horizon h" [1, 2, 3, 4, 5, 6, 7, 8]
  y-axis "Variance" 0 --> 7
  line [4.00, 5.44, 5.96, 6.15, 6.21, 6.24, 6.25, 6.25]
```

> [!QUESTION] Does it keep growing?
> Not for a stationary AR(1): it levels off at 6.25. With a unit root it grows without limit, like $h$.

Note:
One step ahead, the error variance is the shock variance, 4, and the 95% half-width is 3.92. Two steps out it is 5.44; by five steps it is 6.21, almost the process's own variance of 6.25, with a half-width of 4.89. The forecast has nearly forgotten the last reading. A stationary series is pulled back to its mean, so uncertainty saturates. For the smoothing model, which has a unit root, the variance grows linearly in h, so the interval widens like root h. A fixed-width interval describes neither honestly.

# The worked example

Bright Springs' fill deviations as an AR(1), and the assumptions behind it.

Note:
We put the pieces together on one model, check the answer by simulation, and list the assumptions that every formula today needed.

### The model and its effective sample size {#worked-neff book=s-a-worked-example video=worked-example}

Hourly fill deviations: AR(1) with $\phi = 0.6$, $\sigma_\varepsilon^2 = 4$.

**Step 1.** $\operatorname{Var}(X_t) = 4/(1 - 0.36) = 6.25$

**Step 2.** $\rho_1 = 0.6$, $\rho_2 = 0.36$, $\rho_k = 0.6^k$

**Step 3.** Inflation factor:

$$1 + 2\sum_{k=1}^{\infty} 0.6^k = 1 + 2 \times \frac{0.6}{0.4} = 4$$

**Step 4.** For $n = 100$: $n_{\text{eff}} \approx 100/4 = 25$. Naive SE $\sqrt{6.25/100} = 0.25$; honest SE $0.5$.

> [!QUESTION] Is the infinite sum accurate for $n = 100$?
> Yes. The exact finite-$n$ factor is 3.925, so $n_{\text{eff}} = 25.5$.

Note:
Bright Springs models its hourly deviations from the 500 millilitre target as an AR(1) with phi 0.6 and shock variance 4. Step one: the process variance is 4 over 0.64, which is 6.25. Step two: the autocorrelations are 0.6, 0.36, and in general 0.6 to the k. Step three: the bracket from the first section, with the geometric sum as an approximation for a long series, comes to 4. Step four: a hundred dependent readings carry as much information about the mean as 25 independent ones. The naive standard error is 0.25; the honest one is 0.5. That answers the opening question: too small by a factor of two.

### Checking by simulation {#worked-check book=s-a-worked-example video=worked-check}

- Simulate 4,000 series of 100 readings from this AR(1)
- Record each series' mean
- Independent formula predicts their SD: 0.25
- Simulated SD: about 0.5, as the effective sample size says

> [!TIP]
> When a formula's assumptions are in doubt, simulate the process and compare.

Note:
A simulation checks the arithmetic. Generate four thousand series of a hundred readings from this model and record each series' mean. If the readings were independent, those means would spread with a standard deviation of 0.25. They spread about twice as wide, close to 0.5. That habit, simulating the process you believe in and comparing, is worth keeping for any formula whose assumptions you are not sure of.

### Assumptions and when they fail {#assumptions book=s-assumptions-and-when-they-fail video=assumptions}

- **Weak stationarity:** a trend or season needs removing first
- **$|\phi| < 1$:** at $\phi = 1$, variance grows with $t$ and t-tests fail
- **White-noise errors:** autocorrelated residuals mean the model is under-specified
- **Finite variance:** heavy-tailed shocks break every variance formula
- **Constant variance:** volatile series, like many financial returns, need other models

Note:
Five assumptions carried the session. Weak stationarity first: an ACF or an AR fit means nothing on a series with a trend. Second, phi below one in absolute value; at one, the usual t-statistic has no normal or t limit, which is exactly what spurious regression exploits. Third, the shocks themselves must be uncorrelated, so always look at the residual correlogram. Fourth and fifth, finite and constant variance. A series whose spread grows and shrinks is not weakly stationary even if its mean looks stable.

# Summary

What to keep, and where the formal story goes.

Note:
We close with the key ideas, the formulas, a diagnostic workflow, and what the postgraduate tier and the next chapter pick up.

### Key ideas {#key-ideas}

- Positive autocorrelation inflates $\operatorname{Var}(\bar X)$ beyond $\sigma^2/n$
- Weak stationarity: constant mean and variance, covariance depends on lag only
- AR(1) is stationary when $|\phi| < 1$; its ACF decays as $\phi^k$
- MA(1)'s ACF cuts off after lag 1
- Regressing one random walk on another manufactures significance
- Forecast intervals widen, then level off if the series is stationary

Note:
Six ideas carry the session. Read them back and ask which one would change a report people have written. For most it is the first: any standard error on hourly, daily, or monthly data that ignored autocorrelation was too small. For analysts who regress one trending series on another, it is the fifth. Next, the formulas on one page.

### Formulas to remember {#formulas}

The following table collects the formulas.

| Quantity | Formula |
|---|---|
| Variance of a mean | $\frac{\sigma^2}{n}[1 + 2\sum_k (1 - k/n)\rho_k]$ |
| Effective sample size | $n / (1 + 2\sum_k \rho_k)$ |
| AR(1) moments | $\sigma_\varepsilon^2/(1-\phi^2)$, $\rho_k = \phi^k$ |
| AR(1) inflation factor | $(1+\phi)/(1-\phi)$ |
| MA(1) lag-1 ACF | $\theta/(1+\theta^2)$ |
| AR(1) $h$-step error variance | $\sigma_\varepsilon^2(1-\phi^{2h})/(1-\phi^2)$ |

Note:
These six formulas are the working kit. The first two are the general statements; the next four are what they become for the two simple models. The AR(1) inflation factor is the one to carry in your head: at phi of 0.6 it is 4, so your standard error should double. Next, a workflow that strings the tools together.

### A workflow for a new series {#workflow}

The order in which the tools apply:

```mermaid
flowchart TD
  A["Plot the series"] --> B{"Trend or season?"}
  B -->|Yes| C["Difference or deseasonalise"]
  C --> D["Correlogram"]
  B -->|No| D
  D --> E["Choose AR or MA order"]
  E --> F{"Residuals white noise?"}
  F -->|No| E
  F -->|Yes| G["Forecast with widening intervals"]
```

Note:
This is the decision guide. Plot first. If there is a trend or a season, remove it, by differencing or deseasonalising, and check you have not over-differenced. Then read the correlogram, choose a model order from the ACF and PACF, and check the residuals with a correlogram or Ljung-Box. Only when the residuals look like white noise do you forecast, and you report intervals that widen with the horizon.

### What comes next {#whats-next book=s-stepping-up video=where-next}

- What guarantees a stationary process decomposes into shocks?
- What replaces the law of large numbers for dependent data?
- Next level: $L^2$ processes, Wold's theorem, ergodic theorems, unit-root limits
- Next chapter, *Statistics inside language models*: next-token prediction is an autoregressive model

> [!QUESTION] Is there a better way to estimate the long-run variance than plugging in $\hat\phi$?
> Yes. Estimate it directly from the sample autocovariances, with a kernel that keeps it positive.

Note:
We checked stationarity by looking at an ACF and treated dependence as a correction factor. The postgraduate tier asks what mathematical object guarantees the decompositions we used, and what replaces the law of large numbers once independence is gone. Beyond this chapter, the book's last chapter asks where all of these ideas went once machines began doing most of the estimating; language models, it turns out, are autoregressive models with a vocabulary. Thank the room and take questions.
