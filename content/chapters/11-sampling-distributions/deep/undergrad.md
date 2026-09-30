---
tier: undergrad
minutes: 20
sources:
  - title: "MIT OCW 18.05 Introduction to Probability and Statistics, Spring 2022"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/"
  - title: "MIT OCW 18.650 Statistics for Applications, Fall 2016"
    url: "https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/"
  - title: "Penn State STAT 414 Introduction to Probability Theory, online notes"
    url: "https://online.stat.psu.edu/stat414/"
  - title: "Richard Weber, Statistics (Cambridge Part IB) lecture notes"
    url: "http://www.statslab.cam.ac.uk/~rrw1/stats/"
---

The core tier reached $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$ by an argument that assumed the independence of $\bar X$ and $S^2$ and then cancelled moment generating functions. This page proves the independence and the chi-square result together with one change of variables, builds the chi-square family from a single squared normal, works out the moments of $t$, measures what goes wrong without normality, and finishes with a two-sample problem worked from raw summaries to a conclusion.

## The Helmert transformation proves both facts at once

Standardise the sample as $Z_i = (X_i - \mu)/\sigma$, so $Z_1, \dots, Z_n$ are i.i.d. $N(0,1)$ with joint density

$$f(\mathbf z) = (2\pi)^{-n/2}\exp\!\left(-\tfrac12 \lVert \mathbf z \rVert^2\right)$$

This density depends on $\mathbf z$ only through its length. That single fact drives everything in this section.

Build an $n \times n$ matrix $H$, the Helmert matrix, row by row. The first row is $(1, 1, \dots, 1)/\sqrt n$. For $k = 2, \dots, n$, row $k$ has $k-1$ entries equal to 1, then one entry equal to $-(k-1)$, then zeros, all divided by $\sqrt{k(k-1)}$. For $n = 3$ it is

$$H = \begin{bmatrix} 1/\sqrt3 & 1/\sqrt3 & 1/\sqrt3 \\ 1/\sqrt2 & -1/\sqrt2 & 0 \\ 1/\sqrt6 & 1/\sqrt6 & -2/\sqrt6 \end{bmatrix}$$

Each row has length 1, since $\bigl((k-1) + (k-1)^2\bigr)/\bigl(k(k-1)\bigr) = 1$. Row $k \ge 2$ is orthogonal to row 1, because its entries sum to zero. Rows $k < l$ are orthogonal to each other, because row $l$ is constant on the positions where row $k$ is non-zero, and row $k$ sums to zero there. So $H$ is orthogonal: $H^\top H = I$.

Set $\mathbf Y = H\mathbf Z$. The transformation is linear with $|\det H| = 1$, so the change-of-variables formula gives $\mathbf Y$ the density $f(H^\top \mathbf y)$. Orthogonal matrices preserve length, so $\lVert H^\top\mathbf y\rVert = \lVert \mathbf y\rVert$, and $\mathbf Y$ has exactly the same density as $\mathbf Z$. In words: $Y_1, \dots, Y_n$ are i.i.d. $N(0,1)$.

Read off the two pieces. The first coordinate is

$$Y_1 = \frac{1}{\sqrt n}\sum_{i=1}^n Z_i = \sqrt n\,\bar Z = \frac{\sqrt n(\bar X - \mu)}{\sigma}$$

The remaining coordinates carry everything else. Length is preserved, so

$$\sum_{k=2}^n Y_k^2 = \lVert\mathbf Y\rVert^2 - Y_1^2 = \sum_{i=1}^n Z_i^2 - n\bar Z^2 = \sum_{i=1}^n (Z_i - \bar Z)^2 = \frac{(n-1)S^2}{\sigma^2}$$

Two conclusions follow with no further work. First, $(n-1)S^2/\sigma^2$ is a function of $Y_2, \dots, Y_n$ alone, and these are independent of $Y_1$, so $S^2$ is independent of $\bar X$. Second, $(n-1)S^2/\sigma^2$ is a sum of $n-1$ squared independent standard normals, which is $\chi^2_{n-1}$ by definition. The lost degree of freedom is the coordinate $Y_1$, which the sample mean uses up. The postgraduate tier states the general version of this argument as Cochran's theorem.

The proof used normality in exactly one place: the density depends only on $\lVert\mathbf z\rVert$. For an exponential or uniform sample the rotated coordinates are not independent, and both conclusions fail.

## The chi-square family from a single squared normal

The core tier defined $\chi^2_k$ as a sum of $k$ squared independent standard normals. Its density follows from the case $k = 1$. For $V = Z^2$ and $v > 0$,

$$P(V \le v) = P(-\sqrt v \le Z \le \sqrt v) = 2\Phi(\sqrt v) - 1$$

