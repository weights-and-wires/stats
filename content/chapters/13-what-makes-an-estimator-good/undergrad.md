---
tier: undergrad
minutes: 18
sources:
  - "Wackerly §8.1–8.4, §9.1–9.3, §9.6"
questions:
  - q: "Derive the mean squared error decomposition $\\operatorname{MSE}(\\hat\\theta) = \\operatorname{Var}(\\hat\\theta) + \\operatorname{Bias}(\\hat\\theta)^2$."
    a: "Write $\\operatorname{MSE}(\\hat\\theta) = \\mathbb{E}[(\\hat\\theta - \\theta)^2]$ and add and subtract $\\mathbb{E}[\\hat\\theta]$ inside the square: $\\mathbb{E}[((\\hat\\theta - \\mathbb{E}[\\hat\\theta]) + (\\mathbb{E}[\\hat\\theta] - \\theta))^2]$. Expanding the square gives three terms: $\\operatorname{Var}(\\hat\\theta)$, twice the cross term $(\\mathbb{E}[\\hat\\theta]-\\theta)\\mathbb{E}[\\hat\\theta - \\mathbb{E}[\\hat\\theta]]$, and $\\operatorname{Bias}(\\hat\\theta)^2$. The cross term vanishes because $\\mathbb{E}[\\hat\\theta - \\mathbb{E}[\\hat\\theta]] = 0$, leaving $\\operatorname{Var}(\\hat\\theta) + \\operatorname{Bias}(\\hat\\theta)^2$."
  - q: "Under normality, why does dividing by $n+1$ rather than $n-1$ give a smaller mean squared error for estimating $\\sigma^2$, even though it is biased?"
    a: "Every estimator of the form $\\hat\\theta_c = cW$, where $W = \\sum_i (X_i - \\bar X)^2$, trades bias against variance as $c$ changes: larger $c$ reduces the downward bias but increases the variance, because $\\operatorname{Var}(W)$ scales like $c^2$. Minimising $\\operatorname{MSE}(c) = \\operatorname{Var}(cW) + \\operatorname{Bias}(cW)^2$ over $c$ gives $c^* = 1/(n+1)$, which is smaller than $1/(n-1)$ and therefore biased downward, but its total mean squared error, $2\\sigma^4/(n+1)$, is strictly less than the unbiased estimator's $2\\sigma^4/(n-1)$ for every finite $n$."
  - q: "Why is the sample mean typically more efficient than the sample median for a normal population, and by how much?"
    a: "For a normal population both are unbiased for $\\mu$, so comparing them means comparing variances. $\\operatorname{Var}(\\bar X) = \\sigma^2/n$, while the sample median has asymptotic variance $(\\pi/2)\\sigma^2/n$, larger by a factor of $\\pi/2 \\approx 1.57$. The relative efficiency of the median to the mean is therefore $2/\\pi \\approx 0.637$: the median needs roughly 57% more observations to match the mean's precision under normality."
  - q: "A sample mean and a sample median are both consistent for the population mean of a symmetric distribution. What does consistency add that unbiasedness alone does not?"
    a: "Unbiasedness is a statement about a fixed sample size: the estimator is centred correctly for every $n$. Consistency is a statement about what happens as $n \\to \\infty$: the estimator's distribution collapses onto the true parameter, so the probability of an error larger than any fixed $\\varepsilon$ goes to zero. An estimator can be unbiased at every $n$ and still have a variance that never shrinks, which would make it inconsistent; conversely a biased estimator whose bias vanishes as $n$ grows can still be consistent."
  - q: "Why can the method of moments not be applied to a Cauchy-distributed population?"
    a: "The method of moments needs at least one population moment that exists and depends on the parameter you want. The Cauchy distribution has no finite mean or variance, so there is no moment equation of the form $\\mathbb{E}[X] = g(\\theta)$ to invert. The sample mean itself does not even concentrate as $n$ grows for Cauchy data, so there is nothing for a moment-matching argument to converge to."
---

The school tier compared two recipes for guessing a population's centre by
picture: repeat the survey many times and ask whether the guesses centre
correctly, and how much they scatter. This tier replaces both pictures with
numbers. Bias and variance become quantities you calculate for a specific
estimator, and a single number, the mean squared error, tells you when giving
up a little of the first buys you a large reduction in the second. The
chapter also asks what a good estimator does as $n \to \infty$, and extends
the method of moments to models with more than one parameter.

## What you already know

