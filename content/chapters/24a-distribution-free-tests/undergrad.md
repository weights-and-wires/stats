---
tier: undergrad
minutes: 24
sources:
  - "Wackerly ch. 15"
  - "Gibbons & Chakraborti, Nonparametric Statistical Inference, ch. 4-13"
  - "Hollander, Wolfe & Chicken, Nonparametric Statistical Methods, ch. 3-8"
questions:
  - q: "Eight of ten paired differences are positive. Why does the sign test give a two-sided p-value of about 0.109 while the signed-rank test on the same data gives about 0.014?"
    a: "The sign test uses only the signs, so it sees eight successes in ten Binomial(10, 1/2) trials, and $P(X \\ge 8) = 56/1024$, doubled to 0.109. The signed-rank test also uses the order of the absolute differences. In the clinic data the two negative differences have the smallest absolute values, ranks 1 and 3, so $W^- = 4$, and only 7 of the 1024 equally likely sign patterns give $W^- \\le 4$. Using the magnitudes through their ranks makes the evidence much sharper, at the price of assuming the differences are symmetric about zero under the null."
  - q: "State the mean and variance of the signed-rank statistic $W^+$ under the null hypothesis, and say where they come from."
    a: "Under the null hypothesis each rank $i$ carries a positive sign with probability 1/2, independently, so $W^+ = \\sum_{i=1}^n i\\,I_i$ with $I_i$ independent Bernoulli(1/2). Then $\\mathbb{E}[W^+] = \\tfrac12\\sum i = n(n+1)/4$ and $\\operatorname{Var}(W^+) = \\tfrac14\\sum i^2 = n(n+1)(2n+1)/24$. For $n = 10$ these are 27.5 and 96.25."
  - q: "You estimate the mean and standard deviation from a sample and then run a one-sample Kolmogorov-Smirnov test for normality with those estimates. Is the standard KS table valid?"
    a: "No. The KS statistic is distribution-free only when the null distribution $F_0$ is fully specified in advance. Fitting the parameters to the same data pulls $F_0$ towards $\\hat F_n$, so $D_n$ comes out smaller than the table assumes and the test rejects too rarely: its true level is below the nominal one. The Lilliefors test supplies corrected critical values for the normal case."
  - q: "The asymptotic relative efficiency of the Wilcoxon test to the $t$ test is $3/\\pi \\approx 0.955$ for normal data. What does this number mean in sample sizes, and why is it reassuring?"
    a: "For large samples the Wilcoxon test needs about $1/0.955 \\approx 1.047$ times as many observations as the $t$ test to reach the same power against the same small shift, so about 105 observations where the $t$ test needs 100. That is a small price when the data really are normal. For other symmetric shapes the efficiency never falls below 0.864 and can exceed 1, reaching 1.5 for the Laplace distribution, so the Wilcoxon test is rarely much worse and often better."
  - q: "Why does Kendall's tau need a correction for ties, and what does $\\tau_b$ change?"
    a: "Kendall's tau counts concordant pairs $C$ and discordant pairs $D$ and divides $C - D$ by $\\binom{n}{2}$. A pair tied on either variable is neither concordant nor discordant, so with ties $\\tau$ can't reach $\\pm 1$ even for a perfectly monotone relationship. $\\tau_b$ divides instead by the geometric mean of the numbers of pairs untied on each variable, which restores the range $[-1, 1]$; the null variance used for the test also changes."
---

The previous chapter showed that ranking two samples gives a test whose null
distribution is the same for every continuous population. This tier extends
the idea to one sample, to paired data, to several groups and blocks, to
randomness in a sequence, to goodness of fit, and to association. For each
test you get the statistic, its exact null distribution for small samples,
and the normal approximation that replaces it for large ones. The tier
closes with the number that says what ranking costs you.

## What you already know

