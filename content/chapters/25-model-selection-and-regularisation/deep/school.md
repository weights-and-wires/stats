---
tier: school
minutes: 13
sources:
  - title: "James, Witten, Hastie, and Tibshirani, An Introduction to Statistical Learning, chapters 2 and 5"
    url: "https://www.statlearning.com/"
  - title: "Çetinkaya-Rundel and Hardin, Introduction to Modern Statistics, chapters on multiple regression and model selection"
    url: "https://openintro-ims.netlify.app/"
  - title: "Lazer, Kennedy, King, and Vespignani, The parable of Google Flu: traps in big data analysis (2014)"
    url: "https://gking.harvard.edu/files/ssrn-id2408560_2.pdf"
---

The core tier told you that a model which fits its own data perfectly can do
badly on data it has not seen, and it gave you one example with adjusted
$R^2$. This page works through three more cases with every number shown. You
see a memorising model beaten by a straight line on a held-out test, you see
where the shape of the adjusted $R^2$ formula comes from, and you run a small
cross-validation by hand. The last two sections deal with the confusions
that trip students up and with a real forecasting system that fell into the
trap on a large scale.

## Three models, one held-out test

A tutor records hours of revision and the mark out of 100 for eight
students. She wants a rule that predicts the mark of a student she has not
met yet. The eight students are the **training set** in the following table.

| Hours, $x$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Mark, $y$ | 36 | 48 | 52 | 50 | 65 | 69 | 67 | 73 |

She keeps four more students aside and does not look at their marks while
building any rule. They are the **test set**.

| Hours, $x$ | 2 | 4 | 5 | 7 |
|---|---|---|---|---|
| Mark, $y$ | 42 | 59 | 62 | 66 |

She compares three rules, from rigid to flexible.

- **The mean.** Predict $\bar y = 57.5$ for everyone, whatever their hours.
- **The line.** The least-squares line through the eight training points.
  From [Fitting a line](/book/04-fitting-a-line), $\bar x = 4.5$,
  $\sum (x_i - \bar x)^2 = 42$, and $\sum (x_i - \bar x)(y_i - \bar y) = 210$,
  so the slope is $210/42 = 5$ and the intercept is $57.5 - 5(4.5) = 35$. The
  line is $\hat y = 35 + 5x$.
- **The memoriser.** Look up the training student with the same hours and
  predict their mark. A student who revised for 4 hours gets 50, because
  that is what the training student with 4 hours scored.

**Training error.** The memoriser reproduces every training mark, so its
training MSE is exactly 0. The line's residuals are $-4, 3, 2, -5, 5, 4, -3,
-2$, whose squares add to 108, so its training MSE is $108/8 = 13.5$. The
mean's squared deviations add to 1158, so its training MSE is
$1158/8 = 144.75$.

**Test error.** Each rule predicts the four test students.

| Test student | Actual | Mean predicts | Line predicts | Memoriser predicts |
|---|---|---|---|---|
| 2 hours | 42 | 57.5 | 45 | 48 |
| 4 hours | 59 | 57.5 | 55 | 50 |
| 5 hours | 62 | 57.5 | 60 | 65 |
| 7 hours | 66 | 57.5 | 70 | 67 |

For the line, the errors are $-3, 4, 2, -4$. Their squares are 9, 16, 4,
and 16, which add to 45, so the test MSE is $45/4 = 11.25$. For the
memoriser, the errors are $-6, 9, -3, -1$, with squares 36, 81, 9, and 1,
adding to 127, so the test MSE is $31.75$. For the mean, the errors are
$-15.5, 1.5, 4.5, 8.5$, with squares adding to 335, so the test MSE is
$83.75$.

The following table puts the two kinds of error side by side.

| Rule | Training MSE | Test MSE |
|---|---|---|
| Mean (too rigid) | 144.75 | 83.75 |
| Line | 13.5 | 11.25 |
| Memoriser (too flexible) | 0 | 31.75 |

