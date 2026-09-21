---
tier: school
minutes: 15
sources:
  - "12.pdf ch. 10"
  - "Weiss ch. 15–16"
questions:
  - q: "A gardener tests three fertilisers on four plants each and finds the group means are 11.5, 15, and 9.5 cm. Why can't you conclude the fertilisers differ by looking at those three numbers alone?"
    a: "Three numbers computed from four plants each will almost never come out exactly equal, even if all three fertilisers are identical, because each plant's height varies for reasons that have nothing to do with fertiliser. The question is whether the gap between the group means is bigger than that ordinary plant-to-plant variation would produce on its own. Answering it needs the within-group variation as a yardstick, which is what the ANOVA table supplies."
  - q: "In an ANOVA table, what does a large F ratio tell you, and what does a small one tell you?"
    a: "F compares the variation between the group means to the variation within the groups. A large F means the groups are spread out further from each other than plants within a single group are spread out from their own group's mean, which is evidence the groups genuinely differ. A small F means the between-group spread looks like the same kind of random wobble you see within a group, so the data give no reason to think the fertilisers differ."
  - q: "A study of four diets finds a regression equation $\\hat y = 60 + 2x_1 - 0.5x_2$, where $x_1$ is hours of exercise per week and $x_2$ is age in years. A gym instructor reads this as 'age barely matters, since 0.5 is a small number.' What is wrong with that reading?"
    a: "The size of a coefficient depends on the units of its input, so 0.5 per year of age is not directly comparable to 2 per hour of exercise. A ten-year age gap moves the prediction by 5, which is more than two and a half hours of exercise would move it. You have to multiply each coefficient by a realistic change in its own input before comparing the impact of two predictors, not compare the raw coefficients."
  - q: "Why does adding a second predictor to a regression change the coefficient on the first predictor, even if the first predictor's relationship with the response hasn't changed?"
    a: "A coefficient in a multiple regression measures the effect of one input while the other inputs are held fixed, not the effect of that input on its own. If the two predictors are correlated with each other, some of what looked like the first predictor's effect in a one-predictor model was really standing in for the second predictor. Adding the second predictor reassigns that shared credit, which moves the first coefficient even though nothing about the underlying relationship changed."
---

A gardener wants to know whether three fertilisers make a real difference to
how tall tomato plants grow, so she gives each fertiliser to four plants and
measures their heights after a month. The three groups come out with
different average heights. The question this chapter answers is how she can
tell whether that gap is a real effect of the fertiliser or the ordinary
variation you would see between any four plants, fertiliser or not.

## The idea

Start with the case of a single input, because the machinery scales up from
there.

A regression line with one predictor, from an earlier chapter, fits a
straight line through a scatter of points. A **multiple regression** does the
same job with several predictors at once: instead of one slope, it finds one
weight per input, chosen so that the weighted sum of the inputs comes as close
as possible to the response, across every point in the data. If $\hat y$ is
the predicted response and $x_1, x_2, \dots, x_p$ are the inputs, the fitted
equation looks like $\hat y = b_0 + b_1 x_1 + b_2 x_2 + \dots + b_p x_p$, and
each weight $b_k$ is read as the change in $\hat y$ for a one-unit change in
$x_k$, with every other input held fixed. This chapter does not derive how the
weights are found. It only asks you to trust that a computer finds the
weights that make the fitted values fit the data as closely as possible, in
the same sense a single fitted line does.

A categorical input, such as which fertiliser a plant received, joins a
multiple regression as a set of **indicator variables**: one column of 1s and
0s per category, marking which category each row belongs to. That turns
"compare three groups" into "estimate three weights inside one regression",
which is exactly why comparing several groups and fitting several predictors
end up being the same calculation. The rest of this tier works that
comparison out in full, because it is the case a school course tests.

### Comparing more than two groups

Suppose the gardener's three groups (fertiliser A, B, and C) really do have
different underlying average heights, called $\mu_A$, $\mu_B$, and $\mu_C$.
She wants to test

$$H_0: \mu_A = \mu_B = \mu_C \qquad \text{against} \qquad H_1: \text{at least one mean differs}$$

A two-sample test compares one pair of groups at a time. With three groups
that means three separate tests, and with ten groups it means forty-five, each
one carrying its own chance of a false alarm. **One-way analysis of variance**
(ANOVA) answers the question with a single test, by comparing two sources of
variation in the data at once.

**Between-group variation** is how far each group's own mean sits from the
overall mean of all the plants. If the fertilisers genuinely differ, the group
means should sit far apart from the grand mean.

**Within-group variation** is how much the individual plants inside one group
vary around their own group's mean. This variation exists no matter what the
fertiliser does. It is the baseline noise the between-group variation has to
be judged against.

The test compares these two. If the between-group variation is large next to
the within-group variation, the group means are further apart than ordinary
plant-to-plant noise would explain, and you have evidence the fertilisers
differ. If the two are comparable in size, the gap between the group means
looks like the same noise you see inside a group, and the data give no reason
to reject $H_0$.

This test relies on three conditions, which the worked example below takes for
granted:

- The plants within each group are measured independently of one another.
- The heights within each group are roughly normally distributed.
- The spread of heights is roughly the same in every group, so that "the
  within-group noise" is one number rather than three different ones.

