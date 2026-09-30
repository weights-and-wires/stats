---
tier: undergrad
minutes: 24
sources:
  - title: "Wasserman, 36-705 Intermediate Statistics, lecture notes 13 and 14 (point estimation, decision theory)"
    url: "https://www.stat.cmu.edu/~larry/=stat705/"
  - title: "MIT 18.650 Statistics for Applications, Fall 2016"
    url: "https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/"
  - title: "Cambridge Part IB Statistics, lecture notes (Dexter Chua's transcription)"
    url: "https://dec41.user.srcf.net/notes/IB_L/statistics.pdf"
  - title: "Wasserman, All of Statistics, companion page"
    url: "https://www.stat.cmu.edu/~larry/all-of-statistics/"
  - title: "Searls and Intarapanich (1990), A note on an estimator for the variance that utilizes the kurtosis, The American Statistician"
    url: "https://www.jstor.org/stable/2684353"
---

## The median's variance, derived from a binomial count

The core tier quoted the large-sample variance of the sample median under
normality, $(\pi/2)\sigma^2/n$, as a standard result. The derivation needs
nothing beyond the binomial distribution and the central limit theorem, and it
gives the general formula, which is where the interesting comparisons live.

Let $X_1, \dots, X_n$ be i.i.d. with distribution function $F$ and density $f$,
and let $m$ be the population median, so $F(m) = 1/2$. Assume $f(m) > 0$ and $f$
is continuous at $m$. Take $n$ odd, so the sample median $M_n$ is the
$\tfrac{n+1}{2}$-th order statistic. The even case, which averages the two
middle order statistics, has the same limit. Fix a number $t$ and ask for
$P(M_n \le m + t/\sqrt n)$.

The median is at most $m + t/\sqrt n$ exactly when at least $\tfrac{n+1}{2}$ of
the observations are. Count them:
$N_n = \#\{i : X_i \le m + t/\sqrt n\}$ is binomial with $n$ trials and success
probability

$$p_n = F\!\left(m + \frac{t}{\sqrt n}\right) = \frac12 + \frac{f(m)\,t}{\sqrt n} + o\!\left(\frac{1}{\sqrt n}\right)$$

by a first-order Taylor expansion of $F$ at $m$. Standardise the binomial:

$$P\!\left(M_n \le m + \frac{t}{\sqrt n}\right) = P\!\left(N_n \ge \frac{n+1}{2}\right) = P\!\left(\frac{N_n - np_n}{\sqrt{np_n(1-p_n)}} \ge \frac{\tfrac{n+1}{2} - np_n}{\sqrt{np_n(1-p_n)}}\right)$$

The numerator on the right is $\tfrac12 - \sqrt n\, f(m)\, t + o(\sqrt n)$ and the
denominator is $\tfrac{\sqrt n}{2}(1 + o(1))$, so the threshold tends to
$-2f(m)t$. The standardised binomial tends to $N(0,1)$, since $p_n \to 1/2$ and
the Lindeberg form of the central limit theorem covers a success probability
that drifts. The probability therefore tends to
$1 - \Phi(-2f(m)t) = \Phi(2f(m)t)$, which is the distribution function of
$N\big(0, 1/(4f(m)^2)\big)$ evaluated at $t$. So

$$\sqrt n\,(M_n - m) \xrightarrow{d} N\!\left(0,\ \frac{1}{4f(m)^2}\right)$$

For a normal population, $f(\mu) = 1/(\sigma\sqrt{2\pi})$, so
$1/(4f(\mu)^2) = 2\pi\sigma^2/4 = \pi\sigma^2/2$, which recovers the core
tier's number.

The formula says the median's precision depends on one thing only: how much
probability is packed near the centre. The mean's precision depends on
$\sigma^2$, which is sensitive to the tails. The following table compares the
two for symmetric populations, where both estimate the same centre. The last
column is $\operatorname{Var}(\bar X)$ divided by the median's large-sample
variance, so a value above 1 means the median is the more precise.

