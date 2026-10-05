---
title: Model selection and regularisation, derived
subtitle: How do you choose among models without fooling yourself?
notes: |
  The school tier named the trap: a model judged on its own data always looks better than it is. Today we derive exactly how much better, build tools that estimate error honestly, and change what fitting means so that overfitting is harder to do.
---

# Introduction

From "too complex chases the noise" to a formula.

Note:
This section recalls the trap, lists the facts we build on, and lays out the four stops on the route.

### A model that wins the pitch and loses in production {#hook book=s-what-you-already-know}

- A churn model with dozens of predictors fits last quarter almost perfectly
- Next quarter its error is far worse than a five-predictor rival's
- Training error went to zero; test error did not

> [!KEY]
> The question: how do you choose among models without fooling yourself, and how much does training error flatter you?

Note:
Most of the room has seen this happen: a model that looked superb on the historical data and disappointed once it was deployed. The school tier gave vocabulary for it, training and test error, and a rough fix, adjusted R squared, without deriving anything. Today we make the trade-off exact, measure the flattery, and replace the rough penalty with two families of tools.

### What you already know {#already-know book=s-what-you-already-know}

- $\operatorname{MSE}(\hat\theta) = \operatorname{Var}(\hat\theta) + \operatorname{Bias}(\hat\theta)^2$ for a point estimator
- Least squares minimises $\sum_i (y_i - x_i^\top\beta)^2$
- Expectation is linear; variances of independent variables add
- A statistic is a random variable, with a distribution over samples
- $R^2 = 1 - \text{RSS}/\text{TSS}$ never falls when a predictor is added

Note:
Five facts carry the whole talk. The first is the estimator version of what we derive today for predictions. The least-squares objective is the thing ridge and the lasso modify. Stress the fourth: a fitted model is itself random, because a different training sample would give a different fit. That randomness is where variance comes from.

### The road ahead {#roadmap}

```mermaid
flowchart LR
  A["Bias and variance"] --> B["Estimating test error"]
  B --> C["Ridge and the lasso"]
  C --> D["Where it breaks"]
  D --> E["Summary"]
```

Note:
First, the decomposition of prediction error and an exact formula for the optimism of training error. Second, two ways to estimate test error: cross-validation, which holds data back, and AIC and BIC, which penalise a single fit. Third, ridge and the lasso, which shrink coefficients. Last, the assumptions behind all of this and the concrete ways a careful validation leaks.

# Bias and variance

Note:
This section derives where prediction error comes from, and then measures exactly how much training error understates it.

## The decomposition

### Expected prediction error at a point {#epe video=decomposition book=s-expected-prediction-error-decomposed}

Fix $x_0$. Let $Y_0 = f(x_0) + \varepsilon$, with $\mathbb{E}[\varepsilon] = 0$, $\operatorname{Var}(\varepsilon) = \sigma^2$, and $\varepsilon$ independent of the training data behind $\hat f$.

$$\mathbb{E}\left[(Y_0 - \hat f(x_0))^2\right] = \sigma^2 + \operatorname{Bias}(\hat f(x_0))^2 + \operatorname{Var}(\hat f(x_0))$$

- $\operatorname{Bias}(\hat f(x_0)) = \mathbb{E}[\hat f(x_0)] - f(x_0)$
- Expectation and variance are over the training data

Note:
This is the central formula of the chapter. The point x nought is fixed; the randomness comes from two places, the fresh noise in Y nought and the training sample that produced f hat. Stress that bias and variance here are properties of the fitting procedure across many possible training sets, not of the one fit in front of you. Next, the three-line derivation.

### Where the three terms come from {#epe-derivation video=decomposition book=s-expected-prediction-error-decomposed}

- Write $Y_0 - \hat f = \varepsilon + (f - \mathbb{E}\hat f) + (\mathbb{E}\hat f - \hat f)$
- Square and take expectations
- $\varepsilon$ has mean zero and is independent of $\hat f$: its cross terms vanish
- $\hat f(x_0) - \mathbb{E}[\hat f(x_0)]$ has mean zero: the last cross term vanishes
- What remains: $\sigma^2$, squared bias, variance

