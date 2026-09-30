---
tier: undergrad
minutes: 24
sources:
  - title: "Penn State STAT 510, Applied Time Series Analysis, lesson 1: AR(1) and the autocorrelation function"
    url: "https://online.stat.psu.edu/stat510/lesson/1"
  - title: "Hyndman and Athanasopoulos, Forecasting: Principles and Practice (3rd ed.), chapter 8: Exponential smoothing"
    url: "https://otexts.com/fpp3/expsmooth.html"
  - title: "Hyndman and Athanasopoulos, Forecasting: Principles and Practice (3rd ed.), chapter 9: ARIMA models"
    url: "https://otexts.com/fpp3/arima.html"
  - title: "NIST/SEMATECH e-Handbook of Statistical Methods, section 6.4.4: Univariate time series models"
    url: "https://www.itl.nist.gov/div898/handbook/pmc/section4/pmc44.htm"
  - title: "Penn State STAT 510, lesson 2: MA models, partial autocorrelation, and notational conventions"
    url: "https://online.stat.psu.edu/stat510/lesson/2"
  - title: "Hyndman and Athanasopoulos, Forecasting: Principles and Practice (3rd ed.), section 9.5: Non-seasonal ARIMA models"
    url: "https://otexts.com/fpp3/non-seasonal-arima.html"
  - title: "Granger and Newbold (1974), Spurious regressions in econometrics, Journal of Econometrics 2(2)"
    url: "https://doi.org/10.1016/0304-4076(74)90034-7"
---

The core tier stated the variance of a mean under dependence, the AR(1)
autocorrelations, and the widening forecast interval, and it asserted that
spurious regression happens. This page derives each result line by line,
names the assumption each step uses, and shows a concrete series where the
assumption fails. Two short simulations let you watch the failures happen.

## Deriving the variance of a mean under dependence

Let $X_1, \dots, X_n$ be weakly stationary with autocovariance $\gamma_k$. The
variance of a sum is the sum of every entry of the covariance matrix:

$$\operatorname{Var}\Big(\sum_{t=1}^n X_t\Big) = \sum_{t=1}^n \sum_{s=1}^n \operatorname{Cov}(X_t, X_s) = \sum_{t=1}^n \sum_{s=1}^n \gamma_{|t-s|}$$

The matrix is constant along each diagonal, and that is where stationarity
enters. The main diagonal holds $n$ copies of $\gamma_0$. The two diagonals at
distance $k$ hold $n - k$ copies of $\gamma_k$ each, because the pairs
$(1, 1+k), (2, 2+k), \dots, (n-k, n)$ are the only ones that fit. So

$$\operatorname{Var}\Big(\sum_{t=1}^n X_t\Big) = n\gamma_0 + 2\sum_{k=1}^{n-1}(n-k)\gamma_k$$

Divide by $n^2$ and factor out $\gamma_0/n = \sigma^2/n$ to get the core tier's
formula. The weight $1 - k/n$ is nothing more than the fraction of pairs at
lag $k$.

For an AR(1), put $\rho_k = \phi^k$ and sum the series exactly. Using
$\sum_{k=1}^{n-1}\phi^k = \phi(1-\phi^{n-1})/(1-\phi)$ and differentiating the
geometric series for $\sum k\phi^k$, the bracket becomes

$$1 + 2\sum_{k=1}^{n-1}\Big(1 - \frac kn\Big)\phi^k = \frac{1+\phi}{1-\phi} - \frac{2\phi(1-\phi^n)}{n(1-\phi)^2}$$

With $\phi = 0.6$ and $n = 100$, this is $4 - 0.075 = 3.925$, against the core
tier's limit of 4. The effective sample size is $100/3.925 = 25.5$. The
correction term shrinks like $1/n$, so for a long series the limit
$(1+\phi)/(1-\phi)$ is an accurate summary.

Two cases show what the formula is doing.

- **Negative autocorrelation helps.** With $\phi = -0.5$, the limiting factor
  is $0.5/1.5 = 1/3$, so $n_{\text{eff}} \approx 3n$. A series that alternates
  above and below its mean cancels its own errors, and its mean is more precise
  than an independent sample's. Dependence changes the precision in either
  direction. It does not always cost.
