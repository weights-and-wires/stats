---
tier: undergrad
minutes: 21
sources:
  - "Wackerly §11.5–11.14"
  - "Weiss ch. 15–16"
questions:
  - q: "Derive $\\mathbb{E}[\\hat{\\boldsymbol\\beta}] = \\boldsymbol\\beta$ from $\\mathbf y = X\\boldsymbol\\beta + \\boldsymbol\\varepsilon$, and say which assumption the derivation uses."
    a: "Substitute the model into the estimator: $\\hat{\\boldsymbol\\beta} = (X^\\top X)^{-1}X^\\top \\mathbf y = (X^\\top X)^{-1}X^\\top(X\\boldsymbol\\beta + \\boldsymbol\\varepsilon) = \\boldsymbol\\beta + (X^\\top X)^{-1}X^\\top\\boldsymbol\\varepsilon$. Taking expectations, treating $X$ as fixed, gives $\\mathbb{E}[\\hat{\\boldsymbol\\beta}] = \\boldsymbol\\beta + (X^\\top X)^{-1}X^\\top\\mathbb{E}[\\boldsymbol\\varepsilon]$. The result follows because $\\mathbb{E}[\\boldsymbol\\varepsilon] = \\mathbf 0$; nothing about the variance of $\\boldsymbol\\varepsilon$ or its distribution is needed for unbiasedness."
  - q: "Show that testing $H_0: \\mu_A = \\mu_B = \\mu_C$ by regression on two group indicators gives the same F statistic as the school tier's ANOVA table."
    a: "Code fertiliser A as the baseline and fit $y = \\beta_0 + \\beta_1 D_B + \\beta_2 D_C + \\varepsilon$. The fitted coefficients are $\\hat\\beta_0 = \\bar x_A$, $\\hat\\beta_1 = \\bar x_B - \\bar x_A$, $\\hat\\beta_2 = \\bar x_C - \\bar x_A$, and the residuals are each observation's deviation from its own group mean, so the full model's residual sum of squares equals SSW. Dropping both indicators leaves $y = \\beta_0 + \\varepsilon$, whose fitted value is the grand mean everywhere, so its residual sum of squares is SST. The F statistic for testing $\\beta_1 = \\beta_2 = 0$ is $\\frac{(\\text{SST}-\\text{SSW})/2}{\\text{SSW}/(N-3)} = \\frac{\\text{SSB}/(k-1)}{\\text{SSW}/(N-k)}$, which is the school tier's F exactly."
  - q: "Why is a prediction interval for a new observation always wider than a confidence interval for the mean response at the same $x_0$?"
    a: "The confidence interval for the mean response only has to account for how precisely $\\hat y_0$ estimates $\\mathbb E[Y \\mid x_0]$, which is uncertainty in the fitted line itself. A new observation also carries its own error term $\\varepsilon$ around that mean, an irreducible source of spread that no amount of data removes. The prediction interval's variance formula adds a $\\sigma^2$ term for that individual error on top of the estimation variance, which is why its half-width has a $1 + x_0^\\top(X^\\top X)^{-1}x_0$ under the square root instead of $x_0^\\top(X^\\top X)^{-1}x_0$."
  - q: "A dataset has two predictors that are highly correlated with each other. What does this do to the individual coefficient estimates, and what does it not do?"
    a: "High correlation between two columns of $X$ inflates $\\operatorname{Var}(\\hat{\\boldsymbol\\beta})=\\sigma^2(X^\\top X)^{-1}$ for the coefficients on those two predictors, because $X^\\top X$ becomes close to singular and its inverse has large entries. That makes the individual coefficients unstable and their standard errors large, so a $t$-test on either one alone may fail to reach significance even when the predictors jointly matter. It does not make $\\hat{\\boldsymbol\\beta}$ biased, and it does not damage the model's fitted values or its overall F test, both of which stay well behaved."
---

