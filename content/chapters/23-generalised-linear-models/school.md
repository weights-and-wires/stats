---
tier: school
minutes: 12
sources:
  - "12.pdf ch. 9"
  - "Weiss ch. 13"
questions:
  - q: "A fitted model gives a student log-odds of passing equal to 1. What are the odds of passing, and roughly what probability is that?"
    a: "The odds are $e^1 \\approx 2.72$, so passing is about 2.72 times as likely as not passing. Converting to a probability, $p = 2.72 / (1 + 2.72) \\approx 0.73$, so the student has roughly a 73% chance of passing."
  - q: "Why can't you use an ordinary straight line to predict the probability of passing an exam from hours studied?"
    a: "A straight line has no floor or ceiling, so for a low enough or high enough number of hours it predicts a probability below 0 or above 1, which cannot happen for a real probability. The log-odds scale used in this chapter can take any real number, which is exactly why a straight line makes sense on that scale instead."
  - q: "A logistic model has a slope of 0.4 for hours studied. What happens to the odds of passing when a student studies one more hour?"
    a: "The odds are multiplied by $e^{0.4} \\approx 1.49$, so the odds of passing go up by about 49% for each extra hour studied. This is a multiplicative effect on the odds, not a fixed number of percentage points added to the probability."
  - q: "A shop wants to predict the number of customer complaints it gets per day, not a yes-or-no outcome. Why doesn't the logistic model in this chapter apply directly?"
    a: "The logistic model is built for a yes-or-no response, and a complaint count can be 0, 1, 2, or any larger whole number. Counts need a different model, Poisson regression, which links the logarithm of the average count to the predictors instead of the log-odds of a yes."
---

Suppose you want to predict whether a student passes an exam, given how many
hours they studied. The result is not a number like a test score. It is a yes
or a no. You could try fitting the straight-line model from an earlier
chapter, treating "pass" as 1 and "fail" as 0, and for hours near the middle
of your data it might look reasonable. Push the line far enough in either
direction, though, and it predicts a probability above 1 or below 0, which
makes no sense for a chance of passing. This chapter fixes that problem,
without giving up the idea of a straight-line relationship underneath.

## The idea

Draw a scatter plot of pass (1) or fail (0) against hours studied for a class
of students. The points sit in two flat rows, one at 0 and one at 1, with
more 1s as hours studied goes up. A straight line through this cloud is the
wrong shape: it keeps rising or falling forever, while the true chance of
passing has to level off near 0 for very little studying and near 1 for a
great deal of it. What you want is an S-shaped curve that hugs 0 on the left,
hugs 1 on the right, and rises smoothly in between.

Getting that curve takes two changes of scale, applied to the probability of
passing rather than to hours studied.

**The first change: odds.** If 80 out of 100 students who study a given
amount pass, the probability of passing is $p = 0.8$. The odds of passing are
a different way of stating the same fact: 80 pass for every 20 who fail, or 4
to 1. Odds compare the chance something happens to the chance it does not. A
probability of 0.5 gives odds of 1 to 1. A probability above 0.5 gives odds
above 1. Odds run from 0 to infinity, which is already wider than
probability's 0-to-1 range, but they are still stuck at 0 and cannot go
negative.

**The second change: log-odds.** Taking the logarithm of the odds removes
that last restriction. The log-odds of a 50-50 chance is $\ln(1) = 0$. The
log-odds of anything less likely than 50-50 is negative, and of anything more
likely is positive, running out towards positive and negative infinity as the
probability approaches 1 or 0. Log-odds behaves like any other number on a
number line, which is why a straight line finally makes sense as a model for
it.

A **logistic regression** model is a straight line fitted to the log-odds
instead of to the probability:

$$\text{log-odds of passing} = b_0 + b_1 \times \text{hours studied}$$

Once you have fitted values of $b_0$ and $b_1$, converting back to a
probability is two steps in reverse: exponentiate the log-odds to get the
odds, then convert the odds to a probability. Plotted against hours studied,
the resulting probability traces exactly the S-shaped curve the scatter plot
called for.

