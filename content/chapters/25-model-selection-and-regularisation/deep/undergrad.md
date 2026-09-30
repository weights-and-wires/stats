---
tier: undergrad
minutes: 26
sources:
  - title: "Hastie, Tibshirani, and Friedman, The Elements of Statistical Learning, chapter 7 (model assessment and selection) and section 3.4 (shrinkage)"
    url: "https://hastie.su.domains/ElemStatLearn/"
  - title: "James, Witten, Hastie, and Tibshirani, An Introduction to Statistical Learning, chapters 5 and 6"
    url: "https://www.statlearning.com/"
  - title: "Arlot and Celisse, A survey of cross-validation procedures for model selection (2010)"
    url: "https://arxiv.org/abs/0907.4728"
  - title: "Tibshirani and Taylor, Degrees of freedom in lasso problems (2012)"
    url: "https://arxiv.org/abs/1111.0653"
  - title: "Wasserman, All of Statistics, chapter 13 (linear regression and model selection)"
    url: "https://www.stat.cmu.edu/~larry/all-of-statistics/"
---

The core tier stated four results and derived one of them. It said training
error is optimistic without saying by how much, gave the leave-one-out
formula without proving it, set AIC and BIC side by side without showing
what each one does to a single extra predictor, and explained the lasso's
zeros with a picture. This page proves each of those claims, works a full
degree-selection example with every criterion on the same data, and shows in
runnable code how a careful-looking validation can leak.

## The optimism of training error, derived exactly

Fix the design points $x_1, \dots, x_n$ and suppose
$y_i = f(x_i) + \varepsilon_i$ with independent errors of mean zero and
variance $\sigma^2$. Fit any procedure to get fitted values $\hat y_i$. Then
imagine a second, independent set of responses $Y_i^\ast$ at the same $x_i$,
and define the **in-sample prediction error**
$\text{Err}_{\text{in}} = \frac{1}{n}\sum_i \mathbb{E}[(Y_i^\ast - \hat y_i)^2]$
and the expected training error
$\overline{\text{err}} = \frac{1}{n}\sum_i \mathbb{E}[(y_i - \hat y_i)^2]$.

Take one term. Because $Y_i^\ast$ is independent of the data that built
$\hat y_i$,

$$\mathbb{E}[(Y_i^\ast - \hat y_i)^2] = \sigma^2 + \mathbb{E}[(\hat y_i - f(x_i))^2]$$

For the training term, write $y_i - \hat y_i = (y_i - f(x_i)) - (\hat y_i -
f(x_i))$ and expand:

$$\mathbb{E}[(y_i - \hat y_i)^2] = \sigma^2 + \mathbb{E}[(\hat y_i - f(x_i))^2] - 2\,\mathbb{E}[(y_i - f(x_i))(\hat y_i - f(x_i))]$$

The last expectation is $\operatorname{Cov}(y_i, \hat y_i)$, since $y_i -
f(x_i)$ has mean zero. Subtracting the two lines and averaging over $i$:

$$\text{Err}_{\text{in}} - \overline{\text{err}} = \frac{2}{n}\sum_{i=1}^n \operatorname{Cov}(y_i, \hat y_i)$$

This identity needs no model assumptions beyond independent errors with a
common variance. It says the optimism is exactly how strongly each fitted
value follows its own observation. A procedure that ignores $y_i$ when
predicting at $x_i$ has zero optimism. A memoriser with $\hat y_i = y_i$ has
$\operatorname{Cov}(y_i, \hat y_i) = \sigma^2$ and optimism $2\sigma^2$, which
matches the "two helpings of noise" in the school deep dive.

For a **linear smoother**, $\hat y = Sy$ with $S$ fixed by the design, the
covariance is $\operatorname{Cov}(y_i, \sum_j S_{ij} y_j) = \sigma^2 S_{ii}$,
so

$$\text{Err}_{\text{in}} - \overline{\text{err}} = \frac{2\sigma^2}{n}\operatorname{tr}(S)$$

The trace $\operatorname{tr}(S)$ is called the **effective degrees of
freedom** of the fit. For least squares with $p$ columns in $X$, $S = H$ and
$\operatorname{tr}(H) = \operatorname{tr}((X^\top X)^{-1}X^\top X) = p$.
Adding the optimism back to the training error gives **Mallows' $C_p$**,

$$C_p = \frac{\text{RSS}}{n} + \frac{2\hat\sigma^2 p}{n}$$