The school tier gave you a rule for comparing several group means and a
description of what a multiple regression does, and treated the two as
separate techniques that happen to look alike. They are the same technique.
This tier writes both as one object, a matrix equation, and every formula the
school tier asked you to trust drops out of manipulating that equation.

## What you already know

- $\operatorname{Var}(X) = \mathbb{E}[(X - \mathbb{E}[X])^2]$, and for
  independent random variables the variance of a sum is the sum of the
  variances.
- The least-squares line for a single predictor is the line that minimises
  the sum of squared vertical distances between the data and the line.
- You can multiply, transpose, and invert matrices, and
  $(AB)^\top = B^\top A^\top$.
- A chi-square random variable with $k$ degrees of freedom is a sum of $k$
  independent squared standard normal variables, and the ratio of two
  independent chi-square variables, each divided by its own degrees of
  freedom, has an F distribution.
- Comparing the variation between groups to the variation within them tells
  you whether group differences are larger than chance alone would produce.

## The model in matrix form

Collect the $n$ responses into a vector $\mathbf y$, and every input, one
column per predictor, into an $n \times p$ **design matrix** $X$. A column of
1s in $X$ supplies the intercept. A continuous predictor such as rainfall
fills a column with its own values. A categorical predictor with $k$
categories fills $k - 1$ columns of indicator variables, one per category
other than a chosen baseline, so that a group's membership is read off which
indicator equals 1.

The **linear model** states that

$$\mathbf y = X\boldsymbol\beta + \boldsymbol\varepsilon$$

where $\boldsymbol\beta$ is a $p \times 1$ vector of unknown weights and
$\boldsymbol\varepsilon$ is an $n \times 1$ vector of unobserved errors,
satisfying $\mathbb{E}[\boldsymbol\varepsilon] = \mathbf{0}$ and
$\operatorname{Var}(\boldsymbol\varepsilon) = \sigma^2 I$: every error has
mean zero, the same variance $\sigma^2$, and errors are uncorrelated with each
other. $X$ is treated as fixed, known constants, and its columns are assumed
linearly independent, so $X$ has full column rank $p$.

## Least squares and the normal equations

Choose $\hat{\boldsymbol\beta}$ to minimise the residual sum of squares,

$$\operatorname{RSS}(\boldsymbol\beta) = (\mathbf y - X\boldsymbol\beta)^\top(\mathbf y - X\boldsymbol\beta)$$

Differentiating with respect to $\boldsymbol\beta$ and setting the result to
zero gives the **normal equations**,

$$X^\top X \boldsymbol\beta = X^\top \mathbf y$$

Because $X$ has full column rank, $X^\top X$ is invertible, and the unique
solution is

$$\hat{\boldsymbol\beta} = (X^\top X)^{-1} X^\top \mathbf y$$

```demo
{ "id": "least-squares-line", "caption": "Drag the points and watch the fitted line, the residuals, and R-squared move together." }
```

## Properties of the estimator

Substituting the model into $\hat{\boldsymbol\beta}$ gives
$\hat{\boldsymbol\beta} = \boldsymbol\beta + (X^\top X)^{-1}X^\top\boldsymbol\varepsilon$,
which separates the estimator into the truth plus a linear function of the
noise. Taking expectations, and using $\mathbb{E}[\boldsymbol\varepsilon]=\mathbf 0$
alone, gives

$$\mathbb{E}[\hat{\boldsymbol\beta}] = \boldsymbol\beta$$

so $\hat{\boldsymbol\beta}$ is unbiased regardless of how the errors are
distributed. Using $\operatorname{Var}(\boldsymbol\varepsilon) = \sigma^2 I$
and the rule for the variance of a linear transformation gives

$$\operatorname{Var}(\hat{\boldsymbol\beta}) = \sigma^2(X^\top X)^{-1}$$

