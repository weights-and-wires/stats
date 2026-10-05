---
title: Fitting a line, derived
subtitle: Given one measurement, what is your best guess at the other?
notes: |
  The school version of this chapter handed you two formulas and showed you
  how to use them. Today we earn them: we write down a model for how the data
  were generated, derive the least squares line with calculus, and work out
  how much the slope would wobble from one sample to the next.
---

# Introduction

From a rule you were given to a model you can reason with.

Note:
Before any derivation, let's be clear about what was missing last time and
what we're about to add.

### From a rule to a model {#from-rule video=known book=s-what-you-already-know}

- School tier: $b = S_{xy}/S_{xx}$ and $a = \bar y - b\bar x$, asserted, not derived
- No account of noise: a ninth student with the same hours scores differently
- This tier: a model for the noise, a derivation, and the slope's own uncertainty

> [!QUESTION] Why bother deriving formulas that already work?
> Because the derivation tells you which assumptions each result needs, and so what breaks when they fail.

Note:
The study-hours example from the school tier gave us the line 43.57 plus 3.76
x. That line is a fact about eight students. A manager wants to know whether
3.76 would survive a different eight students, and that question needs a
model of where the marks came from. Stress that every result today comes with
its conditions attached, which is the practical payoff.

### What you already know {#what-you-know book=s-what-you-already-know}

- $S_{xx} = \sum_i (x_i - \bar x)^2$, $S_{xy} = \sum_i (x_i - \bar x)(y_i - \bar y)$, and $r = S_{xy}/\sqrt{S_{xx}S_{yy}}$
- Expectation is linear, with no assumption about dependence
- For independent variables, the variance of a sum is the sum of the variances
- $\operatorname{Var}(aX) = a^2 \operatorname{Var}(X)$ for a constant $a$
- An estimator is unbiased when its expectation equals its target

Note:
These five facts are the whole toolkit. Notice that linearity of expectation
needs no independence, but the variance of a sum does. That distinction
decides which of today's results survive dependent data and which don't, so
flag it here and come back to it in the assumptions section.

### Roadmap {#roadmap}

1. **The model and the estimates:** the regression model, the normal equations, the solution
2. **How good is the slope?** Unbiasedness, variance, and estimating $\sigma^2$
3. **Explaining variation:** SST = SSR + SSE, $R^2$, and regression to the mean
4. **Assumptions and the worked example:** what breaks, and a check in code
5. **Summary**

Note:
We climb in four steps. First the model and the calculus. Then the
statistical properties of the slope. Then the decomposition of variation,
which ends at regression to the mean. Then the assumptions, one at a time,
with numbers on how badly each failure hurts.

# The model and the estimates

Write down how the data arise, then minimise.

Note:
This section sets up the model and derives the two estimates from scratch.
By the end, the school formulas follow from calculus alone.

## The model

### The simple linear regression model {#model video=model book=s-the-model-behind-the-line}

$$Y_i = \beta_0 + \beta_1 x_i + \varepsilon_i, \qquad i = 1,\dots,n$$

- The $x_i$ are fixed, known numbers; the marks are random
- $\varepsilon_1,\dots,\varepsilon_n$ are independent
- $\mathbb{E}[\varepsilon_i] = 0$ and $\operatorname{Var}(\varepsilon_i) = \sigma^2$ for every $i$

> [!QUESTION] Why treat hours as fixed when students chose them?
> The model describes marks given the hours you observed. It asks nothing about how hours arose.

Note:
Here's the model. Each mark is a straight-line function of hours plus an
error. The three conditions on the errors, independence, mean zero, and
constant variance, are the ones we'll lean on, and each one gets a slide in
the assumptions section. Treating x as fixed is a modelling choice: we
condition on the hours we saw.

### What the error term carries {#error-term book=s-the-model-behind-the-line}

```mermaid
flowchart LR
  X["Hours xᵢ"] --> L["Population line β₀ + β₁xᵢ"]
  L --> P["Add error εᵢ"]
  E["Sleep, paper, ordinary noise"] --> P
  P --> Y["Observed mark Yᵢ"]
```

$$\mathbb{E}[Y_i] = \beta_0 + \beta_1 x_i, \qquad \operatorname{Var}(Y_i) = \sigma^2$$

