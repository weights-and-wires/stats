---
tier: school
minutes: 13
sources:
  - title: "NCERT Mathematics, class 11, chapter 13 (Statistics)"
    url: "https://ncert.nic.in/textbook/pdf/kemh113.pdf"
  - title: "OpenIntro Statistics, section 7.5 (ANOVA) and chapter 9 (multiple regression)"
    url: "https://www.openintro.org/book/os/"
  - title: "Penn State STAT 502 Analysis of Variance and Design of Experiments, course notes"
    url: "https://online.stat.psu.edu/stat502/"
  - title: "Penn State STAT 501 Regression Methods, course notes"
    url: "https://online.stat.psu.edu/stat501/"
---

The core tier built one complete ANOVA table for the gardener's three
fertilisers and described multiple regression in words. This page explains
why the table has the shape it has: why the total variation splits exactly
into two pieces, why you divide by those particular degrees of freedom, and
why the test uses a ratio rather than a difference. It then works a second
ANOVA with unequal group sizes and a result that is not significant, and a
regression with two inputs in which one coefficient changes sign once the
other input is added. A short exercise with its answer closes the page.

## Why the total variation splits exactly in two

The gardener's table had a third row the core tier did not explain: a total
sum of squares of 74, equal to $62 + 12$. That is not a coincidence of these
numbers. For any data split into groups,

$$\underbrace{\sum_{j}\sum_{i} (x_{ij} - \bar x)^2}_{\text{SST}} = \underbrace{\sum_{j} n_j(\bar x_j - \bar x)^2}_{\text{SSB}} + \underbrace{\sum_{j}\sum_{i} (x_{ij} - \bar x_j)^2}_{\text{SSW}}$$

Here is why. Each plant's distance from the grand mean breaks into two
steps: from the plant to its own group's mean, then from the group's mean to
the grand mean,

$$x_{ij} - \bar x = (x_{ij} - \bar x_j) + (\bar x_j - \bar x)$$

Square both sides with $(a + b)^2 = a^2 + 2ab + b^2$ and add over every plant.
The $a^2$ terms give SSW. The $b^2$ terms give SSB, because the same
$(\bar x_j - \bar x)^2$ appears once for each of the $n_j$ plants in group $j$.
The cross terms are $2(\bar x_j - \bar x)\sum_i (x_{ij} - \bar x_j)$ for each
group. The inner sum is the total of the deviations from a group's own mean,
and deviations from a mean always add to zero. So every cross term vanishes,
and the split is exact.

You met the same fact in class 11: the deviations of a data set from its own
mean sum to zero. Here it does all the work.

**Where the degrees of freedom come from.** SSW adds up $N$ squared
deviations, but within each group the deviations must sum to zero, so each
group loses one free value. That leaves $N - k$ free pieces of information.
SSB adds up $k$ group-mean deviations from the grand mean, weighted by group
size. They also satisfy one constraint, $\sum_j n_j(\bar x_j - \bar x) = 0$,
leaving $k - 1$. The total, $N - 1$, splits the same way: $11 = 2 + 9$ for the
gardener. This is the same reason the sample variance divides by $n - 1$.

**A little history.** Ronald Fisher developed this decomposition in the
1920s at Rothamsted, an agricultural research station in England, to judge
crop trials exactly like the gardener's. He had coined the word "variance"
in 1918, shortly before he went there. The letter $F$ was chosen later by
George Snedecor, in Fisher's honour.

## Why a ratio, and why those divisors

**A ratio does not care about units.** Measure the gardener's plants in
millimetres instead of centimetres and every sum of squares grows by a factor
of $100$. The difference $\text{MSB} - \text{MSW}$ would grow by 100 too, so
its size would depend on your ruler. The ratio $F = \text{MSB}/\text{MSW}$ is
unchanged. It stays at $23.25$.

