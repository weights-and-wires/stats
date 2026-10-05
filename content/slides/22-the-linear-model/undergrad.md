---
title: The linear model, in matrix form
subtitle: How do you fit and test a relationship with many inputs at once?
notes: |
  Last time we had two recipes: an F ratio for comparing group means, and a regression with several inputs. Today we write both as one matrix equation, and every formula we were asked to trust falls out of a few lines of algebra. By the end you will know exactly which assumption each result uses, and what breaks when that assumption fails.
---

# Introduction

Two recipes, one technique.

Note:
We start by putting the two school recipes side by side, then set out the plan. The promise is that one equation replaces both.

### Two recipes that are one {#hook book=s-what-you-already-know video=one-technique}

- **Recipe 1:** compare several group means with $F = \dfrac{\text{SSB}/(k-1)}{\text{SSW}/(N-k)}$
- **Recipe 2:** fit $\hat y = b_0 + b_1x_1 + \dots + b_px_p$ to several inputs
- The gardener's three fertilisers gave $F = 23.25$

**Today:** write both as $\mathbf y = X\boldsymbol\beta + \boldsymbol\varepsilon$, and derive every formula from it.

> [!QUESTION] Why bother with matrices if the recipes work?
> The matrix form tells you which assumption each result needs, so you know what breaks when your data violate one.

Note:
At school level these looked like two techniques that happen to resemble each other. They are one technique. Stress the practical payoff: when someone at work asks whether a p-value can be trusted with clustered data or unequal spreads, the matrix derivation tells you exactly which step fails. We will recover the gardener's 23.25 from a regression before the end.

### What you already know {#already-know book=s-what-you-already-know}

- $\operatorname{Var}(X) = \mathbb{E}[(X - \mathbb{E}[X])^2]$; variances of independent terms add
- Least squares for one predictor minimises squared vertical distances
- Matrix multiplication, transpose, inverse, and $(AB)^\top = B^\top A^\top$
- $\chi^2_k$ is a sum of $k$ independent squared standard normals
- A ratio of independent chi-squares over their degrees of freedom is F

Note:
This is the toolkit for today. The variance rules carry the properties of the estimator. The matrix rules carry the algebra. The chi-square and F facts carry the tests. If anyone is rusty on the transpose of a product, refresh it before we start, because it appears in almost every derivation.

### The road ahead {#roadmap}

The session climbs in five steps:

```mermaid
flowchart LR
  A["Model and least squares"] --> B["Properties and Gauss-Markov"]
  B --> C["t, F, and ANOVA as regression"]
  C --> D["Intervals and diagnostics"]
  D --> E["When assumptions fail"]
```

Note:
We set up the model and solve it by least squares. Then we ask how good the estimator is, which leads to the Gauss-Markov theorem. Next come the tests, and the payoff that ANOVA is regression on indicators. Then prediction intervals and diagnostics, and finally what each broken assumption costs.

# The model and its fit

One equation for every input.

Note:
This section writes down the model, says exactly what it assumes, and solves it.

## The model

### The design matrix {#design-matrix book=s-the-model-in-matrix-form video=design-matrix}

Stack the $n$ responses in $\mathbf y$ and the inputs, one column each, in the $n \times p$ **design matrix** $X$.

- A column of 1s gives the intercept
- A continuous input, such as rainfall, fills a column with its values
- A category with $k$ levels fills $k - 1$ **indicator** columns against a baseline

$$\mathbf y = X\boldsymbol\beta + \boldsymbol\varepsilon, \qquad \mathbb{E}[\boldsymbol\varepsilon] = \mathbf 0, \quad \operatorname{Var}(\boldsymbol\varepsilon) = \sigma^2 I$$

Note:
Every input becomes a column. The error assumptions say each error has mean zero, the same variance, and no correlation with the others. We treat X as fixed, known numbers, and we assume its columns are linearly independent, so X has full column rank p. Each of these assumptions will be used somewhere, and we will flag exactly where.

### Why k − 1 indicators, not k? {#baseline book=s-the-model-in-matrix-form video=design-matrix}

The gardener's design, with fertiliser A as baseline:

$$X = \begin{bmatrix} \mathbf 1_4 & \mathbf 0 & \mathbf 0 \\ \mathbf 1_4 & \mathbf 1_4 & \mathbf 0 \\ \mathbf 1_4 & \mathbf 0 & \mathbf 1_4 \end{bmatrix}, \qquad \mathbf y = (10,12,11,13,\ 14,16,15,15,\ 9,11,10,8)^\top$$

- Columns: intercept, "is B", "is C"
- A row with zeros in both indicators is a plant on A

> [!QUESTION] What if I include all three indicators?
> They sum to the intercept column, so $X$ loses full rank and $\boldsymbol\beta$ has no unique solution.

Note:
Here is the gardener's data in matrix form, each block standing for four plants. With an intercept present, one category has to be the baseline, read off from rows where every indicator is zero. Include all three indicators and the columns are linearly dependent, which breaks the full-rank assumption. The postgraduate session shows what can still be estimated in that case.

## Least squares

### The normal equations {#normal-equations book=s-least-squares-and-the-normal-equations video=normal-equations}

Choose $\boldsymbol\beta$ to minimise $\operatorname{RSS}(\boldsymbol\beta) = (\mathbf y - X\boldsymbol\beta)^\top(\mathbf y - X\boldsymbol\beta)$. Setting the gradient to zero:

$$X^\top X\boldsymbol\beta = X^\top\mathbf y \quad\Longrightarrow\quad \hat{\boldsymbol\beta} = (X^\top X)^{-1}X^\top\mathbf y$$

- Full column rank makes $X^\top X$ invertible, so the solution is unique
- Equivalently, the residuals are orthogonal to every column: $X^\top\mathbf e = \mathbf 0$

> [!QUESTION] A zero gradient finds a stationary point. Is it the minimum?
> Yes. Completing the square gives $\operatorname{RSS}(\boldsymbol\beta) = \operatorname{RSS}(\hat{\boldsymbol\beta}) + \lVert X(\hat{\boldsymbol\beta} - \boldsymbol\beta)\rVert^2$.

Note:
Expand the residual sum of squares, differentiate, and set it to zero. That gives the normal equations, and full rank makes the solution unique. As for the question, the extra term is a squared length, never negative, and zero only at beta hat, so this is the unique global minimum without any second-derivative check.

### Watch least squares work {#demo-ls book=s-least-squares-and-the-normal-equations video=least-squares}

```demo
{ "id": "least-squares-line", "caption": "Drag the points and watch the fitted line, the residuals, and R-squared move together." }
```

- Each residual is a vertical gap between a point and the line
- The fit makes the sum of squared gaps as small as it can be

Note:
Use the demo with one predictor, where you can see everything. Drag a point far from the others and watch the line swing towards it, because squared gaps punish large misses heavily. Keep that in mind: it is the reason a single unusual point can dominate a fit, which we return to under diagnostics.

# How good is the estimator?

Unbiased, with a known variance, and best in a narrow sense.

Note:
With an estimator in hand, we ask the questions from the estimator chapter: is it unbiased, how variable is it, and could anything do better?

### Unbiased, using one assumption {#unbiased book=s-properties-of-the-estimator video=unbiased}

Substitute the model into the estimator:

$$\hat{\boldsymbol\beta} = (X^\top X)^{-1}X^\top(X\boldsymbol\beta + \boldsymbol\varepsilon) = \boldsymbol\beta + (X^\top X)^{-1}X^\top\boldsymbol\varepsilon$$

- Take expectations: $\mathbb{E}[\boldsymbol\varepsilon] = \mathbf 0$ gives $\mathbb{E}[\hat{\boldsymbol\beta}] = \boldsymbol\beta$
- Variance of a linear map, with $\operatorname{Var}(\boldsymbol\varepsilon) = \sigma^2 I$: $\operatorname{Var}(\hat{\boldsymbol\beta}) = \sigma^2(X^\top X)^{-1}$

> [!KEY]
> Unbiasedness uses only $\mathbb{E}[\boldsymbol\varepsilon] = \mathbf 0$. No normality, no equal variances.

