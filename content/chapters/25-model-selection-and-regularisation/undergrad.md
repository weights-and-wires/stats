---
tier: undergrad
minutes: 20
sources:
  - "Weiss ch. 15"
  - "Wackerly §11.10"
questions:
  - q: "Derive the decomposition of expected prediction error into irreducible error, squared bias, and variance, and say which term a more flexible model always increases."
    a: "Write $Y_0 = f(x_0) + \\varepsilon$ with $\\mathbb{E}[\\varepsilon] = 0$ and $\\operatorname{Var}(\\varepsilon) = \\sigma^2$, and let $\\hat f(x_0)$ be trained on independent data. Add and subtract $\\mathbb{E}[\\hat f(x_0)]$ inside $\\mathbb{E}[(Y_0 - \\hat f(x_0))^2]$ and expand the square; the cross terms vanish because $\\varepsilon$ is independent of $\\hat f$ and has mean zero, and because $\\hat f(x_0) - \\mathbb{E}[\\hat f(x_0)]$ has mean zero. What remains is $\\sigma^2 + \\operatorname{Bias}(\\hat f(x_0))^2 + \\operatorname{Var}(\\hat f(x_0))$. A more flexible model always increases variance, because it has more freedom to move in response to which particular training sample it saw."
  - q: "Why does training error underestimate test error, and why does the gap between them grow with model flexibility?"
    a: "Training error is computed on the same data used to choose the model's parameters, so the fitting procedure has already optimised against exactly those residuals. Test error is computed on data the fit never saw, so it reflects only how well the fitted pattern generalises. A more flexible model can drive training error arbitrarily close to zero by bending around the specific noise in the training sample, which widens the gap, while a rigid model has little room to chase noise in the first place and so has a smaller gap."
  - q: "State the closed-form expression for leave-one-out cross-validation in a linear model, and explain what the leverage term $h_{ii}$ is doing in it."
    a: "For a linear smoother with hat matrix $H = X(X^\\top X)^{-1}X^\\top$, leave-one-out cross-validation equals $\\frac{1}{n}\\sum_i \\left(\\frac{y_i - \\hat y_i}{1 - h_{ii}}\\right)^2$ using only the fit on the full data, with no need to refit $n$ times. The leverage $h_{ii}$ measures how much observation $i$ influences its own fitted value; dividing by $1 - h_{ii}$ inflates the residual of a high-leverage point to approximate what its residual would have been had that point been excluded from fitting, since a high-leverage point pulls the fit toward itself and so understates its own left-out error."
  - q: "Explain, geometrically, why the lasso produces coefficients that are exactly zero while ridge regression does not."
    a: "Both penalised regressions can be written as minimising the residual sum of squares subject to a budget on the coefficients: $\\sum_j \\beta_j^2 \\le t$ for ridge, a disc, and $\\sum_j |\\beta_j| \\le t$ for the lasso, a diamond with corners on the axes. The unconstrained least-squares solution sits outside both shapes for a small enough budget, and the constrained solution is the point where the smallest RSS contour ellipse first touches the boundary. An ellipse is far more likely to first touch a diamond exactly at one of its corners, where one or more coordinates are zero, than to touch a smooth disc at a point with a zero coordinate, which happens only in a coincidence of alignment."
  - q: "Two candidate models are compared by 10-fold cross-validation, and the same folds were used earlier to pick the number of predictors in one of the models. What has gone wrong, and what fixes it?"
    a: "The cross-validation estimate of that model's error is now optimistic, because the folds used to evaluate it are the same folds that were used to choose it, so the reported performance reflects some fitting to the evaluation data rather than genuine generalisation. This is the same trap as testing on training data, one level up. The fix is nested cross-validation: an outer loop holds out data purely for evaluation, and the entire selection procedure, including which predictors to use, is repeated from scratch inside each outer training fold."
---