Differentiating with the chain rule gives

$$f_V(v) = 2\phi(\sqrt v)\cdot\frac{1}{2\sqrt v} = \frac{1}{\sqrt{2\pi}}\,v^{-1/2}e^{-v/2}, \qquad v > 0$$

This is the Gamma density with shape $1/2$ and scale 2. Its moment generating function is $M_V(t) = (1-2t)^{-1/2}$ for $t < 1/2$. A sum of $k$ independent copies has MGF $(1-2t)^{-k/2}$, which is the Gamma MGF with shape $k/2$ and scale 2. So

$$f_{\chi^2_k}(v) = \frac{v^{k/2-1}e^{-v/2}}{2^{k/2}\,\Gamma(k/2)}, \qquad \mathbb E[\chi^2_k] = k, \qquad \operatorname{Var}(\chi^2_k) = 2k$$

Each squared normal has mean 1 and variance $\mathbb E[Z^4] - 1 = 3 - 1 = 2$, which is where $k$ and $2k$ come from.

Two consequences for $S^2$ are worth separating, because only one of them needs normality:

- **Unbiasedness holds for any population with finite variance.** From the identity $\sum_i (X_i - \bar X)^2 = \sum_i (X_i-\mu)^2 - n(\bar X - \mu)^2$, taking expectations gives $n\sigma^2 - n(\sigma^2/n) = (n-1)\sigma^2$, so $\mathbb E[S^2] = \sigma^2$. No distributional assumption beyond independence entered.
- **The variance formula is normal-only.** Under normality, $\operatorname{Var}\bigl((n-1)S^2/\sigma^2\bigr) = 2(n-1)$, so $\operatorname{Var}(S^2) = 2\sigma^4/(n-1)$. For a general population with excess kurtosis $\kappa = \mathbb E[(X-\mu)^4]/\sigma^4 - 3$, the exact result is $\operatorname{Var}(S^2) = \sigma^4\bigl(2/(n-1) + \kappa/n\bigr)$. The normal has $\kappa = 0$. An exponential population has $\kappa = 6$, which makes $S^2$ roughly four times as variable as the chi-square theory says once $n$ is moderate.

The chi-square result is also a pivot: its distribution does not depend on $\sigma^2$. Inverting $\chi^2_{n-1,0.975} \le (n-1)S^2/\sigma^2 \le \chi^2_{n-1,0.025}$ gives the exact $95\%$ interval for $\sigma^2$,

$$\left[\frac{(n-1)S^2}{\chi^2_{n-1,0.025}},\ \frac{(n-1)S^2}{\chi^2_{n-1,0.975}}\right]$$

where $\chi^2_{k,\alpha}$ is the upper-tail critical value, as in the book's notation. The interval is not symmetric about $S^2$, because the chi-square density is skewed right. The extended example at the end of this page computes one.

## Moments of the t-distribution, and why one degree of freedom is Cauchy

Write $T = Z/\sqrt{V/\nu}$ with $Z \sim N(0,1)$ independent of $V \sim \chi^2_\nu$. Independence lets you split moments: $\mathbb E[T^2] = \mathbb E[Z^2]\cdot\nu\,\mathbb E[1/V]$. The last factor is a Gamma integral. Using the $\chi^2_\nu$ density,

$$\mathbb E\!\left[\frac1V\right] = \int_0^\infty \frac{v^{\nu/2-2}e^{-v/2}}{2^{\nu/2}\Gamma(\nu/2)}\,dv = \frac{2^{\nu/2-1}\Gamma(\nu/2-1)}{2^{\nu/2}\Gamma(\nu/2)} = \frac{1}{2(\nu/2-1)} = \frac{1}{\nu-2}$$

for $\nu > 2$, using $\Gamma(a+1) = a\Gamma(a)$. The integral diverges at 0 when $\nu \le 2$. So

$$\mathbb E[T] = 0 \ (\nu > 1), \qquad \operatorname{Var}(T) = \frac{\nu}{\nu - 2} \ (\nu > 2)$$

For $\nu = 5$ the variance is $5/3 \approx 1.67$, for $\nu = 10$ it is $1.25$, and for $\nu = 30$ it is about $1.07$. The extra variance above 1 measures how much the estimate $S$ adds to the uncertainty of the standardised mean.

The density $f_T(t) \propto (1 + t^2/\nu)^{-(\nu+1)/2}$ decays like $|t|^{-(\nu+1)}$, so $\mathbb E|T|^r$ is finite exactly when $r < \nu$. At $\nu = 1$, $V = Z'^2$ for a second standard normal $Z'$, and $T = Z/|Z'|$. By symmetry of $Z$, this has the same distribution as $Z/Z'$, a ratio of independent standard normals, which is the standard Cauchy distribution. It has no mean. A t-interval from a sample of two observations is therefore built on a distribution with no expected value, which is why its critical value, 12.706, is so large.

