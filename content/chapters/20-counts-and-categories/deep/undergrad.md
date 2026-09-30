---
tier: undergrad
minutes: 25
sources:
  - title: "Penn State STAT 504 Analysis of Discrete Data, lesson 2: binomial and multinomial inference"
    url: "https://online.stat.psu.edu/stat504/Lesson02.html"
  - title: "Penn State STAT 504 Analysis of Discrete Data, lesson 3: two-way tables, independence and association"
    url: "https://online.stat.psu.edu/stat504/Lesson03.html"
  - title: "Penn State STAT 504 Analysis of Discrete Data, lesson 4: tests for ordinal data and small samples"
    url: "https://online.stat.psu.edu/stat504/Lesson04.html"
  - title: "Cambridge Part IB Statistics lecture notes (Weber), chapters 8 and 9"
    url: "http://www.statslab.cam.ac.uk/~rrw1/stats/Sa4.pdf"
  - title: "Wasserman, All of Statistics, chapter 10 (the chi-square and likelihood ratio tests for multinomial data)"
    url: "https://www.stat.cmu.edu/~larry/all-of-statistics/"
---

## The multinomial likelihood, maximised

The core tier used Pearson's statistic and mentioned the likelihood ratio
statistic $G^2$ only as something the postgraduate tier would introduce. Both
come from the multinomial likelihood, and deriving $G^2$ here takes half a
page. It also explains the expected-count formula $R_iC_j/n$ and the
degrees of freedom $(r-1)(c-1)$, which the core stated without derivation.

**Goodness of fit.** With counts $O_1,\dots,O_k$ from $n$ trials, the
log-likelihood is $\ell(p) = \sum_i O_i\log p_i$ plus a constant, maximised
subject to $\sum_i p_i = 1$. A Lagrange multiplier $\lambda$ gives
$O_i/p_i = \lambda$ for every $i$, so $p_i = O_i/\lambda$. Summing over $i$
forces $\lambda = n$, and $\hat p_i = O_i/n$: each probability is estimated by
its observed proportion. The generalised likelihood ratio statistic for
$H_0: p = p_0$ is then

$$-2\log\lambda = 2\sum_{i=1}^k O_i\log\frac{\hat p_i}{p_{0i}} = 2\sum_{i=1}^k O_i\log\frac{O_i}{E_i} = G^2$$

with $E_i = np_{0i}$. A cell with $O_i = 0$ contributes zero, the limit of
$x\log x$ as $x \to 0$. By Wilks' theorem from
[Optimal tests](/book/19-optimal-tests), $G^2$ is approximately
$\chi^2_{k-1}$, since the full model has $k-1$ free probabilities and the null
has none.

**Independence.** In an $r \times c$ table with cell probabilities $p_{ij}$,
independence says $p_{ij} = a_ib_j$ with $\sum_i a_i = \sum_j b_j = 1$. Then

$$\ell = \sum_{i,j} O_{ij}\bigl(\log a_i + \log b_j\bigr) = \sum_i R_i\log a_i + \sum_j C_j\log b_j$$

The two sums separate, and each is a goodness-of-fit likelihood of its own.
So $\hat a_i = R_i/n$ and $\hat b_j = C_j/n$, and the fitted count is
$n\hat a_i\hat b_j = R_iC_j/n$. That is the core's formula, derived as a maximum
likelihood estimate. The degrees of freedom are the free parameters in the
full model minus those in the null:

$$(rc - 1) - \bigl[(r - 1) + (c - 1)\bigr] = rc - r - c + 1 = (r-1)(c-1)$$

For the core's stream and gender table, $G^2 = 11.32$, against $X^2 = 11.14$.
Both are referred to $\chi^2_2$ and give $p$-values of 0.0035 and 0.0038.
A second-order Taylor expansion of $O\log(O/E)$ about $O = E$ shows why they
are close: the linear terms cancel and the quadratic term is
$(O-E)^2/(2E)$, so $G^2 \approx X^2$ whenever every $O_i$ is near $E_i$.

## Pearson's limit, every step filled in

The core tier's derivation used three facts without proving them: the
covariance of two counts, the step from a projection covariance to a
chi-square law, and the passage from the limit of $Y$ to the limit of
$\lVert Y\rVert^2$. Here are all three, preceded by the case $k = 2$, where
nothing is needed beyond the ordinary central limit theorem.