Note:
The estimator splits into the truth plus a linear function of the noise. Unbiasedness needs only that the noise has mean zero. The variance formula needs more: equal variances and no correlation between errors. Remember this split, because when variances are unequal the estimator stays unbiased but the variance formula becomes wrong.

### The Gauss-Markov theorem {#gauss-markov book=s-properties-of-the-estimator video=gauss-markov}

Under $\mathbb{E}[\boldsymbol\varepsilon] = \mathbf 0$ and $\operatorname{Var}(\boldsymbol\varepsilon) = \sigma^2 I$, with **no normality**:

- Among all estimators that are **linear in $\mathbf y$** and **unbiased**, OLS has the smallest variance
- OLS is the **best linear unbiased estimator** (BLUE)
- Rival: the slope through the first and last points, linear and unbiased but noisier

> [!QUESTION] So OLS is always the best estimator?
> No. "Best" is only among linear unbiased ones. A biased or nonlinear estimator, built for heavy-tailed errors, can beat it.

Note:
State the theorem carefully, because it is often oversold. It compares least squares only with other estimators that are linear in y and unbiased. Within that class it wins, with no assumption on the shape of the errors. Outside that class, a biased estimator such as ridge regression, or a nonlinear one designed for heavy tails, is allowed to do better. The postgraduate session proves the theorem and prices the restriction.

### What "holding the others fixed" means {#fwl book=d-what-holding-the-others-fixed-means-exactly}

**Frisch-Waugh-Lovell:** the coefficient on $\mathbf x_2$ equals the slope of $\mathbf y$ on $\mathbf x_2$, after both are purged of the other inputs.

- Rent data: distance alone has slope $+0.40$; with area, $-2.18$
- Area rises 9.82 m² per km, and area's coefficient is 0.263
- Exact identity: $-2.18 + 9.82 \times 0.263 = 0.40$

> [!QUESTION] Did anyone hold area fixed?
> No. The fit found the comparison inside observational data, using only variation in distance that area does not explain.

Note:
This answers the school puzzle of why coefficients change when you add inputs. The multiple-regression coefficient uses only the part of an input that the other inputs can't explain. Leave area out, and distance takes credit for the extra space farther flats have. The omitted-variable formula is an identity for every dataset, not an approximation, which makes it a useful audit tool when someone reports a coefficient from a short model.

# Testing, and ANOVA as regression

One coefficient, a block of them, and the gardener again.

Note:
To test, we add one assumption, normal errors. This section builds the t test, the general F test, and then shows that the school ANOVA is a special case.

## The tests

### Testing one coefficient {#t-test book=s-testing-individual-coefficients-and-groups-of-them video=testing}

Add normality, $\boldsymbol\varepsilon \sim N(\mathbf 0, \sigma^2 I)$, and estimate $\hat\sigma^2 = \operatorname{RSS}/(n-p)$.

$$t = \frac{\hat\beta_j}{\hat\sigma\sqrt{[(X^\top X)^{-1}]_{jj}}} \sim t_{n-p} \quad \text{under } H_0: \beta_j = 0$$

- Rent data, 7 df: area $t = 18.43$, distance $t = -12.29$

> [!QUESTION] Why divide RSS by $n - p$?
> $\mathbb{E}[\operatorname{RSS}] = \sigma^2\operatorname{tr}(I - H) = (n-p)\sigma^2$. With $p = 1$ this is the familiar $n - 1$.

Note:
The t statistic is the estimate over its standard error, and the standard error comes straight from the variance formula with sigma squared estimated. The divisor n minus p is what makes that estimate unbiased; a trace identity proves it, with no normality needed. On the rent data both inputs are overwhelmingly significant on 7 degrees of freedom.

### The general linear hypothesis {#general-f book=s-testing-individual-coefficients-and-groups-of-them video=testing}

To test $q$ constraints $H_0: C\boldsymbol\beta = \mathbf d$, fit twice and compare:

```mermaid
flowchart LR
  A["Full model: RSS full, n − p df"] --> C["F = ΔRSS / q over RSS full / (n − p)"]
  B["Reduced model: constraint forced, RSS reduced"] --> C
  C --> D["Compare with F on q and n − p df"]
```

