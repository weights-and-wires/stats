---
title: The linear model
subtitle: How do you fit and test a relationship with many inputs at once?
notes: |
  Every team that runs an experiment ends up with more than two groups to compare: three ad designs, four suppliers, five pricing tiers. Today we build one test that compares them all at once, and we see that it belongs to the same family as the regression line you already know.
---

# Introduction

Three groups, one question, one test.

Note:
We open with a gardener and three fertilisers. Her problem has the same shape as most A/B/C tests you will meet at work.

### Three fertilisers, one question {#hook book=s-the-idea video=three-fertilisers}

- A gardener gives each of three fertilisers to four tomato plants
- After a month, the group averages are **11.5 cm, 15 cm, and 9.5 cm**
- Plants on the same fertiliser also differ from one another

**The question:** is the gap between the groups a real fertiliser effect, or the ordinary plant-to-plant wobble?

Note:
Set the scene with the three averages and ask the room whether fertiliser B wins. Most people will say yes. Then point out that four plants on the same fertiliser never come out identical, so some gap between averages is guaranteed even if the fertilisers do nothing. The whole session is about telling those two situations apart.

### What you already know {#already-know}

- A two-sample test compares the means of **two** groups
- A fitted line predicts a response from **one** input
- Running many tests at once inflates the chance of a false alarm

> [!QUESTION] Why not run a two-sample test on every pair?
> Three groups need three tests, and ten groups need forty-five. Each one carries its own chance of a false alarm, as the last chapter showed.

Note:
Remind the audience of three tools from earlier chapters. The two-sample test handles two groups. The regression line handles one input. And the previous chapter showed that many separate tests pile up false alarms. Today we replace the pile of pairwise tests with a single test, and we see that the same idea extends the line to many inputs.

### The road ahead {#roadmap}

The session climbs in four steps:

```mermaid
flowchart LR
  A["One model, many inputs"] --> B["Comparing groups with ANOVA"]
  B --> C["The gardener, worked in full"]
  C --> D["Reading the result"]
```

Note:
First, a quick look at multiple regression, which fits one weight per input. Then the special case school courses test: comparing several group means with analysis of variance. We work the gardener's numbers by hand, end to end. Finally, the mistakes people make when they read an F test or a regression coefficient.

# One model, many inputs

A fitted line with more than one slope.

Note:
Before the group comparison, we take a short look at the bigger machine it belongs to. This section is description, not derivation.

### From one slope to many weights {#many-weights book=s-the-idea video=one-weight-per-input}

A **multiple regression** finds one weight per input:

$$\hat y = b_0 + b_1 x_1 + b_2 x_2 + \dots + b_p x_p$$

- $b_k$ is the change in $\hat y$ when $x_k$ rises by one unit
- Every other input is **held fixed**
- A computer picks the weights that fit the data most closely

> [!QUESTION] Why does adding a second input change the first weight?
> Each weight measures an effect with the others held fixed. If the inputs are correlated, the first one was partly standing in for the second.

Note:
This is the line from the fitting chapter with more inputs. Stress the phrase held fixed: each weight answers what happens when this input moves and the others stay where they are. We won't derive how the computer finds the weights today. Trust that it does the same job as the single fitted line, and that the undergraduate session shows how.

### Categories become indicator columns {#indicators book=s-the-idea video=one-weight-per-input}

A category, such as fertiliser, joins as columns of 1s and 0s:

| Plant | Fertiliser | A | B | C |
|---|---|---|---|---|
| 1 | A | 1 | 0 | 0 |
| 5 | B | 0 | 1 | 0 |
| 9 | C | 0 | 0 | 1 |

> [!KEY]
> "Compare three groups" becomes "estimate three weights in one regression".

Note:
Here is the bridge between the two halves of the chapter. A category can't enter an equation as a word, so it enters as one column per category, with a 1 where the plant got that fertiliser and a 0 elsewhere. The weights on those columns are tied to the group averages. That is why comparing several groups and fitting several inputs turn out to be the same calculation. The rest of today works the group comparison in full.

# Comparing groups with ANOVA

One test for several group means.

Note:
This section sets up one-way analysis of variance: the hypothesis, the two kinds of variation it compares, the conditions it needs, and the formulas.

## The idea

### One test instead of many {#one-test book=s-the-idea video=one-test}

Write $\mu_A$, $\mu_B$, $\mu_C$ for the true average heights under each fertiliser.

