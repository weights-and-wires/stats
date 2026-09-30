---
tier: undergrad
minutes: 26
sources:
  - title: "MIT 18.650 Statistics for Applications, lecture 7: regression"
    url: "https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/resources/lecture-7-regression/"
  - title: "Shalizi, CMU 36-401 Modern Regression lecture notes"
    url: "https://www.stat.cmu.edu/~cshalizi/mreg/15/lectures/"
  - title: "Wasserman, All of Statistics, chapter 13"
    url: "https://www.stat.cmu.edu/~larry/all-of-statistics/"
  - title: "Stanton (2001), Galton, Pearson, and the peas"
    url: "https://jse.amstat.org/v9n3/stanton.html"
---

## Finishing the derivations

The core tier set both partial derivatives to zero and said the system
"collapses" to $S_{xy} = \hat\beta_1S_{xx}$. Three steps were left out: the
collapse itself, a check that the stationary point is a minimum, and the
reason the cross term in $\text{SST} = \text{SSR} + \text{SSE}$ vanishes. The
core tier also asserted that $\text{RSS}/(n-2)$ is unbiased; the proof closes
this section.

**The collapse.** Divide the first normal equation by $n$ to get
$\bar y = \beta_0 + \beta_1\bar x$. Substitute $\beta_0 = \bar y - \beta_1\bar x$
into the second:

$$\sum x_iy_i = (\bar y - \beta_1\bar x)\,n\bar x + \beta_1\sum x_i^2 \quad\Longrightarrow\quad \sum x_iy_i - n\bar x\bar y = \beta_1\Big(\sum x_i^2 - n\bar x^2\Big).$$

The left side is $S_{xy}$ and the bracket on the right is $S_{xx}$, by the
identities $\sum(x_i - \bar x)(y_i - \bar y) = \sum x_iy_i - n\bar x\bar y$ and
$\sum(x_i - \bar x)^2 = \sum x_i^2 - n\bar x^2$.

**A minimum, not a saddle.** The matrix of second derivatives of
$S(\beta_0, \beta_1)$ is

$$\nabla^2 S = 2\begin{bmatrix} n & \sum x_i \\ \sum x_i & \sum x_i^2\end{bmatrix},$$

which does not depend on $\beta$. Its top-left entry is positive and its
determinant is $4\big(n\sum x_i^2 - (\sum x_i)^2\big) = 4nS_{xx}$. Whenever the
$x_i$ are not all equal, $S_{xx} > 0$, the matrix is positive definite, $S$ is
strictly convex, and the stationary point is the unique global minimum. If all
the $x_i$ are equal, $S_{xx} = 0$, every line through $(\bar x, \bar y)$ fits
equally well, and the slope is not defined. For the school dataset,
$4nS_{xx} = 4 \times 8 \times 42 = 1344$.

**The cross term.** The residuals $e_i = y_i - \hat y_i$ satisfy
$\sum e_i = 0$ and $\sum x_ie_i = 0$; these are the two normal equations
evaluated at the solution. Since $\hat y_i - \bar y = \hat\beta_1(x_i - \bar x)$,

$$\sum_i(\hat y_i - \bar y)\,e_i = \hat\beta_1\Big(\sum_i x_ie_i - \bar x\sum_i e_i\Big) = 0.$$

The core tier said the residuals are uncorrelated with the fitted values;
this is the one-line reason.

**Why dividing by $n - 2$ is unbiased.** The core tier gave a degrees-of-freedom
argument. Here is the proof. Start from the identity
$\text{RSS} = S_{yy} - \hat\beta_1^2S_{xx}$. It follows from expanding
$\sum\big((y_i - \bar y) - \hat\beta_1(x_i - \bar x)\big)^2 = S_{yy} - 2\hat\beta_1S_{xy} + \hat\beta_1^2S_{xx}$
and using $S_{xy} = \hat\beta_1S_{xx}$.

*The expectation of $S_{yy}$.* Under the model,
$Y_i - \bar Y = \beta_1(x_i - \bar x) + (\varepsilon_i - \bar\varepsilon)$. Squaring,
summing, and taking expectations, the cross term has mean zero and

$$\mathbb{E}[S_{yy}] = \beta_1^2S_{xx} + \mathbb{E}\Big[\sum(\varepsilon_i - \bar\varepsilon)^2\Big] = \beta_1^2S_{xx} + (n - 1)\sigma^2.$$

The last step is the unbiasedness of the sample variance.

*The expectation of $\hat\beta_1^2S_{xx}$.* Since
$\mathbb{E}[\hat\beta_1^2] = \operatorname{Var}(\hat\beta_1) + \beta_1^2 = \sigma^2/S_{xx} + \beta_1^2$,

