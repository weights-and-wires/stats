---
title: Generalised linear models
subtitle: What do you do when the response is a count, or a yes or no?
notes: |
  So far every line we fitted predicted a number on a continuous scale. Today the answer is a yes or a no, and we keep the straight line by changing what it predicts.
---

# Introduction

When the answer is yes or no, a straight line breaks.

Note:
We open with two questions from working life that a straight line can't answer well. Then we pin down the question for today and the route through it.

### Two questions a straight line can't answer {#two-questions}

- A hospital asks: will this patient be readmitted within thirty days? **Yes or no.**
- A call centre asks: how many complaints arrive in the next hour? **A count.**
- A probability must stay between 0 and 1
- A count can't go below 0

> [!KEY]
> Today's question: how do you keep a straight-line model when the answer is a yes or a no?

Note:
Both questions come up at work all the time, and neither answer is a number on a smooth scale. Ask the room for their own examples: churn or no churn, fraud or not, defects per batch. Today we build the tool for yes-or-no answers in detail, and we name the tool for counts at the end. Next, the example we carry through the whole talk.

### Pass or fail, from hours studied {#pass-or-fail video=straight-line-fails book=s-the-idea}

- Predict pass or fail from weekly hours studied
- The answer is pass (1) or fail (0), not a score
- A straight line through the 0s and 1s looks fine mid-range
- Far enough out, it predicts a chance above 1 or below 0

> [!QUESTION] Isn't a line that works in the middle good enough?
> Not near the edges. A predicted chance of 1.4 shows the shape is wrong.

Note:
This is the running example. Hours studied go in, and pass or fail comes out. Coding pass as 1 and fail as 0 lets you fit a line, and near the middle of the data it looks sensible. The trouble is at the ends. A line has no floor and no ceiling, so it eventually predicts impossible chances. The fix keeps the straight line but changes what it predicts.

### What you already know {#already-know}

From the chapter on the linear model, you can already:

- Fit a straight line $y = b_0 + b_1 x$ to data
- Read the slope $b_1$ as the change in $y$ for one more unit of $x$
- Use the line to predict $y$ for a new $x$

What's missing: a way to do this when $y$ is a yes or a no.

Note:
Remind the audience that the straight line from the previous chapter carries over almost unchanged. The intercept and the slope survive. What changes is the thing on the left-hand side of the equation. Instead of the response itself, the line will predict a transformed version of the chance of passing. The next slide lays out how we get there.

### The road ahead {#roadmap}

The talk climbs in four steps.

```mermaid
flowchart LR
  A["From probability to log-odds"] --> B["The logistic model"]
  B --> C["A worked example"]
  C --> D["Summary"]
```

Note:
First we see exactly why a straight line is the wrong shape for a chance, and make two changes of scale, to odds and then to log-odds. On that scale a straight line makes sense, and that gives the logistic model. We finish with a worked example using real numbers, the common mistakes, and a summary you can take back to work.

# From probability to log-odds

Two changes of scale turn a chance into a number a line can describe.

Note:
This section explains why a straight line fails for a probability, and then makes the two changes of scale that fix the problem: odds, then log-odds.

### A line has the wrong shape {#wrong-shape video=straight-line-fails book=s-the-idea}

Chance of passing against hours studied: an S-curve, and a straight line with the same slope at 6 hours.

```mermaid
xychart-beta
  title "S-curve versus straight line"
  x-axis "Hours studied per week" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
  y-axis "Predicted chance of passing" -0.3 --> 1.6
  line [0.047, 0.076, 0.119, 0.182, 0.269, 0.378, 0.5, 0.622, 0.731, 0.818, 0.881, 0.924, 0.953, 0.971, 0.982]
  line [-0.25, -0.125, 0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0, 1.125, 1.25, 1.375, 1.5]
```

Note:
On a scatter plot the points sit in two flat rows, fails at 0 and passes at 1, with more passes as hours rise. The true chance has to level off near 0 for very little study and near 1 for a lot. The S-curve does that. The straight line agrees with it at 6 hours and then keeps going, below 0 on the left and up to 1.5 on the right. We want the S-curve, and two changes of scale deliver it.

### The first change: odds {#odds video=odds book=s-the-idea}

