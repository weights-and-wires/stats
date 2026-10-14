---
tier: undergrad
minutes: 24
sources:
  - "Wackerly §13.1–13.12"
  - "Rice ch. 12"
  - "Montgomery, Design and Analysis of Experiments, ch. 3 and ch. 5"
questions:
  - q: "Why does the cross term vanish when you split the total sum of squares into treatment and error parts?"
    a: |
      Write $y_{ij} - \bar y_{\cdot\cdot} = (y_{ij} - \bar y_{i\cdot}) + (\bar y_{i\cdot} - \bar y_{\cdot\cdot})$ and square. The cross term is $2\sum_i (\bar y_{i\cdot} - \bar y_{\cdot\cdot}) \sum_j (y_{ij} - \bar y_{i\cdot})$. For each group $i$ the factor $\bar y_{i\cdot} - \bar y_{\cdot\cdot}$ is a constant, and the inner sum of deviations from the group's own mean is zero. So every group contributes zero, and $\text{SST} = \text{SSTr} + \text{SSE}$ exactly, for any data.
  - q: "The one-way ANOVA gives $F = 21.03$ on $(3, 16)$ degrees of freedom. A colleague concludes that all four fertilisers differ from each other. What is wrong?"
    a: |
      The F test's alternative is that at least one mean differs from the others, not that all of them do. A large F tells you the four means are not all equal and nothing about which pairs differ. In the fertiliser data, Tukey's procedure finds A and C, and B and D, not significantly different at the 5% family-wise level, even though F is very large. You need a multiple-comparison procedure to say which pairs differ.
  - q: 'Why is $\mathbb{E}[\text{MSTr}]$ at least $\mathbb{E}[\text{MSE}]$, and when are they equal?'
    a: |
      $\mathbb{E}[\text{MSE}] = \sigma^2$ always, and $\mathbb{E}[\text{MSTr}] = \sigma^2 + \sum_i n_i(\mu_i - \bar\mu)^2/(k-1)$, where $\bar\mu$ is the size-weighted average of the group means. The added term is a sum of squares, so it is never negative. It is zero exactly when every $\mu_i$ equals $\bar\mu$, which is the null hypothesis. That is why a ratio near 1 is consistent with $H_0$ and a large ratio is evidence against it.
  - q: "When do Tukey, Bonferroni, and Scheffé intervals for pairwise differences rank in width, and why does Scheffé lose?"
    a: |
      For all pairwise differences among $k$ means, Tukey's intervals are the shortest, because the studentized range distribution is built for exactly that family. Bonferroni is next, because it only uses the union bound over the $\binom{k}{2}$ pairs. Scheffé is widest, because it protects every contrast at once, infinitely many of them, and pays for that breadth on the pairs. In the fertiliser data the half-widths are 3.26, 3.43, and 3.55. Scheffé wins only when you look at many non-pairwise contrasts chosen after seeing the data.
  - q: "In a two-way layout the interaction is significant. Why should you be careful reporting the main effect of fertiliser?"
    a: |
      A main effect averages the fertiliser difference over the levels of the other factor. When the interaction is real, that average describes no actual condition. In the irrigation example the second fertiliser adds 1 kg under low irrigation and 7 kg under high irrigation, and the main effect of 4 kg is neither. Report the simple effects, the fertiliser difference at each irrigation level, and show the interaction plot.
---

The previous chapter proved that a one-way analysis of variance is a
regression on group indicators, and that its F statistic is a comparison of
two fitted models. This tier derives that F test from a split of
the sum of squares, then adds what the test leaves out: intervals for any
comparison, protection for many comparisons, and a second factor. The
running example is four fertilisers, A to D, each on five plots.

## What you already know

- In the linear model, $\hat\sigma^2 = \operatorname{RSS}/(n-p)$ is unbiased
  for $\sigma^2$, and $F = \frac{(\operatorname{RSS}_{\text{reduced}} -
  \operatorname{RSS}_{\text{full}})/q}{\operatorname{RSS}_{\text{full}}/(n-p)}$
  tests $q$ linear constraints.
