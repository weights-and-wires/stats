---
title: Distribution-free tests
subtitle: Which tests still work when you can't say what shape your data have?
notes: |
  The previous chapter built two rank tests. Today we build the rest of the toolkit, one sample to many groups, randomness, goodness of fit, and association, and we put a number on what ranking costs.
---

# Introduction

Tests whose null distribution doesn't depend on the shape of the data.

Note:
This section sets up the clinic example we finish on, recalls the facts we lean on, and lays out the route through the toolkit.

### Ten patients, no normal curve {#hook}

- A clinic records the blood-pressure drop for 10 patients on a diet
- Drops: 8, 5, −2, 11, 6, −4, 9, 3, 14, 7
- Too few values to check normality, and two look odd
- Did the diet lower blood pressure?

> [!KEY]
> Today's question: which tests still work when you can't name the distribution?

Note:
Open with the clinic, because every number in the worked example comes from these ten drops. A $t$ test needs normal differences, and with ten values nobody can check that. The previous chapter answered this for two samples with ranks. Today we answer it for paired data first, and then for every other common question: several groups, randomness, goodness of fit, and agreement between two rankings.

### What you already know {#already-know book=s-what-you-already-know}

- Binomial tails: $P(X \ge k) = 2^{-n}\sum_{j \ge k}\binom{n}{j}$ for $p = 1/2$
- Under a continuous common null, every ordering of the pooled sample is equally likely
- The Wilcoxon rank-sum and signed-rank statistics from the previous chapter
- The empirical distribution function $\hat F_n(x)$
- Sums of many independent bounded terms are close to normal

Note:
Five facts carry the talk. The second one is the engine: if every ordering is equally likely, then any statistic built from the ordering has a null distribution you can count, whatever the population looks like. The last fact gives the normal approximations we use once counting gets too big.

### The road ahead {#roadmap}

The talk moves from one sample to many, then to new questions.

```mermaid
flowchart LR
  A["One sample and pairs"] --> B["Two or more samples"]
  B --> C["Randomness, fit, association"]
  C --> D["What ranking costs"]
  D --> E["Clinic example"]
```

Note:
We start with the sign and signed-rank tests for one sample or paired data. Then two samples, the median test, Kruskal-Wallis, and Friedman. Then three new kinds of question: is a sequence random, does a sample fit a named distribution, and do two rankings agree. Then the efficiency figures. We finish by running three tests on the clinic data.

# One sample and pairs

Note:
This section builds the sign test and the signed-rank test, with exact null distributions you can compute by hand.

### The sign test {#sign-test book=s-the-sign-test}

To test $H_0: m = m_0$ for the median of a continuous distribution:

- Drop observations equal to $m_0$
- Count $S$, the number above $m_0$

$$S \sim \operatorname{Binomial}(n, 1/2) \quad \text{under } H_0$$

- Paired data: apply it to the differences $D_i = X_i - Y_i$

Note:
Each observation falls above the true median with probability one half, independently, so the count is binomial. That holds for every continuous distribution, which is the whole point. For pairs, take differences and test median zero. The sign test assumes nothing about the shape of the differences, not even symmetry, and that matters later.

### The sign test on the clinic data {#sign-clinic book=s-the-sign-test}

Eight of the ten drops are positive.

$$P(S \ge 8) = \frac{45 + 10 + 1}{1024} = 0.0547$$

- Two-sided p-value: $0.109$
- No rejection at 5%

> [!QUESTION] Eight out of ten isn't convincing?
> Not from signs alone. A fair coin gives 8 or more heads, or 2 or fewer, about 11% of the time.

Note:
Work the binomial tail on the board: ten choose eight is 45, ten choose nine is 10, ten choose ten is 1. The sign test throws away the sizes of the drops. It can't see that both negative drops are small. Hold that thought, because the next test uses exactly that information.

### The signed-rank statistic {#signed-rank book=s-the-wilcoxon-signed-rank-test}

Rank $|D_i|$ from 1 to $n$; $W^+$ sums the ranks of positive $D_i$.

- Under $H_0$ of symmetry about zero, each rank carries either sign with probability 1/2
- So $W^+ = \sum i\,I_i$ with $I_i$ independent Bernoulli(1/2)