> [!QUESTION] Where did independence matter?
> In killing the cross terms with $\varepsilon$. Score a model on its own training noise and that step fails.

Note:
Add and subtract the average prediction inside the square. Every cross term is a product of something with mean zero and something independent of it, so it drops out. The question in the box is worth dwelling on. The derivation needs the test noise to be independent of the fit. On training data it is not, and the next subsection measures what that costs.

### Three sources of error {#three-sources video=bias-variance book=s-expected-prediction-error-decomposed}

| Term | Source | Example |
|---|---|---|
| $\sigma^2$ | Noise no function of $x_0$ can predict | Irreducible |
| $\operatorname{Bias}^2$ | Model too rigid to represent $f$ | A line fit to a curve |
| $\operatorname{Var}$ | Model moves with each training sample | A high-degree polynomial on 12 points |

> [!QUESTION] Does more data fix both?
> No. Variance shrinks as the sample grows. The bias of a line fit to a curve stays, however much data you collect.

Note:
Picture twelve training samples from the same curved truth. Straight lines fit to each one agree with each other, so their variance is small, but they all miss the curve the same way: that is bias. Wiggly polynomials fit to each sample all disagree: that is variance. The wiggly curve of the school tier was a variance problem. More data helps variance and does nothing for bias, which is why you cannot cure a wrong model shape by collecting more rows.

## Why training error is optimistic

### Training error falls; test error turns up {#optimism video=optimism book=s-why-training-error-is-optimistic}

```demo
{ "id": "bias-variance", "caption": "Fit polynomials of increasing degree to a noisy sample and watch training error fall while test error turns upward." }
```

- Fitting minimises training error directly, so it is biased downwards
- The gap between the curves widens as flexibility grows

Note:
Drag the degree up and watch the two curves. Training error falls every time, towards zero once the polynomial can interpolate. Test error falls while extra flexibility removes bias faster than it adds variance, bottoms out, then climbs. The vertical gap between the curves is the optimism of training error. The next slide gives an exact formula for that gap.

### The optimism, exactly {#optimism-identity book=d-the-optimism-of-training-error-derived-exactly}

Fix the design. Let $Y_i^\ast$ be fresh responses at the same $x_i$, $\text{Err}_{\text{in}}$ the expected error on them, and $\overline{\text{err}}$ the expected training error.

$$\text{Err}_{\text{in}} - \overline{\text{err}} = \frac{2}{n}\sum_{i=1}^n \operatorname{Cov}(y_i, \hat y_i)$$

> [!QUESTION] Does this need normal errors?
> No. Only independent errors with a common variance.

Note:
Expand both squared errors around the true f at each design point. The fresh-response term has no cross term, because Y star is independent of the fit. The training term keeps a cross term, minus twice the covariance between y i and its own fitted value. Subtracting gives the identity. Read it aloud: optimism is exactly how strongly each fitted value follows its own observation.

### Degrees of freedom and Mallows' Cp {#cp book=d-the-optimism-of-training-error-derived-exactly}

For a linear smoother $\hat y = Sy$, $\operatorname{Cov}(y_i, \hat y_i) = \sigma^2 S_{ii}$, so the optimism is $2\sigma^2\operatorname{tr}(S)/n$.

- $\operatorname{tr}(S)$ is the **effective degrees of freedom**; least squares gives $\operatorname{tr}(H) = p$
- Adding the optimism back to training error:

$$C_p = \frac{\text{RSS}}{n} + \frac{2\hat\sigma^2 p}{n}$$

> [!QUESTION] What is the optimism of the school tier's memoriser?
> $\hat y_i = y_i$, so the covariance is $\sigma^2$ and the optimism is $2\sigma^2$: two helpings of noise.

Note:
For any fit that is linear in y, the covariance is sigma squared times the diagonal of the smoother matrix, and the sum of the diagonal is the trace. For least squares the trace of the hat matrix is the number of columns, p. Mallows' Cp charges two sigma squared over n per column. With normal errors and known variance, Cp and AIC rank models identically, the first sign that the 2k in AIC is an optimism correction.

# Estimating test error

