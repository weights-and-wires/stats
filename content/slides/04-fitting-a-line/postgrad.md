---
title: Fitting a line, as geometry
subtitle: Given one measurement, what is your best guess at the other?
notes: |
  You already know how to derive the least squares line one partial
  derivative at a time. Today we throw that machinery away and replace it with
  one geometric fact, orthogonal projection, which proves the variance
  decomposition, the optimality theorem, and the influence diagnostics in a
  line each, for any number of predictors.
---

# Introduction

One picture in place of a page of sums.

Note:
Let's start with what the scalar derivation can't do, because that's the
motivation for everything that follows.

### Why rebuild a result you can already derive? {#why-geometry video=known book=s-what-you-already-know}

- The scalar derivation re-derives from nothing when the model changes shape
- It can't say in one line what the **best** unbiased estimator is
- It can't say what $y_i - \bar y = (\hat y_i - \bar y) + e_i$ is as a mathematical object
- Geometry answers all three, for any number of predictors

> [!QUESTION] Is this a reformulation or a different method?
> Same estimator, same numbers. The geometry changes which proofs are short.

Note:
Add a second predictor to the undergraduate derivation and every sum needs
redoing. That's a sign we're working at the wrong level of abstraction. The
projection view gives the same estimator for the study-hours data, the same
3.76 and 0.988, but it makes the structural results nearly free. Keep that
promise in mind: each slide should feel shorter than its scalar version.

### What you already know {#what-you-know book=s-what-you-already-know}

- $\hat\beta_1 = S_{xy}/S_{xx}$ is unbiased, with $\operatorname{Var}(\hat\beta_1) = \sigma^2/S_{xx}$
- SST = SSR + SSE and $R^2 = \text{SSR}/\text{SST}$
- $\hat\sigma^2 = \text{RSS}/(n-2)$ is unbiased for $\sigma^2$
- $\hat z_y = r\,z_x$: fitted values regress towards the mean when $|r| < 1$
- $\langle u, v\rangle = \sum_i u_i v_i$ makes orthogonality meaningful in $\mathbb{R}^n$

Note:
These are the undergraduate results, all derived by expanding sums. The last
bullet is the only extra ingredient: treat a column of data as a vector in n
dimensions, with the ordinary dot product. Once you do, "uncorrelated" and
"perpendicular" become the same statement.

### Roadmap {#roadmap}

1. **Least squares as projection:** design matrix, normal equations, hat matrix, Pythagoras
2. **Optimality:** Gauss-Markov, its proof, and three ways to beat it
3. **Prediction, fit, and influence:** conditional expectation, $R^2$ as a cosine, leverage
4. **Where the conditions bite:** attenuation, heteroscedasticity, normality, consistency
5. **Summary**

Note:
Four content sections. The first builds the geometry. The second uses it to
prove the optimality theorem and shows exactly which condition each
counterexample removes. The third connects the line to the best predictor of
all and to diagnostics. The last is about failure modes, with numbers.

# Least squares as projection

Data as a vector, the fit as its shadow on a subspace.

Note:
This section sets up the matrix model and shows that least squares is
orthogonal projection. Everything after this depends on it.

## The matrix model

### The design matrix {#design-matrix video=projection book=s-least-squares-as-projection}

$$X = \begin{bmatrix} 1 & x_1 \\ \vdots & \vdots \\ 1 & x_n \end{bmatrix}, \qquad X\beta = \beta_0\mathbf{1} + \beta_1 x$$

$$Y = X\beta + \varepsilon, \qquad \mathbb{E}[\varepsilon] = 0, \quad \operatorname{Cov}(\varepsilon) = \sigma^2 I_n$$

- Stack the $n$ observations into $y \in \mathbb{R}^n$
- One condition: uncorrelated errors with constant variance

Note:
The design matrix has a column of ones and a column of x values. The model
is the undergraduate model written once instead of n times. The covariance
condition says the errors are uncorrelated with equal variance. That's
slightly weaker than independence, and it's all Gauss-Markov will need.

### The normal equations, in one line {#normal-equations book=s-least-squares-as-projection}

$$\nabla_\beta \lVert y - X\beta \rVert^2 = -2X^\top(y - X\beta) = 0 \;\Longrightarrow\; X^\top X\beta = X^\top y$$

