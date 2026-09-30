---
tier: school
minutes: 13
sources:
  - title: "OpenIntro Statistics, sections 6.3 and 6.4 (chi-square goodness of fit and two-way tables)"
    url: "https://www.openintro.org/book/os/"
  - title: "MIT 18.05 Introduction to Probability and Statistics, reading 19: null hypothesis significance testing III (chi-square tests)"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class19-prep_pdf/"
  - title: "Penn State STAT 500 Applied Statistics, lesson 8: chi-square test for independence"
    url: "https://online.stat.psu.edu/stat500/Lesson08.html"
  - title: "Cambridge Part IB Statistics lecture notes (Weber), chapters on goodness of fit and contingency tables"
    url: "http://www.statslab.cam.ac.uk/~rrw1/stats/Sa4.pdf"
---

## The die from the core, carried to a verdict

The core tier's idea section rolled a suspect die 60 times and got the counts
6, 13, 11, 7, 15, and 8. It never finished the test. Here it is, step by step.

A fair die predicts $E = 60/6 = 10$ rolls for every face. The following table
lays out each face's contribution.

| Face | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Observed $O$ | 6 | 13 | 11 | 7 | 15 | 8 |
| $O - E$ | $-4$ | 3 | 1 | $-3$ | 5 | $-2$ |
| $(O-E)^2/E$ | 1.6 | 0.9 | 0.1 | 0.9 | 2.5 | 0.4 |

Adding the last row gives $\chi^2 = 6.4$. There are $k = 6$ faces, so
$df = 6 - 1 = 5$. The 5% cutoff for 5 degrees of freedom is 11.07. Since
$6.4 < 11.07$, the counts are consistent with a fair die.

The $p$-value is about 0.27. A fair die rolled 60 times produces a spread at
least this uneven about 27 times in 100. The face that looked worst, 5 with
15 rolls, is the kind of thing that happens.

This does not prove the die is fair. Sixty rolls is a small sample, and a
die that lands on 5 slightly more often, say 20% of the time instead of
16.7%, would usually pass this test too. To catch a small bias you need many
more rolls. The previous chapter, [Optimal tests](/book/19-optimal-tests),
calls this the power of the test.

## A genetics cross, and a fit too good to be true

Gregor Mendel's pea experiments are the most famous use of goodness of fit.
Cross two plants that each carry one dominant and one recessive copy of two
genes, one for seed shape and one for seed colour. The theory of independent
inheritance predicts four kinds of offspring in the ratio $9:3:3:1$.

Suppose a modern cross gives 800 seeds. The ratio $9:3:3:1$ has
$9 + 3 + 3 + 1 = 16$ parts, so the probabilities are $9/16$, $3/16$, $3/16$,
and $1/16$, and the expected counts are $800 \times 9/16 = 450$, then 150,
150, and 50. The following table sets out the calculation.

| Seed type | Round yellow | Round green | Wrinkled yellow | Wrinkled green |
|---|---|---|---|---|
| Observed | 470 | 148 | 139 | 43 |
| Expected | 450 | 150 | 150 | 50 |
| $(O-E)^2/E$ | 0.889 | 0.027 | 0.807 | 0.980 |

The total is $\chi^2 = 2.70$ on $df = 4 - 1 = 3$. The 5% cutoff is 7.81, so the
data fit the theory comfortably, with a $p$-value of about 0.44.

Here is the twist. In 1936, the statistician R. A. Fisher went back to Mendel's
published results and pooled the chi-square statistics from many of his
experiments. The pooled statistic was far *smaller* than chance would
produce. Real data wobble, and the chi-square statistic measures the wobble.
A value close to zero again and again, across many experiments, is itself
unlikely, in the same way that a die that landed on each face exactly 10 times in 60 rolls
would be suspicious. Nobody knows for sure why Mendel's numbers fit so well.
Suggestions range from an assistant who knew what was expected to honest
unconscious choices about when to stop counting. The lesson is that a
chi-square statistic can be surprising in either direction, even though the
usual test only looks at the large side.

## Why the formula divides by the expected count

The formula $\sum (O-E)^2/E$ looks arbitrary until you ask what each piece
does.

**Why square the gap?** Some gaps are positive and some negative, and across
all categories they always add to zero, because both the observed and the
expected counts add to $n$. Squaring makes every gap count as disagreement.

**Why divide by $E$?** A gap of 10 means different things in different
places. If you expected 1000 and saw 1010, nothing is odd. If you expected 20
and saw 30, something may be. Counts have a natural wobble, and the wobble is
larger when the expected count is larger. For a count in one box, the typical
size of the chance wobble is about $\sqrt E$. So

$$\frac{O - E}{\sqrt E}$$

measures the gap in units of its own natural wobble, like the $Z$ score of a
sample mean. Squaring that gives $(O-E)^2/E$. Pearson's statistic adds up
squared $Z$-like scores, one per box.

**Why a chi-square distribution?** A chi-square distribution with $m$ degrees
of freedom is what you get when you add up the squares of $m$ independent
standard normal numbers. The box-by-box scores are roughly normal when the
expected counts are large enough, which is where the rule "every $E$ at least
5" comes from.

**Why $k - 1$ and not $k$?** The scores are not quite independent. Once you
know the counts in $k - 1$ boxes, the last box is fixed, because the counts
must add to $n$. Only $k - 1$ of them are free to wobble, and each free wobble
is one degree of freedom. The independence test's $(r-1)(c-1)$ comes from the
same counting, done on the rows and columns of a table.

## Two-by-two tables and comparing two proportions