- **Correlation that never decays breaks the law of large numbers.** Suppose
  every value shares one random level: $X_t = Z + e_t$, with $Z$ and the $e_t$
  independent, $\operatorname{Var}(Z) = c\,\sigma^2$, and
  $\operatorname{Var}(e_t) = (1-c)\sigma^2$. Then $\rho_k = c$ for every
  $k \ge 1$, and $\operatorname{Var}(\bar X) = \sigma^2[c + (1-c)/n]$. As
  $n \to \infty$, this tends to $c\,\sigma^2$, not to 0. The sample mean
  converges to $\mu + Z$, the level of this particular run, not to $\mu$. A
  factory whose calibration drifts once at the start of each shift behaves
  like this, and no amount of within-shift sampling reveals the offset.

The second case is why the effective-sample-size formula needs
$\sum_k |\rho_k| < \infty$. When $\sum_k|\rho_k| = \infty$, the variance of
the mean can fall more slowly than $1/n$, or not at all.

## The AR(1) process from four directions

Take $X_t = \phi X_{t-1} + \varepsilon_t$, with $\varepsilon_t$ uncorrelated,
mean 0, variance $\sigma_\varepsilon^2$, and each $\varepsilon_t$ uncorrelated
with every earlier $X_s$. That last condition says the shock at time $t$ is
news. The past cannot predict it.

**The variance.** If the process is stationary,
$\operatorname{Var}(X_t) = \operatorname{Var}(X_{t-1}) = \gamma_0$. Taking variances of both sides, and
using that $\varepsilon_t$ is uncorrelated with $X_{t-1}$, gives
$\gamma_0 = \phi^2\gamma_0 + \sigma_\varepsilon^2$, so
$\gamma_0 = \sigma_\varepsilon^2/(1-\phi^2)$. A variance must be positive,
which forces $\phi^2 < 1$. This is the stationarity condition, reached by a
second route.

**The autocorrelations (Yule-Walker).** Multiply the model by $X_{t-k}$ for
some $k \ge 1$ and take expectations:

$$\mathbb{E}[X_t X_{t-k}] = \phi\,\mathbb{E}[X_{t-1}X_{t-k}] + \mathbb{E}[\varepsilon_t X_{t-k}]$$

The last term is 0, because $\varepsilon_t$ is uncorrelated with the past. So
$\gamma_k = \phi\gamma_{k-1}$, and dividing by $\gamma_0$ gives
$\rho_k = \phi\rho_{k-1} = \phi^k$. For an AR($p$) the same trick gives $p$
linear equations in $\phi_1, \dots, \phi_p$, the Yule-Walker equations, and
solving them with sample autocorrelations is one way to fit the model.

**The estimator.** At $k = 1$, Yule-Walker says $\phi = \rho_1$, so
$\hat\phi = \hat\rho_1$ is a natural estimator. Least squares, regressing
$x_t$ on $x_{t-1}$, gives
$\hat\phi = \sum x_t x_{t-1} / \sum x_{t-1}^2$, which is almost the same
number. For a stationary AR(1) with i.i.d. shocks, the estimator is
approximately normal with standard error $\sqrt{(1-\phi^2)/n}$. Uncorrelated
shocks are not enough for this, as the postgraduate Going deeper page shows
with a counterexample. At $\phi = 0.6$ and $n = 100$ that is
0.08. The standard error shrinks as $\phi$ approaches 1, a first hint that the
case $\phi = 1$ behaves differently. The postgraduate Going deeper page shows that at
$\phi = 1$ the estimator converges at rate $n$ rather than $\sqrt n$, to a
distribution that is not normal.

**The forecast.** For a mean-zero AR(1), iterate the model $h$ steps:

$$X_{n+h} = \phi^h X_n + \sum_{j=0}^{h-1}\phi^j\varepsilon_{n+h-j}$$

The best linear forecast from $X_n$ is $\hat X_{n+h} = \phi^h X_n$, and the
forecast error is the sum, with variance
$\sigma_\varepsilon^2\sum_{j=0}^{h-1}\phi^{2j} = \sigma_\varepsilon^2(1-\phi^{2h})/(1-\phi^2)$.
For a process with mean $\mu$, the forecast is $\mu + \phi^h(X_n - \mu)$, which
decays towards the mean. The following table shows the error variance and the
95% half-width $1.96\sqrt{\cdot}$ for the core tier's example,
$\phi = 0.6$ and $\sigma_\varepsilon^2 = 4$.

