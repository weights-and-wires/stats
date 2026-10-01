---
tier: undergrad
minutes: 18
sources:
  - "Wackerly §11.1–11.4"
  - "Weiss ch. 14–15"
questions:
  - q: "Derive $\\hat\\beta_1 = S_{xy}/S_{xx}$ from the least squares criterion, starting from the normal equations."
    a: "Minimising $S(\\beta_0,\\beta_1) = \\sum_i (y_i - \\beta_0 - \\beta_1 x_i)^2$ means setting both partial derivatives to zero. The $\\beta_0$ equation gives $\\sum_i y_i = n\\beta_0 + \\beta_1 \\sum_i x_i$, which rearranges to $\\beta_0 = \\bar y - \\beta_1 \\bar x$. Substituting this into the $\\beta_1$ equation, $\\sum_i x_i y_i = \\beta_0 \\sum_i x_i + \\beta_1 \\sum_i x_i^2$, and simplifying using $\\bar x$ and $\\bar y$ turns it into $S_{xy} = \\beta_1 S_{xx}$, so $\\hat\\beta_1 = S_{xy}/S_{xx}$."
  - q: "Why is $\\hat\\beta_1$ unbiased for $\\beta_1$ even without assuming the errors are normal?"
    a: "Write $\\hat\\beta_1 = \\sum_i c_i Y_i$ with $c_i = (x_i - \\bar x)/S_{xx}$, using $\\sum_i c_i = 0$ and $\\sum_i c_i x_i = 1$. Then $\\mathbb{E}[\\hat\\beta_1] = \\sum_i c_i \\mathbb{E}[Y_i] = \\sum_i c_i(\\beta_0 + \\beta_1 x_i) = \\beta_0 \\sum_i c_i + \\beta_1 \\sum_i c_i x_i = \\beta_1$. The argument only used linearity of expectation and $\\mathbb{E}[\\varepsilon_i] = 0$, so the shape of the error distribution never entered."
  - q: "Why does dividing the residual sum of squares by $n - 2$, rather than $n$, give an unbiased estimator of $\\sigma^2$?"
    a: "Fitting the line spends two degrees of freedom, one for $\\hat\\beta_0$ and one for $\\hat\\beta_1$, and the residuals satisfy two linear constraints as a result: $\\sum_i e_i = 0$ and $\\sum_i e_i x_i = 0$, which follow directly from the normal equations. Only $n - 2$ of the $n$ residuals are free to vary once those constraints hold, and $\\mathbb{E}[\\text{RSS}] = (n-2)\\sigma^2$, which is why $\\hat\\sigma^2 = \\text{RSS}/(n-2)$ is unbiased and dividing by $n$ would understate $\\sigma^2$."
  - q: "Explain why regression to the mean is a mathematical consequence of the model, not evidence that an effect is fading."
    a: "In standardised terms the fitted line says $\\hat z_y = r\\, z_x$, where $z_x$ and $z_y$ are $x$ and $y$ expressed in standard deviations from their means. Since $|r| \\le 1$, $|\\hat z_y| \\le |z_x|$ whenever $|r| < 1$, so every prediction sits closer to zero, its own mean, than the $x$-value that produced it did to its mean. This happens for any two variables with imperfect correlation, purely from the algebra of the fitted line, regardless of whether anything in the world is actually regressing towards anything."
---

The school tier asserted $b = S_{xy}/S_{xx}$ and $a = \bar y - b\bar x$ and
showed you how to use them. Neither formula was derived, and neither
followed from anything beyond "this is the rule." This tier earns them, by
setting up a model of how the data were generated and minimising over that
model with calculus rather than asserting a shortcut.

## What you already know

- $S_{xx} = \sum_i (x_i - \bar x)^2$ and $S_{xy} = \sum_i (x_i - \bar x)(y_i - \bar y)$,
  and the correlation coefficient is $r = S_{xy}/\sqrt{S_{xx}S_{yy}}$.
- Expectation is linear, with no assumption about dependence between terms.
- For independent random variables, the variance of a sum is the sum of the
  variances.
- An estimator is unbiased when its expectation equals the parameter it
  targets.
- $\operatorname{Var}(aX) = a^2 \operatorname{Var}(X)$ for a constant $a$.

## The model behind the line

Treat the $x_i$ as fixed, known numbers — the hours a particular student
studied, not a random draw — and treat the marks as random. The **simple
linear regression model** says

$$Y_i = \beta_0 + \beta_1 x_i + \varepsilon_i, \qquad i = 1,\dots,n$$

where $\varepsilon_1,\dots,\varepsilon_n$ are independent random variables
with $\mathbb{E}[\varepsilon_i] = 0$ and $\operatorname{Var}(\varepsilon_i) = \sigma^2$
for every $i$. The error $\varepsilon_i$ is everything about student $i$'s
mark that hours studied does not explain: how well they slept, how the paper
was set, ordinary noise. Because $Y_i$ is a function of the random
$\varepsilon_i$, it is itself a random variable with
$\mathbb{E}[Y_i] = \beta_0 + \beta_1 x_i$ and $\operatorname{Var}(Y_i) = \sigma^2$.
The line through the population, $\beta_0 + \beta_1 x$, is the average mark
at each hours value; a real student's mark scatters around it by $\varepsilon_i$.