The smallest two-way table has two rows and two columns. It is also the most
common in practice, because it compares a yes-or-no outcome between two
groups.

A coaching centre claims its students pass an entrance exam more often. A
survey of 220 candidates gives the following table.

| | Passed | Failed | Row total |
|---|---|---|---|
| Coached | 78 | 42 | 120 |
| Not coached | 50 | 50 | 100 |
| Column total | 128 | 92 | 220 |

The expected counts from $R_iC_j/n$ are
$120 \times 128/220 = 69.82$, then $50.18$, $58.18$, and $41.82$. The four
contributions are

$$\frac{(78-69.82)^2}{69.82} + \frac{(42-50.18)^2}{50.18} + \frac{(50-58.18)^2}{58.18} + \frac{(50-41.82)^2}{41.82} = 0.959 + 1.334 + 1.151 + 1.601 = 5.04$$

A $2 \times 2$ table has $df = (2-1)(2-1) = 1$, and the 5% cutoff is 3.84. Since
$5.04 > 3.84$, pass rates differ between the groups. The coached pass rate is
$78/120 = 65\%$, and the uncoached rate is $50/100 = 50\%$.

You may have met the same comparison as a two-proportion $Z$ test. Pool the
pass rate, $\hat p = 128/220 = 0.582$, and compute

$$Z = \frac{0.65 - 0.50}{\sqrt{0.582 \times 0.418 \times \left(\frac{1}{120} + \frac{1}{100}\right)}} = \frac{0.15}{0.0668} = 2.246$$

Then $Z^2 = 5.04$, exactly the chi-square statistic. This is no coincidence.
A chi-square distribution with 1 degree of freedom is the square of one
standard normal, and the 3.84 cutoff is $1.96^2$. The two tests are the same
test. The $Z$ version has one advantage: it can be one-sided, if only an
improvement from coaching was of interest before the data came in.

Two cautions apply to this example. The survey shows that coached students
passed more often. It does not show that coaching caused it, because students
who pay for coaching may differ in other ways. And the size of the gap, 15
percentage points, matters more than the size of $\chi^2$, for a reason the
last section makes precise.

## Try it yourself

A city transport office surveys 150 commuters about how they travel to work.

| Area | Bus | Metro | Two-wheeler | Row total |
|---|---|---|---|---|
| North | 30 | 25 | 25 | 80 |
| South | 15 | 35 | 20 | 70 |
| Column total | 45 | 60 | 45 | 150 |

Test at the 5% level whether the choice of travel mode is independent of the
area. Find the expected counts, the statistic, the degrees of freedom, and
the verdict. Then say which cells drive the result.

Work it out before you read the answer.

**Answer.** The expected counts are $80 \times 45/150 = 24$,
$80 \times 60/150 = 32$, and $24$ for the North row, and $21$, $28$, and $21$
for the South row. Every expected count is above 5. The contributions are
$36/24 = 1.500$, $49/32 = 1.531$, $1/24 = 0.042$, $36/21 = 1.714$,
$49/28 = 1.750$, and $1/21 = 0.048$, which add to $\chi^2 = 6.58$. The degrees
of freedom are $(2-1)(3-1) = 2$, and the cutoff is 5.99. Since
$6.58 > 5.99$, travel mode and area are related. The bus and metro cells
carry almost all of the statistic: North commuters take the bus more than
independence predicts, and South commuters take the metro more. The
two-wheeler column contributes almost nothing.

## Traps the formula hides

These go beyond the core tier's list of mistakes.

**The same percentages can be significant or not, depending on $n$.** Multiply
every count in the coaching table by 10. The pass rates are still 65% and
50%, but $\chi^2$ becomes 50.4, ten times larger. Pearson's statistic grows in
proportion to the sample size when the proportions stay fixed. A huge survey
makes a trivial difference significant, and a small one can miss a large
difference. Always report the proportions alongside the test.

**The test only rejects on the large side.** You reject when $\chi^2$ is large,
never when it is small, because a large value is what disagreement with the
null looks like. The Mendel story shows that a very small value can still be
worth a second look, but it is not a rejection of the null.

**Merging categories to rescue small expected counts changes the question.** If
a category's expected count is below 5, the usual fix is to merge it with a
neighbour, such as "3 or more accidents" instead of separate boxes for 3, 4,
and 5. Decide the merging from the expected counts, never from the observed
ones, and remember that the degrees of freedom fall by one for each box you
lose.

**A significant result does not say where the difference is.** Look at the
individual contributions, as in the exercise. The largest ones point to the
cells that differ most from independence. The undergraduate tier turns this
into the Pearson residual $(O-E)/\sqrt E$, which keeps the sign and so tells
you the direction as well.

## Further reading

- [OpenIntro Statistics](https://www.openintro.org/book/os/), sections 6.3
  and 6.4, free to download. Goodness of fit and two-way tables with many
  real datasets and exercises at this level.
- [MIT 18.05, reading 19](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class19-prep_pdf/)
  covers chi-square tests for goodness of fit and homogeneity, with a
  clear account of degrees of freedom.
- [Penn State STAT 500, lesson 8](https://online.stat.psu.edu/stat500/Lesson08.html)
  covers the chi-square test of independence and, in section 8.2, the
  $2 \times 2$ table as a test of two independent proportions.
- [Weber's Cambridge Part IB Statistics notes](http://www.statslab.cam.ac.uk/~rrw1/stats/Sa4.pdf)
  derive the goodness-of-fit and contingency table tests from the likelihood.
  They are a good preview of the undergraduate tier.