Weiss opened with the vocabulary that names the mistake: training error can go
to zero while test error does not, and adjusted $R^2$ pays a rough,
after-the-fact penalty for it. Neither claim was derived, and the penalty was
never justified beyond "it corrects for adding predictors." This tier derives
the decomposition that makes the trade-off exact, and it replaces the rough
penalty with two families of tools: methods that estimate test error
directly by holding data back, and methods that change what fitting means so
that overfitting is harder to do in the first place.

## What you already know

- $\operatorname{MSE}(\hat\theta) = \operatorname{Var}(\hat\theta) +
  \operatorname{Bias}(\hat\theta)^2$ for a point estimator.
- Ordinary least squares chooses $\hat\beta$ to minimise the residual sum of
  squares $\sum_i (y_i - x_i^\top \beta)^2$.
- Expectation is linear, and for independent random variables variances add.
- A statistic computed from a sample is itself a random variable with a
  distribution induced by resampling.
- $R^2 = 1 - \text{RSS}/\text{TSS}$, and it cannot decrease when a predictor
  is added.

## Expected prediction error, decomposed

Fix a point $x_0$ and suppose $Y_0 = f(x_0) + \varepsilon$, with
$\mathbb{E}[\varepsilon] = 0$, $\operatorname{Var}(\varepsilon) = \sigma^2$,
and $\varepsilon$ independent of the training data used to build an estimate
$\hat f$ of $f$. The **expected prediction error** at $x_0$ is

$$\mathbb{E}\left[(Y_0 - \hat f(x_0))^2\right] = \sigma^2 + \operatorname{Bias}(\hat f(x_0))^2 + \operatorname{Var}(\hat f(x_0))$$

where $\operatorname{Bias}(\hat f(x_0)) = \mathbb{E}[\hat f(x_0)] - f(x_0)$ and
the variance and expectation are taken over the randomness in the training
data. The derivation adds and subtracts $\mathbb{E}[\hat f(x_0)]$ inside the
square; the cross terms disappear because $\varepsilon$ has mean zero and is
independent of $\hat f$, and because $\hat f(x_0) - \mathbb{E}[\hat
f(x_0)]$ has mean zero by construction.

The three terms have different sources. $\sigma^2$ is the **irreducible
error**: noise in $Y_0$ itself that no function of $x_0$ can predict away.
Squared bias is the error from a model too rigid to represent $f$, and
variance is the error from a model sensitive enough to move with whichever
training sample it happened to see. A straight line fit to a curved
relationship carries bias that no amount of data removes. A high-degree
polynomial fit to a small sample carries variance that shrinks only as the
sample grows, and that variance is exactly what produced the wiggly curve of
the school tier.

## Why training error is optimistic

Training error is $\frac{1}{n}\sum_i (y_i - \hat f(x_i))^2$, computed on the
same $(x_i, y_i)$ used to choose $\hat f$. Because the fitting procedure
minimises this quantity directly, it is a downward-biased estimate of
$\mathbb{E}[(Y_0 - \hat f(x_0))^2]$ at a fresh $x_0$: the fit has already
been optimised against the specific residuals it is being judged on.

As model flexibility increases, training error decreases monotonically,
approaching zero for a model with enough parameters to interpolate every
point. Test error does not follow it down. It decreases while added
flexibility reduces bias faster than it adds variance, reaches a minimum, and
then increases as added flexibility adds variance faster than it reduces
bias. The gap between the two curves, at any fixed flexibility, is exactly
the optimism that training error carries as an estimate of test error, and
that gap widens as flexibility grows.

```demo
{ "id": "bias-variance", "caption": "Fit polynomials of increasing degree to a noisy sample and watch training error fall while test error turns upward." }
```

## Estimating test error without a separate population

A single train-test split wastes data and depends on which rows happened to
land in the test set. **$k$-fold cross-validation** splits the data into $k$
roughly equal folds, fits the model $k$ times, each time leaving one fold out
for evaluation and training on the rest, and averages the $k$ held-out
errors:

$$\text{CV}_{(k)} = \frac{1}{k}\sum_{j=1}^{k} \text{MSE on fold } j \text{, model fit without fold } j$$

**Leave-one-out cross-validation** is the case $k = n$: fit on all but one
point, predict that point, and repeat for every point. Refitting $n$ times
looks expensive, but for a linear model it is not. With hat matrix
$H = X(X^\top X)^{-1}X^\top$ and $h_{ii}$ its $i$-th diagonal entry,

$$\text{CV}_{(n)} = \frac{1}{n}\sum_{i=1}^{n}\left(\frac{y_i - \hat y_i}{1 - h_{ii}}\right)^2$$

using only the single fit on the full data. The leverage $h_{ii}$ measures
how strongly observation $i$ pulls the fitted line toward itself; dividing by
$1 - h_{ii}$ corrects for that pull and recovers what the residual would have
been had point $i$ been left out honestly.

## Penalising complexity directly

Cross-validation estimates test error by simulation. **AIC** and **BIC**
instead estimate it, or a related quantity, from a single fit by penalising
the number of parameters $k$ in the model, using the maximised log-likelihood
$\hat\ell$:

$$\text{AIC} = -2\hat\ell + 2k \qquad \text{BIC} = -2\hat\ell + k\ln n$$

Under normal errors, $-2\hat\ell$ for a linear model is $n\ln(\text{RSS}/n)$
plus a constant that does not depend on the model, so comparing AIC across
nested linear models reduces to comparing $n\ln(\text{RSS}/n) + 2k$. Both
criteria reward a smaller residual sum of squares and penalise more
parameters; they differ in how hard they penalise. BIC's penalty $k\ln n$
exceeds AIC's penalty $2k$ once $n > 7$, so BIC prefers smaller models than
AIC does as the sample grows, and the choice between them is a choice about
what each is trying to estimate, not only about how large to make a penalty.

## Ridge regression

**Ridge regression** minimises the residual sum of squares plus a penalty on
the size of the coefficients:

$$\hat\beta_{\text{ridge}} = \operatorname*{arg\,min}_\beta \sum_{i=1}^n (y_i - x_i^\top\beta)^2 + \lambda\sum_{j=1}^p \beta_j^2$$

Unlike ordinary least squares, this has a closed form for any $\lambda \ge
0$:

$$\hat\beta_{\text{ridge}} = (X^\top X + \lambda I)^{-1}X^\top y$$

As $\lambda \to 0$, $\hat\beta_{\text{ridge}}$ approaches the ordinary least
squares estimate. As $\lambda \to \infty$, it shrinks every coefficient
toward zero. The penalty introduces bias, because $\hat\beta_{\text{ridge}}$
no longer targets $\beta$ exactly, but it reduces variance, because adding
$\lambda I$ before inverting makes the matrix better conditioned and less
sensitive to small changes in the data. When predictors are highly
correlated, $X^\top X$ is close to singular and ordinary least squares
coefficients swing wildly between samples; ridge trades some of that
variance for a controlled amount of bias, and the net effect on expected
prediction error is often a reduction.

## The lasso

The **lasso** replaces the squared penalty with an absolute-value penalty:

$$\hat\beta_{\text{lasso}} = \operatorname*{arg\,min}_\beta \sum_{i=1}^n (y_i - x_i^\top\beta)^2 + \lambda\sum_{j=1}^p |\beta_j|$$

There is no general closed form. The qualitative difference from ridge is
that the lasso sets some coefficients to exactly zero, performing variable
selection as a side effect of fitting. The reason is geometric. Write the
penalised problem as minimising the RSS subject to a budget:
$\sum_j \beta_j^2 \le t$ for ridge, a disc in coefficient space, and
$\sum_j |\beta_j| \le t$ for the lasso, a diamond with corners on the axes.
The fitted coefficients sit at the point where the smallest elliptical RSS
contour first touches the constraint region. An ellipse touching a diamond
is likely to first make contact at a corner, where one or more coordinates
are exactly zero; an ellipse touching a smooth disc almost never touches at a
point with a zero coordinate, because that would require the ellipse's axis
to align exactly with a coordinate axis.

