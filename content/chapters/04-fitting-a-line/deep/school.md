---
tier: school
minutes: 17
sources:
  - title: "OpenIntro Statistics, 4th edition, chapter 8: introduction to linear regression"
    url: "https://www.openintro.org/book/os/"
  - title: "Stanton (2001), Galton, Pearson, and the peas: a brief history of linear regression for statistics instructors"
    url: "https://jse.amstat.org/v9n3/stanton.html"
  - title: "Galton (1886), Regression towards mediocrity in hereditary stature"
    url: "https://www.jstor.org/stable/2841583"
  - title: "Anscombe (1973), Graphs in statistical analysis"
    url: "https://www.jstor.org/stable/2682899"
---

## Where the formulas come from, without calculus

The core section gave you $b = S_{xy}/S_{xx}$ and $a = \bar y - b\bar x$ as
rules. You can prove both with nothing more than completing the square, the
same algebra you use to find the vertex of a parabola.

**Step 1: the intercept.** Fix any slope $b$ for the moment, and write
$w_i = y_i - bx_i$ for what is left of each $y$ after the slope has done its
work. The total squared gap for the line $y = a + bx$ is
$\sum (w_i - a)^2$. Adding and subtracting the mean $\bar w$ inside the bracket
and expanding gives

$$\sum (w_i - a)^2 = \sum (w_i - \bar w)^2 + n(\bar w - a)^2,$$

because the cross term $2(\bar w - a)\sum(w_i - \bar w)$ is zero. The first
part does not involve $a$, and the second is smallest, at zero, when
$a = \bar w = \bar y - b\bar x$. Whatever slope you choose, the best intercept
puts the line through the point $(\bar x, \bar y)$. This is the same fact
[Summarising one variable](/book/02-summarising-one-variable) used for the
mean: the number that minimises the total squared distance to a list is the
list's mean.

**Step 2: the slope.** With $a = \bar y - b\bar x$, each gap becomes
$(y_i - \bar y) - b(x_i - \bar x)$, and the total squared gap is

$$S_{yy} - 2bS_{xy} + b^2S_{xx} = S_{xx}\Big(b - \frac{S_{xy}}{S_{xx}}\Big)^2 + S_{yy} - \frac{S_{xy}^2}{S_{xx}}.$$

The squared bracket is never negative and is zero exactly when
$b = S_{xy}/S_{xx}$. So the least squares slope is that value, and nothing
else can do better.

**A bonus.** The last two terms are the smallest total squared gap any line
can achieve. Since $r^2 = S_{xy}^2/(S_{xx}S_{yy})$, that minimum is

$$\text{smallest total squared gap} = S_{yy}(1 - r^2).$$

Before fitting, the total squared variation of $y$ about its mean is $S_{yy}$.
After fitting, a fraction $1 - r^2$ is left over. So the line explains a
fraction $r^2$, which is why $R^2$ equals $r^2$ for a straight line.

**Why vertical gaps?** You are predicting $y$ from $x$, so the mistake you
make is the vertical distance between the real $y$ and the line. Measuring
horizontal gaps would answer the opposite question, predicting $x$ from $y$,
and that gives the other regression line.

**Why squares, not plain distances?** Adding up the absolute gaps $|y - \hat y|$
is a sensible rule too. It leans less on outliers, but it has no neat formula,
and it can have many equally good lines. Squaring gives one answer, a formula
built from the sums you already know, and the tidy split of variation in
the bonus result.

The slope has one more useful form. Dividing $S_{xy}$ and $S_{xx}$ by $n$ turns
them into the covariance and the variance, so

$$b_{yx} = r\,\frac{\sigma_y}{\sigma_x}, \qquad b_{xy} = r\,\frac{\sigma_x}{\sigma_y}.$$

Multiplying the two gives the core section's $b_{yx}b_{xy} = r^2$. It also shows
that both slopes have the same sign as $r$.

## A second example: both lines from summary figures

Board examinations often give you summaries instead of raw data. A chain of
shops records monthly advertising spend $x$, in thousands of rupees, and
monthly sales $y$, in lakhs of rupees. The following summary figures are known:

$$\bar x = 20, \quad \bar y = 60, \quad \sigma_x = 4, \quad \sigma_y = 9, \quad r = 0.8.$$

