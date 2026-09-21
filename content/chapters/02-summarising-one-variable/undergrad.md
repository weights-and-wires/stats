---
tier: undergrad
minutes: 16
sources:
  - "Wackerly §1.3"
  - "Weiss ch. 3"
questions:
  - q: "Derive $\\mathbb{E}\\left[\\sum_i (X_i - \\bar X)^2\\right] = (n-1)\\sigma^2$ and say what the lost degree of freedom is."
    a: "Write $\\sum_i (X_i - \\bar X)^2 = \\sum_i (X_i - \\mu)^2 - n(\\bar X - \\mu)^2$, which follows from expanding $(X_i-\\mu)-(\\bar X - \\mu)$ and using $\\sum_i(X_i-\\mu) = n(\\bar X - \\mu)$. Taking expectations, $\\mathbb{E}[\\sum_i(X_i-\\mu)^2] = n\\sigma^2$ and $\\mathbb{E}[n(\\bar X-\\mu)^2] = n\\operatorname{Var}(\\bar X) = \\sigma^2$, so the total is $n\\sigma^2 - \\sigma^2 = (n-1)\\sigma^2$. The lost degree of freedom is the one linear constraint $\\sum_i(X_i - \\bar X) = 0$: once you know $\\bar X$ and any $n-1$ of the deviations, the last one is determined, so only $n-1$ of the $n$ deviations carry independent information about spread."
  - q: "Why is the breakdown point of the sample mean exactly $0$?"
    a: "Take any sample of size $n$ and replace a single observation with an arbitrarily large value $M$. The sample mean contains that value with weight $1/n$, so the mean grows without bound as $M \\to \\infty$, no matter how large $n$ is. Because a single corrupted point, an arbitrarily small fraction $1/n$ of the data, suffices to send the estimator to infinity, the breakdown point is $0$ for every sample size."
  - q: "State Chebyshev's inequality and explain what 'distribution-free' means about it."
    a: "For a random variable $X$ with finite mean $\\mu$ and variance $\\sigma^2$, $P(|X - \\mu| \\ge k\\sigma) \\le 1/k^2$ for any $k > 0$. It is distribution-free because the bound holds for every distribution with a finite variance, whether it is normal, skewed, or bimodal; the proof uses only Markov's inequality applied to $(X-\\mu)^2$ and never refers to the shape of the distribution. The price of that generality is looseness: for a distribution you know to be roughly bell-shaped, the true probability at $k=2$ is closer to 0.05 than to Chebyshev's bound of 0.25."
  - q: "Why is sample kurtosis described as a poor estimator, even though it is unbiased in large samples?"
    a: "Kurtosis is a fourth moment, and fourth moments are dominated by the most extreme few observations in the sample, since a single large deviation gets raised to the fourth power. This gives the sample kurtosis a very large variance relative to its mean, so a single unusual observation, or a sample that is not especially large, can move the estimate by an amount far bigger than the quantity it is meant to detect. Reliable estimation of kurtosis typically needs a much larger sample than reliable estimation of the mean or variance."
---

The school tier treated the reading-challenge numbers as a fixed list and
asked what single numbers describe it. That question has a different shape
once you remember the list is a sample: draw a different 12 students and you
get different numbers, so the mean, the variance, and the quartiles you
compute are themselves outcomes of a random process. This tier asks what
each of them is estimating, how good an estimator it is, and what happens
when a summary meets data it was not designed for.

## What you already know

- $X_1, \dots, X_n$ i.i.d. means independent draws from one common
  distribution $F$, and a statistic is a function of them.
- $\mathbb{E}[\bar X] = \mu$ and $\operatorname{Var}(\bar X) = \sigma^2/n$ for
  an i.i.d. sample with finite variance.
- $\operatorname{Bias}(\hat\theta) = \mathbb{E}[\hat\theta] - \theta$, and an
  estimator is unbiased when this is zero.
- Expectation is linear, regardless of dependence between the terms.
- $\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y)$
  for independent $X$ and $Y$.

## Sample moments as estimators

The population has moments: the mean $\mu = \mathbb{E}[X]$, the variance
$\sigma^2 = \mathbb{E}[(X-\mu)^2]$, and higher central moments
$\mu_k = \mathbb{E}[(X-\mu)^k]$. Each one is a fixed, unknown number attached
to $F$. The **sample moments** are the matching quantities computed from
data: $\bar X$ for $\mu$, and

$$m_k = \frac{1}{n}\sum_{i=1}^{n} (X_i - \bar X)^k$$

for $\mu_k$. The idea behind every summary statistic in this chapter is the
same one: wherever a population quantity is defined as an average over the
whole distribution, replace that average with an average over your sample.
$\bar X$ estimates $\mu$ this way, and $m_2$ is a natural first attempt at
estimating $\sigma^2$.

## Why the sample variance divides by $n - 1$

