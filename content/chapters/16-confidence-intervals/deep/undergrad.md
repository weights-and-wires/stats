---
tier: undergrad
minutes: 27
sources:
  - title: "Brown, Cai, and DasGupta (2001), Interval estimation for a binomial proportion, Statistical Science"
    url: "https://doi.org/10.1214/ss/1009213286"
  - title: "MIT 18.05, class 22 reading: Confidence intervals based on normal data"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class22-prep_pdf"
  - title: "Cambridge Part IB Statistics, lecture notes by Dexter Chua"
    url: "https://dec41.user.srcf.net/notes/IB_L/statistics.pdf"
  - title: "OpenIntro Statistics, fourth edition"
    url: "https://www.openintro.org/book/os/"
---

The core tier built every interval from a pivot and stated the Wilson
interval without deriving it. This page derives it, adds the two other
intervals for a proportion you will meet in practice, and then computes
coverage exactly rather than asserting it. It extends the recipe to two
samples, to the next observation rather than the mean, and to count data
through the delta method. It ends by breaking each assumption on purpose and
measuring what happens to coverage.

## Deriving the Wilson interval, and two relatives

**Wilson.** The score pivot $Z = (\hat p - p)/\sqrt{p(1-p)/n}$ keeps the true
$p$ in the standard error. The set of $p$ with $Z^2 \le z^2$, writing
$z = z_{\alpha/2}$, is

$$n(\hat p - p)^2 \le z^2 p(1-p) \iff \Big(1 + \frac{z^2}{n}\Big)p^2 - \Big(2\hat p + \frac{z^2}{n}\Big)p + \hat p^2 \le 0$$

A quadratic with positive leading coefficient is non-positive between its
roots, so the set is an interval. The quadratic formula gives the centre

$$\tilde p = \frac{2\hat p + z^2/n}{2(1 + z^2/n)} = \frac{\hat p + z^2/(2n)}{1 + z^2/n}$$

and, after simplifying the discriminant
$(2\hat p + z^2/n)^2 - 4(1 + z^2/n)\hat p^2 = (z^2/n)\big(4\hat p(1-\hat p) + z^2/n\big)$,
the half-width stated in the core tier. The centre is a weighted average of
$\hat p$ and $1/2$ with weight $z^2/(n + z^2)$ on $1/2$. The interval can
never leave $[0, 1]$, since the quadratic is positive at $p = 0$ and $p = 1$
unless $\hat p$ is exactly 0 or 1.

**Agresti-Coull.** Take Wilson's centre, which at 95% is almost
$(x + 2)/(n + 4)$ since $z^2 \approx 4$, and put a Wald interval around it:

$$\tilde p \pm z\sqrt{\frac{\tilde p(1-\tilde p)}{n + z^2}}, \qquad \tilde p = \frac{x + z^2/2}{n + z^2}$$

This is "add two successes and two failures", and it is slightly wider than
Wilson near the boundary.

**Clopper-Pearson.** Invert two one-sided exact binomial tests. The upper
limit $p_U$ is the $p$ at which seeing $x$ or fewer successes has probability
$\alpha/2$, and the lower limit $p_L$ is where seeing $x$ or more has
probability $\alpha/2$. The endpoints are beta quantiles because of an
identity with a neat proof. Generate $X \sim \text{Binomial}(n,p)$ as the
number of $n$ independent uniforms below $p$. Then $X \ge x$ exactly when the
$x$-th smallest uniform $U_{(x)}$ is at most $p$, and $U_{(x)} \sim
\text{Beta}(x, n - x + 1)$. So

$$P(X \ge x) = P\big(\text{Beta}(x, n-x+1) \le p\big)$$

and $p_L$ is the $\alpha/2$ quantile of $\text{Beta}(x, n-x+1)$, while $p_U$
is the $1 - \alpha/2$ quantile of $\text{Beta}(x+1, n-x)$.

For $x = 3$ successes in $n = 20$ trials, the four 95% intervals are:

| Method | Interval |
|---|---|
| Wald | $(-0.006,\ 0.306)$ |
| Wilson | $(0.052,\ 0.360)$ |
| Agresti-Coull | $(0.044,\ 0.369)$ |
| Clopper-Pearson | $(0.032,\ 0.379)$ |

The Wald interval includes negative values of a probability. The other three
are shifted upward, because with $\hat p = 0.15$ the binomial is skewed and an
interval symmetric about $\hat p$ is the wrong shape.

