---
tier: undergrad
minutes: 19
sources:
  - "Wackerly §8.5–8.9"
  - "Weiss ch. 8–9"
questions:
  - q: "Show why $\\bar X - \\mu$ alone is not a pivotal quantity, while $(\\bar X - \\mu)/(\\sigma/\\sqrt n)$ is."
    a: "A pivotal quantity must have a distribution that does not depend on the unknown parameter. $\\bar X - \\mu$ is normal with mean 0, but its variance is $\\sigma^2/n$, which is itself unknown whenever $\\sigma$ is unknown, so its distribution is not fully pinned down. Dividing by $\\sigma/\\sqrt n$ standardises it to a standard normal distribution with no unknown parameters left in it at all, which is exactly what lets you write a probability statement using fixed table values like $z_{\\alpha/2}$."
  - q: "Why is the confidence interval for a normal variance asymmetric around the point estimate, while the interval for the mean is symmetric?"
    a: "The mean's pivot, $(\\bar X-\\mu)/(\\sigma/\\sqrt n)$, is standard normal, and the normal density is symmetric, so its two cutoffs are equally spaced on either side of zero. The variance's pivot, $(n-1)S^2/\\sigma^2$, follows a chi-square distribution, which is skewed and supported only on positive numbers. Its two cutoffs are not mirror images of each other, and inverting the resulting inequality produces an interval whose lower and upper distances from $S^2$ differ."
  - q: "Why does the standard proportion interval undercover when $p$ is near 0 or 1 or the sample is small, and what does the Wilson interval do differently?"
    a: "The standard interval plugs the sample estimate $\\hat p$ into the standard error formula, which assumes the normal approximation to the binomial is already accurate at the observed $\\hat p$. Near 0 or 1, or with small $n$, that approximation is poor, and the interval's actual coverage falls well below the nominal level. The Wilson interval instead solves the inequality defining the pivot directly for $p$, without first plugging in $\\hat p$ for the unknown standard error, which keeps the approximation anchored to the true $p$ rather than to the estimate and gives coverage much closer to nominal at the same sample size."
  - q: "State the duality between a confidence interval and a hypothesis test in one sentence, and use it to say whether a two-sided test of $H_0: \\mu = 40$ at level 0.05 is rejected by a 95% confidence interval of (36.04, 39.96)."
    a: "A value $\\theta_0$ is rejected by a level-$\\alpha$ two-sided test built from the same pivot exactly when $\\theta_0$ falls outside the matching $1-\\alpha$ confidence interval. Since 40 is not inside (36.04, 39.96), the test rejects $H_0: \\mu = 40$ at the 0.05 level."
---

The school tier handed you a rule — draw at random, and your error becomes
predictable — and a formula, $\bar x \pm z_{\alpha/2}\sigma/\sqrt n$, to apply
to it. Neither claim was explained. This tier explains both, and the
explanation is a single method general enough to build an interval for almost
any parameter you meet later in this book.

## What you already know

- For an i.i.d. normal sample, $\bar X \sim N(\mu, \sigma^2/n)$.
- Standardising a normal random variable subtracts its mean and divides by its
  standard deviation, giving a standard normal variable.
- If $\sigma$ is replaced by the sample standard deviation $S$, the analogous
  standardised quantity follows a $t_{n-1}$ distribution rather than a
  standard normal one.
- $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$ for a normal sample.
- An estimator's bias and variance describe how it behaves on average across
  repeated samples, not how far any one estimate landed.

## Pivotal quantities: the general recipe

A **pivotal quantity** is a function $Q(X_1,\dots,X_n,\theta)$ of the data and
the parameter whose distribution does not depend on $\theta$. Once you have
one, building an interval is three steps that never change:

1. Find quantiles $a$ and $b$ of $Q$'s known distribution with
   $P(a \le Q \le b) = 1 - \alpha$.
2. Substitute your pivot for $Q$ and rearrange the inequality
   $a \le Q(X_1,\dots,X_n,\theta) \le b$ to isolate $\theta$ in the middle.