Note:
Two routes to the same target: hold data back and refit, or fit once and add a penalty. This section derives both and shows they agree more than they seem to.

## Cross-validation

### k-fold cross-validation {#k-fold video=k-fold book=s-estimating-test-error-without-a-separate-population}

```mermaid
flowchart LR
  D["Data split into k folds"] --> L["Hold out fold j"]
  L --> F["Fit on the other k − 1 folds"]
  F --> S["MSE on fold j"]
  S --> R["Repeat for j = 1 to k"]
  R --> A["Average the k errors"]
```

$$\text{CV}_{(k)} = \frac{1}{k}\sum_{j=1}^{k} \text{MSE}_j \text{, fit without fold } j$$

Note:
A single train-test split wastes data and depends on which rows land in the test set. k-fold cross-validation uses every row for testing exactly once and for training k minus 1 times. Each held-out error is honest, because the fold was not used to fit. Averaging smooths out the luck of any one split.

### Leave-one-out without refitting {#loo video=leave-one-out book=s-estimating-test-error-without-a-separate-population}

Leave-one-out is $k = n$. For a linear model with $H = X(X^\top X)^{-1}X^\top$:

$$\text{CV}_{(n)} = \frac{1}{n}\sum_{i=1}^{n}\left(\frac{y_i - \hat y_i}{1 - h_{ii}}\right)^2$$

- One fit on the full data; no refitting
- $h_{ii}$, the leverage, measures how hard point $i$ pulls its own fit

> [!QUESTION] Do I really need to refit n times?
> Not for least squares. The hat-matrix diagonal gives every leave-one-out residual from one fit.

Note:
Refitting n times sounds expensive, and for a general model it is. For a linear model the full-data residuals and the leverages are enough. A high-leverage point drags the line towards itself, so its residual looks smaller than it should. Dividing by one minus h i i inflates it back to what it would have been with the point left out. The next slide proves it.

### Why the shortcut works {#loo-proof book=d-the-leave-one-out-shortcut-proved}

With $A = X^\top X$, deleting row $i$ is a rank-one update. Sherman-Morrison:

$$(A - x_i x_i^\top)^{-1} = A^{-1} + \frac{A^{-1}x_i x_i^\top A^{-1}}{1 - h_{ii}}$$

Predict at $x_i$ and simplify: the leave-one-out error is $e_i/(1 - h_{ii})$.

> [!QUESTION] Where did the school tier's $5/4$ come from?
> The mean-only model has $h_{ii} = 1/n$, so each error is $n/(n-1) = 5/4$ of the residual.

Note:
The leave-one-out coefficients use the inverse of A minus x i x i transpose. Sherman-Morrison gives that inverse in closed form, which you can check by multiplying out. Substitute and two lines of algebra give the residual over one minus h i i. The same algebra works for ridge. Replacing every h i i by the average leverage gives generalised cross-validation, which to first order equals Cp. Resampling and penalties agree.

## Penalties

### AIC and BIC {#aic-bic video=penalties book=s-penalising-complexity-directly}

With maximised log-likelihood $\hat\ell$ and $k$ parameters:

$$\text{AIC} = -2\hat\ell + 2k \qquad \text{BIC} = -2\hat\ell + k\ln n$$

- Normal linear model: $-2\hat\ell = n\ln(\text{RSS}/n) + \text{constant}$
- Both reward small RSS and charge for parameters
- BIC's charge exceeds AIC's once $n > 7$, so BIC prefers smaller models

Note:
Cross-validation estimates test error by simulation. AIC and BIC use one fit and a penalty. Under normal errors the log-likelihood reduces to the log of RSS over n, plus a constant that cancels in comparisons. The penalties differ: 2 per parameter for AIC, log n per parameter for BIC. Log n passes 2 once n is above about 7.4. Choosing between them is a choice about what each estimates, which the postgraduate tier develops.

### Every criterion is a test in disguise {#thresholds book=d-what-each-criterion-charges-for-one-more-predictor}

Adding one predictor to a $p$-predictor model; $F$ is the usual statistic. Here $n = 50$, $p = 3$.