**Gauss-Markov theorem.** Under these assumptions alone, with no normality
required, $\hat{\boldsymbol\beta}$ is the **best linear unbiased estimator**
of $\boldsymbol\beta$: among every estimator that is a linear function of
$\mathbf y$ and unbiased for $\boldsymbol\beta$, ordinary least squares has the
smallest variance. "Best" is a narrow claim. It compares $\hat{\boldsymbol\beta}$
only against other linear unbiased estimators, so a biased estimator, or a
nonlinear one built for a specific non-normal error distribution, is allowed
to beat it.

## Testing individual coefficients and groups of them

Add normality, $\boldsymbol\varepsilon \sim N(\mathbf 0, \sigma^2 I)$, and
write $\hat\sigma^2 = \operatorname{RSS}/(n-p)$ for the estimated error
variance. A single coefficient is tested with

$$t = \frac{\hat\beta_j}{\hat\sigma\sqrt{[(X^\top X)^{-1}]_{jj}}} \sim t_{n-p}$$

comparing $H_0: \beta_j = 0$ against a two-sided alternative.

Testing several coefficients at once needs the **general linear hypothesis**,
$H_0: C\boldsymbol\beta = \mathbf d$, where $C$ picks out a set of linear
combinations of $\boldsymbol\beta$ to constrain. Fit the model twice: once as
given (the full model), and once forcing the constraint (the reduced model),
and compare their residual sums of squares with

$$F = \frac{(\operatorname{RSS}_{\text{reduced}} - \operatorname{RSS}_{\text{full}})/q}{\operatorname{RSS}_{\text{full}}/(n-p)} \sim F_{q,\, n-p}$$

where $q$ is the number of constraints in $C\boldsymbol\beta = \mathbf d$. A
single coefficient's $t$-test is the special case $q = 1$.

## ANOVA is regression on indicator variables

Take the school tier's three-fertiliser example. Coding fertiliser A as the
baseline, fit $y = \beta_0 + \beta_1 D_B + \beta_2 D_C + \varepsilon$, where
$D_B$ and $D_C$ are indicators for fertilisers B and C. Least squares gives
$\hat\beta_0 = \bar x_A$, $\hat\beta_1 = \bar x_B - \bar x_A$, and
$\hat\beta_2 = \bar x_C - \bar x_A$, because those are exactly the weights
that make each fitted value equal its own group's mean. The full model's
residuals are then each plant's deviation from its own group mean, so

$$\operatorname{RSS}_{\text{full}} = \text{SSW}$$

Dropping both indicators leaves $y = \beta_0 + \varepsilon$, whose only fitted
value is the grand mean, so $\operatorname{RSS}_{\text{reduced}} = \text{SST}$.
The general linear hypothesis $H_0: \beta_1 = \beta_2 = 0$, tested with $q = 2$
constraints, gives

$$F = \frac{(\text{SST} - \text{SSW})/2}{\text{SSW}/(N-3)} = \frac{\text{SSB}/(k-1)}{\text{SSW}/(N-k)}$$

which is the school tier's ANOVA F statistic, unchanged. Analysis of variance
is not analogous to regression on indicator variables. It is regression on
indicator variables, and the F test the school tier computed from a table of
sums of squares is the same F test this tier computed from comparing two
fitted models.

## Confidence intervals and prediction intervals

For a new input vector $x_0$, the fitted value is $\hat y_0 = x_0^\top\hat{\boldsymbol\beta}$.
A confidence interval for the mean response $\mathbb E[Y \mid x_0]$ is

$$\hat y_0 \pm t_{n-p,\,\alpha/2}\, \hat\sigma\sqrt{x_0^\top (X^\top X)^{-1} x_0}$$

A prediction interval for one new observation at $x_0$ is

$$\hat y_0 \pm t_{n-p,\,\alpha/2}\, \hat\sigma\sqrt{1 + x_0^\top (X^\top X)^{-1} x_0}$$

The extra 1 under the square root is the variance $\sigma^2$ of the new
observation's own error term, on top of the uncertainty in estimating the
mean. A prediction interval is always wider, because it answers a harder
question: not "where is the average", but "where will one more point land".

## Diagnostics