If 80 of 100 students pass, $p = 0.8$, and 80 pass for every 20 who fail: odds of 4 to 1.

$$\text{odds} = \frac{p}{1-p}$$

| Probability $p$ | 0.2 | 0.5 | 0.8 | 0.9 |
|---|---|---|---|---|
| Odds | 0.25 | 1 | 4 | 9 |

Odds run from 0 to infinity, but they still can't go below 0.

> [!QUESTION] Are odds the same thing bookmakers quote?
> The same idea: the chance it happens compared with the chance it doesn't.

Note:
Odds state the same fact as a probability, in a different form. A 50-50 chance is odds of 1 to 1. Anything more likely than 50-50 has odds above 1. Odds have no ceiling, which already helps. They still have a floor at 0, so a straight line could still predict negative odds. The second change removes that floor.

### The second change: log-odds {#log-odds video=log-odds book=s-the-idea}

Take the natural logarithm of the odds. A 50-50 chance has log-odds $\ln(1) = 0$.

```mermaid
xychart-beta
  title "Log-odds of each probability"
  x-axis "Probability p" [0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95]
  y-axis "Log-odds" -3.5 --> 3.5
  line [-2.94, -2.2, -1.39, -0.85, -0.41, 0, 0.41, 0.85, 1.39, 2.2, 2.94]
```

Log-odds can be any number, positive or negative.

Note:
The logarithm turns the odds into a number with no floor and no ceiling. Below 50-50 the log-odds is negative, and above it the log-odds is positive. A probability of 0.8 and a probability of 0.2 sit the same distance either side of zero, at plus and minus 1.39. As the probability approaches 1 or 0, the log-odds runs off towards plus or minus infinity. That is the scale where a straight line finally makes sense.

### Why the log-odds scale, and not another? {#why-log-odds book=d-why-log-odds-and-not-some-other-squeeze}

- Odds can double from any starting point; a probability of 0.7 can't double
- Doubling the odds adds a fixed amount to the log-odds, which is what a line does
- Swap pass and fail, and the log-odds only changes sign: 0.9 gives 2.20, 0.1 gives -2.20

> [!QUESTION] Why not some other S-shaped curve?
> Others exist. This one turns "multiply the odds" into "add to the log-odds", which keeps coefficients easy to read.

Note:
A sharp audience asks why this squeeze in particular. The key is that odds multiply naturally. One extra hour can double your odds whether they started at 1 to 100 or 50 to 1. A logarithm turns that multiplying into adding, and adding a fixed amount per hour is exactly what a straight line describes. The scale also treats success and failure evenly. Next we put the line on this scale.

# The logistic model

A straight line for the log-odds bends into an S-curve for the chance.

Note:
This section builds the logistic regression model, shows how to get back from log-odds to a probability, and explains how to read a coefficient. It ends with the version for counts.

## The model

### A straight line for the log-odds {#logistic-model video=logistic-model book=s-the-idea}

A **logistic regression** fits a straight line to the log-odds, not to the probability:

$$\ln\left(\frac{p}{1-p}\right) = b_0 + b_1 x$$

- $p$ is the chance of passing
- $x$ is hours studied, $b_0$ the intercept, $b_1$ the slope
- The left-hand side, the log-odds, is also called the **logit**

> [!QUESTION] Where do $b_0$ and $b_1$ come from?
> Software fits them from the data. Today we read a fitted model; the undergraduate session shows the fitting.

Note:
This is the whole model. The right-hand side is the same straight line as in the linear model. Only the left-hand side has changed, from the response to the log-odds of a yes. Stress that the intercept and slope are still found from data; here we take them as given and learn to use them. Next, how to turn a log-odds back into a chance you can report.

### From log-odds back to a chance {#back-to-p video=logistic-model book=s-the-idea}

Two steps undo the two changes of scale.

```mermaid
flowchart LR
  A["Log-odds u = b₀ + b₁x"] -->|"exponentiate"| B["Odds = eᵘ"]
  B -->|"odds ÷ (1 + odds)"| C["Chance p"]
```

$$p = \frac{1}{1 + e^{-(b_0 + b_1 x)}}$$