$$H_0: \mu_A = \mu_B = \mu_C \qquad H_1: \text{at least one mean differs}$$

- **One-way analysis of variance** (ANOVA) tests $H_0$ with a single test
- It works for any number of groups

> [!QUESTION] Does rejecting $H_0$ tell me which fertiliser is best?
> No. It tells you the means are not all equal. Naming which pair differs takes a separate comparison.

Note:
State the hypotheses carefully. The null says all three true averages are equal. The alternative is only that at least one differs, not that all of them do. ANOVA answers this in one go, so there is one chance of a false alarm instead of three. Flag here that a significant result names no winner; we come back to that among the mistakes.

### Two sources of variation {#two-sources book=s-the-idea video=two-sources}

```mermaid
xychart-beta
  title "Twelve plants (bars) and their group means (line)"
  x-axis ["A1", "A2", "A3", "A4", "B1", "B2", "B3", "B4", "C1", "C2", "C3", "C4"]
  y-axis "Height in cm" 0 --> 18
  bar [10, 12, 11, 13, 14, 16, 15, 15, 9, 11, 10, 8]
  line [11.5, 11.5, 11.5, 11.5, 15, 15, 15, 15, 9.5, 9.5, 9.5, 9.5]
```

- **Between groups:** how far each group mean sits from the overall mean
- **Within groups:** how far each plant sits from its own group mean

Note:
Point at the chart. The steps in the line are the between-group variation: the group means sit at different heights. The bars wobbling around each step are the within-group variation: plants on the same fertiliser still differ. Within-group variation exists whatever the fertiliser does, so it is the yardstick. If the steps dwarf the wobble, the means are further apart than noise explains; if the two are similar, the gap looks like the same noise.

### The conditions {#conditions book=s-the-idea video=conditions}

The test relies on three conditions:

- Plants within each group are measured **independently**
- Heights within each group are **roughly normal**
- The **spread is roughly the same** in every group

> [!WARNING]
> If one group is far more spread out than the others, "the within-group noise" is no longer one number, and the F test loses its footing.

Note:
These three conditions are what the worked example takes for granted. Independence means one plant's height tells you nothing about another's. Normality is about the shape inside each group. Equal spread is what lets us pool all the within-group wobble into one yardstick. Before you trust an F test at work, look at the spread in each group.

## The formulas

### Means and sums of squares {#sums-of-squares book=s-the-formulas-you-need video=formulas}

$k$ groups, $n_j$ observations in group $j$, $N$ in total; $\bar x_j$ is group $j$'s mean and $\bar x$ the grand mean.

$$\text{SSB} = \sum_{j=1}^{k} n_j(\bar x_j - \bar x)^2$$

$$\text{SSW} = \sum_{j=1}^{k}\sum_{i=1}^{n_j} (x_{ij} - \bar x_j)^2$$

- SSB: group means against the grand mean, weighted by group size
- SSW: each observation against its own group mean

Note:
Two sums of squares, one for each source of variation. The between-group sum squares each group mean's gap from the grand mean and weights it by the group size, so a big group counts more. The within-group sum squares each observation's gap from its own group mean. Both are sums of squared gaps, the same building block as the variance.

### The F ratio {#f-ratio book=s-the-formulas-you-need video=formulas}

Divide each sum of squares by its degrees of freedom, then take the ratio:

$$F = \frac{\text{SSB}/(k-1)}{\text{SSW}/(N-k)}$$

- A large $F$ is evidence against $H_0$
- Compare $F$ with an F table for $(k-1,\ N-k)$ degrees of freedom

> [!QUESTION] Where do $k-1$ and $N-k$ come from?
> Deviations from a mean add to zero. Each group loses one free value, leaving $N-k$; the group means lose one more, leaving $k-1$.

Note:
The two divided sums are called mean squares. Dividing by the degrees of freedom puts both on the same scale, so that when the null is true they estimate the same plant-to-plant variance and the ratio sits near 1. We use a ratio rather than a difference because a ratio ignores units: measure in millimetres and both sums grow a hundredfold, but F stays put. How large is large enough comes from an F table, the same way you read a t table. The degrees of freedom follow the same logic as dividing a sample variance by n minus 1.

# The gardener, worked in full

Five steps from raw heights to a decision.

Note:
Next we put the gardener's twelve heights through the formulas, one step at a time. Keep the numbers on the board as we go.

## Computing F