| Rule | Keep the predictor when | Threshold | Implied level |
|---|---|---|---|
| Adjusted $R^2$ | $F > 1$ | 1.00 | 0.32 |
| AIC | $F > 45(e^{0.04} - 1)$ | 1.84 | 0.18 |
| BIC | $F > 45(50^{0.02} - 1)$ | 3.66 | 0.062 |
| $F$ test | $F > F_{1,45,0.05}$ | 4.06 | 0.05 |

Note:
Rewrite each criterion's preference for the bigger model as a condition on F. Adjusted R squared keeps a predictor whenever F exceeds 1, the most lenient rule. AIC needs F near 2, BIC needs F near log n. Converting each threshold to the significance level of the matching F test shows the ranking: adjusted R squared lets in a useless predictor about a third of the time, AIC about a fifth, BIC about one time in sixteen at this sample size.

### How the thresholds move with n {#implied-levels book=d-what-each-criterion-charges-for-one-more-predictor}

```mermaid
xychart-beta
  title "Chance of keeping a useless predictor, p = 3"
  x-axis "n" [20, 50, 100, 200, 500, 1000]
  y-axis "Implied level" 0 --> 0.25
  line [0.228, 0.182, 0.169, 0.163, 0.160, 0.158]
  line [0.140, 0.062, 0.037, 0.023, 0.013, 0.009]
```

Upper line AIC, settling near 0.157. Lower line BIC, falling towards zero.

> [!QUESTION] So which one should I use?
> They target different things. A fixed threshold keeps admitting noise; a growing one eventually rejects it.

Note:
AIC's implied level settles near the chance that a chi-square with one degree of freedom exceeds 2, about 0.157, so it admits a useless predictor about one time in six however much data you have. BIC's threshold grows like log n, and its level falls to 0.037 at n of 100 and 0.0088 at 1000. That is the consistency argument in miniature. Whether you want that depends on whether you are predicting or identifying a model.

### Choosing a polynomial degree {#degree-example book=d-a-worked-example-choosing-a-polynomial-degree}

$n = 40$ points from $y = 1 + 2x - 3x^2$ plus noise with $\sigma = 0.5$.

| Degree | AIC | BIC | Adj. $R^2$ | LOO | True test MSE |
|---|---|---|---|---|---|
| 1 | 8.93 | 14.00 | 0.4825 | 1.235 | 1.066 |
| 2 | **−72.71** | **−65.95** | 0.9343 | **0.156** | **0.256** |
| 3 | −71.38 | −62.93 | 0.9336 | 0.165 | 0.260 |
| 5 | −70.49 | −58.67 | **0.9350** | 0.173 | 0.272 |

> [!QUESTION] How can LOO, 0.156, sit below σ² = 0.25?
> This sample is less noisy than usual: $\text{RSS}/(n-3) = 0.144$. Cross-validation has its own sampling error; trust the ranking more than the level.

Note:
Degrees 4 and 6 follow the same pattern. RSS falls at every step, from 43.04 at degree 1 to 5.319 at degree 2 and 4.838 at degree 5. AIC, BIC, and leave-one-out all pick degree 2, the true degree, and so does the true test error on 100,000 fresh points. Adjusted R squared picks degree 5, because its threshold of F above 1 lets a tiny drop in RSS through: the leniency the last slide predicted. BIC separates the models most sharply.

# Ridge and the lasso

Change what fitting means, so that chasing noise costs something.

Note:
Cross-validation and penalties choose among models. This section changes the fit itself, accepting some bias to buy a larger cut in variance.

## Ridge regression

### Penalise the size of the coefficients {#ridge video=ridge book=s-ridge-regression}

$$\hat\beta_{\text{ridge}} = \operatorname*{arg\,min}_\beta \sum_{i=1}^n (y_i - x_i^\top\beta)^2 + \lambda\sum_{j=1}^p \beta_j^2$$

$$\hat\beta_{\text{ridge}} = (X^\top X + \lambda I)^{-1}X^\top y$$

- $\lambda \to 0$: least squares; $\lambda \to \infty$: every coefficient towards zero
- Adds bias; cuts variance, because $X^\top X + \lambda I$ is better conditioned