- For a normal sample, $\bar X$ and $S^2$ are independent and
  $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$.
- The pooled two-sample $t$ statistic has a $t_{n_1+n_2-2}$ distribution when
  both groups are normal with a common variance.
- Bonferroni's correction tests each of $m$ hypotheses at $\alpha/m$ and keeps
  the family-wise error rate at most $\alpha$ under any dependence.

## The one-way model

Write $Y_{ij}$ for observation $j$ in group $i$, with $k$ groups, $n_i$
observations in group $i$, and $N = \sum_i n_i$ in total. The **one-way
model** is

$$Y_{ij} = \mu + \tau_i + \varepsilon_{ij}, \qquad \varepsilon_{ij} \overset{\text{iid}}{\sim} N(0, \sigma^2)$$

where $\mu_i = \mu + \tau_i$ is the mean of group $i$, the **treatment
effects** $\tau_i$ satisfy $\sum_i n_i\tau_i = 0$, and
$H_0: \mu_1 = \dots = \mu_k$. A dot marks a subscript averaged over: $\bar y_{i\cdot}$ is the mean of group $i$ and
$\bar y_{\cdot\cdot}$ is the grand mean.

The fertiliser trial gives the following data.

| Fertiliser | Yields (kg) | $\bar y_{i\cdot}$ | $\sum_j (y_{ij}-\bar y_{i\cdot})^2$ |
|---|---|---|---|
| A | 18, 21, 20, 23, 23 | 21 | 18 |
| B | 25, 28, 24, 27, 26 | 26 | 10 |
| C | 22, 19, 24, 23, 22 | 22 | 14 |
| D | 30, 27, 29, 31, 28 | 29 | 10 |

The grand mean is $\bar y_{\cdot\cdot} = 24.5$.

## Splitting the sum of squares

Add and subtract the group mean inside each deviation from the grand mean:

$$y_{ij} - \bar y_{\cdot\cdot} = (y_{ij} - \bar y_{i\cdot}) + (\bar y_{i\cdot} - \bar y_{\cdot\cdot})$$

Square and sum over $i$ and $j$. The cross term is
$2\sum_i (\bar y_{i\cdot} - \bar y_{\cdot\cdot})\sum_j (y_{ij} - \bar y_{i\cdot})$,
and the inner sum is zero for every group, because deviations from a mean sum
to zero. What remains is the **partition**

$$\underbrace{\sum_{i,j}(y_{ij} - \bar y_{\cdot\cdot})^2}_{\text{SST}} = \underbrace{\sum_i n_i(\bar y_{i\cdot} - \bar y_{\cdot\cdot})^2}_{\text{SSTr}} + \underbrace{\sum_{i,j}(y_{ij} - \bar y_{i\cdot})^2}_{\text{SSE}}$$

SSTr, the treatment sum of squares, is the SSB of the school tier of
[The linear model](/book/22-the-linear-model). SSE, the error sum of
squares, is its SSW and the full model's residual sum of squares. For
the fertilisers, $\text{SSTr} = 5(3.5^2 + 1.5^2 + 2.5^2 + 4.5^2) = 205$,
$\text{SSE} = 18 + 10 + 14 + 10 = 52$, and $\text{SST} = 257$.

## The F test and its table

Each group's within-group sum of squares, divided by $\sigma^2$, is
$\chi^2_{n_i-1}$, and the groups are independent, so
$\text{SSE}/\sigma^2 \sim \chi^2_{N-k}$. SSE depends only on deviations from
group means, and SSTr only on the group means, and a normal sample's mean is
independent of its deviations, so the two are independent. Under $H_0$ all
$N$ observations share one mean, so $\text{SST}/\sigma^2 \sim \chi^2_{N-1}$.
The moment generating function of a sum of independent terms is the product
of theirs, and dividing $\chi^2_{N-1}$'s by $\chi^2_{N-k}$'s leaves
$\text{SSTr}/\sigma^2 \sim \chi^2_{k-1}$. Dividing each by its degrees of
freedom gives the mean squares, and