$$\mathbb{E}[W^+] = \frac{n(n+1)}{4}, \qquad \operatorname{Var}(W^+) = \frac{n(n+1)(2n+1)}{24}$$

Note:
The representation as a weighted sum of fair coins is the key step, and the mean and variance drop out of it in one line each: one half of the sum of the integers, and one quarter of the sum of their squares. Stress that the assumption is symmetry about zero, which is stronger than median zero. For $n = 10$, the mean is 27.5 and the variance 96.25.

### Exact null by counting {#signed-rank-exact book=s-the-wilcoxon-signed-rank-test}

$P(W^+ = w)$ is the number of subsets of $\{1,\dots,n\}$ summing to $w$, over $2^n$.

```mermaid
xychart-beta
  title "Subsets of {1,2,3,4} by sum, n = 4"
  x-axis "w" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
  y-axis "count of 16" 0 --> 3
  bar [1, 1, 1, 2, 2, 2, 2, 2, 1, 1, 1]
```

Note:
For $n = 4$ there are 16 sign patterns, and the chart counts how many give each sum. The distribution is symmetric about 5, the mean $n(n+1)/4$. For the clinic, $n = 10$: the subsets with sum at most 4 are the empty set, one, two, three, one-and-two, four, and one-and-three. That's 7 of 1024. Tables hold these counts up to about $n = 30$.

### The signed-rank test on the clinic data {#signed-rank-clinic book=s-a-worked-example}

- Absolute values in order: 2, 3, 4, 5, 6, 7, 8, 9, 11, 14
- Negatives hold ranks 1 and 3, so $W^- = 4$ and $W^+ = 51$
- Exact: $P(W^- \le 4) = 7/1024$, two-sided $p = 0.0137$
- Normal approximation with continuity: $z = (50.5 - 27.5)/9.81 = 2.34$, $p = 0.019$

> [!KEY]
> Same data, sign test $p = 0.109$, signed-rank $p = 0.014$: the ranks carry the evidence.

Note:
The two negative drops are the smallest in size. The sign test can't see that; the signed-rank test can, and the evidence sharpens by a factor of eight. The exact count and the normal approximation agree well even at ten observations. The price is the symmetry assumption, which we revisit in the assumptions section.

# Two or more samples

Note:
This section restates the rank-sum test as Mann-Whitney's $U$, adds the cruder median test, and extends ranking to several groups and to blocks.

### Mann-Whitney U {#mann-whitney book=s-two-samples-and-the-median-test}

$U$ counts pairs $(X_i, Y_j)$ with $X_i > Y_j$.

$$U = W - \frac{n_1(n_1+1)}{2}$$

$$\mathbb{E}[U] = \frac{n_1n_2}{2}, \qquad \operatorname{Var}(U) = \frac{n_1n_2(n_1+n_2+1)}{12}$$

> [!QUESTION] Are Mann-Whitney and Wilcoxon rank-sum different tests?
> No. $U$ and $W$ differ by a constant, so they reject on the same data.

Note:
The previous chapter used the rank sum $W$. Counting pairs gives $U$, and the identity shows they are the same test. $U$ over $n_1 n_2$ estimates $P(X > Y)$, which is what the test is really about. The exact distribution counts which of the $\binom{n_1 + n_2}{n_1}$ rank sets give each value of $U$, exactly as for the signed-rank test.

### The median test {#median-test book=s-two-samples-and-the-median-test}

- Find the pooled median
- Count each sample's values above it
- Test the $2 \times 2$ table with Fisher's exact test or chi-squared
- Extends to $k$ samples with a $2 \times k$ table

> [!TIP]
> The median test is the two-sample sign test: it keeps only which side of the median each value falls.

Note:
The median test is cruder than Mann-Whitney, because it records one bit per observation. Its advantages are that it targets the median directly and extends to many groups with no change. In a homework problem with groups of 10 split 8 and 2 above the median, Fisher's test gives a two-sided p-value of 0.023.

### Kruskal-Wallis for k groups {#kruskal-wallis book=s-several-groups-and-blocks}

Rank all $n$ values together; $R_j$ is the rank sum of group $j$.

$$H = \frac{12}{n(n+1)}\sum_{j=1}^k \frac{R_j^2}{n_j} - 3(n+1) \;\approx\; \chi^2_{k-1}$$

- The rank version of one-way analysis of variance
- With $k = 2$, $H$ is the squared standardised rank sum