an estimate of in-sample prediction error that charges $2\hat\sigma^2/n$ per
column. With normal errors and known $\sigma^2$, $C_p$ and AIC rank models
identically, which is the first sign that the $2k$ in AIC is an optimism
correction.

Ridge regression is also a linear smoother, with
$S_\lambda = X(X^\top X + \lambda I)^{-1}X^\top$. Using the singular value
decomposition $X = UDV^\top$ with singular values $d_1, \dots, d_p$,

$$\operatorname{tr}(S_\lambda) = \sum_{j=1}^p \frac{d_j^2}{d_j^2 + \lambda}$$

which falls smoothly from $p$ at $\lambda = 0$ towards 0 as $\lambda$ grows.
A ridge fit with $\lambda$ chosen to make this sum 3.2 behaves, for optimism,
like a least-squares fit with 3.2 predictors. The lasso is not linear in
$y$, but Zou, Hastie, and Tibshirani showed that for a full-rank design the
number of nonzero lasso coefficients is an unbiased estimate of its degrees
of freedom. Tibshirani and Taylor extend this to any design, where the
unbiased estimate is the rank of the selected columns, which equals the
nonzero count for a design in general position. The same accounting
survives.

## The leave-one-out shortcut, proved

Write $A = X^\top X$, $e_i = y_i - \hat y_i$ for the full-data residual, and
$h_{ii} = x_i^\top A^{-1} x_i$. Deleting row $i$ changes $A$ to
$A - x_i x_i^\top$. The **Sherman-Morrison formula** gives the inverse of a
rank-one update:

$$(A - x_i x_i^\top)^{-1} = A^{-1} + \frac{A^{-1}x_i x_i^\top A^{-1}}{1 - h_{ii}}$$

which you can check by multiplying out. The leave-one-out coefficients are
$\hat\beta_{(-i)} = (A - x_i x_i^\top)^{-1}(X^\top y - x_i y_i)$. Predict at
$x_i$ and use $x_i^\top A^{-1}X^\top y = \hat y_i$ and $x_i^\top A^{-1}x_i =
h_{ii}$:

$$x_i^\top\hat\beta_{(-i)} = \hat y_i - h_{ii}y_i + \frac{h_{ii}\hat y_i - h_{ii}^2 y_i}{1 - h_{ii}} = \frac{\hat y_i - h_{ii}y_i}{1 - h_{ii}}$$

The leave-one-out error is therefore

$$y_i - x_i^\top\hat\beta_{(-i)} = \frac{y_i - h_{ii}y_i - \hat y_i + h_{ii}y_i}{1 - h_{ii}} = \frac{e_i}{1 - h_{ii}}$$

which is the core tier's formula, one point at a time. For the mean-only
model every $h_{ii} = 1/n$, so each leave-one-out error is $n/(n-1)$ times
the residual, the $5/4$ you found by hand in the school exercise.

The same algebra goes through with $A = X^\top X + \lambda I$, so ridge
regression has the identical shortcut with $h_{ii}$ read off $S_\lambda$,
provided the intercept is left unpenalised or the data are centred first.
Replacing each $h_{ii}$ by the average $\operatorname{tr}(S)/n$ gives
**generalised cross-validation**,
$\text{GCV} = \frac{1}{n}\sum_i e_i^2 / (1 - \operatorname{tr}(S)/n)^2$,
which needs only the trace. Expanding $(1 - t)^{-2} \approx 1 + 2t$ for small
$t = \operatorname{tr}(S)/n$ gives
$\text{GCV} \approx \frac{\text{RSS}}{n}(1 + 2\operatorname{tr}(S)/n)$, which
is $C_p$ with the training error standing in for $\hat\sigma^2$. The
resampling estimate and the penalty estimate agree to first order.

## What each criterion charges for one more predictor

Take two nested least-squares models with an intercept: the smaller has $p$
predictors and residual sum of squares $\text{RSS}_0$, and the larger adds
one predictor and has $\text{RSS}_1 \le \text{RSS}_0$. The usual $F$
statistic for the extra predictor is

$$F = \frac{\text{RSS}_0 - \text{RSS}_1}{\text{RSS}_1/(n - p - 2)}$$

and each criterion prefers the larger model exactly when $F$ passes a
threshold.

- **Adjusted $R^2$** rises when $\text{RSS}_1/(n-p-2) < \text{RSS}_0/(n-p-1)$.
  Rearranging, $\text{RSS}_0/\text{RSS}_1 > (n-p-1)/(n-p-2)$, which is
  $F > 1$.
