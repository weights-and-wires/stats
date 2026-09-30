---
tier: undergrad
minutes: 22
sources:
  - title: "MIT OCW 18.05, Reading 18: Null hypothesis significance testing II"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class18-prep_pdf/"
  - title: "MIT OCW 18.05, Reading 19: Null hypothesis significance testing III"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class19-prep_pdf/"
  - title: "Penn State STAT 415, Introduction to Mathematical Statistics, lessons on tests and power"
    url: "https://online.stat.psu.edu/stat415/"
  - title: "Wasserman, All of Statistics, chapter 10"
    url: "https://link.springer.com/book/10.1007/978-0-387-21736-9"
  - title: "Student (1908), The probable error of a mean"
    url: "https://doi.org/10.1093/biomet/6.1.1"
  - title: "Johari, Pekelis, and Walsh (2017), Always valid inference: bringing sequential analysis to A/B testing"
    url: "https://arxiv.org/abs/1512.04922"
---

The core tier stated that the studentised mean has a $t$ distribution, that
Welch's test has "approximated, generally fractional" degrees of freedom, and
that the assumptions matter. This page derives the $t$ density and Welch's
degrees of freedom, computes exact power from the noncentral $t$, and then
breaks each assumption on purpose and measures the damage by simulation. It
works out how $p$-values behave when the null is false and when the data are
discrete, runs an A/B test from design to decision, and ends by placing the
chapter among its neighbours.

## Where the t distribution comes from

Let $X_1,\dots,X_n$ be i.i.d. $N(\mu,\sigma^2)$. Three facts from
[sampling distributions](/book/11-sampling-distributions) do the work:
$Z = (\bar X-\mu)/(\sigma/\sqrt n) \sim N(0,1)$, the quantity
$V = (n-1)S^2/\sigma^2$ has a $\chi^2_{\nu}$ distribution with $\nu = n-1$,
and $Z$ and $V$ are independent. Then

$$T = \frac{\bar X - \mu}{S/\sqrt n} = \frac{Z}{\sqrt{V/\nu}}$$

and the unknown $\sigma$ has cancelled. That cancellation is the point of
studentising: $T$ has the same distribution whatever $\sigma$ is.

**The density.** Given $V = v$, $T$ is $N(0, \nu/v)$. Average over $V$, whose
density is $v^{\nu/2-1}e^{-v/2}/\{2^{\nu/2}\Gamma(\nu/2)\}$:

$$f_T(t) = \int_0^\infty \sqrt{\frac{v}{2\pi\nu}}\,e^{-t^2v/(2\nu)}\,\frac{v^{\nu/2-1}e^{-v/2}}{2^{\nu/2}\Gamma(\nu/2)}\,dv$$

Collect the powers of $v$ and the exponent. The integrand is proportional to
$v^{(\nu+1)/2 - 1}\exp\{-v(1+t^2/\nu)/2\}$, and the gamma integral
$\int_0^\infty v^{a-1}e^{-bv}\,dv = \Gamma(a)/b^{a}$ with $a = (\nu+1)/2$ and
$b = (1+t^2/\nu)/2$ gives

$$f_T(t) = \frac{\Gamma\big((\nu+1)/2\big)}{\sqrt{\nu\pi}\,\Gamma(\nu/2)}\left(1 + \frac{t^2}{\nu}\right)^{-(\nu+1)/2}$$

The tails decay like $|t|^{-(\nu+1)}$, a power, rather than like
$e^{-t^2/2}$. That is the price of estimating $\sigma$: an unluckily small
$S$ inflates $T$. The two-sided $5\%$ critical value is $4.303$ at $\nu = 2$,
$2.262$ at $\nu = 9$, $2.045$ at $\nu = 29$, and $1.984$ at $\nu = 100$,
approaching $1.96$ because $V/\nu \to 1$ by the law of large numbers.

The independence of $\bar X$ and $S^2$ is special to the normal distribution;
for i.i.d. data it holds only for normal samples. For any other population
the $t$ distribution is an approximation, which the simulations below
measure.

**Welch's degrees of freedom.** For two independent normal samples with
unequal variances, the estimated variance of $\bar X_1 - \bar X_2$ is
$W = S_1^2/n_1 + S_2^2/n_2$, with mean $w = \sigma_1^2/n_1 + \sigma_2^2/n_2$.
$W$ is not a scaled chi-square, but it can be approximated by one,
$W \approx w\,\chi^2_\nu/\nu$, with $\nu$ chosen to match the variance. Since
$\operatorname{Var}(S_i^2) = 2\sigma_i^4/(n_i-1)$,

