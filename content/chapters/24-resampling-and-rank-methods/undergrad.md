---
tier: undergrad
minutes: 19
sources:
  - "Weiss ch. 9-10"
  - "Marden ch. 17"
questions:
  - q: "State the property a permutation test needs from the data under the null hypothesis, and explain why it makes the test's level exact for any finite sample size."
    a: "The data must be exchangeable under the null: the joint distribution of the observations is unchanged by any permutation of the group labels. Under that condition, every one of the $n!/(n_1!n_2!)$ relabellings is equally likely, so the rank of the observed test statistic among all relabelled versions is uniformly distributed. Comparing the observed statistic to that exact, finite list of equally likely values gives a p-value with exact level $\\alpha$, with no appeal to a large-sample approximation."
  - q: "Two samples of size 12 are compared with a Wilcoxon rank-sum test instead of a two-sample $t$ test. What does the rank-sum test actually test, and what do you give up by ranking the data first?"
    a: "The Wilcoxon rank-sum test is a test of whether one population tends to produce larger values than the other, formalised as $P(X > Y) = 1/2$ against $P(X > Y) \\neq 1/2$, rather than a test of equal means specifically. Replacing each value with its rank throws away the magnitudes, so two datasets with very different gaps between values but the same ordering give the identical test statistic. You trade that lost information for a test whose null distribution does not depend on the shape of the data at all."
  - q: "Why is the sample maximum a case where the ordinary nonparametric bootstrap can fail, in a way the sample mean does not?"
    a: "The sample maximum of a uniform sample is the standard example: the bootstrap distribution of $n(\\theta - X_{(n)})$ puts positive probability on the resample maximum equalling the original maximum, an event with probability $1 - (1-1/n)^n$, which does not vanish as $n$ grows. That atom means the bootstrap distribution does not converge to the true limiting distribution of the statistic. The sample mean has no such atom, because averaging is a smooth function of the data and small perturbations in the resample produce small, continuously varying changes in the average."
  - q: "You run a bootstrap with $B = 200$ resamples and get a 95% percentile interval. A colleague reruns it with a different random seed and gets a visibly different interval. What is the fix, and why does it not require more data?"
    a: "The fix is to increase $B$, the number of resamples, not $n$, the size of the original sample. With $B = 200$, the Monte Carlo error in the estimated percentiles is large enough that two runs disagree noticeably; the fix is purely computational, since $B$ can be raised to 10,000 or more using the same original sample at the cost of more computer time. The underlying bootstrap distribution being approximated does not change with $B$, only how precisely you have measured it."
---

The school tier built a permutation test and a bootstrap by brute
enumeration on samples of three and five. Both procedures generalise, and
this tier states what makes each one work, gives you a third procedure built
on ranks, and shows a case where the bootstrap's answer is wrong outright.

## What you already know

- A random sample $X_1,\dots,X_n$ is a collection of independent random
  variables sharing one distribution $F$.
- A statistic is a function of the sample, and it has its own sampling
  distribution.
- The empirical distribution function $\hat F_n$ puts mass $1/n$ on each
  observed value and estimates $F$.
- A hypothesis test compares an observed statistic to its distribution
  under $H_0$ and reports the probability of something at least as extreme.
- $\operatorname{Var}(\bar X) = \sigma^2/n$ requires only independence and a
  finite second moment, not a named distributional shape.

## The permutation test, stated in general

The school tier's fertiliser example generalises directly. Suppose you have
$n_1$ observations from one group and $n_2$ from another, $n = n_1 + n_2$ in
total, and a test statistic $T$ that measures the difference between groups,
such as the difference in means.

Under the **sharp null hypothesis**, that group membership makes no
difference at all to any unit's outcome, the observed data are
**exchangeable**: relabelling which observations belong to which group
leaves the joint distribution of the full dataset unchanged. If exchangeability
holds, every one of the $\binom{n}{n_1}$ ways to choose $n_1$ of the $n$
values for group one is equally likely to have produced the labelling you
actually saw.

The **permutation p-value** is the fraction of these relabellings that give
a statistic at least as extreme as the one observed:

$$p = \frac{1}{\binom{n}{n_1}}\sum_{\text{relabellings}} \mathbf{1}\{|T_{\text{relabel}}| \ge |T_{\text{obs}}|\}$$

This p-value is **exact**: for any finite $n$, $P_{H_0}(p \le \alpha) \le
\alpha$, with no large-sample approximation anywhere in the argument. That
exactness is the payoff for assuming only exchangeability rather than a
distributional shape. When $\binom{n}{n_1}$ is too large to enumerate, you
approximate the same sum by sampling relabellings at random, which is the
**randomisation distribution** in its practical form.

## Rank tests

Ranking the data before testing removes the scale altogether, and gives you
tests whose null distribution is the same for every continuous $F$.

The **Wilcoxon rank-sum test** (equivalently, the Mann-Whitney test) compares
two independent samples. Pool the $n_1 + n_2$ observations, replace each
with its rank in the pooled set, and sum the ranks in one group, $W$. Under
the null that the two samples come from the same continuous distribution,
$W$ has a distribution that depends only on $n_1$ and $n_2$, not on $F$. The
test detects a **location shift**: it is testing $P(X > Y) = 1/2$ against a
tendency for one population's values to exceed the other's, which is a
weaker and more general target than a difference in means.

The **Wilcoxon signed-rank test** handles paired data or a single sample
tested against a hypothesised centre. Take the differences $D_i = X_i -
\theta_0$, drop the zeros, rank the $|D_i|$, and sum the ranks of the
positive differences. It tests whether the distribution of $D_i$ is
symmetric about zero, again with a null distribution free of $F$.

Both tests lose the information in the actual gaps between values, keeping
only their order. For data that really is close to normal, this costs some
sensitivity compared to the $t$ test; for data with heavy tails or outliers,
a single value, however extreme, can only take the largest or smallest rank.
Its effect on a rank test's statistic is therefore bounded, so the rank tests
often do better. The postgraduate tier makes this
trade-off precise with a single number.

## The nonparametric bootstrap

The **plug-in principle** is the idea underlying every bootstrap
calculation. A parameter $\theta$ is some functional $\theta = T(F)$ of the
unknown population distribution, such as the mean, the median, or a
correlation. Since $F$ is unknown, substitute the empirical distribution
$\hat F_n$, which you can compute exactly:

$$\hat\theta = T(\hat F_n)$$

Sampling from $\hat F_n$ means drawing $n$ values from the original data set,
with replacement, since $\hat F_n$ places probability $1/n$ on each observed
value. A **bootstrap resample** $X_1^*,\dots,X_n^*$ is exactly such a draw,
and $\hat\theta^* = T(\hat F_n^*)$ is the statistic recomputed on it. Drawing
$B$ independent resamples and computing $\hat\theta_1^*,\dots,\hat\theta_B^*$
gives an entire distribution built from nothing but the original sample.

Three quantities come out of that distribution. The **bootstrap standard
error** is the sample standard deviation of $\hat\theta_1^*,\dots,\hat\theta_B^*$.
The **percentile interval** takes the empirical $\alpha/2$ and $1-\alpha/2$
quantiles of the bootstrap replicates directly as the confidence limits. The
**basic interval** reflects those quantiles through $\hat\theta$ rather than
using them directly:

$$\left(2\hat\theta - \hat\theta^{*}_{(1-\alpha/2)},\ 2\hat\theta - \hat\theta^{*}_{(\alpha/2)}\right)$$

The reflection corrects for a bootstrap distribution that is skewed relative
to the true sampling distribution of $\hat\theta - \theta$, which the raw
percentile interval does not.

## Where the bootstrap fails

The plug-in principle works whenever the functional $T$ responds smoothly to
small changes in the empirical distribution. It can fail outright when $T$
does not.