- **AIC** under normal errors prefers the larger model when
  $n\ln(\text{RSS}_0/\text{RSS}_1) > 2$, that is
  $F > (n-p-2)(e^{2/n} - 1)$, which is close to 2 when $n$ is large.
- **BIC** prefers it when $n\ln(\text{RSS}_0/\text{RSS}_1) > \ln n$, that is
  $F > (n-p-2)(n^{1/n} - 1)$, which is close to $\ln n$.

Every criterion is a significance test in disguise, with its own critical
value. The following table converts each threshold into the significance
level of the matching $F_{1, n-p-2}$ test, for $n = 50$ and $p = 3$, so
$n - p - 2 = 45$.

| Rule | Keep the predictor when | Threshold | Implied level |
|---|---|---|---|
| Adjusted $R^2$ | $F > 1$ | 1.00 | 0.32 |
| AIC | $F > 45(e^{0.04} - 1)$ | 1.84 | 0.18 |
| BIC | $F > 45(50^{0.02} - 1)$ | 3.66 | 0.062 |
| $F$ test at 5 per cent | $F > F_{1,45,0.05}$ | 4.06 | 0.05 |

As $n$ grows, AIC's implied level settles near $P(\chi^2_1 > 2) \approx
0.157$, so it keeps admitting a useless predictor about one time in six no
matter how much data you have. BIC's threshold grows like $\ln n$, and its
implied level falls to about 0.037 at $n = 100$ and 0.0088 at $n = 1000$.
That is the whole of the consistency argument the postgraduate tier makes
precise: a threshold that grows without bound eventually rejects every
useless predictor, and a fixed threshold never does.

## Ridge, lasso, and best subset in closed form

When the columns of $X$ are orthonormal, $X^\top X = I$, all three
penalised fits have explicit answers. Least squares gives $\hat\beta = X^\top
y$, and because the residual $y - X\hat\beta$ is orthogonal to the columns
of $X$,

$$\lVert y - X\beta\rVert^2 = \lVert y - X\hat\beta\rVert^2 + \lVert\hat\beta - \beta\rVert^2$$

The first term does not involve $\beta$. Each penalised problem therefore
splits into $p$ separate one-variable problems in $b = \beta_j$ with
$\hat b = \hat\beta_j$.

**Ridge** minimises $(\hat b - b)^2 + \lambda b^2$. Setting the derivative
$-2(\hat b - b) + 2\lambda b$ to zero gives $b = \hat b/(1 + \lambda)$: every
coefficient shrinks by the same factor, and none reaches zero.

**The lasso** minimises $g(b) = (\hat b - b)^2 + \lambda\lvert b\rvert$. The
absolute value has a corner at 0, so treat the two sides separately. For
$b > 0$, $g'(b) = -2(\hat b - b) + \lambda$, which is zero at
$b = \hat b - \lambda/2$, a valid point only if $\hat b > \lambda/2$. For
$b < 0$, the same step gives $b = \hat b + \lambda/2$, valid only if
$\hat b < -\lambda/2$. If $\lvert\hat b\rvert \le \lambda/2$, neither side has
a stationary point, $g$ decreases towards 0 from both sides, and the minimum
sits at the corner, $b = 0$. Together,

$$\hat\beta_j^{\text{lasso}} = \operatorname{sign}(\hat\beta_j)\left(\lvert\hat\beta_j\rvert - \frac{\lambda}{2}\right)_+$$

which is called **soft thresholding**. This is the algebraic version of the
core tier's diamond: a whole interval of least-squares values,
$[-\lambda/2, \lambda/2]$, maps to exactly zero.

**Best subset** with a penalty of $\lambda$ per nonzero coefficient
minimises $(\hat b - b)^2 + \lambda\,\mathbf{1}\{b \ne 0\}$. Keeping $b =
\hat b$ costs $\lambda$, and dropping it costs $\hat b^2$, so the coefficient
survives unchanged when $\hat b^2 > \lambda$. This is **hard thresholding**
at $\sqrt\lambda$.

Take $\hat\beta = (3.0, -1.2, 0.4, 0.9)$ and $\lambda = 2$ to see the three
rules side by side. Ridge divides by 3 and gives $(1.00, -0.40, 0.13, 0.30)$.
The lasso subtracts 1 from each magnitude and gives $(2.0, -0.2, 0, 0)$.
Best subset keeps entries with square above 2 and gives $(3.0, 0, 0, 0)$.
Ridge shrinks without selecting. Best subset selects without shrinking. The
lasso does some of each.