## Deriving the least squares estimates

The least squares estimates $\hat\beta_0, \hat\beta_1$ minimise the sum of
squared vertical gaps between the data and the line:

$$S(\beta_0, \beta_1) = \sum_{i=1}^n (y_i - \beta_0 - \beta_1 x_i)^2$$

Differentiate with respect to each parameter and set both derivatives to
zero. With respect to $\beta_0$:

$$\frac{\partial S}{\partial \beta_0} = -2\sum_{i=1}^n (y_i - \beta_0 - \beta_1 x_i) = 0
\quad\Longrightarrow\quad
\sum_{i=1}^n y_i = n\beta_0 + \beta_1 \sum_{i=1}^n x_i$$

With respect to $\beta_1$:

$$\frac{\partial S}{\partial \beta_1} = -2\sum_{i=1}^n x_i(y_i - \beta_0 - \beta_1 x_i) = 0
\quad\Longrightarrow\quad
\sum_{i=1}^n x_i y_i = \beta_0 \sum_{i=1}^n x_i + \beta_1 \sum_{i=1}^n x_i^2$$

These are the **normal equations**. The first gives
$\hat\beta_0 = \bar y - \hat\beta_1 \bar x$: the line passes through
$(\bar x, \bar y)$ by construction. Substituting into the second and
rewriting the sums in terms of deviations from the means collapses the
system to $S_{xy} = \hat\beta_1 S_{xx}$, so

$$\hat\beta_1 = \frac{S_{xy}}{S_{xx}}$$

Nothing here used a distributional assumption on $\varepsilon_i$. Calculus
and algebra are the entire derivation, which is why the same $b$ formula
worked at the school tier without anyone needing to justify it.

## The estimator's mean and variance

Write $\hat\beta_1$ as a weighted sum of the $Y_i$: with
$c_i = (x_i - \bar x)/S_{xx}$, algebra on the formula above gives
$\hat\beta_1 = \sum_i c_i Y_i$, and the weights satisfy
$\sum_i c_i = 0$ and $\sum_i c_i x_i = 1$.

**Unbiasedness.** Using linearity of expectation and $\mathbb{E}[Y_i] = \beta_0 + \beta_1 x_i$:

$$\mathbb{E}[\hat\beta_1] = \sum_i c_i(\beta_0 + \beta_1 x_i) = \beta_0 \sum_i c_i + \beta_1 \sum_i c_i x_i = \beta_1$$

**Variance.** The $Y_i$ are independent because the $\varepsilon_i$ are, so
the variance of the weighted sum is the sum of the weighted variances:

$$\operatorname{Var}(\hat\beta_1) = \sum_i c_i^2 \operatorname{Var}(Y_i)
= \sigma^2 \sum_i c_i^2
= \sigma^2 \cdot \frac{\sum_i (x_i - \bar x)^2}{S_{xx}^2}
= \frac{\sigma^2}{S_{xx}}$$

Two consequences follow directly. Spreading the $x_i$ out, which increases
$S_{xx}$, shrinks $\operatorname{Var}(\hat\beta_1)$ without touching $n$: where
you place your measurements matters, not only how many you take. And because
$\sigma^2$ is rarely known, you estimate it from the data.

## Estimating $\sigma^2$

The **residual sum of squares** is $\text{RSS} = \sum_i (y_i - \hat y_i)^2$,
built from the same residuals the school tier read off one at a time. Fitting
the line consumes two degrees of freedom, and the residuals obey two linear
constraints as a direct consequence of the normal equations:
$\sum_i e_i = 0$ and $\sum_i e_i x_i = 0$. Only $n - 2$ of the $n$ residuals
are free once those hold, which is why

$$\hat\sigma^2 = \frac{\text{RSS}}{n-2}$$

is the unbiased estimator of $\sigma^2$, and why the divisor is $n - 2$
rather than $n$: the same logic that made the sample variance divide by
$n - 1$ after estimating one mean now costs a second degree of freedom for
estimating a second parameter, the slope.

## Partitioning variance: SST, SSR, SSE, and R²

Every deviation of $y_i$ from $\bar y$ splits into a piece the line explains
and a piece it does not: $y_i - \bar y = (\hat y_i - \bar y) + (y_i - \hat y_i)$.
Squaring both sides and summing over $i$, the cross term vanishes because
the residuals are uncorrelated with the fitted values in this decomposition,
leaving

$$\underbrace{\sum_i (y_i - \bar y)^2}_{\text{SST}} =
\underbrace{\sum_i (\hat y_i - \bar y)^2}_{\text{SSR}} +
\underbrace{\sum_i (y_i - \hat y_i)^2}_{\text{SSE}}$$