> [!QUESTION] Does it need equal group sizes?
> No. The $n_j$ in the formula can be anything.

Note:
Each group's rank sum is compared with its expected value under the null. Large deviations push $H$ up. In the classwork, three fertilisers with five plots each give rank sums 27, 63, and 30, and $H = 7.98$, above the chi-squared 5% point of 5.99. Like analysis of variance, a rejection says the groups differ, not which ones.

### Friedman for blocks {#friedman book=s-several-groups-and-blocks}

$b$ blocks each receive all $k$ treatments. Rank within each block.

$$\chi^2_r = \frac{12}{bk(k+1)}\sum_{j=1}^k R_j^2 - 3b(k+1) \;\approx\; \chi^2_{k-1}$$

- Ranking within blocks removes the block effect
- The rank analogue of the randomised block design

> [!WARNING]
> With few blocks the chi-squared tail is rough. Four judges and three recipes: approximate $p = 0.050$, exact $p = 0.069$.

Note:
Each judge has their own scale, so ranking within a judge's row makes scores comparable. The homework example shows the danger of the approximation: the statistic is 6.0, barely past the chi-squared cutoff, but the exact count of 90 out of 1296 tables gives 0.069. For small numbers of blocks, use exact tables.

# Randomness, fit, and association

Note:
This section answers three new questions: is a sequence random, does a sample fit a named distribution, and do two rankings agree.

### The runs test {#runs-test book=s-the-runs-test-for-randomness}

A run is a maximal block of one symbol: `AABBBA` has 3 runs.

$$\mathbb{E}[R] = \frac{2n_1n_2}{n} + 1, \qquad \operatorname{Var}(R) = \frac{2n_1n_2(2n_1n_2 - n)}{n^2(n-1)}$$

- Too few runs: clustering
- Too many runs: alternation
- Numeric data: code each value as above or below the median

Note:
The null hypothesis is that every arrangement of the symbols is equally likely. Twelve dry and eight wet days give a mean of 10.6 runs; observing only 5 gives $z = -2.69$, which says the weather persists. The runs test is the standard check of the independence assumption that every other test today needs.

### Counting runs exactly {#runs-exact book=s-the-runs-test-for-randomness}

Arrangements of 5 G and 5 D, out of 252, by number of runs:

```mermaid
xychart-beta
  title "Runs with five of each symbol"
  x-axis "runs" [2, 3, 4, 5, 6, 7, 8, 9, 10]
  y-axis "arrangements" 0 --> 80
  bar [2, 8, 32, 48, 72, 48, 32, 8, 2]
```

GGGDDDDDGG has 3 runs: $P(R \le 3) = 10/252 = 0.040$.

Note:
This is the JAM-style calculation. Two runs: all of one symbol then the other, 2 ways. Three runs: split one symbol into two nonempty blocks, 4 ways, times 2 for which symbol is split. So 10 of 252, under 5%, and the defectives look clustered. The distribution peaks at 6, the mean.

### Kolmogorov-Smirnov, one sample {#ks-one book=s-the-kolmogorov-smirnov-tests}

$$D_n = \sup_x \bigl|\hat F_n(x) - F_0(x)\bigr|$$

- Compute at data points: $\max_i \max\{i/n - F_0(x_{(i)}),\ F_0(x_{(i)}) - (i-1)/n\}$
- $F_0(X_i)$ is uniform, so the null distribution is the same for every continuous $F_0$
- Large $n$: reject at 5% when $D_n > 1.36/\sqrt{n}$

> [!QUESTION] Why check both $i/n$ and $(i-1)/n$?
> $\hat F_n$ jumps at each point. The largest gap sits immediately before or after a jump.

Note:
The statistic is the largest vertical gap between the step function and the curve. In the homework, five uniform draws give $D_5 = 0.25$, far under the exact critical value of 0.563. The test detects any departure from $F_0$, in location, spread, or shape, which makes it general but not especially powerful for any one of them.

### Kolmogorov-Smirnov, two samples {#ks-two book=s-the-kolmogorov-smirnov-tests}

$$D = \sup_x \bigl|\hat F_m(x) - \hat G_n(x)\bigr|$$

- Large samples: reject at 5% when $D > 1.36\sqrt{(m+n)/(mn)}$
- Detects any difference in distribution, not only a shift

