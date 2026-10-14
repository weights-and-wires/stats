---
title: Design of experiments
subtitle: Randomise, replicate, block, and run every combination
notes: |
  Last time we split the variation in a table of yields. Today we go one step earlier and ask how to collect that table, so the split answers the question with as few plots as possible.
---

# Introduction

The same twelve plots can give a useless experiment or a sharp one.

Note:
This section sets up the farm problem, recalls the ANOVA facts we lean on, and lays out the route from Fisher's principles to factorial designs.

### Four fertilisers, three fields {#hook}

- One field on a slope, one by the river, one after potatoes
- If fertiliser A lands on the best soil, it wins for the wrong reason
- No analysis after the fact can separate fertiliser from field
- The fix happens before planting: in the **design**

> [!KEY]
> Design decides which comparisons the analysis can make, and how precisely.

Note:
Open with the farm, because every number today comes from it or from a chemistry lab. Stress the third bullet. Analysis of variance can only split variation that the layout keeps separate. If fertiliser and field are tangled in the layout, they stay tangled in the table. Design is the step that keeps them apart, and it costs nothing extra once you know how.

### What you already know {#already-know book=s-what-you-already-know}

- One-way ANOVA: split SST into between and within, test with $F$
- Two-way ANOVA: a second factor and, with replication, an interaction
- Random assignment makes treatment independent of everything about the units
- A contrast $\sum c_i\bar y_i$ with $\sum c_i = 0$ compares means

Note:
Four facts carry the talk. The first two come from the previous chapter, and today we reuse its sums of squares with new layouts. The third comes from the chapter on causal questions, and it is the reason randomisation appears in Fisher's list. The last is the language of factorial effects, every one of which is a contrast.

### The road ahead {#roadmap}

The talk builds from principles to factorial experiments.

```mermaid
flowchart LR
  P["Fisher's principles"] --> R["CRD and RBD"]
  R --> L["Latin square"]
  L --> E["Efficiency"]
  E --> M["Missing plots"]
  M --> F["2^k factorials and Yates"]
  F --> S["Summary"]
```

Note:
We state the three principles. We build the completely randomised and randomised block designs and see blocking rescue the fertiliser trial. The Latin square controls two directions at once. We measure what a design gained with an efficiency ratio, and recover from a lost plot. Then we change several factors at once and read their effects with Yates' algorithm.

# Principles and block designs

Note:
This section states Fisher's three principles and builds the two simplest layouts on them, then runs the fertiliser trial both ways.

### Fisher's three principles {#principles book=s-fisher-s-three-principles}

- **Replication**: each treatment on $r$ units, so you can estimate $\sigma^2$ and a mean has variance $\sigma^2/r$
- **Randomisation**: a chance device assigns treatments, so errors are independent of treatments
- **Local control**: compare treatments within blocks of alike units

> [!KEY]
> Replication and randomisation make the analysis valid. Local control makes it efficient.

Note:
Fisher worked these out at Rothamsted in the 1920s. Each principle does one job. Replication gives the error estimate that every test needs. Randomisation is what lets the F test ignore influences nobody measured, because a coin can't line up with soil quality. Local control doesn't change validity at all; it shrinks the error, which is why it gets its own word.

### Why not assign treatments by judgement? {#why-randomise book=s-fisher-s-three-principles}

- A careful agronomist might put the new fertiliser on "average" plots
- Their idea of average can track drainage, shade, or last year's crop
- A chance device can't track anything

> [!QUESTION] Isn't a systematic layout, like ABCD repeated, fair enough?
> It lines up with any gradient that repeats on the same spacing. Randomisation within each block removes that risk at no cost.

Note:
Expect this question from engineers, who like tidy layouts. The answer is that systematic layouts are fair only against patterns you can rule out, and the point of randomisation is protection against patterns you didn't think of. It costs nothing: you still use a block layout and shuffle within each block.

### The completely randomised design {#crd book=s-the-completely-randomised-design}

$$y_{ij} = \mu + \tau_i + \varepsilon_{ij}, \qquad \varepsilon_{ij} \sim N(0, \sigma^2)$$

- Assign $t$ treatments to $N$ units entirely at random
- Unequal replication allowed; error keeps $N - t$ degrees of freedom
- Right for homogeneous units, such as pots in a growth chamber
- On a varied field, all the soil variation lands in error