Note:
Ridge adds a price on the squared size of the coefficients. Unlike most penalised problems it has a closed form for every lambda. The added lambda times the identity lifts every eigenvalue of X transpose X, so the inverse no longer blows up when predictors are highly correlated. That stability is the variance reduction. The cost is bias, because the estimator no longer targets beta exactly. Often the trade lowers expected prediction error.

### Ridge on simulated data {#ridge-example video=worked-example book=s-a-worked-example}

$n = 30$, five standardised predictors, true $\beta = (2, -1, 0, 0, 0.5)$, noise SD 1.5.

| $\lambda$ | $\hat\beta_1$ | $\hat\beta_2$ | $\hat\beta_3$ | $\hat\beta_4$ | $\hat\beta_5$ |
|---|---|---|---|---|---|
| 0 | 1.97 | −0.71 | −0.29 | −0.72 | 0.60 |
| 1 | 1.89 | −0.67 | −0.28 | −0.74 | 0.56 |
| 10 | 1.42 | −0.45 | −0.24 | −0.73 | 0.37 |

> [!QUESTION] Why does $\hat\beta_4$ grow in magnitude?
> Ridge shrinks along the design's principal directions, not coordinate by coordinate.

Note:
At lambda zero ridge is exactly least squares. As lambda rises to 1 and then 10, the large first coefficient loses most in absolute terms, falling from about 1.97 to 1.42. The two coefficients that are truly zero barely move, and the fourth ends slightly larger. The lesson: ridge cannot tell a truly zero coefficient from a small one, so it never sets any coefficient to zero. That is the gap the lasso fills.

### When shrinkage pays: correlated predictors {#ridge-collinear book=d-ridge-lasso-and-best-subset-in-closed-form}

Two standardised predictors, correlation 0.95, $n = 20$, $\sigma^2 = 1$. Then $d_1^2 = 39$, $d_2^2 = 1$.

| True $\beta$ | Least squares | Ridge, $\lambda = 1$ | Ridge, $\lambda = 5$ |
|---|---|---|---|
| $(1, 1)$ | 1.026 | 0.276 | 0.074 |
| $(1, -1)$ | 1.026 | 0.774 | 1.44 |

Entries are $\mathbb{E}\lVert\hat\beta - \beta\rVert^2$. Almost all least-squares error lies along the weak direction, the difference of the predictors.

Note:
This example shows when ridge pays. With highly correlated predictors, least squares is wildly uncertain about their difference. If the true signal lies along their sum, ridge with lambda 1 cuts the error by about three quarters. If the signal lies along the difference, ridge still helps at lambda 1 but hurts at lambda 5. How much shrinkage pays depends on where beta points, which you do not know. That is why lambda is chosen by cross-validation.

## The lasso

### Absolute values give exact zeros {#lasso video=geometry book=s-the-lasso}

$$\hat\beta_{\text{lasso}} = \operatorname*{arg\,min}_\beta \sum_{i=1}^n (y_i - x_i^\top\beta)^2 + \lambda\sum_{j=1}^p |\beta_j|$$

- No general closed form
- Sets some coefficients to **exactly zero**: selection as a side effect

> [!QUESTION] Why zeros for the lasso but not ridge?
> As a budget, ridge is a disc and the lasso a diamond with corners on the axes. RSS ellipses usually first touch a diamond at a corner.

Note:
Write each penalised fit as least squares under a budget on the coefficients. For ridge the budget region is a smooth disc; for the lasso it is a diamond with corners on the axes. The fit is where the smallest RSS ellipse first touches the region. Corners stick out, so the first contact is often at one, where some coordinates are exactly zero. A disc has no corners, so a zero coordinate needs a coincidence of alignment.

### Three rules in closed form {#closed-forms book=d-ridge-lasso-and-best-subset-in-closed-form}

If $X^\top X = I$, each problem splits into one-variable problems in $\hat\beta_j$.

- **Ridge**: $\hat\beta_j/(1 + \lambda)$; shrinks every coefficient, none to zero
- **Lasso**: $\operatorname{sign}(\hat\beta_j)(\lvert\hat\beta_j\rvert - \lambda/2)_+$, soft thresholding
- **Best subset**: keep $\hat\beta_j$ if $\hat\beta_j^2 > \lambda$, else 0; hard thresholding