| Horizon $h$ | Error variance | 95% half-width |
|---|---|---|
| 1 | 4.00 | 3.92 |
| 2 | 5.44 | 4.57 |
| 5 | 6.21 | 4.89 |
| $\infty$ | 6.25 | 4.90 |

The interval widens fast and then stops. By $h = 5$ the forecast has almost
forgotten $X_n$ and is little better than quoting the long-run mean with the
process's full spread. A stationary series is forecastable only a few steps
ahead, and the rate at which that ability decays is $\phi$.

For the correlogram, the usual reference band is $\pm 1.96/\sqrt n$. It comes
from the fact that for independent data each $\hat\rho_k$ is approximately
$N(0, 1/n)$. With $n = 100$, the band is $\pm 0.196$, and about one lag in
twenty crosses it by chance. The band is a test of independence, not of
whether an AR(1) fits. For dependent data the spread of $\hat\rho_k$ changes,
and it can go either way. For an AR(1) at lag 1 it is about $(1-\phi^2)/n$,
narrower than $1/n$. For an MA($q$) at any lag $k > q$, Bartlett's formula
gives $\operatorname{Var}(\hat\rho_k) \approx (1 + 2\sum_{j=1}^q\rho_j^2)/n$, wider
than $1/n$. That is why software draws a band that widens with the lag when
it tests whether the ACF has cut off.

## Identifying the order of a model

Fitting an ARMA model starts with choosing its order. The ACF, the partial
autocorrelation function, and a residual test are the three standard tools.
The moving-average case comes first, because its ACF is the simplest.

For an MA(1), $X_t = \varepsilon_t + \theta\varepsilon_{t-1}$, the moments
follow from the shocks being uncorrelated: $\gamma_0 = \sigma^2(1+\theta^2)$,
$\gamma_1 = \mathbb{E}[(\varepsilon_t + \theta\varepsilon_{t-1})(\varepsilon_{t-1} + \theta\varepsilon_{t-2})] = \theta\sigma^2$,
and $\gamma_k = 0$ for $k \ge 2$, because two values more than one step apart
share no shock.

Two facts follow that the core tier did not state.

**The lag-1 autocorrelation of an MA(1) cannot exceed $1/2$ in size.** Since
$1 + \theta^2 \ge 2|\theta|$, $|\rho_1| = |\theta|/(1+\theta^2) \le 1/2$, with
equality at $\theta = \pm 1$. A sample ACF with $\hat\rho_1 = 0.7$ and a sharp
cut-off after lag 1 is not an MA(1).

**Two different MA(1) models have the same autocovariances.** Replace
$(\theta, \sigma^2)$ by $(1/\theta, \theta^2\sigma^2)$. Then
$\gamma_0 = \theta^2\sigma^2(1 + 1/\theta^2) = \sigma^2(1+\theta^2)$ and
$\gamma_1 = (1/\theta)\theta^2\sigma^2 = \theta\sigma^2$, unchanged. With
$\theta = 0.5$ and $\theta = 2$, both give $\rho_1 = 0.4$. Second moments
alone cannot tell the two models apart, so the parameter is not identified.
The convention is to choose $|\theta| < 1$, called the invertible solution,
because only then can the shocks be recovered from the data:
$\varepsilon_t = X_t - \theta X_{t-1} + \theta^2 X_{t-2} - \cdots$, a series
that converges only when $|\theta| < 1$.

Invertibility gives a diagnostic for differencing once too often. Suppose
$X_t$ is already white noise and you difference it. Then
$\nabla X_t = \varepsilon_t - \varepsilon_{t-1}$, an MA(1) with $\theta = -1$,
so $\rho_1 = -1/2$ exactly, and the variance doubles to $2\sigma^2$. The same
thing happens to a trend-stationary series
$X_t = \alpha + \beta t + \varepsilon_t$, whose difference is
$\beta + \varepsilon_t - \varepsilon_{t-1}$. A random walk, by contrast,
differences to white noise with $\rho_1 = 0$. The lag-1 autocorrelation of the
differenced series tells the two situations apart:

- A value near 0 is consistent with a unit root that differencing removed.
- A value near $-0.5$ says the series had no unit root, and differencing
  manufactured a non-invertible moving average.

The opposite mistake, leaving a trend in, has its own signature. The sample
ACF of the pure linear trend $x_t = t$ for $t = 1, \dots, 100$ is 0.97 at lag
1, 0.85 at lag 5, and 0.70 at lag 10, a slow, almost linear decline. Any
correlogram that decays this slowly says the series is not stationary yet.

**The partial autocorrelation function.** The ACF identifies an MA($q$),
because it cuts off after lag $q$. An AR($p$) needs a different tool, because
its ACF decays without cutting off. The partial autocorrelation at lag $k$,
written $\phi_{kk}$, is the last coefficient when you fit an AR($k$) by the
Yule-Walker equations. It measures the correlation between $X_t$ and $X_{t-k}$
after the linear effect of the $k-1$ values in between is removed. For an
AR($p$), fitting an AR($k$) with $k > p$ recovers the true model with extra
coefficients equal to 0, so $\phi_{kk} = 0$ for every $k > p$. The PACF cuts
off after lag $p$. The two functions are mirror images: an AR($p$) has a
decaying ACF and a PACF that cuts off at $p$, and an MA($q$) has an ACF that
cuts off at $q$ and a decaying PACF.

At lag 2 the Yule-Walker solution gives
$\phi_{22} = (\rho_2 - \rho_1^2)/(1 - \rho_1^2)$. For an AR(1),
$\rho_2 = \rho_1^2$, so $\phi_{22} = 0$, as it should be. For the simulated
AR(1) in the extended example, the sample value is $-0.069$, well inside the
band $\pm 1.96/\sqrt{200} = \pm 0.139$.

**The AR(2) stationarity triangle.** The AR(2) model
$X_t = \phi_1X_{t-1} + \phi_2X_{t-2} + \varepsilon_t$ is stationary exactly
when both roots of $1 - \phi_1z - \phi_2z^2 = 0$ lie outside the unit circle.
That condition reduces to three inequalities, which cut out a triangle in the
$(\phi_1, \phi_2)$ plane:

$$\phi_1 + \phi_2 < 1, \qquad \phi_2 - \phi_1 < 1, \qquad |\phi_2| < 1$$

Take $\phi_1 = 0.5$ and $\phi_2 = 0.3$. The three conditions read $0.8 < 1$,
$-0.2 < 1$, and $0.3 < 1$, so the process is stationary, and the roots are
1.17 and $-2.84$, both outside the unit circle. Yule-Walker at lags 1 and 2
gives $\rho_1 = \phi_1/(1-\phi_2) = 0.714$ and
$\rho_2 = \phi_1\rho_1 + \phi_2 = 0.657$. The PACF formula then returns
$\phi_{22} = (0.657 - 0.510)/(1 - 0.510) = 0.3 = \phi_2$, as the theory
says. The pair $\phi_1 = 0.6$, $\phi_2 = 0.5$ is not stationary, since
$\phi_1 + \phi_2 = 1.1$, even though each coefficient is below 1. One root is
0.936, inside the circle. When $\phi_1^2 + 4\phi_2 < 0$, the roots are complex
and the ACF oscillates like a damped cosine. That is how an AR(2) produces a
pseudo-cycle with no fixed period.

**Checking the residuals.** A fitted model is adequate when its residuals look
like white noise. Looking at each lag against the band tests twenty
hypotheses at once. The Ljung-Box statistic pools the first $h$ lags into one
test:

$$Q = n(n+2)\sum_{k=1}^h\frac{\hat\rho_k^2}{n-k}$$

For residuals from a correctly specified ARMA($p, q$), $Q$ is approximately
$\chi^2$ on $h - p - q$ degrees of freedom. Each estimated coefficient uses up
one degree of freedom. For the simulated series in the extended example, with
$h = 10$, the raw series gives $Q = 144.4$ on 10 degrees of freedom, so it is
plainly not white noise. The residuals from the fitted AR(1) give $Q = 10.25$
on 9 degrees of freedom, below the 5% critical value of 16.92, with
$p = 0.33$. The AR(1) has absorbed the dependence.

## Exponential smoothing as the forecast of a model