Note:
To report a result, go back the way you came. Exponentiate the log-odds to get the odds. Then divide the odds by one plus the odds to get the probability. Those two steps combine into the single formula at the bottom, the logistic curve. Whatever the log-odds is, this formula returns a number between 0 and 1, so the impossible predictions are gone.

### The S-curve from the pilot model {#s-curve video=logistic-model book=s-the-idea}

Fitted model: log-odds $= -3 + 0.5x$.

```mermaid
xychart-beta
  title "Chance of passing, log-odds = -3 + 0.5x"
  x-axis "Hours studied per week" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
  y-axis "Chance of passing" 0 --> 1
  line [0.047, 0.076, 0.119, 0.182, 0.269, 0.378, 0.5, 0.622, 0.731, 0.818, 0.881, 0.924, 0.953, 0.971, 0.982]
```

Note:
This is the pilot model we use for the rest of the talk. On the log-odds scale it is a straight line rising by 0.5 per hour. On the probability scale it is this S-curve. It crosses 50% at 6 hours, where the log-odds is zero, and it flattens near 0 and near 1. Every value on the curve stays inside the range a chance can take.

## Reading the model

### What the slope tells you {#odds-multiplier video=odds-multiplier book=s-the-idea}

One more hour adds $b_1$ to the log-odds, so it **multiplies the odds** by $e^{b_1}$.

- Pilot model: $e^{0.5} \approx 1.65$, a 65% rise in the odds per hour
- The same multiplier at every level of study
- The chance moves 12 points from 6 to 7 hours, only 6 from 9 to 10

> [!QUESTION] Why not report "percentage points per hour"?
> That number changes along the curve. The odds multiplier holds everywhere.

Note:
This is the slide people get wrong at work. The slope is not a change in probability. It is a change in log-odds, which means a multiplier on the odds. In the pilot model each hour multiplies the odds by about 1.65. The probability gain depends on where you start: 50% to 62% from 6 to 7 hours, but 82% to 88% from 9 to 10. Report the odds multiplier, then give a few probabilities for typical cases.

### Beyond yes or no: counts {#counts video=counts book=s-the-idea}

A shop predicting complaints per day faces a **count**:

- A count can't be negative
- A count spreads out more when its average is higher
- **Poisson regression** fits a straight line to the logarithm of the average count

> [!TIP]
> Same recipe, different scale: log-odds for yes or no, log of the average for counts.

Note:
The same trick reaches further than pass or fail. For counts, the problem is the floor at zero and a spread that grows with the average. Poisson regression puts the straight line on the log of the average count, so the predicted average is always positive. The undergraduate session works through it in detail. For today, remember that the recipe is the same: pick the right scale, then fit a line on it.

# A worked example

The pilot model, $\ln(p/(1-p)) = -3 + 0.5x$, with real numbers.

Note:
This section runs the pilot model on two cases, a check at 6 hours and a prediction at 10 hours, and then lists the mistakes people make when they read a logistic model.

### A 50% pass rate as odds and log-odds {#worked-fifty video=worked-fifty-percent book=s-a-worked-example}

Students who study 6 hours a week pass at exactly 50%, so $p = 0.5$.

$$\text{odds} = \frac{0.5}{1 - 0.5} = 1, \qquad \ln(1) = 0$$

The model at $x = 6$ agrees:

$$-3 + 0.5 \times 6 = 0$$

Note:
Start with the easy case to build confidence. A 50% pass rate is odds of 1 to 1, and the log of 1 is zero. Plug 6 hours into the fitted line and you also get zero. So the model and the data agree at the point where passing and failing are equally likely. That gives us a reference point for the prediction on the next slide.

### Predicting for 10 hours a week {#worked-ten video=worked-ten-hours book=s-a-worked-example}

1. Log-odds: $-3 + 0.5 \times 10 = 2$
2. Odds: $e^2 \approx 7.39$
3. Chance: $p = 7.39 / 8.39 \approx 0.88$

About an 88% chance of passing, against 50% at 6 hours. Four extra hours multiplied the odds by $e^{0.5 \times 4} = e^2 \approx 7.4$.

> [!QUESTION] If the log-odds is 1, what is the chance?
> Odds $e^1 \approx 2.72$, so $p = 2.72 / 3.72 \approx 0.73$.