**Two categories.** With $O_2 = n - O_1$ and $p_2 = 1 - p_1$,
$O_2 - np_2 = -(O_1 - np_1)$, so

$$X^2 = (O_1 - np_1)^2\left[\frac{1}{np_1} + \frac{1}{n(1-p_1)}\right] = \frac{(O_1-np_1)^2}{np_1(1-p_1)}$$

That is the square of the binomial $Z$ score, and the central limit theorem
gives $X^2 \xrightarrow{d} \chi^2_1$ directly. Pearson's statistic with two
categories is the square of the familiar one-proportion test.

**The covariance.** Write $O_i = \sum_{t=1}^n J_{ti}$, where $J_{ti} = 1$ if
trial $t$ lands in category $i$. For $i \ne j$, the indicators $J_{ti}$ and
$J_{tj}$ for the same trial cannot both be 1, so
$\mathbb E[J_{ti}J_{tj}] = 0$ and
$\operatorname{Cov}(J_{ti}, J_{tj}) = -p_ip_j$. Indicators from different
trials are independent. Adding over $t$ gives
$\operatorname{Cov}(O_i, O_j) = -np_ip_j$. After standardising,
$Y_i = (O_i - np_i)/\sqrt{np_i}$ has
$\operatorname{Var}(Y_i) = 1 - p_i$ and
$\operatorname{Cov}(Y_i,Y_j) = -\sqrt{p_ip_j}$, which are the entries of
$M = I - \sqrt p\sqrt p^\top$.

**The lemma.** If $Y \sim N(0, M)$ and $M$ is symmetric with $M^2 = M$ and
rank $m$, then $\lVert Y\rVert^2 \sim \chi^2_m$.

*Proof.* A symmetric matrix has an orthogonal eigendecomposition
$M = Q\Lambda Q^\top$. From $M^2 = M$, every eigenvalue satisfies
$\lambda^2 = \lambda$, so it is 0 or 1, and exactly $m$ of them are 1. Put
$W = Q^\top Y$. Then $W \sim N(0, \Lambda)$: $m$ coordinates are independent
standard normals and the rest are identically zero. Since $Q$ is orthogonal,
$\lVert Y\rVert^2 = \lVert W\rVert^2$, a sum of $m$ squared independent
standard normals, which is $\chi^2_m$.

**The last step.** The map $y \mapsto \lVert y\rVert^2$ is continuous, and the
continuous mapping theorem from [Large samples](/book/12-large-samples) carries
convergence in distribution through continuous maps. So
$Y \xrightarrow{d} N(0,M)$ gives $X^2 = \lVert Y\rVert^2 \xrightarrow{d} \chi^2_{k-1}$.

## Fisher's exact test, by hand

The core tier named Fisher's exact test without computing one. A pilot study
gives a treatment to 5 patients and a placebo to 6, with the following
results.

| | Recovered | Not recovered | Row total |
|---|---|---|---|
| Treatment | 4 | 1 | 5 |
| Placebo | 1 | 5 | 6 |
| Column total | 5 | 6 | 11 |

Under the null hypothesis that treatment makes no difference, each patient
would have recovered or not whichever group they were in. The 5 recoveries
are then fixed, and randomisation decides only which patients land in the
treatment group. The number of recoveries in the treatment group, $A$, is the
number of recovered patients in a random 5 of the 11, which is hypergeometric:

$$P(A = a) = \frac{\binom{5}{a}\binom{6}{5-a}}{\binom{11}{5}}, \qquad \binom{11}{5} = 462$$

The six possible values give numerators 6, 75, 200, 150, 30, and 1 for
$a = 0,\dots,5$, which sum to 462. The observed $a = 4$ has probability
$30/462$.

- The one-sided $p$-value, for the alternative that the treatment helps, is
  $P(A \ge 4) = (30 + 1)/462 = 0.067$.
- The usual two-sided $p$-value adds every table no more probable than the one
  observed, $a \in \{0, 4, 5\}$: $(6 + 30 + 1)/462 = 0.080$.

Neither reaches 0.05. Pearson's statistic for the same table is $X^2 = 4.41$,
with a $\chi^2_1$ $p$-value of 0.036. All four expected counts lie between
2.27 and 3.27, well below 5, and the approximation claims evidence that the
exact calculation does not support. Yates' continuity correction, which
subtracts 0.5 from each $|O - E|$ before squaring, gives 2.23 and a $p$-value
of 0.136. That errs the other way, as the correction usually does.