$$\hat\beta = (X^\top X)^{-1} X^\top y \quad \text{when } X \text{ has full column rank}$$

> [!QUESTION] When does full column rank fail in simple regression?
> When every $x_i$ is equal. Then $\det(X^\top X) = nS_{xx} = 0$, the same degenerate case as before.

Note:
Minimise the squared norm, set the gradient to zero, and you get the normal
equations as one vector equation. They're the same two scalar equations the
undergraduate tier wrote out. Full column rank makes X transpose X
invertible. For two columns, the determinant of X transpose X is n times S x
x, so the rank condition is the familiar requirement that the x values vary.

### The picture {#projection-picture book=s-least-squares-as-projection}

```mermaid
flowchart LR
  Y["Data vector y in ℝⁿ"] --> P["Project orthogonally onto col(X)"]
  P --> F["Fitted vector ŷ = Xβ̂"]
  P --> E["Residual e = y − ŷ, perpendicular to col(X)"]
```

- $\hat y$ is the point in $\operatorname{col}(X)$ closest to $y$
- Nothing here depends on $X$ having two columns rather than fifty

Note:
Here's the geometry. The column space of X is a plane through the origin in
n-dimensional space, spanned by the ones vector and the x vector. Every
possible set of fitted values lives in that plane. Least squares picks the
point in the plane closest to y, which is the foot of the perpendicular.
Stress the last bullet: with fifty predictors the plane becomes a
fifty-dimensional subspace and nothing else changes.

## The hat matrix

### The hat matrix {#hat-matrix video=hat-matrix book=s-the-hat-matrix-and-the-geometry-of-residuals}

$$H = X(X^\top X)^{-1}X^\top, \qquad \hat y = Hy, \qquad e = (I - H)y$$

- $H$ is symmetric and idempotent, $H^2 = H$: an orthogonal projection onto $\operatorname{col}(X)$
- $I - H$ projects onto the orthogonal complement
- $\operatorname{tr} H = p$, the number of columns

Note:
H puts the hat on y, hence the name. Symmetric and idempotent is the
algebraic signature of an orthogonal projection: projecting twice changes
nothing. I minus H projects onto everything perpendicular to the column
space, which is where the residual lives. The trace fact will return when we
look at leverage.

### Residuals are orthogonal to the design {#orthogonality book=s-the-hat-matrix-and-the-geometry-of-residuals}

$$X^\top(y - X\hat\beta) = X^\top e = 0$$

- So $e \perp \operatorname{col}(X)$, hence $e \perp \hat y$
- First row: $\sum_i e_i = 0$; second row: $\sum_i x_i e_i = 0$
- Since $\mathbf{1} \in \operatorname{col}(X)$, $e \perp \hat y - \bar y\mathbf{1}$

> [!QUESTION] What if the model has no intercept?
> Then $\mathbf{1}$ may lie outside $\operatorname{col}(X)$, residuals need not sum to zero, and the split around $\bar y$ can fail.

Note:
The normal equations, read again, say the residual is perpendicular to every
column of X. The two rows are the undergraduate residual constraints, which
took a page to motivate there. The intercept matters because it puts the ones
vector in the column space, and that's what lets us centre at y bar. Drop the
intercept and that guarantee goes with it.

### SST = SSR + SSE is Pythagoras {#pythagoras video=pythagoras book=s-the-hat-matrix-and-the-geometry-of-residuals}

$$\lVert y - \bar y \mathbf{1} \rVert^2 = \lVert \hat y - \bar y \mathbf{1} \rVert^2 + \lVert e \rVert^2$$

- Two orthogonal legs, one hypotenuse
- Exact for any $n$ and any number of predictors, given an intercept
- Study hours: $601.5 = 594.38 + 7.12$

> [!KEY]
> The variance decomposition is one orthogonality fact, not an algebraic coincidence.

Note:
Decompose the centred response into the centred fitted vector plus the
residual. Those two pieces are perpendicular, so the squared lengths add.
That's SST equals SSR plus SSE. The undergraduate tier had to show a cross
term vanishes; here, the cross term is an inner product of perpendicular
vectors. For the study data, the numbers are 601.5, 594.38, and 7.12.

# Optimality

In what sense is least squares the best you can do?

Note:
With the geometry in place, the Gauss-Markov theorem has a short proof.
Then we break each of its conditions in turn.

## Gauss-Markov