### Step 1: the data and the group means {#data book=s-a-worked-example video=worked-between}

| Fertiliser A | Fertiliser B | Fertiliser C |
|---|---|---|
| 10, 12, 11, 13 | 14, 16, 15, 15 | 9, 11, 10, 8 |

```mermaid
xychart-beta
  title "Group means (bars) and grand mean of 12 cm (line)"
  x-axis ["A", "B", "C"]
  y-axis "Mean height in cm" 0 --> 16
  bar [11.5, 15, 9.5]
  line [12, 12, 12]
```

$\bar x_A = 46/4 = 11.5$, $\bar x_B = 60/4 = 15$, $\bar x_C = 38/4 = 9.5$, and $\bar x = 144/12 = 12$.

Note:
Step one is the means. Group totals are 46, 60, and 38, so the group means are 11.5, 15, and 9.5. All twelve plants together total 144, so the grand mean is 12. The chart shows how far each bar sits from the grand-mean line. Those gaps, minus 0.5, plus 3, and minus 2.5, are what the between-group sum squares.

### Steps 2 and 3: the two sums of squares {#ssb-ssw book=s-a-worked-example video=worked-within}

$$\text{SSB} = 4(-0.5)^2 + 4(3)^2 + 4(-2.5)^2 = 1 + 36 + 25 = 62$$

- Group A deviations from 11.5: $-1.5, 0.5, -0.5, 1.5$; squares sum to 5
- Group B gives 2, and group C gives 5

$$\text{SSW} = 5 + 2 + 5 = 12$$

Note:
For the between-group sum, square each gap from the grand mean and multiply by the group size of 4. That gives 1, 36, and 25, for a total of 62. For the within-group sum, take each plant's gap from its own group mean. Group A's plants sit 1.5 below, 0.5 above, 0.5 below, and 1.5 above, and the squares add to 5. The same arithmetic gives 2 for B and 5 for C, so the within-group sum is 12.

### Steps 4 and 5: the ANOVA table and the decision {#anova-table book=s-a-worked-example video=anova-table}

| Source | SS | df | MS | F |
|---|---|---|---|---|
| Between groups | 62 | 2 | 31.00 | 23.25 |
| Within groups | 12 | 9 | 1.33 | |
| Total | 74 | 11 | | |

```mermaid
xychart-beta
  title "F distribution, 2 and 9 df: 5% cut-off at 4.26"
  x-axis "F" [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6]
  y-axis "Density" 0 --> 1
  line [1, 0.56, 0.332, 0.206, 0.132, 0.088, 0.06, 0.042, 0.03, 0.022, 0.016, 0.012, 0.009]
```

Note:
With 3 groups and 12 plants, the degrees of freedom are 2 and 9. The mean squares are 62 over 2, which is 31, and 12 over 9, about 1.33. Their ratio is 23.25. The curve shows what F looks like when the null is true: almost all of it lies below 4.26, the 5 percent cut-off. The gardener's 23.25 is far off the right edge of this chart, so she rejects the null. The fertilisers don't all give the same average height.

### The total splits exactly in two {#total-split book=d-why-the-total-variation-splits-exactly-in-two}

```mermaid
pie title "Total sum of squares, 74"
  "Between groups" : 62
  "Within groups" : 12
```

- $\text{SST} = \text{SSB} + \text{SSW}$ for **any** grouped data
- The between-group share, $62/74 = 0.84$, is the model's $R^2$

> [!QUESTION] Is 62 + 12 = 74 a coincidence?
> No. Deviations from a group mean add to zero, so the cross terms vanish.

Note:
The table's total row is not a third calculation. The total variation of all twelve plants around the grand mean always splits into the between and within pieces, because each plant's deviations from its own group mean sum to zero and the cross terms cancel. The share explained by the groups, 84 percent here, is the same R squared you met with the fitted line. That is a first hint that ANOVA and regression are one idea.

## Reading the result

### When F is not significant {#not-significant book=d-a-second-example-unequal-groups-and-no-significant-result}

A teacher compares three revision methods with 5, 4, and 6 students:

| Source | SS | df | MS | F |
|---|---|---|---|---|
| Between methods | 63.33 | 2 | 31.67 | 1.32 |
| Within methods | 288 | 12 | 24.00 | |

- Means 68, 72, and 67; the 5% cut-off for 2 and 12 df is about 3.89
- $1.32 < 3.89$: no evidence of a difference