Note:
The error is everything about a student's mark that hours don't explain: how
well they slept, how the paper was set, ordinary noise. Because each Y is a
function of a random error, it's random too. The population line is the
average mark at each hours value, and real students scatter around it. Our
job is to estimate beta zero and beta one from one sample.

## Deriving the estimates

### The least squares criterion {#criterion video=derive book=s-deriving-the-least-squares-estimates}

$$S(\beta_0, \beta_1) = \sum_{i=1}^n (y_i - \beta_0 - \beta_1 x_i)^2$$

- A function of two unknowns, the intercept and the slope
- Minimise it: set both partial derivatives to zero
- No assumption about the distribution of $\varepsilon_i$ enters here

Note:
The criterion is the same one the school tier described in words: total
squared vertical gap. What's different is that we can treat it as a
function of two variables and minimise it with calculus. Stress the last
bullet. The derivation is pure algebra, so its answer holds whatever shape
the errors have.

### The normal equations {#normal-equations book=s-deriving-the-least-squares-estimates}

$$\frac{\partial S}{\partial \beta_0} = 0 \;\Longrightarrow\; \sum_{i=1}^n y_i = n\beta_0 + \beta_1 \sum_{i=1}^n x_i$$

$$\frac{\partial S}{\partial \beta_1} = 0 \;\Longrightarrow\; \sum_{i=1}^n x_i y_i = \beta_0 \sum_{i=1}^n x_i + \beta_1 \sum_{i=1}^n x_i^2$$

- Dividing the first by $n$: $\bar y = \beta_0 + \beta_1 \bar x$
- So $\hat\beta_0 = \bar y - \hat\beta_1 \bar x$, and the line passes through $(\bar x, \bar y)$

Note:
Differentiate, and both derivatives carry a factor of minus 2 that drops
out. What's left are the normal equations: two linear equations in two
unknowns. The first one already tells you something useful. The fitted line
goes through the point of means by construction, which is the fact the
school tier noticed at 5.5 hours. Next we solve the second equation.

### Solving for the slope {#collapse book=d-finishing-the-derivations}

Substitute $\beta_0 = \bar y - \beta_1 \bar x$ into the second equation:

$$\sum x_iy_i - n\bar x\bar y = \beta_1\Big(\sum x_i^2 - n\bar x^2\Big)$$

- Left side is $S_{xy}$; the bracket is $S_{xx}$

$$\hat\beta_1 = \frac{S_{xy}}{S_{xx}}$$

Note:
Substitute the intercept into the second normal equation and rearrange. The
left side is the computational form of S x y, and the bracket is the
computational form of S x x. So the slope is S x y over S x x, the same
formula the school tier asserted. It's a theorem, not a rule. One check
remains: is this stationary point actually a minimum?

### A minimum, not a saddle {#minimum book=d-finishing-the-derivations}

$$\nabla^2 S = 2\begin{bmatrix} n & \sum x_i \\ \sum x_i & \sum x_i^2\end{bmatrix}, \qquad \det = 4nS_{xx}$$

- Positive definite whenever $S_{xx} > 0$, so $S$ is strictly convex
- The stationary point is the unique global minimum
- Study-hours data: $4 \times 8 \times 42 = 1344 > 0$

> [!QUESTION] What if every $x_i$ is the same?
> Then $S_{xx} = 0$, every line through $(\bar x, \bar y)$ fits equally well, and the slope isn't defined.

Note:
The Hessian doesn't depend on the betas, its top-left entry is positive, and
its determinant is 4 n times S x x. So whenever the hours aren't all equal,
the criterion is a bowl with one bottom. The degenerate case is worth a
moment: if every student studied the same hours, the data can't tell you
anything about a slope. That idea, that the spread of x carries the
information, returns in the next section.

# How good is the slope?

Treat the slope as a random variable and find its mean and variance.

Note:
The estimate 3.76 came from one sample. This section asks how it would
behave across samples: where it centres and how much it spreads.

## Mean and variance

### The slope is a weighted sum {#weighted-sum video=unbiased book=s-the-estimator-s-mean-and-variance}

