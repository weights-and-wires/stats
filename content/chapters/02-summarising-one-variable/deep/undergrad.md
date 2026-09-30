---
tier: undergrad
minutes: 26
sources:
  - title: "MIT OCW 18.05, Introduction to Probability and Statistics"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/"
  - title: "Hyndman and Fan (1996), Sample quantiles in statistical packages, author's page"
    url: "https://robjhyndman.com/publications/quantiles/"
  - title: "NumPy reference, numpy.percentile and its method argument"
    url: "https://numpy.org/doc/stable/reference/generated/numpy.percentile.html"
  - title: "CMU 36-705, Intermediate Statistics (Wasserman), course page and notes"
    url: "https://www.stat.cmu.edu/~larry/=stat705/"
  - title: "OpenIntro Statistics, 4th edition, chapter 2: Summarizing data"
    url: "https://github.com/OpenIntroStat/openintro-statistics"
---

## Centres as the minimisers of a loss

The core tier introduced the mean, the median, and the idea that one is fragile
and the other robust. A single construction explains both. Pick a loss $L$ for
missing by $u$, and define the centre of $x_1,\dots,x_n$ as the $c$ that
minimises $\sum_i L(x_i - c)$. Three losses give three familiar summaries.

**Squared loss gives the mean.** The function $g(c) = \sum_i (x_i - c)^2$ is a
parabola in $c$. Setting $g'(c) = -2\sum_i(x_i - c) = 0$ gives $c = \bar x$, and
$g''(c) = 2n > 0$. A tidier proof shows the size of the penalty for missing:

$$\sum_{i=1}^{n}(x_i - c)^2 = \sum_{i=1}^{n}(x_i - \bar x)^2 + n(\bar x - c)^2$$

The cross term vanishes because the deviations from $\bar x$ sum to zero. This is
the same identity the core tier used to derive $\mathbb{E}[S^2]$, with $c$ in
place of $\mu$.

**Absolute loss gives the median.** Let $g(c) = \sum_i |x_i - c|$ and write
$x_{(1)} \le \cdots \le x_{(n)}$ for the sorted data. Between two consecutive
data points, $g$ is linear with slope

$$g'(c) = \#\{i : x_i < c\} - \#\{i : x_i > c\}$$

since moving $c$ right adds distance to every point on its left and removes it
from every point on its right. The slope rises from $-n$ to $n$ as $c$ moves
across the data, so $g$ is convex and is minimised where the slope changes
sign. For odd $n$ that happens at $x_{((n+1)/2)}$, the median. For even $n$ the
slope is exactly zero on the whole interval $[x_{(n/2)}, x_{(n/2+1)}]$, and every
point in it minimises $g$. The usual convention of averaging the two middle
values picks the midpoint of a set of minimisers.

**Maximum loss gives the midrange.** Minimising $\max_i |x_i - c|$ means
minimising $\max(c - x_{(1)}, x_{(n)} - c)$, which happens at $c = (x_{(1)} +
x_{(n)})/2$. The midrange depends on two points only, so it is even more fragile
than the mean.

The progression from absolute loss to squared loss to maximum loss is a
progression in how much the far points count, and robustness falls in the
same order. The construction returns twice later in the book. In
[Fitting a line](/book/04-fitting-a-line), least squares is squared loss with a
line in place of the constant $c$. In the postgraduate tier, M-estimators and
Huber's loss choose $L$ to sit between the first two cases.

## Chebyshev's inequality, proved and made sharp

The core tier stated Chebyshev's inequality. Its proof comes from a simpler
inequality in one line.

**Markov's inequality.** If $Y \ge 0$ and $a > 0$, then
$P(Y \ge a) \le \mathbb{E}[Y]/a$. The proof is that $Y \ge a\,\mathbf{1}\{Y
\ge a\}$ pointwise, and taking expectations of both sides gives the claim.

**Chebyshev's inequality.** Apply Markov to $Y = (X - \mu)^2$ and $a = k^2\sigma^2$:

$$P(|X - \mu| \ge k\sigma) = P\big((X-\mu)^2 \ge k^2\sigma^2\big) \le \frac{\mathbb{E}[(X-\mu)^2]}{k^2\sigma^2} = \frac{1}{k^2}$$

