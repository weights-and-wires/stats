---
tier: school
minutes: 16
sources:
  - title: "NCERT Statistics for Economics, class 11, chapter 6: Correlation"
    url: "https://ncert.nic.in/textbook/pdf/kest106.pdf"
  - title: "OpenIntro Statistics, 4th edition, chapter 8"
    url: "https://www.openintro.org/book/os/"
  - title: "Anscombe (1973), Graphs in statistical analysis, The American Statistician"
    url: "https://www.jstor.org/stable/2682899"
  - title: "Robinson (1950), Ecological correlations and the behavior of individuals"
    url: "https://doi.org/10.2307/2087176"
---

## Why the formula multiplies deviations

Pearson's formula looks arbitrary until you see what each piece does. Draw a
horizontal line through $\bar y$ and a vertical line through $\bar x$ on the
scatter plot. The lines cut the plot into four boxes, and the box a point
falls in fixes the sign of its product $d_x d_y$:

- Top right: the point is above average on both variables, so $d_x > 0$ and
  $d_y > 0$, and the product $d_x d_y$ is positive.
- Bottom left: below average on both, so $d_x < 0$ and $d_y < 0$, and the
  product is again positive.
- Top left and bottom right: above average on one variable and below on the
  other, so the product is negative.

The sum $\sum d_x d_y$ is a vote. Points in the top-right and bottom-left boxes
vote for a rising pattern, points in the other two boxes vote for a falling
one, and a point far from the centre casts a bigger vote than a point near it.
When the votes roughly cancel, the sum is near 0 and there is no straight-line
tilt.

The sum alone has two defects. It grows with the number of points, and it
depends on the units: measure heights in centimetres instead of metres and
$\sum d_x d_y$ becomes 100 times larger. Dividing by
$\sqrt{\sum d_x^2 \sum d_y^2}$ repairs both, because that denominator also
grows with $n$ and carries the same units as the numerator. What is left is a
pure number.

There is a second way to read the same formula. Divide each deviation by its
variable's standard deviation, which turns every value into a $z$-score: the
number of standard deviations it sits from its mean. Then $r$ is the average of
the products of the paired $z$-scores,

$$r = \frac{1}{n}\sum z_x z_y, \qquad z_x = \frac{x - \bar x}{\sigma_x}, \quad z_y = \frac{y - \bar y}{\sigma_y},$$

where $\sigma_x$ and $\sigma_y$ are the standard deviations computed with
divisor $n$, as your class 11 textbook computes them. A $z$-score has no
units, so neither does $r$.

This also explains the property your textbook states without proof: $r$ does
not change when you change the origin or the scale of either variable. Replace
every $x$ by $u = (x - A)/h$ with $h > 0$. Each deviation $d_x$ becomes
$d_x/h$, so the numerator and the denominator both pick up the factor $1/h$,
and it cancels. If $h$ is negative, the numerator changes sign while the
square root in the denominator does not, so $r$ flips sign and keeps its size.

## A second example: large numbers and assumed means

A shopkeeper records the day's highest temperature and the units of
electricity the shop used, for eight summer days.

| Day | Temperature $x$ (°C) | Units $y$ |
|---|---|---|
| 1 | 31 | 1240 |
| 2 | 33 | 1260 |
| 3 | 34 | 1330 |
| 4 | 35 | 1280 |
| 5 | 36 | 1290 |
| 6 | 38 | 1400 |
| 7 | 39 | 1370 |
| 8 | 36 | 1350 |

The means are $\bar x = 282/8 = 35.25$ and $\bar y = 10{,}520/8 = 1315$.
Deviations like $-4.25$ and $-75$ are awkward to square by hand, so use the
change-of-origin-and-scale property from the preceding section. Take an assumed mean
$A = 35$ for temperature and $C = 1300$ for units, and divide the units by
$h = 10$:

$$u = x - 35, \qquad v = \frac{y - 1300}{10}$$

| Day | $u$ | $v$ | $uv$ | $u^2$ | $v^2$ |
|---|---|---|---|---|---|
| 1 | $-4$ | $-6$ | 24 | 16 | 36 |
| 2 | $-2$ | $-4$ | 8 | 4 | 16 |
| 3 | $-1$ | 3 | $-3$ | 1 | 9 |
| 4 | 0 | $-2$ | 0 | 0 | 4 |
| 5 | 1 | $-1$ | $-1$ | 1 | 1 |
| 6 | 3 | 10 | 30 | 9 | 100 |
| 7 | 4 | 7 | 28 | 16 | 49 |
| 8 | 1 | 5 | 5 | 1 | 25 |
| **Sum** | **2** | **12** | **91** | **48** | **240** |

Because $u$ and $v$ are measured from assumed means rather than true means,
their sums are not 0. The version of Pearson's formula that allows for this is