$$\hat\beta_1 = \sum_{i=1}^n c_i Y_i, \qquad c_i = \frac{x_i - \bar x}{S_{xx}}$$

- The weights are fixed numbers, because the $x_i$ are fixed
- $\sum_i c_i = 0$
- $\sum_i c_i x_i = 1$

Note:
This rewriting is the key move. The slope is a linear combination of the
random marks, with weights that depend only on the hours. Points far from the
mean hours get the largest weights, in either direction. The two weight
identities do all the work on the next two slides, so make sure the room
believes them: the first because deviations sum to zero, the second because
it reduces to S x x over S x x.

### Unbiasedness {#unbiased book=s-the-estimator-s-mean-and-variance}

$$\mathbb{E}[\hat\beta_1] = \sum_i c_i(\beta_0 + \beta_1 x_i) = \beta_0 \sum_i c_i + \beta_1 \sum_i c_i x_i = \beta_1$$

- Used only linearity of expectation and $\mathbb{E}[\varepsilon_i] = 0$

> [!QUESTION] Do the errors need to be normal for this?
> No. The shape of the error distribution never entered, and neither did independence.

Note:
Take expectations term by term. The intercept term vanishes because the
weights sum to zero, and the slope term survives because the weighted x's sum
to one. So the slope is unbiased. Stress the conditions. We used mean-zero
errors and linearity of expectation, nothing else. That's why unbiasedness
survives most of the assumption failures we'll see later.

### The variance of the slope {#variance video=variance book=s-the-estimator-s-mean-and-variance}

Independence lets the variance of the sum split:

$$\operatorname{Var}(\hat\beta_1) = \sigma^2 \sum_i c_i^2 = \sigma^2 \cdot \frac{\sum_i (x_i - \bar x)^2}{S_{xx}^2} = \frac{\sigma^2}{S_{xx}}$$

- Needs independence and constant variance
- More noise means a wobblier slope; more spread in $x$ means a steadier one

Note:
Here independence matters, because we need the variance of a sum to be the
sum of the variances. Constant variance lets us pull sigma squared out. The
result is sigma squared over S x x. Read it as a ratio: noise in the marks on
top, spread in the hours on the bottom. The bottom is something you often
control, which the next slide makes concrete.

### Where you measure matters {#design-matters book=s-the-estimator-s-mean-and-variance}

Three designs with $n = 8$ and $\sigma \approx 1.09$:

```mermaid
xychart-beta
  title "SD of the slope, σ/√Sxx"
  x-axis ["Clustered 5,6 (Sxx 2)", "Spread 2 to 9 (Sxx 42)", "Ends 2,9 (Sxx 98)"]
  y-axis "SD of slope" 0 --> 0.8
  bar [0.770, 0.168, 0.110]
```

> [!QUESTION] So put every point at the two extremes?
> It minimises variance, but leaves no points in between to check that the line is straight.

Note:
Same number of students, three placements of the hours. Clustered at 5 and
6, the slope's standard deviation is about 0.77. Spread evenly from 2 to 9,
it's about 0.17. Piled at the two ends, about 0.11. So where you place your
measurements matters, not only how many you take. The catch is in the
question: an extreme design is blind to curvature.

## Estimating the noise

### Estimating sigma squared {#sigma-hat video=sigma-hat book=s-estimating-sigma-2}

$$\text{RSS} = \sum_i (y_i - \hat y_i)^2, \qquad \hat\sigma^2 = \frac{\text{RSS}}{n-2}$$

- The normal equations force $\sum_i e_i = 0$ and $\sum_i e_i x_i = 0$
- Two constraints leave $n - 2$ residuals free, and $\mathbb{E}[\text{RSS}] = (n-2)\sigma^2$

> [!QUESTION] Why $n - 2$ and not $n$?
> Fitting spends two degrees of freedom, one per estimate. Dividing by $n$ would understate $\sigma^2$.

Note:
Sigma squared is rarely known, so we estimate it from the residuals. The
residuals aren't free: the two normal equations, evaluated at the solution,
say they sum to zero and are uncorrelated with x. That leaves n minus 2 free
residuals. It's the same logic as dividing by n minus 1 for the sample
variance, with one more parameter estimated. For our students, sigma hat is
about 1.09 marks.