$$F = \frac{(\operatorname{RSS}_{\text{reduced}} - \operatorname{RSS}_{\text{full}})/q}{\operatorname{RSS}_{\text{full}}/(n-p)} \sim F_{q,\,n-p}$$

Note:
To test several coefficients together, fit the model as given and again with the constraint imposed. Forcing a constraint can only increase the residual sum of squares, and the question is whether the increase is larger than noise. A single coefficient's t test is the case q equals 1, where F is t squared. On the rent data, testing both slopes at once gives F of 176.6 on 2 and 7 degrees of freedom.

## ANOVA is regression

### The indicator fit recovers the group means {#anova-coefs book=s-anova-is-regression-on-indicator-variables video=anova-is-regression}

Fit $y = \beta_0 + \beta_1 D_B + \beta_2 D_C + \varepsilon$ to the gardener's plants:

| Coefficient | Meaning | Value |
|---|---|---|
| $\hat\beta_0$ | $\bar x_A$ | 11.5 |
| $\hat\beta_1$ | $\bar x_B - \bar x_A$ | 3.5 |
| $\hat\beta_2$ | $\bar x_C - \bar x_A$ | $-2.0$ |

- These weights make every fitted value equal its own group mean

Note:
Least squares wants each fitted value as close as possible to its data. With indicators, the best it can do is put every plant at its own group's mean. So the intercept is group A's mean, 11.5, and each indicator's weight is that group's gap from A: 3.5 for B and minus 2 for C. The coefficients are the group means in disguise.

### The same F, to the decimal {#anova-f book=s-anova-is-regression-on-indicator-variables video=anova-is-regression}

- Full model residuals: each plant minus its group mean, so $\operatorname{RSS}_{\text{full}} = \text{SSW} = 12$
- Reduced model $y = \beta_0 + \varepsilon$ fits the grand mean: $\operatorname{RSS}_{\text{reduced}} = \text{SST} = 74$
- Test $\beta_1 = \beta_2 = 0$ with $q = 2$

$$F = \frac{(74 - 12)/2}{12/9} = \frac{\text{SSB}/(k-1)}{\text{SSW}/(N-k)} = 23.25$$

> [!KEY]
> ANOVA is not analogous to regression on indicators. It is regression on indicators.

Note:
Next, compare two fits. The full model leaves each plant's deviation from its group mean, so its residual sum is the within-group 12. Dropping both indicators leaves only the grand mean, so its residual sum is the total, 74. The general F test gives exactly the school ANOVA formula and exactly 23.25. Anything you learn about regression, diagnostics, intervals, extra covariates, also applies to group comparisons.

### Checking it in code {#numpy-check book=s-a-worked-example video=worked-example}

The following code fits both models with `numpy`:

```python
X = np.zeros((12, 3)); X[:, 0] = 1
X[4:8, 1] = 1; X[8:12, 2] = 1          # B and C indicators
beta_hat, rss_full, *_ = np.linalg.lstsq(X, y, rcond=None)
rss_reduced = np.sum((y - y.mean()) ** 2)
F = ((rss_reduced - rss_full[0]) / 2) / (rss_full[0] / 9)
```

- Output: $\hat{\boldsymbol\beta} = (11.5, 3.5, -2.0)$, RSS 12 and 74, $F = 23.25$

> [!TIP]
> Any regression library runs an ANOVA if you pass it indicator columns.

Note:
This is the worked example in five lines. The design matrix has a column of ones and the two indicators. Least squares returns the group mean and the two gaps, the residual sums match SSW and SST, and F matches the hand calculation exactly. At work, this is how ANOVA is usually run: as a regression with a categorical input.

# Prediction and diagnostics

Where will the next point land, and should you trust the fit?

Note:
Two practical questions remain once a model is fitted: how uncertain is a prediction, and do the data look like the model?

### Mean response against one new point {#intervals book=s-confidence-intervals-and-prediction-intervals video=intervals}