Note:
The CRD is one-way ANOVA with randomisation added. Its strengths are flexibility and the largest error degrees of freedom. Its weakness is that it has no way to remove known variation between units, so on a field with three very different strips, the error mean square swallows the strips. That sets up the block design on the next slide.

### The randomised block design {#rbd book=s-the-randomised-block-design}

$$y_{ij} = \mu + \tau_i + \beta_j + \varepsilon_{ij}$$

- $r$ blocks of $t$ alike units; randomise separately inside each block
- $\text{SSTr} = \sum_i T_i^2/r - \text{CF}$ and $\text{SSB} = \sum_j B_j^2/t - \text{CF}$, with $\text{CF} = G^2/(rt)$
- SSE by subtraction, on $(r-1)(t-1)$ degrees of freedom

Note:
Each field becomes a block of four plots, and the four fertilisers are shuffled within it. The model adds a block effect. The sums of squares follow the familiar total-squared-over-count recipe, and error comes by subtraction. Point out the error degrees of freedom: blocking spends r minus 1 of them, and the next slides show whether that buys anything.

### The fertiliser trial {#fertiliser-data book=s-the-randomised-block-design}

Yields in kilograms per plot, with fields as blocks:

| Field | A | B | C | D | $B_j$ |
|---|---|---|---|---|---|
| 1 | 20 | 24 | 27 | 21 | 92 |
| 2 | 17 | 22 | 23 | 18 | 80 |
| 3 | 23 | 26 | 31 | 24 | 104 |
| $T_i$ | 60 | 72 | 81 | 63 | 276 |

Note:
Read across a row: within every field, C is best and A is worst. Read down a column: field 3 beats field 2 for every fertiliser. Those are the two patterns the analysis must separate. The grand total is 276 over 12 plots, so the correction factor is 276 squared over 12, which is 6348.

### Where the variation goes {#rbd-anova book=s-the-randomised-block-design}

| Source | SS | df | MS | F |
|---|---|---|---|---|
| Fertilisers | 90 | 3 | 30 | 45.0 |
| Fields | 72 | 2 | 36 | 54.0 |
| Error | 4 | 6 | 0.667 | |

```mermaid
pie title "Total SS = 166"
  "Fertilisers" : 90
  "Fields" : 72
  "Error" : 4
```

Note:
The fertiliser F of 45 dwarfs the critical value 4.76, with p about 0.0002. The pie makes the point visually: the fields hold almost as much variation as the fertilisers, and the error is a sliver. That sliver is small only because the fields were taken out of it.

### Same numbers, no blocks {#same-data-crd book=s-the-randomised-block-design}

- Treat the twelve plots as a CRD: fields join the error
- $\text{SSE} = 72 + 4 = 76$ on 8 df, so $\text{MSE} = 9.5$
- $F = 30/9.5 = 3.16$, $p = 0.086$: not significant at 5%

> [!QUESTION] The yields didn't change. How can the conclusion change?
> The CRD analysis charges soil differences to error. A bigger error makes the same fertiliser differences look like noise.

Note:
This is the slide to slow down on. Nothing about the data changed. Only the analysis, which follows the design, changed. Under the CRD, 72 units of field variation are counted as noise, the error mean square jumps from 0.667 to 9.5, and the test loses the fertiliser effect entirely. Blocking removed the soil from the comparison.

# Two directions, efficiency, and lost plots

Note:
This section controls variation in two directions with the Latin square, puts a number on what blocking gained, and handles a lost plot.

### The Latin square layout {#latin-layout book=s-the-latin-square-design}

A $4 \times 4$ square: each treatment once in every row and column.

| | Col 1 | Col 2 | Col 3 | Col 4 |
|---|---|---|---|---|
| Row 1 | A | B | C | D |
| Row 2 | B | C | D | A |
| Row 3 | C | D | A | B |
| Row 4 | D | A | B | C |

> [!TIP]
> Randomise by permuting rows, columns, and treatment labels.

Note:
Use a Latin square when units vary in two directions, such as fertility down a slope and moisture across it, or operators and days in a factory. Every treatment meets every row and every column once, so both nuisance sources cancel out of treatment comparisons. The square shown is cyclic; in practice you randomise it before use.

### The Latin square model {#latin-model book=s-the-latin-square-design}

$$y_{ijk} = \mu + \rho_i + \gamma_j + \tau_k + \varepsilon_{ijk}$$