$$\operatorname{Var}(W) = \frac{2(\sigma_1^2/n_1)^2}{n_1-1} + \frac{2(\sigma_2^2/n_2)^2}{n_2-1}$$

and a scaled $\chi^2_\nu/\nu$ has variance $2w^2/\nu$. Setting the two equal
and plugging in the sample variances gives the Welch-Satterthwaite formula,

$$\hat\nu = \frac{\left(s_1^2/n_1 + s_2^2/n_2\right)^2}{\dfrac{(s_1^2/n_1)^2}{n_1-1} + \dfrac{(s_2^2/n_2)^2}{n_2-1}}$$

With $n_1 = 10$, $s_1 = 4$, $n_2 = 40$, and $s_2 = 1$, the formula gives
$\hat\nu \approx 9.3$. The degrees of freedom are close to those of the
small, noisy sample alone, because that sample contributes almost all of the
uncertainty.

## Exact power and the noncentral t

The core tier's sample-size formula assumed $\sigma$ known. With $\sigma$
estimated, write the true mean as $\mu_0 + \delta$. Then

$$T = \frac{Z + \delta\sqrt n/\sigma}{\sqrt{V/\nu}}$$

which has a **noncentral $t$ distribution** with $\nu$ degrees of freedom and
noncentrality $\lambda = \delta\sqrt n/\sigma$. Power is a tail probability of
that distribution. The following code finds the smallest $n$ for a two-sided
one-sample test at $\alpha = 0.05$ with power $0.8$ against a standardised
effect $d = \delta/\sigma = 0.5$:

```python
import numpy as np
from scipy import stats

def power(n, d=0.5, alpha=0.05):
    c = stats.t(n - 1).ppf(1 - alpha / 2)
    T = stats.nct(n - 1, d * np.sqrt(n))       # noncentral t under the alternative
    return T.sf(c) + T.cdf(-c)

z_n = ((stats.norm.ppf(0.975) + stats.norm.ppf(0.8)) / 0.5) ** 2
exact_n = next(n for n in range(2, 500) if power(n) >= 0.8)
print(z_n, exact_n, power(32), power(34))       # 31.4, 34, 0.782, 0.808
```

The normal formula says $31.4$, so 32. At $n = 32$ the exact power is only
$0.782$, and the true requirement is 34. For the two-sample test with $n$ per
group, the noncentrality is $\delta\sqrt{n/2}/\sigma$ and the degrees of
freedom are $2n-2$. The normal formula gives $62.8$ per group and the exact
answer is 64. The correction is small but always in the same direction, which
is why published sample-size tables are built from the noncentral $t$.

The same function traces the power curve. For the two-sided test, power
equals $\alpha$ at $d = 0$ and rises symmetrically on both sides, because the
noncentral $t$ with noncentrality $-\lambda$ is the mirror image of the one with
$\lambda$. The one-sided test that rejects for large $T$ behaves differently.
Its power is higher than the two-sided test's for $d > 0$, and it falls below
$\alpha$ for $d < 0$, so against alternatives on the wrong side it rejects
less often than it does under the null. A test whose power dips below its
size somewhere in the alternative is called biased, and the postgraduate tier
uses that property to narrow down which tests are worth considering.

## Breaking each assumption on purpose

The core tier listed the assumptions. The following numbers come from 200,000
simulated datasets under a true null, so each one estimates the actual Type I
error rate of a test whose nominal rate is $0.05$.