| Population | $n\operatorname{Var}(\bar X)$ | $n \times$ median variance | Median relative to mean |
|---|---|---|---|
| Normal, $\sigma = 1$ | $1$ | $\pi/2 \approx 1.571$ | $2/\pi \approx 0.637$ |
| Logistic, scale 1 | $\pi^2/3 \approx 3.290$ | $4$ | $\pi^2/12 \approx 0.822$ |
| Uniform on $(0,1)$ | $1/12$ | $1/4$ | $1/3$ |
| Laplace, scale 1 | $2$ | $1$ | $2$ |
| Student $t$, 3 degrees of freedom | $3$ | $\approx 1.851$ | $\approx 1.621$ |
| Cauchy, scale 1 | infinite | $\pi^2/4 \approx 2.467$ | no finite comparison |

The ranking flips across the table. Light tails favour the mean, and the
uniform, with no tails at all, favours it by a factor of 3. Heavier tails favour
the median, and for the Cauchy the mean is not even consistent while the median
converges at the usual $\sqrt n$ rate.

The condition $f(m) > 0$ is not decoration. Take a population that is half
uniform on $(-2,-1)$ and half uniform on $(1,2)$. Every point of $[-1, 1]$ is a
population median, and $f$ is zero there. Whether $M_n$ lands near $-1$ or near
$+1$ depends on whether more than half the sample is negative, which is a fair
coin for every $n$. The sample median never settles, so it is not consistent for
anything, and the formula above, with $f(m) = 0$ in the denominator, correctly
refuses to give an answer.

## Scoring the mean, median, and trimmed mean by simulation

Mean squared error is an expectation, and when the algebra runs out you can
estimate it by averaging over simulated samples. The following code draws
20 000 samples of size 25 from three populations centred at 0: a standard
normal, a Student $t$ with 3 degrees of freedom, and a contaminated normal that
draws from $N(0,1)$ with probability 0.9 and from $N(0, 25)$ otherwise. It
scores the mean, the median, and the 10% trimmed mean, which drops the lowest
and highest 10% of the sample before averaging.

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(0)
n, reps = 25, 20000
draws = {
    "normal": lambda s: rng.standard_normal(s),
    "t3": lambda s: rng.standard_t(3, s),
    "contaminated": lambda s: np.where(rng.random(s) < 0.9,
        rng.standard_normal(s), 5 * rng.standard_normal(s)),
}
for name, draw in draws.items():
    x = draw((reps, n))  # every population is centred at 0
    for label, est in [("mean", x.mean(1)), ("median", np.median(x, 1)),
                       ("trim10", stats.trim_mean(x, 0.1, axis=1))]:
        print(name, label, np.mean(est**2).round(4))