- Rows, columns, and treatments: $t - 1$ df each
- Error: $(t-1)(t-2)$ df
- A $3 \times 3$ square leaves only 2 error df

> [!QUESTION] Why must there be as many rows as treatments?
> Each row holds every treatment once, so a row has $t$ plots and the square has $t$ rows to replicate each treatment $t$ times.

Note:
The sums of squares come from row, column, and treatment totals exactly as in the block design. The cost is error degrees of freedom: three classifications each take t minus 1. For a 3 by 3 square only 2 remain, too few for a useful test, which is why small squares are replicated or avoided.

### What did blocking buy? {#efficiency-rbd book=s-efficiency-of-a-design}

$$E_{\text{RBD:CRD}} = \frac{(r-1)\,\text{MSB} + r(t-1)\,\text{MSE}}{(rt-1)\,\text{MSE}}$$

- Blocks rejoin the error; treatment df count as pure error
- Fertilisers: $E = (2 \times 36 + 9 \times 0.667)/(11 \times 0.667) = 10.6$
- A CRD would need about ten times the plots

Note:
The efficiency ratio asks what error mean square the same plots would have shown without blocks. Block variation would have joined the error, and the treatment degrees of freedom would have carried only error. For the fertiliser trial, the answer is 10.6: three fields used as blocks did the work of more than thirty replicates per fertiliser in a completely randomised design.

### Efficiency of a Latin square {#efficiency-lsd book=s-efficiency-of-a-design}

$$E_{\text{LSD:RBD}} = \frac{\text{MSC} + (t-1)\,\text{MSE}}{t\,\text{MSE}}, \qquad E_{\text{LSD:CRD}} = \frac{\text{MSR} + \text{MSC} + (t-1)\,\text{MSE}}{(t+1)\,\text{MSE}}$$

- The first treats rows as the blocks of an RBD
- The second drops both classifications

> [!QUESTION] Can efficiency come out below 1?
> Yes. If rows or columns differ less than plots within them, you spent degrees of freedom for nothing.

Note:
The same logic gives two ratios for the square. Compared with an RBD on rows, only the columns rejoin the error. Compared with a CRD, both do. An efficiency near 1 says the extra classification wasn't worth its degrees of freedom. It falls below 1 only when the row or column mean square comes out smaller than the error mean square.

### Filling a lost plot {#missing-formulas book=s-missing-plots}

Choose $x$ to minimise SSE. With $B$, $T$, $R$, $C$, $G$ the observed totals:

$$x_{\text{RBD}} = \frac{rB + tT - G}{(r-1)(t-1)}, \qquad x_{\text{LSD}} = \frac{t(R + C + T) - 2G}{(t-1)(t-2)}$$

- Then subtract one error df
- RBD: subtract bias $[B - (t-1)x]^2/[t(t-1)]$ from SSTr
- Latin square: bias $[G - R - C - (t-1)T]^2/[(t-1)(t-2)]^2$

Note:
A plot lost to flood or grazing breaks the balance the simple formulas need. The fix, due to Yates, fills the gap with the value that makes the error sum of squares as small as possible, so the filled value adds nothing to it. The analysis then needs two corrections: one fewer error degree of freedom, and a bias correction on the treatment sum of squares.

### Fertiliser C in field 2 is lost {#missing-example book=s-missing-plots}

- Observed totals: $B = 57$, $T = 58$, $G = 253$
- $x = (3 \times 57 + 4 \times 58 - 253)/6 = 25$ (the lost value was 23)
- Filled table: $\text{SSTr} = 107$, $\text{SSE} = 2$ on 5 df
- Bias $= (57 - 75)^2/12 = 27$, so corrected $\text{SSTr} = 80$

> [!QUESTION] Why not drop field 2 entirely?
> You'd throw away three good plots. The estimate keeps them and loses only one degree of freedom.

Note:
Work the arithmetic on the board. The estimate 25 is close to the true 23, but it is a least-squares guess, not data. Without the bias correction, the treatment sum of squares is 107, overstated by 27. Fitting the model by least squares to the 11 real plots gives exactly the corrected 80 and the same error of 2, which is the check that the shortcut is right.

# Factorial experiments

Note:
This section changes several factors in one experiment, defines main effects and interactions, and computes them all with Yates' algorithm.

### Why not one factor at a time? {#ofat book=s-factorial-experiments-at-two-levels}

