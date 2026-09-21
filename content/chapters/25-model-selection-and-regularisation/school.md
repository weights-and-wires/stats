---
tier: school
minutes: 12
sources:
  - "12.pdf ch. 7"
  - "Weiss ch. 15"
questions:
  - q: "A student fits a curve through every one of their 12 data points exactly, with zero error. A classmate fits a straight line, which misses most points by a little. Whose model will predict a new, thirteenth point better?"
    a: "The classmate's line, in most realistic cases. The curve that passes through every point has almost certainly bent itself around the noise in this particular sample, not around the true pattern. On a new point, drawn from the same population but not used to fit either model, the wiggly curve's errors tend to be large and unpredictable, while the line's small, steady errors carry over. Zero error on the data used to fit a model is a warning sign, not an achievement."
  - q: "Why does a model's error on the data used to build it tend to understate its error on new data?"
    a: "Fitting a model means choosing its parameters to make the errors on the data in front of you as small as possible. That choice uses the same data twice: once to notice which quirks are in this particular sample, and once to reward itself for matching them. A new dataset does not carry the same quirks, so a model that leaned on them performs worse there. The gap between error on the fitting data and error on new data is called overfitting, and it grows with how flexible the model was allowed to be."
  - q: "You compare two models on the same 40 students. Model A has one predictor and R-squared of 0.60. Model B has five predictors and R-squared of 0.63. Why might you still prefer model A?"
    a: "R-squared cannot fall when you add a predictor, even a useless one, because the fitting procedure can always set that predictor's effect to something that reduces the training error by a sliver. Adjusted R-squared corrects for this by penalising the extra predictors, and it can drop even when R-squared rises. If model B's adjusted R-squared is lower than model A's, the four extra predictors bought a small, likely coincidental improvement in fit at the cost of a model that is harder to trust on new data."
  - q: "A shop owner tests three different pricing models by fitting each one to last year's full sales record, then picks the model with the smallest error on that same record. What is wrong with this procedure?"
    a: "Every model in the comparison is being scored on the exact data it was fitted to, so the comparison favours whichever model is most flexible, not whichever model would predict next year's sales best. The owner should hold back part of the record, a test set the models never see while fitting, and compare the three models on their error there instead. The model with the smallest error on unseen data is the one worth trusting."
---

Imagine a student revising for an exam by memorising the exact answers to
last year's paper, word for word, instead of learning the underlying method.
On that exact paper, memorising wins: the student reproduces every answer
perfectly. On this year's paper, which asks the same ideas in different
words, the student who memorised has nothing to fall back on, while the
student who learned the method adapts. Choosing a statistical model has the
same trap built into it, and this chapter is about spotting it before it
costs you.

## The idea

Suppose you have data on 12 students: hours studied and the exam mark they
got. You want a formula that predicts a mark from hours studied.

A straight line through the cloud of 12 points misses most of them by a
little. A sufficiently wiggly curve, allowed to bend as much as it likes, can
be drawn through all 12 points exactly, missing none of them. Judged only by
how well it matches the 12 students you have, the wiggly curve wins
completely. It has zero error.

That zero is the trap. The wiggly curve did not find a rule about how
studying affects marks. It found a shape that threads through 12 specific,
slightly noisy points, and the bends it added to hit the awkward ones are not
a pattern anyone would expect to hold for a thirteenth student. The straight
line missed each point by a little because it refused to chase that noise,
and a small, steady miss on every point is a better sign than a perfect
match on these particular 12.

This is the same trap as memorising last year's exam paper. A model's
performance on the data used to build it, its **training error**, tells you
how well the model matched the noise as well as the pattern. What you
actually want to know is the model's **test error**: how well it does on
data it has never seen, which is the only kind of data that exists once the
model leaves your desk.

The fix is to stop letting a model mark its own work. Before fitting
anything, hold back a portion of your data, a **test set**, and do not let
any model see it during fitting. Fit each candidate model on the remaining
**training set**, then compare them on the test set they were never shown.
The model with the smallest test error is the one worth using, even if it
did not have the smallest training error.