$$\mathbb{E}[\hat\beta_1^2S_{xx}] = \sigma^2 + \beta_1^2S_{xx}.$$

*Subtract.* $\mathbb{E}[\text{RSS}] = (n - 1)\sigma^2 - \sigma^2 = (n - 2)\sigma^2$.
The $\beta_1^2S_{xx}$ terms cancel, which is the algebraic trace of "the
slope's share of the variation is removed". Only independence, mean zero, and
constant variance were used. Normality was not.

## The rest of the sampling theory

The core tier derived $\operatorname{Var}(\hat\beta_1) = \sigma^2/S_{xx}$. The
intercept and the fitted values need two more facts.

**$\bar Y$ and $\hat\beta_1$ are uncorrelated.** With $c_i = (x_i - \bar x)/S_{xx}$
and independent $Y_i$ of variance $\sigma^2$,

$$\operatorname{Cov}(\bar Y, \hat\beta_1) = \operatorname{Cov}\Big(\sum_i \tfrac1n Y_i, \sum_i c_iY_i\Big) = \frac{\sigma^2}{n}\sum_i c_i = 0.$$

**The intercept.** From $\hat\beta_0 = \bar Y - \hat\beta_1\bar x$ and the
zero covariance,

$$\operatorname{Var}(\hat\beta_0) = \sigma^2\Big(\frac1n + \frac{\bar x^2}{S_{xx}}\Big), \qquad \operatorname{Cov}(\hat\beta_0, \hat\beta_1) = -\frac{\bar x\,\sigma^2}{S_{xx}}.$$

When $\bar x > 0$, the two estimates are negatively correlated: a line that
comes out too steep must come out too low at $x = 0$ to still pass through
$(\bar x, \bar y)$. For the school data, their correlation is $-0.92$.

**The fitted mean at a chosen $x_0$.** Write $\hat\mu(x_0) = \bar Y + \hat\beta_1(x_0 - \bar x)$.
The two terms are uncorrelated, so

$$\operatorname{Var}\big(\hat\mu(x_0)\big) = \sigma^2\Big(\frac1n + \frac{(x_0 - \bar x)^2}{S_{xx}}\Big).$$

A fresh observation at $x_0$ adds its own error, independent of the fit, so the
variance of a prediction error $Y_0 - \hat\mu(x_0)$ is
$\sigma^2\big(1 + \frac1n + (x_0 - \bar x)^2/S_{xx}\big)$. Both grow
quadratically as $x_0$ moves away from $\bar x$. That is the precise form of the
school tier's warning about extrapolation.

The following table puts numbers on this for the school dataset, where
$\hat\sigma \approx 1.089$, $\bar x = 5.5$, and $S_{xx} = 42$. The last column is
the half-width of a 95% prediction interval, $t_{6, 0.025} \approx 2.447$ times
the prediction standard error.

| $x_0$ (hours) | Fitted mark | SE of fitted mean | Half-width of prediction interval |
|---|---|---|---|
| 5.5 | 64.25 | 0.39 | 2.83 |
| 9 | 77.42 | 0.70 | 3.17 |
| 12 | 88.70 | 1.16 | 3.89 |
| 20 | 118.80 | 2.47 | 6.60 |

At 20 hours, the line predicts 118.8 marks on a test out of 100, with an
interval of about $\pm 6.6$. The formula is right about the uncertainty *if the
model holds at 20 hours*. It cannot warn you that the model does not, because
every number in it came from data between 2 and 9 hours. The prediction
interval measures noise, not whether the model is right.

## Assumptions broken one at a time

Each item in this section breaks one assumption from the core tier's list and
measures the damage.

**Curvature.** Fitting a line to $y = x^2$ at $x = 1, \dots, 5$ gives
$R^2 \approx 0.96$ and residuals $2, -1, -2, -1, 2$. The residuals satisfy both
normal equations, so they sum to zero and are uncorrelated with $x$, and yet
they follow a parabola. A high $R^2$ never certifies the shape.

**Dependent errors.** The following simulation fits a line to 30 points in
time order whose errors follow an autoregression, $\varepsilon_t = 0.8\,\varepsilon_{t-1} + \eta_t$.
It compares the true spread of $\hat\beta_1$ with the standard error the usual
formula reports, and checks how often the nominal 95% interval covers the true
slope.

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(0)
n, reps, phi = 30, 20_000, 0.8
x = np.linspace(0, 10, n)
xc = x - x.mean()
e = np.zeros((reps, n))
e[:, 0] = rng.standard_normal(reps) / np.sqrt(1 - phi**2)
for t in range(1, n):                      # AR(1) errors in time order
    e[:, t] = phi * e[:, t - 1] + rng.standard_normal(reps)