> [!WARNING]
> Estimating the parameters of $F_0$ from the same data makes the one-sample table conservative. For normality, use Lilliefors.

Note:
The two-sample version compares two step functions directly. The warning matters in practice. People fit a normal with the sample mean and standard deviation and then run the textbook KS test. Fitting pulls the curve towards the data, so the gap is smaller than the table expects, and the test rejects too rarely. The Lilliefors table corrects this.

### Spearman's rho {#spearman book=s-rank-correlation}

The Pearson correlation of the ranks. Without ties:

$$r_s = 1 - \frac{6\sum d_i^2}{n(n^2-1)}$$

- Under independence, $\operatorname{Var}(r_s) = 1/(n-1)$
- Test with $Z = r_s\sqrt{n-1}$

> [!QUESTION] What if two values tie?
> Give them the average rank and compute the Pearson correlation of the ranks. The $\sum d_i^2$ shortcut is no longer exact.

Note:
In the homework two judges rank eight dishes, $\sum d_i^2 = 14$, and $r_s = 0.833$, so $Z = 2.20$. Spearman's rho detects any monotone relationship, not only a linear one, because it sees only the order. It also resists outliers, since an extreme value can only take the top rank.

### Kendall's tau {#kendall book=s-rank-correlation}

Count concordant pairs $C$ and discordant pairs $D$.

$$\tau = \frac{C - D}{\binom{n}{2}}, \qquad \operatorname{Var}(\tau) = \frac{2(2n+5)}{9n(n-1)}$$

- With ties: $\tau_b = (C - D)/\sqrt{(n_0 - T_x)(n_0 - T_y)}$
- $T_x$, $T_y$: pairs tied on each variable; $n_0 = \binom{n}{2}$

Note:
For the judges, 5 of the 28 pairs are discordant, so $\tau = 18/28 = 0.643$ and $Z = 2.23$. Kendall's tau has a direct reading: the probability that a random pair is concordant minus the probability that it is discordant. Tied pairs are neither, which is why $\tau_b$ adjusts the denominator so that a perfectly monotone relationship still scores 1.

# What ranking costs

Note:
This section defines asymptotic relative efficiency, gives the standard figures, and lists the assumptions each test still needs.

### Asymptotic relative efficiency {#are-definition book=s-what-ranking-costs}

The ARE of test A to test B is the limiting ratio $n_B/n_A$ for equal power against the same small alternative.

- Below 1: A needs more data
- Above 1: A needs less
- Sign test against $t$, normal data: $2/\pi \approx 0.637$
- So the sign test needs about $100\pi/2 \approx 157$ observations where $t$ needs 100

Note:
Efficiency turns "the rank test is less powerful" into a sample size. A sign test on normal data needs about 57% more observations than the $t$ test. That's the cost of throwing away everything except direction. Next, the figures for the other tests.

### The efficiency table {#are-table book=s-what-ranking-costs}

| Comparison | Normal data | Other shapes |
|---|---|---|
| Sign against $t$ | $2/\pi \approx 0.637$ | 1/3 uniform, 2 Laplace |
| Wilcoxon against $t$ | $3/\pi \approx 0.955$ | at least 0.864 |
| Kruskal-Wallis against $F$ | $3/\pi \approx 0.955$ | at least 0.864 |
| Spearman or Kendall against Pearson | $9/\pi^2 \approx 0.912$ | can exceed 1 |

> [!QUESTION] So why not always use Wilcoxon?
> On normal data you lose under 5%. On heavy tails you can gain a lot. Many statisticians do default to it.

Note:
The striking number is 0.955: the Wilcoxon tests need only about 105 observations where the $t$ test needs 100, when the data really are normal. The floor of 0.864 holds for every continuous shape, and there's no ceiling: for heavy tails the rank test can be far better. The sign test is the costly one under normality, and falls to one third for uniform data, but beats the $t$ test for Laplace data.

### Assumptions that still matter {#assumptions book=s-assumptions-and-when-they-fail}

- **Continuity:** ties need average ranks and corrected variances
- **Symmetry:** the signed-rank test can reject a true zero median when differences are skewed
- **Same shape:** rank-sum and Kruskal-Wallis test $P(X > Y) = 1/2$; a median reading needs a pure shift
- **Fully specified $F_0$:** for Kolmogorov-Smirnov
- **Independence:** every test here; the runs test checks it

