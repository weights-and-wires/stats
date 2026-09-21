---
tier: school
minutes: 13
sources:
  - "12.pdf ch. 1"
  - "Weiss ch. 14"
questions:
  - q: "A scatter plot shows points climbing steadily from the bottom left to the top right of the graph. Is the correlation positive, negative, or zero, and roughly how large is $|r|$?"
    a: "Positive, because both variables increase together. If the points sit close to a straight line, $|r|$ is close to 1. If the climb is visible but the points scatter widely around the trend, $|r|$ is a moderate positive value such as 0.5 to 0.7. You read the sign from the direction of the tilt and the size from how tightly the points hug a line."
  - q: "You compute $r = -0.9$ between hours spent playing video games and marks scored on a test. A newspaper reports that video games cause lower marks. What is missing from that claim?"
    a: "Correlation only measures how tightly two variables move together in a straight line, and it carries no information about which variable, if either, causes the other. Students who play more games might also sleep less, and the lost sleep could be the real cause of lower marks. Ruling out other explanations needs a designed experiment, not a correlation coefficient computed from observed data."
  - q: "Why does Spearman's rank correlation give a sensible answer on a dataset where Pearson's $r$ is badly thrown off by one extreme value?"
    a: "Spearman's coefficient first replaces every value with its rank, so a single extreme observation becomes only the highest or lowest rank, worth the same as any other rank in the arithmetic. Pearson's $r$ uses the actual values, and one very large or very small number can swing the sums enough to change $r$'s size or even its sign. Ranking trades the exact size of an effect for resistance to that kind of distortion."
  - q: "Can two variables have $r = 0$ and still be strongly related? Give the shape of a relationship where this happens."
    a: "Yes. Pearson's $r$ measures only straight-line association. Two variables related by a symmetric curve, such as $y$ rising then falling as $x$ increases (a U-shape or an upside-down U), can have $r$ close to 0 even though knowing $x$ tells you a great deal about $y$. The scatter plot shows the curve; the number $r$ misses it entirely."
---

A geography teacher notices that classes with more rainfall in a season also
tend to report higher crop yields that year. Some years buck the trend, but
the pattern is there across many years of records. Before reaching for any
formula, plotting rainfall against yield on a graph shows the pattern in a
way a table of numbers never could. This chapter gives you the number that
goes with that picture.

## The idea

Start by plotting one variable on each axis. Every student, city, or year in
your data becomes one dot, placed at its value on the horizontal axis and its
value on the vertical axis. The shape the dots make tells you almost
everything you need before you calculate anything.

- If the dots drift from the bottom left to the top right, both variables
  tend to rise together. This is a **positive correlation**.
- If the dots drift from the top left to the bottom right, one variable tends
  to rise as the other falls. This is a **negative correlation**.
- If the dots form a shapeless cloud with no visible tilt, the two variables
  show **no linear correlation**.

```demo
{ "id": "correlation-scatter", "caption": "Move the correlation slider and watch how tightly the cloud of points hugs a line, then find a value of r that still hides a curve or an outlier." }
```

The scatter plot tells you the shape. Karl Pearson's coefficient, written
$r$, turns the shape into a single number. It always falls between $-1$ and
$1$. A value of $r = 1$ means every point sits exactly on a rising straight
line. A value of $r = -1$ means every point sits exactly on a falling
straight line. A value of $r = 0$ means there is no straight-line trend at
all, though as the last check-yourself question shows, it does not mean the
variables are unrelated.

Real data never sits exactly on a line, so real values of $r$ sit strictly
between $-1$ and $1$. As a rough guide, $|r|$ above 0.7 counts as a strong
linear relationship, between 0.3 and 0.7 as moderate, and below 0.3 as weak,
though what counts as strong depends on the subject.

### When ranks are more honest than values

Pearson's $r$ works on the actual numbers, which makes it sensitive to one
unusually large or small value and to relationships that curve rather than
run in a straight line. **Spearman's rank correlation** sidesteps both
problems: replace every value in each variable by its rank (1 for the
smallest, 2 for the next, and so on), and compute the same kind of
coefficient on the ranks instead of the raw numbers. Use it when your data
are already ranks, such as positions in a competition, or when a handful of
extreme values would otherwise dominate the calculation.

## The formulas you need

Write $x_1,\dots,x_n$ and $y_1,\dots,y_n$ for the $n$ paired observations,
with means $\bar x$ and $\bar y$. Write $d_x = x - \bar x$ and
$d_y = y - \bar y$ for the deviations of each value from its own mean.

