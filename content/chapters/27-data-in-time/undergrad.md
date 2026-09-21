---
tier: undergrad
minutes: 19
sources:
  - "Chatfield, The Analysis of Time Series, ch. 1–4"
  - "Brockwell & Davis, Introduction to Time Series and Forecasting, ch. 1–3"
questions:
  - q: "Derive the variance of the sample mean for a weakly stationary series with autocorrelations $\\rho_k$, and say what happens to it once every $\\rho_k > 0$."
    a: "Expanding $\\operatorname{Var}(\\bar X) = n^{-2}\\operatorname{Var}(\\sum_t X_t)$ with $\\operatorname{Cov}(X_t, X_{t+k}) = \\gamma_k$ constant in $t$ gives $\\operatorname{Var}(\\bar X) = (\\sigma^2/n)[1 + 2\\sum_{k=1}^{n-1}(1-k/n)\\rho_k]$. When every observation is independent, every $\\rho_k = 0$ and this collapses to $\\sigma^2/n$. When the series is positively autocorrelated, the bracketed term exceeds 1, so the true variance of the mean is larger than $\\sigma^2/n$, and treating dependent data with the independent formula understates the real uncertainty."
  - q: "Show that an AR(1) process is stationary only when $|\\phi| < 1$, and say what happens to $\\operatorname{Var}(X_t)$ as $\\phi \\to 1$."
    a: "Writing $X_t = \\phi X_{t-1} + \\varepsilon_t$ out as $X_t = \\sum_{j=0}^{\\infty} \\phi^j \\varepsilon_{t-j}$, the variance of this infinite sum is $\\sigma_\\varepsilon^2 \\sum_j \\phi^{2j}$, a geometric series that converges only when $|\\phi| < 1$, giving $\\operatorname{Var}(X_t) = \\sigma_\\varepsilon^2/(1-\\phi^2)$. As $\\phi \\to 1$ this variance grows without bound, and at $\\phi = 1$ the series is a random walk with no finite, constant variance at all, so it is not stationary."
  - q: "Two students each simulate an independent random walk of length 500 and regress one on the other. Why is a statistically significant slope not good evidence of a relationship between the two walks?"
    a: "Ordinary least squares assumes stationary, weakly dependent errors, and the residuals from regressing one random walk on another inherit the walks' own non-stationary, wandering behaviour instead. The classical t-distribution used to judge significance does not apply to those residuals, so the reported significance is an artefact of the test being used outside the conditions it needs, not evidence that the two walks are connected. Granger and Newbold showed this happens at a rate far above the nominal significance level even when the walks are built to be completely independent."
  - q: "For an AR(1) with $\\phi = 0.6$, roughly how many independent observations does a sample of $n = 100$ carry the information of, and what does that imply for a standard error computed as though the 100 values were independent?"
    a: "Using the geometric sum $\\sum_{k=1}^{\\infty}\\phi^k = \\phi/(1-\\phi) = 1.5$, the inflation factor is $1 + 2(1.5) = 4$, so the effective sample size is $n_{\\text{eff}} \\approx 100/4 = 25$. A standard error computed from $n=100$ as though the observations were independent would be too small by a factor of $\\sqrt{4} = 2$, making the estimate look roughly twice as precise as it really is."
---

The school tier treated a sequence of sales figures as something to smooth,
decompose, and fit a line through, without asking what independence
assumption was quietly holding up the standard error formulas from earlier
chapters. It also asserted that a control chart's three-sigma limits work,
without asking what happens to them once the process behind them is itself
dependent from one moment to the next. This tier answers both questions by
formalising what a sequence of dependent observations is, and by working out
exactly how much dependence costs.

## What you already know

- For any random variables, $\operatorname{Var}(\sum_i X_i) = \sum_i \operatorname{Var}(X_i) + 2\sum_{i<j}\operatorname{Cov}(X_i, X_j)$.
- The correlation coefficient standardises a covariance to lie in $[-1, 1]$.
- A line fitted by least squares minimises the sum of squared residuals.
- $\operatorname{Var}(\bar X) = \sigma^2/n$ for an i.i.d. sample, and the
  argument used independence to make the covariance terms above vanish.
- Convergence in probability, $\xrightarrow{p}$, is the tool the law of large
  numbers uses to justify replacing an average with a fixed limit.

## Why independence fails, and what it costs

Write a time series as $X_1, X_2, \dots, X_n$, and suppose, for now, only that
each $X_t$ has the same mean $\mu$, the same variance $\sigma^2 = \gamma_0$,
and that the covariance between two observations depends only on how far
apart they are in time, $\operatorname{Cov}(X_t, X_{t+k}) = \gamma_k$. Call
$\gamma_k$ the **autocovariance at lag $k$**, and $\rho_k = \gamma_k/\gamma_0$
the **autocorrelation at lag $k$**.

Expanding $\operatorname{Var}(\bar X)$ with the identity above, and collecting
every pair $(t, t+k)$ that is $k$ apart, gives