$$F = \frac{\text{MSTr}}{\text{MSE}} = \frac{\text{SSTr}/(k-1)}{\text{SSE}/(N-k)} \sim F_{k-1,\,N-k} \text{ under } H_0$$

Reject $H_0$ when $F > F_{k-1,N-k,\alpha}$. The results go in an **ANOVA
table**, shown here for the fertiliser trial.

| Source | df | SS | MS | F |
|---|---|---|---|---|
| Fertiliser | 3 | 205 | 68.33 | 21.03 |
| Error | 16 | 52 | 3.25 | |
| Total | 19 | 257 | | |

The 5% critical value is $F_{3,16,0.05} = 3.24$ and the p-value is about
$8.5 \times 10^{-6}$, so the fertilisers do not all give the same mean yield.

**Expected mean squares** say why a large F is evidence. Using
$\mathbb{E}[\bar Y_{i\cdot}^2] = \sigma^2/n_i + \mu_i^2$ in
$\text{SSTr} = \sum_i n_i\bar Y_{i\cdot}^2 - N\bar Y_{\cdot\cdot}^2$ gives

$$\mathbb{E}[\text{MSE}] = \sigma^2, \qquad \mathbb{E}[\text{MSTr}] = \sigma^2 + \frac{\sum_i n_i(\mu_i - \bar\mu)^2}{k-1}$$

with $\bar\mu = \sum_i n_i\mu_i/N$. The numerator estimates noise plus
signal, the denominator estimates noise alone, and the two agree on average
only when $H_0$ holds.

## Two groups: F is t squared

With $k = 2$, write $\bar y_1$ and $\bar y_2$ for the group means. Then
$\text{SSTr} = n_1n_2(\bar y_1 - \bar y_2)^2/N$ and
$\text{MSE} = S_p^2$, the pooled variance, so

$$F = \frac{(\bar y_1 - \bar y_2)^2}{S_p^2(1/n_1 + 1/n_2)} = t^2$$

and since $t_{\nu}^2$ has the $F_{1,\nu}$ distribution, the two tests reject
the same data. For fertilisers A and C alone, $S_p^2 = 32/8 = 4$,
$t = 1/\sqrt{4 \times 0.4} = 0.791$, and $F = 0.625 = t^2$.

## Contrasts and confidence intervals

A **contrast** is $L = \sum_i c_i\mu_i$ with $\sum_i c_i = 0$. Every
comparison of means is one: $\mu_B - \mu_A$ has $c = (-1, 1, 0, 0)$. Its
estimate $\hat L = \sum_i c_i\bar Y_{i\cdot}$ is normal with variance
$\sigma^2\sum_i c_i^2/n_i$, and MSE has $N - k$ degrees of freedom, so

$$\hat L \pm t_{N-k,\,\alpha/2}\sqrt{\text{MSE}\sum_i c_i^2/n_i}$$

is a $1-\alpha$ interval for $L$. Take
$L = \mu_D - (\mu_A + \mu_B + \mu_C)/3$, fertiliser D against the average of
the rest. Then $\hat L = 29 - 23 = 6$, the standard error is
$\sqrt{3.25 \times (1 + 3/9)/5} = 0.931$, and with $t_{16,0.025} = 2.120$ the
95% interval is $(4.03, 7.97)$ kg.

## Multiple comparisons

Four groups give six pairs, and six unadjusted 95% intervals have a
family-wise error rate well above 5%. Three procedures fix it, each by
replacing $t_{N-k,\alpha/2}$ with a larger multiplier on the same standard
error.