## The formulas you need

Write $k$ for the number of groups, $n_j$ for the number of observations in
group $j$, and $N$ for the total number of observations across all groups.

The mean of group $j$, over its observations $x_{1j}, \dots, x_{n_j j}$:

$$\bar x_j = \frac{1}{n_j}\sum_{i=1}^{n_j} x_{ij}$$

The grand mean, over all $N$ observations:

$$\bar x = \frac{1}{N}\sum_{j=1}^{k}\sum_{i=1}^{n_j} x_{ij}$$

The **between-group sum of squares**, measuring how far the group means sit
from the grand mean, weighted by group size:

$$\text{SSB} = \sum_{j=1}^{k} n_j(\bar x_j - \bar x)^2$$

The **within-group sum of squares**, measuring how far individual
observations sit from their own group's mean:

$$\text{SSW} = \sum_{j=1}^{k}\sum_{i=1}^{n_j} (x_{ij} - \bar x_j)^2$$

The **F ratio**, comparing the two, each divided by its own degrees of freedom
($k - 1$ for between-group, $N - k$ for within-group):

$$F = \frac{\text{SSB}/(k-1)}{\text{SSW}/(N-k)}$$

A large $F$ is evidence against $H_0$. How large is large enough is read off
an F distribution table for $(k-1, N-k)$ degrees of freedom, the same way a
$t$ table is read for a $t$-test.

For a multiple regression with predictors $x_1, \dots, x_p$, the fitted
equation, with each weight $b_k$ estimated from the data:

$$\hat y = b_0 + b_1 x_1 + \dots + b_p x_p$$

## A worked example

The gardener measures four plants per fertiliser, in centimetres.

| Fertiliser A | Fertiliser B | Fertiliser C |
|---|---|---|
| 10, 12, 11, 13 | 14, 16, 15, 15 | 9, 11, 10, 8 |

**Step 1: group means and grand mean.**

$$\bar x_A = \frac{46}{4} = 11.5, \qquad \bar x_B = \frac{60}{4} = 15, \qquad \bar x_C = \frac{38}{4} = 9.5$$

$$\bar x = \frac{46 + 60 + 38}{12} = \frac{144}{12} = 12$$

**Step 2: between-group sum of squares.** With $n_j = 4$ for every group:

$$\text{SSB} = 4(11.5-12)^2 + 4(15-12)^2 + 4(9.5-12)^2 = 4(0.25) + 4(9) + 4(6.25) = 1 + 36 + 25 = 62$$

**Step 3: within-group sum of squares.** For group A, the deviations from 11.5
are $-1.5, 0.5, -0.5, 1.5$, which square to $2.25, 0.25, 0.25, 2.25$, summing
to 5. The same arithmetic gives 2 for group B and 5 for group C, so:

$$\text{SSW} = 5 + 2 + 5 = 12$$

**Step 4: degrees of freedom, mean squares, and F.** Here $k = 3$ and
$N = 12$, so the between-group degrees of freedom is $k - 1 = 2$ and the
within-group degrees of freedom is $N - k = 9$.

| Source | SS | df | MS | F |
|---|---|---|---|---|
| Between groups | 62 | 2 | 31.00 | 23.25 |
| Within groups | 12 | 9 | 1.33 | |
| Total | 74 | 11 | | |

$$F = \frac{62/2}{12/9} = \frac{31.00}{1.33} = 23.25$$

**Step 5: read the result.** The critical value for an F distribution with 2
and 9 degrees of freedom at the 5% level is about 4.26. Since 23.25 is far
above 4.26, the gardener rejects $H_0$: the three fertilisers do not produce
the same average plant height.

## Common mistakes

- **Reading a significant F as "every group differs from every other group."**
  ANOVA's F test only tells you that the three means are not all equal. It
  does not say which pair differs, which needs a further, separate comparison
  between specific pairs of groups.
- **Treating a non-significant F as proof the groups are identical.** Failing
  to find evidence of a difference is not evidence there is no difference. A
  small sample can hide a real gap between group means inside its within-group
  noise.
- **Ignoring the within-group variation.** A gap of 3.5 cm between two group
  means means something different next to a within-group spread of 1 cm than
  next to a spread of 10 cm. The raw gap between means, on its own, answers
  nothing.
- **Comparing regression coefficients across inputs measured in different
  units.** A coefficient's size depends on the scale of its own input, so the
  weight on age in years and the weight on income in thousands of rupees are
  not comparable only because one number is bigger than the other.
- **Forgetting that a coefficient's meaning depends on which other inputs are
  in the model.** Adding or removing a predictor can change every other
  coefficient, because each one is measuring an effect with the remaining
  inputs held fixed, not an effect in isolation.

## Stepping up

This tier told you to divide the between-group variation by the within-group
variation and call the ratio $F$, without saying why that particular ratio has
an F distribution, and it treated multiple regression and one-way ANOVA as two
separate recipes that happen to look similar. The undergraduate tier removes
both gaps at once. It writes every input, continuous or categorical, as a
column in one matrix, and shows that fitting a regression to a matrix whose
columns are group indicators produces exactly the F ratio this tier computed
by hand. ANOVA turns out not to resemble regression. It is regression, and
learning the matrix machinery behind one line-fit gives you both.