- A statistic $T(X_1,\dots,X_n)$ is a random variable with its own sampling
  distribution, because it is a function of the random sample.
- $\mathbb{E}[\bar X] = \mu$ and $\operatorname{Var}(\bar X) = \sigma^2/n$ for
  an i.i.d. sample with finite variance.
- Expectation is linear, and for independent random variables the variance of
  a sum is the sum of the variances.
- $X_n \xrightarrow{p} c$ means $P(|X_n - c| > \varepsilon) \to 0$ for every
  $\varepsilon > 0$.
- Chebyshev's inequality: $P(|Y - \mathbb{E}[Y]| \ge k) \le
  \operatorname{Var}(Y)/k^2$ for any random variable $Y$ with finite variance.

## Bias, variance, and mean squared error

Two numbers describe how an estimator $\hat\theta$ of a parameter $\theta$
misses. The **bias** is
$\operatorname{Bias}(\hat\theta) = \mathbb{E}[\hat\theta] - \theta$, the gap between where the estimator points on average and the
truth. The **variance** $\operatorname{Var}(\hat\theta)$ is how much it moves
from sample to sample. An estimator is unbiased exactly when
$\operatorname{Bias}(\hat\theta) = 0$.

The **mean squared error** combines them into a single quantity:

$$\operatorname{MSE}(\hat\theta) = \mathbb{E}[(\hat\theta - \theta)^2]$$

Add and subtract $\mathbb{E}[\hat\theta]$ inside the square:

$$\operatorname{MSE}(\hat\theta) = \mathbb{E}\big[\big((\hat\theta - \mathbb{E}[\hat\theta]) + (\mathbb{E}[\hat\theta] - \theta)\big)^2\big]$$

Expanding the square gives three terms. The cross term is
$2(\mathbb{E}[\hat\theta]-\theta)\,\mathbb{E}[\hat\theta - \mathbb{E}[\hat\theta]]$,
and $\mathbb{E}[\hat\theta - \mathbb{E}[\hat\theta]] = 0$ by definition of the
mean, so the cross term vanishes. What remains is:

$$\operatorname{MSE}(\hat\theta) = \operatorname{Var}(\hat\theta) + \operatorname{Bias}(\hat\theta)^2$$

For an unbiased estimator, mean squared error and variance are the same
quantity. Once bias enters, they are not, and mean squared error is the
number that ranks estimators fairly regardless of whether either one is
unbiased.

## Relative efficiency, and the mean versus the median

Given two estimators $\hat\theta_1$ and $\hat\theta_2$ of the same parameter,
their **relative efficiency** is the ratio of their mean squared errors:

$$\operatorname{eff}(\hat\theta_1, \hat\theta_2) = \frac{\operatorname{MSE}(\hat\theta_2)}{\operatorname{MSE}(\hat\theta_1)}$$

A value above 1 says $\hat\theta_1$ has the smaller mean squared error. For two
unbiased estimators the ratio reduces to a ratio of variances, which is what
the school tier's comparison of the mean and the median was gesturing at
without a number.

For an i.i.d. sample from a normal population, $\operatorname{Var}(\bar X) =
\sigma^2/n$. The sample median is also unbiased for $\mu$ by symmetry, and its
large-sample variance is $(\pi/2)\sigma^2/n$, a standard result of the
asymptotic theory of order statistics. The relative efficiency of the median
to the mean is therefore:

$$\operatorname{eff}(\bar X, \text{median}) = \frac{(\pi/2)\sigma^2/n}{\sigma^2/n} = \frac{\pi}{2} \approx 1.571$$

so the median needs roughly 57% more observations to match the mean's
precision when the population is normal. This is the number behind the school
tier's claim that the mean "usually wanders less": under normality it is
exactly true, and now it has a size.

## Consistency

An estimator sequence $\hat\theta_n$ is **consistent** for $\theta$ if
$\hat\theta_n \xrightarrow{p} \theta$ as $n \to \infty$. Mean squared error
gives a direct route to checking this. By Chebyshev's inequality applied to
$\hat\theta_n - \theta$:

$$P(|\hat\theta_n - \theta| \ge \varepsilon) \le \frac{\mathbb{E}[(\hat\theta_n - \theta)^2]}{\varepsilon^2} = \frac{\operatorname{MSE}(\hat\theta_n)}{\varepsilon^2}$$