Example, $\hat\beta = (3.0, -1.2, 0.4, 0.9)$, $\lambda = 2$:

| Ridge | Lasso | Best subset |
|---|---|---|
| $(1.00, -0.40, 0.13, 0.30)$ | $(2.0, -0.2, 0, 0)$ | $(3.0, 0, 0, 0)$ |

Note:
With orthonormal columns the residual sum of squares splits into one term per coefficient. Ridge divides by one plus lambda. The lasso's absolute value has a corner at zero, so every least-squares value within lambda over 2 of zero maps to exactly zero, and larger ones are pulled in by lambda over 2. Best subset compares the cost of keeping a coefficient, lambda, with the cost of dropping it, its square.

### Shrink, select, or both {#thresholding-picture book=d-ridge-lasso-and-best-subset-in-closed-form}

```mermaid
xychart-beta
  title "Fitted coefficient against least-squares value, λ = 2"
  x-axis "Least-squares value" [-3, -2.5, -2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3]
  y-axis "Fitted value" -3 --> 3
  line [-1, -0.83, -0.67, -0.5, -0.33, -0.17, 0, 0.17, 0.33, 0.5, 0.67, 0.83, 1]
  line [-2, -1.5, -1, -0.5, 0, 0, 0, 0, 0, 0.5, 1, 1.5, 2]
  line [-3, -2.5, -2, -1.5, 0, 0, 0, 0, 0, 1.5, 2, 2.5, 3]
```

Flattest line ridge, middle lasso, steepest best subset. Ridge shrinks; best subset selects; the lasso does both.

Note:
Read the three lines against the least-squares value on the horizontal axis. Ridge is a straight line of slope one third: everything shrinks, nothing hits zero. Best subset is the identity outside a dead zone around zero: it selects but never shrinks what it keeps. The lasso has the same dead zone but is shifted inwards outside it.

# Where it breaks

Note:
Every tool so far rests on assumptions. This section lists them and then shows the most common failure in practice: a leak between the data that make decisions and the data that judge them.

### Assumptions behind the tools {#assumptions video=assumptions book=s-assumptions-and-when-they-fail}

- **Exchangeable data** for cross-validation; time order needs forward-chaining splits
- **The future resembles the past**; distribution shift breaks every estimate
- **Regularity conditions** for AIC and BIC
- **A common scale** for ridge and the lasso
- **Separate data** for choosing $\lambda$ and reporting error

> [!QUESTION] Why must I standardise before ridge or the lasso?
> A predictor in millimetres gets a coefficient a thousand times smaller than in metres, so the same $\lambda$ penalises it far less.

Note:
Go through these one at a time. Random folds on time-ordered data let the model see the future. Every error estimate assumes deployment data look like training data. AIC and BIC lean on regularity conditions, and under misspecification they stop estimating what their names promise. The penalties add up coefficients in whatever units they arrived in, so standardise. And choosing lambda by cross-validation, then reporting that same minimised error, repeats the training-error mistake one level up.

### Screening before splitting {#leak-screening book=d-three-ways-a-validation-leaks}

$y$ is pure noise, $n = 50$, 1000 candidate predictors; keep the 10 most correlated, then 5-fold CV.

```mermaid
flowchart LR
  W["Wrong: screen on all rows"] --> C1["CV error about 0.54"]
  R["Right: screen inside each training fold"] --> C2["CV error about 1.37"]
```

Averages over 200 seeds. No rule can beat an expected error of 1.

Note:
This is the leak that appears in published work. Screening for the predictors most correlated with y on the full data lets the held-out rows vote on which predictors to keep. The folds cannot undo it. Since y is pure noise with variance 1, any honest estimate should be at least about 1. The leaky version reports roughly half that. The fix is to treat screening as part of the fitting and repeat it inside every training fold.

### Two more leaks, and the honest fix {#leak-time-units book=d-three-ways-a-validation-leaks}

- **Time order**: random folds train on July and August to test July; train on the past, test on the future
- **Repeated units**: five scans per patient means 100 units, not 500 rows; form folds from patients