# Explaining variation

Split the spread in $y$ into what the line explains and what it leaves.

Note:
We've studied the slope. This section looks at the fit as a whole, and ends
at the least intuitive consequence of fitting a line.

## Partitioning variance

### SST = SSR + SSE {#partition video=partition book=s-partitioning-variance-sst-ssr-sse-and-r}

$$y_i - \bar y = (\hat y_i - \bar y) + (y_i - \hat y_i)$$

$$\underbrace{\sum_i (y_i - \bar y)^2}_{\text{SST}} = \underbrace{\sum_i (\hat y_i - \bar y)^2}_{\text{SSR}} + \underbrace{\sum_i (y_i - \hat y_i)^2}_{\text{SSE}}$$

- Cross term: $\sum_i (\hat y_i - \bar y)e_i = \hat\beta_1\big(\sum_i x_ie_i - \bar x\sum_i e_i\big) = 0$

Note:
Every deviation from the mean splits into an explained piece and a leftover
piece. Square and sum, and you'd expect a cross term, but it vanishes. The
reason is the same two residual constraints from the last slide: residuals
sum to zero and are uncorrelated with x. SSE is the RSS we already met under
another name.

### R squared three ways {#r-squared book=s-partitioning-variance-sst-ssr-sse-and-r}

$$R^2 = \frac{\text{SSR}}{\text{SST}} = 1 - \frac{\text{SSE}}{\text{SST}} = \frac{S_{xy}^2}{S_{xx}S_{yy}} = r^2$$

```mermaid
pie title "Study hours: SST = 601.5"
  "SSR, explained" : 594.38
  "SSE, left over" : 7.12
```

Note:
R squared is the explained share of the total. It equals the school formula,
S x y squared over S x x S y y, and it equals r squared. For our eight
students, SST is 601.5, SSR about 594.4, and SSE about 7.1, so R squared is
about 0.988. The pie makes the point: almost all the variation in marks lines
up with hours. Next, what the fitted line does to extreme values.

## Regression to the mean

### Standardise both variables {#standardise video=regression-mean book=s-regression-to-the-mean}

- $z_x = (x - \bar x)/s_x$ and $z_y = (y - \bar y)/s_y$, with $s_x = \sqrt{S_{xx}/(n-1)}$
- The slope rewrites as $\hat\beta_1 = r\, s_y/s_x$

$$\hat y - \bar y = r\,\frac{s_y}{s_x}(x - \bar x) \;\Longrightarrow\; \hat z_y = r\, z_x$$

> [!KEY]
> In standard units, the prediction is $r$ times the input.

Note:
Express both variables in standard deviations from their means. Because r
is S x y over the square root of S x x S y y, the slope is r times s y over s
x. Substitute, divide both sides by s y, and the fitted line becomes z hat of
y equals r times z of x. That one equation is regression to the mean.

### Predictions are pulled towards the mean {#pulled book=s-regression-to-the-mean}

```mermaid
xychart-beta
  title "Predicted z of y against z of x"
  x-axis "z of x" [-2, -1, 0, 1, 2]
  y-axis "Predicted z of y" -2 --> 2
  line [-2, -1, 0, 1, 2]
  line [-1.4, -0.7, 0, 0.7, 1.4]
  line [-0.8, -0.4, 0, 0.4, 0.8]
```

Lines for $r = 1$, $0.7$, and $0.4$. Whenever $|r| < 1$, $|\hat z_y| < |z_x|$ for every $z_x \ne 0$.

> [!QUESTION] Does this mean the effect of studying fades?
> No. It's algebra of the fitted line, true for any two imperfectly correlated variables.

Note:
At r equal to 1, predictions match inputs. At 0.7, a student two standard
deviations above average on hours is predicted 1.4 above on marks. At 0.4,
only 0.8 above. Nothing is fading over time. The line shrinks every
prediction towards the mean whenever correlation is imperfect. For our data r
is 0.994, so the pull is tiny: 1.43 standard deviations in becomes 1.42 out.

### The regression fallacy {#fallacy book=d-the-regression-fallacy-and-the-symmetric-line}