### The Gauss-Markov theorem {#gauss-markov video=gauss-markov book=s-the-hat-matrix-and-the-geometry-of-residuals}

**Conditions:** $Y = X\beta + \varepsilon$, $\mathbb{E}[\varepsilon] = 0$, $\operatorname{Cov}(\varepsilon) = \sigma^2 I$, $X$ of full column rank.

**Conclusion:** for every $\tilde\beta$ linear in $Y$ and unbiased for $\beta$,

$$\operatorname{Cov}(\tilde\beta) - \operatorname{Cov}(\hat\beta) \succeq 0$$

- $\hat\beta$ is the **best linear unbiased estimator**, in the positive semidefinite ordering

> [!QUESTION] Does it need normal errors?
> No. Only mean zero and spherical covariance. Normality buys more: best among all unbiased estimators.

Note:
State it precisely, because each word matters. Linear in Y, unbiased at
every beta, spherical errors, full rank. The conclusion is a matrix
inequality: the difference of covariance matrices is positive semidefinite.
Under normal errors you get a stronger result, minimum variance among all
unbiased estimators, linear or not, from sufficiency arguments in a later
chapter.

### Proof in three lines {#gauss-markov-proof book=d-gauss-markov-proved-and-three-ways-to-beat-it}

Let $\tilde\beta = CY$ and $A = X^\top X$. Unbiasedness forces $CX = I$. Write $C = A^{-1}X^\top + D$, so $DX = 0$:

$$\operatorname{Cov}(\tilde\beta) = \sigma^2 CC^\top = \sigma^2 A^{-1} + \sigma^2 DD^\top$$

- The cross terms vanish because $DX = 0$
- $DD^\top \succeq 0$, with equality only when $D = 0$
- Hence $\operatorname{Var}(c^\top\tilde\beta) \ge \operatorname{Var}(c^\top\hat\beta)$ for every $c$, including any fitted value

Note:
Unbiasedness at every beta means C X equals the identity. Split C into the
least squares part plus a remainder D, and unbiasedness says D annihilates X.
Expand the covariance and the cross terms die for the same reason. What's
left is the least squares covariance plus a positive semidefinite extra.
The corollary for every linear combination is what makes the theorem useful.

### Three ways to beat it {#beat-it book=d-gauss-markov-proved-and-three-ways-to-beat-it}

| Drop | Winner | Example |
|---|---|---|
| Unbiased | Shrinkage $S_{xy}/(S_{xx} + \lambda)$ | Lower MSE for small $\lambda > 0$ |
| Linear | Midrange, uniform errors | $n = 20$: variance $0.0043$ against $0.0167$ |
| $\sigma^2 I$ | Generalised least squares | Variances 1 and 4: $0.8$ against $1.25$ |

Note:
Each condition is essential. Allow bias and shrinkage wins on mean squared
error. Allow nonlinear estimators and, with uniform errors, the midrange beats
the mean, with variance falling like one over n squared. Allow unequal
variances and weighting wins: averaging measurements with variances 1 and 4
gives 1.25, while weights four fifths and one fifth give 0.8.

### Shrinkage always helps a little {#shrinkage book=d-gauss-markov-proved-and-three-ways-to-beat-it}

$$m(\lambda) = \frac{\sigma^2 S_{xx} + \lambda^2\beta_1^2}{(S_{xx} + \lambda)^2}, \qquad m'(0) = -\frac{2\sigma^2}{S_{xx}^2} < 0$$

```mermaid
xychart-beta
  title "MSE of the shrunk slope, σ² = Sxx = β₁ = 1"
  x-axis "λ" [0, 0.25, 0.5, 0.75, 1, 1.5, 2, 3]
  y-axis "MSE" 0 --> 1
  line [1, 0.68, 0.556, 0.51, 0.5, 0.52, 0.556, 0.625]
```

> [!QUESTION] Why not always shrink?
> The best $\lambda^\star = \sigma^2/\beta_1^2$ depends on the unknown slope. This shows existence, not an estimator.

Note:
In centred simple regression, shrink the slope by adding lambda to the
denominator. Its mean squared error starts falling at lambda zero, so some
shrinkage always helps. In this illustration the minimum is at lambda equal
to 1, halving the error. The catch is that the optimal lambda depends on the
slope you're estimating. Turning this into a usable estimator is the business
of regularisation, much later in the course.