y = 1 + 2 * x + e
b1 = (y * xc).sum(1) / (xc**2).sum()
b0 = y.mean(1) - b1 * x.mean()
rss = ((y - b0[:, None] - b1[:, None] * x)**2).sum(1)
se = np.sqrt(rss / (n - 2) / (xc**2).sum())
cover = np.abs(b1 - 2) < stats.t.ppf(0.975, n - 2) * se
print(b1.std(), se.mean(), cover.mean())
```

The true standard deviation of $\hat\beta_1$ is about 0.24, the reported
standard error averages about 0.078, and the "95%" interval covers the truth
about 49% of the time. The slope is still unbiased. What fails is the
variance formula, which assumed independence, and the failure is a factor of
three. Replace the errors with independent ones whose standard deviation grows
from 0.2 to 4.2 across the range and coverage drops only to about 93%.
Unequal variance hurts much less than dependence.

**Errors in $x$.** Let the true predictor be $X \sim N(0, 1)$ with
$Y = 3X + \varepsilon$, but record $W = X + U$ with $U \sim N(0, 1)$
independent. The fitted slope of $Y$ on $W$ converges to
$3 \times 1/(1 + 1) = 1.5$. In a simulation with two million points it comes
out at 1.499. More data sharpens the estimate of the wrong number. This is
the same attenuation factor $\sigma_X^2/(\sigma_X^2 + \sigma_U^2)$ that
[Correlation](/book/03-correlation) found for $\rho$.

**One influential point.** Add a ninth student to the school data who studied
20 hours and scored 60. The fitted slope falls from 3.76 to 0.45. The
ordinary residual of the added point is only $-9.6$, smaller in size than
the residual of the student at 9 hours, which is $13.4$. The point is invisible
in a list of residuals because it dragged the line towards itself. The
quantity that exposes it is the fitted value's variance from the preceding
section, divided by $\sigma^2$:

$$h_i = \frac1n + \frac{(x_i - \bar x)^2}{S_{xx}},$$

called the **leverage**. The added point has $h \approx 0.84$, while no other
point exceeds 0.23. Refit without it and its residual from the eight-point line
is $60 - 118.8 = -58.8$. The postgraduate deep dive shows that this deleted residual
always equals $e_i/(1 - h_i)$, and here $-9.59/(1 - 0.837) \approx -58.8$.

## The regression fallacy and the symmetric line

**Why predictions have less spread than data.** The fitted values satisfy
$\hat y_i - \bar y = r\,(s_y/s_x)(x_i - \bar x)$, so their variance is
$r^2s_y^2$, while the observed $y_i$ have variance $s_y^2$. The missing
$(1 - r^2)s_y^2$ is the residual variance. The fitted values are always less
spread out than the data they predict, and that is regression to the mean
seen as a variance identity. The spread of the population does not shrink;
only the spread of the predictions does.

This is why a test-retest design misleads. Pick the students with the top
scores on one test, and even a test with no learning effect will show them
falling back on the retest. In standard units, or when both tests have the
same standard deviation, their expected second score is $r$ times their first
score's distance from the mean. Kahneman's well-known account of flight
instructors, who concluded that praise made pilots worse and criticism made
them better, is this identity mistaken for a causal effect.

**A line that treats $x$ and $y$ alike.** The $y$-on-$x$ line minimises vertical
gaps and the $x$-on-$y$ line horizontal ones. If neither variable is the one
being predicted, you can minimise perpendicular distances instead. For a line
through $(\bar x, \bar y)$ with slope $b$, the squared perpendicular distance of
a point is $(d_y - bd_x)^2/(1 + b^2)$, so you minimise

$$f(b) = \frac{S_{yy} - 2bS_{xy} + b^2S_{xx}}{1 + b^2}.$$

Setting $f'(b) = 0$ and simplifying gives the quadratic
$S_{xy}b^2 + (S_{xx} - S_{yy})b - S_{xy} = 0$, whose root with the sign of
$S_{xy}$ is

$$b_\perp = \frac{(S_{yy} - S_{xx}) + \sqrt{(S_{yy} - S_{xx})^2 + 4S_{xy}^2}}{2S_{xy}}.$$

This is **orthogonal regression**, and its direction is the first principal
component of the centred data. For the school data, $b_\perp \approx 3.804$.
It lies between the $y$-on-$x$ slope, 3.762, and the reciprocal of the
$x$-on-$y$ slope, 3.807, as it always does for positive $r$. It has two
weaknesses. It depends on the units, so measuring hours in minutes changes the
fitted line, not only its scale. It is the right estimator for
errors in both variables only when the two error variances are equal. With a
known ratio of error variances, the generalisation is Deming regression.

## An extended example: calibrating a sensor

Calibration is the application where every formula in this chapter gets used
at once. A temperature sensor outputs a voltage. To calibrate it, you place it
in baths held at ten known temperatures and record the output. The following
table lists the readings.

| Temperature $x$ (°C) | 0 | 10 | 20 | 30 | 40 | 50 | 60 | 70 | 80 | 90 |
|---|---|---|---|---|---|---|---|---|---|---|
| Output $y$ (mV) | 11.6 | 53.9 | 93.1 | 136.2 | 175.8 | 216.4 | 256.1 | 297.9 | 339.8 | 381.2 |

Here the design is chosen: the temperatures are set by you and known
exactly, which is the fixed-$x$ model of the core tier in its most honest form.

**The fit.** With $\bar x = 45$, $S_{xx} = 8250$, and $\bar y = 196.2$, least
squares gives $\hat\beta_1 \approx 4.092$ mV per degree and
$\hat\beta_0 \approx 12.05$ mV. The residuals run from $-1.48$ to $1.38$ with no
visible pattern, and $R^2$ exceeds 0.9999.

**The noise.** $\text{RSS}/(n - 2)$ gives $\hat\sigma \approx 0.94$ mV, so the
slope's standard error is $0.94/\sqrt{8250} \approx 0.0104$. With
$t_{8, 0.025} \approx 2.306$, a 95% interval for the sensitivity is
$4.092 \pm 0.024$, from 4.068 to 4.116 mV per degree. Spreading the bath
temperatures across the whole working range is what made $S_{xx}$ large and
the interval narrow.

**Using the line backwards.** In service, the sensor reads 200 mV and you want
the temperature. Solve the fitted line for $x$:
$\hat x_0 = (200 - 12.05)/4.092 \approx 45.9$ °C. Its uncertainty comes mostly
from the fresh reading's own noise. The prediction standard error of a
reading at that temperature is
$\hat\sigma\sqrt{1 + 1/n + (\hat x_0 - \bar x)^2/S_{xx}} \approx 0.99$ mV, and
dividing by the slope converts it to about 0.24 °C. A rough 95% band is
$45.9 \pm 0.56$ °C. This approximation ignores the uncertainty in the slope
itself, which is small here because the slope's relative error is only
0.25%. Notice what you did *not* do: you did not regress temperature on
voltage. The physics runs from temperature to voltage, the noise sits in the
voltage, and the model that matches those facts is the one to fit and then
invert.

## How this chapter connects

The results here reappear throughout the book, as the following list shows:

- [Correlation](/book/03-correlation) supplied $r$, and this chapter turns it
  into a slope, $\hat\beta_1 = r\,s_y/s_x$. The $t$ test for $\rho = 0$ there is
  this chapter's slope test in disguise.
- [Sampling distributions](/book/11-sampling-distributions) and
  [Confidence intervals](/book/16-confidence-intervals) supply the $t$
  distribution that turns $\hat\beta_1$ and its standard error into intervals.
- [The linear model](/book/22-the-linear-model) rewrites every formula here in
  matrix form, where the same derivations cover any number of predictors.
- [Model selection and regularisation](/book/25-model-selection-and-regularisation)
  asks what to do when a line, or a curve, fits the sample better than it will
  fit fresh data.
- [Causal questions](/book/26-causal-questions) says when a slope can be read
  as the effect of changing $x$, which no amount of fitting guarantees.
- [Data in time](/book/27-data-in-time) deals with the dependent errors that
  broke the variance formula in the simulation earlier.

## Further reading

- [MIT 18.650, lecture 7: regression](https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/resources/lecture-7-regression/).
  Slides that move from the scalar derivation to the matrix form, a useful
  bridge to the postgraduate tier.
- [Shalizi, CMU 36-401 lecture notes](https://www.stat.cmu.edu/~cshalizi/mreg/15/lectures/).
  Careful notes on simple linear regression, with long discussions of what
  each assumption buys and what breaks without it.
- [Wasserman, *All of Statistics*](https://www.stat.cmu.edu/~larry/all-of-statistics/).
  Chapter 13 covers least squares, its sampling theory, and prediction
  intervals concisely.
- [Stanton, "Galton, Pearson, and the peas" (2001)](https://jse.amstat.org/v9n3/stanton.html).
  The history of regression to the mean, which explains why the idea was
  discovered before the method.
