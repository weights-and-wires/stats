---
title: Analysis of variance
subtitle: Four fertilisers give four different averages. Which really differ, and by how much?
notes: |
  The linear model chapter ended with one F test for several group means. Today we take that test apart, see where its distribution comes from, and then answer the questions it leaves open: which groups differ, by how much, and what happens when a second factor joins in.
---

# Introduction

One F test is where the work starts, not where it ends.

Note:
We open with the farm trial and the three questions the farmer asks, recall the tools we bring from earlier chapters, and lay out the route for the session.

### Three questions from one field trial {#hook book=s-what-you-already-know}

Four fertilisers, A to D, five plots each, yield in kg.

- **Does fertiliser matter at all?** One F test
- **Which fertilisers beat which?** Contrasts and multiple comparisons
- **Does the answer change with irrigation?** Two-way ANOVA and interaction

> [!QUESTION] Didn't the linear model chapter already do this?
> It did the first question. One F test cannot name the pairs that differ or ask whether two factors combine.

Note:
Put the three questions on the board and keep them there. The previous chapter showed that the first question is a regression on indicators with one F test. That F says the four means are not all equal and stops. Six separate t tests for the pairs inflate false alarms, the problem from the multiple testing chapter. A second factor raises a question no one-factor test can ask at all. This session answers all three with one idea: split the variation into named pieces.

### What you already know {#already-know book=s-what-you-already-know}

- $\hat\sigma^2 = \operatorname{RSS}/(n-p)$ is unbiased, and the reduced-versus-full F tests $q$ constraints
- For a normal sample, $\bar X$ and $S^2$ are independent and $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$
- The pooled two-sample $t$ has a $t_{n_1+n_2-2}$ distribution under normality and equal variances
- Bonferroni tests each of $m$ hypotheses at $\alpha/m$

Note:
Four facts carry the whole session. The full-versus-reduced F from the linear model is the ANOVA F. The independence of the sample mean and variance is what makes the treatment and error sums of squares independent. The pooled t is the two-group special case. Bonferroni returns as one of three ways to protect a family of comparisons. Check that everyone is comfortable with the chi-square fact, because the F distribution is built on it.

### The road ahead {#roadmap}

The session moves from one factor to two, then checks its own assumptions:

```mermaid
flowchart LR
  A["Split the sum of squares"] --> B["F test and its table"]
  B --> C["Contrasts and multiple comparisons"]
  C --> D["Two factors and interaction"]
  D --> E["Checking assumptions"]
```

Note:
We derive the split by hand, build the F test and its table, then ask which groups differ, carefully, so we do not find differences that are not there. Then we add irrigation as a second factor and meet interaction. Last, we check the assumptions and see the rank-based fallback when they fail.

# One factor

Split the spread, compare the pieces.

Note:
This section sets up the one-way model, derives the partition of the sum of squares, and turns it into the F test with its table.

## The model and the data

### The one-way model {#one-way-model book=s-the-one-way-model}

$$Y_{ij} = \mu + \tau_i + \varepsilon_{ij}, \qquad \varepsilon_{ij} \overset{\text{iid}}{\sim} N(0, \sigma^2)$$

- Group $i = 1, \dots, k$ has $n_i$ observations; $N = \sum_i n_i$
- $\mu_i = \mu + \tau_i$, with $\sum_i n_i\tau_i = 0$
- $H_0: \mu_1 = \dots = \mu_k$
- A dot averages a subscript: $\bar y_{i\cdot}$ is a group mean, $\bar y_{\cdot\cdot}$ the grand mean

Note:
This is the cell-means model from last chapter, written with treatment effects. The constraint on the tau's is needed because only the group means are identified; you can shift mu up and every tau down without changing anything. The dot notation will carry us through two factors later, so make sure it lands now: a dot means you averaged over that subscript.

### The fertiliser trial {#fertiliser-data book=s-the-one-way-model}

| Fertiliser | Yields (kg) | $\bar y_{i\cdot}$ | Within SS |
|---|---|---|---|
| A | 18, 21, 20, 23, 23 | 21 | 18 |
| B | 25, 28, 24, 27, 26 | 26 | 10 |
| C | 22, 19, 24, 23, 22 | 22 | 14 |
| D | 30, 27, 29, 31, 28 | 29 | 10 |

Grand mean $\bar y_{\cdot\cdot} = 24.5$.