- **Tukey's HSD** covers all pairs with the studentized range
  $q_{k,N-k,\alpha}$, the law of the largest gap among $k$ normal means
  divided by an independent estimate of $\sigma$. For equal $n$ the interval
  is $\bar y_{i\cdot} - \bar y_{j\cdot} \pm q_{k,N-k,\alpha}\sqrt{\text{MSE}/n}$.
- **Bonferroni** uses $t_{N-k,\alpha/(2m)}$ for $m$ planned comparisons, the
  method from [Many tests at once](/book/21-many-tests-at-once).
- **Scheffé** uses $\sqrt{(k-1)F_{k-1,N-k,\alpha}}$ and covers every
  contrast at once.

The fertiliser half-widths are as follows.

| Method | Multiplier | Half-width (kg) |
|---|---|---|
| Unadjusted $t$ (Fisher's LSD) | 2.120 | 2.42 |
| Tukey | $4.046/\sqrt 2 = 2.861$ | 3.26 |
| Bonferroni, $m = 6$ | 3.008 | 3.43 |
| Scheffé | 3.117 | 3.55 |

The observed gaps are $B-A = 5$, $C-A = 1$, $D-A = 8$, $B-C = 4$, $D-B = 3$,
and $D-C = 7$. All three methods separate four pairs and leave A against
C, and B against D, unresolved. Use Tukey for all pairs, Bonferroni for a
short planned list, and Scheffé for contrasts invented after seeing the
data. Fisher's least significant difference (LSD) uses the unadjusted
multiplier, but only after a significant F. That guards the family against
the complete null and nothing more, so with four or more groups it can
exceed the family-wise level.

## Two-way ANOVA and interaction

Add a second factor: irrigation at two levels crossed with two fertilisers,
$n$ plots in each cell. With $a$ levels of factor A and $b$ of factor B, the
**two-way model with interaction** is

$$Y_{ijk} = \mu + \alpha_i + \beta_j + (\alpha\beta)_{ij} + \varepsilon_{ijk}$$

with effects summing to zero over each index. The interaction
$(\alpha\beta)_{ij}$ is the part of a cell mean the main effects miss. For
balanced data the same add-and-subtract argument splits SST into $\text{SS}_A$, $\text{SS}_B$,
$\text{SS}_{AB}$, and SSE, with $a-1$, $b-1$, $(a-1)(b-1)$, and $ab(n-1)$
degrees of freedom, and

$$\text{SS}_{AB} = n\sum_{i,j}(\bar y_{ij\cdot} - \bar y_{i\cdot\cdot} - \bar y_{\cdot j\cdot} + \bar y_{\cdot\cdot\cdot})^2$$

Each mean square is tested against MSE. An **interaction plot** draws cell
means against one factor, one line per level of the other. Parallel lines
mean no interaction.

The **additive model** drops $(\alpha\beta)_{ij}$. With one observation per
cell it is forced, because SSE has $ab(1-1) = 0$ degrees of freedom, so
$\text{SS}_{AB}$ serves as error. A real interaction then inflates MSE and
hides the main effects.

## Assumptions and when they fail

- **Independence.** Correlated plots, such as neighbouring strips, make MSE
  understate the noise, and F rejects too often. Randomisation protects.
- **Equal variances.** The F test is robust to unequal variances when the
  group sizes are equal, and fragile when they are not: if the smallest
  group has the largest variance, the true size can be far above $\alpha$.
  Check with **Levene's test**, a one-way ANOVA on $|y_{ij} - \tilde y_i|$
  where $\tilde y_i$ is the group median, or **Bartlett's test**, which is
  more powerful under normality and badly misled without it. For the
  fertilisers, Levene gives $F = 0.18$ on $(3, 16)$ degrees of freedom and
  Bartlett gives $0.45$ against $\chi^2_3$, so no evidence of unequal spread.
- **Normality.** Plot residuals $y_{ij} - \bar y_{i\cdot}$ against fitted
  values for a fan, and on a normal quantile plot for skew. F tolerates mild
  non-normality with moderate equal $n$. When spread grows with the mean,
  take logs, or square roots for counts.
- **The rank alternative.** The **Kruskal–Wallis test** replaces each
  observation by its rank $R_{ij}$ among all $N$ and uses
  $H = \frac{12}{N(N+1)}\sum_i R_{i\cdot}^2/n_i - 3(N+1)$, approximately
  $\chi^2_{k-1}$ under $H_0$, where $R_{i\cdot}$ is group $i$'s rank sum.
  For the fertilisers the rank sums are 24, 66.5, 31.5, and 88, giving
  $H = 15.48$, or 15.58 after the correction for ties, against
  $\chi^2_{3,0.05} = 7.81$. Ranks are the subject of
  [Distribution-free tests](/book/24a-distribution-free-tests).

## A worked example

Two fertilisers, F1 and F2, are crossed with low and high irrigation, three
plots per cell. The cell data and means are as follows.

| | Low irrigation | High irrigation | Row mean |
|---|---|---|---|
| F1 | 19, 22, 22 (mean 21) | 24, 27, 24 (mean 25) | 23 |
| F2 | 22, 20, 24 (mean 22) | 31, 34, 31 (mean 32) | 27 |
| Column mean | 21.5 | 28.5 | 25 |

The main effects give $\text{SS}_A = 6(2^2 + 2^2) = 48$ and
$\text{SS}_B = 6(3.5^2 + 3.5^2) = 147$. Every interaction residual
$\bar y_{ij\cdot} - \bar y_{i\cdot\cdot} - \bar y_{\cdot j\cdot} + \bar y_{\cdot\cdot\cdot}$
is $\pm 1.5$, so $\text{SS}_{AB} = 3 \times 4 \times 2.25 = 27$. The
within-cell sums of squares are 6, 6, 8, and 6, so $\text{SSE} = 26$ on 8
degrees of freedom and $\text{MSE} = 3.25$. The following code checks the
table.

```python
import numpy as np
from scipy import stats

y = np.array([[[19, 22, 22], [24, 27, 24]],
              [[22, 20, 24], [31, 34, 31]]], dtype=float)  # [fert, irrig, rep]
a, b, n = y.shape
g, cell = y.mean(), y.mean(axis=2)
ra, cb = cell.mean(axis=1), cell.mean(axis=0)
ss_a = b * n * np.sum((ra - g) ** 2)                         # 48
ss_b = a * n * np.sum((cb - g) ** 2)                         # 147
ss_ab = n * np.sum((cell - ra[:, None] - cb[None, :] + g) ** 2)  # 27
sse = np.sum((y - cell[..., None]) ** 2)                     # 26
mse = sse / (a * b * (n - 1))
for ss in (ss_a, ss_b, ss_ab):
    print(ss / mse, stats.f.sf(ss / mse, 1, a * b * (n - 1)))
```

The F ratios are 14.77 for fertiliser, 45.23 for irrigation, and 8.31 for
the interaction, all on $(1, 8)$ degrees of freedom against
$F_{1,8,0.05} = 5.32$, with p-values 0.005, 0.0001, and 0.020. The
interaction is real, so the fertiliser main effect of 4 kg averages two
stories: F2 adds 1 kg under low irrigation and 7 kg under high. The additive
model would fold the 27 into error, giving $\text{MSE} = 53/9 = 5.89$.

## Stepping up

This tier proved the chi-square split only for one factor. The postgraduate
tier of [The linear model](/book/22-the-linear-model) proves it for any
orthogonal split with Cochran's theorem, reading each sum of squares as a
squared projection. The postgraduate tier of
[Design of experiments](/book/22b-design-of-experiments) writes every design
as one linear model. That handles non-orthogonal layouts, where sums of
squares no longer add, and incomplete blocks, confounding, fractional
factorials, and split plots.
Random factors, such as batches or operators, whose expected mean squares
change the right denominator for F, belong to
[Mixed and hierarchical models](/book/23a-mixed-and-hierarchical-models).