- Vary temperature with catalyst fixed low, then catalyst with temperature fixed
- Each run informs only one comparison
- It never sees whether temperature's effect depends on the catalyst

> [!QUESTION] Isn't changing one thing at a time cleaner?
> Cleaner to read, but costlier and blind to interactions. In a factorial, every run informs every effect.

Note:
Most people's instinct is one factor at a time, because each comparison looks clean. The factorial design runs every combination. Each main-effect contrast then uses all the runs, half with a plus sign and half with a minus, so you get hidden replication for free, and you see interactions, which one-at-a-time designs can't.

### Effects in a two by two design {#two-by-two book=s-factorial-experiments-at-two-levels}

Runs $(1), a, b, ab$; each symbol is a total over $r$ replicates.

$$A = \frac{(ab - b) + (a - (1))}{2r}, \qquad AB = \frac{(ab - b) - (a - (1))}{2r}$$

- A: average change from raising A
- AB: half the gap between A's effect at high B and at low B
- In $2^k$: effect $= \text{contrast}/(r\,2^{k-1})$, $\text{SS} = \text{contrast}^2/(r\,2^k)$

Note:
Name runs by the letters of the factors set high, with (1) for all low. The main effect averages two simple effects of A, one at each level of B. The interaction is half their difference. The general formulas on the last bullet cover any number of factors, and the sign of a run in any contrast is the product of its factor signs.

### Yates' algorithm {#yates-steps book=s-yates-algorithm}

```mermaid
flowchart LR
  T["Run totals in standard order"] --> P1["Pass 1: pair sums, then pair differences"]
  P1 --> P2["Pass 2: repeat"]
  P2 --> P3["Pass k: repeat"]
  P3 --> C["Grand total, then contrasts A, B, AB, C, ..."]
```

Standard order: $(1), a, b, ab, c, ac, bc, abc$.

Blocks of four: split by the sign of ABC, which is then confounded with blocks.

Note:
Yates' algorithm finds all contrasts with one repeated operation. Write the totals in standard order. Each pass writes sums of successive pairs in the top half and differences, second minus first, in the bottom half. After k passes, the column holds the grand total and then every contrast in the same order as the runs. If a block holds only four runs, put a, b, c, and abc in one block: the ABC contrast then also measures the block difference, and every other effect stays clear.

### A chemical yield experiment {#chem-data book=s-a-worked-example}

Temperature (A), pressure (B), catalyst (C), $r = 2$:

| Run | $(1)$ | $a$ | $b$ | $ab$ | $c$ | $ac$ | $bc$ | $abc$ |
|---|---|---|---|---|---|---|---|---|
| Replicates | 18, 20 | 27, 29 | 19, 19 | 28, 30 | 20, 22 | 35, 37 | 21, 23 | 36, 38 |
| Total | 38 | 56 | 38 | 58 | 42 | 72 | 44 | 74 |

Note:
Before computing, ask the room to eyeball it. Every run with a in it is high. Runs with c and a together look especially high. Pressure seems to do little. Now let Yates' algorithm confirm or correct those impressions.

### Yates' passes {#chem-yates book=s-a-worked-example}

| Run | Total | (1) | (2) | (3) | Effect | Estimate | SS |
|---|---|---|---|---|---|---|---|
| $(1)$ | 38 | 94 | 190 | 422 | $I$ | | |
| $a$ | 56 | 96 | 232 | 98 | A | 12.25 | 600.25 |
| $b$ | 38 | 114 | 38 | 6 | B | 0.75 | 2.25 |
| $ab$ | 58 | 118 | 60 | 2 | AB | 0.25 | 0.25 |
| $c$ | 42 | 18 | 2 | 42 | C | 5.25 | 110.25 |
| $ac$ | 72 | 20 | 4 | 22 | AC | 2.75 | 30.25 |
| $bc$ | 44 | 30 | 2 | 2 | BC | 0.25 | 0.25 |
| $abc$ | 74 | 30 | 0 | -2 | ABC | -0.25 | 0.25 |

Note:
Walk one pass in detail: 38 plus 56 is 94, 38 plus 58 is 96, and so on, then 56 minus 38 is 18 in the bottom half. Each effect is the final contrast over 8, and each sum of squares is the contrast squared over 16. The replicate pairs give an error sum of squares of 14 on 8 degrees of freedom, so MSE is 1.75.

### Reading the interaction {#chem-interaction book=s-a-worked-example}