**Each mean square estimates something.** MSW $= \text{SSW}/(N-k)$ pools the
spread inside the groups. It estimates the plant-to-plant variance, which you
can call $\sigma^2$, whether or not the fertilisers differ, because moving a
whole group up or down does not change the spread inside it. MSB
$= \text{SSB}/(k-1)$ is different. If $H_0$ is true, the group means differ
only by chance, and MSB also estimates $\sigma^2$. If $H_0$ is false, MSB
picks up the real gaps between groups as well and tends to be larger. The
undergraduate deep dive derives

$$\mathbb{E}[\text{MSB}] = \sigma^2 + \frac{\sum_j n_j(\mu_j - \mu)^2}{k - 1}$$

where $\mu$ is the weighted average of the true group means $\mu_j$. So under
$H_0$ the $F$ ratio compares two estimates of the same thing and sits near 1.
When it is far above 1, the extra piece is the likely reason. Dividing by the
degrees of freedom is what makes both mean squares estimate $\sigma^2$ on the
same scale.

**With two groups, $F$ is the square of $t$.** Take only fertilisers A and B.
Their means are $11.5$ and $15$, the grand mean is $13.25$, and

$$\text{SSB} = 4(11.5 - 13.25)^2 + 4(15 - 13.25)^2 = 24.5, \qquad \text{SSW} = 5 + 2 = 7$$

so $F = 24.5/(7/6) = 21$. The two-sample $t$ statistic with pooled variance
$s_p^2 = 7/6$ is

$$t = \frac{15 - 11.5}{\sqrt{\frac{7}{6}\left(\frac14 + \frac14\right)}} = \frac{3.5}{0.764} = 4.583$$

and $t^2 = 21$. ANOVA with two groups is the pooled $t$-test. It is not a
different test that happens to agree.

**A shortcut for hand calculation.** When the means are awkward fractions,
use group totals $T_j$ and the grand total $T$:

$$\text{SSB} = \sum_j \frac{T_j^2}{n_j} - \frac{T^2}{N}$$

This gives the same number with less rounding, and the next example uses it.

## A second example: unequal groups and no significant result

A teacher compares three revision methods. Five students use flashcards,
four use practice papers, and six use group study. Their test scores out of
100 are shown in the following table.

| Flashcards | Practice papers | Group study |
|---|---|---|
| 62, 70, 68, 75, 65 | 72, 66, 78, 72 | 64, 71, 60, 69, 73, 65 |

**Step 1: totals and means.** $T_1 = 340$, $T_2 = 288$, $T_3 = 402$, so the
means are $68$, $72$, and $67$. The grand total is $T = 1030$ over
$N = 15$ students.

**Step 2: SSB by the shortcut.**

$$\text{SSB} = \frac{340^2}{5} + \frac{288^2}{4} + \frac{402^2}{6} - \frac{1030^2}{15} = 23120 + 20736 + 26934 - 70726.67 = 63.33$$

**Step 3: SSW.** For flashcards, the deviations from 68 are
$-6, 2, 0, 7, -3$, whose squares sum to $98$. Practice papers give $72$ and
group study gives $118$. So $\text{SSW} = 98 + 72 + 118 = 288$.

**Step 4: the table.** With $k = 3$ and $N = 15$, the degrees of freedom are
$2$ and $12$. The following table collects the results.

| Source | SS | df | MS | F |
|---|---|---|---|---|
| Between methods | 63.33 | 2 | 31.67 | 1.32 |
| Within methods | 288 | 12 | 24.00 | |
| Total | 351.33 | 14 | | |

**Step 5: read it.** The 5% critical value of $F$ with 2 and 12 degrees of
freedom is about $3.89$. Since $1.32 < 3.89$, the teacher does not reject
$H_0$. Practice papers scored 5 marks above group study, which sounds large.
But students using the same method differ by up to 13 marks, so a 5-mark gap
between small groups is well within what chance produces.

This is not evidence that the methods are equally good. With four to six
students per group, only a large difference could have shown up. The honest
summary is "no evidence of a difference with this many students".