**The bound cannot be improved.** For $k > 1$, let $X$ take the values $-k$ and
$k$ with probability $1/(2k^2)$ each and the value 0 otherwise. Then $\mu = 0$,
$\sigma^2 = 2 \cdot k^2/(2k^2) = 1$, and $P(|X| \ge k) = 1/k^2$ exactly. So the
looseness of Chebyshev for bell-shaped data is not a flaw in the proof. It is
the price of covering every distribution, including this one.

**A version for any dataset.** The same argument works on a list of numbers.
Let $s_n$ be the standard deviation with divisor $n$, and let $m$ be the number
of points with $|x_i - \bar x| \ge k s_n$. Then

$$n s_n^2 = \sum_{i=1}^{n}(x_i - \bar x)^2 \ge m\,k^2 s_n^2 \quad\Longrightarrow\quad \frac{m}{n} \le \frac{1}{k^2}$$

No dataset has more than a quarter of its points two standard deviations from
its mean. This needs no randomness at all.

**How far can one point be?** Samuelson's inequality answers exactly. Every
point satisfies

$$|x_j - \bar x| \le \sqrt{n-1}\; s_n$$

*Proof.* Write $d_i = x_i - \bar x$. Because the deviations sum to zero,
$d_j = -\sum_{i \ne j} d_i$. By the Cauchy-Schwarz inequality,
$d_j^2 \le (n-1)\sum_{i \ne j} d_i^2 = (n-1)(n s_n^2 - d_j^2)$. Rearranging,
$n\,d_j^2 \le (n-1)\,n s_n^2$, which is the claim. Equality holds when all the
other points are equal to each other.

Apply it to the reading-challenge data, where $s_n = \sqrt{548} \approx 23.41$
and $n = 12$. The bound is $\sqrt{11} \times 23.41 \approx 77.6$ pages, and the
97-page reader sits $97 - 20 = 77$ pages from the mean. That student is almost
as far from the mean as any single value in a list of 12 can be. The
inequality also has a practical sting. In terms of $S$, which divides by
$n - 1$, it reads $|x_j - \bar x| \le (n-1)S/\sqrt{n}$. For $n = 10$ that is
$2.85\,S$, so a rule that flags points with $|z| > 3$ can never fire on a sample
of 10, however extreme the point. In a small sample the outlier inflates the
standard deviation that is supposed to detect it.

## How precise is the sample variance?

The core tier showed that $S^2$ is unbiased. How far it wanders from $\sigma^2$
decides whether a sample of 12 can tell you anything about spread, and a
rewriting of $S^2$ makes the calculation manageable.

**$S^2$ as an average over pairs.** For any numbers,

$$\sum_{i,j=1}^{n}(x_i - x_j)^2 = 2n\sum_i x_i^2 - 2\Big(\sum_i x_i\Big)^2 = 2n\sum_{i=1}^{n}(x_i - \bar x)^2$$

The sum over ordered pairs counts each unordered pair twice and the diagonal
terms are zero, so dividing both sides by $2n(n-1)$ gives

$$S^2 = \frac{1}{\binom{n}{2}}\sum_{i<j}\frac{(X_i - X_j)^2}{2}$$

Unbiasedness is then one line: for $i \ne j$, $\mathbb{E}[(X_i - X_j)^2/2] =
(\sigma^2 + \sigma^2)/2 = \sigma^2$. The $n - 1$ has become the number of other
points each point is paired with, which is another way to see the lost degree of
freedom.

**The variance of $S^2$.** Shifting every $X_i$ by a constant leaves $S^2$
unchanged, so take $\mu = 0$. Write $h_{ij} = (X_i - X_j)^2/2$ and
$\mu_4 = \mathbb{E}[X^4]$. Two pairs that share no index are independent, so
only two kinds of pair of pairs contribute covariance. Expanding and dropping
terms with an odd power of an independent mean-zero variable gives
$\mathbb{E}[(X_1 - X_2)^4] = 2\mu_4 + 6\sigma^4$ and
$\mathbb{E}[(X_1 - X_2)^2(X_1 - X_3)^2] = \mu_4 + 3\sigma^4$, so

$$\zeta_2 = \operatorname{Var}(h_{12}) = \frac{\mu_4 + \sigma^4}{2}, \qquad \zeta_1 = \operatorname{Cov}(h_{12}, h_{13}) = \frac{\mu_4 - \sigma^4}{4}$$