The school tier computed $s^2 = \frac{1}{n}\sum_i(x_i - \bar x)^2$, treating
the 12 values as the whole dataset of interest. As an estimator of the
population variance $\sigma^2$, that same formula, applied to a random
sample, is biased downward. Write $S^2$, dividing by $n-1$, for the corrected
version, and derive why the correction is needed.

Expand the identity relating deviations from the sample mean to deviations
from the true mean $\mu$:

$$\sum_{i=1}^{n}(X_i - \bar X)^2 = \sum_{i=1}^{n}\big[(X_i-\mu) - (\bar X - \mu)\big]^2
= \sum_{i=1}^{n}(X_i-\mu)^2 - 2(\bar X - \mu)\sum_{i=1}^{n}(X_i-\mu) + n(\bar X-\mu)^2$$

The middle sum is $\sum_i (X_i - \mu) = n(\bar X - \mu)$, so the middle term
becomes $-2n(\bar X-\mu)^2$, and the whole expression collapses to

$$\sum_{i=1}^{n}(X_i - \bar X)^2 = \sum_{i=1}^{n}(X_i-\mu)^2 - n(\bar X-\mu)^2$$

Taking expectations, and using $\mathbb{E}[(X_i-\mu)^2] = \sigma^2$ for each
$i$ and $\mathbb{E}[(\bar X-\mu)^2] = \operatorname{Var}(\bar X) = \sigma^2/n$:

$$\mathbb{E}\left[\sum_{i=1}^{n}(X_i-\bar X)^2\right] = n\sigma^2 - n\cdot\frac{\sigma^2}{n} = (n-1)\sigma^2$$

Dividing by $n-1$ rather than $n$ exactly cancels that factor, giving an
unbiased estimator:

$$S^2 = \frac{1}{n-1}\sum_{i=1}^{n}(X_i-\bar X)^2, \qquad \mathbb{E}[S^2] = \sigma^2$$

The correction has a name: **degrees of freedom**. The $n$ deviations
$X_i - \bar X$ satisfy one linear constraint, $\sum_i (X_i - \bar X) = 0$,
because the sample mean is defined so that the deviations balance. Knowing
any $n-1$ of the deviations and the sample mean determines the last one, so
only $n-1$ of the $n$ terms in the sum carry independent information about
spread. Dividing by that count, rather than by the raw number of
observations, is what makes the estimator unbiased.

## The empirical distribution function and sample quantiles

Define the **empirical distribution function**

$$\hat F_n(x) = \frac{1}{n}\sum_{i=1}^{n} \mathbf{1}\{X_i \le x\}$$

the fraction of the sample at or below $x$. It is a genuine distribution
function, a step function jumping by $1/n$ at each observed value, and it
estimates the true $F$ pointwise: for fixed $x$, $\hat F_n(x)$ is an average
of $n$ i.i.d. Bernoulli terms with mean $F(x)$, so $\mathbb{E}[\hat F_n(x)] =
F(x)$ and $\hat F_n(x) \to F(x)$ in probability by the law of large numbers.

A **sample quantile** inverts $\hat F_n$: the sample $p$th quantile is
(informally) the value below which a fraction $p$ of the sorted data falls,
which is exactly how the school tier's quartiles and median were built,
using $p = 0.25$, $0.5$, and $0.75$. The general theory of how precisely a
sample quantile estimates its population counterpart needs the density of
$F$ near that quantile, which is a postgraduate-tier question.

## Standardisation, z-scores, and Chebyshev's inequality

**Standardising** a random variable subtracts its mean and divides by its
standard deviation, $Z = (X - \mu)/\sigma$, giving a quantity with mean $0$
and variance $1$ regardless of the shape of $X$'s distribution. The sample
version, the **z-score** $z_i = (x_i - \bar x)/s$, tells you how many
standard deviations an observation sits from the centre, which is a
shape-independent way of asking "how unusual is this value".

For the reading-challenge data, using the sample standard deviation
$s \approx 24.45$ computed below, the outlier's z-score is

$$z = \frac{97 - 20}{24.45} \approx 3.15$$

That number alone does not say the value is impossible. What it lets you do
is invoke **Chebyshev's inequality**: for any random variable with finite
variance, $P(|X - \mu| \ge k\sigma) \le 1/k^2$. At $k = 3.15$, the bound says
no more than $1/3.15^2 \approx 10\%$ of any such distribution can lie that
far from its mean, whatever the distribution's shape. The bound needs
nothing beyond a finite variance, which is both its strength, it never
fails, and its weakness, it is far looser than the true probability for any
distribution with a specific, well-behaved shape.

## Robustness: breakdown points

The school tier watched the mean move a great deal when one value changed
and the median move almost nothing. The **breakdown point** of an estimator
is the smallest fraction of the data that an adversary must corrupt, by
setting those points to arbitrary values, to force the estimator arbitrarily
far from its correct value.

The sample mean has breakdown point $0$: replace a single observation with a
value $M$ and let $M \to \infty$, and the mean, which includes that
observation with weight $1/n$, grows without bound. No fraction of
corruption, however small, is safe.