The core tier introduced simple exponential smoothing as a sensible weighting
scheme. It is more than that. It is the exact best linear forecast for one
specific model, and knowing which model tells you when to trust it.

Suppose the differences of $X_t$ follow an MA(1):

$$X_t - X_{t-1} = \varepsilon_t + \theta\varepsilon_{t-1}, \qquad -1 < \theta < 0$$

The sign convention is the MA(1) one from the previous section, so here
$\theta$ is negative. This is an ARIMA(0,1,1) model: a random walk whose steps
are slightly negatively correlated. It is equivalent to a slowly wandering
level observed with noise. Write the model at time $t+1$:
$X_{t+1} = X_t + \varepsilon_{t+1} + \theta\varepsilon_t$. The shock
$\varepsilon_{t+1}$ is unpredictable, so the best forecast is
$\hat X_{t+1} = X_t + \theta\varepsilon_t$. The shock $\varepsilon_t$ is the
one-step forecast error $X_t - \hat X_t$. Substituting,

$$\hat X_{t+1} = X_t + \theta(X_t - \hat X_t) = (1+\theta)X_t - \theta\hat X_t$$

This is the smoothing recursion with $\alpha = 1 + \theta$. Choosing $\alpha$
to minimise the sum of squared one-step errors, which is how software fits it,
is least-squares estimation of $\theta$.

The model also gives the forecast interval. The $h$-step error is
$\varepsilon_{n+h} + (1+\theta)(\varepsilon_{n+h-1} + \cdots + \varepsilon_{n+1})$,
with variance

$$\sigma^2\big[1 + (h-1)\alpha^2\big]$$

This variance grows without limit, linearly in $h$, so the interval widens
like $\sqrt h$. The AR(1) interval, by contrast, levels off at the process
variance. The difference is the
unit root. A stationary series is pulled back to its mean, so the uncertainty
saturates. A series with a unit root has no mean to return to, so the
uncertainty keeps growing. The two extremes of $\alpha$ make the same point.
At $\alpha = 1$ the forecast is the last value, the optimal forecast for a
pure random walk. As $\alpha \to 0$ the forecast becomes the long-run average,
optimal for independent noise around a fixed mean.

## Two computations to run

The first simulation checks the spurious-regression claim. It generates two
independent random walks of length 100, regresses one on the other, and
records how often the slope is significant at 5%. It then repeats the test on
the differenced series.

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(0)
reps, n = 5000, 100
levels, diffs, r2 = 0, 0, []
for _ in range(reps):
    x = np.cumsum(rng.standard_normal(n))   # two independent random walks
    y = np.cumsum(rng.standard_normal(n))
    fit = stats.linregress(x, y)
    levels += fit.pvalue < 0.05
    r2.append(fit.rvalue**2)
    diffs += stats.linregress(np.diff(x), np.diff(y)).pvalue < 0.05
print(levels / reps, np.median(r2), diffs / reps)
```

The output is about 0.76, 0.18, and 0.048. The regression in levels declares
a significant relationship 76% of the time, against a nominal 5%, and the
median $R^2$ is 0.18 for two series with nothing in common. After
differencing, the rejection rate returns to 5%. The $t$-test assumed that the
residuals were independent. Here the residuals are themselves a wandering,
non-stationary series, so the effective number of independent observations is
tiny, and the reported standard error of the slope is far too small. A
Durbin-Watson statistic, approximately $2(1 - \hat\rho_1)$ of the residuals,
would have been close to 0 and flagged the problem.

The second computation is the extended example. It simulates 200 values of
an AR(1) with $\phi = 0.7$ and $\sigma_\varepsilon = 2$, starting from the
stationary distribution, then estimates $\phi$ and corrects the standard
error of the mean.

```python
import numpy as np

rng = np.random.default_rng(27)
n, phi, sigma = 200, 0.7, 2.0
x = np.zeros(n)
x[0] = rng.normal(0, sigma / np.sqrt(1 - phi**2))
for t in range(1, n):
    x[t] = phi * x[t - 1] + rng.normal(0, sigma)