## Computing coverage exactly

Coverage for a binomial interval is a finite sum, so there is no need to
simulate it. For a given $p$, add up the probabilities of the counts $x$
whose interval contains $p$:

$$C_n(p) = \sum_{x=0}^{n} \binom{n}{x}p^x(1-p)^{n-x}\,\mathbf 1\{p \in [L(x), U(x)]\}$$

The following code evaluates this for the Wald and Wilson intervals and
prints four values of each. The Agresti-Coull and Clopper-Pearson columns
below come from analogous functions.

```python
import numpy as np
from scipy import stats
z = stats.norm.ppf(0.975)
def wald(x, n):
    p = x / n
    return p - z * np.sqrt(p * (1 - p) / n), p + z * np.sqrt(p * (1 - p) / n)

def wilson(x, n):
    p = x / n
    c = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    h = z / (1 + z**2 / n) * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))
    return c - h, c + h

def coverage(method, n, p):
    x = np.arange(n + 1)
    lo, hi = method(x, n)
    return stats.binom.pmf(x, n, p)[(lo <= p) & (p <= hi)].sum()
for method in (wald, wilson):
    print([round(float(coverage(method, 20, p)), 3) for p in (0.05, 0.1, 0.2, 0.5)])
```

With $n = 20$ the results are these, with the averages taken over a fine grid
of $p$ from 0.01 to 0.99:

| $p$ | Wald | Wilson | Agresti-Coull | Clopper-Pearson |
|---|---|---|---|---|
| 0.05 | 0.639 | 0.925 | 0.984 | 0.984 |
| 0.10 | 0.876 | 0.957 | 0.957 | 0.989 |
| 0.20 | 0.921 | 0.956 | 0.956 | 0.978 |
| 0.50 | 0.959 | 0.959 | 0.959 | 0.959 |
| average | 0.861 | 0.954 | 0.961 | 0.977 |

Three lessons come out of the table. The Wald interval is badly short of
95% for small $p$. Clopper-Pearson never drops below 95%, which is its
design, but it is conservative on average, so it is wider than it needs to
be. Wilson averages close to 95% while dipping below it at some values of
$p$.

The Wald coverage also jumps around as $n$ changes. At $p = 0.2$ it is
0.951 for $n = 23$ and 0.873 for $n = 24$. Adding one observation drops the
coverage by nearly eight points, because it moves which integer counts fall
inside the interval. This is the oscillation that Brown, Cai, and DasGupta
documented, and it is why "$n$ is large enough" has no fixed threshold for the
Wald interval.

Why can Clopper-Pearson promise at least 95% at every $p$? Fix $p$ and look
at the misses above it: $p > p_U(X)$. The upper limit $p_U(x)$ increases with
$x$, so this happens exactly when $X \le x^*$, where $x^*$ is the largest
count with $p_U(x^*) < p$. The probability $P_q(X \le x^*)$ decreases as $q$
increases, so

$$P_p(X \le x^*) \le P_{p_U(x^*)}(X \le x^*) = \frac{\alpha}{2}$$

where the equality is the definition of $p_U$. The same argument bounds the
misses below $p$ by $\alpha/2$, so the coverage is at least $1 - \alpha$. The
inequality is usually strict, because the binomial jumps in steps and the
bound is met only at the endpoints themselves. That slack is the price of an
exact guarantee with discrete data.

## Two samples, paired data, and the next observation

**Difference of two means.** For independent normal samples of sizes $n_1$
and $n_2$, $\bar X_1 - \bar X_2 \sim N\big(\mu_1 - \mu_2,\ \sigma_1^2/n_1 +
\sigma_2^2/n_2\big)$. If the variances are equal, pool them into
$S_p^2 = \big((n_1-1)S_1^2 + (n_2-1)S_2^2\big)/(n_1 + n_2 - 2)$, and
$(\bar X_1 - \bar X_2 - (\mu_1 - \mu_2))\big/\big(S_p\sqrt{1/n_1 + 1/n_2}\big)$
is an exact $t_{n_1+n_2-2}$ pivot. If they are not equal, no exact pivot
exists, and Welch's interval uses the standard error
$\sqrt{S_1^2/n_1 + S_2^2/n_2}$ with approximate degrees of freedom

$$\nu = \frac{\big(S_1^2/n_1 + S_2^2/n_2\big)^2}{\dfrac{(S_1^2/n_1)^2}{n_1 - 1} + \dfrac{(S_2^2/n_2)^2}{n_2 - 1}}$$