$$\operatorname{Var}(\bar X) = \frac{\sigma^2}{n}\left[1 + 2\sum_{k=1}^{n-1}\left(1 - \frac{k}{n}\right)\rho_k\right]$$

When every $X_t$ is independent, every $\rho_k = 0$ and this collapses to the
familiar $\sigma^2/n$. When the series is positively autocorrelated, the
bracketed term exceeds 1, and $\operatorname{Var}(\bar X)$ is larger than
$\sigma^2/n$ says. Treating dependent data with the independent formula
therefore understates the true variance of the mean and overstates how much
you know.

A useful summary is the **effective sample size**, the number of independent
observations that would carry the same information as your $n$ dependent
ones:

$$n_{\text{eff}} \approx \frac{n}{1 + 2\sum_{k=1}^{\infty}\rho_k}$$

A series with strong, persistent positive autocorrelation can have an
effective sample size a fraction of its nominal one, which is the precise
version of the school tier's warning that a control chart's limits assume the
chance variation behind them is not, itself, dependent from one subgroup to
the next.

## Stationarity, weak and strict

A time series is **strictly stationary** when the joint distribution of any
collection of observations is unchanged by shifting every time index by the
same amount: $(X_{t_1}, \dots, X_{t_k})$ and $(X_{t_1+h}, \dots, X_{t_k+h})$
have the same distribution for every $h$. That is a strong requirement, and
most of time series analysis works with a weaker one.

A series is **weakly stationary** (or covariance stationary) when three
things hold for every $t$: $\mathbb{E}[X_t] = \mu$ is constant,
$\operatorname{Var}(X_t) = \gamma_0$ is finite and constant, and
$\operatorname{Cov}(X_t, X_{t+k}) = \gamma_k$ depends only on the lag $k$,
never on $t$ itself. Weak stationarity is what the variance formula above
needed, and it is what every model in the rest of this tier assumes.

## The autocorrelation function and the correlogram

The **autocorrelation function** (ACF) is the sequence $\rho_0, \rho_1,
\rho_2, \dots$, with $\rho_0 = 1$ always. From a sample of $n$ observations,
estimate it by

$$\hat\rho_k = \frac{\sum_{t=1}^{n-k}(x_t - \bar x)(x_{t+k} - \bar x)}{\sum_{t=1}^{n}(x_t - \bar x)^2}$$

Plotting $\hat\rho_k$ against $k$ gives the **correlogram**, and its shape is
a diagnostic: an ACF that decays quickly suggests short-range dependence, one
that decays slowly suggests either strong dependence or a trend that was not
removed, and one with spikes at a fixed lag suggests a seasonal pattern at
that period.

## Autoregressive and moving average models

The simplest model with genuine dependence is the **first-order
autoregressive process**, AR(1):

$$X_t = \phi X_{t-1} + \varepsilon_t, \qquad \varepsilon_t \text{ i.i.d. with mean } 0 \text{ and variance } \sigma_\varepsilon^2$$

Substituting the recursion into itself gives $X_t = \sum_{j=0}^{\infty}
\phi^j \varepsilon_{t-j}$, and this infinite sum has a finite variance, hence
defines a proper stationary process, only when $|\phi| < 1$. In that case,

$$\operatorname{Var}(X_t) = \frac{\sigma_\varepsilon^2}{1 - \phi^2}, \qquad \rho_k = \phi^k$$

The autocorrelation decays geometrically, and the rate of decay is $\phi$
itself: an AR(1) close to 1 dies off slowly and behaves close to the
sluggish, highly dependent series the effective-sample-size formula above
warns about. At $\phi = 1$ the sum no longer converges: the process is a
random walk, and it is not stationary at all.

A **moving average process**, MA(1), is built the other way, as a weighted
sum of the current and previous shock: $X_t = \varepsilon_t + \theta
\varepsilon_{t-1}$. It is stationary for every value of $\theta$, with
$\rho_1 = \theta/(1+\theta^2)$ and $\rho_k = 0$ for $k \ge 2$, a signature,
autocorrelation that cuts off abruptly, that a correlogram can distinguish
from an AR process's geometric decay. Combining the two gives an ARMA model,
and fitting one to real data means matching the correlogram's shape to a
specific order, a procedure this book does not carry further; Chatfield works
through it in detail.

## Differencing to remove a trend

A series with a trend is not stationary, because its mean changes with $t$.
**Differencing**, $\nabla X_t = X_t - X_{t-1}$, often repairs this. For a
random walk with drift, $X_t = \delta + X_{t-1} + \varepsilon_t$,
differencing gives $\nabla X_t = \delta + \varepsilon_t$, a constant plus
noise, which is stationary. For a deterministic linear trend, $X_t = \alpha +
\beta t + \varepsilon_t$, differencing gives $\nabla X_t = \beta +
(\varepsilon_t - \varepsilon_{t-1})$, again stationary, though for a
different reason: the trend was removed by subtraction rather than by
breaking a unit root. Distinguishing the two cases, a stochastic trend
against a deterministic one, matters for forecasting, because a random
walk's future path is not pinned down by any fitted line, while a
deterministic trend's is.