Without orthonormal columns, ridge still has an exact bias and variance. In
the singular value coordinates $\alpha = V^\top\beta$, the total mean
squared error of $\hat\beta_{\text{ridge}}$ is

$$\mathbb{E}\lVert\hat\beta_{\text{ridge}} - \beta\rVert^2 = \sum_{j=1}^p \frac{\lambda^2\alpha_j^2 + \sigma^2 d_j^2}{(d_j^2 + \lambda)^2}$$

At $\lambda = 0$ this is the least-squares value $\sigma^2\sum_j 1/d_j^2$,
which blows up when any $d_j$ is small. Two standardised predictors with
correlation 0.95 and $n = 20$ give $d_1^2 = 20(1.95) = 39$ and $d_2^2 =
20(0.05) = 1$. With $\sigma^2 = 1$, least squares has total MSE
$1/39 + 1 \approx 1.026$, and almost all of it comes from the direction of
the difference between the two predictors. If $\beta = (1, 1)$, all of the
signal lies along the strong direction, $\alpha = (\sqrt2, 0)$, and ridge
with $\lambda = 1$ has MSE $41/1600 + 1/4 \approx 0.276$. If $\beta = (1,
-1)$, the signal lies along the weak direction, $\alpha = (0, \sqrt2)$, and
the same $\lambda$ gives $39/1600 + 3/4 \approx 0.774$. Ridge helps in both
cases, far more in the first, and at $\lambda = 5$ it hurts in the second
(MSE 1.44). How much shrinkage pays depends on where $\beta$ points relative
to the design, which you do not know, and that is why $\lambda$ is chosen by
cross-validation.

## A worked example: choosing a polynomial degree

The following code simulates $n = 40$ points from the curve
$y = 1 + 2x - 3x^2$ plus normal noise with standard deviation 0.5, fits
polynomials of degree 1 to 6, and reports every criterion from this page on
the same fits.

```python
import numpy as np

rng = np.random.default_rng(1)
n = 40
x = np.sort(rng.uniform(-1, 1, n))
y = 1 + 2 * x - 3 * x**2 + rng.normal(scale=0.5, size=n)

for d in range(1, 7):
    X = np.vander(x, d + 1)                    # columns x^d, ..., x, 1
    H = X @ np.linalg.solve(X.T @ X, X.T)      # hat matrix
    r = y - H @ y
    rss, k = r @ r, d + 2                      # k counts sigma^2 too
    aic = n * np.log(rss / n) + 2 * k
    bic = n * np.log(rss / n) + k * np.log(n)
    loo = np.mean((r / (1 - np.diag(H)))**2)
    print(d, round(rss, 3), round(aic, 2), round(bic, 2), round(loo, 4))
```

The following table shows the output, with adjusted $R^2$ added and a last
column giving each fitted curve's error on 100,000 fresh points from the
same model, which is the quantity every other column is trying to estimate.

| Degree | RSS | AIC | BIC | Adjusted $R^2$ | LOO | True test MSE |
|---|---|---|---|---|---|---|
| 1 | 43.04 | 8.93 | 14.00 | 0.4825 | 1.235 | 1.066 |
| 2 | 5.319 | **−72.71** | **−65.95** | 0.9343 | **0.156** | **0.256** |
| 3 | 5.230 | −71.38 | −62.93 | 0.9336 | 0.165 | 0.260 |
| 4 | 5.048 | −70.80 | −60.67 | 0.9341 | 0.173 | 0.265 |
| 5 | 4.838 | −70.49 | −58.67 | **0.9350** | 0.173 | 0.272 |
| 6 | 4.837 | −68.50 | −54.99 | 0.9330 | 0.185 | 0.271 |

Read the table column by column. RSS falls at every step, as it must. AIC,
BIC, and leave-one-out cross-validation all pick degree 2, the true degree,
and so does the true test error. Adjusted $R^2$ picks degree 5, because its
threshold of $F > 1$ lets the small drop in RSS from degree 4 to 5 through.
This is the leniency the previous section predicted. BIC separates the
models most sharply: its gap between degrees 2 and 3 is 3.0, against AIC's
1.3.

The LOO estimate at degree 2 is 0.156, well below the true test error of
0.256 and even below the noise variance $0.25$, which no predictor can beat.
Nothing is wrong with the formula. This sample happens to have less noise
than usual, since $\text{RSS}/(n - 3) = 0.144$ against a true $\sigma^2$ of
0.25, and every estimate built from it inherits that luck. Cross-validation
estimates test error with its own sampling error, and ranking is more
reliable than the level.

## Three ways a validation leaks

