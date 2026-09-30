---
tier: school
minutes: 13
sources:
  - title: "OpenIntro, Introduction to Modern Statistics (2e), chapter 9: Logistic regression"
    url: "https://openintro-ims.netlify.app/model-logistic"
  - title: "OpenIntro, Introduction to Modern Statistics (2e), chapter 26: Inference for logistic regression"
    url: "https://openintro-ims.netlify.app/inf-model-logistic"
  - title: "Germán Rodríguez, Lecture notes on generalized linear models, chapter 3: Logit models for binary data"
    url: "https://grodri.github.io/glms/notes/c3.pdf"
  - title: "NCERT textbooks, class 12 mathematics"
    url: "https://ncert.nic.in/textbook.php"
---

The core tier gave you the logistic curve and one worked prediction. This page
takes the same model further. It shows why the log-odds is the right scale to
put a straight line on, it reads a model with two predictors, it builds a
logistic model directly from a table of counts, and it takes apart the most
common misreading of all: treating an odds ratio as if it were a ratio of
probabilities.

## Why log-odds, and not some other squeeze

Many curves climb from 0 to 1 in an S shape. The logistic curve earns its place
because of three properties the log-odds scale has and a probability does not.

**Odds multiply, and logarithms turn multiplying into adding.** Suppose one
extra hour of study doubles a student's odds of passing. If the odds were 1 to
4 before, they become 2 to 4, which is 1 to 2. Doubling makes sense at every
starting point: odds of 1 to 100 can double, and so can odds of 50 to 1. Doubling
a *probability* does not make sense at every starting point, because doubling
0.7 gives 1.4. A constant multiplier on the odds is a constant amount added to
the log-odds, and a constant amount added for each unit of $x$ is exactly what a
straight line describes.

**The scale is symmetric about a fifty-fifty chance.** Swap "pass" and "fail"
and the log-odds changes sign and nothing else:

$$\ln\left(\frac{1-p}{p}\right) = -\ln\left(\frac{p}{1-p}\right)$$

A probability of 0.9 has log-odds $\ln 9 \approx 2.20$ and a probability of 0.1
has log-odds $-2.20$. The model treats success and failure evenly, which is what
you want when the labels are an arbitrary choice.

**The curve is steepest in the middle and flat at the ends.** You can check
this with the derivative from class 12. Write $u = b_0 + b_1 x$ and
$p = 1/(1+e^{-u})$. Then

$$\frac{dp}{du} = \frac{e^{-u}}{(1+e^{-u})^2} = p(1-p), \qquad \text{so} \qquad \frac{dp}{dx} = b_1\,p(1-p)$$

The product $p(1-p)$ is largest at $p = 0.5$, where it equals $0.25$, and it
shrinks towards zero as $p$ approaches 0 or 1. So one more hour of study moves
the probability most for a student on the borderline and hardly at all for a
student who is almost certain to pass or fail. That matches what you would
expect of real students. It also gives a quick rule: the probability can never
change by more than $b_1/4$ per unit of $x$. For the core tier's slope of
$b_1 = 0.5$, that ceiling is 0.125, so one extra hour moves the chance of
passing by at most about 12.5 percentage points. Near $p = 0.88$ the probability rises
at a rate of only $0.5 \times 0.88 \times 0.12 \approx 0.053$ per hour, and a
full extra hour takes it from 0.88 to about 0.924, a change of 0.044.

## A second worked example: two predictors

A school fits a logistic model for passing a mathematics exam, using weekly
hours of study $h$ and whether the student attends a coaching class, $c = 1$
for yes and $c = 0$ for no:

$$\ln\left(\frac{p}{1-p}\right) = -4 + 0.6h + 0.9c$$

**Step 1: read each coefficient as an odds multiplier.** One more hour of study
multiplies the odds by $e^{0.6} \approx 1.82$, holding coaching fixed. Attending
coaching multiplies the odds by $e^{0.9} \approx 2.46$, holding hours fixed.

**Step 2: compute probabilities for six students.** For each combination,
compute the log-odds $u$, then $p = e^u/(1+e^u)$. The following table shows the
results:

| Hours $h$ | Coaching $c$ | Log-odds $u$ | Odds $e^u$ | Probability $p$ |
|---|---|---|---|---|
| 3 | 0 | $-2.2$ | 0.111 | 0.100 |
| 3 | 1 | $-1.3$ | 0.273 | 0.214 |
| 5 | 0 | $-1.0$ | 0.368 | 0.269 |
| 5 | 1 | $-0.1$ | 0.905 | 0.475 |
| 8 | 0 | $0.8$ | 2.226 | 0.690 |
| 8 | 1 | $1.7$ | 5.474 | 0.846 |

**Step 3: compare the coaching effect at three study levels.** In every row
pair the odds go up by the same factor, 2.46. The probability does not go up by
the same amount. It rises by $0.214 - 0.100 = 0.114$ at 3 hours, by
$0.475 - 0.269 = 0.206$ at 5 hours, and by $0.846 - 0.690 = 0.156$ at 8 hours.

**What it means.** Coaching helps most for the student at 5 hours, who sits
closest to a fifty-fifty chance. One odds ratio describes the whole model, but
"how many percentage points does coaching add?" has a different answer for
every student. When you report a logistic model to someone, give the odds ratio
and then give probabilities for a few typical cases.

## A third worked example: a model read straight from a table

When the only predictor is a yes-or-no variable, you can find the fitted
coefficients without any fitting software at all. A clinic records flu cases in
one winter among 200 vaccinated and 150 unvaccinated patients. The following
table shows the counts:

| | Flu | No flu | Total |
|---|---|---|---|
| Vaccinated ($x = 1$) | 20 | 180 | 200 |
| Not vaccinated ($x = 0$) | 45 | 105 | 150 |

Fit $\ln(p/(1-p)) = b_0 + b_1 x$. With one yes-or-no predictor, the model has
one log-odds for each group, and the best-fitting model reproduces each group's
observed proportion exactly.

**Step 1: the unvaccinated group fixes the intercept.** At $x = 0$ the log-odds
is $b_0$. The observed odds are $45/105 \approx 0.429$, so
$b_0 = \ln(0.429) \approx -0.847$.

**Step 2: the vaccinated group fixes the slope.** At $x = 1$ the log-odds is
$b_0 + b_1$. The observed odds are $20/180 \approx 0.111$. The odds ratio is

$$e^{b_1} = \frac{20/180}{45/105} = \frac{0.111}{0.429} \approx 0.259$$

so $b_1 = \ln(0.259) \approx -1.350$.

**What it means.** Vaccination multiplies the odds of flu by about 0.26, a
reduction in the odds of about 74%. The negative slope says vaccination and flu
go in opposite directions. This connects the logistic model to the two-way
tables of [counts and categories](/book/20-counts-and-categories): the slope of
a one-predictor logistic model is the log of the table's odds ratio.

## An odds ratio is not a risk ratio

The clinic's numbers expose the confusion that causes the most damage in news
reports of medical studies. The **risk** of flu is the probability: $20/200 =
0.10$ for vaccinated patients and $45/150 = 0.30$ for unvaccinated ones. The
**risk ratio** is $0.10/0.30 \approx 0.33$, which says vaccinated patients got
flu one third as often. The odds ratio, 0.26, is a different number.

The two agree only when the outcome is rare. If $p$ is small, then $1 - p$ is
close to 1, so the odds $p/(1-p)$ is close to $p$ itself, and a ratio of odds is
close to a ratio of probabilities. When the outcome is common, as a 30% flu rate
is, the odds ratio is further from 1 than the risk ratio. A headline that
reads an odds ratio of 0.26 as "a 74% lower chance of flu" overstates the
benefit. The chance fell from 30% to 10%, which is a 67% lower chance. Both
numbers are correct descriptions of the data. Only one of them answers the
question "how much less likely?"

A second slip is between percent and percentage points. The risk fell by 20
percentage points, from 30% to 10%. It fell by 67 percent of its starting value.
Say which one you mean.

## Try it yourself

Work these out before you read the answers that follow.

1. A probability is 0.2. What are the odds and the log-odds?
2. A model says $\ln(p/(1-p)) = -2 + 0.8x$. What probability does it give at
   $x = 3$?
3. A logistic slope for "smokes" in a model of passing a fitness test is
   $-0.5$. What does it do to the odds?
4. A Poisson model for daily complaints at a shop says
   $\ln(\text{average count}) = 1.2 + 0.25x$, where $x$ is the number of staff
   absent. What average count does it predict when 4 staff are absent, and what
   does each extra absence do?

**Answers.**

1. The odds are $0.2/0.8 = 0.25$, one to four. The log-odds is
   $\ln 0.25 \approx -1.386$.
2. The log-odds is $-2 + 0.8 \times 3 = 0.4$. The probability is
   $1/(1+e^{-0.4}) \approx 0.599$, about 60%.
3. It multiplies the odds by $e^{-0.5} \approx 0.607$, a fall of about 39% in
   the odds of passing. It does not say the probability falls by 39%.
4. The predicted average is $e^{1.2 + 1.0} = e^{2.2} \approx 9.0$ complaints a
   day. Each extra absence multiplies the average count by
   $e^{0.25} \approx 1.28$. In a count model, $e^{b_1}$ multiplies the average
   itself, not the odds.

## Where you meet this outside a textbook

Logistic regression runs inside decisions you meet every week. A bank's credit
score is, at heart, a predicted probability of default built from your repayment
history. An email filter scores each message's chance of being spam from the
words it contains. Hospitals use risk scores built from age, blood pressure,
and test results to decide who needs closer monitoring. In each case the
straight line on the log-odds scale keeps every prediction between 0 and 1, and
each coefficient says how much one factor multiplies the odds.

The curve itself is older than statistics as a subject. The Belgian
mathematician Pierre-François Verhulst used it in the 1830s and 1840s to model
a population that grows fast when small and levels off as it approaches a
ceiling, and he gave it the name *logistic*. The same S shape that describes a
population filling its habitat describes a probability filling its interval
from 0 to 1.

## Further reading

- [OpenIntro, Introduction to Modern Statistics, chapter 9](https://openintro-ims.netlify.app/model-logistic).
  A free textbook chapter on logistic regression with real datasets and
  exercises at a level a little above class 12.
- [OpenIntro, Introduction to Modern Statistics, chapter 26](https://openintro-ims.netlify.app/inf-model-logistic).
  How to decide whether a logistic coefficient is really different from zero,
  the question the undergraduate tier answers with a likelihood.
- [Germán Rodríguez, Logit models for binary data](https://grodri.github.io/glms/notes/c3.pdf).
  University lecture notes that start from the same odds and log-odds used here
  and build up to the full model. Read the first section for the two-by-two
  table worked in the style of this page.
- [NCERT class 12 mathematics](https://ncert.nic.in/textbook.php). The
  derivatives of exponential functions in the chapter on continuity and
  differentiability are all the calculus the steepness argument on this page
  uses.