This comes from matching moments. Treat $V = S_1^2/n_1 + S_2^2/n_2$ as if it
were $c\,\chi^2_\nu/\nu$. That has mean $c$ and variance $2c^2/\nu$, while
$\operatorname{Var}(S_i^2/n_i) = 2\sigma_i^4/\big(n_i^2(n_i - 1)\big)$. Equating
the variances and replacing each $\sigma_i^2$ by $S_i^2$ gives $\nu$.

Take the core tier's 10 deliveries on the trial route ($\bar x_1 = 39.5$,
$s_1 \approx 3.03$) and 8 timed on the current route: 45, 47, 43, 49, 44, 46,
48, 42 minutes ($\bar x_2 = 45.5$, $s_2 \approx 2.45$). The current route
takes longer, and the difference is 6.0
minutes, with standard error $\sqrt{0.917 + 0.750} \approx 1.291$ and
$\nu \approx 16.0$. With $t_{16, 0.025} \approx 2.120$, Welch's interval is
$6.0 \pm 2.74$, from about 3.26 to 8.74 minutes. The pooled interval, with
$s_p^2 \approx 7.78$, is 3.20 to 8.80. The trial route saves between about 3
and 9 minutes a delivery.

**Paired data.** If the same 8 drivers had driven both routes, the two
samples would not be independent, and the right move is to take the 8
differences $d_i$ and build a one-sample $t$ interval from them. Pairing
removes the driver-to-driver variation from the standard error, which is
often most of it.

**The next observation.** A confidence interval is for $\mu$. A
**prediction interval** is for one future value $X_{n+1}$ from the same
normal population. Since $X_{n+1} - \bar X$ has variance
$\sigma^2(1 + 1/n)$ and is independent of $S$, the pivot
$(X_{n+1} - \bar X)/\big(S\sqrt{1 + 1/n}\big) \sim t_{n-1}$ gives

$$\bar X \pm t_{n-1,\alpha/2}\,S\sqrt{1 + 1/n}$$

For the current route this is $45.5 \pm 6.14$, from 39.4 to 51.6 minutes,
against a confidence interval for the mean of 43.5 to 47.5. As $n$ grows,
the confidence interval shrinks to a point and the prediction interval does
not: it tends to $\mu \pm z_{\alpha/2}\sigma$, because a single delivery stays
as variable as ever.

## Large-sample intervals from the delta method