Each assumption in the core tier's list has a concrete failure, and the most
common one in practice is a leak between the data that makes decisions and
the data that judges them.

**Screening before splitting.** Suppose you have 1000 candidate predictors
and 50 observations, pick the 10 predictors most correlated with $y$, and
then run 5-fold cross-validation on a regression using those 10. The
following code does exactly that on data where $y$ is pure noise,
unrelated to every predictor, and compares it with the correct version that
repeats the screening inside each training fold.

```python
import numpy as np

rng = np.random.default_rng(0)
n, p, m, k = 50, 1000, 10, 5
X, y = rng.normal(size=(n, p)), rng.normal(size=n)   # y unrelated to X
folds = np.arange(n) % k
top = lambda A, b: np.argsort(-abs((A - A.mean(0)).T @ (b - b.mean())))[:m]
design = lambda A: np.c_[np.ones(len(A)), A]

def cv(screen_inside):
    errs, keep = [], top(X, y)                       # keep: screened on all rows
    for j in range(k):
        tr, te = folds != j, folds == j
        cols = top(X[tr], y[tr]) if screen_inside else keep
        b = np.linalg.lstsq(design(X[tr][:, cols]), y[tr], rcond=None)[0]
        errs.append(np.mean((y[te] - design(X[te][:, cols]) @ b)**2))
    return np.mean(errs)

print(cv(False), cv(True))
```

This seed prints about 0.37 for the leaky version and 1.69 for the correct
one. Averaged over 200 seeds, the two are about 0.54 and 1.37. Since $y$ has
variance 1 and no predictor carries information, no rule can have expected
test error below 1, yet the leaky version reports roughly half that. The
screening step saw the held-out rows, picked the predictors that happened to
match them, and the folds could not undo it. Hastie, Tibshirani, and Friedman
call this the wrong way to do cross-validation, and it appears in published
work whenever a preprocessing step that looks at $y$ runs before the split.

**Time order.** Forecasting next month's sales with folds drawn at random
lets the model train on July and August and be tested on the July it sits
between. Neighbouring months share shocks, so the test fold is partly
visible through its neighbours, and the error estimate comes out too small.
The fix trains on the past and tests on the future only, moving the cut
forward one step at a time. [Data in time](/book/27-data-in-time) returns to
this.

**Repeated units.** A dataset with five scans from each of 100 patients has
500 rows but only 100 independent units. Random folds put scans of the same
patient on both sides of the split, and the model is partly tested on people
it has already seen. The folds must be formed from patients, not rows.

These results connect across the book. The hat matrix and its diagonal come
from [The linear model](/book/22-the-linear-model). Cross-validation is a
resampling method in the sense of
[Resampling and rank methods](/book/24-resampling-and-rank-methods), with
the same exchangeability assumption behind it. The per-predictor thresholds
above are significance tests, and choosing among many predictors carries the
multiplicity problem of [Many tests at once](/book/21-many-tests-at-once).
Ridge's shrinkage reappears as a posterior mean in
[The Bayesian account](/book/17-the-bayesian-account). And a model selected
for prediction is not thereby fit to answer what happens under an
intervention, the subject of [Causal questions](/book/26-causal-questions).

## Further reading

- Hastie, Tibshirani, and Friedman,
  [*The Elements of Statistical Learning*](https://hastie.su.domains/ElemStatLearn/),
  chapter 7 and section 3.4. The optimism identity, effective degrees of
  freedom, GCV, and the wrong way to cross-validate, all at the level of this
  page, plus the orthonormal-design comparison of ridge, lasso, and best
  subset.
- James, Witten, Hastie, and Tibshirani,
  [*An Introduction to Statistical Learning*](https://www.statlearning.com/),
  chapters 5 and 6. The gentler companion, with worked labs for
  cross-validation, ridge, and the lasso.
- Arlot and Celisse,
  [A survey of cross-validation procedures for model selection](https://arxiv.org/abs/0907.4728)
  (2010). What each variant of cross-validation estimates, its bias and
  variance, and when leave-one-out and $k$-fold disagree.
- Tibshirani and Taylor,
  [Degrees of freedom in lasso problems](https://arxiv.org/abs/1111.0653)
  (2012). The proof that the lasso's count of nonzero coefficients is an
  unbiased estimate of its degrees of freedom.
- Wasserman,
  [*All of Statistics*](https://www.stat.cmu.edu/~larry/all-of-statistics/),
  chapter 13. A compact treatment of $C_p$, AIC, BIC, and cross-validation
  as estimates of prediction risk.