- If $X \sim \operatorname{Binomial}(n, 1/2)$, then $P(X \ge k) = 2^{-n}\sum_{j \ge k}\binom{n}{j}$.
- Under the null hypothesis of a continuous common distribution, every ordering of the pooled sample is equally likely.
- The Wilcoxon rank-sum and signed-rank statistics, defined in [Resampling and rank methods](/book/24-resampling-and-rank-methods).
- The empirical distribution function $\hat F_n(x)$ is the fraction of the sample at or below $x$.
- A sum of many independent bounded terms is approximately normal.

## The sign test

The sign test asks about the median $m$ of a continuous distribution. To test
$H_0: m = m_0$, count $S$, the number of observations above $m_0$, after
dropping any equal to $m_0$. Under $H_0$ each observation falls above $m_0$
with probability $1/2$, independently, so

$$S \sim \operatorname{Binomial}(n, 1/2) \quad \text{under } H_0,$$

where $n$ is the number of observations left. The p-value is a binomial tail,
exact for every $n$ and every continuous $F$. For large $n$, use
$Z = (S - n/2)/\sqrt{n/4}$, after moving $S$ half a unit towards $n/2$ as a
continuity correction.

Paired data reduce to one sample. With pairs $(X_i, Y_i)$, test whether the
differences $D_i = X_i - Y_i$ have median zero. The sign test needs nothing
about the shape of the $D_i$, not even symmetry.

## The Wilcoxon signed-rank test

The signed-rank test adds the order of the magnitudes. Rank $|D_1|,\dots,|D_n|$
from 1 to $n$ and let $W^+$ be the sum of the ranks of the positive
differences. Under $H_0$ that the $D_i$ are symmetric about zero, each rank
is equally likely to carry either sign, independently of the others. So
$W^+ = \sum_{i=1}^n i\,I_i$ with $I_i \sim \operatorname{Bernoulli}(1/2)$, and

$$\mathbb{E}[W^+] = \frac{n(n+1)}{4}, \qquad \operatorname{Var}(W^+) = \frac{n(n+1)(2n+1)}{24}.$$

The exact null distribution comes from counting. Each of the $2^n$ sign
patterns has probability $2^{-n}$, so $P(W^+ = w)$ is the number of subsets
of $\{1,\dots,n\}$ summing to $w$, divided by $2^n$. For $n = 10$, the
subsets with sum at most 4 are $\varnothing$, $\{1\}$, $\{2\}$, $\{3\}$,
$\{1,2\}$, $\{4\}$, and $\{1,3\}$, so $P(W^+ \le 4) = 7/1024$. Tables list
these counts for $n$ up to about 30. Beyond that, standardise $W^+$ with
its mean and variance.

## Two samples and the median test

For independent samples of sizes $n_1$ and $n_2$, the Mann-Whitney statistic
$U$ counts pairs $(X_i, Y_j)$ with $X_i > Y_j$. It is the rank-sum statistic
shifted: $U = W - n_1(n_1+1)/2$, where $W$ is the sum of the $X$ ranks in
the pooled sample. Under $H_0$ of one common continuous distribution,

$$\mathbb{E}[U] = \frac{n_1 n_2}{2}, \qquad \operatorname{Var}(U) = \frac{n_1 n_2 (n_1 + n_2 + 1)}{12}.$$

The exact distribution counts which of the $\binom{n_1+n_2}{n_1}$ equally
likely rank sets give each value of $U$.

The median test is cruder. Find the pooled median, count how many of each
sample lie above it, and test the resulting $2 \times 2$ table with Fisher's
exact test or a chi-squared test. It is the two-sample analogue of the sign
test, and it extends directly to $k$ samples with a $2 \times k$ table.

## Several groups and blocks

The Kruskal-Wallis test is the rank version of one-way analysis of
variance. Rank all $n$ observations from $k$ groups together, let $R_j$ be
the rank sum of group $j$ with $n_j$ members, and compute

$$H = \frac{12}{n(n+1)}\sum_{j=1}^k \frac{R_j^2}{n_j} - 3(n+1).$$

Under $H_0$ of identical continuous distributions, $H$ is approximately
$\chi^2_{k-1}$. With $k = 2$, $H$ equals the square of the standardised
rank-sum statistic.