## Goodness of fit with an estimated rate, in full

The core tier described a Poisson fit with an estimated rate in one
paragraph. Here is one carried through, including a result the test gets
wrong.

A plant records machine breakdowns on each of 200 days. The following table
gives the number of days with each count. No day had more than 5.

| Breakdowns | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Days | 58 | 62 | 42 | 22 | 10 | 6 |

The sample mean is $\hat\lambda = 282/200 = 1.41$. The Poisson expected counts
$200\,e^{-1.41}1.41^x/x!$ for $x = 0,\dots,4$ are 48.83, 68.85, 48.54, 22.81,
and 8.04, and the expected count for "5 or more" is 2.93, the remainder of the
200. That last cell is below 5, so merge 4 and 5 into "4 or more", with observed count 16 and
expected count 10.97. The following table shows the result over the five
remaining cells.

| Cell | 0 | 1 | 2 | 3 | 4 or more |
|---|---|---|---|---|---|
| $O$ | 58 | 62 | 42 | 22 | 16 |
| $E$ | 48.83 | 68.85 | 48.54 | 22.81 | 10.97 |
| Pearson residual | 1.31 | $-0.83$ | $-0.94$ | $-0.17$ | 1.52 |

The statistic is $X^2 = 5.62$. With 5 cells and one estimated parameter,
$df = 5 - 1 - 1 = 3$, and the $p$-value is 0.13. The Poisson model is not
rejected.

The residuals tell a different story. There are too many days with no
breakdowns and too many with four or more, with too few in between. That is
the signature of overdispersion: variance larger than the mean. The sample
variance is 1.71 against a mean of 1.41. A test aimed at that alternative,
the dispersion index $\sum_d (x_d - \bar x)^2/\bar x$ over the 200 days,
referred to $\chi^2_{199}$, gives 241.4 and a $p$-value of 0.021. The
goodness-of-fit test spreads its power over every way the counts could
disagree with Poisson. The dispersion test concentrates it on one, which is
the lesson of the previous chapter in another setting.

One more subtlety: $\hat\lambda = \bar x$ was computed from the ungrouped
counts, not by maximum likelihood on the five grouped cells. The postgraduate
tier shows that the true reference distribution then lies between
$\chi^2_3$ and $\chi^2_4$, so the correct $p$-value lies between 0.13 and
0.23. The conclusion is the same either way.

## Two sampling designs, one likelihood

The core tier said independence and homogeneity share their arithmetic and
differ in design. The reason they share it is a factorisation of the
likelihood.

Under the independence design, the whole table is one multinomial with $n$
fixed. Split each cell probability as $p_{ij} = a_i \cdot (p_{ij}/a_i)$, the row
probability times the conditional probability of column $j$ given row $i$.
The multinomial likelihood splits the same way:

$$P(\text{table}) = P(R_1,\dots,R_r) \times \prod_{i=1}^r P(O_{i1},\dots,O_{ic} \mid R_i)$$

The first factor is a multinomial in the row totals with parameters $a_i$.
The second is a product of $r$ independent multinomials, one per row, which
is exactly the homogeneity design's likelihood. Under the null, every row has
the same conditional probabilities $b_j$. The first factor involves only the
$a_i$, which are free under both hypotheses, so it takes the same maximised
value in the numerator and denominator of $\lambda$ and cancels. What remains
is the homogeneity likelihood ratio. The two designs therefore give the same
$G^2$, the same fitted counts, and the same $X^2$. A third design, in which
every cell count is an independent Poisson with nothing fixed, gives the same
answer again, which the postgraduate tier uses to turn the whole subject into
Poisson regression.

The factorisation needs independent units, and paired data break it. A
clinic records whether each of 100 patients has a symptom before and after
treatment. The following table cross-classifies the same patients.

| | After: yes | After: no |
|---|---|---|
| Before: yes | 40 | 15 |
| Before: no | 5 | 40 |

A tempting analysis treats "before" and "after" as two samples of 100, with
55 and 45 symptomatic, and runs a $2 \times 2$ chi-square test on
$\begin{bmatrix} 55 & 45 \\ 45 & 55\end{bmatrix}$. That gives $X^2 = 2.0$ and
$p = 0.157$. It is wrong, because each patient appears in both samples. The
80 patients on the diagonal carry no information about change. McNemar's
test uses only the 20 who changed. Under the null of no treatment effect, each
of them is equally likely to have changed in either direction, so the 15 who
improved is $\text{Bin}(20, 1/2)$. The statistic
$(15 - 5)^2/(15 + 5) = 5.0$ on one degree of freedom gives $p = 0.025$, and the
exact binomial $p$-value is $2P(\text{Bin}(20, 1/2) \le 5) = 0.041$. Pairing
removes the variation between patients, which is why the correct test is
also the more powerful one here.