# Prediction, fit, and influence

What the line targets, what $R^2$ measures, and which points steer it.

Note:
We step back from fixed x and ask what the line is estimating when x is
random too. Then we read R squared and leverage off the same geometry.

## The target

### The best predictor of all {#conditional video=conditional book=s-conditional-expectation-as-the-target}

For jointly distributed $(X, Y)$ and any measurable $g$:

$$\mathbb{E}[(Y-g(X))^2] = \mathbb{E}\big[(Y - \mathbb{E}[Y\mid X])^2\big] + \mathbb{E}\big[(\mathbb{E}[Y\mid X] - g(X))^2\big]$$

- The second term is zero exactly when $g(X) = \mathbb{E}[Y \mid X]$ almost surely
- So $g^\star(x) = \mathbb{E}[Y \mid X = x]$ is the $L^2$-optimal predictor

Note:
Let x be random as well. Among every measurable function, the conditional
expectation minimises mean squared error. The proof is the tower property:
the cross term in the expansion has expectation zero. The first term is
irreducible noise, and the second measures how far your predictor is from the
conditional mean. That second term is where the line pays for being a line.

### The line as best linear approximation {#best-linear book=s-conditional-expectation-as-the-target}

```mermaid
xychart-beta
  title "E[Y | X = x] = x² and its best line −7 + 6x"
  x-axis "x" [1, 2, 3, 4, 5]
  y-axis "y" -2 --> 26
  line [1, 4, 9, 16, 25]
  line [-1, 5, 11, 17, 23]
```

- The line minimises the same loss over $g(x) = a + bx$ only
- Equal to $\mathbb{E}[Y \mid X = x]$ when that is linear, as for bivariate normal $(X, Y)$

> [!QUESTION] When should I leave the linear class?
> When residuals show structure. The line stays a valid summary but stops being the best predictor.

Note:
The least squares line minimises the same criterion over a restricted class.
If the conditional mean is linear, as it is for a bivariate normal pair, the
line is the best predictor outright. If it curves, as here with x squared on
five points, the line is the best linear approximation and misses
systematically at both ends and in the middle.

## Fit and influence

### R² is a squared cosine {#r2-cosine video=r2-cosine book=s-best-linear-prediction-and-r-as-a-squared-cosine}

$$\cos^2\theta = \frac{\lVert \hat y - \bar y\mathbf{1}\rVert^2}{\lVert y - \bar y\mathbf{1}\rVert^2} = \frac{\text{SSR}}{\text{SST}} = R^2$$

- $\theta$: angle between the centred response and its projection
- $R^2 = 1$: parallel, every point on the line; $R^2 = 0$: orthogonal
- Study hours: $R^2 \approx 0.988$, so $\theta \approx 6.2°$

Note:
The right triangle from the Pythagoras slide has an angle at the origin.
Its squared cosine is SSR over SST, which is R squared. So R squared equals r
squared was never a coincidence: r is the cosine of the angle between the
centred x and y vectors. For the study data the response sits about six
degrees off the plane.

### Leverage {#leverage video=leverage book=s-best-linear-prediction-and-r-as-a-squared-cosine}

$$h_{ii} = \frac{1}{n} + \frac{(x_i - \bar x)^2}{S_{xx}}, \qquad \sum_i h_{ii} = \operatorname{tr} H = 2$$

```mermaid
xychart-beta
  title "Leverage, study-hours data"
  x-axis "Hours" [2, 3, 4, 5, 6, 7, 8, 9]
  y-axis "hᵢᵢ" 0 --> 0.5
  bar [0.417, 0.274, 0.179, 0.131, 0.131, 0.179, 0.274, 0.417]
```

Note:
The diagonal of the hat matrix measures how much each point pulls its own
fitted value. In simple regression it's 1 over n plus the squared distance
from the mean hours, over S x x. The ends of the design have the most
leverage, and the eight values sum to 2, the number of columns. Leverage
alone isn't harm: a high-leverage point with a small residual sits where the
line already predicts it well.

### Deletion and influence {#influence book=d-leverage-deletion-and-influence}

$$y_i - x_i^\top\hat\beta_{(i)} = \frac{e_i}{1 - h_{ii}}$$

$$D_i = \frac{e_i^2}{p\,\hat\sigma^2}\cdot\frac{h_{ii}}{(1 - h_{ii})^2}$$