The Friedman test handles $b$ blocks, each receiving all $k$ treatments,
which is the setting of a randomised block design. Rank the $k$ values
within each block, sum the ranks for each treatment to get $R_j$, and compute

$$\chi^2_r = \frac{12}{bk(k+1)}\sum_{j=1}^k R_j^2 - 3b(k+1),$$

which is approximately $\chi^2_{k-1}$ under $H_0$. Ranking within blocks
removes the block effect, the way blocking does in analysis of variance.

## The runs test for randomness

A run is a maximal stretch of identical symbols, so `AABBBA` has three runs.
Given $n_1$ symbols of one kind and $n_2$ of the other, too few runs suggests
clustering and too many suggests alternation. Under the null hypothesis that
every arrangement is equally likely, the number of runs $R$ satisfies

$$\mathbb{E}[R] = \frac{2n_1 n_2}{n} + 1, \qquad \operatorname{Var}(R) = \frac{2n_1n_2(2n_1n_2 - n)}{n^2(n-1)},$$

with $n = n_1 + n_2$. For small samples, count arrangements: with
$n_1 = n_2 = 5$, only 2 of the $\binom{10}{5} = 252$ arrangements have two
runs and 8 have three. For numeric data, code each value as above or below
the sample median and count runs.

## The Kolmogorov-Smirnov tests

To test whether a sample comes from a fully specified continuous
distribution $F_0$, measure the largest gap between the empirical
distribution function and $F_0$:

$$D_n = \sup_x \bigl|\hat F_n(x) - F_0(x)\bigr|.$$

The supremum is attained at a data point, so with ordered values
$x_{(1)} \le \dots \le x_{(n)}$ you compute
$\max_i \max\{i/n - F_0(x_{(i)}),\ F_0(x_{(i)}) - (i-1)/n\}$. Under $H_0$
the variables $F_0(X_i)$ are uniform, so the null distribution of $D_n$ is
the same for every continuous $F_0$. For large $n$, reject at the 5% level
when $D_n > 1.36/\sqrt{n}$.

The two-sample version compares two empirical distribution functions,
$D = \sup_x |\hat F_m(x) - \hat G_n(x)|$, and rejects at 5% for large samples
when $D > 1.36\sqrt{(m+n)/(mn)}$. Both versions detect any difference in
distribution, not only a shift.

## Rank correlation

Spearman's rho is the Pearson correlation of the ranks. Without ties,
with $d_i$ the difference between the two ranks of unit $i$,

$$r_s = 1 - \frac{6\sum d_i^2}{n(n^2 - 1)}.$$

Under independence, $\operatorname{Var}(r_s) = 1/(n-1)$, so
$Z = r_s\sqrt{n-1}$ is approximately standard normal. Kendall's tau counts
concordant pairs $C$, where both variables order the pair the same way,
and discordant pairs $D$, and sets $\tau = (C - D)/\binom{n}{2}$. Under
independence $\operatorname{Var}(\tau) = 2(2n+5)/[9n(n-1)]$.

Ties need care. Give tied values the average of their ranks and compute
$r_s$ as the Pearson correlation of those ranks, since the $\sum d_i^2$
formula is then no longer exact. For Kendall, use
$\tau_b = (C - D)/\sqrt{(n_0 - T_x)(n_0 - T_y)}$, with $n_0 = \binom{n}{2}$
and $T_x$, $T_y$ the numbers of pairs tied on each variable.

## What ranking costs

The asymptotic relative efficiency of test $A$ to test $B$ is the limiting
ratio $n_B/n_A$ of the sample sizes the two need for the same power against
the same small alternative. A value below 1 means $A$ needs more data. The
following table gives the standard values when the data are normal, and the
range over other shapes:

| Comparison | Under normality | Over other shapes |
|---|---|---|
| Sign test against $t$ | $2/\pi \approx 0.637$ | 1/3 for the uniform, 2 for the Laplace |
| Signed-rank or rank-sum against $t$ | $3/\pi \approx 0.955$ | at least 0.864, unbounded above |
| Kruskal-Wallis against $F$ | $3/\pi \approx 0.955$ | at least 0.864 |
| Spearman or Kendall against Pearson | $9/\pi^2 \approx 0.912$ | can exceed 1 for heavy tails |

The Wilcoxon tests lose under 5% on normal data and can win heavily on
heavy-tailed data. The sign test pays more under normality, about 57% more
observations, for needing no symmetry at all.

## Assumptions and when they fail

- **Continuity.** Exact null distributions assume no ties. With ties, use
  average ranks and a tie-corrected variance, or a permutation
  distribution of the tied ranks; tables computed without ties become
  approximate. If $t$ runs over the sizes of the tied groups, subtract
  $\sum(t^3 - t)/48$ from $\operatorname{Var}(W^+)$, and divide $H$ by
  $1 - \sum(t^3 - t)/(n^3 - n)$.
- **Symmetry, for the signed-rank test.** If the differences are skewed,
  the signed-rank test can reject even when their median is zero. The sign
  test needs no symmetry.
- **Identical shapes, for a location reading.** The rank-sum and
  Kruskal-Wallis tests detect $P(X > Y) \ne 1/2$. They test medians only if
  the groups differ by a shift; with unequal spreads they can reject when
  medians agree.
- **A fully specified $F_0$, for Kolmogorov-Smirnov.** Estimating parameters
  from the same data makes the standard table conservative. Use the
  Lilliefors correction for normality.
- **Independence.** Every test here assumes independent observations, or
  independent blocks. The runs test is the tool for checking that.

## A worked example

The ten blood-pressure drops from the opening, in mmHg, are as follows:

$$8,\ 5,\ -2,\ 11,\ 6,\ -4,\ 9,\ 3,\ 14,\ 7.$$

**Sign test.** Eight of ten are positive. $P(S \ge 8) = (45 + 10 + 1)/1024
= 56/1024 = 0.0547$, so the two-sided p-value is $0.109$. The sign test
doesn't reject at 5%.

**Signed-rank test.** The absolute values in order are 2, 3, 4, 5, 6, 7, 8,
9, 11, 14, and the negatives hold ranks 1 and 3. So $W^- = 4$ and
$W^+ = 55 - 4 = 51$. From the count in the signed-rank section,
$P(W^- \le 4) = 7/1024$, and the exact two-sided p-value is
$14/1024 = 0.0137$. The normal approximation, with mean 27.5, variance
96.25, and a continuity correction, gives $z = (50.5 - 27.5)/9.81 = 2.34$
and $p = 0.019$.

**Comparison.** A one-sample $t$ test gives $t_9 = 3.25$ and $p = 0.0099$.
The signed-rank test lands close to the $t$ test, and the sign test loses
the evidence carried by the small size of the two negative drops. The
following code reproduces the three p-values:

```python
import numpy as np
from scipy import stats

d = np.array([8, 5, -2, 11, 6, -4, 9, 3, 14, 7])
print(stats.binomtest((d > 0).sum(), len(d), 0.5).pvalue)  # 0.109
print(stats.wilcoxon(d, method="exact").pvalue)            # 0.0137
print(stats.ttest_1samp(d, 0).pvalue)                      # 0.0099
```

## Stepping up

This chapter has no postgraduate tier of its own. The theory behind its
efficiency table lives in the postgraduate tier of
[Resampling and rank methods](/book/24-resampling-and-rank-methods). There
the figures stop being facts to quote. Pitman's local alternatives define
the efficiency of one test against another, and the Hodges-Lehmann theorem
gives the 0.864 floor for the Wilcoxon test, the parabolic density that
attains it, and the absence of any ceiling. The Kolmogorov-Smirnov limit,
the Brownian bridge, belongs to the postgraduate chapter
[Empirical processes and M-estimation](/book/24c-empirical-processes-and-m-estimation). Read them when you want to know why the numbers hold, and when
they don't.