- Fitted values have variance $r^2 s_y^2$; the data have $s_y^2$
- The population's spread doesn't shrink, only the predictions' spread does
- Top scorers on one test fall back on a retest, with no learning effect at all
- Flight instructors concluded praise hurt and criticism helped: the same identity

> [!WARNING]
> Selecting on an extreme value and remeasuring guarantees a move towards the mean. Without a comparison group, it looks like an effect.

Note:
Here's the same fact as a variance identity. Predictions are less spread out
than the data, and the missing part is the residual variance. People mistake
this for a causal effect all the time. Kahneman's flight instructors praised
the best landings and criticised the worst, then saw the praised pilots get
worse and the criticised ones improve. That's the identity, not psychology.

# Assumptions and the worked example

What each assumption buys, and what it costs to lose it.

Note:
Every result today came with conditions. This section breaks them one at a
time and puts numbers on the damage, then checks our formulas in code.

## When assumptions fail

### Five assumptions, five failure modes {#assumptions video=assumptions book=s-assumptions-and-when-they-fail}

| Assumption | If it fails |
|---|---|
| Linearity | Residuals against $x$ show a curve |
| Independence | Reported standard error too small |
| Constant variance | Slope unbiased, but not minimum variance, and $\sigma^2/S_{xx}$ is wrong |
| $x$ measured exactly | Slope biased towards zero |
| No missing effect | Slope biased, not only noisy |

Note:
Here are the five. Linearity is checked with a residual plot. Independence
and constant variance protect the variance formula, not unbiasedness. The
last two are worse: they bias the slope itself, and more data doesn't help.
The next two slides put numbers on the most damaging cases.

### Dependence hurts more than unequal variance {#dependence book=d-assumptions-broken-one-at-a-time}

Simulation: 30 time-ordered points, errors $\varepsilon_t = 0.8\,\varepsilon_{t-1} + \eta_t$.

```mermaid
xychart-beta
  title "Coverage of a nominal 95% interval for the slope"
  x-axis ["Nominal level", "Unequal variance", "AR errors, φ = 0.8"]
  y-axis "Coverage %" 0 --> 100
  bar [95, 93, 49]
```

- True SD of slope about 0.24; reported standard error about 0.078

Note:
With autocorrelated errors in time order, the slope stays unbiased, but the
usual formula reports a standard error about three times too small. The
nominal 95 percent interval covers the true slope about half the time. With
independent errors whose spread grows across the range, coverage drops only
to about 93 percent. The first bar is the nominal level, which independent errors attain.
Dependence is the assumption to worry about first.

### Errors in x bias the slope {#errors-in-x book=d-assumptions-broken-one-at-a-time}

Observe $W = X + U$, with $U$ independent noise of variance $\sigma_U^2$:

$$\hat\beta_1 \to \beta_1 \cdot \frac{\sigma_X^2}{\sigma_X^2 + \sigma_U^2}$$

- Example: $Y = 3X + \varepsilon$, $\sigma_X^2 = \sigma_U^2 = 1$, slope tends to $1.5$
- Two million simulated points give 1.499

> [!QUESTION] Can more data fix it?
> No. More data sharpens the estimate of the wrong number.

Note:
If the predictor is measured with noise, the slope isn't merely imprecise.
It's pulled towards zero by a factor that depends on how much of x's variance
is noise. With equal signal and noise variance, a true slope of 3 comes out
as 1.5, and two million points pin down 1.5 very precisely. This is the same
attenuation the correlation chapter found for rho.

## Worked example

### Checking the formulas in code {#worked-code video=worked book=s-a-worked-example}

```python
import numpy as np
from scipy import stats

x = np.array([2, 3, 4, 5, 6, 7, 8, 9])
y = np.array([50, 55, 59, 64, 66, 70, 72, 78])

fit = stats.linregress(x, y)
resid = y - (fit.intercept + fit.slope * x)
sigma_hat = np.sqrt(np.sum(resid ** 2) / (len(x) - 2))
se_slope = sigma_hat / np.sqrt(np.sum((x - x.mean()) ** 2))
print(fit.slope, fit.intercept, fit.rvalue ** 2, se_slope)
```