xc = x - x.mean()
acf = [np.sum(xc[:-k] * xc[k:]) / np.sum(xc**2) for k in range(1, 6)]
phi_hat = np.sum(x[1:] * x[:-1]) / np.sum(x[:-1] ** 2)
naive_se = x.std(ddof=1) / np.sqrt(n)
inflation = (1 + phi_hat) / (1 - phi_hat)
honest_se = naive_se * np.sqrt(inflation)
print(np.round(acf, 2), round(phi_hat, 3))
print(round(x.mean(), 3), round(naive_se, 3), round(honest_se, 3))
print(round(n / inflation, 1))
```

The output reads as follows, line by line.

- **The ACF** is 0.66, 0.40, 0.26, 0.16, and 0.06 at lags 1 to 5, and
  $\hat\phi = 0.661$. The theoretical values are $0.7^k$: 0.70, 0.49, 0.34,
  0.24, and 0.17. The sample ACF runs low at longer lags. That is ordinary
  sampling noise, plus a small downward bias from subtracting the sample mean.
- **The mean** is $-0.101$ with a naive standard error of 0.182, so the naive
  95% interval is $(-0.458, 0.256)$. The corrected standard error, using the
  fitted $\hat\phi$ in $(1+\hat\phi)/(1-\hat\phi) = 4.90$, is 0.403, and the
  honest interval is $(-0.891, 0.689)$, more than twice as wide.
- **The effective sample size** is $200/4.90 = 40.8$. Using the true
  $\phi = 0.7$ instead gives $200/5.67 = 35.3$. Plugging in an estimate of
  $\phi$ is itself uncertain, which is one reason the postgraduate tier
  estimates the long-run variance directly instead.

## Connections across the book

This chapter revisits almost every earlier result that used independence.
The following list names where each connection runs:

- [Sampling distributions](/book/11-sampling-distributions) gave
  $\operatorname{Var}(\bar X) = \sigma^2/n$. The first section of this page is
  that derivation with the covariance terms kept.
- [Large samples](/book/12-large-samples) proved the law of large numbers and
  the central limit theorem for independent data. The shared-level example
  shows the law failing, and the postgraduate tier replaces both theorems with
  versions for dependent data.
- [Confidence intervals](/book/16-confidence-intervals) built intervals from a
  standard error. Every interval from that chapter is too narrow for positively
  autocorrelated data unless the standard error is corrected as in the
  extended example.
- [The linear model](/book/22-the-linear-model) assumed uncorrelated errors.
  Spurious regression is what happens when that fails badly, and generalised
  least squares with an AR(1) error model is the standard repair when it fails
  mildly.
- [Resampling and rank methods](/book/24-resampling-and-rank-methods)
  resampled individual observations. For a time series that destroys the
  dependence and understates the variance. The block bootstrap resamples
  contiguous blocks instead, keeping short-range dependence inside each block.
- [Model selection and regularisation](/book/25-model-selection-and-regularisation)
  used cross-validation with random folds. For time series, a random fold puts
  future values in the training set. Rolling-origin evaluation, which always
  trains on the past and tests on the next period, is the honest version.
- [Statistics inside language models](/book/28-statistics-inside-language-models)
  factorises the probability of a text as a product of next-token
  conditionals. That is an autoregressive model, the AR($p$) idea with a
  vocabulary in place of real numbers.

## Further reading

- [Penn State STAT 510, lesson 1](https://online.stat.psu.edu/stat510/lesson/1)
  introduces the AR(1) model and the sample ACF with worked data, and later
  lessons cover MA models and ARIMA fitting in R.
- [Hyndman and Athanasopoulos, chapter 8](https://otexts.com/fpp3/expsmooth.html)
  develops exponential smoothing and its state-space models, including the
  forecast-variance formulas in this page.
- [Hyndman and Athanasopoulos, chapter 9](https://otexts.com/fpp3/arima.html)
  covers differencing, unit-root tests, and choosing an ARIMA order from the
  ACF and PACF, including the AR(2) stationarity conditions.
- [NIST/SEMATECH e-Handbook, section 6.4.4](https://www.itl.nist.gov/div898/handbook/pmc/section4/pmc44.htm)
  walks through Box-Jenkins identification, estimation, and diagnostic
  checking on real data sets.
- [Granger and Newbold (1974)](<https://doi.org/10.1016/0304-4076(74)90034-7>)
  is the short simulation paper that made spurious regression a standard
  warning in econometrics.