```

The estimated mean squared errors are in the following table.

| Population | Mean | Median | 10% trimmed mean |
|---|---|---|---|
| Normal | 0.0399 | 0.0618 | 0.0415 |
| $t_3$ | 0.1135 | 0.0733 | 0.0677 |
| Contaminated normal | 0.1358 | 0.0734 | 0.0617 |

Three readings are worth making. First, the numbers agree with theory where
theory exists: $\operatorname{Var}(\bar X) = 1/25 = 0.04$ for the normal, and the
contaminated normal has variance $0.9 + 0.1 \times 25 = 3.4$, so the mean scores
$3.4/25 = 0.136$. Second, the median's normal-case ratio, $0.0618/0.0399 \approx
1.55$, sits a little under the asymptotic $\pi/2 \approx 1.571$, a reminder that
the asymptotic figure is an approximation at $n = 25$. Third, the trimmed mean
is never far from the best in any row. It gives up 4% against the mean when the
data are normal, and it cuts the mean's error by 40% to 55% when they are not. That insurance is why robust
statistics exists as a subject, and it is a fact about the risk *function*, the
whole row of numbers, rather than about any single entry.

## Consistency and unbiasedness are separate properties

The core tier checked consistency by showing that the mean squared error tends to
zero. That route is sufficient, and four examples show exactly how the
properties relate.

**Unbiased but not consistent.** The first observation alone, $\hat\mu = X_1$,
has $\mathbb{E}[X_1] = \mu$ for every $n$. Its distribution never changes as $n$
grows, so $P(|X_1 - \mu| > \varepsilon)$ stays fixed and positive. Unbiasedness
constrains the centre of the sampling distribution. It says nothing about its
width.

**Biased but consistent.** The divide-by-$n$ variance
$\hat\sigma^2 = W/n$, with $W = \sum_i (X_i - \bar X)^2$, has bias
$-\sigma^2/n$ at every $n$. Since $\hat\sigma^2 = \tfrac{n-1}{n} S^2$ and
$S^2 \xrightarrow{p} \sigma^2$, it is consistent.

**Consistent with mean squared error tending to infinity.** Let $T_n$ equal
$\bar X_n$ with probability $1 - 1/n$ and equal $n$ with probability $1/n$,
decided by an independent coin. Then
$P(|T_n - \mu| > \varepsilon) \le P(|\bar X_n - \mu| > \varepsilon) + 1/n \to 0$,
so $T_n$ is consistent. Yet
$\mathbb{E}[(T_n - \mu)^2] \ge (n - \mu)^2/n$, which grows without bound. A rare
event can carry an enormous error and still vanish in probability. So
$\operatorname{MSE} \to 0$ implies consistency, and the converse fails.

**Method of moments estimators are consistent almost for free.** Suppose
$\mathbb{E}|X|^k < \infty$. By the weak law of large numbers from
[Large samples](/book/12-large-samples), each sample moment $m_j$ converges in
probability to $\mu_j(\theta)$ for $j \le k$. If the map $h$ taking the moment
vector back to $\theta$ is continuous at $(\mu_1(\theta), \dots, \mu_k(\theta))$,
the continuous mapping theorem gives $h(m_1, \dots, m_k) \xrightarrow{p} \theta$.
For the gamma, $\hat\alpha = \bar x^2 / \hat\sigma^2$ is continuous wherever $\hat\sigma^2 > 0$, so
consistency follows with no variance calculation at all.

## The best multiple of the sum of squares, for any population

The core tier found that $cW$ with $c = 1/(n+1)$ minimises mean squared error
for $\sigma^2$ under normality. The same calculation works for any population
with a finite fourth moment, and the answer shows what the normal assumption was
doing.

Write $\kappa = \mathbb{E}[(X - \mu)^4]/\sigma^4$ for the kurtosis, which is 3
for the normal, and write $Y_i = X_i - \mu$. The variance of $W$ takes four
lines. Split $W$ into a diagonal and an off-diagonal part:

$$W = \sum_i Y_i^2 - \frac1n\Big(\sum_i Y_i\Big)^2 = \Big(1 - \frac1n\Big)\sum_i Y_i^2 - \frac2n\sum_{i<j} Y_iY_j$$

The two parts are uncorrelated, because every product $Y_i^2 Y_jY_k$ with
$j \ne k$ contains a coordinate that appears exactly once and has mean zero.
The $Y_i^2$ are independent with variance $\mathbb{E}Y^4 - \sigma^4 = (\kappa - 1)\sigma^4$,
and the $\binom n2$ products $Y_iY_j$ are uncorrelated with variance $\sigma^4$
each. So

$$\operatorname{Var}(W) = \frac{(n-1)^2}{n^2}\,n(\kappa - 1)\sigma^4 + \frac{4}{n^2}\binom n2\sigma^4 = \frac{(n-1)^2(\kappa-1) + 2(n-1)}{n}\,\sigma^4$$

Dividing by $(n-1)^2$ gives the equivalent form
$\operatorname{Var}(S^2) = \sigma^4\big(2/(n-1) + (\kappa - 3)/n\big)$. With
$\mathbb{E}[W] = (n-1)\sigma^2$, the mean squared error is

$$\operatorname{MSE}(c) = c^2 \operatorname{Var}(W) + \big(c(n-1) - 1\big)^2 \sigma^4$$

which is a quadratic in $c$. Setting its derivative to zero gives
$c^* = (n-1)\sigma^4 / \big(\operatorname{Var}(W) + (n-1)^2\sigma^4\big)$, and
substituting and simplifying:

$$c^* = \frac{n}{n^2 - 2n + 3 + \kappa(n-1)}$$

At $\kappa = 3$ the denominator is $n^2 + n$, so $c^* = 1/(n+1)$, as in the core
tier. Written as a multiple of $S^2$ instead of $W$, this is the
kurtosis-adjusted estimator of
[Searls and Intarapanich (1990)](https://www.jstor.org/stable/2684353), who
showed that it dominates $S^2$ when $\kappa$ is known. Two consequences follow.

First, the optimal divisor always exceeds $n - 1$. Because
$\operatorname{Var}\big((X-\mu)^2\big) \ge 0$, every population has
$\kappa \ge 1$, so $c^* \le n/(n^2 - n + 2)$, and
$n(n-1) < n^2 - n + 2$ gives $c^* < 1/(n-1)$. For every population with a finite
fourth moment, shrinking the unbiased $S^2$ lowers its mean squared error.

Second, the right amount of shrinkage depends on $\kappa$, which you do not know.
The following table gives exact mean squared errors, in units of $\sigma^4$, at
$n = 10$ for four divisors.

| Population ($\kappa$) | Divide by $n-1$ | Divide by $n$ | Divide by $n+1$ | Optimal divisor $1/c^*$ |
|---|---|---|---|---|
| Normal (3) | 0.2222 | 0.1900 | 0.1818 | 11.00, giving 0.1818 |
| Laplace (6) | 0.5222 | 0.4330 | 0.3826 | 13.70, giving 0.3431 |
| Uniform (1.8) | 0.1022 | 0.0928 | 0.1015 | 9.92, giving 0.0927 |

For the uniform, the normal-theory divisor $n + 1$ barely improves on $n - 1$,
while dividing by $n$ is nearly optimal. The "biased beats unbiased" lesson is
robust. The specific winner is not, and an estimator tuned to one model can lose
much of its advantage on another.

## When the method of moments wastes the data: the uniform endpoint

A bus company says its buses run every $\theta$ minutes. You arrive at random
times, so each wait is uniform on $[0, \theta]$. You record ten waits:
3.1, 7.4, 0.8, 5.9, 9.2, 2.6, 6.3, 4.4, 8.7, 1.5.

**The method of moments.** $\mathbb{E}[X] = \theta/2$, so $\hat\theta_1 =
2\bar X$. Here $\bar x = 4.99$ and $\hat\theta_1 = 9.98$. It is unbiased, with
$\operatorname{Var}(\hat\theta_1) = 4 \cdot \theta^2/(12n) = \theta^2/(3n)$.

**An estimator built on the maximum.** The largest wait $X_{(n)}$ satisfies
$P(X_{(n)} \le x) = (x/\theta)^n$ for $0 \le x \le \theta$, so its density is
$nx^{n-1}/\theta^n$. Integrating,

$$\mathbb{E}[X_{(n)}] = \frac{n\theta}{n+1}, \qquad \mathbb{E}[X_{(n)}^2] = \frac{n\theta^2}{n+2}, \qquad \operatorname{Var}(X_{(n)}) = \frac{n\theta^2}{(n+1)^2(n+2)}$$

The maximum is biased low, as the school tier's counting showed. Scaling it up
removes the bias: $\hat\theta_2 = \tfrac{n+1}{n}X_{(n)}$ has mean $\theta$ and
variance $\theta^2/\big(n(n+2)\big)$. Here $X_{(n)} = 9.2$ and
$\hat\theta_2 = 1.1 \times 9.2 = 10.12$.

**The comparison.** The ratio of variances is

$$\frac{\operatorname{Var}(\hat\theta_1)}{\operatorname{Var}(\hat\theta_2)} = \frac{\theta^2/(3n)}{\theta^2/\big(n(n+2)\big)} = \frac{n+2}{3}$$

At $n = 10$ the method of moments has four times the variance. The ratio grows
with $n$, so the relative efficiency tends to infinity. The two estimators do
not even converge at the same rate: the standard error of $\hat\theta_1$
shrinks like $1/\sqrt n$ and that of $\hat\theta_2$ like $1/n$. Plugging
$\hat\theta$ into the formulas, the estimated standard errors are
$9.98/\sqrt{30} \approx 1.82$ minutes for $\hat\theta_1$ and
$10.12/\sqrt{120} \approx 0.92$ minutes for $\hat\theta_2$.

If you want the smallest mean squared error rather than zero bias, minimise
$\mathbb{E}[(cX_{(n)} - \theta)^2]$ over $c$. The minimiser is
$c = (n+2)/(n+1)$, with mean squared error $\theta^2/(n+1)^2$, smaller again. On
these data it gives $\tfrac{12}{11} \times 9.2 \approx 10.04$ minutes.

The method of moments has a second defect here. With waits 1.2, 0.9, 2.0, 8.8,
and 1.1, it reports $\hat\theta_1 = 2 \times 2.8 = 5.6$, although you waited 8.8
minutes. Any $\theta$ below the largest observation is impossible, and a
simulation at $n = 10$ puts the chance of this happening near 29%. The average
throws away the one statistic, the maximum, that carries the information about
where the support ends. [Sufficiency and data reduction](/book/15-sufficiency-and-data-reduction)
makes "carries the information" precise, and [Likelihood](/book/14-likelihood)
produces $X_{(n)}$ directly as the maximum likelihood estimate.

The same "method of moments leaves information unused" point holds, less
dramatically, for the core tier's gamma example, which gave
$\hat\alpha \approx 12.31$ and $\hat\beta \approx 0.344$. Replacing
$\hat\sigma^2$ by $s^2$, a common variant, gives $\hat\alpha \approx 10.26$ and
$\hat\beta \approx 0.413$. Both are consistent, and they differ by the factor
$(n-1)/n$, which is visible at $n = 6$. The maximum likelihood estimate from the
next chapter, $\hat\alpha \approx 13.08$, is closer to the moment estimate than
to the $s^2$ variant. The delta method applied to
$\hat\alpha = m_1^2/(m_2 - m_1^2)$ gives the moment estimate an asymptotic
variance of $2\alpha(\alpha+1)/n$, about $7.4^2$ at $\hat\alpha = 12.31$ and
$n = 6$. Maximum likelihood achieves $1/\big(n(\psi'(\alpha) - 1/\alpha)\big)$,
where $\psi'$ is the trigamma function. The ratio of the two is about 0.90 at
$\alpha = 12.3$, 0.57 at $\alpha = 2$, and 0.23 at $\alpha = 0.5$, so the
method of moments is nearly efficient for a bell-shaped gamma and wasteful for a
skewed one.

## Further reading

- [Wasserman, 36-705 lecture notes](https://www.stat.cmu.edu/~larry/=stat705/).
  Lecture notes 13 and 14 set bias, variance, and risk functions side by side,
  with the binomial risk comparison that the postgraduate tier develops.
- [MIT 18.650, Statistics for Applications](https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/).
  The lecture slides on parametric estimation cover consistency, asymptotic
  normality, and the method of moments with worked examples.
- [Cambridge Part IB Statistics notes](https://dec41.user.srcf.net/notes/IB_L/statistics.pdf).
  A compact treatment of estimators, bias, and mean squared error, with the
  German tank problem and the role of the sample maximum for a uniform
  endpoint.
- [Wasserman, All of Statistics](https://www.stat.cmu.edu/~larry/all-of-statistics/).
  Chapter 6 on point estimation and chapter 9 on parametric inference, which
  compares the method of moments with maximum likelihood.