If $\operatorname{MSE}(\hat\theta_n) \to 0$, the right-hand side goes to zero
for every fixed $\varepsilon > 0$, which is exactly consistency. Because
$\operatorname{MSE} = \operatorname{Var} + \operatorname{Bias}^2$, this
happens whenever both the variance and the bias vanish as $n$ grows, even if
neither vanishes for any particular finite $n$. For $\bar X$,
$\operatorname{Bias} = 0$ and $\operatorname{Var}(\bar X) = \sigma^2/n \to 0$,
so the sample mean is consistent for $\mu$ whenever $\sigma^2$ is finite.

The **standard error** of an estimator is
$\operatorname{SE}(\hat\theta) = \sqrt{\operatorname{Var}(\hat\theta)}$. In
practice $\sigma^2$ is unknown, so you report the **estimated standard
error**, $\widehat{\operatorname{SE}}(\bar X) = S/\sqrt n$, substituting the
sample standard deviation for the population one.

## Why $S^2$ divides by $n-1$

Write $S^2 = \frac{1}{n-1}\sum_{i=1}^n (X_i - \bar X)^2$. To check its bias,
use the identity:

$$\sum_{i=1}^n (X_i - \bar X)^2 = \sum_{i=1}^n (X_i - \mu)^2 - n(\bar X - \mu)^2$$

Taking expectations, $\mathbb{E}\big[\sum_i (X_i-\mu)^2\big] = n\sigma^2$ and
$\mathbb{E}[n(\bar X - \mu)^2] = n\operatorname{Var}(\bar X) = \sigma^2$, so:

$$\mathbb{E}\Big[\sum_{i=1}^n (X_i - \bar X)^2\Big] = n\sigma^2 - \sigma^2 = (n-1)\sigma^2$$

Dividing by $n-1$ rather than $n$ is exactly what makes $\mathbb{E}[S^2] =
\sigma^2$. Dividing by $n$ instead gives an estimator with expectation
$(n-1)\sigma^2/n$, biased downward by a factor that shrinks toward 1 as $n$
grows but is never exactly 1 for finite $n$.

## Method of moments in general

For a model with $k$ unknown parameters $\theta = (\theta_1,\dots,\theta_k)$,
write the first $k$ population moments as functions of $\theta$:
$\mu_j(\theta) = \mathbb{E}[X^j]$ for $j = 1,\dots,k$. The method of moments
solves the system of equations obtained by matching each population moment to
its sample counterpart, $m_j = n^{-1}\sum_i x_i^j = \mu_j(\hat\theta)$, for
$\hat\theta$.

For the Gamma$(\alpha, \beta)$ distribution, the first two raw moments are
$\mu_1 = \alpha\beta$ and $\mu_2 = \alpha\beta^2 + (\alpha\beta)^2$. Matching them
to $m_1 = \bar x$ and $m_2 = n^{-1}\sum_i x_i^2$, and writing
$\hat\sigma^2 = m_2 - m_1^2 = n^{-1}\sum_i (x_i - \bar x)^2$, gives
$\bar x = \hat\alpha\hat\beta$ and $\hat\sigma^2 = \hat\alpha\hat\beta^2$.
Dividing the second equation by the first eliminates $\hat\alpha$ and solves
for $\hat\beta$, then substitutes back:

$$\hat\beta = \frac{\hat\sigma^2}{\bar x}, \qquad \hat\alpha = \frac{\bar x^2}{\hat\sigma^2}$$

The moment equations produce the divide-by-$n$ variance $\hat\sigma^2$, not
$s^2$. Some texts substitute $s^2$, which changes the estimates by the factor
$(n-1)/n$ and gives the same large-sample behaviour.

## An example where a biased estimator beats the unbiased one

Consider estimators of $\sigma^2$ of the form $\hat\theta_c = cW$, where
$W = \sum_{i=1}^n (X_i - \bar X)^2$ and $c > 0$ is a constant you choose. Under
a normal population, $W/\sigma^2$ has a $\chi^2_{n-1}$ distribution, so
$\mathbb{E}[W] = (n-1)\sigma^2$ and $\operatorname{Var}(W) =
2(n-1)\sigma^4$, using the mean and variance of a chi-squared distribution.

The bias and variance of $\hat\theta_c$ follow directly:

$$\operatorname{Bias}(\hat\theta_c) = c(n-1)\sigma^2 - \sigma^2, \qquad \operatorname{Var}(\hat\theta_c) = 2c^2(n-1)\sigma^4$$

Writing $k = n-1$ and collecting the mean squared error as a function of $c$:

$$\operatorname{MSE}(c) = 2c^2 k \sigma^4 + (ck-1)^2\sigma^4$$

Differentiating with respect to $c$ and setting the result to zero gives
$c^*(k+2) = 1$, so $c^* = 1/(k+2) = 1/(n+1)$. This is smaller than $1/(n-1)$,
so $\hat\theta_{c^*}$ is biased downward, and it differs from the maximum
likelihood choice $c = 1/n$ too. Substituting $c^*$ back gives
$\operatorname{MSE}(c^*) = 2\sigma^4/(n+1)$, compared with
$\operatorname{MSE}(1/(n-1)) = 2\sigma^4/(n-1)$ for the unbiased $S^2$. Since
$2\sigma^4/(n+1) < 2\sigma^4/(n-1)$ for every finite $n$, dividing by $n+1$
strictly beats dividing by $n-1$ on mean squared error, even though only the
second is unbiased. The trade-off the school tier named in words is, here, an
inequality you can verify by substitution.

## Assumptions and when they fail

- **Finite variance.** Every quantity above assumes $\sigma^2 < \infty$. For a
  Cauchy population, $\sigma^2$ does not exist, so mean squared error is
  undefined and the sample mean carries no advantage in precision over a
  single observation.
- **Normality, for the exact optimal constant.** The value $c^* = 1/(n+1)$
  relies on $W$ having an exact $\chi^2_{n-1}$ distribution, which needs a
  normal population. Under a different distribution, the optimal $c$ shifts,
  though the qualitative lesson, that some bias can buy a larger reduction in
  variance, survives.
- **Large-sample approximation for the median.** The variance $(\pi/2)\sigma^2/n$
  for the sample median is an asymptotic approximation that also requires the
  population density to be positive and smooth at the median. It is not exact
  for small $n$, and it fails outright at a point where the density is zero or
  discontinuous.
- **Existence and invertibility of moments.** The method of moments needs
  population moments that exist and a mapping from moments to parameters that
  can be solved. A Cauchy population has neither, so the recipe cannot be
  applied at all.
- **Consistency is a statement about the limit, not about your $n$.** Showing
  $\operatorname{MSE}(\hat\theta_n) \to 0$ says nothing about how large the
  mean squared error is at the particular $n$ you have; a consistent estimator
  can still be a poor choice at a finite, realistic sample size.

## A worked example

Six days of rainfall, in millimetres, are modelled as independent draws from a
Gamma$(\alpha,\beta)$ distribution: 3.2, 5.1, 2.8, 6.4, 4.0, 3.9.

**Step 1.** Compute the sample mean.

$$\bar x = \frac{3.2+5.1+2.8+6.4+4.0+3.9}{6} = \frac{25.4}{6} \approx 4.233$$

**Step 2.** Compute the divide-by-$n$ variance that the second moment equation
uses.

$$\hat\sigma^2 = \frac{(-1.033)^2+(0.867)^2+(-1.433)^2+(2.167)^2+(-0.233)^2+(-0.333)^2}{6} \approx \frac{8.733}{6} \approx 1.456$$

**Step 3.** Apply the method of moments formulas for the gamma distribution.

$$\hat\beta = \frac{\hat\sigma^2}{\bar x} = \frac{1.456}{4.233} \approx 0.344, \qquad \hat\alpha = \frac{\bar x^2}{\hat\sigma^2} = \frac{4.233^2}{1.456} \approx 12.31$$

The fitted gamma distribution has shape parameter near 12.3 and scale near
0.34 mm, and $\hat\alpha\hat\beta \approx 4.23$ mm recovers the sample mean,
as the moment equations guarantee.

```python
import numpy as np

rain = np.array([3.2, 5.1, 2.8, 6.4, 4.0, 3.9])
xbar, v = rain.mean(), rain.var()  # divide by n, as the moment equations give
beta_hat = v / xbar
alpha_hat = xbar**2 / v
```

## Stepping up

This tier ranked estimators by a single loss, squared error, and treated
mean squared error as the final word. The postgraduate tier generalises the
loss to an arbitrary function of the error and shows that the resulting risk
function usually crosses between competing estimators, so no estimator
minimises risk at every parameter value at once. That forces a choice: restrict
attention to a smaller class of estimators, such as the unbiased ones, or
summarise the whole risk function into a single number through a Bayes or
minimax criterion. It also delivers a genuinely surprising fact this tier's
tools cannot reach: in three or more dimensions, the sample mean itself can be
beaten everywhere by another estimator.