**Reading a coefficient.** The slope $b_1$ does not tell you how many
percentage points the probability moves for one more hour of studying,
because that amount is different at every point along the S-curve. What
$b_1$ tells you directly is how the odds move: one more hour multiplies the
odds of passing by $e^{b_1}$. A slope of $b_1 = 0.5$ means each additional
hour multiplies the odds by $e^{0.5} \approx 1.65$, a 65% increase in the
odds, at every level of hours studied.

**Beyond yes-or-no.** The same trick reaches further than pass-or-fail
questions. A shop that wants to predict the number of complaints it gets in a
day faces a count, not a yes-or-no outcome, and a count cannot be negative
and tends to spread out more when its average is higher. Counts get their
own version of this idea, called Poisson regression, which fits a straight
line to the logarithm of the average count instead of to log-odds. The
undergraduate tier works through it in detail; here it is worth knowing that
the same recipe reaches beyond yes-or-no answers.

## The formulas you need

Write $p$ for a probability, $b_0$ for the intercept, and $b_1$ for the slope
on a predictor $x$.

The odds corresponding to a probability $p$:

$$\text{odds} = \frac{p}{1-p}$$

The log-odds, also called the **logit**, of a probability $p$:

$$\text{logit}(p) = \ln\left(\frac{p}{1-p}\right)$$

The logistic regression model, linking the log-odds to the predictor:

$$\ln\left(\frac{p}{1-p}\right) = b_0 + b_1 x$$

The same relationship solved for $p$, which is the S-shaped logistic curve:

$$p = \frac{1}{1 + e^{-(b_0 + b_1 x)}}$$

The odds multiplier for one extra unit of $x$:

$$e^{b_1}$$

## A worked example

A pilot study fits the model $\ln(p/(1-p)) = -3 + 0.5x$, where $x$ is hours
studied per week.

**Part 1: reading a probability as odds and log-odds.** A separate group of
students who study 6 hours a week has an observed pass rate of exactly 50%,
so $p = 0.5$.

$$\text{odds} = \frac{0.5}{1 - 0.5} = 1, \qquad \text{logit}(0.5) = \ln(1) = 0$$

A pass rate of 50% is odds of 1-to-1 and log-odds of 0, matching what the
fitted model gives at $x = 6$: $-3 + 0.5(6) = 0$.

**Part 2: reading the fitted model's prediction.** What does the model
predict for a student who studies 10 hours a week?

**Step 1.** Compute the log-odds.

$$-3 + 0.5(10) = -3 + 5 = 2$$

**Step 2.** Convert to odds by exponentiating.

$$e^2 \approx 7.39$$

**Step 3.** Convert odds to a probability.

$$p = \frac{7.39}{1 + 7.39} = \frac{7.39}{8.39} \approx 0.88$$

**What it means.** According to this model, a student who studies 10 hours a
week has roughly an 88% chance of passing, against a 50% chance for a student
who studies 6 hours. Four extra hours of studying multiplied the odds of
passing by $e^{0.5 \times 4} = e^2 \approx 7.4$.

## Common mistakes

- **Reading the coefficient as a change in probability.** $b_1$ describes a
  multiplier on the odds, not an addition to the probability, and the two
  give very different numbers except very close to $p = 0.5$.
- **Mixing up odds and probability.** Odds of 4-to-1 and a probability of 4
  are not the same statement; the first means $p = 0.8$, not $p = 4$, which
  is not a valid probability at all.
- **Fitting probability directly with a straight line.** That is the mistake
  this chapter's model avoids, and it can still predict values above 1 or
  below 0 if you try it anyway.
- **Treating the odds multiplier as additive across several hours.**
  Studying two extra hours multiplies the odds by $e^{b_1}$ twice, which is
  $e^{2b_1}$, not $2e^{b_1}$.
- **Applying the log-odds link to a count.** Log-odds is built for a
  yes-or-no response. A count needs the log link used in Poisson regression
  instead.

## Stepping up

This tier asserted the S-shaped logistic curve and told you how to read a
fitted coefficient, without saying why that curve is the right one to fit or
how $b_0$ and $b_1$ get chosen from data in the first place. The
undergraduate tier answers both: it derives the logistic curve from choosing
a probability distribution for a yes-or-no outcome and a link connecting its
mean to a linear predictor, then shows the coefficients come from maximising
a likelihood, computed by an iterative fitting method rather than read off a
plot. It also extends the same distribution-plus-link recipe to the Poisson
regression this tier only named.