Note:
These are the numbers for the whole one-factor section. Point out that the four means are spread from 21 to 29, while within each group the yields wander by a few kilograms. The within SS column is each group's sum of squared deviations from its own mean. Ask the room: is a spread of 8 between means large compared with the spread inside the groups? The F test makes that comparison precise.

### Four means against the noise {#means-chart book=s-the-one-way-model}

```mermaid
xychart-beta
  title "Mean yield by fertiliser"
  x-axis "Fertiliser" [A, B, C, D]
  y-axis "Mean yield (kg)" 0 --> 32
  bar [21, 26, 22, 29]
```

Within-group standard deviation is about $\sqrt{3.25} = 1.8$ kg.

Note:
The bars look different, but bars always look different. The honest comparison is against the noise: a typical plot strays about 1.8 kilograms from its group mean, and a group mean of five plots strays about 1.8 over root 5, roughly 0.8. Gaps of 5 to 8 kilograms are many times that. The F test turns this eyeball comparison into a calibrated one.

## The split

### Splitting the sum of squares {#partition book=s-splitting-the-sum-of-squares}

$$y_{ij} - \bar y_{\cdot\cdot} = (y_{ij} - \bar y_{i\cdot}) + (\bar y_{i\cdot} - \bar y_{\cdot\cdot})$$

Square and sum. The cross term vanishes, because deviations from each group mean sum to zero:

$$\underbrace{\sum_{i,j}(y_{ij} - \bar y_{\cdot\cdot})^2}_{\text{SST}} = \underbrace{\sum_i n_i(\bar y_{i\cdot} - \bar y_{\cdot\cdot})^2}_{\text{SSTr}} + \underbrace{\sum_{i,j}(y_{ij} - \bar y_{i\cdot})^2}_{\text{SSE}}$$

> [!QUESTION] Does this need normality?
> No. The split is algebra and holds for any numbers.

Note:
Write the cross term on the board: two times the sum over groups of the group's gap from the grand mean, times the sum of that group's deviations from its own mean. The inner sum is zero. That is the whole proof. SSTr is what the linear model chapter's school tier called SSB, and SSE is SSW and the full model's residual sum of squares. Normality enters only when we ask for the distributions of the pieces.

### The split for the fertilisers {#partition-numbers book=s-splitting-the-sum-of-squares}

```mermaid
pie title "SST = 257 split into its pieces"
  "Fertiliser, SSTr = 205" : 205
  "Error, SSE = 52" : 52
```

$\text{SSTr} = 5(3.5^2 + 1.5^2 + 2.5^2 + 4.5^2) = 205$ and $\text{SSE} = 18 + 10 + 14 + 10 = 52$.

Note:
Work the arithmetic aloud. The gaps from the grand mean of 24.5 are minus 3.5, 1.5, minus 2.5, and 4.5. Their squares add to 41, and five plots per group make 205. The error is the sum of the within column. About 80% of the total variation sits between fertilisers. But a share is not a test: the pieces have different degrees of freedom, which the next slide fixes.

## The F test

### Why the ratio is F {#f-distribution book=s-the-f-test-and-its-table}

- $\text{SSE}/\sigma^2 \sim \chi^2_{N-k}$: each group adds a $\chi^2_{n_i-1}$
- SSTr uses only group means; SSE only deviations; so they are independent
- Under $H_0$, $\text{SST}/\sigma^2 \sim \chi^2_{N-1}$, and moment generating functions factor, so $\text{SSTr}/\sigma^2 \sim \chi^2_{k-1}$

$$F = \frac{\text{SSTr}/(k-1)}{\text{SSE}/(N-k)} = \frac{\text{MSTr}}{\text{MSE}} \sim F_{k-1,\,N-k}$$

Note:
Three steps. The error part is a sum of independent chi-squares, one per group. Independence comes from the fact that a normal sample's mean is independent of its deviations, applied group by group. For the treatment part, the total under the null is one normal sample, so it is chi-square with N minus 1; the mgf of a sum of independent terms is the product, so dividing out the error's mgf leaves chi-square with k minus 1. Divide each by its degrees of freedom and take the ratio.

### The ANOVA table {#anova-table book=s-the-f-test-and-its-table}

| Source | df | SS | MS | F |
|---|---|---|---|---|
| Fertiliser | 3 | 205 | 68.33 | 21.03 |
| Error | 16 | 52 | 3.25 | |
| Total | 19 | 257 | | |

$F_{3,16,0.05} = 3.24$, and the p-value is about $8.5 \times 10^{-6}$.