3. Read off the two endpoints as a random interval $(L, U)$ that satisfies
   $P(L \le \theta \le U) = 1 - \alpha$ for every value of $\theta$.

For the normal mean with known $\sigma$, the pivot is
$Q = (\bar X - \mu)/(\sigma/\sqrt n)$, which is standard normal regardless of
$\mu$ or $\sigma$. Setting $a = -z_{\alpha/2}$ and $b = z_{\alpha/2}$ and
solving the inequality for $\mu$ gives exactly the interval the school tier
asserted. Nothing about that interval was special-cased; it fell out of
applying the recipe to one particular pivot.

The probability statement $P(L \le \theta \le U) = 1-\alpha$ is true before
you collect data, when $L$ and $U$ are random. Once you plug in numbers, the
randomness is gone and so is the probability: the realised interval either
contains $\theta$ or it does not. **Coverage** is the name for this frequency
property of the procedure, and it is what "95% confidence" refers to.

## The mean, known and unknown variance

With $\sigma$ known, the pivot above gives
$\bar X \pm z_{\alpha/2}\,\sigma/\sqrt n$.

With $\sigma$ unknown, substituting the sample standard deviation $S$ changes
the pivot's distribution. For a normal sample,

$$T = \frac{\bar X - \mu}{S/\sqrt n} \sim t_{n-1}$$

This is not the same claim as the CLT-based normal approximation from Chapter
12: it is an exact result for a normal population at any $n$, because $T$ is
the ratio of a standard normal numerator to the square root of an independent
chi-square variable divided by its degrees of freedom, which is the
definition of a $t_{n-1}$ variable. Inverting gives
$\bar X \pm t_{n-1,\alpha/2}\,S/\sqrt n$, wider than the $z$ interval because
the $t$ distribution has heavier tails to absorb the extra uncertainty from
estimating $\sigma$.

A **one-sided interval** answers "how large could $\mu$ plausibly be" rather
than "where does $\mu$ plausibly lie." Cutting only the upper tail at
$\alpha$ instead of splitting $\alpha$ between two tails gives the one-sided
bound $\mu \le \bar X + z_\alpha\,\sigma/\sqrt n$ with confidence $1-\alpha$,
using the full $\alpha$ in one place rather than $\alpha/2$ in each of two.

## A proportion, and where it breaks

For large $n$, the CLT gives $\hat p \approx N(p, p(1-p)/n)$. Standardising
and replacing the unknown $p(1-p)$ in the denominator with $\hat p(1-\hat p)$,
justified asymptotically by Slutsky's theorem, gives the **Wald interval**:

$$\hat p \pm z_{\alpha/2}\sqrt{\frac{\hat p(1-\hat p)}{n}}$$

This is the formula the school tier used, and it is only an approximation,
twice over: the normal approximation to the binomial, and the substitution of
$\hat p$ for $p$ inside the standard error. Both approximations degrade when
$n$ is small or $p$ is close to 0 or 1, and the interval's actual coverage
can fall noticeably below the nominal $1-\alpha$ exactly in those cases.

The **Wilson interval** repairs this by inverting the pivot
$Z = (\hat p - p)/\sqrt{p(1-p)/n}$ directly, solving $Z^2 \le z_{\alpha/2}^2$
for $p$ without first replacing $p(1-p)$ by an estimate. The inequality is
quadratic in $p$, and solving it gives

$$\tilde p = \frac{\hat p + \dfrac{z_{\alpha/2}^2}{2n}}{1 + \dfrac{z_{\alpha/2}^2}{n}} \;\pm\; \frac{z_{\alpha/2}}{1 + \dfrac{z_{\alpha/2}^2}{n}}\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z_{\alpha/2}^2}{4n^2}}$$

The Wilson interval is centred not at $\hat p$ but at a value pulled slightly
towards $0.5$, and it keeps its coverage close to nominal at sample sizes
where the Wald interval does not.

## The variance: an asymmetric interval

The pivot $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$ is not symmetric, because the
chi-square distribution is skewed and supported on the positive numbers.
Writing $\chi^2_{n-1,\alpha}$ for the upper-tail critical value,