## A third example: a regression with two inputs

A student collects rents for ten flats in one city: rent in thousands of
rupees per month, floor area in square metres, and distance to the nearest
metro station in kilometres. A computer fits

$$\widehat{\text{rent}} = 3.56 + 0.263 \times \text{area} - 2.18 \times \text{distance}$$

with $R^2 = 0.98$.

**Reading the coefficients.** Among flats of the same area, each extra
kilometre from the metro lowers the predicted rent by about ₹2180 a month.
Among flats at the same distance, each extra square metre raises it by about
₹263. A 70 square metre flat 1 km from the metro is predicted at
$3.56 + 0.263(70) - 2.18(1) = 19.8$, about ₹19,800, and the same flat 4 km out
at about ₹13,200.

**The surprise.** Fit rent against distance alone, with no area in the model,
and the slope comes out as $+0.40$: farther flats look slightly dearer. The
reason is in the data. In this city the flats farther out are bigger, by
about 9.8 square metres per kilometre. With area left out, distance gets the
credit for the extra space, and $9.8 \times 0.263 = 2.58$ more than cancels
the within-area slope of $-2.18$. Indeed $-2.18 + 2.58 = 0.40$. The undergraduate deep dive proves
this bookkeeping holds exactly for every least-squares fit.

The lesson is the one the core tier stated as a common mistake, this time
with numbers. A coefficient answers the question "what happens when this input
changes and the others stay fixed", and the answer depends on which others
are in the model.

**Where $R^2$ comes from.** The fitted equation splits the total variation in
rent the same way ANOVA did: the part the equation explains plus the
leftover. $R^2$ is the explained share. For the gardener, $62/74 = 0.84$ is
the same quantity, computed from the ANOVA table.

## Try it yourself

Three groups of three plants are grown in different soils, with the
following heights in centimetres.

| Soil A | Soil B | Soil C |
|---|---|---|
| 4, 5, 6 | 7, 8, 9 | 5, 6, 7 |

1. Find the group means and the grand mean.
2. Compute SSB, SSW, and SST, and check that $\text{SST} = \text{SSB} + \text{SSW}$.
3. Build the ANOVA table and find $F$.
4. The 5% critical value for 2 and 6 degrees of freedom is $5.14$. What do
   you conclude?

Work it out before reading on.

**Answers.**

1. The means are $5$, $8$, and $6$, and the grand mean is $57/9 = 6.33$.
2. $\text{SSB} = \frac{15^2}{3} + \frac{24^2}{3} + \frac{18^2}{3} - \frac{57^2}{9} = 75 + 192 + 108 - 361 = 14$.
   Each group's deviations are $-1, 0, 1$, so $\text{SSW} = 2 + 2 + 2 = 6$.
   Directly, $\text{SST} = 20 = 14 + 6$.
3. $\text{MSB} = 14/2 = 7$ and $\text{MSW} = 6/6 = 1$, so $F = 7$.
4. $7 > 5.14$, so you reject $H_0$: the soils do not all give the same
   average height. Soil B looks best, but a separate pairwise comparison is
   needed to say which soils differ.

## Further reading

- [NCERT Mathematics, class 11, chapter 13](https://ncert.nic.in/textbook/pdf/kemh113.pdf).
  Deviations from the mean, variance, and standard deviation, the raw
  material of every sum of squares on this page.
- [OpenIntro Statistics](https://www.openintro.org/book/os/), section 7.5 and
  chapter 9. ANOVA with its conditions checked on real data, then multiple
  regression read from computer output.
- [Penn State STAT 502, Analysis of Variance and Design of Experiments](https://online.stat.psu.edu/stat502/).
  Free notes on the one-way $F$ test, the sums of squares, and the designs
  that ANOVA grew out of.
- [Penn State STAT 501, Regression Methods](https://online.stat.psu.edu/stat501/).
  Free notes on multiple regression, including how coefficients change when
  predictors are added.