> [!KEY]
> The fertilisers do not all give the same mean yield. The table does not say which differ.

Note:
Walk the columns left to right: degrees of freedom add, sums of squares add, mean squares do not. MSE of 3.25 is our estimate of sigma squared and is used in every interval that follows. F of 21 is far beyond the critical value 3.24. Stress the key idea: this is a verdict about all four means at once, and the rest of the session is about turning it into specific claims.

### Why a large F is evidence {#expected-mean-squares book=s-the-f-test-and-its-table}

$$\mathbb{E}[\text{MSE}] = \sigma^2, \qquad \mathbb{E}[\text{MSTr}] = \sigma^2 + \frac{\sum_i n_i(\mu_i - \bar\mu)^2}{k-1}$$

- $\bar\mu = \sum_i n_i\mu_i/N$
- Numerator: noise plus signal. Denominator: noise alone
- They agree on average only under $H_0$

> [!QUESTION] Where does the extra term come from?
> Use $\mathbb{E}[\bar Y_{i\cdot}^2] = \sigma^2/n_i + \mu_i^2$ in $\text{SSTr} = \sum_i n_i\bar Y_{i\cdot}^2 - N\bar Y_{\cdot\cdot}^2$.

Note:
Expected mean squares are the reason the test is one-sided: the numerator can only be pushed up by real differences, never down. Do the derivation if time allows; it fits in four lines and appears in classwork. The same idea returns in random-effects models, where the expected mean squares tell you which denominator to use. No normality is needed for these expectations.

### Two groups: F is t squared {#f-is-t-squared book=s-two-groups-f-is-t-squared}

With $k = 2$, $\text{SSTr} = n_1n_2(\bar y_1 - \bar y_2)^2/N$ and $\text{MSE} = S_p^2$:

$$F = \frac{(\bar y_1 - \bar y_2)^2}{S_p^2(1/n_1 + 1/n_2)} = t^2$$

- Fertilisers A and C alone: $S_p^2 = 32/8 = 4$, $t = 0.791$, $F = 0.625$

> [!QUESTION] Can the two tests ever disagree?
> No. $t_\nu^2 \sim F_{1,\nu}$, so $F_{1,\nu,\alpha} = t_{\nu,\alpha/2}^2$ and both reject the same data.

Note:
This is the bridge back to the two-sample chapter. With two groups, the ANOVA F is exactly the square of the pooled t, so they are the same test. Check the numbers: A and C have means 21 and 22 and within sums of squares 18 and 14, so the pooled variance is 32 over 8, which is 4. The t is 1 over root 1.6. One thing ANOVA cannot do that t can: a one-sided alternative.

# Which groups differ

Intervals for any comparison, and protection for many.

Note:
The F test said the means are not all equal. This section turns that into specific, honest claims about which fertilisers differ and by how much.

## Contrasts

### Contrasts and their intervals {#contrasts book=s-contrasts-and-confidence-intervals}

A **contrast** is $L = \sum_i c_i\mu_i$ with $\sum_i c_i = 0$.

$$\hat L \pm t_{N-k,\,\alpha/2}\sqrt{\text{MSE}\textstyle\sum_i c_i^2/n_i}$$

- D against the rest: $L = \mu_D - (\mu_A + \mu_B + \mu_C)/3$
- $\hat L = 29 - 23 = 6$, standard error $\sqrt{3.25 \times (4/3)/5} = 0.931$
- 95% interval: $6 \pm 2.120 \times 0.931 = (4.03, 7.97)$ kg

Note:
Every comparison of means is a contrast: a pairwise difference has coefficients minus 1 and 1. The variance formula follows from independence of the group means. The degrees of freedom are those of MSE, 16, not those of any one group. This interval is valid for one contrast chosen before looking at the data. The next slides deal with many contrasts, or ones chosen after looking.

## Multiple comparisons

### Six pairs, six chances to be wrong {#multiplicity book=s-multiple-comparisons}

```demo
{ "id": "multiple-testing", "caption": "Run many tests on true nulls and watch false alarms pile up without a correction." }
```

- Four groups give $\binom{4}{2} = 6$ pairs
- Six unadjusted 95% intervals: family-wise error well above 5%

Note:
Use the demo from the multiple testing chapter to remind the room what happens with many tests: each one has a 5% false-alarm rate, and the chance that at least one fires grows with the number of tests. With six pairwise comparisons the family-wise rate is well above 5%. The unadjusted half-width for our pairs is 2.120 times root of 2 times 3.25 over 5, which is 2.42. Every fix replaces 2.120 with a bigger multiplier.