$$P\!\left(\chi^2_{n-1,1-\alpha/2} \le \frac{(n-1)S^2}{\sigma^2} \le \chi^2_{n-1,\alpha/2}\right) = 1-\alpha$$

Inverting for $\sigma^2$ flips which cutoff lands where, giving

$$\left(\frac{(n-1)S^2}{\chi^2_{n-1,\alpha/2}},\ \frac{(n-1)S^2}{\chi^2_{n-1,1-\alpha/2}}\right)$$

The two endpoints sit at unequal distances from $S^2$, unlike the mean's
interval. That asymmetry is not an approximation error; it is the exact,
correct shape of the interval, inherited directly from the shape of the
chi-square distribution.

## Confidence sets and tests are the same statement inverted

Every interval above answers a question a hypothesis test also answers.
Testing $H_0: \theta = \theta_0$ against a two-sided alternative at level
$\alpha$, using the same pivot, rejects $H_0$ exactly when $\theta_0$ falls
outside the $(1-\alpha)$ confidence interval. Building the interval and
running the family of tests are two views of the same inequality, one solved
for $\theta$ and the other checked at a fixed $\theta_0$. The postgraduate
tier makes this correspondence exact and general, but the informal version is
worth carrying forward now: an interval is a compact way to report every
value of $\theta_0$ that today's data would not let you reject.

## Assumptions and when they fail

- **Normality of the population.** The $t$ and chi-square pivots above are
  exact only for a normal population. The CLT rescues the mean interval for
  large $n$ even when the population is not normal, but it does not rescue
  the variance interval: $S^2$'s true asymptotic variance depends on the
  population's kurtosis, not only on $\sigma^4$, so the chi-square-based
  interval for $\sigma^2$ stays sensitive to non-normality no matter how
  large $n$ gets.
- **Independence of the observations.** Positive dependence between
  observations, from clustering or repeated measurement, inflates the true
  variance of $\bar X$ above $\sigma^2/n$. An interval computed as though the
  data were independent is then too narrow and covers less often than it
  claims to.
- **A large enough sample for the proportion interval.** The Wald interval
  needs both $n\hat p$ and $n(1-\hat p)$ comfortably above about 10; below
  that, use the Wilson interval instead.
- **Random sampling.** No interval width corrects a biased sampling scheme.
  Coverage is a promise about the behaviour of a procedure applied to genuine
  random samples, and a biased sample was never one of those to begin with.

## A worked example

A courier company trials a new route and times 10 sample deliveries, in
minutes:

```python
import numpy as np
from scipy import stats

data = np.array([41, 38, 44, 35, 39, 42, 37, 40, 36, 43])
n = data.size
mean = data.mean()
se = data.std(ddof=1) / np.sqrt(n)
t_crit = stats.t.ppf(0.975, df=n - 1)
lower, upper = mean - t_crit * se, mean + t_crit * se
```

The sample mean is $\bar x = 39.5$ minutes, with sample standard deviation
$s \approx 3.03$ minutes, giving a standard error of about $0.96$ minutes.
With $t_{9,0.025} = 2.262$, the 95% interval is
$39.5 \pm 2.262 \times 0.96 \approx 39.5 \pm 2.17$, running from about 37.3 to
41.7 minutes. Against a sample mean of 39.5, that is a wide interval for only
10 trial runs, and it is wide for a specific, quantifiable reason: the $t$
distribution's heavier tails at 9 degrees of freedom are doing real work to
cover the extra uncertainty in estimating $\sigma$ from so few observations.

## Stepping up

This tier built every interval from a pivot you had to find by hand and
verified case by case. The postgraduate tier replaces that search with a
general theorem: any family of level-$\alpha$ tests, inverted, produces a
$(1-\alpha)$ confidence set, and conversely, which is what makes the informal
duality above exact. It also asks the question this tier has no language for
— among all valid $(1-\alpha)$ sets, which is best? — and answers it by
connecting a uniformly most powerful test to a uniformly most accurate
confidence set. Along the way it explains why the Wald proportion interval's
coverage does not merely dip near the boundary but oscillates erratically
with $n$, a fact no amount of the algebra in this tier could have predicted.