- Proof: Sherman-Morrison on $(A - x_ix_i^\top)^{-1}$
- Leave-one-out cross-validation needs no refitting: $\frac1n\sum_i \big(e_i/(1 - h_{ii})\big)^2$

Note:
Deleting one point has a closed form. The deleted residual is the ordinary
residual inflated by one over one minus the leverage. Cook's distance
combines residual size with leverage. Both come from the Sherman-Morrison
rank-one update. A practical bonus: leave-one-out cross-validation for least
squares costs one fit, not n fits.

### One student can steer the line {#ninth-student book=d-leverage-deletion-and-influence}

Add a ninth student: 20 hours, 60 marks. Slope falls from 3.76 to 0.45.

```mermaid
xychart-beta
  title "Cook's distance with the ninth student"
  x-axis "Hours" [2, 3, 4, 5, 6, 7, 8, 9, 20]
  y-axis "Dᵢ" 0 --> 18
  bar [0.30, 0.08, 0.01, 0.00, 0.01, 0.03, 0.05, 0.18, 17.73]
```

- $h \approx 0.837$, $e \approx -9.59$, deleted residual $\approx -58.8$

Note:
Here's the diagnostic at work. The added point's ordinary residual is only
about minus 9.6, smaller than some others, because it dragged the line
towards itself. Its leverage is 0.837, so the factor h over one minus h
squared is about 31. The deleted residual is minus 58.8, and Cook's distance
is about 17.7 against at most 0.30 for the rest. A residual list would never
have flagged it.

# Where the conditions bite

Which failures cost efficiency, and which cost the right answer.

Note:
This section separates failures into two kinds: those that make the slope
noisier or its standard error wrong, and those that make it converge to the
wrong number.

### Measurement error attenuates the slope {#attenuation video=attenuation book=s-where-the-conditions-bite}

Regress $Y$ on $W = X + U$, with $U$ independent, mean zero, variance $\sigma_u^2$:

$$\hat\beta_1 \xrightarrow{p} \beta_1 \cdot \frac{\sigma_X^2}{\sigma_X^2 + \sigma_u^2}$$

```mermaid
xychart-beta
  title "Attenuation factor against noise ratio σu²/σX²"
  x-axis "Noise ratio" [0, 0.25, 0.5, 1, 2, 4]
  y-axis "Factor" 0 --> 1
  line [1, 0.8, 0.667, 0.5, 0.333, 0.2]
```

Note:
If the predictor is noisy, the slope converges to the wrong value, shrunk by
the reliability ratio. With noise variance equal to signal variance, you
recover half the true slope. This is a bias in the probability limit, so more
data estimates the wrong number more precisely. Assuming your predictor is
exact when it isn't understates every effect you fit.

### Heteroscedasticity costs efficiency, not consistency {#heteroscedasticity video=conditions book=s-where-the-conditions-bite}

- $\hat\beta$ stays unbiased: unbiasedness used only $\mathbb{E}[\varepsilon] = 0$
- It loses the Gauss-Markov optimum, and $\sigma^2/S_{xx}$ is the wrong variance
- Weighted least squares down-weights noisy points and restores optimality
- Or keep $\hat\beta$ and repair its covariance with the sandwich

$$\operatorname{Cov}(\hat\beta) = A^{-1}X^\top\Sigma XA^{-1}, \qquad \hat\Sigma = \operatorname{diag}(e_i^2)$$

> [!TIP]
> When the weights would be guesses, White's sandwich keeps valid inference at the cost of efficiency.

Note:
Unequal variances leave the estimate centred correctly but make it
inefficient and make the textbook standard error wrong. Two remedies. If you
know the variance structure, weight by it. If you don't, keep ordinary least
squares and use the sandwich covariance with squared residuals in the middle,
which is consistent under heteroscedasticity of unknown form with independent
errors.

### Normality: needed for exact inference only {#normality book=s-where-the-conditions-bite}

- Gauss-Markov and the projection geometry need finite variance, not normality
- Exact $t$ and $F$ tests for $\beta_1$ need normal errors, or a CLT to stand in
- The CLT for the slope needs the largest leverage to vanish: $\max_i h_{ii} \to 0$

> [!QUESTION] Doesn't a big sample always rescue the $t$ interval?
> No. With $x_i = 2^i$ the last point keeps about $3/4$ of the weight, so non-normal errors never average out.