**Unequal variances with the pooled test.** With $n_1 = 10$, $\sigma_1 = 4$ and
$n_2 = 40$, $\sigma_2 = 1$, the pooled test rejects $29.4\%$ of the time and
Welch's test $5.0\%$. The pooled variance $s_p^2 = (9 \cdot 16 + 39 \cdot 1)/48 \approx 3.81$
is dominated by the large, quiet sample, so the pooled standard error is about
$0.69$ when the correct one is about $1.27$. Swap the variances, so the large
sample is the noisy one, and the pooled test rejects about $0.08\%$ of the time. It
is not conservative in any useful sense, because the same error that removes
false positives removes power. The code is short:

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(0)
x = rng.normal(0, 4, size=(200_000, 10))       # small sample, large spread
y = rng.normal(0, 1, size=(200_000, 40))       # large sample, small spread
pooled = stats.ttest_ind(x, y, axis=1, equal_var=True).pvalue
welch = stats.ttest_ind(x, y, axis=1, equal_var=False).pvalue
print((pooled < 0.05).mean(), (welch < 0.05).mean())   # about 0.29 and 0.05
```

**Skewed data.** For exponential data with $n = 10$, the two-sided one-sample
$t$ test rejects $9.9\%$ of the time, and the rejections are lopsided. The
lower tail rejects $9.5\%$ of the time against a nominal $2.5\%$, and the upper
tail $0.4\%$. With $n = 50$ the tails are $5.5\%$ and $0.9\%$: better, still
wrong. For right-skewed data, $\bar X$ and $S$ are positively correlated. A
sample with a low mean tends to have a small standard deviation too, which
makes $T$ very negative. The central limit theorem corrects this only at rate
$1/\sqrt n$, because the leading error term is proportional to the skewness.
A permutation or bootstrap test, from [resampling and rank methods](/book/24-resampling-and-rank-methods),
avoids the problem.

**Dependent observations.** For an AR(1) series with correlation $0.5$
between neighbours and $n = 50$, the one-sample $t$ test rejects $25.7\%$ of
the time. The variance of $\bar X$ is larger than $\sigma^2/n$ by a factor of
about $(1+\rho)/(1-\rho) = 3$, and $S^2$ does not see it. The chapter
[data in time](/book/27-data-in-time) builds standard errors that do.

**Looking at the data repeatedly.** Test a running mean with a $z$ test after
every 10 observations, up to 100, and stop at the first rejection. Under the
null this rejects $19.4\%$ of the time. Test after every single observation up
to 100 and it rejects $37.6\%$ of the time. Each look is a valid $5\%$ test;
the procedure as a whole is not. The research tier builds tests that stay
valid under any stopping rule.

## How p-values behave when the null is false, and when data are discrete

The core tier showed $P \sim \text{Uniform}(0,1)$ under a continuous null.
Under an alternative the distribution can also be computed exactly. For the
one-sided $z$ test, $P = 1 - \Phi(Z_{\text{obs}})$ with
$Z_{\text{obs}} \sim N(\lambda, 1)$ and $\lambda = \delta\sqrt n/\sigma$. Since
$P \le u$ exactly when $Z_{\text{obs}} \ge z_u$,

$$P(P \le u) = 1 - \Phi(z_u - \lambda) = \Phi(\lambda - z_u)$$

Take a study with power $0.5$ at $\alpha = 0.05$, so $\lambda = z_{0.05} = 1.645$.
Then $P(P \le 0.001) \approx 0.074$, $P(P \le 0.01) \approx 0.25$, and
$P(P \le 0.05) = 0.5$. The median $p$-value is exactly $0.05$, and the middle
$80\%$ of $p$-values run from $0.0017$ to $0.36$. Identical replications of
the same study, with a real effect, produce $p$-values spread over more than
two orders of magnitude. Even at power $0.8$ the middle $80\%$ runs from about
$0.0001$ to $0.11$. A single $p$-value is a noisy measurement, and a
replication that "fails" at $p = 0.2$ is entirely consistent with the original
finding.

**Discrete nulls.** For $X \sim \text{Binomial}(20, 0.5)$ with the two-sided
exact test, which adds the probabilities of all outcomes no more likely than
the one observed, the attainable $p$-values near the usual levels are
$0.0026$, $0.0118$, $0.0414$, and $0.1153$. Nothing lands between $0.0414$ and
$0.1153$. The rule "reject when $p \le 0.05$" rejects for $X \le 5$ or
$X \ge 15$, and its actual size is $0.0414$, not $0.05$. The $p$-value is
still valid, in the sense that $P(P \le u) \le u$ for every $u$, but it is
not uniform. The postgraduate tier proves this property in general and shows
how randomisation restores exact size.

## An A/B test from design to decision

An online shop tests a redesigned checkout page. The current page converts
$10\%$ of visitors. The team wants to detect a rise to $12\%$ with power $0.8$
in a two-sided test at $\alpha = 0.05$.

**Design.** For two proportions, the variance of the difference is
$2\bar p(1-\bar p)/n$ under the null, with $\bar p = 0.11$, and
$\{p_1(1-p_1) + p_2(1-p_2)\}/n$ under the alternative. Requiring the rejection
cutoff under the null to sit $z_{0.2}$ standard errors below the alternative
mean gives

$$n = \frac{\left(z_{\alpha/2}\sqrt{2\bar p(1-\bar p)} + z_{\beta}\sqrt{p_1(1-p_1) + p_2(1-p_2)}\right)^2}{(p_2-p_1)^2} \approx 3{,}841 \text{ per arm}$$

The team runs 3,850 visitors per arm, fixed in advance, and looks once.

**Analysis.** The old page converts 385 visitors ($10.0\%$) and the redesigned
page 452 ($11.74\%$). The following code computes the test and the interval:

```python
import numpy as np
from scipy import stats