Ranked by training error, the memoriser wins. Ranked by test error, it loses
to the line by a wide margin. The reason is visible in the numbers. The
training student with 4 hours happened to score 5 marks below the line, and
the test student with 4 hours happened to score 4 marks above it. The
memoriser copied the first student's bad luck and then met the second
student's good luck, so its error was $4 + 5 = 9$. A memorising rule carries
two helpings of noise into every prediction: the noise in the student it
copied, and the noise in the student it is predicting. The line averaged the
noise away across all eight points and carries only the second helping.

The mean fails for the opposite reason. Marks rise by about 5 for every
extra hour in this data, and a rule that ignores hours misses that pattern on
every student, trained or tested.

## Why adjusted $R^2$ has that shape

The core formula looks arbitrary until you rewrite it. Since
$R^2 = 1 - \text{RSS}/\text{TSS}$, substituting gives

$$R^2_{\text{adj}} = 1 - \frac{\text{RSS}/(n - p - 1)}{\text{TSS}/(n - 1)}$$

Both fractions are estimates of a spread. $\text{TSS}/(n-1)$ is the sample
variance of $y$, the spread around a model that estimated one number, the
mean. $\text{RSS}/(n-p-1)$ is the spread around the fitted model, which
estimated $p + 1$ numbers: an intercept and $p$ slopes. Each divisor is the
number of data points minus the number of things the model had to estimate
from them.

That subtraction is the whole idea. Every coefficient a model estimates
lets it bend a little closer to the data, and so it uses up one data point's
worth of honest evidence. Plain $R^2$ ignores this and divides both sums by
the same thing. Adjusted $R^2$ charges each predictor by shrinking the
divisor of the RSS. A predictor that lowers the RSS by less than its share
makes $\text{RSS}/(n-p-1)$ go up, and the adjusted value goes down.

Here is the effect on a sequence of models fitted to $n = 20$ students, each
adding one more predictor.

| Predictors, $p$ | $R^2$ | $1 - (1 - R^2)\dfrac{19}{19 - p}$ | $R^2_{\text{adj}}$ |
|---|---|---|---|
| 1 | 0.500 | $1 - 0.500 \times 19/18$ | 0.472 |
| 2 | 0.620 | $1 - 0.380 \times 19/17$ | 0.575 |
| 3 | 0.640 | $1 - 0.360 \times 19/16$ | 0.573 |
| 4 | 0.650 | $1 - 0.350 \times 19/15$ | 0.557 |
| 5 | 0.655 | $1 - 0.345 \times 19/14$ | 0.532 |

Plain $R^2$ climbs all the way. Adjusted $R^2$ peaks at two predictors and
falls after that, because the third, fourth, and fifth predictors each added
a sliver of fit and cost a whole degree of freedom.

Adjusted $R^2$ can even be negative. With $n = 10$, $p = 3$, and
$R^2 = 0.2$, you get $1 - 0.8 \times 9/6 = -0.2$. A negative value says the
model's residual spread, once charged for its three predictors, is larger
than the spread you had before fitting anything. The predictors are worse
than useless as a package.

## Try it yourself: leave one out

Cross-validation sounds like a computer method, but its simplest version
fits on a page. Take five observations,

$$y = 4, \; 7, \; 5, \; 9, \; 10$$

and the simplest model there is: predict every value by the mean.

1. Compute the training MSE: the mean of $(y_i - \bar y)^2$ using the mean of
   all five values.
2. Compute the **leave-one-out** error. For each observation in turn, cover
   it up, compute the mean of the other four, and record how far the
   covered value is from that mean. Square the five errors and average them.
3. Compare the two numbers. Then compare each leave-one-out error with the
   ordinary residual $y_i - \bar y$ for the same point.

Work it through before reading on.

**Answer.** The mean of all five is $35/5 = 7$. The residuals are $-3, 0, -2,
2, 3$, whose squares add to 26, so the training MSE is $26/5 = 5.2$.

Leaving out each value in turn gives the following.

| Left out | Mean of the other four | Error |
|---|---|---|
| 4 | $31/4 = 7.75$ | $-3.75$ |
| 7 | $28/4 = 7$ | $0$ |
| 5 | $30/4 = 7.5$ | $-2.5$ |
| 9 | $26/4 = 6.5$ | $2.5$ |
| 10 | $25/4 = 6.25$ | $3.75$ |

