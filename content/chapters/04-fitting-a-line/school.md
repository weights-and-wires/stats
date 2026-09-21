---
tier: school
minutes: 14
sources:
  - "12.pdf ch. 2"
  - "Weiss ch. 14"
questions:
  - q: "For the study-hours example, the fitted line is marks = 43.57 + 3.76 × hours. A student studies for 5.5 hours, the average in the sample. What mark does the line predict, and why is that not a coincidence?"
    a: "The line predicts 43.57 + 3.76 × 5.5 = 64.25 marks, which is exactly the average mark in the sample. The least squares line always passes through the point $(\\bar x, \\bar y)$, because the formula for the intercept, $a = \\bar y - b\\bar x$, is built to force it there. Predicting at the average of $x$ always returns the average of $y$."
  - q: "Why do the line predicting y from x and the line predicting x from y come out different, even though they use the same data?"
    a: "Each line minimises a different quantity. The line for predicting $y$ from $x$ minimises the sum of squared vertical gaps, and the line for predicting $x$ from $y$ minimises the sum of squared horizontal gaps. Minimising one does not minimise the other unless every point sits exactly on a single line, which is why the two lines coincide only when $r = \\pm 1$."
  - q: "The study-hours example has R² = 0.988. A classmate says this means 98.8% of students' marks can be predicted exactly. What is wrong with that reading?"
    a: "R² is the fraction of the variation in marks across students that the line accounts for, not the fraction of students it predicts exactly. A value of 0.988 says the line captures almost all of the spread in this sample's marks, but every student still has a residual, and the residual for a new student could be larger than any residual seen so far. R² describes the fit overall, not a guarantee about one person."
  - q: "A line is fitted on students who studied between 2 and 9 hours a week. A classmate uses it to predict the marks of a student who studies 20 hours a week. What is wrong with that?"
    a: "The line was fitted only on the pattern between 2 and 9 hours, and nothing in the data says the same straight-line relationship continues past 9 hours. A relationship that is close to linear over the observed range can flatten, bend, or reverse outside it — a student cannot keep gaining 3.76 marks per extra hour forever, since marks are capped at 100. Predicting outside the range you fitted is extrapolation, and it is a guess about a range you never measured."
---

A teacher has each student's weekly study hours and their marks on the last
test. Fifty pairs of numbers do not answer the question a teacher actually
has, which is: if a particular student studies for six hours next week, what
mark should they expect? Correlation can say the two numbers move together
tightly. It cannot answer the teacher's question, because it never produces a
number. This chapter builds the tool that does.

## The idea

Picture the marks plotted against study hours, one dot per student. The dots
roughly climb from lower left to upper right, but no straight edge passes
through all of them. The job is to draw the single straight line that best
represents the climb, so that given any hours value you can read a predicted
mark straight off it.

A line is written $y = a + bx$. Here $b$ is the **slope**: the number of
extra marks the line predicts for one extra hour of study. The number $a$ is
the **intercept**: the mark the line predicts at zero hours of study, which
is a well-defined point on the line even if no real student studied zero
hours.

### Choosing the line

Infinitely many lines pass near the dots. Least squares chooses among them by
a rule you can state plainly: for a candidate line, measure the vertical gap
between the line and every dot, square each gap, and add the squares up. The
best line is the one candidate line that makes this total as small as
possible.

Squaring matters for two reasons. It stops gaps above the line from
cancelling gaps below it, since a squared number is never negative. It also
punishes a large gap far more than several small ones, so the chosen line
leans towards passing close to every point rather than exactly through a few
and far from the rest.

```demo
{ "id": "least-squares-line", "caption": "Drag the points and watch the fitted line, the residuals, and R² move with them." }
```

### Two lines, not one

The line above predicts $y$ from $x$: marks from hours. You could equally
well ask the reverse question, predicting hours from marks, and minimising
horizontal gaps instead of vertical ones. That produces a different line,
because a small vertical gap and a small horizontal gap at the same point are
not the same thing. Call the slope of the first line $b_{yx}$ and the slope
of the second $b_{xy}$. The two slopes are connected to the correlation
coefficient $r$ by $b_{yx}\,b_{xy} = r^2$, which is exactly $1$ when every
point lies on one line and shrinks as the scatter widens. Use the $y$-on-$x$
line only for predicting $y$, never for predicting $x$.

### Residuals and R²

For any one student, the **residual** is the gap between their real mark and
the mark the line predicted for their hours: residual = actual $-$
predicted. A positive residual means the student scored above the line, a
negative one below it. A good line has residuals scattered evenly above and
below, with no student left far out on their own.