## What normality buys, assumption by assumption

Every exact statement in this chapter assumed a normal population. The following list separates what survives without that assumption from what fails, with a concrete case for each failure:

- **The centre and spread of $\bar X$.** $\mathbb E[\bar X] = \mu$ and $\operatorname{Var}(\bar X) = \sigma^2/n$ need only independence and a finite variance. These survive every population in this list.
- **The normal shape of $\bar X$.** Exact only for a normal population. For exponential data, $\bar X$ has a Gamma distribution for every $n$. The next chapter shows the shape still approaches normal as $n$ grows.
- **The independence of $\bar X$ and $S^2$.** A short computation, taking $\mu = 0$ without loss of generality, gives $\operatorname{Cov}(\bar X, S^2) = \mu_3/n$, where $\mu_3 = \mathbb E[(X-\mu)^3]$. The key steps are $\mathbb E[\bar X \sum_j X_j^2] = \mu_3$ and $\mathbb E[\bar X^3] = \mu_3/n^2$. Any skewed population makes $\bar X$ and $S^2$ correlated. For exponential data the correlation is positive: samples with a large mean tend to have a large spread.
- **The t-test for a mean.** Reasonably robust for symmetric, light-tailed populations. A simulation with uniform data and $n = 10$ gives a two-sided size of about $5.4\%$ at nominal $5\%$. For skewed data it fails asymmetrically. With exponential data and $n = 10$, the lower tail rejects about $9.5\%$ of the time and the upper tail about $0.4\%$, a total near $10\%$. The positive correlation between $\bar X$ and $S$ explains the lopsidedness: a low sample mean usually comes with a small $S$, which inflates $|T|$.
- **The chi-square test for a variance.** Not robust, even for large $n$, for any population with non-zero excess kurtosis. The normal theory says $(n-1)S^2/\sigma^2$ has variance $2(n-1)$, but its true variance is close to $(n-1)(2 + \kappa)$. For large $n$ the actual size of a nominal $5\%$ two-sided test tends to $2\bigl(1 - \Phi(1.96\sqrt{2/(2+\kappa)})\bigr)$. That is about $0.33$ for an exponential population ($\kappa = 6$) and $0.002$ for a uniform one ($\kappa = -1.2$). More data makes this worse, not better, because the test keeps using the wrong variance.

The following code measures the variance test's actual size by simulation, for a normal population and an exponential one, both with variance 1:

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(1)
n, reps = 30, 20000
lo, hi = stats.chi2.ppf([0.025, 0.975], df=n - 1)
for name, draw in [("normal", rng.standard_normal),
                   ("exponential", rng.standard_exponential)]:
    x = draw((reps, n))
    stat = (n - 1) * x.var(axis=1, ddof=1) / 1.0   # both have variance 1
    size = np.mean((stat < lo) | (stat > hi))
    print(name, round(size, 3))                     # about 0.051 and 0.281