The squares are 14.0625, 0, 6.25, 6.25, and 14.0625, which add to 40.625,
so the leave-one-out MSE is $40.625/5 = 8.125$.

The leave-one-out error is more than one and a half times the training
error, for a model with only one number in it. Look at the errors
themselves: each is exactly $5/4$ of the ordinary residual, $-3.75 = 1.25
\times (-3)$ and so on. When a point is included, it drags the mean towards
itself, and its own residual looks smaller than it deserves. Leaving it out
removes the drag. The undergraduate tier shows that this pattern holds for
every least-squares fit: the leave-one-out error is the ordinary residual
divided by a number that measures how hard the point pulled on its own fit.

## Confusions worth untangling

These are the mix-ups that survive a first reading.

- **"A test set is data I checked the model on once."** A test set stays a
  test set only while no decision depends on it. If you try five models,
  look at their test errors, and keep the best, you have used the test set
  to choose, and the winning error is flattering. The honest fix is three
  pieces: train on one, compare models on the second (the **validation
  set**), and report the chosen model's error on the third, touched once.
- **"More data and a more flexible model are the same kind of help."** They
  pull in opposite directions. More data reduces the damage flexibility
  does, because noise averages out over more points. A flexible model with
  little data is the memoriser above.
- **"Underfitting is the safe mistake."** It is a mistake of the same size.
  The mean rule above had a test MSE seven times the line's. A model too
  simple for the pattern is wrong on every point, systematically.
- **"Adjusted $R^2$ and a test set measure the same thing."** Adjusted $R^2$
  is computed entirely from the training data, using a formula built for a
  least-squares regression with $p$ predictors. A test set measures performance directly and works
  for any rule, including the memoriser, for which adjusted $R^2$ has no
  meaning.
- **"Zero training error means the data has no noise."** It means the model
  had enough freedom to absorb the noise. Two students with the same hours
  and different marks prove the noise is there. No rule that depends only
  on hours can get both of them right.

## Where this bites in real life

In 2008 Google launched Flu Trends, a system that estimated how many people
had influenza-like illness from what they typed into its search box. The
builders picked the search terms whose frequencies best tracked the official
flu figures from the US Centers for Disease Control and Prevention. Lazer and
colleagues point out that the builders screened some 50 million candidate
terms against only 1152 weekly flu figures. With that many candidates and
that few data points, some terms are bound to track the flu figures by
coincidence, the way the memoriser tracked each training student. They
matched the past, not the flu. By February 2013 its estimate of the share of
doctor visits for influenza-like illness was over twice the CDC's figure.

Two lessons from this chapter show up at once. Choosing the best of a very
large number of candidates on the same data that scores them rewards
flexibility, not truth. And a model's error on the past is only a guide to
its error on the future when the future resembles the past, which search
habits, changing over years, did not guarantee.

Online forecasting competitions show the same effect in miniature.
Competitors see their score on a public part of the test data and can
submit many times. The final ranking uses a hidden part. Teams that tuned
hard against the public score often drop many places when the hidden score
is revealed, because they turned the public test set into training data one
submission at a time.

## Further reading

- James, Witten, Hastie, and Tibshirani,
  [*An Introduction to Statistical Learning*](https://www.statlearning.com/),
  chapter 2 for training and test error and chapter 5 for
  cross-validation. The free book this chapter's school and undergraduate
  tiers lean on, with pictures of every curve described here.
- Çetinkaya-Rundel and Hardin,
  [*Introduction to Modern Statistics*](https://openintro-ims.netlify.app/),
  the chapters on multiple regression. A gentle treatment of adjusted $R^2$
  and choosing predictors, with exercises at school level.
- Lazer, Kennedy, King, and Vespignani,
  [The parable of Google Flu](https://gking.harvard.edu/files/ssrn-id2408560_2.pdf)
  (2014). A short, readable account of a large model that overfitted its
  past, written by the researchers who diagnosed it.