Note:
Walk through the three steps slowly, because this is the routine you will use every time. Compute the log-odds from the line. Exponentiate to get the odds. Convert the odds to a chance. Then put the answer in context: 88% at 10 hours against 50% at 6. Point out that four extra hours multiply the odds by e squared, not by four times 1.65.

### Common mistakes {#mistakes video=mistakes book=s-common-mistakes}

- **Slope as a change in probability.** It multiplies the odds.
- **Odds as probability.** Odds of 4 to 1 mean $p = 0.8$, not $p = 4$.
- **A line for the probability.** It escapes 0 to 1.
- **Adding multipliers.** Two extra hours give $e^{2b_1}$, not $2e^{b_1}$.
- **Log-odds for a count.** A count needs the log link of Poisson regression.

> [!TIP]
> A slope of 0.4 multiplies the odds by $e^{0.4} \approx 1.49$.

Note:
These mistakes show up in reports all the time. The most common is reading a slope of 0.5 as fifty percentage points. Multipliers compound: two hours at 1.65 each give about 2.72, which is e to the 1, not 3.3. And keep the scale matched to the response, log-odds for a yes or no and the log of the average for a count. The tip at the bottom is a quick check the audience can do in their heads.

# Summary

What to take back to work.

Note:
This section collects the key ideas, the formulas, a guide to which model fits which response, and a pointer to the next chapter.

### Key ideas {#key-ideas book=s-stepping-up}

- A straight line can predict impossible chances, below 0 or above 1
- Odds $= p/(1-p)$; log-odds can take any value
- Logistic regression fits a straight line to the log-odds
- On the probability scale, that line becomes an S-curve
- One more unit of $x$ multiplies the odds by $e^{b_1}$
- Counts use Poisson regression: a line for the log of the average count

Note:
Read these back as a story. The line fails for a chance. Two changes of scale give the log-odds. A line on the log-odds is logistic regression, and it bends into an S-curve for the chance. The slope is a multiplier on the odds. And the same recipe, with a different scale, handles counts.

### Formulas to remember {#formulas video=formulas book=s-the-formulas-you-need}

| Quantity | Formula |
|---|---|
| Odds | $p/(1-p)$ |
| Log-odds, the logit | $\ln\big(p/(1-p)\big)$ |
| Logistic model | $\ln\big(p/(1-p)\big) = b_0 + b_1 x$ |
| The S-curve | $p = 1/\big(1 + e^{-(b_0 + b_1 x)}\big)$ |
| Odds multiplier per unit of $x$ | $e^{b_1}$ |

Note:
Here are the five formulas in one place. The first two are the changes of scale. The third is the model. The fourth is the same model solved for the chance, which is what you use to report a prediction. The fifth is how you read the slope. With these five you can read any fitted logistic model.

### Which model when {#which-model}

Match the model to the kind of answer.

```mermaid
flowchart TD
  Q["What kind of answer?"] --> N["A number on a smooth scale"]
  Q --> Y["Yes or no"]
  Q --> C["A count: 0, 1, 2, ..."]
  N --> L["Straight-line model"]
  Y --> G["Logistic regression: line for the log-odds"]
  C --> P["Poisson regression: line for the log of the average"]
```

Note:
This is the decision you make before fitting anything. A measurement on a smooth scale goes to the ordinary straight-line model. A yes or no goes to logistic regression. A count goes to Poisson regression. In every case a straight line sits underneath; what changes is the scale it lives on.

### What's next {#whats-next book=s-stepping-up}

- The undergraduate session derives the S-curve and shows how software fits $b_0$ and $b_1$
- Every model so far has named a distribution for the data
- The next chapter, **resampling and rank methods**, asks what to do when you would rather not name one at all

> [!QUESTION] Is logistic regression still used, with machine learning around?
> Yes. It is a standard baseline, and its coefficients are easy to explain to a manager.

Note:
Close by pointing up and forward. Up: the undergraduate session explains why the S-curve is the right one and how the coefficients come from data. Forward: today, like every chapter before it, we picked a distribution for the data. The next chapter asks what happens when you would rather not commit to one at all. Thank the audience and take questions.