## Spurious regression between two independent random walks

Generate two entirely independent random walks and regress one on the other.
Classical regression theory says a slope of zero should be usual, since there
is no relationship, and a t-test should reject $H_0: \beta = 0$ at roughly
the nominal rate. In practice, the regression very often reports a high
$R^2$ and a wildly significant t-statistic, for two series that share no
connection whatsoever. Granger and Newbold demonstrated this by simulation,
and the mechanism is that ordinary least squares assumes stationary, weakly
dependent errors, and the errors from regressing one random walk on another
are neither: the residuals inherit the random walks' own wandering,
non-stationary behaviour, so the classical t-distribution used to judge
significance does not apply. This is the practical warning of the tier: a
strong-looking regression between two trending or wandering series is not
evidence of a relationship until you have checked that the series, or at
least the residuals, are stationary.

## Exponential smoothing and forecasting with intervals that widen

**Simple exponential smoothing** forecasts the next value as a weighted
average of the latest observation and the latest forecast:

$$\hat X_{t+1} = \alpha X_t + (1 - \alpha)\hat X_t, \qquad 0 < \alpha < 1$$

Unrolling the recursion shows this weights every past observation, with
weights $\alpha(1-\alpha)^j$ decaying geometrically into the past, so recent
values count for more without discarding old ones entirely.

A forecast further into the future is less certain than one step ahead, and
for a stationary AR(1) that widening has an exact shape: the variance of the
$h$-step-ahead forecast error grows from $\sigma_\varepsilon^2$ at $h=1$
towards $\sigma_\varepsilon^2/(1-\phi^2)$, the process's own unconditional
variance, as $h \to \infty$. A forecast interval that stays the same width at
every horizon, the way the independent-sample confidence intervals of
earlier chapters do, does not describe a dependent process honestly.

## Assumptions and when they fail

- **Weak stationarity.** Every formula above assumes a constant mean and an
  autocovariance depending only on lag. A series with a trend or a seasonal
  pattern violates this directly, and needs differencing or deseasonalising
  before an ACF or an AR model means anything.
- **$|\phi| < 1$ in an AR(1).** At $\phi = 1$ the process is a random walk:
  its variance grows with $t$ rather than settling at
  $\sigma_\varepsilon^2/(1-\phi^2)$, and the usual t-statistic for testing
  $\phi = 1$ does not have a standard normal or t limiting distribution,
  which is exactly the failure spurious regression exploits.
- **White noise errors.** The AR(1) and MA(1) models assume $\varepsilon_t$
  is itself uncorrelated over time. If the residuals from a fitted AR(1)
  still show autocorrelation in their own correlogram, the model is
  under-specified and needs a higher order or a different structure.
- **Finite variance.** The variance formulas need $\sigma_\varepsilon^2 <
  \infty$. Heavy-tailed shocks break every variance-based formula in this
  section, the same way they broke the sample mean's standard error in the
  sampling chapter.
- **Constant variance over time.** A series whose spread visibly grows or
  shrinks, such as many financial return series, is not weakly stationary
  even if its mean and autocorrelation structure look stable, and needs a
  model with time-varying variance rather than one of the models here.

## A worked example

Suppose Bright Springs models its hourly fill-volume deviations from target
as an AR(1) with $\phi = 0.6$ and $\sigma_\varepsilon^2 = 4$.

**Step 1.** The process's unconditional variance:

$$\operatorname{Var}(X_t) = \frac{4}{1 - 0.6^2} = \frac{4}{0.64} = 6.25$$

**Step 2.** Its autocorrelations: $\rho_1 = 0.6$, $\rho_2 = 0.6^2 = 0.36$, and
in general $\rho_k = 0.6^k$.

**Step 3.** The bracketed inflation factor in $\operatorname{Var}(\bar X)$,
using the geometric sum $\sum_{k=1}^{\infty}\phi^k = \phi/(1-\phi)$ as an
approximation for a moderately long series:

$$1 + 2\sum_{k=1}^{\infty}\rho_k \approx 1 + 2 \times \frac{0.6}{0.4} = 1 + 3 = 4$$

**Step 4.** For $n = 100$ hourly readings, the effective sample size is

$$n_{\text{eff}} \approx \frac{100}{4} = 25$$

One hundred dependent hourly readings carry as much information about the
mean deviation as 25 independent ones would. A standard error computed as
though $n = 100$ independent values were available would be too small by a
factor of 2, understating the true uncertainty in exactly the way the opening
section warned against.

## Stepping up

This tier worked entirely with $X_t$ as a real-valued draw and stationarity
as a property you could check by inspecting the ACF, without asking what
mathematical object guarantees that a decomposition into frequencies or
shocks even exists, or what replaces the law of large numbers when the
observations are dependent rather than merely correlated. The postgraduate
tier answers both: it states stationarity as a property of a stochastic
process in $L^2$, gives the spectral and Wold representations that show every
stationary process is built from uncorrelated shocks in a precise sense, and
replaces the law of large numbers with an ergodic theorem suited to dependent
data.