### Three ways to protect the family {#three-methods book=s-multiple-comparisons}

- **Tukey:** $\bar y_{i\cdot} - \bar y_{j\cdot} \pm q_{k,N-k,\alpha}\sqrt{\text{MSE}/n}$, all pairs
- **Bonferroni:** $t_{N-k,\alpha/(2m)}$ for $m$ planned comparisons
- **Scheffé:** $\sqrt{(k-1)F_{k-1,N-k,\alpha}}$, every contrast at once

> [!QUESTION] What is the studentized range?
> The distribution of the largest gap among $k$ normal means, divided by an independent estimate of $\sigma$.

Note:
Each method keeps the same standard error and changes the multiplier. Tukey is built exactly for all pairs, so it is the sharpest there. Bonferroni needs the list fixed in advance and works for any short list. Scheffé covers infinitely many contrasts, including ones you invent after looking at the means, and pays for it in width. Tukey's formula has root of MSE over n, not 2 MSE over n, because q already measures a gap between two means.

### Half-widths for the fertiliser pairs {#half-widths book=s-multiple-comparisons}

```mermaid
xychart-beta
  title "Half-width of a pairwise interval (kg)"
  x-axis ["Unadjusted", "Tukey", "Bonferroni", "Scheffé"]
  y-axis "Half-width" 0 --> 4
  bar [2.42, 3.26, 3.43, 3.55]
```

Multipliers: 2.120, $4.046/\sqrt 2 = 2.861$, 3.008, 3.117.

Note:
For all six pairs, Tukey is shortest of the protected methods at 3.26, Bonferroni with six comparisons is 3.43, and Scheffé is 3.55. The ordering is general for all-pairs comparisons. Scheffé would win only if you wanted many non-pairwise contrasts chosen after the fact. The unadjusted 2.42 is shortest, but it does not keep its promise for the family. Fisher's LSD uses it after a significant F, which protects only against the complete null.

### Which pairs differ {#which-pairs book=s-multiple-comparisons}

| Pair | Gap (kg) | Beyond 3.26? |
|---|---|---|
| D − A | 8 | Yes |
| D − C | 7 | Yes |
| B − A | 5 | Yes |
| B − C | 4 | Yes |
| D − B | 3 | No |
| C − A | 1 | No |

> [!QUESTION] F was 21. How can two pairs not differ?
> F says at least one mean differs. Here two clusters, A with C and B with D, explain most of it.

Note:
All three protected methods give the same verdict on these data: four pairs differ, and A against C and B against D stay unresolved. A huge F does not mean every mean differs from every other; it means the means are not all equal. Here the picture is two clusters. Advice for practice: Tukey for all pairs, Bonferroni for a short planned list, Scheffé for contrasts invented after looking.

# Two factors

When the effect of one factor depends on the other.

Note:
We cross fertiliser with irrigation and meet the idea the one-way model cannot express: interaction.

## The model

### The two-way model {#two-way-model book=s-two-way-anova-and-interaction}

$$Y_{ijk} = \mu + \alpha_i + \beta_j + (\alpha\beta)_{ij} + \varepsilon_{ijk}$$

- $a$ levels of A, $b$ of B, $n$ replicates per cell; effects sum to zero
- Balanced data: SST splits into $\text{SS}_A$, $\text{SS}_B$, $\text{SS}_{AB}$, SSE
- Degrees of freedom: $a-1$, $b-1$, $(a-1)(b-1)$, $ab(n-1)$

$$\text{SS}_{AB} = n\sum_{i,j}(\bar y_{ij\cdot} - \bar y_{i\cdot\cdot} - \bar y_{\cdot j\cdot} + \bar y_{\cdot\cdot\cdot})^2$$

Note:
The interaction term is whatever a cell mean has left over once the two main effects are taken out. The partition is the same add-and-subtract argument, with more pieces, and it needs balance for the pieces to add cleanly. Each mean square is tested against MSE. Read the interaction residual aloud: cell mean, minus row mean, minus column mean, plus grand mean.

## The worked example

### Fertiliser crossed with irrigation {#two-way-data book=s-a-worked-example}

| | Low irrigation | High irrigation | Row mean |
|---|---|---|---|
| F1 | 19, 22, 22 (21) | 24, 27, 24 (25) | 23 |
| F2 | 22, 20, 24 (22) | 31, 34, 31 (32) | 27 |
| Column mean | 21.5 | 28.5 | 25 |