Comparing models by a single number such as R-squared runs into a smaller
version of the same trap. R-squared cannot go down when you add another
predictor to a regression, even a predictor that has nothing to do with the
outcome, because the fitting procedure is always free to give a useless
predictor a coefficient of zero and change nothing, or a tiny nonzero
coefficient and improve the fit by a sliver. **Adjusted R-squared** corrects
for this by charging a penalty for every predictor added, so it falls when a
new predictor does not earn its place. It is a first, rough correction for
the same problem that a held-out test set solves properly: judging a model
only by how well it fits is not the same as judging how well it generalises.

Put in words, the whole chapter is a trade-off. A model that is too simple
misses a real pattern in the data, and no amount of fitting recovers what it
was never allowed to represent. A model that is too complex chases the noise
along with the pattern, and performs worse on new data than a simpler model
would have. The model you want sits between the two, and finding it means
measuring performance on data the model never got to see.

## The formulas you need

Write $y_i$ for an observed outcome, $\hat y_i$ for the value a model
predicts for it, and $n$ for the number of observations.

The **mean squared error** measures how far predictions sit from actual
values, on average. Compute it on training data to get a training error, and
on a held-out test set to get a test error:

$$\text{MSE} = \frac{1}{n}\sum_{i=1}^{n} (y_i - \hat y_i)^2$$

$R^2$ compares a model's error to the error of always predicting the mean
$\bar y$. Here $\text{RSS} = \sum_i (y_i - \hat y_i)^2$ is the residual sum
of squares left over after fitting, and $\text{TSS} = \sum_i (y_i - \bar
y)^2$ is the total variation in $y$ before fitting anything:

$$R^2 = 1 - \frac{\text{RSS}}{\text{TSS}}$$

**Adjusted $R^2$** charges a penalty for the number of predictors $p$ in the
model, so it can fall even when $R^2$ rises:

$$R^2_{\text{adj}} = 1 - (1 - R^2)\frac{n - 1}{n - p - 1}$$

## A worked example

A researcher has marks and study data for $n = 10$ students. Model A predicts
the mark from study hours alone ($p = 1$) and gets $R^2 = 0.72$. Model B adds
a second predictor, cups of coffee drunk before the exam ($p = 2$), and gets
$R^2 = 0.75$.

**Step 1.** Compute adjusted $R^2$ for model A.

$$R^2_{\text{adj,A}} = 1 - (1 - 0.72)\frac{10 - 1}{10 - 1 - 1} = 1 - 0.28 \times \frac{9}{8} = 1 - 0.315 = 0.685$$

**Step 2.** Compute adjusted $R^2$ for model B.

$$R^2_{\text{adj,B}} = 1 - (1 - 0.75)\frac{10 - 1}{10 - 2 - 1} = 1 - 0.25 \times \frac{9}{7} = 1 - 0.321 = 0.679$$

**Step 3.** Compare. $R^2$ rose from 0.72 to 0.75 when coffee was added, which
looks like an improvement. Adjusted $R^2$ fell slightly, from 0.685 to 0.679,
because the correction judges the improvement too small to be worth the
extra predictor with only 10 students in the sample.

The coffee predictor is not earning its place in the model, and a researcher
who looked only at $R^2$ would have kept it.

## Common mistakes

- **Judging a model only by how well it fits the data used to build it.** A
  training error of zero is a sign of overfitting, not of success.
- **Adding a predictor because $R^2$ went up.** $R^2$ rises, or at worst stays
  the same, every time you add a predictor, regardless of whether it means
  anything.
- **Testing a model on the same rows used to fit it.** Every model in a
  comparison needs to be scored on data none of them saw while fitting, or
  the comparison rewards flexibility rather than accuracy.
- **Treating a small dataset as safe from overfitting.** Overfitting is worse
  with less data, because a flexible model has fewer points to constrain the
  shape it draws between them.
- **Assuming a high adjusted $R^2$ proves the model is correct.** It says
  the model fits well relative to its number of predictors. It says nothing
  about whether the relationship is real, causal, or stable outside this
  dataset.

## Stepping up

This tier said that a model can memorise its training data and gave you a
first correction, adjusted $R^2$, without explaining why bias and variance
pull in opposite directions or how to estimate test error properly instead
of approximating it with a penalty. The undergraduate tier derives the
bias-variance decomposition that makes "too simple misses the pattern, too
complex chases the noise" into a precise statement, and it introduces
cross-validation, the method that repeatedly holds back different parts of
the data to estimate test error directly. It also covers ridge regression and
the lasso, two methods that improve a model's predictions by deliberately
refusing to fit the training data as well as they could.