> [!WARNING]
> Distribution-free is not assumption-free.

Note:
These are the conditions people forget. The symmetry one bites with skewed differences, such as commute-cost changes with a few big increases: the sign test is the right choice there. The shape condition means a rank-sum rejection with unequal spreads doesn't prove the medians differ. And none of these tests rescues dependent data.

# Summary

Note:
We close with the clinic comparison, the key ideas, the formulas, a guide to choosing a test, and where the material goes next.

### The clinic, three ways {#clinic-summary book=s-a-worked-example}

Two-sided p-values for the ten blood-pressure drops:

```mermaid
xychart-beta
  title "Clinic data, two-sided p-values"
  x-axis ["Sign", "Signed-rank", "t test"]
  y-axis "p-value" 0 --> 0.12
  bar [0.109, 0.0137, 0.0099]
```

The signed-rank test lands near the $t$ test; the sign test loses the magnitudes.

Note:
The chart summarises the worked example. The $t$ test gives $t_9 = 3.25$ and $p = 0.0099$. The signed-rank test, which only assumes symmetry, gives 0.0137, close to the $t$ test as its 0.955 efficiency suggests. The sign test, assuming least, gives 0.109 and misses. Each step down in assumptions costs some evidence.

### Key ideas {#key-ideas}

- Count signs, runs, or ranks, and the null distribution depends on no unknown parameter
- Small samples: count arrangements exactly; large samples: standardise
- The signed-rank test uses magnitudes through ranks and needs symmetry
- Kruskal-Wallis and Friedman extend ranks to groups and blocks
- Kolmogorov-Smirnov needs a fully specified null
- Ranking costs about 5% on normal data and can gain a lot on heavy tails

Note:
If the room keeps one line, make it the first. Every test today works the same way: replace the data with something whose null distribution you can count. The last line is the reason rank tests are a sensible default rather than a last resort.

### Formulas to remember {#formulas-recap}

| Test | Null moments or statistic |
|---|---|
| Sign | $S \sim \operatorname{Binomial}(n, 1/2)$ |
| Signed-rank | $n(n+1)/4$, $n(n+1)(2n+1)/24$ |
| Mann-Whitney | $n_1n_2/2$, $n_1n_2(n+1)/12$ |
| Runs | $2n_1n_2/n + 1$ |
| Spearman | $\operatorname{Var}(r_s) = 1/(n-1)$ |
| Kendall | $\operatorname{Var}(\tau) = 2(2n+5)/[9n(n-1)]$ |

Note:
These six lines give every normal approximation in the chapter. With each mean and variance, standardise the observed statistic and read a normal tail. Kruskal-Wallis and Friedman go to chi-squared on $k - 1$ degrees of freedom instead. For small samples, go back to counting.

### Which test, when {#which-test}

A guide for a question with no trusted distribution.

```mermaid
flowchart TD
  Q["What is the question?"] --> L["Location, one sample or pairs"]
  Q --> G["Location, two or more groups"]
  Q --> O["Randomness, fit, or association"]
  L --> L1["Symmetric: signed-rank. Skewed: sign"]
  G --> G1["Two: Mann-Whitney. k groups: Kruskal-Wallis. Blocks: Friedman"]
  O --> O1["Sequence: runs. Named F₀: KS. Rankings: Spearman, Kendall"]
```

Note:
Start from the question, not the test name. For location with pairs, symmetry decides between the signed-rank and sign tests. For groups, the design decides: independent groups or blocks. For the other questions, the data type decides. Each branch has an exact version for small samples and a normal or chi-squared approximation for large ones.

### What's next {#whats-next book=s-stepping-up}

- The postgraduate tier of **Resampling and rank methods** defines efficiency through Pitman's local alternatives and gives the 0.864 floor
- The postgraduate chapter on empirical processes gives the Kolmogorov-Smirnov limit, the Brownian bridge
- The next chapter: choosing among models without fooling yourself

Note:
This chapter has no postgraduate tier of its own, because the theory lives in the postgraduate tier of the previous chapter. There, efficiency stops being a table to quote and becomes a theorem. The next chapter turns from testing to choosing a model, where refusing to name a distribution still leaves a choice to make.