- $\text{SS}_A = 6(2^2 + 2^2) = 48$, $\text{SS}_B = 6(3.5^2 + 3.5^2) = 147$
- Interaction residuals are all $\pm 1.5$, so $\text{SS}_{AB} = 3 \times 4 \times 2.25 = 27$
- Within-cell SS: 6, 6, 8, 6, so $\text{SSE} = 26$ on 8 df, $\text{MSE} = 3.25$

Note:
Cell means are in brackets. Each row mean averages six plots and each column mean averages six, which is why the multipliers are 6. For the interaction residual in cell F1, low: 21 minus 23 minus 21.5 plus 25 is 1.5. In a two-by-two table the other three residuals are the same size with alternating signs. The code in the tier file checks all four numbers.

### The interaction plot {#interaction-plot book=s-two-way-anova-and-interaction}

```mermaid
xychart-beta
  title "Mean yield: F1 (lower line), F2 (upper line)"
  x-axis "Irrigation" [Low, High]
  y-axis "Mean yield (kg)" 18 --> 34
  line [21, 25]
  line [22, 32]
```

- Parallel lines mean no interaction
- Here F2 gains 1 kg at low irrigation and 7 kg at high

Note:
An interaction plot puts one factor on the horizontal axis and draws a line per level of the other. If the lines were parallel, the fertiliser gap would be the same at both irrigation levels and the main effect would tell the whole story. Here the lines fan apart: the second fertiliser barely helps when water is short and helps a lot when it is plentiful. The F test asks whether that fanning is bigger than noise.

### The two-way table {#two-way-table book=s-a-worked-example}

| Source | df | SS | MS | F | p |
|---|---|---|---|---|---|
| Fertiliser | 1 | 48 | 48 | 14.77 | 0.005 |
| Irrigation | 1 | 147 | 147 | 45.23 | 0.0001 |
| Interaction | 1 | 27 | 27 | 8.31 | 0.020 |
| Error | 8 | 26 | 3.25 | | |

All against $F_{1,8,0.05} = 5.32$.

> [!WARNING]
> With a real interaction, the fertiliser main effect of 4 kg averages two stories: 1 kg and 7 kg. Report both.

Note:
All three effects are significant. The trap is the first row: a report that says fertiliser 2 adds 4 kilograms is describing no field that exists. It adds 1 under low irrigation and 7 under high. When the interaction is significant, report simple effects, the fertiliser difference at each irrigation level, and show the plot.

### Dropping the interaction {#additive-model book=s-two-way-anova-and-interaction}

The **additive model** drops $(\alpha\beta)_{ij}$.

- With one observation per cell it is forced: SSE has $ab(1-1) = 0$ df
- $\text{SS}_{AB}$ then serves as the error
- Here, the additive fit gives $\text{MSE} = (26 + 27)/9 = 5.89$

> [!QUESTION] Why not always fit the simpler model?
> A real interaction lands in the error, inflates MSE, and hides both the interaction and the main effects.

Note:
With replicates you can afford the interaction term and should keep it until the data say it is absent. With a single plot per cell there is no pure error, so the interaction sum of squares is the only estimate of noise, and you must assume the interaction is zero. On our data that assumption would raise MSE from 3.25 to 5.89, weakening every test. The design chapter that follows uses the additive model on purpose, for blocks.

# Checking assumptions

Every p-value above leans on independence, equal variances, and normality.

Note:
This section asks what each assumption buys, how to check it, and what to do when it fails, ending with a test that uses only ranks.

### Independence and equal variances {#independence-variance book=s-assumptions-and-when-they-fail}

- **Independence:** correlated plots make MSE understate noise; randomise
- **Equal variances:** robust with equal $n$, fragile with unequal $n$
- **Levene:** one-way ANOVA on $|y_{ij} - \tilde y_i|$, with $\tilde y_i$ the group median
- **Bartlett:** more powerful under normality, misled without it
- Fertilisers: Levene $F = 0.18$ on $(3, 16)$; Bartlett 0.45 against $\chi^2_3$

> [!QUESTION] Which direction does F err with unequal variances?
> If the smallest group has the largest variance, F rejects too often.