$$r = \frac{n\sum uv - \sum u \sum v}{\sqrt{n\sum u^2 - \left(\sum u\right)^2}\;\sqrt{n\sum v^2 - \left(\sum v\right)^2}}$$

Substitute the column totals:

$$r = \frac{8(91) - (2)(12)}{\sqrt{8(48) - 2^2}\;\sqrt{8(240) - 12^2}} = \frac{704}{\sqrt{380}\,\sqrt{1776}} = \frac{704}{19.49 \times 42.14} \approx 0.86$$

The correlation of $u$ and $v$ is the correlation of temperature and units, so
$r \approx 0.86$: hotter days went with higher electricity use, strongly but
not perfectly. Day 3, for instance, was cooler than day 4 but used more
electricity.

## A third example: judges, ranks, and ties

Two judges rank eight dancers from 1 (best) to 8.

| Dancer | P | Q | R | S | T | U | V | W |
|---|---|---|---|---|---|---|---|---|
| Judge 1 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| Judge 2 | 2 | 1 | 4 | 3 | 6 | 8 | 5 | 7 |
| $d$ | $-1$ | 1 | $-1$ | 1 | $-1$ | $-2$ | 2 | 1 |
| $d^2$ | 1 | 1 | 1 | 1 | 1 | 4 | 4 | 1 |

So $\sum d^2 = 14$ and $n = 8$, and Spearman's formula gives

$$r_s = 1 - \frac{6 \times 14}{8(64 - 1)} = 1 - \frac{84}{504} \approx 0.83$$

The judges agree closely, swapping only neighbours apart from dancers U and V.

Why does the formula have that shape? When there are no ties, the ranks in
each column are the numbers $1, 2, \dots, n$ in some order, so their mean and
spread are fixed in advance. Pearson's $r$ computed on the ranks then
simplifies algebraically to $1 - 6\sum d^2 / (n(n^2-1))$. The number
$n(n^2-1)/6$ is the value $\sum d^2$ takes on average when the two judges'
orders are unrelated, so the formula compares the judges' actual disagreement
with the disagreement of random guessing. When $\sum d^2$ equals that average,
$r_s = 0$. When one judge reverses the other's order exactly, $\sum d^2$ is
twice the average and $r_s = -1$.

Ties break that argument, because the ranks are no longer $1, 2, \dots, n$.
Suppose seven students have these marks in mathematics ($x$) and physics ($y$),
ranked with 1 for the highest mark.

| Student | $x$ | Rank of $x$ | $y$ | Rank of $y$ | $d$ | $d^2$ |
|---|---|---|---|---|---|---|
| 1 | 72 | 4 | 68 | 5 | $-1$ | 1 |
| 2 | 65 | 5.5 | 60 | 6.5 | $-1$ | 1 |
| 3 | 80 | 2 | 75 | 2 | 0 | 0 |
| 4 | 65 | 5.5 | 70 | 4 | 1.5 | 2.25 |
| 5 | 90 | 1 | 85 | 1 | 0 | 0 |
| 6 | 58 | 7 | 60 | 6.5 | 0.5 | 0.25 |
| 7 | 75 | 3 | 72 | 3 | 0 | 0 |

Students 2 and 4 share the mathematics mark 65, which would have taken ranks 5
and 6, so each gets the average, 5.5. Students 2 and 6 share 60 in physics and
each gets 6.5. The total is $\sum d^2 = 4.5$.

Your textbook's rule adds a correction of $(m^3 - m)/12$ to $\sum d^2$ for
every group of $m$ tied values. Here there are two ties, each with $m = 2$, so
the correction is $2 \times (8 - 2)/12 = 1$:

$$r_s = 1 - \frac{6(4.5 + 1)}{7(49 - 1)} = 1 - \frac{33}{336} \approx 0.90$$

Without the correction you get $1 - 27/336 \approx 0.92$. The correction is a
textbook convention. The exact value with ties is Pearson's $r$ computed on the
averaged ranks, about $0.918$, and here the uncorrected figure happens to be
closer to it. An examination expects the corrected formula.

## Try it yourself

Five pairs of values are $(1, 2)$, $(2, 4)$, $(3, 5)$, $(4, 4)$, and $(5, 5)$.

1. Compute Pearson's $r$.
2. Replace every $y$ by $10y + 50$ and say what happens to $r$ without
   recomputing.
3. Go back to the original data and replace the last pair $(5, 5)$ by
   $(5, 0)$. Compute $r$ again.

**Answers.**

1. The means are $\bar x = 3$ and $\bar y = 4$. The deviations are
   $d_x = -2, -1, 0, 1, 2$ and $d_y = -2, 0, 1, 0, 1$. Then
   $\sum d_x d_y = 4 + 0 + 0 + 0 + 2 = 6$, $\sum d_x^2 = 10$, and
   $\sum d_y^2 = 6$, so $r = 6/\sqrt{60} \approx 0.77$.