Each of the $\binom{n}{2}$ pairs shares both indices with itself and exactly one
index with $2(n-2)$ other pairs, so

$$\operatorname{Var}(S^2) = \frac{\zeta_2 + 2(n-2)\zeta_1}{\binom{n}{2}} = \frac{\mu_4}{n} - \frac{(n-3)\,\sigma^4}{n(n-1)} = \sigma^4\left(\frac{2}{n-1} + \frac{\kappa}{n}\right)$$

where $\kappa = \mu_4/\sigma^4 - 3$ is the excess kurtosis. For a normal
population $\kappa = 0$, and the formula gives $2\sigma^4/(n-1)$, the variance
of $\sigma^2\chi^2_{n-1}/(n-1)$ that
[Sampling distributions](/book/11-sampling-distributions) derives.

The numbers are sobering. With $n = 12$ from a normal population, the standard
deviation of $S^2$ is $\sqrt{2/11} \approx 43\%$ of $\sigma^2$. From a $t$
distribution with 5 degrees of freedom, which has $\kappa = 6$, it is
$\sqrt{2/11 + 6/12} \approx 83\%$. The kurtosis term does not shrink faster
than $1/n$, so heavy tails cost a constant factor at every sample size. This is
why intervals for a variance built on normal theory, in
[Confidence intervals](/book/16-confidence-intervals), fail badly on
heavy-tailed data even when $n$ is large.

**When independence fails.** The same algebra without independence gives
$\mathbb{E}[\sum_i (X_i - \bar X)^2] = n\sigma^2 - n\operatorname{Var}(\bar X)$,
so

$$\mathbb{E}[S^2] = \frac{n}{n-1}\big(\sigma^2 - \operatorname{Var}(\bar X)\big)$$

If every pair of observations has correlation $\rho$, then $\operatorname{Var}
(\bar X) = \sigma^2[1 + (n-1)\rho]/n$, and the formula collapses to
$\mathbb{E}[S^2] = \sigma^2(1 - \rho)$. Positively correlated data, such as
repeated measurements on one pupil, makes $S^2$ underestimate the spread, while
also making $\sigma^2/n$ underestimate the variance of the mean. Both errors
point the same way, towards false confidence.

## The right centre depends on the scale

Every summary so far treats the data as points on a line, where the natural
operation is adding. Some quantities combine by multiplying, and for them the
arithmetic mean answers the wrong question.

An investment gains 50% one year and loses 50% the next. The arithmetic mean of
the two returns is 0%, which suggests you broke even. The growth factors are 1.5
and 0.5, and their product is 0.75, so you lost a quarter of your money. The
constant yearly factor that produces the same result is the geometric mean,
$\sqrt{1.5 \times 0.5} \approx 0.866$, a loss of about 13.4% a year. In
general the geometric mean of positive numbers is $\exp\big(n^{-1}\sum_i \log
x_i\big)$: take logarithms, average on the scale where the quantity adds, and
transform back. By Jensen's inequality it never exceeds the arithmetic mean,
with equality only when all values are equal.

The same move exposes a structural difference between the mean and the median.
For any strictly increasing function $g$, sorting is unchanged by $g$, so the
median of $g(x_1),\dots,g(x_n)$ is $g$ of the median, exactly for odd $n$. The
mean has no such property, since $\overline{g(x)} \ne g(\bar x)$ unless $g$ is
linear. A median income in rupees converts to a median of log income by taking
the logarithm, and a mean does not. For right-skewed positive data such as
incomes, reaction times, and file sizes, analysts often summarise on the log
scale, where the data is closer to symmetric and the mean and median nearly
agree.

## Why software reports different quartiles

The core tier computed quartiles as medians of the lower and upper halves.
Statistical software rarely does that, and packages disagree with each other.
Hyndman and Fan catalogued nine definitions in use. Most take a position $h$ in
the sorted data and interpolate linearly between $x_{(\lfloor h \rfloor)}$ and
$x_{(\lfloor h \rfloor + 1)}$. They differ in the formula for $h$:

- Type 7, the default in NumPy and R and the rule behind Excel's
  `QUARTILE.INC`, uses $h = (n-1)p + 1$.
- Type 6, the rule behind Excel's `QUARTILE.EXC`, uses $h = (n+1)p$.
- Type 8, which Hyndman and Fan recommend because it is approximately
  median-unbiased whatever the distribution, uses $h = (n + 1/3)p + 1/3$.

