---
title: Model selection and regularisation
subtitle: How do you choose among models without fooling yourself?
notes: |
  Every model in this course so far assumed that somebody had already picked the right one. Today we look at how you make that pick, and at the trap that makes a model look brilliant on the data that built it and poor on everything else.
---

# Introduction

A model that marks its own work always gives itself a good grade.

Note:
This section sets up the trap with an example everyone in the room has lived through, then lays out the route for the talk.

### Memorising last year's paper {#memorising video=two-fits book=s-the-idea}

- Student A memorises last year's exam answers word for word
- Student B learns the method behind them
- On **last year's** paper, A scores perfectly
- On **this year's** paper, same ideas in new words, B wins

> [!KEY]
> The chapter's question: how do you choose among models without fooling yourself?

Note:
Start with the exam story, because it is the whole chapter in miniature. Memorising wins on the exact paper you practised on and fails on the one that counts. A statistical model can do the same thing: it can match the data you fitted it to perfectly and still predict badly. Ask the room whether they have seen a dashboard model that looked great in the pitch and fell over in production. That is the trap we are going to name, measure, and fix.

### The road ahead {#roadmap}

You already fit a straight line by least squares and met $R^2$. Today you judge such fits honestly.

```mermaid
flowchart LR
  A["The trap: fitting too well"] --> B["The fix: hold data back"]
  B --> C["R² and adjusted R²"]
  C --> D["Summary"]
```

Note:
You know how to fit a line and read R squared from the chapter on fitting a line, and the last chapter tested claims without naming a distribution. None of that told you which model to fit in the first place. We start with the trap itself, using small datasets where every number is visible. Then we see the fix, which is to keep some data away from the model. Last, we look at R squared, the number people most often use to compare models, and its corrected version.

# The trap

Fitting the data in front of you is not the same as predicting the data you have not seen.

Note:
In this section we watch a model win on its own data and lose on everyone else's, with real numbers, so the trap stops being a slogan.

## Two fits to the same data

### A line and a wiggly curve {#two-fits video=two-fits book=s-the-idea}

Data on 12 students: hours studied and exam mark.

- **A straight line** misses most points by a little
- **A wiggly curve**, allowed to bend as much as it likes, passes through all 12 points
- Judged on these 12 students, the curve has **zero error** and wins

> [!QUESTION] Isn't zero error the goal?
> Not on the data you fitted. Zero error there means the model had enough freedom to absorb the noise too.

Note:
Picture the scatter of 12 points. The line refuses to chase individual students, so it misses each one slightly. The curve bends to hit every point. On the only data we have looked at, the curve looks perfect. Pause here and ask which one the audience would bet on for a thirteenth student. Most people's instinct says the line, and the next slide says why.

### Zero error is the trap {#zero-error video=new-students book=s-the-idea}

- The curve found a shape through 12 noisy points, not a rule about studying
- Its extra bends exist to hit awkward points, and they won't repeat
- **Training error**: how well a model fits the data used to build it
- **Test error**: how well it does on data it has never seen

> [!KEY]
> Only test error tells you how the model behaves once it leaves your desk.

Note:
Those bends are chasing noise: the student who had a bad day, the one who guessed well. A thirteenth student brings their own noise, unrelated to those. So training error measures pattern plus noise matched, while test error measures pattern alone. Stress the vocabulary, because the rest of the talk uses these two terms constantly. Next, a dataset small enough to check by hand.

## Three rules, one held-out test

### The tutor's data {#tutor-data book=d-three-models-one-held-out-test}

Revision hours and marks out of 100. Four students are locked away before any rule is built.

| | Hours | Marks |
|---|---|---|
| Training set (8 students) | 1 to 8 | 36, 48, 52, 50, 65, 69, 67, 73 |
| Test set (4 students) | 2, 4, 5, 7 | 42, 59, 62, 66 |

Three rules, from rigid to flexible:

- **The mean**: predict 57.5 for everyone
- **The line**: least squares gives $\hat y = 35 + 5x$
- **The memoriser**: copy the training student with the same hours

Note:
Every number in this example can be checked on paper. The test students are locked away before any rule is built. The three rules span the range: the mean ignores hours entirely, the line uses one slope, and the memoriser is the extreme of flexibility, a lookup table. The line's slope of 5 marks per hour and intercept of 35 come straight from the least-squares formulas you already know.