$$\text{CI: } \hat y_0 \pm t_{n-p,\alpha/2}\,\hat\sigma\sqrt{h_0} \qquad \text{PI: } \hat y_0 \pm t_{n-p,\alpha/2}\,\hat\sigma\sqrt{1 + h_0}$$

```mermaid
xychart-beta
  title "Rent data: half-widths against h₀ = x₀ᵀ(XᵀX)⁻¹x₀"
  x-axis "h₀" [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0]
  y-axis "Half-width, ₹ thousand" 0 --> 1.8
  line [0, 0.37, 0.52, 0.64, 0.74, 0.83, 0.91, 1.05, 1.17]
  line [1.17, 1.23, 1.28, 1.33, 1.38, 1.43, 1.48, 1.57, 1.65]
```

Note:
The lower line is the confidence interval for the average rent of such flats; the upper line is the prediction interval for one flat. The extra 1 is the new flat's own error, which no amount of data removes, so the prediction half-width never drops below about 1.17 here. For a 70 square metre flat at 1 kilometre, h nought is 0.524: the mean is 19.78 plus or minus 0.85, and one flat is plus or minus 1.44.

### Reading the diagnostics {#diagnostics book=s-diagnostics video=diagnostics}

```mermaid
flowchart TD
  A["Plot residuals against fitted values"] --> B{"Pattern?"}
  B -->|None| C["Fit looks adequate"]
  B -->|Curve| D["Missing term, such as a square"]
  B -->|Fan| E["Variance not constant"]
```

- **Leverage** $h_{ii}$, the diagonal of $H = X(X^\top X)^{-1}X^\top$: how unusual a point's inputs are
- **Cook's distance**: leverage and residual combined into one influence score

Note:
The residual plot is the first check after every fit. No pattern is what you want. A curve says the mean is not linear in the inputs you used. A fan says the spread changes with the fitted value. Leverage measures how far a point's inputs sit from the rest, and Cook's distance asks how much the coefficients would move without that point.

### One point that hides its residual {#influential book=d-breaking-two-assumptions-on-purpose}

Five points near $y = 2x$ give slope 1.99. Add $(15, 12)$: leverage 0.936, slope falls to 0.61.

```mermaid
xychart-beta
  title "Cook's distance for each of the six points"
  x-axis "Point" [1, 2, 3, 4, 5, 6]
  y-axis "Cook's distance" 0 --> 30
  bar [0.34, 0.06, 0.0, 0.05, 0.22, 29.05]
```

> [!QUESTION] Wouldn't its large residual flag it?
> No. Its residual is $-1.15$, smaller than four others, because the line moved to meet it.

Note:
This is the demo's lesson with numbers. The sixth point sits so far to the right that it nearly decides the slope on its own. Because the line bends towards it, its residual looks ordinary and a residual plot misses it. Cook's distance multiplies by a leverage factor and returns 29, against at most 0.34 for the others. Always look at leverage, not only residuals.

# When assumptions fail

What each broken assumption costs.

Note:
Every assumption from the start of the session returns here, with what breaks when it fails and what survives.

### The five assumptions {#assumptions book=s-assumptions-and-when-they-fail video=assumptions}

| Assumption | If it fails |
|---|---|
| Linear in parameters | Squares and interactions are fine; a nonlinear model is not |
| Independence | Standard errors understate uncertainty |
| Constant variance | Unbiased still, but not BLUE; variance formula wrong |
| Normality | $t$ and $F$ only approximate, fine for large $n$ |
| Full column rank | No unique $\hat{\boldsymbol\beta}$ |

> [!QUESTION] Is $y = \beta_0 + \beta_1 x + \beta_2 x^2$ a linear model?
> Yes. It is linear in the $\beta$s; $x^2$ is one more column of $X$.

Note:
Walk down the table and tie each row to the derivation where the assumption was used. Linearity is about the parameters, so curves built from extra columns stay inside the framework. Independence and constant variance were used in the variance formula, so their failure hits standard errors. Normality was used only for exact t and F. Full rank was used to invert X transpose X.

### Unequal variances, measured {#heteroskedasticity book=d-breaking-two-assumptions-on-purpose}

Simulated: 50 points, error spread $0.3x^2$, 20,000 runs. Nominal 95% intervals for the slope:

```mermaid
xychart-beta
  title "Actual coverage of a nominal 95% interval"
  x-axis ["Classical", "Sandwich HC0", "Sandwich HC3"]
  y-axis "Coverage" 0.8 --> 1
  bar [0.885, 0.927, 0.942]
```

- The **sandwich** $(X^\top X)^{-1}X^\top\Omega X(X^\top X)^{-1}$ replaces $\sigma^2(X^\top X)^{-1}$

Note:
When the spread grows with x, the classical interval covers the true slope only 88.5 percent of the time instead of 95. The largest errors sit at the largest x, exactly where points pull hardest on the slope, and one pooled sigma averages that away. White's sandwich estimator plugs in squared residuals and recovers most of the gap; the HC3 version, with a leverage correction, gets to 94.2 percent.

### Correlated inputs {#collinearity book=d-what-holding-the-others-fixed-means-exactly}

$$\operatorname{Var}(\hat\beta_2) = \frac{\sigma^2}{S_{22}}\cdot\frac{1}{1 - R_2^2}$$

- $R_2^2$: the $R^2$ from regressing $\mathbf x_2$ on the other inputs
- The second factor is the **variance inflation factor**; rent data: $1/(1 - 0.623) = 2.65$
- Large standard errors on single coefficients; fitted values and overall F unharmed

> [!QUESTION] Does collinearity bias the coefficients?
> No. $\hat{\boldsymbol\beta}$ stays unbiased; only its variance grows.

Note:
When two inputs move together, the data hold little information about each one separately. The variance inflation factor measures the damage: area and distance share 62 percent of their variation, which inflates the variance of each slope by a factor of 2.65. Individual t tests can fail even when the inputs matter jointly, so look at the overall F before dropping anything.

# Summary

The matrix form in five lines.

Note:
We close with what to keep, the formulas, and where the material goes next.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- Every linear model is $\mathbf y = X\boldsymbol\beta + \boldsymbol\varepsilon$; least squares solves it in one formula
- Unbiasedness needs only mean-zero errors; the variance formula needs $\sigma^2 I$
- Gauss-Markov: OLS is **best among linear unbiased** estimators
- One coefficient: $t$; several: compare full and reduced fits with $F$
- One-way ANOVA is the $F$ test on group indicators

Note:
These five lines are the session. Stress the bookkeeping of assumptions: each result uses a specific one, and knowing which tells you what survives when your data misbehave. And remember the headline: ANOVA is a regression, so everything in the regression toolkit applies to group comparisons.

### Formulas to remember {#formulas-summary book=s-least-squares-and-the-normal-equations}

$$\hat{\boldsymbol\beta} = (X^\top X)^{-1}X^\top\mathbf y, \qquad \operatorname{Var}(\hat{\boldsymbol\beta}) = \sigma^2(X^\top X)^{-1}$$

$$F = \frac{(\operatorname{RSS}_{\text{reduced}} - \operatorname{RSS}_{\text{full}})/q}{\operatorname{RSS}_{\text{full}}/(n-p)}$$

| Question | Tool |
|---|---|
| Does one input matter? | $t$ test on $\hat\beta_j$ |
| Do several matter jointly, or do groups differ? | General F test |
| Where will one more point land? | Prediction interval |

Note:
Three formulas carry almost everything: the estimator, its variance, and the compare-two-fits F statistic. The table is the decision guide for the questions you will be asked at work. The group comparison and the joint test of several slopes use the same tool.

### What comes next {#whats-next book=s-stepping-up}

- **Postgraduate session:** least squares as a projection, and why $t$ and $F$ are **exact**
- It also handles $X$ without full rank, and what "best" costs
- **Next chapter:** responses that are counts or yes-or-no answers are not continuous and roughly normal
- **Generalised linear models** fit them, by a weighted version of this least squares

Note:
The postgraduate session takes the same model and asks why beta hat is normal, why the residual sum of squares is chi-square, and why the two are independent, all from one theorem about projections. The next chapter extends the model to counts and binary outcomes. Each fitting step there is a weighted least-squares problem, so today's machinery carries straight over.