> [!QUESTION] So the methods are equally good?
> Not shown. With four to six students per group, only a large gap could have shown up.

Note:
Here is the other outcome. Practice papers beat group study by 5 marks, which sounds large. But students using the same method differ by up to 13 marks, so a 5-mark gap between small groups is well within what chance produces. F is 1.32, below the cut-off of 3.89. The honest summary is no evidence of a difference with this many students, which is not the same as no difference.

### Mistakes with the F test {#f-mistakes book=s-common-mistakes video=mistakes}

- **Significant F ≠ every group differs.** It says the means are not all equal
- **Non-significant F ≠ identical groups.** A small sample can hide a real gap
- **A raw gap means nothing alone.** 3.5 cm next to a spread of 1 cm differs from 3.5 cm next to 10 cm

> [!TIP]
> Report the group means and the within-group spread alongside F, so readers can judge the size of the effect.

Note:
These three mistakes come up in every review meeting where an ANOVA appears. A significant result says the means are not all equal and nothing more. A non-significant result is absence of evidence, not evidence of absence. And a gap between means is only large or small relative to the spread inside the groups, which is the whole reason ANOVA uses a ratio.

### Mistakes with regression weights {#coef-mistakes book=s-common-mistakes video=mistakes}

$\hat y = 60 + 2x_1 - 0.5x_2$, with $x_1$ weekly exercise hours and $x_2$ age in years.

- **Units set a weight's size.** Ten years move $\hat y$ by 5, as much as 2.5 hours of exercise
- **Weights depend on the other inputs.** Add or drop one, and all can change

> [!QUESTION] Can a weight change sign when I add an input?
> Yes. Rent on distance alone has slope $+0.40$. Add floor area and it becomes $-2.18$: farther flats are bigger.

Note:
Two traps when reading a regression. First, 0.5 looks small next to 2, but it is per year, and a ten-year gap moves the prediction by 5. Multiply each weight by a realistic change in its own input before you compare. Second, a weight answers a question with the other inputs held fixed. In a ten-flat rent example, distance alone looks like it raises rent, but only because distant flats are bigger. Hold area fixed and distance lowers rent.

# Summary

What to keep, and where it leads.

Note:
We close with the key ideas, the formulas to keep, and where the next session goes.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- A multiple regression fits **one weight per input**, others held fixed
- A category enters as **columns of 1s and 0s**
- One-way ANOVA tests several group means with **one F test**
- F compares **between-group** variation with **within-group** variation
- A significant F says the means are not all equal; it names no pair

Note:
Five lines to take away. The regression weight is an effect with the other inputs held fixed. Categories enter as indicator columns, which is what links regression to group comparisons. ANOVA replaces a pile of pairwise tests with one, and it works by judging the gap between group means against the noise inside the groups.

### Formulas to remember {#formulas-summary book=s-the-formulas-you-need}

$$\text{SSB} = \sum_j n_j(\bar x_j - \bar x)^2, \qquad \text{SSW} = \sum_j\sum_i (x_{ij} - \bar x_j)^2$$

$$F = \frac{\text{SSB}/(k-1)}{\text{SSW}/(N-k)}, \qquad \text{SST} = \text{SSB} + \text{SSW}$$

| Situation | Tool |
|---|---|
| Two group means | Two-sample test |
| Three or more group means | One-way ANOVA |
| Several inputs, numeric or categorical | Multiple regression |

Note:
These are the formulas you need for a hand calculation. Remember the shape of F: between over within, each divided by its degrees of freedom. The small table is the decision guide: two groups, use the two-sample test; three or more, use ANOVA; several inputs of any kind, use multiple regression, which contains the other two.

### What comes next {#whats-next}

- **Next session in this chapter:** every input as a column in one matrix, and a proof that ANOVA **is** regression on indicator columns
- **Next chapter:** the linear model wants a response that is continuous and roughly normal
- Counts and yes-or-no answers are neither, and they need **generalised linear models**

> [!KEY]
> ANOVA doesn't resemble regression. It is regression, fitted to group indicators.

Note:
Two threads continue from here. The undergraduate session writes all inputs as one matrix and shows that a regression on fertiliser indicators gives exactly the F of 23.25 we computed by hand. The next chapter tackles responses this model handles badly, such as a count of defects or whether a customer churned. End by asking the room for one comparison at work where they ran several pairwise tests and could have run one.