SST is the total variation in $y$, SSR is the variation the line accounts
for, and SSE is the RSS from the previous section under another name. From
this decomposition, $R^2 = \text{SSR}/\text{SST} = 1 - \text{SSE}/\text{SST}$,
which is algebraically the same number as the $R^2 = S_{xy}^2/(S_{xx}S_{yy})$
the school tier computed directly, and equals $r^2$.

## Regression to the mean

Standardise both variables: $z_x = (x - \bar x)/s_x$ and $z_y = (y - \bar y)/s_y$,
where $s_x = \sqrt{S_{xx}/(n-1)}$ and $s_y = \sqrt{S_{yy}/(n-1)}$. Since
$r = S_{xy}/\sqrt{S_{xx}S_{yy}}$, the slope rewrites as
$\hat\beta_1 = S_{xy}/S_{xx} = r\, s_y/s_x$. Substituting into the fitted
line and rearranging:

$$\hat y - \bar y = \hat\beta_1(x - \bar x) = r\,\frac{s_y}{s_x}(x - \bar x)
\quad\Longrightarrow\quad
\hat z_y = r\, z_x$$

Because $|r| \le 1$, a predicted $z$-score is never larger in magnitude than
the $z$-score that produced it, whenever $|r| < 1$. A student two standard
deviations above average on hours studied is predicted to score less than
two standard deviations above average on marks. This is not a claim about
anything fading over time or effort. It is what the fitted line does to any
$x$-value whenever the two variables are not perfectly correlated.

## Assumptions and when they fail

- **Linearity.** The model assumes $\mathbb{E}[Y_i] = \beta_0 + \beta_1 x_i$
  is exactly a straight line. If the true relationship curves, the fitted
  line under-predicts in some parts of the range and over-predicts in
  others, and a plot of residuals against $x$ shows a curved pattern instead
  of random scatter.
- **Independence.** The derivation of $\operatorname{Var}(\hat\beta_1) = \sigma^2/S_{xx}$
  needs the $\varepsilon_i$ to be independent. Time-ordered or clustered data
  break this, and ignoring it reports a standard error smaller than the true
  one, the same failure the sampling chapter warned about for $\bar X$.
- **Constant variance.** If $\operatorname{Var}(\varepsilon_i)$ changes with
  $x_i$, $\hat\beta_1$ stays unbiased, but it is no longer the estimator with
  the smallest possible variance, and the formula above no longer gives its
  true variance.
- **$x$ measured without error.** The model treats each $x_i$ as known
  exactly. If $x$ is itself measured with noise, the fitted slope is biased
  towards zero rather than merely imprecise, a distortion that more data
  does not repair.
- **No systematic missing effect.** If something correlated with $x$ and
  left out of the model shifts $\mathbb{E}[\varepsilon_i]$ away from zero for
  some students, $\hat\beta_1$ is biased, not only noisy.

## A worked example

The following code fits the line from the school tier's dataset and checks
the formulas above against it.

```python
import numpy as np
from scipy import stats

x = np.array([2, 3, 4, 5, 6, 7, 8, 9])
y = np.array([50, 55, 59, 64, 66, 70, 72, 78])

fit = stats.linregress(x, y)
n = len(x)
resid = y - (fit.intercept + fit.slope * x)
rss = np.sum(resid ** 2)
sigma_hat = np.sqrt(rss / (n - 2))
se_slope = sigma_hat / np.sqrt(np.sum((x - x.mean()) ** 2))

print(fit.slope, fit.intercept, fit.rvalue ** 2, se_slope)
```

This prints a slope of about 3.76 and an intercept of about 43.56, along with
$R^2 \approx 0.988$. The school tier's intercept of 43.57 comes from rounding
the slope to 3.76 before computing $\bar y - b\bar x$. The estimated $\sigma$ works
out to about 1.09 marks, and the standard error of the slope,
$\hat\sigma/\sqrt{S_{xx}} \approx 0.17$, is small relative to the slope
itself. That comparison, an estimate against its own standard error, is the
first hint of a test statistic, and turning that hint into a rigorous claim
is exactly what a later chapter on confidence intervals does with this same
$\sigma^2/S_{xx}$ formula.

## Stepping up

This tier treated the $x_i$ as ordinary fixed numbers and derived everything
using vector-free calculus, one partial derivative at a time. The
postgraduate tier repackages the entire argument as geometry: $\hat\beta$
becomes the orthogonal projection of the data vector $y$ onto the column
space of a design matrix $X$, and the normal equations become the statement
that the residual vector is perpendicular to that space. That reframing is
not decoration. It is what turns SST = SSR + SSE into the Pythagorean
theorem instead of an algebraic coincidence, what makes the Gauss-Markov
theorem provable in one line, and what extends everything here, unchanged in
form, to a line with many inputs instead of one.