Note:
Here's the school dataset again, fitted with scipy, and the formulas from
today computed by hand next to it. The residual sum of squares is divided by
n minus 2, and the standard error of the slope is sigma hat over the square
root of S x x. Run it live if you can. The output is on the next slide.

### Reading the output {#worked-output book=s-a-worked-example}

| Quantity | Value |
|---|---|
| Slope $\hat\beta_1$ | 3.76 |
| Intercept $\hat\beta_0$ | 43.56 |
| $R^2$ | 0.988 |
| $\hat\sigma$ | 1.09 marks |
| SE of slope, $\hat\sigma/\sqrt{S_{xx}}$ | 0.17 |

> [!QUESTION] Why 43.56 here and 43.57 in the school tier?
> The school tier rounded the slope to 3.76 before computing $\bar y - b\bar x$.

Note:
The slope and R squared match the school tier. The intercept differs in the
second decimal only because of rounding. The extra piece is the standard error:
0.17 against a slope of 3.76. An estimate compared with its own standard
error is the first hint of a test statistic, and a later chapter on
confidence intervals turns that hint into a rigorous claim.

# Summary

The model, the estimates, and their conditions.

Note:
Let's collect the results, with the conditions each one needs, and point to
what the next chapter builds.

### Key ideas {#key-ideas book=s-stepping-up}

- Model: $Y_i = \beta_0 + \beta_1 x_i + \varepsilon_i$, errors mean zero, independent, constant variance
- Normal equations give $\hat\beta_1 = S_{xy}/S_{xx}$, with no distributional assumption
- $\hat\beta_1$ is unbiased; its variance $\sigma^2/S_{xx}$ needs independence and constant variance
- SST = SSR + SSE, and $R^2 = r^2$
- $\hat z_y = r\,z_x$: predictions regress towards the mean
- Errors in $x$ and omitted effects bias the slope

Note:
Six ideas. The pattern to remember is which condition each result needs.
The estimates need nothing. Unbiasedness needs mean-zero errors. The variance
formula needs independence and constant variance. And two failures, noisy x
and a missing effect, bias the slope itself.

### Formulas to remember {#formulas-to-remember}

$$\hat\beta_1 = \frac{S_{xy}}{S_{xx}}, \quad \hat\beta_0 = \bar y - \hat\beta_1\bar x, \quad \operatorname{Var}(\hat\beta_1) = \frac{\sigma^2}{S_{xx}}$$

$$\hat\sigma^2 = \frac{\text{RSS}}{n-2}, \quad R^2 = \frac{\text{SSR}}{\text{SST}} = r^2, \quad \hat z_y = r\,z_x$$

- Study hours: $\hat\beta_1 \approx 3.76$, $\hat\sigma \approx 1.09$, SE $\approx 0.17$, $R^2 \approx 0.988$

Note:
Six formulas. Keep the worked numbers beside them as a check on your own
arithmetic. If you remember one structural fact, make it sigma squared over S
x x, because it tells you both how to read a slope's uncertainty and how to
design a study that shrinks it.

### Which assumption protects what? {#which-assumption}

```mermaid
flowchart TD
  A["Mean-zero errors"] --> U["Unbiased slope"]
  B["Independence"] --> V["Variance σ²/Sxx is right"]
  C["Constant variance"] --> V
  D["x measured exactly"] --> U
  E["No omitted effect"] --> U
  F["Linearity"] --> U
```

Note:
Use this as a diagnostic map. If someone reports a slope and you suspect
noisy x or an omitted variable, the estimate itself is in doubt. If you
suspect clustered or time-ordered data, the estimate may be fine but its
standard error isn't. Separating those two kinds of failure is most of
applied regression.

### What comes next {#whats-next video=where-next book=s-stepping-up}

- A fitted line is a guess; calling it good means saying how it behaves on unseen data
- That needs a language for uncertainty: **probability as a measure**, the next chapter
- The postgraduate tier recasts all of this as projection onto a column space
- There, SST = SSR + SSE becomes Pythagoras, and many predictors cost nothing extra

Note:
We used expectation and variance freely today without asking what
probability is. The next chapter builds that foundation, which later
chapters need to turn a standard error into a confidence interval. If you
want the geometry, the postgraduate tier repackages every result here as an
orthogonal projection, and that view extends unchanged to many predictors.