For the reading-challenge data, every rule gives $Q_1 = 10$, because the 3rd
and 4th sorted values are both 10. They disagree on $Q_3$, as the following
table shows:

| Rule | $Q_3$ | IQR | Upper fence |
|---|---|---|---|
| Halves, as in the core tier | 16.5 | 6.5 | 26.25 |
| Type 7, $h = 9.25$ | 16.25 | 6.25 | 25.625 |
| Type 6, $h = 9.75$ | 16.75 | 6.75 | 26.875 |
| Type 8, $h = 9.5833$ | 16.583 | 6.583 | 26.458 |

Here the 97 is an outlier under every rule. Had the top reader read 26 pages
instead, the quartiles would not change, and type 7 would flag the value while
type 6 would not. For continuous data the differences shrink like $1/n$, so they matter only
for small samples, which is exactly where people compute quartiles by hand and
then check them in software. When a result depends on a fence, report which
rule you used.

## Mean against median, by simulation

The mean and the median both estimate the centre of a symmetric population.
Which is more precise depends on the tails. The following script draws 20,000
samples of size 51 from four symmetric populations and compares the variance of
the two estimators:

```python
import numpy as np

rng = np.random.default_rng(7)
n, reps = 51, 20_000
populations = {
    "normal": lambda size: rng.normal(size=size),
    "laplace": lambda size: rng.laplace(size=size),
    "t, 3 df": lambda size: rng.standard_t(3, size=size),
    "5% contaminated": lambda size: np.where(rng.random(size) < 0.05,
                                             rng.normal(0, 10, size), rng.normal(size=size)),
}
for name, draw in populations.items():
    x = draw((reps, n))
    v_mean = np.var(x.mean(axis=1))
    v_median = np.var(np.median(x, axis=1))
    print(f"{name:16s} mean {v_mean:.4f}  median {v_median:.4f}  ratio {v_mean / v_median:.2f}")
```

The contaminated population draws from $N(0, 10^2)$ with probability 0.05 and
from $N(0, 1)$ otherwise. The output is close to the following table, where the
last column gives the large-sample value of the ratio
$\operatorname{Var}(\bar X)/\operatorname{Var}(\text{median}) = 4f(0)^2\sigma^2$
that the postgraduate tier derives:

| Population | Var of mean | Var of median | Ratio at $n = 51$ | Ratio as $n \to \infty$ |
|---|---|---|---|---|
| Normal | 0.0198 | 0.0309 | 0.64 | $2/\pi \approx 0.64$ |
| Laplace | 0.0393 | 0.0244 | 1.61 | 2 |
| $t$, 3 df | 0.0609 | 0.0371 | 1.64 | 1.62 |
| 5% contaminated | 0.1179 | 0.0335 | 3.52 | 3.45 |

For normal data the median wastes about a third of the sample: the mean from
64 observations matches the median from 100. With heavier tails the median wins,
and the contaminated case, which looks normal in a histogram, is enough to make
the mean three and a half times worse. The Laplace ratio converges slowly,
because the Laplace density has a sharp peak at the median. The trade-off in this
table is the one [What makes an estimator good](/book/13-what-makes-an-estimator-good)
formalises as relative efficiency, and it is why robust estimators exist at all.

## Further reading

- [MIT OCW 18.05](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/).
  The readings on expectation, variance, and descriptive statistics cover the
  first-course background for every derivation here.
- [Hyndman and Fan, "Sample quantiles in statistical packages"](https://robjhyndman.com/publications/quantiles/)
  (1996). The paper that catalogued the nine quantile definitions and set out
  the properties each one has.
- [NumPy's `percentile` reference](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html).
  The `method` argument implements the Hyndman-Fan types by name, so you can
  reproduce the quartile table in a few lines.
- [CMU 36-705, Intermediate Statistics](https://www.stat.cmu.edu/~larry/=stat705/).
  A graduate course that opens with concentration of measure, the exponential
  sharpenings of Markov and Chebyshev that the research tier uses for
  median-of-means.
- [OpenIntro Statistics, chapter 2](https://github.com/OpenIntroStat/openintro-statistics).
  Box plots, robust statistics, and transformations of skewed data, with
  worked datasets.