### Training error against test error {#tutor-results book=d-three-models-one-held-out-test}

Mean squared error on each set, rounded to two decimals:

| Rule | Training MSE | Test MSE |
|---|---|---|
| Mean (too rigid) | 144.75 | 83.75 |
| Line | 13.5 | 11.25 |
| Memoriser (too flexible) | 0 | 31.75 |

> [!WARNING]
> Ranked by training error, the memoriser wins. Ranked by test error, it loses to the line by a wide margin.

Note:
Read the table one column at a time. On the training data the memoriser is perfect, which is what memorising means. On the test students its error is nearly three times the line's. The mean is bad on both, for a different reason we come to in a moment. The ranking flips between the two columns, and that flip is the entire chapter in one table.

### Why the memoriser loses {#two-helpings book=d-three-models-one-held-out-test}

```mermaid
xychart-beta
  title "Test MSE on the 4 held-out students"
  x-axis ["Mean", "Line", "Memoriser"]
  y-axis "Test MSE" 0 --> 90
  bar [83.75, 11.25, 31.75]
```

The memoriser carries **two helpings of noise**: the copied student's and the predicted student's. At 4 hours its miss was $4 + 5 = 9$ marks.

Note:
Look at the 4-hour students. The training student scored 5 marks below the line, and the test student scored 4 marks above it. The memoriser copied the first one's bad luck and then met the second one's good luck, so it missed by 9. The line averaged the noise away across all eight training points, so it carries only the noise of the student it predicts. That is why a flexible model loses on unseen data.

### Too simple is also wrong {#too-simple video=trade-off book=s-the-idea}

```mermaid
flowchart LR
  A["Too simple: misses the pattern"] --> B["In between: generalises"]
  C["Too complex: chases the noise"] --> B
```

> [!QUESTION] Isn't underfitting the safe mistake?
> No. The mean rule's test MSE was over seven times the line's. Too simple is wrong on every student, systematically.

Note:
The mean rule ignores the fact that marks rise by about 5 per extra hour, so it misses that pattern on everyone, trained or tested. Too complex chases noise; too simple refuses to see the pattern. The model you want sits between the two. Keep this picture in mind: the undergraduate tier turns it into a precise formula. The question now is how you find the middle in practice.

# The fix: hold data back

Stop letting a model mark its own work.

Note:
This section turns the lesson into a procedure you can use on Monday: lock some data away, and judge every model on it.

### The train-test split {#test-set video=test-set book=s-the-idea}

```mermaid
flowchart LR
  D["All data"] --> T["Training set"]
  D --> H["Test set, locked away"]
  T --> F["Fit every candidate model"]
  F --> S["Score each on the test set"]
  H --> S
  S --> P["Pick the smallest test error"]
```

> [!QUESTION] If I peek at test errors to pick a model, is it still a test set?
> No. Use a third piece, a validation set, to choose; touch the test set once to report.

Note:
Split before you fit anything. The models never see the test rows while fitting. You compare them on the test set and keep the one with the smallest test error, even if it lost on training error. The question in the box is the most common way teams fool themselves: trying five models against the test set and keeping the winner turns the test set into training data. The three-way split is train, validate, test.

### Leave one out, by hand {#leave-one-out book=d-try-it-yourself-leave-one-out}

Data $y = 4, 7, 5, 9, 10$, predicted by their mean. Cover each point and predict it from the other four.

| Left out | 4 | 7 | 5 | 9 | 10 |
|---|---|---|---|---|---|
| Mean of the rest | 7.75 | 7 | 7.5 | 6.5 | 6.25 |
| Error | −3.75 | 0 | −2.5 | 2.5 | 3.75 |

- Training MSE, using the mean 7 of all five: $26/5 = 5.2$
- Leave-one-out MSE: $40.625/5 = 8.125$

> [!QUESTION] Why is the honest error bigger?
> An included point drags the mean towards itself. Each error is $5/4$ of its residual.

Note:
This is cross-validation in its simplest form, and it fits on one page. Each point takes a turn as the test set. Even a model with one number in it, the mean, looks better on its own data than on held-out data: 5.2 against 8.125. Point to the first column: the ordinary residual is minus 3, the leave-one-out error is minus 3.75, exactly five quarters of it. The undergraduate tier shows the same pattern holds for every least-squares fit.