When no exact pivot exists, [Large samples](/book/12-large-samples)
supplies an approximate one. If $\sqrt n(\hat\theta - \theta)
\xrightarrow{d} N(0, v(\theta))$ and $g$ is differentiable with
$g'(\theta) \ne 0$, then $\sqrt n\big(g(\hat\theta) - g(\theta)\big)
\xrightarrow{d} N\big(0, g'(\theta)^2 v(\theta)\big)$. You can build the
interval on any scale $g$ and transform the endpoints back. The choice of
scale matters.

Take a count: 18 equipment faults in 6 months, modelled as Poisson with rate
$\lambda$ per month, so $X \sim \text{Poisson}(6\lambda)$ and
$\hat\lambda = 3$.

- **Raw scale.** $\operatorname{Var}(X) = 6\lambda$, giving
  $\hat\lambda \pm 1.96\sqrt{x}/6$, from 1.61 to 4.39.
- **Log scale.** $\operatorname{Var}(\log X) \approx 1/(6\lambda)$, giving
  $\exp(\log x \pm 1.96/\sqrt x)/6$, from 1.89 to 4.76. The interval is
  asymmetric and can never go below zero.
- **Square-root scale.** $\operatorname{Var}(\sqrt X) \approx 1/4$ whatever
  $\lambda$ is, which makes $\sqrt X$ variance-stabilising. The interval is
  $(\sqrt x \pm 0.98)^2/6$, from 1.77 to 4.55.
- **Exact.** By the Poisson-gamma identity
  $P(\text{Poisson}(\mu) \ge x) = P(\text{Gamma}(x, 1) \le \mu)$, inverting
  two one-sided tests gives chi-square quantiles:
  $\chi^2_{2x,\,0.975}/12$ to $\chi^2_{2x+2,\,0.025}/12$ in the book's
  upper-tail notation, from 1.78 to 4.74.

The transformed intervals sit much closer to the exact one than the raw Wald
interval does. The general rule is to build the interval on a scale where the
estimator's distribution is closest to normal with a variance that does not
depend on the parameter, then transform back.

## Breaking the assumptions on purpose

The core tier listed the assumptions. Here each one is broken in a
simulation, and the damage is measured. Each figure below comes from at
least 50,000 simulated samples.

**Skewed population, $t$ interval.** Draw from an exponential distribution
with mean 1, which is strongly right-skewed. The nominal 95% $t$ interval
covers the mean 90.1% of the time at $n = 10$ and 93.2% at $n = 40$. The
misses are lopsided: at $n = 10$, 9.5% of intervals lie wholly below the
mean and 0.4% wholly above it. With right skew, a sample that misses the long
tail has a small mean and a small $s$ at the same time, so the interval is
both too low and too short.

**High kurtosis, chi-square interval for $\sigma^2$.** For large $n$ the
chi-square interval is close to $S^2 \pm 1.96\,\sigma^2\sqrt{2/n}$, because
under normality $\operatorname{Var}(S^2) \approx 2\sigma^4/n$. In general
$\operatorname{Var}(S^2) \approx (\mu_4 - \sigma^4)/n$, where $\mu_4$ is the
fourth central moment. For the exponential, $\mu_4 = 9\sigma^4$, so the true
standard deviation of $S^2$ is $\sqrt{8/2} = 2$ times what the interval
assumes, and coverage tends to $P(|Z| \le 1.96/2) = 2\Phi(0.98) - 1 \approx
0.673$. The simulations give 73.3% at $n = 20$, 69.1% at $n = 100$, and 67.5%
at $n = 1000$. More data does not help, and here it makes things worse.

**Clustering.** Take 20 clusters of 5 observations, such as 20 classrooms of
5 pupils, with intra-cluster correlation $\rho = 0.2$. The variance of
$\bar X$ is inflated by the design effect $1 + (m-1)\rho = 1.8$ with
cluster size $m = 5$. A $t$ interval that assumes independence covers about
$2\Phi(1.96/\sqrt{1.8}) - 1 \approx 0.856$ of the time, and the simulation
gives 85.5%. A $z$ interval with $s$ in place of $\sigma$ does slightly
worse, at about 85.0%. The fix is to treat the cluster means as the observations, or to
use a standard error that accounts for clustering.

## Where intervals go next in this book

The recipe on this page returns throughout the rest of the book.

- [Likelihood](/book/14-likelihood). The likelihood-ratio interval
  $\{\theta : 2(\ell(\hat\theta) - \ell(\theta)) \le \chi^2_{1,\alpha}\}$ is
  another inversion, often better than Wald in small samples.
- [Sufficiency and data reduction](/book/15-sufficiency-and-data-reduction).
  The pivots here are functions of sufficient statistics, which is why they
  lose nothing.
- [The Bayesian account](/book/17-the-bayesian-account). A credible interval
  answers the question the confidence interval refuses to: a probability for
  the parameter given the data.
- [Hypothesis tests](/book/18-hypothesis-tests). Every interval on this page
  is the set of null values a test would not reject.
- [Many tests at once](/book/21-many-tests-at-once). Reporting ten intervals
  at 95% each gives less than 95% chance that all ten are right, and
  Bonferroni-style adjustments repair it.
- [The linear model](/book/22-the-linear-model). Intervals for regression
  coefficients, and the distinction between an interval for the mean response
  and a prediction interval for a future response.
- [Resampling and rank methods](/book/24-resampling-and-rank-methods). The
  bootstrap builds an interval when no pivot and no delta method is at hand.

## Further reading

- [Brown, Cai, and DasGupta (2001)](https://doi.org/10.1214/ss/1009213286).
  The paper on binomial intervals. Its figures of Wald coverage against $n$
  and $p$ are worth studying, and its recommendations are the ones this page
  follows.
- [MIT 18.05, class 22 reading](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class22-prep_pdf).
  Pivots for normal data, including the chi-square interval for the
  variance, with worked problems.
- [Cambridge Part IB Statistics notes](https://dec41.user.srcf.net/notes/IB_L/statistics.pdf).
  The confidence interval section treats intervals as inverted tests from
  the start, which prepares you for the postgraduate tier.
- [OpenIntro Statistics](https://www.openintro.org/book/os/). The chapters
  on inference for numerical data cover two-sample and paired intervals with
  real datasets.