**R²** answers a different question: across every student, what fraction of
the up-and-down variation in marks does the line account for? R² sits
between 0 and 1. A value near 1 means the line explains almost all of the
spread in marks; a value near 0 means hours studied barely explains the
spread at all, and most of the variation is coming from somewhere else.

### The trap of extrapolation

The line is trustworthy only across the range of hours you actually
measured. Stretching it beyond that range assumes the same straight-line
pattern keeps going, and nothing in the data supports that assumption.

## The formulas you need

Write $x_1,\dots,x_n$ and $y_1,\dots,y_n$ for the $n$ pairs, $\bar x$ and
$\bar y$ for their means, and define two sums:

$$S_{xx} = \sum_{i=1}^n (x_i - \bar x)^2, \qquad S_{xy} = \sum_{i=1}^n (x_i - \bar x)(y_i - \bar y)$$

The slope and intercept of the least squares line:

$$b = \frac{S_{xy}}{S_{xx}}, \qquad a = \bar y - b\bar x$$

The predicted value for a given $x$, and the residual at a point where you
also have the real $y$:

$$\hat y = a + bx, \qquad \text{residual} = y - \hat y$$

The fraction of variation explained, where $S_{yy} = \sum_i (y_i - \bar y)^2$
plays the same role for $y$ that $S_{xx}$ plays for $x$:

$$R^2 = \frac{S_{xy}^2}{S_{xx}\,S_{yy}}$$

## A worked example

Eight students report their weekly study hours and their marks out of 100 on
the last test.

| Student | Hours ($x$) | Marks ($y$) |
|---|---|---|
| 1 | 2 | 50 |
| 2 | 3 | 55 |
| 3 | 4 | 59 |
| 4 | 5 | 64 |
| 5 | 6 | 66 |
| 6 | 7 | 70 |
| 7 | 8 | 72 |
| 8 | 9 | 78 |

**Step 1.** Find the means. $\sum x_i = 44$ and $\sum y_i = 514$, so
$\bar x = 44/8 = 5.5$ and $\bar y = 514/8 = 64.25$.

**Step 2.** Find $S_{xx}$ and $S_{xy}$ from the deviations $(x_i - \bar x)$
and $(y_i - \bar y)$. Working through all eight students and adding the
results gives

$$S_{xx} = 42, \qquad S_{xy} = 158$$

**Step 3.** Compute the slope and intercept.

$$b = \frac{158}{42} \approx 3.76, \qquad a = 64.25 - 3.76 \times 5.5 \approx 43.57$$

So the fitted line is $\hat y = 43.57 + 3.76x$.

**Step 4.** Predict and check a residual. For student 8, who studied 9
hours, the line predicts $\hat y = 43.57 + 3.76 \times 9 \approx 77.41$. That
student actually scored 78, so their residual is $78 - 77.41 = 0.59$ marks —
the line under-predicted them by a little over half a mark.

**Step 5.** Compute R². With $S_{yy} = 601.5$,

$$R^2 = \frac{158^2}{42 \times 601.5} = \frac{24{,}964}{25{,}263} \approx 0.988$$

**What it means.** Each extra hour of study is associated with about 3.76
more marks in this group of students, and the line accounts for about 98.8%
of the spread in their marks. It does not guarantee that any one new student
who studies for, say, 6.5 hours will score exactly 68.

## Common mistakes

- **Extrapolating beyond the data.** The line was fitted on 2 to 9 hours a
  week. Using it to predict marks at 20 hours assumes the pattern keeps
  climbing in a straight line indefinitely, which cannot be right once marks
  approach 100.
- **Reading the slope as the strength of the relationship.** The slope
  depends on the units of $x$ and $y$: measuring hours in minutes instead of
  hours would multiply $b$ by $1/60$ without changing how well the line fits.
  R² and $r$, not $b$, measure how tightly the points cling to the line.
- **Using the wrong line for the wrong direction.** The line built to
  predict marks from hours is not the line to use for predicting hours from
  marks. Swapping the direction needs the other regression line.
- **Treating a good fit as proof of cause.** A high R² says hours and marks
  move together closely in this sample. It says nothing about whether
  studying more caused the higher marks, as opposed to, for instance, more
  motivated students both studying more and scoring higher.

## Stepping up

This tier told you to minimise the sum of squared gaps and handed you the
formulas for $b$ and $a$ without showing where they come from. It also
treated the eight marks as fixed numbers, with no account of the ordinary
messiness that would make a ninth student's mark come out a little different
from what the line predicts even if hours studied were identical. The
undergraduate tier supplies both. It derives $b$ and $a$ by calculus, builds
that messiness into the model as a random error term attached to every
student, and uses it to show precisely how much the slope you compute would
wobble if you drew a different sample of students — which is the fact
"regression to the mean" turns out to follow from.