## Assumptions and when they fail

- **Independent, identically distributed folds.** Cross-validation assumes
  the data points are exchangeable, so that any fold is as representative as
  any other. Time-ordered data violates this: evaluating on a fold that
  precedes its training fold in time lets the model see the future, and a
  forward-chaining split is needed instead.
- **The future resembles the past.** Every test-error estimate, however
  computed, estimates error on data drawn from the same distribution as the
  training data. Under distribution shift, a model validated carefully can
  still fail in deployment, because the quantity being estimated is no
  longer the one that matters.
- **A single fit approximates $k$ refits, for AIC and BIC.** Both criteria
  assume the maximised log-likelihood is a valid stand-in for how the model
  would perform on new data, which relies on standard regularity conditions
  on the likelihood. Under model misspecification the comparison across
  models is still informative, but the criteria stop estimating the
  quantities their names promise.
- **Predictors on a common scale, for ridge and the lasso.** Both penalties
  sum $\beta_j^2$ or $|\beta_j|$ across predictors measured in whatever units
  they arrived in. A predictor measured in millimetres gets a coefficient a
  thousand times smaller than the same predictor measured in metres, so the
  same $\lambda$ penalises it a thousand times less. Standardise every
  predictor to unit variance before fitting either method.
- **The same data is not used to select $\lambda$ and to report the error.**
  Choosing $\lambda$ by whichever value minimises cross-validated error, then
  reporting that same minimised value as the model's error, repeats the
  training-error mistake one level up. Report error on data untouched by the
  entire selection process, $\lambda$ included.

## A worked example

The following code standardises a small simulated dataset, fits ridge
regression at a few penalty strengths, and compares the resulting
coefficients against ordinary least squares.

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(0)
n, p = 30, 5
X = rng.normal(size=(n, p))
X = (X - X.mean(0)) / X.std(0)          # standardise predictors
beta_true = np.array([2.0, -1.0, 0.0, 0.0, 0.5])
y = X @ beta_true + rng.normal(scale=1.5, size=n)

XtX = X.T @ X
beta_ols = np.linalg.solve(XtX, X.T @ y)

for lam in (0.0, 1.0, 10.0):
    beta_ridge = np.linalg.solve(XtX + lam * np.eye(p), X.T @ y)
    print(lam, np.round(beta_ridge, 2))
```

At $\lambda = 0$ the ridge solution matches `beta_ols` exactly. As $\lambda$
rises to 1 and then 10, the large coefficients lose the most in absolute
terms: the first falls from about 1.97 to 1.42. The two coefficients that
are truly zero barely move, and the fourth ends slightly larger in magnitude
than its least-squares value, because ridge shrinks along the principal
directions of the design rather than coordinate by coordinate. Ridge cannot
tell a truly zero coefficient from a small one, which is why it never sets
any coefficient to zero.

## Stepping up

This tier treated AIC and BIC as two penalties applied to the same
log-likelihood, without asking what each is actually trying to estimate, and
it stated that cross-validation approximates test error without describing
what can go wrong when a procedure both selects and evaluates a model from
the same folds. The postgraduate tier derives AIC as an estimate of expected
Kullback-Leibler divergence and BIC as a Laplace approximation to a marginal
likelihood, which explains their disagreement as a difference in target
rather than a difference in harshness. It also states the theorem that no
single penalty can be both consistent for model identification and optimal
for prediction, gives ridge a Bayesian derivation, and states the theory
behind why the lasso recovers the right variables under specific conditions
on the design matrix.