n = 3850
x_a, x_b = 385, 452
p_a, p_b = x_a / n, x_b / n
pool = (x_a + x_b) / (2 * n)
se0 = np.sqrt(pool * (1 - pool) * 2 / n)          # standard error under H0
z = (p_b - p_a) / se0
p_value = 2 * stats.norm.sf(abs(z))
se1 = np.sqrt(p_a * (1 - p_a) / n + p_b * (1 - p_b) / n)
ci = (p_b - p_a) + np.array([-1, 1]) * 1.96 * se1
print(z, p_value, ci)          # about 2.45, 0.014, (0.0035, 0.0313)
```

The test gives $z \approx 2.45$ and $p \approx 0.014$, so the team rejects the
null of equal conversion. The 95% interval for the difference is $0.35$ to
$3.13$ percentage points.

**Reading it.** Three points are easy to miss.

- The test uses the pooled standard error, computed under $H_0$, and the
  interval uses the unpooled one. Here they agree to four decimal places, but
  they are not inversions of each other, so they can disagree when $|z|$ is
  near the cutoff. With 10 visitors per arm and 0 against 3 conversions, the
  pooled test gives $z \approx 1.88$ and does not reject, while the Wald
  interval excludes zero. With equal arms the pooled standard error is never
  the smaller one, so only this direction of disagreement occurs. The
  interval that is exactly dual to the pooled score test comes from inverting
  the score test at every hypothesised difference, the Miettinen-Nurminen
  interval. The exact duality of the core tier holds for the $t$ test because
  one standard error serves both.
- As a relative lift the estimate is $17\%$, and the interval runs from about
  $3.5\%$ to $31\%$. The data rule out no effect, and they do not pin the
  effect down. Whether a lift of $3.5\%$ would justify the redesign is a
  business question the test does not answer.
- Had the team checked the dashboard daily and stopped at the first
  $p < 0.05$, the simulation in the section on broken assumptions shows the
  error rate could have been several times $5\%$. A fixed-sample design is
  valid only when it is followed.

The square of this $z$ statistic, $6.02$, equals Pearson's chi-square
statistic for the $2 \times 2$ table of page by outcome, and the two tests give
the same $p$-value. The chapter [counts and categories](/book/20-counts-and-categories)
starts from that identity.

## How this chapter connects to its neighbours

The tests here rest on the estimation chapters before them and set up the
testing chapters after them.

- **Backwards.** The null distributions here are the sampling distributions
  of [sampling distributions](/book/11-sampling-distributions), and the
  duality with intervals runs through [confidence intervals](/book/16-confidence-intervals).
  The share of false discoveries among significant results, which a $p$-value
  cannot give, is a posterior probability from [the Bayesian account](/book/17-the-bayesian-account).
- **Forwards.** [Optimal tests](/book/19-optimal-tests) asks why the $z$ and
  $t$ tests are the right ones: the Neyman-Pearson lemma shows the one-sided
  $z$ test is most powerful against each alternative $\mu > \mu_0$, so it is
  uniformly most powerful, which is the Karlin-Rubin theorem.
  [Many tests at once](/book/21-many-tests-at-once) handles the repeated-look
  and many-comparison problems in general, and
  [resampling and rank methods](/book/24-resampling-and-rank-methods) gives
  tests that need neither normality nor large samples.

## Further reading

- [MIT OCW 18.05, Reading 18](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class18-prep_pdf/).
  The steps common to every significance test, Type I and Type II error
  probabilities computed, and the one- and two-sample $t$ tests.
- [MIT OCW 18.05, Reading 19](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class19-prep_pdf/).
  A catalogue of common tests, each with its hypotheses, statistic, and null
  distribution, and practice in choosing the right one for a dataset.
- [Penn State STAT 415](https://online.stat.psu.edu/stat415/). Open lesson
  notes on tests for means and proportions, power functions, and sample size,
  at the level of a first mathematical statistics course.
- [Wasserman, All of Statistics](https://link.springer.com/book/10.1007/978-0-387-21736-9).
  Chapter 10 covers the Wald test, $p$-values, and the permutation test in a
  few compact pages.
- [Johari, Pekelis, and Walsh, Always valid inference](https://arxiv.org/abs/1512.04922).
  Why repeated looks at an A/B test inflate the error rate, and a practical
  fix used on a commercial testing platform.