2. Nothing. Multiplying by a positive number and adding a constant is a change
   of scale and origin, so $r$ stays at $0.77$.
3. The mean of $y$ drops to 3 and the deviations become $d_y = -1, 1, 2, 1, -3$.
   Then $\sum d_x d_y = 2 - 1 + 0 + 1 - 6 = -4$ and $\sum d_y^2 = 16$, so
   $r = -4/\sqrt{160} \approx -0.32$. Changing one of five points turned a
   strong positive correlation into a weak negative one.

## When a correct correlation still misleads

The common mistakes in the core section are about misreading $r$. The traps
in this section are subtler: $r$ is computed correctly and describes the data
correctly, yet it answers a different question from the one you are asking.

**Restricted range.** A college admits students on an entrance score and
later compares the score with first-year grades, marked out of 10. Suppose
twelve applicants would have scored as follows.

| Score | 52 | 55 | 58 | 60 | 63 | 65 | 68 | 70 | 72 | 75 | 78 | 80 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Grade | 5.1 | 5.8 | 5.4 | 6.3 | 6.0 | 6.9 | 7.0 | 7.4 | 6.6 | 7.3 | 7.6 | 6.9 |

Across all twelve, the correlation is about $0.86$. The college admits only
the six who scored 68 or more, and among those six the correlation drops to
about $0.17$. Nothing about the test changed. Cutting away the lower
half of the range removed most of the variation the test was good at
explaining. A weak correlation inside a selected group says little about the
full population.

**Hidden groups.** Two question papers are sat by two groups of five
students. On each paper, students who took longer made fewer errors, and the
correlation between time taken and errors is $-0.8$ within each group. The
second paper is longer and harder, so its students both take more time and
make more errors overall. The following table gives time in tens of minutes
and the number of errors.

| Paper A time | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Paper A errors | 9 | 10 | 7 | 8 | 6 |
| **Paper B time** | 6 | 7 | 8 | 9 | 10 |
| **Paper B errors** | 15 | 16 | 13 | 14 | 12 |

Put all ten students on one scatter plot and the correlation becomes $+0.62$. Both numbers are correct, and they answer different
questions: the pooled one compares students across papers, and the
within-group one compares students on the same paper.

**Averages instead of individuals.** In 1950, the sociologist W. S. Robinson
showed that correlations between state averages in the United States could be
far stronger than the same correlation measured person by person, and could
even differ in sign. Averaging removes the variation between individuals, and
that variation is what weakens a correlation. A correlation between district
averages of income and exam results tells you about districts, not students.

**Same $r$, different pictures.** The statistician Francis Anscombe built four
small datasets with the same means, the same standard deviations, and the same
correlation, about $0.82$. One is a fair straight-line cloud. One is a smooth
curve. One is a perfect line spoiled by a single outlier. One has every point
at the same $x$ except one far-off point that creates the whole correlation.
Always draw the plot.

## Where correlation earns its keep

A farmer grows two crops. Each crop's yield varies from year to year with a
standard deviation of 10 quintals. The variation of the total harvest depends
on how the two yields move together. For two quantities with standard
deviations $\sigma_x$ and $\sigma_y$ and correlation $r$, the variance of their
sum is

$$\sigma_{x+y}^2 = \sigma_x^2 + \sigma_y^2 + 2r\sigma_x\sigma_y$$

With $r = 0.5$, which would happen if both crops like the same weather,
$\sigma_{x+y}^2 = 100 + 100 + 100 = 300$, so the total has a standard
deviation of about 17.3 quintals. With $r = 0$ it is $\sqrt{200} \approx 14.1$.
With $r = -0.5$, one crop tending to do well when the other does badly, it is
$\sqrt{100} = 10$. Choosing crops, or investments, whose results are
negatively correlated makes the total steadier, and $r$ says by how much.

Examination boards use correlation to check reliability. If the same students
sit two versions of a test, a correlation of $0.9$ between their scores says
the test ranks students consistently, and $0.5$ says a mark depends heavily on
which version a student happened to get.

## Further reading

- [NCERT Statistics for Economics, class 11, chapter 6](https://ncert.nic.in/textbook/pdf/kest106.pdf).
  The school treatment of scatter diagrams, Karl Pearson's coefficient with
  the step-deviation method, and Spearman's coefficient with repeated ranks.
- [OpenIntro Statistics, chapter 8](https://www.openintro.org/book/os/).
  A free textbook whose correlation section has many real scatter plots and
  exercises on reading $r$ from a picture.
- [Anscombe, "Graphs in statistical analysis" (1973)](https://www.jstor.org/stable/2682899).
  The short paper behind the four datasets with the same correlation and very
  different shapes.
- [Robinson, "Ecological correlations and the behavior of individuals" (1950)](https://doi.org/10.2307/2087176).
  The classic warning that a correlation between group averages need not hold
  for the individuals inside the groups.