Karl Pearson's coefficient of correlation:

$$r = \frac{\sum d_x d_y}{\sqrt{\sum d_x^2 \sum d_y^2}}$$

Every term is something you compute from your table: $\sum d_x d_y$ pairs up
each observation's two deviations and multiplies them, $\sum d_x^2$ and
$\sum d_y^2$ measure how spread out each variable is on its own.

Spearman's rank correlation, where $d$ is the difference between the two
ranks given to the same individual and $n$ is the number of pairs:

$$r_s = 1 - \frac{6\sum d^2}{n(n^2-1)}$$

Both coefficients obey the same range, $-1 \le r \le 1$ and
$-1 \le r_s \le 1$, with the same reading at each end.

## A worked example

Eight students report their hours of study last week ($x$) and their score
out of 50 on a test ($y$).

| Student | $x$ | $y$ | $d_x = x - \bar x$ | $d_y = y - \bar y$ | $d_x d_y$ | $d_x^2$ | $d_y^2$ |
|---|---|---|---|---|---|---|---|
| 1 | 4 | 20 | $-2$ | $-6$ | 12 | 4 | 36 |
| 2 | 6 | 28 | 0 | 2 | 0 | 0 | 4 |
| 3 | 8 | 32 | 2 | 6 | 12 | 4 | 36 |
| 4 | 5 | 22 | $-1$ | $-4$ | 4 | 1 | 16 |
| 5 | 7 | 30 | 1 | 4 | 4 | 1 | 16 |
| 6 | 9 | 35 | 3 | 9 | 27 | 9 | 81 |
| 7 | 3 | 15 | $-3$ | $-11$ | 33 | 9 | 121 |
| 8 | 6 | 26 | 0 | 0 | 0 | 0 | 0 |
| **Sum** | 48 | 208 | 0 | 0 | **92** | **28** | **310** |

**Step 1.** Find the means: $\bar x = 48/8 = 6$ and $\bar y = 208/8 = 26$.

**Step 2.** Fill in $d_x$ and $d_y$ for each student, as in the table, and
check both columns sum to 0. That check catches most arithmetic slips.

**Step 3.** Compute the three sums the formula needs:
$\sum d_x d_y = 92$, $\sum d_x^2 = 28$, $\sum d_y^2 = 310$.

**Step 4.** Substitute into the formula:

$$r = \frac{92}{\sqrt{28 \times 310}} = \frac{92}{\sqrt{8680}} = \frac{92}{93.17} \approx 0.99$$

An $r$ this close to 1 says that, in this group of eight students, hours of
study and test score sit almost exactly on a rising straight line. It does
not say that studying more caused the higher scores, only that the two moved
together this closely for these eight students.

## Common mistakes

- **Reading a strong $r$ as proof of cause and effect.** A high $r$ says two
  variables move together, not that one drives the other. Ice-cream sales and
  drowning deaths both rise in summer and fall in winter, giving them a
  strong positive correlation, but nobody eating an ice cream is at greater
  risk of drowning. Warmer weather drives both.
- **Trusting $r = 0$ to mean unrelated.** Pearson's $r$ only catches straight-line
  patterns. A variable that rises and then falls as the other increases can
  produce $r$ near 0 while remaining strongly, predictably related.
- **Letting one outlier decide the answer.** Because $r$ uses the actual
  values, a single unusually large or small observation can pull it a long
  way from what the rest of the data shows. Plot the points before you trust
  the number.
- **Using Pearson's $r$ on ranked or ordinal data.** Positions in a race or
  ratings on a five-point scale are ranks, not measurements on an even scale,
  and Spearman's coefficient is the honest tool for them.
- **Reporting $r$ without the scatter plot.** The same value of $r$ can come
  from a clean straight-line trend, from a curve with a few outliers forcing
  a false straight-line reading, or from two separate clusters of points. The
  picture and the number answer different parts of the question.

## Stepping up

This tier gave you $r$ as a ratio of sums over deviations and told you to
trust the range $-1$ to $1$ without saying where either comes from. The
undergraduate tier defines correlation for random variables rather than for
a fixed table of numbers, as $\rho = \operatorname{Cov}(X,Y)/(\sigma_X\sigma_Y)$,
and proves the bound $|\rho|\le 1$ from a general inequality about how any
two quantities with a spread can relate to each other. It also explains
precisely when $\rho = 0$ still permits a strong relationship, using the
same idea behind the "$r=0$ but related" mistake above, and shows why running
the same survey twice gives two different values of $r$ even when nothing in
the world has changed.