## When is the approximation good enough?

The rule that every expected count should be at least 5 is a rule of thumb. A
simulation shows where it is too strict and where it is too lax. The code
draws tables under two null distributions, a graded one and a skewed one, with $k = 5$ categories and records
how often $X^2$ and $G^2$ exceed the $\chi^2_4$ cutoff of 9.49.

```python
import numpy as np
from scipy.stats import chi2

rng = np.random.default_rng(1)
nulls = {"graded": [0.40, 0.30, 0.15, 0.10, 0.05], "skewed": [0.60, 0.30, 0.07, 0.02, 0.01]}
crit = chi2.ppf(0.95, 4)                            # k = 5 categories, df = 4
for name, p in nulls.items():
    p = np.array(p)
    for n in [10, 20, 50, 200]:
        O = rng.multinomial(n, p, size=200_000)     # tables drawn under H0
        E = n * p
        X2 = ((O - E)**2 / E).sum(axis=1)
        logs = np.log(np.where(O > 0, O, 1) / E)    # a zero cell contributes 0 to G2
        G2 = 2 * (O * logs).sum(axis=1)
        print(name, n, E.min(), (X2 > crit).mean().round(3), (G2 > crit).mean().round(3))
```

The estimated sizes, at a nominal 0.05, are shown in the following table.

| Null | $n$ | Smallest $E$ | Size of $X^2$ | Size of $G^2$ |
|---|---|---|---|---|
| Graded | 10 | 0.5 | 0.050 | 0.047 |
| Graded | 20 | 1.0 | 0.053 | 0.061 |
| Graded | 50 | 2.5 | 0.049 | 0.059 |
| Graded | 200 | 10 | 0.049 | 0.051 |
| Skewed | 10 | 0.1 | 0.094 | 0.028 |
| Skewed | 20 | 0.2 | 0.063 | 0.030 |
| Skewed | 50 | 0.5 | 0.060 | 0.049 |
| Skewed | 200 | 2.0 | 0.052 | 0.059 |

Pearson's $X^2$ holds its size well under the graded null even when the
smallest expected count is 0.5, far below the rule. Under the skewed null, a
single cell with a tiny expected count inflates its size to almost twice the
nominal level. A rare cell that happens to receive one observation adds
$(1-E)^2/E$, which is about $1/E$, to the statistic. $G^2$ is the less
reliable of the two at moderate $n$, and it errs in both directions. What
matters is not only the smallest expected count but how the expected counts
are spread.

These results connect to later chapters. Scanning the Pearson residuals of a
large table for values beyond 2 is running many tests at once, which
[Many tests at once](/book/21-many-tests-at-once) treats properly. The
permutation version of Fisher's argument, which shuffles labels and recomputes
the statistic, is the subject of
[Resampling and rank methods](/book/24-resampling-and-rank-methods). And the
Poisson design above is where
[Generalised linear models](/book/23-generalised-linear-models) begins.

## Further reading

- [Penn State STAT 504, lesson 2](https://online.stat.psu.edu/stat504/Lesson02.html)
  derives the multinomial maximum likelihood estimates and both goodness-of-fit
  statistics, with worked examples.
- [Penn State STAT 504, lesson 3](https://online.stat.psu.edu/stat504/Lesson03.html)
  covers two-way tables under each sampling design, with residual analysis.
- [Penn State STAT 504, lesson 4](https://online.stat.psu.edu/stat504/Lesson04.html)
  treats Fisher's exact test and tests for small samples and ordinal
  categories.
- [Weber's Cambridge Part IB Statistics notes](http://www.statslab.cam.ac.uk/~rrw1/stats/Sa4.pdf),
  chapters 8 and 9, derive goodness of fit and the tests of homogeneity and
  independence as generalised likelihood ratio tests.
- Wasserman, [All of Statistics](https://www.stat.cmu.edu/~larry/all-of-statistics/),
  chapter 10, gives the multinomial likelihood ratio and Pearson tests in two
  pages, in the notation of the previous chapter.