Mean yield against temperature: lower line catalyst low, upper line catalyst high.

```mermaid
xychart-beta
  title "Temperature effect at two catalyst levels"
  x-axis ["Low temperature", "High temperature"]
  y-axis "Mean yield (%)" 15 --> 40
  line [19, 28.5]
  line [21.5, 36.5]
```

- $F_A = 343$, $F_C = 63$, $F_{AC} = 17.3$; critical 5.32
- Temperature adds 9.5 (catalyst low) or 15 (catalyst high)

Note:
The lines aren't parallel, which is what an interaction looks like. Temperature helps at both catalyst levels, but much more with the catalyst high. The AC effect, 2.75, is half the gap between 15 and 9.5. B and the other interactions are far below the critical value. The recommendation: temperature and catalyst high, pressure wherever it is cheapest.

### When the designs mislead {#assumptions book=s-assumptions-and-when-they-fail}

- **Block-treatment interaction** inflates MSE and costs power
- **No randomisation within blocks**: a gradient can line up with a treatment
- **Unequal variances** hurt more than mild non-normality
- **Spillover** between plots breaks independence; use guard rows
- **Pooling interactions** into error is valid only if they're truly zero

> [!WARNING]
> An unreplicated $2^k$ has no pure error. Pooling is an assumption, not a fact.

Note:
Each design rests on these. The block model assumes a fertiliser helps equally in every field; if it doesn't, that interaction hides in the error. Unreplicated factorials are common in industry, and analysts pool high-order interactions into error. That is fine when the interactions are negligible and misleading when they aren't.

# Summary

Note:
This section collects the ideas, the formulas, and a guide for choosing a design, then points to what comes next.

### What to remember {#key-ideas}

- Randomise, replicate, and block: validity from the first two, precision from the third
- Blocking turned a non-significant trial ($p = 0.086$) into a clear one ($p = 0.0002$)
- Efficiency compares error mean squares across designs
- A lost plot costs one error df and a bias correction
- Factorials see interactions; Yates' algorithm finds every contrast

Note:
If the room keeps one line, make it the second: the same twelve numbers, two designs, two opposite conclusions. The efficiency ratio puts a number on that. The missing-plot technique is the tool that keeps a design usable after an accident. And factorial designs are how you study several factors without paying for each one separately.

### Formulas to remember {#formulas-recap}

| Object | Formula |
|---|---|
| RBD error df | $(r-1)(t-1)$ |
| Latin square error df | $(t-1)(t-2)$ |
| RBD efficiency | $[(r-1)\text{MSB} + r(t-1)\text{MSE}]/[(rt-1)\text{MSE}]$ |
| RBD missing plot | $(rB + tT - G)/[(r-1)(t-1)]$ |
| $2^k$ effect, SS | $\text{contrast}/(r\,2^{k-1})$, $\text{contrast}^2/(r\,2^k)$ |

Note:
Five lines cover most exam questions. Drill the degrees of freedom first, because every F test needs them. The efficiency formula and the missing-plot formula are the two that ISI and DU papers ask for by name. The factorial formulas follow from counting how many runs enter each contrast.

### Which design, when {#which-design}

A guide for choosing among today's designs.

```mermaid
flowchart TD
  Q["Are units alike?"] -->|yes| C["CRD"]
  Q -->|no| D["How many nuisance directions?"]
  D -->|one| R["RBD"]
  D -->|two, t levels each| L["Latin square"]
  C --> F["Several factors? Cross them: factorial"]
  R --> F
  L --> F
```

Note:
Start with the units. Homogeneous units call for a CRD. One nuisance source, such as field or day, calls for blocks. Two nuisance sources with as many levels as treatments call for a Latin square. Whatever the layout, if you have several factors, cross them in a factorial and put the combinations into that layout.

### What's next {#whats-next book=s-stepping-up}

- Next tier: every design as one linear model, read through its information matrix
- Blocks too small for every treatment, confounding, and fractions
- Split plots, response surfaces, and optimal designs
- Next undergraduate chapter, **Generalised linear models**: responses that are counts or yes-or-no

Note:
Today each design had its own recipe. The postgraduate tier replaces the recipes with one matrix that handles incomplete blocks, confounded and fractional factorials, and designs where one factor is too hard to change on every plot. At this level, the next chapter keeps one response per unit but drops the normal, constant-variance error that every F test today relied on.