**The line of $y$ on $x$.** The slope is $b_{yx} = 0.8 \times 9/4 = 1.8$, and the
line passes through the means:

$$y - 60 = 1.8(x - 20), \qquad \text{so} \qquad y = 24 + 1.8x.$$

A shop that spends 25 thousand rupees is predicted to sell
$24 + 1.8 \times 25 = 69$ lakh rupees.

**The line of $x$ on $y$.** The slope is $b_{xy} = 0.8 \times 4/9 \approx 0.356$:

$$x - 20 = 0.356(y - 60), \qquad \text{so} \qquad x \approx -1.33 + 0.356y.$$

A shop whose sales were 75 lakh rupees is estimated to have spent about
$20 + 0.356 \times 15 \approx 25.3$ thousand rupees.

**A check.** Solve $y = 69$ in the second line and you get $x \approx 23.2$, not
25. The two lines do not undo each other, because each is built to answer its
own question. They meet only at the point of means, $(20, 60)$.

**A subtlety worth one sentence.** The $x$-on-$y$ line estimates what a shop
with sales of 75 *did* spend. It does not tell a manager what to spend to
*reach* sales of 75. That is a question about cause, which needs more than a
fitted line, as the common mistakes in the core section warn.

## A third example: which line is which

Another favourite examination question gives two regression lines and asks you
to find the means and $r$. Suppose the lines are

$$3x + 2y = 26 \qquad \text{and} \qquad 6x + y = 31.$$

**The means.** Both lines pass through $(\bar x, \bar y)$, so solve them
together. From the second, $y = 31 - 6x$. Substituting,
$3x + 62 - 12x = 26$, so $x = 4$ and $y = 7$. Hence $\bar x = 4$ and $\bar y = 7$.

**Which line is $y$ on $x$?** Try the first. Written as $y = 13 - 1.5x$, it gives
$b_{yx} = -1.5$. The second, written as $x = (31 - y)/6$, gives
$b_{xy} = -1/6$. Then $b_{yx}b_{xy} = 0.25$, which is at most 1, so this
choice is possible.

Try the opposite choice. The first line as $x$ on $y$ gives
$b_{xy} = -2/3$, and the second as $y$ on $x$ gives $b_{yx} = -6$. Their
product is 4. Because $r^2$ can never exceed 1, this choice is impossible.

**The correlation.** So $r^2 = 0.25$. Both slopes are negative, so $r$ is
negative, and $r = -0.5$.

**One more step.** If you are also told $\sigma_x = 2$, then from
$b_{yx} = r\sigma_y/\sigma_x$ you get $-1.5 = -0.5 \times \sigma_y/2$, so
$\sigma_y = 6$.

The test "the product of the slopes must lie between 0 and 1" is the whole
trick, and it comes straight from $b_{yx}b_{xy} = r^2$.

## Try it yourself

Five students report hours of revision $x$ and a quiz score $y$ out of 10:
$(1, 3)$, $(2, 5)$, $(3, 4)$, $(4, 7)$, and $(5, 8)$.

1. Find the least squares line of $y$ on $x$.
2. Find all five residuals and check that they add up to 0.
3. Find $R^2$, and check that the sum of squared residuals equals
   $S_{yy}(1 - R^2)$.

**Answers.**

1. The means are $\bar x = 3$ and $\bar y = 5.4$. The deviations are
   $d_x = -2, -1, 0, 1, 2$ and $d_y = -2.4, -0.4, -1.4, 1.6, 2.6$, so
   $S_{xy} = 4.8 + 0.4 + 0 + 1.6 + 5.2 = 12$ and $S_{xx} = 10$. The slope is
   $b = 1.2$, the intercept is $a = 5.4 - 1.2 \times 3 = 1.8$, and the line is
   $\hat y = 1.8 + 1.2x$.
2. The predictions are 3.0, 4.2, 5.4, 6.6, and 7.8, so the residuals are
   $0$, $0.8$, $-1.4$, $0.4$, and $0.2$. They add up to 0, as they must for any
   least squares line with an intercept.
3. $S_{yy} = 5.76 + 0.16 + 1.96 + 2.56 + 6.76 = 17.2$, so
   $R^2 = 12^2/(10 \times 17.2) \approx 0.837$. The squared residuals add up to
   $0 + 0.64 + 1.96 + 0.16 + 0.04 = 2.8$, and $S_{yy}(1 - R^2) = 17.2 - 14.4 = 2.8$.