Note:
Estimation doesn't care about normality. Exact inference does, or a central
limit theorem has to stand in. That CLT has a condition people forget: no
single point can keep a fixed share of the weight. With x growing like powers
of 2, the last point's weight tends to three quarters, and with exponential
errors the slope is never asymptotically normal, at any sample size.

### Consistency needs spreading design {#consistency book=d-when-is-the-slope-consistent}

$$\operatorname{Var}(\hat\beta_1) = \frac{\sigma^2}{S_{xx}} \to 0 \quad\text{whenever}\quad S_{xx} \to \infty$$

- Sufficient by Chebyshev; necessary under normal errors
- Counterexample: $x_i = 1/i$ gives $S_{xx} \uparrow \pi^2/6 \approx 1.645$
- The slope's SD never falls below $\approx 0.78\,\sigma$, however large $n$

Note:
The undergraduate variance formula answers when the slope is consistent.
If S x x grows without bound, the variance goes to zero and Chebyshev does
the rest. Under normal errors that's also necessary. A design that crowds
together, like x equal to one over i, stops adding information: S x x
converges to pi squared over six, and the standard deviation hits a floor.

# Summary

One projection, and the conditions that make it optimal.

Note:
Let's collect the results, then point to where the course goes with them.

### Key ideas {#key-ideas book=s-stepping-up}

- Least squares is orthogonal projection of $y$ onto $\operatorname{col}(X)$
- $X^\top e = 0$; SST = SSR + SSE is Pythagoras; $R^2 = \cos^2\theta$
- Gauss-Markov: BLUE under mean zero and $\sigma^2 I$, no normality
- The line is the best linear approximation to $\mathbb{E}[Y \mid X]$
- Leverage $h_{ii}$ and Cook's $D_i$ expose points that steer the fit
- Measurement error biases; heteroscedasticity costs efficiency

Note:
Six ideas, and they all hang off the first one. Once least squares is a
projection, the residual's orthogonality gives the decomposition, the cosine,
and the leverage. Gauss-Markov uses the same structure. The last bullet is
the practical sorting rule for failures.

### Formulas to remember {#formulas-to-remember}

$$\hat\beta = (X^\top X)^{-1}X^\top y, \quad H = X(X^\top X)^{-1}X^\top, \quad h_{ii} = \tfrac1n + \tfrac{(x_i - \bar x)^2}{S_{xx}}$$

$$R^2 = \cos^2\theta, \quad D_i = \frac{e_i^2}{p\hat\sigma^2}\cdot\frac{h_{ii}}{(1-h_{ii})^2}, \quad \operatorname{plim}\hat\beta_1 = \beta_1\frac{\sigma_X^2}{\sigma_X^2 + \sigma_u^2}$$

Note:
Six formulas. The estimator and the hat matrix carry the geometry. Leverage
and Cook's distance are the diagnostics. The cosine reads R squared off the
picture, and the attenuation factor is the one to quote whenever someone
regresses on a noisy measurement.

### Which fix for which failure? {#which-fix}

```mermaid
flowchart TD
  Q["What is wrong?"] --> A["Noisy predictor"]
  Q --> B["Unequal variance"]
  Q --> C["One dominant point"]
  Q --> D["Curved mean"]
  A --> A1["Biased: model the error, more data will not help"]
  B --> B1["Weighted least squares or sandwich SEs"]
  C --> C1["Check leverage and Cook's distance"]
  D --> D1["Leave the linear class"]
```

Note:
Use this as the decision guide. A noisy predictor is the dangerous one,
because it biases the answer. Unequal variance is a standard-error problem
with standard fixes. A dominant point shows up in leverage and Cook's
distance, not in residuals. A curved mean means the line is a summary, not
the best predictor.

### What comes next {#whats-next video=where-next book=s-stepping-up}

- A fitted line is a guess; judging it means saying how it behaves on unseen data
- That needs a language for uncertainty: **probability as a measure**, the next chapter
- The research tier asks what happens when predictors match or exceed $n$
- There the projection interpolates, and double descent and benign overfitting begin

Note:
Everything today assumed n comfortably larger than the number of columns,
so the projection had room to spare. The next chapter puts probability on
firm ground, which the inference results we previewed need. The research tier
follows this geometry to the case where the room disappears, which is where
modern machine learning theory picks it up.