Note:
Independence is the assumption no test can rescue; it comes from how plots were assigned. For variances, the rule of thumb is that equal group sizes make the F test forgiving. With unequal sizes, MSE is dominated by the big groups; if those are the quiet ones, the noisy small group's mean looks more precise than it is, and false alarms rise. Levene's test is ANOVA on distances from the median. On our data neither test finds anything.

### Residual plots and transformations {#residuals book=s-assumptions-and-when-they-fail}

- Residuals $y_{ij} - \bar y_{i\cdot}$ against fitted values: look for a fan
- Normal quantile plot of residuals: look for skew or heavy tails
- F tolerates mild non-normality with moderate, equal $n$
- Spread proportional to the mean: analyse $\log y$
- Counts with spread like the square root of the mean: analyse $\sqrt y$

> [!TIP]
> After transforming, re-plot the residuals before trusting the new F.

Note:
In one-way ANOVA the fitted values are the group means, so the residual plot is four vertical strips; compare their heights. A fan, with spread growing with the mean, is the commonest failure in practice, and a log transform often fixes it while turning differences into ratios. Square roots suit Poisson-like counts. Always check again after transforming, because a transform can fix spread and damage something else.

### The rank alternative: Kruskal–Wallis {#kruskal-wallis book=s-assumptions-and-when-they-fail}

Rank all $N$ observations together; $R_{i\cdot}$ is group $i$'s rank sum.

$$H = \frac{12}{N(N+1)}\sum_i \frac{R_{i\cdot}^2}{n_i} - 3(N+1) \;\approx\; \chi^2_{k-1}$$

- Fertiliser rank sums: 24, 66.5, 31.5, 88
- $H = 15.48$, or 15.58 corrected for ties, against $\chi^2_{3,0.05} = 7.81$

Note:
Kruskal–Wallis is one-way ANOVA on ranks. It needs no normality, only independence and continuous data. It reaches the same conclusion here: the fertilisers differ. The tie correction matters a little because several yields repeat across groups. Ranks get their own chapter, distribution-free tests; the point here is that a failed normality check need not end the analysis.

# Summary

Split, test, compare honestly, and check.

Note:
We close with the ideas to keep, a guide for choosing a comparison method, and what the next chapter takes up.

### What to remember {#key-ideas book=s-stepping-up}

- $\text{SST} = \text{SSTr} + \text{SSE}$ is algebra; the F distribution needs normality
- $\mathbb{E}[\text{MSTr}] \ge \mathbb{E}[\text{MSE}] = \sigma^2$, equal only under $H_0$
- Two groups: $F = t^2$
- A contrast's interval uses MSE and $N - k$ degrees of freedom
- Significant interaction: report simple effects, not main effects
- Check residuals, Levene, and fall back to Kruskal–Wallis

Note:
Six lines to take away. The partition is free; the distributions cost normality and independence. Expected mean squares explain why large F is evidence. F equals t squared ties this to the two-sample test. Contrasts are the general tool for comparing means. Interaction changes what a main effect means. And no p-value is better than the assumptions under it.

### Choosing a comparison method {#decision-guide book=s-multiple-comparisons}

```mermaid
flowchart TD
  Q["How many comparisons, chosen when?"] --> A["One, planned"]
  Q --> B["All pairs"]
  Q --> C["A short planned list"]
  Q --> D["Any contrasts, chosen after looking"]
  A --> T["Ordinary t interval"]
  B --> K["Tukey HSD"]
  C --> BF["Bonferroni"]
  D --> S["Scheffé"]
```

Note:
This is the decision to make before looking at the means. One planned comparison needs no correction. All pairs call for Tukey. A short list fixed in advance suits Bonferroni, which is sometimes shorter than Tukey when the list is small. Anything chosen after seeing the data needs Scheffé, because the act of choosing is itself a comparison.

### What comes next {#next book=s-stepping-up}

- Every test today assumed plots were assigned at random and independently
- **Next chapter:** how to lay out treatments, blocks, and factors so that they are
- **Further study:** Cochran's theorem (linear model, postgraduate), non-orthogonal designs, incomplete blocks, and fractions (design of experiments, postgraduate), and random factors (mixed models)

Note:
The design of experiments chapter takes the assumptions we leaned on and turns them into choices you make before collecting data: randomisation, blocking, and factorial layouts. At postgraduate level, the linear model chapter proves the chi-square split with Cochran's theorem. The design chapter's postgraduate tier handles non-orthogonal layouts, where the sums of squares stop adding, plus incomplete blocks, confounding, and fractions, and the mixed models chapter treats random factors, where the right denominator for F is no longer MSE.