The sample median has breakdown point $1/2$: as long as fewer than half the
data points are corrupted, the median must still lie between two genuine
values, because a majority of the sorted data is still uncorrupted and
brackets the middle position. Once corruption reaches roughly half the data,
an adversary can place enough extreme values on one side to drag the median
anywhere. A breakdown point of $1/2$ is the best any reasonable location
estimator can achieve, since at that point corrupted and genuine data become
indistinguishable in bulk.

## Skewness and kurtosis

Standardised third and fourth moments describe shape rather than centre or
spread. **Skewness**,

$$\gamma_1 = \frac{\mathbb{E}[(X-\mu)^3]}{\sigma^3}$$

is positive for right-skewed distributions, like the reading-challenge data,
negative for left-skewed ones, and zero for any symmetric distribution.
**Kurtosis**,

$$\gamma_2 = \frac{\mathbb{E}[(X-\mu)^4]}{\sigma^4}$$

measures tail weight relative to the centre; the normal distribution has
$\gamma_2 = 3$, and "excess kurtosis" reports $\gamma_2 - 3$ against that
benchmark.

The sample versions replace $\mu$ and $\sigma$ with $\bar X$ and $S$ in the
obvious way, but sample kurtosis deserves a specific warning: because it
raises deviations to the fourth power, a single extreme observation
dominates it far more than it dominates the mean or the variance, giving the
estimator very high variance from sample to sample. Treat a sample kurtosis
computed from a small or moderate sample as a rough signal, not a precise
number.

## Assumptions and when they fail

- **Finite variance.** Every result here, $S^2$'s unbiasedness, Chebyshev's
  bound, and standardisation itself, needs $\sigma^2 < \infty$. For a
  Cauchy-distributed population, the variance does not exist and none of
  these quantities converge to anything as $n$ grows.
- **A common variance across observations.** The $(n-1)\sigma^2$ derivation
  used $\mathbb{E}[(X_i - \mu)^2] = \sigma^2$ for every $i$. If the
  observations have different variances, $S^2$ estimates their average
  variance rather than a single well-defined $\sigma^2$.
- **Independence, or at least uncorrelated observations.** The step
  $\operatorname{Var}(\bar X) = \sigma^2/n$ needs the covariances between
  observations to vanish. Positively correlated data, such as repeated
  measurements on the same subject, inflates the true variance of $\bar X$
  above $\sigma^2/n$, which understates how uncertain the mean actually is.
- **A single, well-defined mode.** Real data can be genuinely bimodal, in
  which case reporting one mode, or forcing a mean and standard deviation
  onto data with two separate clusters, describes neither cluster
  accurately.
- **Enough data for the fourth moment.** Kurtosis needs $\mathbb{E}[X^4] <
  \infty$ to exist at all, a stronger condition than the finite variance
  everything else in this chapter needs, and even when it exists, a small
  sample estimates it badly, as the warning above says.

## A worked example

Continue with the reading-challenge sample: 8, 10, 10, 10, 12, 13, 14, 15,
16, 17, 18, 97, with $\bar x = 20$ from the school tier.

**The corrected variance.** The sum of squared deviations from the mean was
6576. The school tier's descriptive variance divided this by $n = 12$ to get
548. The unbiased estimator divides by $n - 1 = 11$ instead:

$$S^2 = \frac{6576}{11} \approx 597.8, \qquad S \approx 24.45$$

Dividing by 11 instead of 12 raised the estimate by a factor of $12/11
\approx 1.09$, a 9% increase, which is the price of correcting the bias in
this particular sample.

**Skewness and kurtosis, in code.** A short computation confirms the
right-skew the school tier read off the histogram:

```python
import numpy as np
from scipy import stats

x = np.array([8, 10, 10, 10, 12, 13, 14, 15, 16, 17, 18, 97])
print(np.mean(x), np.var(x, ddof=1))      # 20.0, ~597.8
print(stats.skew(x))                       # strongly positive
print(stats.kurtosis(x))                   # large, driven by one point
```

Both the skewness and the kurtosis this returns are large and positive,
consistent with a distribution that has almost all its mass bunched at low
values and a single point sitting far in the right tail. Per the warning
above, treat the kurtosis figure as confirming the qualitative picture, a
heavy right tail, rather than as a precise number: with $n = 12$, a fourth
moment estimated from one dominant point is not a stable quantity.

## Stepping up

This tier treated the population as a distribution $F$ with moments, and its
sample statistics as direct, plug-in estimates of those moments, without
asking what a "distribution" or an "estimator" formally is, or why the
plug-in idea works at all. The postgraduate tier makes the plug-in principle
precise: a summary becomes a functional $T(F)$, its sample version is
$T(\hat F_n)$ for the empirical distribution $\hat F_n$, and the question of
how sensitive $T$ is to a single contaminated observation gets an exact
formal answer, the influence function, rather than the empirical observation
that "the mean moves and the median mostly doesn't."