# R² and adjusted R²

The most quoted model score has the same trap built in.

Note:
People compare models by R squared all the time. This section shows why that rewards extra predictors, and how adjusted R squared charges for them.

### The formulas you need {#formulas video=formulas book=s-the-formulas-you-need}

Mean squared error, on training data or on a test set:

$$\text{MSE} = \frac{1}{n}\sum_{i=1}^{n} (y_i - \hat y_i)^2$$

$R^2$ compares leftover error with the error of always predicting $\bar y$:

$$R^2 = 1 - \frac{\text{RSS}}{\text{TSS}}$$

- $\text{RSS} = \sum_i (y_i - \hat y_i)^2$, the error left after fitting
- $\text{TSS} = \sum_i (y_i - \bar y)^2$, the variation before fitting

Note:
Mean squared error is the average squared gap between what happened and what the model predicted. The same formula gives a training error or a test error depending on which rows you feed it. R squared asks what fraction of the original variation the model removed. If RSS equals TSS, the model did no better than the mean and R squared is zero. If RSS is zero, R squared is one.

### R² can only go up {#r-squared-rises video=r-squared book=s-the-idea}

- Add a predictor, even pure random noise, and $R^2$ never falls
- Fitting can give a useless predictor a tiny coefficient that trims RSS by a sliver
- So "R² went up" is no evidence that a predictor belongs

> [!QUESTION] My model with five predictors has a higher R² than one with one predictor. Isn't it better?
> Not necessarily. Five predictors will always fit at least as well. Ask whether the gain earns its place.

Note:
This is the trap again in a smaller form. The fitting procedure is free to set a useless predictor's coefficient to zero and change nothing, so R squared cannot go down. Usually it finds a small nonzero value that matches some noise, and R squared ticks up. Picture a 40-student study where one predictor gives 0.60 and five give 0.63. The extra four predictors bought very little. Adjusted R squared is the tool that makes this judgement.

### Adjusted R² charges for predictors {#adjusted-formula book=d-why-adjusted-r-2-has-that-shape}

With $p$ predictors and $n$ observations:

$$R^2_{\text{adj}} = 1 - (1 - R^2)\frac{n - 1}{n - p - 1}$$

Rewritten, it compares two spreads:

$$R^2_{\text{adj}} = 1 - \frac{\text{RSS}/(n - p - 1)}{\text{TSS}/(n - 1)}$$

Each divisor is the number of data points minus the number of things estimated. A predictor that cuts RSS by less than its share makes $R^2_{\text{adj}}$ fall.

Note:
The first form is the one you compute with. The second form shows why it has that shape. The bottom is the sample variance of y, a spread around one estimated number. The top is the spread around the fitted model, which estimated an intercept and p slopes. Every coefficient lets the model bend closer to the data and uses up one data point's worth of honest evidence, so it shrinks the divisor. Next we put numbers in.

### Worked example: coffee and marks {#worked-example video=worked-example book=s-a-worked-example}

$n = 10$ students. Model A: study hours, $p = 1$, $R^2 = 0.72$. Model B adds cups of coffee, $p = 2$, $R^2 = 0.75$.

$$R^2_{\text{adj,A}} = 1 - 0.28 \times \tfrac{9}{8} = 1 - 0.315 = 0.685$$

$$R^2_{\text{adj,B}} = 1 - 0.25 \times \tfrac{9}{7} = 1 - 0.321 = 0.679$$

Note:
Walk through it slowly. For model A, one minus R squared is 0.28, and the factor is n minus 1 over n minus p minus 1, which is 9 over 8. That gives 0.685. For model B, one minus R squared is 0.25, and with two predictors the factor is 9 over 7. That gives 0.679, rounded to three places. R squared went up when coffee was added. The next slide asks what the adjusted values say.

### Does coffee earn its place? {#compare video=compare book=s-a-worked-example}

| | $R^2$ | $R^2_{\text{adj}}$ |
|---|---|---|
| A: hours | 0.72 | 0.685 |
| B: hours and coffee | 0.75 | 0.679 |

- $R^2$ rose; adjusted $R^2$ fell slightly
- With only 10 students, the gain is too small to pay for a predictor

> [!QUESTION] Does a high adjusted R² prove the model is right?
> No. It says the fit is good for its number of predictors, not that the relationship is real, causal, or stable.