> [!QUESTION] I tuned λ by 10-fold CV. Can I report that CV error?
> No, it is optimistic. Use nested CV: an outer loop for evaluation, with the whole selection repeated inside each outer training fold.

Note:
Neighbouring months share shocks, so a test month sandwiched between training months is partly visible. Scans of the same patient on both sides of the split mean the model is partly tested on people it has seen. Both are the same leak in different clothes. The question in the box is the one data-science teams ask most often. Nested cross-validation costs k times the computation and is the honest answer.

# Summary

Note:
We finish with the ideas to keep, the formulas, a guide to which tool fits which job, and the bridge to the next chapter.

### Key ideas {#key-ideas video=where-next book=s-stepping-up}

- Prediction error is $\sigma^2$ plus squared bias plus variance
- Training error is optimistic by $\frac{2}{n}\sum \operatorname{Cov}(y_i, \hat y_i)$
- Resampling and penalties agree to first order: GCV is close to $C_p$
- Every criterion is a significance test with its own threshold
- Ridge shrinks; the lasso shrinks and selects
- Any step that looks at $y$ belongs inside the folds

Note:
These six lines are the take-home. The decomposition says why there is a trade-off at all. The optimism identity says how big the flattery is. The criteria differ only in how hard they charge for a parameter. Ridge and the lasso change the fit rather than choose among fits. And the practical rule that saves the most careers: anything that looks at the response belongs inside cross-validation.

### Formulas to remember {#formulas}

| Quantity | Formula |
|---|---|
| Prediction error | $\sigma^2 + \operatorname{Bias}^2 + \operatorname{Var}$ |
| Leave-one-out | $\frac{1}{n}\sum_i \bigl(e_i/(1 - h_{ii})\bigr)^2$ |
| AIC, BIC | $-2\hat\ell + 2k$, $\;-2\hat\ell + k\ln n$ |
| Ridge | $(X^\top X + \lambda I)^{-1}X^\top y$ |
| Lasso, orthonormal | $\operatorname{sign}(\hat\beta_j)(\lvert\hat\beta_j\rvert - \lambda/2)_+$ |

Note:
Five formulas. The decomposition and the leave-one-out shortcut come with derivations you can now reproduce. AIC and BIC differ only in the penalty per parameter. Ridge has a closed form; the lasso does in the orthonormal case, where it is soft thresholding. If you remember one, remember the leave-one-out shortcut: it is cheap and honest for any least-squares fit.

### Which tool when {#which-tool}

```mermaid
flowchart TD
  Q{"What do you need?"} --> E["An error estimate for any model"]
  Q --> L["A quick check of a linear fit"]
  Q --> P["Rank likelihood models from one fit"]
  Q --> S["A stable fit with correlated predictors"]
  Q --> Z["A fit that drops predictors"]
  E --> E1["k-fold CV, time-aware if ordered"]
  L --> L1["LOO shortcut"]
  P --> P1["AIC to predict; BIC for smaller models"]
  S --> S1["Ridge, standardised"]
  Z --> Z1["Lasso, standardised"]
```

Note:
Use this as a starting point, not a rulebook. k-fold cross-validation works for any procedure, provided the folds respect time order and repeated units. The leave-one-out shortcut is free for least squares. AIC and BIC rank models from one fit; BIC leans towards smaller models as n grows. Ridge stabilises correlated predictors. The lasso selects. Standardise before either, and tune lambda with nested cross-validation if you report its error.

### What's next {#whats-next book=s-stepping-up}

- The postgraduate tier derives AIC from Kullback-Leibler divergence and BIC from a marginal likelihood
- No penalty can be both consistent and optimal for prediction
- Ridge is a Bayes estimator; the lasso has guarantees under a condition on the design
- Next chapter, **Causal questions**: a model that predicts well still says nothing about what happens if you change something

Note:
This tier treated AIC and BIC as two penalties without asking what each estimates. The postgraduate tier answers that, and explains their disagreement as a difference in target. Then the course turns to causal questions. Everything today was about prediction on data like the training data. A model that predicts churn well says nothing about what happens to churn if you change the price. That is the next chapter's subject.