```

The normal row comes out at the nominal level. The exponential row rejects a true null more than a quarter of the time. Rerun it with `n = 1000` and the exponential size climbs to about $0.32$, matching the limit in the list.

## An extended example: comparing two production lines

A factory runs two lines that cut steel rods to a nominal 50 mm. An engineer measures a random sample from each. Line A gives $n_1 = 12$ rods with $\bar x_1 = 50.8$ mm and $s_1 = 1.9$ mm. Line B gives $n_2 = 10$ rods with $\bar x_2 = 49.1$ mm and $s_2 = 2.4$ mm. Rod lengths on each line are taken to be normal, and the two samples are independent.

**Step 1: are the spreads different?** Under $H_0: \sigma_1^2 = \sigma_2^2$, the ratio $S_1^2/S_2^2$ follows $F_{11,9}$. The observed ratio is

$$F = \frac{1.9^2}{2.4^2} = \frac{3.61}{5.76} \approx 0.627$$

The central $95\%$ of $F_{11,9}$ runs from about $0.279$ to $3.912$, and $0.627$ sits well inside. The two-sided p-value is about $0.46$, so the data give no reason to doubt equal variances. Given the previous section, remember that this F-test leans on normality as heavily as the chi-square test does.

**Step 2: pool the variances.** With equal variances accepted, the pooled estimate weights each sample variance by its degrees of freedom:

$$s_p^2 = \frac{11(3.61) + 9(5.76)}{20} = \frac{39.71 + 51.84}{20} = 4.5775, \qquad s_p \approx 2.140$$

Under normality $20 s_p^2/\sigma^2 \sim \chi^2_{20}$, because degrees of freedom add across independent samples.

**Step 3: compare the means.** The standard error of $\bar X_1 - \bar X_2$ is

$$s_p\sqrt{\frac{1}{12} + \frac{1}{10}} = 2.140 \times 0.4282 \approx 0.916$$

and the two-sample statistic is

$$T = \frac{50.8 - 49.1}{0.916} \approx 1.856 \quad\text{on } 20 \text{ degrees of freedom}$$

The two-sided p-value is about $0.078$. With $t_{20, 0.025} = 2.086$, the $95\%$ interval for $\mu_1 - \mu_2$ is $1.7 \pm 2.086 \times 0.916$, roughly $-0.21$ mm to $3.61$ mm. It contains zero, but only just, and its width says the data cannot yet separate "no difference" from "line A runs over 3 mm long".

**Step 4: check against Welch's version.** Without pooling, the standard error is $\sqrt{s_1^2/n_1 + s_2^2/n_2} \approx 0.936$, $T \approx 1.815$, and the Welch-Satterthwaite degrees of freedom come to about $17.05$, giving a p-value of about $0.087$. The two analyses agree, which is reassuring when sample sizes are close.

**Step 5: an interval for line A's variance.** Using the chi-square pivot with $\chi^2_{11,0.025} = 21.920$ and $\chi^2_{11,0.975} = 3.816$,

$$\left[\frac{39.71}{21.920},\ \frac{39.71}{3.816}\right] \approx [1.81,\ 10.41] \text{ mm}^2$$

so $\sigma_1$ lies between about 1.35 mm and 3.23 mm. The interval is wide. Twelve observations pin down a mean far better than a spread.

The following code reproduces steps 1 and 3:

```python
from scipy import stats

n1, m1, s1 = 12, 50.8, 1.9
n2, m2, s2 = 10, 49.1, 2.4
F = s1**2 / s2**2
p_F = 2 * min(stats.f.cdf(F, n1 - 1, n2 - 1), stats.f.sf(F, n1 - 1, n2 - 1))
sp2 = ((n1 - 1) * s1**2 + (n2 - 1) * s2**2) / (n1 + n2 - 2)
se = (sp2 * (1 / n1 + 1 / n2)) ** 0.5
t = (m1 - m2) / se
p_t = 2 * stats.t.sf(abs(t), n1 + n2 - 2)
print(round(F, 3), round(p_F, 3), round(t, 3), round(p_t, 3))  # 0.627 0.459 1.856 0.078
```

## Where these distributions reappear

The results on this page are used throughout the rest of the book:

- [Large samples](/book/12-large-samples) explains why the t-interval for a mean recovers for non-normal data as $n$ grows, while the chi-square test for a variance does not. The delta-method calculation there produces the $(2 + \kappa)$ factor used earlier on this page.
- [Sufficiency and data reduction](/book/15-sufficiency-and-data-reduction) gives a second proof that $\bar X$ and $S^2$ are independent, through Basu's theorem, with no matrices at all.
- [Confidence intervals](/book/16-confidence-intervals) generalises the pivot idea used for $\sigma^2$ here: find a function of data and parameter whose distribution is known, then invert it.
- [Hypothesis tests](/book/18-hypothesis-tests) and [Optimal tests](/book/19-optimal-tests) take the t and F statistics as given and ask how powerful they are, which needs the noncentral versions from the postgraduate tier.
- [The linear model](/book/22-the-linear-model) replaces the one constraint $\sum_i (X_i - \bar X) = 0$ with $p$ constraints from $p$ fitted coefficients, and the residual sum of squares becomes $\sigma^2\chi^2_{n-p}$ by the same Helmert-style rotation.
- [Resampling and rank methods](/book/24-resampling-and-rank-methods) offers the bootstrap and rank tests for when the normal assumption fails in the ways listed here.

## Further reading

- [MIT OCW 18.05, Introduction to Probability and Statistics](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/). The readings on the t-distribution and on confidence intervals for the mean and variance match this page's level and include worked problems.
- [MIT OCW 18.650, Statistics for Applications](https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/). The lecture notes on parametric inference derive the chi-square and Student distributions and use them for tests, one level more formal than this page.
- [Penn State STAT 414 online notes](https://online.stat.psu.edu/stat414/). The lessons on the sampling distribution of the sample variance prove the chi-square result by a different route and include several numeric checks.
- [Richard Weber's Cambridge Part IB Statistics notes](http://www.statslab.cam.ac.uk/~rrw1/stats/). A compact treatment of the normal sample theory, including an orthogonal-transformation proof close to the Helmert argument here.