## Regression to the mean in real life

The word *regression* comes from Francis Galton. In the 1880s he compared the
heights of parents and their grown-up children and found that children of
unusually tall parents were, on average, tall but less extreme than their
parents. Children of unusually short parents were short but closer to
average. He called this "regression towards mediocrity". The fitted line is
the reason. In standard units the prediction is $r$ times the input, and
$|r| < 1$ pulls every prediction towards the average.

Put numbers on it. Suppose fathers' and sons' heights have the same mean and
the same standard deviation, and $r = 0.5$. A father 10 cm above average has a
son predicted to be 5 cm above average. Run the regression the other way and
a son 10 cm above average has a father predicted to be 5 cm above average. The
pull works in both directions, so it cannot be a force squeezing the
population towards the middle over generations. The spread of heights stays
the same. Regression to the mean is a fact about *predicting one variable from
another*, not about the variables changing.

The effect fools people whenever they select on an extreme value.

- **Medicine.** A clinic screens adults whose blood pressure averages 140 with
  a standard deviation of 15, and calls back everyone whose first reading is
  above 160. Suppose the called-back group averaged 167 on the first reading,
  and two readings a week apart correlate at 0.7. The second reading is then
  predicted to average $140 + 0.7 \times (167 - 140) \approx 159$, a drop of
  about 8 with no treatment at all. A treatment given between the two readings
  would look as if it worked. This is why a trial needs a comparison group
  that is selected the same way and left untreated.
- **Sport and exams.** A player with a record-breaking first season usually
  has a less spectacular second one. The top scorer in one test usually scores
  a little lower in the next. Some of an extreme result is skill and some is
  luck, and the luck does not repeat.
- **Praise and blame.** A teacher who praises the best performance of the week
  and scolds the worst will usually see the praised student do worse next week
  and the scolded one do better. That pattern appears even if praise and
  scolding have no effect whatever.

## Reading residuals

$R^2$ tells you how much variation the line explains. It does not tell you
whether a line was the right shape to use. The residuals do.

Fit a straight line to the five points $(1, 1)$, $(2, 4)$, $(3, 9)$, $(4, 16)$,
and $(5, 25)$, which lie exactly on the curve $y = x^2$. The least squares line
is $\hat y = -7 + 6x$, and $R^2 \approx 0.96$, which sounds excellent. The
residuals are $2, -1, -2, -1, 2$: positive at both ends and negative in the
middle. A pattern like that, in a sequence of residuals ordered by $x$, says
the data curve and a straight line is the wrong model, however high $R^2$ is.
The line predicts $-1$ at $x = 1$ and would predict 29 at $x = 6$, when the
true value is 36.

When you plot residuals against $x$, the following shapes each mean something
specific:

- **A shapeless band around zero.** The straight line is doing its job.
- **A curve**, such as a U or an arch. The relationship bends, and a straight
  line is the wrong shape.
- **A funnel**, narrow at one end and wide at the other. The line may be
  right on average, but its predictions are much less reliable at one end of
  the range than the other.
- **One point far from the rest.** Check it before you trust the line. A
  single unusual point, especially at an extreme $x$, can drag the whole line
  towards itself.

The statistician Francis Anscombe built four datasets that share the
same fitted line and the same $R^2$, and their residual plots are completely
different. Draw the scatter plot and the residuals every time.

## Further reading

- [OpenIntro Statistics, chapter 8](https://www.openintro.org/book/os/).
  A free textbook with many real datasets, residual plots, and exercises on
  interpreting slopes and $R^2$.
- [Stanton, "Galton, Pearson, and the peas" (2001)](https://jse.amstat.org/v9n3/stanton.html).
  A short, readable history of how regression and the correlation coefficient
  were discovered, and why "regression" has its odd name.
- [Galton, "Regression towards mediocrity in hereditary stature" (1886)](https://www.jstor.org/stable/2841583).
  The original paper on parents' and children's heights.
- [Anscombe, "Graphs in statistical analysis" (1973)](https://www.jstor.org/stable/2682899).
  The four datasets with identical fitted lines and completely different
  pictures.