Note:
Here is the comparison side by side. Someone who looked only at R squared would keep the coffee. Adjusted R squared says the extra predictor is not paying for itself with a sample this small. The question in the box matters at work: adjusted R squared is computed from the training data alone, so it is a rough correction, not a replacement for a held-out test.

### Adding predictors one at a time {#adjusted-path book=d-why-adjusted-r-2-has-that-shape}

```mermaid
xychart-beta
  title "n = 20 students, one more predictor each step"
  x-axis "Predictors p" [1, 2, 3, 4, 5]
  y-axis "Score" 0.4 --> 0.7
  line [0.500, 0.620, 0.640, 0.650, 0.655]
  line [0.472, 0.575, 0.573, 0.557, 0.532]
```

Upper line: $R^2$ climbs every step. Lower line: $R^2_{\text{adj}}$ peaks at two predictors.

> [!QUESTION] Can adjusted R² be negative?
> Yes. With $n = 10$, $p = 3$, $R^2 = 0.2$, it is $-0.2$.

Note:
The upper line is plain R squared, rising at every step as it must. The lower line is adjusted R squared, which peaks at two predictors and falls after that. The third, fourth, and fifth predictors each bought a sliver of fit and cost a whole degree of freedom. A negative adjusted value says the three predictors together are worse than predicting the mean, once you charge for them.

# Summary

Note:
We close with the mistakes to avoid, the ideas and formulas to keep, and where the course goes next.

### Common mistakes {#mistakes video=mistakes book=s-common-mistakes}

- Judging or comparing models on the rows that fitted them
- Adding a predictor because $R^2$ went up
- Treating a small dataset as safe from overfitting
- Reading a high adjusted $R^2$ as proof the model is correct

> [!QUESTION] Does this happen at large scale?
> Yes. Google Flu Trends screened about 50 million search terms against 1152 weekly flu figures. By 2013 it estimated over twice the official rate.

Note:
Run through the four mistakes quickly; each one is a version of letting the model mark its own work. The small-data point surprises people, so stress it: a flexible model with few points has little to constrain its shape. The Google Flu story shows the trap at scale. Picking the best of a huge number of candidates on the same data that scores them rewards flexibility, not truth.

### Key ideas {#key-ideas book=s-stepping-up}

- Error on the data that built a model flatters the model
- Hold back a test set before you fit anything, and judge models there
- Too simple misses the pattern; too complex chases the noise
- $R^2$ can only rise as you add predictors
- Adjusted $R^2$ charges for each predictor, a rough first correction

> [!KEY]
> The model worth trusting is the one with the smallest error on data it never saw.

Note:
These five lines are the take-home message. If the audience remembers one thing, it should be the key idea at the bottom. Everything else in the chapter, at every level, is a more careful way of estimating error on unseen data or of making a model less able to chase noise.

### Formulas to remember {#formulas-summary book=s-the-formulas-you-need}

| Quantity | Formula | Use it to |
|---|---|---|
| Mean squared error | $\frac{1}{n}\sum (y_i - \hat y_i)^2$ | Score a model on training or test data |
| $R^2$ | $1 - \text{RSS}/\text{TSS}$ | Measure fit; never falls with more predictors |
| Adjusted $R^2$ | $1 - (1 - R^2)\frac{n - 1}{n - p - 1}$ | Compare fits with different numbers of predictors |

Note:
Three formulas carry this session. Mean squared error is the workhorse, and it becomes a training or a test error depending on the rows. R squared measures fit but rewards every predictor. Adjusted R squared corrects for the number of predictors. When you can hold data back, a test error is the more honest of the comparisons.

### What's next {#whats-next video=where-next book=s-stepping-up}

- The undergraduate tier splits prediction error into bias and variance
- Cross-validation estimates test error by holding back each part of the data in turn
- Ridge and the lasso predict better by refusing to fit the training data perfectly
- Next chapter, **Causal questions**: a model that predicts well still says nothing about what happens if you change something

Note:
This tier named the trap and gave a first fix. The next level makes "too simple misses, too complex chases noise" into an exact formula, and introduces cross-validation and two shrinkage methods. After that, the course turns to causal questions. A model can predict sales from advertising spend very well and still tell you nothing about what happens if you double the spend. That is where we go next.