A residual plot, fitted values against residuals, should show no pattern. A
curve suggests a missing term; a fan shape suggests the error variance is not
constant. **Leverage**, the diagonal entries of
$H = X(X^\top X)^{-1}X^\top$, measures how unusual a point's predictor values
are; a high-leverage point can pull the fitted line toward itself. **Cook's
distance** combines leverage with the size of a point's residual into a single
number, flagging observations whose removal would move the fitted
coefficients substantially.

## Assumptions and when they fail

- **Linearity.** The model assumes the response is linear in the parameters,
  not in the raw predictors; a squared term or an interaction still fits this
  framework. A genuinely nonlinear relationship in the parameters needs a
  different model entirely.
- **Independence.** Clustered or time-ordered data violate it, and the
  standard errors above understate the true uncertainty in the same way a
  clustered sample understates a sampling error.
- **Constant variance.** When $\operatorname{Var}(\varepsilon_i)$ changes
  across observations, $\hat{\boldsymbol\beta}$ stays unbiased, but it is no
  longer the minimum-variance linear unbiased estimator, and the formula
  $\sigma^2(X^\top X)^{-1}$ for its variance is wrong.
- **Normality.** Needed for the $t$ and $F$ distributions to be exact at any
  sample size. Without it, $\hat{\boldsymbol\beta}$ is still unbiased and its
  variance formula still holds, and the $t$ and $F$ statistics remain
  approximately valid for large $n$.
- **Full column rank.** Two predictors that are exact linear combinations of
  each other make $X^\top X$ singular, and $\hat{\boldsymbol\beta}$ has no
  unique solution.

## A worked example

Reuse the school tier's data: heights in centimetres for fertilisers A, B, and
C, four plants each. Coding A as the baseline gives the design matrix

$$X = \begin{bmatrix} 1&0&0 \\ \vdots&\vdots&\vdots \\ 1&1&0 \\ \vdots&\vdots&\vdots \\ 1&0&1 \\ \vdots&\vdots&\vdots \end{bmatrix}, \qquad \mathbf y = (10,12,11,13,14,16,15,15,9,11,10,8)^\top$$

with the first column of 1s, the second column marking fertiliser B, and the
third marking fertiliser C. Fitting this by least squares recovers
$\hat\beta_0 = 11.5$, $\hat\beta_1 = 3.5$, $\hat\beta_2 = -2.0$, exactly the
group means and their gaps from the baseline. The following code checks the
claim with `numpy`.

```python
import numpy as np

y = np.array([10, 12, 11, 13, 14, 16, 15, 15, 9, 11, 10, 8], dtype=float)
X = np.zeros((12, 3))
X[:, 0] = 1
X[4:8, 1] = 1   # fertiliser B
X[8:12, 2] = 1  # fertiliser C

beta_hat, rss_full, *_ = np.linalg.lstsq(X, y, rcond=None)
rss_reduced = np.sum((y - y.mean()) ** 2)  # model with intercept only
q, df = 2, 12 - 3
F = ((rss_reduced - rss_full[0]) / q) / (rss_full[0] / df)
print(beta_hat, F)  # [11.5, 3.5, -2.0], F = 23.25
```

`rss_full` is 12, matching SSW; `rss_reduced` is 74, matching SST; and the
computed $F$ is 23.25, matching the school tier's ANOVA table to the decimal.

## Stepping up

This tier assumed $X$ has full column rank and stated Gauss-Markov without
proving it, and it treated the F test's exactness as a fact about the $t$ and
chi-square distributions rather than showing where those distributions come
from. The postgraduate tier reframes least squares as an orthogonal
projection of $\mathbf y$ onto the column space of $X$, and gets the entire
distribution theory, why $\hat{\boldsymbol\beta}$ is normal, why
$\operatorname{RSS}/\sigma^2$ is chi-square, and why the two are independent,
from a single theorem about projections. It also faces what happens when $X$
does not have full rank, and what "best" costs you when the errors are not
normal.