The standard example is the maximum. Let $X_1,\dots,X_n$ be an i.i.d. sample
from a $\operatorname{Uniform}(0,\theta)$ distribution and take
$\hat\theta = X_{(n)}$, the sample maximum. A bootstrap resample of size $n$
drawn with replacement from the original $n$ values fails to include the
largest original value with probability $(1-1/n)^n \to e^{-1}$, so with
probability $1 - (1-1/n)^n \to 1 - e^{-1} \approx 0.632$ the resample maximum
equals the original maximum exactly. That is an atom of positive probability
sitting at zero in the bootstrap distribution of $n(\hat\theta -
X_{(n)}^*)$, and no amount of resampling removes it, because it is not
sampling noise: it is a structural feature of resampling from a maximum. The
true sampling distribution of $n(\theta - \hat\theta)$ is a smooth
exponential distribution with no such atom, so the bootstrap approximation
is wrong in the limit, not merely noisy.

## How many resamples

$B$, the number of bootstrap resamples, is a computational choice, not a
statistical one. It controls only the Monte Carlo error in approximating
the bootstrap distribution itself, and that error shrinks like
$1/\sqrt{B}$, the same square-root law as any other Monte Carlo average.
Enough resamples to see the pattern in a histogram is a few hundred; a
percentile interval that needs to be stable to the second decimal place
typically needs several thousand. Raising $B$ costs computer time and
nothing else, since it draws again from data you already have. It does not
narrow a confidence interval the way more data would, and mistaking a
larger $B$ for a larger sample is a common misreading of what the bootstrap
is doing.

## Assumptions and when they fail

- **Exchangeability under the null, for permutation tests.** The sharp null
  must make every unit's outcome independent of its label, not merely make
  the group means equal. Comparing two groups with equal means but different
  variances violates exchangeability, and a permutation test built for a
  mean difference can have an actual Type I error rate above the nominal
  one in that case, known as the Behrens-Fisher problem.
- **Independence within the sample, for the bootstrap.** Resampling with
  replacement assumes the original observations are exchangeable with each
  other. Time series and clustered data violate this; resampling individual
  points destroys the dependence structure the real sampling distribution
  depends on, and a block bootstrap that resamples contiguous chunks is the
  repair.
- **A smooth enough statistic, for the bootstrap.** As the maximum example
  shows, $T(\hat F_n)$ needs to respond continuously to small perturbations
  in $\hat F_n$. Extremes, and statistics with a kink at the true parameter
  value, are the cases to check before trusting a bootstrap interval.
- **Continuity of $F$, for rank tests.** Ties in the data, meaning two
  observations with equal value, break the assumption that ranks form a
  known permutation, and require a tie-correction to the test statistic's
  variance.
- **Enough resamples or enough permutations to estimate the tail you care
  about.** A 95% interval needs its endpoints estimated with reasonable
  precision, which needs more resamples than a test of overall spread.

## A worked example

A small dataset of five reaction times, in seconds, is
`[0.42, 0.51, 0.39, 0.58, 0.47]`. The following computes a bootstrap
standard error and a 95% percentile interval for the median.

```python
import numpy as np
from scipy import stats

data = np.array([0.42, 0.51, 0.39, 0.58, 0.47])
rng = np.random.default_rng(0)
B = 10000
n = len(data)

boot_medians = np.empty(B)
for b in range(B):
    resample = rng.choice(data, size=n, replace=True)
    boot_medians[b] = np.median(resample)

se_boot = boot_medians.std(ddof=1)
ci_lower, ci_upper = np.percentile(boot_medians, [2.5, 97.5])
print(se_boot, ci_lower, ci_upper)
```

Running this gives a bootstrap standard error of roughly 0.05 seconds and a
95% percentile interval of (0.39, 0.58), the smallest and largest
observations. A median of five resampled values can only be one of the
five data points, and each extreme one turns up as the median in about 6% of
resamples, more than the 2.5% in each tail, so the interval runs from end to
end. With only five measurements that width is a correct reflection of how
little the data pin down the median, not a flaw in the method.

## Stepping up

This tier took the plug-in principle, the permutation test's exact level,
and the rank tests' distribution-free property as facts to use, without
proving any of them or saying how good the resulting intervals are. The
postgraduate tier states the bootstrap's validity as a theorem about
functionals of the empirical distribution, explains why a studentised
bootstrap interval is more accurate than the plain percentile interval by
a factor of order $n^{1/2}$ in one-sided coverage error, and gives the
precise number for how much a rank test can possibly cost you against the $t$ test, and how much it can save you.
