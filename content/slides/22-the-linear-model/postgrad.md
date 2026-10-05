---
title: The linear model, as geometry
subtitle: How do you fit and test a relationship with many inputs at once?
notes: |
  The undergraduate session fitted the linear model and stated the mean and variance of the estimator. Today one geometric idea, least squares as an orthogonal projection, delivers the exact distribution theory, the general F test and its power, what survives when the design loses rank, and a sharp account of what Gauss-Markov does and does not promise.
---

# Introduction

Three open questions, one geometric answer.

Note:
We start from what the undergraduate treatment left unexplained, and set out how the projection view closes each gap.

### Three questions left open {#hook book=s-what-you-already-know video=three-questions}

- Why is $\hat{\boldsymbol\beta}$ **normally** distributed?
- Why are the $t$ and $F$ statistics **exact** at every sample size, not only asymptotically?
- What happens when the columns of $X$ are **not linearly independent**?

> [!QUESTION] Isn't exactness a technicality, when $n$ is large anyway?
> Designed experiments often have a dozen units. The gardener's test has 9 residual degrees of freedom; an asymptotic argument has nothing to say there.

Note:
These are the three gaps. Each looks like a separate technical point, but one theorem about projections answers all of them. Stress the practical side: agricultural, clinical, and industrial experiments routinely run with small residual degrees of freedom, and the exact theory is what justifies their p-values.

### What you already know {#already-know book=s-what-you-already-know}

- $\hat{\boldsymbol\beta} = (X^\top X)^{-1}X^\top\mathbf y$, unbiased, with $\operatorname{Var}(\hat{\boldsymbol\beta}) = \sigma^2(X^\top X)^{-1}$
- One-way ANOVA's $F$ is the regression $F$ on group indicators
- A ratio of independent chi-squares over their degrees of freedom is $F$
- Linear maps of multivariate normal vectors are multivariate normal
- An idempotent matrix, $A^2 = A$, has eigenvalues 0 or 1

Note:
These five facts are the inputs. The first two come from the undergraduate session. The last three are linear algebra and distribution theory you already have. Today's results come from combining them through the geometry of the column space of X.

### The road ahead {#roadmap}

The session climbs in six steps:

```mermaid
flowchart LR
  A["Projection"] --> B["Cochran's theorem"]
  B --> C["General linear hypothesis"]
  C --> D["Estimability"]
  D --> E["Gauss-Markov and its cost"]
  E --> F["Where conditions bite"]
```

Note:
We recast least squares as a projection, then derive the exact distributions from Cochran's theorem. The general linear hypothesis and its power follow. Then we drop full rank and ask what can still be estimated. We prove Gauss-Markov and price the word linear, and finish with the conditions that fail most often in practice.

# Least squares as projection

The fitted values are the closest point in a subspace.

Note:
This section turns an optimisation problem into geometry. Everything later rests on the two matrices H and I minus H.

### The closest point in col(X) {#projection book=s-least-squares-as-projection video=projection}

As $\boldsymbol\beta$ ranges over $\mathbb R^p$, $X\boldsymbol\beta$ ranges over $\operatorname{col}(X)$, a $p$-dimensional subspace of $\mathbb R^n$.

```mermaid
flowchart LR
  Y["y in ℝⁿ"] --> F["Fitted Hy in col X, dimension p"]
  Y --> R["Residual (I − H)y in col X ⊥, dimension n − p"]
  F --- O["Orthogonal: H(I − H) = 0"]
  R --- O
```

- Minimising $\lVert\mathbf y - X\boldsymbol\beta\rVert^2$ = finding the nearest point of $\operatorname{col}(X)$ to $\mathbf y$

Note:
Think of the data vector as a single point in n-dimensional space. The model can only produce points in the column space of X. Least squares picks the point of that subspace nearest to y, which is the orthogonal projection. The data then split into two orthogonal pieces: the fit, living in a p-dimensional subspace, and the residual, living in its n minus p dimensional complement.

### The hat matrix {#hat-matrix book=s-least-squares-as-projection video=hat-matrix}

$$\hat{\mathbf y} = H\mathbf y, \qquad H = X(X^\top X)^{-1}X^\top$$

- **Symmetric:** $H^\top = H$, so the projection is orthogonal, not oblique
- **Idempotent:** $H^2 = H$; projecting twice changes nothing
- $I - H$ is also symmetric and idempotent, and $H(I - H) = 0$
- $\operatorname{tr}(H) = \operatorname{rank}(X) = p$

> [!QUESTION] Why do we say fitting "uses up $p$ degrees of freedom"?
> Literally: the fit lives in a $p$-dimensional subspace and the residual in the remaining $n - p$ dimensions.

Note:
Symmetry follows because X transpose X is symmetric, so its inverse is too. Idempotence follows because the middle X transpose X times its inverse collapses to the identity. Together they characterise an orthogonal projection. The trace of a projection is its rank, which turns degrees of freedom from a counting rule into a dimension.

# Exact distribution theory

Normal errors, two orthogonal pieces, independent chi-squares.

Note:
Next, add normal errors. The projection splits the data into independent pieces, and that independence is what makes t and F exact.

### β̂ is normal; RSS is chi-square {#distribution book=s-distribution-theory-cochran-s-theorem video=distribution}

With $\boldsymbol\varepsilon \sim N(\mathbf 0, \sigma^2 I)$, so $\mathbf y \sim N(X\boldsymbol\beta, \sigma^2 I)$:

$$\hat{\boldsymbol\beta} \sim N\big(\boldsymbol\beta,\ \sigma^2(X^\top X)^{-1}\big)$$

- $(I - H)X = 0$, so $\operatorname{RSS} = \mathbf y^\top(I-H)\mathbf y = \boldsymbol\varepsilon^\top(I-H)\boldsymbol\varepsilon$
- A quadratic form in normal errors through a rank $n - p$ projection:

$$\frac{\operatorname{RSS}}{\sigma^2} \sim \chi^2_{n-p}$$

Note:
Beta hat is a linear map of a normal vector, so it is normal with the mean and variance we already had. For the residual sum of squares, I minus H annihilates X beta, leaving a quadratic form in the errors alone. Because I minus H is a projection of rank n minus p, that quadratic form is a sum of n minus p independent squared standard normals, scaled by sigma squared. Cochran's theorem makes this precise.

### Cochran's theorem {#cochran book=s-distribution-theory-cochran-s-theorem video=cochran}

**Theorem.** Let $I_n = P_1 + \dots + P_m$, each $P_i$ symmetric idempotent of rank $r_i$, and $\mathbf z \sim N(\boldsymbol\mu, I_n)$. Then:

- $P_iP_j = 0$ for $i \ne j$, and $\sum_i r_i = n$
- The forms $\mathbf z^\top P_i\mathbf z$ are **independent**
- $\mathbf z^\top P_i\mathbf z \sim \chi^2_{r_i}(\lVert P_i\boldsymbol\mu\rVert^2)$, central when $P_i\boldsymbol\mu = \mathbf 0$

```mermaid
flowchart LR
  Z["z = y / σ"] --> A["zᵀHz: χ² on p df, noncentral"]
  Z --> B["zᵀ(I − H)z = RSS / σ²: χ² on n − p df, central"]
  A --> C["Independent"]
  B --> C
```

Note:
State the theorem in its general form, with a noncentral chi-square, because we need the noncentral case for power later. The orthogonality of the pieces is a conclusion, not a hypothesis. For the linear model the decomposition is the two projections H and I minus H. The residual piece is central because I minus H kills the mean.

### The proof in two moves {#cochran-proof book=d-cochran-s-theorem-proved}

**Move 1: the pieces are orthogonal.** For $\mathbf v \in \operatorname{col}(P_i)$, every $P_l$ is positive semidefinite, so

$$\lVert\mathbf v\rVert^2 \ge \mathbf v^\top P_i\mathbf v + \mathbf v^\top P_j\mathbf v = \lVert\mathbf v\rVert^2 + \lVert P_j\mathbf v\rVert^2 \ \Rightarrow\ P_j\mathbf v = \mathbf 0$$

**Move 2: rotate.** Stack orthonormal bases $Q = [Q_1, \dots, Q_m]$, an orthogonal matrix. Then $\mathbf w = Q^\top\mathbf z$ has independent coordinates, and $\mathbf z^\top P_i\mathbf z = \lVert Q_i^\top\mathbf z\rVert^2$ is a sum of squares over block $i$.

Note:
The first move shows the column spaces are mutually orthogonal: a vector in one projection's range can't have any component in another's. The second move picks an orthonormal basis adapted to the split. In that basis each quadratic form is a sum of squared coordinates over its own block, and disjoint blocks of an independent normal vector are independent. That is the whole proof.

### Why β̂ and RSS are independent {#independence book=s-distribution-theory-cochran-s-theorem video=independence}

- $H\mathbf y$ and $(I-H)\mathbf y$ are jointly normal
- Cross-covariance: $\sigma^2 H(I-H)^\top = \sigma^2 H(I - H) = 0$
- Jointly normal and uncorrelated means **independent**
- $\hat{\boldsymbol\beta} = (X^\top X)^{-1}X^\top H\mathbf y$ uses only the first; RSS $= \lVert(I-H)\mathbf y\rVert^2$ only the second

> [!QUESTION] Isn't this Cochran's theorem again?
> Not literally. $\hat{\boldsymbol\beta}$ is a vector, not a quadratic form. The same orthogonal split gives it directly.

Note:
This is the step that makes the t statistic exact. The numerator of t is a function of the fitted piece and the denominator a function of the residual piece, and those two pieces are independent. So the ratio has an exact t distribution with n minus p degrees of freedom at every sample size. The same argument gives the exact F.

# The general linear hypothesis

One F statistic for every linear constraint, and its power.

Note:
This section unifies every test in the chapter as one statistic, shows the two forms agree, and computes its power.

### Two forms of one F statistic {#general-hypothesis book=s-the-general-linear-hypothesis video=general-hypothesis}

For $H_0: C\boldsymbol\beta = \mathbf d$ with $C$ of size $q \times p$ and rank $q$, write $A = (X^\top X)^{-1}$:

$$F = \frac{(C\hat{\boldsymbol\beta} - \mathbf d)^\top(CAC^\top)^{-1}(C\hat{\boldsymbol\beta} - \mathbf d)/q}{\operatorname{RSS}/(n-p)} \sim F_{q,\,n-p}$$

- **Restricted least squares:** $\operatorname{RSS}_0 - \operatorname{RSS}_1$ equals the numerator quadratic form exactly
- So the Wald form and the compare-two-fits form are one identity
- Geometry: $\operatorname{RSS}_0 - \operatorname{RSS}_1$ is a squared projection onto a rank $q$ subspace, orthogonal to $I - H$

Note:
The Wald form measures how far C beta hat sits from d, in the metric of its own covariance. A Lagrange multiplier and the completing-the-square identity show that this numerator equals the increase in residual sum of squares from imposing the constraint. Geometrically, the constrained column space is nested inside col X, and the gap between them is a rank q projection orthogonal to the residual space, so Cochran gives an exact F once more.

### Power depends only on λ {#power book=d-the-restricted-fit-the-f-statistic-and-its-power}

Under any $\boldsymbol\beta$: $F \sim F_{q,n-p}(\lambda)$, with $\lambda = (C\boldsymbol\beta - \mathbf d)^\top(CAC^\top)^{-1}(C\boldsymbol\beta - \mathbf d)/\sigma^2$.

```mermaid
xychart-beta
  title "Power at α = 0.05: means 11, 13, 12, σ = 1.5, n per group"
  x-axis "n per group" [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
  y-axis "Power" 0 --> 1
  line [0.109, 0.279, 0.448, 0.596, 0.714, 0.804, 0.869, 0.914, 0.945, 0.965]
```

- One-way ANOVA: $\lambda = \sum_j n_j(\mu_j - \bar\mu)^2/\sigma^2 = 2n/2.25$

Note:
The F statistic is noncentral F under the alternative, and power depends on the parameters only through lambda. Take true means of 11, 13, and 12 with sigma 1.5. With the gardener's four plants per group, lambda is 3.56 and power is only 0.28. It needs twelve plants per group to pass 0.8. This is the calculation to run before an experiment, not after.

### The F test is the likelihood ratio test {#lrt book=d-the-restricted-fit-the-f-statistic-and-its-power}

Profiling out $\sigma^2$ under normal errors:

$$-2\log\Lambda = n\log\frac{\operatorname{RSS}_0}{\operatorname{RSS}_1} = n\log\Big(1 + \frac{q}{n-p}F\Big)$$

- Strictly increasing in $F$: same test, exact calibration instead of $\chi^2_q$
- As $n \to \infty$, Wilks's $\chi^2_q$ limit is recovered

> [!QUESTION] Is the F test uniformly most powerful?
> No UMP test exists here. It is UMP among tests invariant under translations within the null, rotations, and rescaling.

Note:
This ties the chapter to optimal tests. The F test and the likelihood ratio test reject on the same samples, but the F calibration is exact where Wilks is asymptotic. On optimality, be precise: no uniformly most powerful test exists. For q equal to 1 against two-sided alternatives, the t test is uniformly most powerful unbiased. In general the F test is optimal within the natural invariant class, which is why its power depends only on lambda.

### Scheffé: every contrast at once {#scheffe book=d-the-restricted-fit-the-f-statistic-and-its-power}

Cauchy-Schwarz in the $A$ inner product: the largest squared $t$ statistic over all $\mathbf c$ is $p$ times an $F_{p,n-p}$ variable. So, simultaneously for every $\mathbf c$,

$$\mathbf c^\top\boldsymbol\beta \in \mathbf c^\top\hat{\boldsymbol\beta} \pm \sqrt{p\,F_{p,n-p,\alpha}}\;\hat\sigma\sqrt{\mathbf c^\top A\mathbf c} \quad \text{with probability } 1 - \alpha$$

> [!QUESTION] Can I pick the contrast after looking at the data?
> Yes, with Scheffé intervals. They cover every contrast at once, so the price of snooping is already paid in their extra width.

Note:
This is the exact answer to the multiple-testing chapter for linear contrasts. The F ellipsoid contains every one-dimensional interval at once, so the family-wise error is controlled exactly, not through Bonferroni. Restrict c to the row space of a q by p matrix C and p becomes q. The F test rejects exactly when some interval in that family excludes its hypothesised value.

# Rank deficiency and estimability

When the normal equations have infinitely many solutions.

Note:
Drop full column rank. The fitted values survive; individual coefficients may not.

### Generalised inverses {#rank-deficient book=s-rank-deficiency-generalised-inverses-and-estimability video=estimability}

$\operatorname{rank}(X) = r < p$: $X^\top X$ is singular. A **generalised inverse** $G$ satisfies $X^\top XGX^\top X = X^\top X$.

- $\hat{\boldsymbol\beta} = GX^\top\mathbf y$ solves the normal equations, but depends on $G$
- $\hat{\mathbf y} = H\mathbf y$ does **not**: $H$ is still the projection onto $\operatorname{col}(X)$
- Classic case: intercept plus all $k$ group indicators, rank $k$, with $k+1$ columns

> [!QUESTION] Why parameterise ANOVA this way at all?
> It treats the groups symmetrically, as classical design texts do. The price: only some quantities are estimable.

Note:
Rank deficiency is common in designed experiments, where the over-parameterised form is natural. Different generalised inverses give different coefficient vectors, but they all give the same fitted values, because the projection onto the column space is unique. The question is which functions of beta are pinned down, which the next slide answers.

### Estimability {#estimability book=d-estimability-proved-and-computed}

**Theorem.** These are equivalent:

1. $\mathbf c^\top\boldsymbol\beta$ has a linear unbiased estimator
2. $\mathbf c \in \operatorname{row}(X)$
3. $\mathbf c^\top\hat{\boldsymbol\beta}$ is the same for every solution of the normal equations

Then $\mathbf c^\top\hat{\boldsymbol\beta}$ is the BLUE of $\mathbf c^\top\boldsymbol\beta$.

Note:
One and two are equivalent because the expectation of a times y is a transpose X beta, which equals c transpose beta for every beta exactly when c equals X transpose a. Solutions of the normal equations differ by elements of the null space of X, so three says c is orthogonal to that null space, which is the row space again. The BLUE claim follows by writing the estimator as a transpose H y.

### Computed on the gardener's data {#ginverse-table book=d-estimability-proved-and-computed}

$\boldsymbol\beta = (\beta_0, \alpha_A, \alpha_B, \alpha_C)$, $X$ is $12 \times 4$ of rank 3:

| Generalised inverse | $\beta_0$ | $\alpha_A$ | $\alpha_B$ | $\alpha_C$ | $\alpha_B - \alpha_A$ | $\beta_0 + \alpha_A$ |
|---|---|---|---|---|---|---|
| Moore-Penrose | 9.0 | 2.5 | 6.0 | 0.5 | 3.5 | 11.5 |
| Drop $\beta_0$ | 0 | 11.5 | 15.0 | 9.5 | 3.5 | 11.5 |
| Drop $\alpha_A$ | 11.5 | 0 | 3.5 | $-2.0$ | 3.5 | 11.5 |

> [!KEY]
> Individual effects move; group means and contrasts don't.

Note:
Three valid generalised inverses, three different coefficient vectors. The Moore-Penrose solution is the one of minimum norm. The last row is the baseline coding from the undergraduate session, recovered as one choice among many. The last two columns, a contrast and a group mean, never move, exactly as the theorem says. Software that reports individual alphas is reporting a convention, not a finding.

# Gauss-Markov and its cost

A real optimality result, restricted to a class.

Note:
We handle non-spherical errors with GLS, prove Gauss-Markov, then look at what the word linear costs.

### Generalised least squares {#gls book=s-generalised-least-squares video=gls}

If $\operatorname{Var}(\boldsymbol\varepsilon) = \sigma^2 V$, $V$ known and positive definite, transform by $V^{-1/2}$ and apply OLS:

$$\hat{\boldsymbol\beta}_{\text{GLS}} = (X^\top V^{-1}X)^{-1}X^\top V^{-1}\mathbf y$$

- **Aitken:** GLS is BLUE; OLS stays unbiased but is not
- OLS equals GLS for every $\mathbf y$ iff $\operatorname{col}(VX) = \operatorname{col}(X)$ (Kruskal)

> [!QUESTION] When can I keep OLS with correlated errors?
> Equicorrelated errors with an intercept satisfy Kruskal's condition. Unequal variances usually don't.

Note:
Whitening the errors turns the problem back into ordinary least squares, so Aitken's theorem is Gauss-Markov applied to the transformed model. Kruskal's condition is the sharp version of when you lose nothing by ignoring V. With two observations and V equal to diagonal 1 and 4, GLS weights them four fifths and one fifth while OLS weights them equally, so the two estimators differ.

### Gauss-Markov, proved {#gauss-markov book=s-gauss-markov-proved-and-its-cost video=gauss-markov}

Let $\tilde{\boldsymbol\beta} = A\mathbf y$ be linear and unbiased, so $AX = I$. Write $A = (X^\top X)^{-1}X^\top + D$; then $DX = 0$ and

$$\operatorname{Var}(\tilde{\boldsymbol\beta}) = \sigma^2(X^\top X)^{-1} + \sigma^2 DD^\top$$

- $DD^\top$ is positive semidefinite, so OLS has the smaller variance in the matrix order
- No assumption on the **shape** of the error distribution entered

Note:
Unbiasedness for every beta forces A times X to be the identity. Decompose A as the least-squares matrix plus a perturbation D, and the constraint forces D X to be zero. Expand the variance, and the cross terms vanish because D X is zero. What remains is the OLS variance plus a positive semidefinite term. Stress what was not used: normality, or any shape assumption beyond the first two moments.

### What "linear" costs {#cost-of-linear book=d-what-gauss-markov-does-not-claim video=cost-of-linear}

| Claim | Status |
|---|---|
| Best among **all unbiased**, normal errors | True: Lehmann-Scheffé |
| Best among all estimators, Laplace errors | False: LAD has half the asymptotic variance |
| Admissible under squared error, $p \ge 3$ | False: James-Stein dominates |
| Unbiased over all error laws forces linearity | True: Portnoy 2022 |

> [!QUESTION] Is the median then always better for heavy tails?
> No. Variance ratio of mean to median is $4f(0)^2\sigma^2$: 2 for Laplace, $2/\pi \approx 0.64$ for normal.

Note:
Four readings of Gauss-Markov, two true and two false. Under normality, completeness and Lehmann-Scheffé extend the optimality to all unbiased estimators. Under Laplace errors, least absolute deviations halves the asymptotic variance. James-Stein shrinkage beats OLS in total mean squared error for three or more coefficients, by giving up unbiasedness. And the 2022 debate settled that asking for unbiasedness over a large family of error laws already forces linearity.

# Where the conditions bite

Non-normality, unequal variances, collinearity, and random design.

Note:
The exact theory rests on conditions that real data often violate. This section says what survives each failure.

### Non-normal errors and unequal variances {#conditions-errors book=s-where-the-conditions-bite video=conditions}

- **Non-normal:** $\hat{\boldsymbol\beta}$ keeps its mean and variance; $t$ and $F$ become approximate, via a CLT on $\hat{\boldsymbol\beta}$, not Cochran
- **Heteroskedastic:** OLS unbiased and consistent, but $\sigma^2(X^\top X)^{-1}$ is wrong
- Repair: the sandwich, the sampling variance of OLS as an estimate of the best linear predictor

$$\sqrt n(\hat{\boldsymbol\beta} - \boldsymbol\beta) \xrightarrow{d} N\big(\mathbf 0,\ Q^{-1}\Omega Q^{-1}\big), \quad Q = \mathbb{E}[\mathbf x\mathbf x^\top],\ \Omega = \mathbb{E}[\varepsilon^2\mathbf x\mathbf x^\top]$$

Note:
Without normality, the estimator's first two moments are unchanged, and the tests are approximately right for large n through the central limit theorem rather than through Cochran. With unequal variances, the variance formula itself is wrong, so naive standard errors fail. The sandwich is not a patch: it is the actual sampling variance of OLS when the linear model is only an approximation, and it reduces to sigma squared Q inverse when Omega equals sigma squared Q.

### Collinearity and random design {#conditions-design book=d-random-design-and-when-the-variance-is-finite}

- **Near collinearity:** coefficients estimable but $(X^\top X)^{-1}$ has large diagonal; $\hat{\mathbf y} = H\mathbf y$ stays stable
- **Random $X$:** unbiasedness needs $\mathbb{E}[\boldsymbol\varepsilon \mid X] = \mathbf 0$; then $\operatorname{Var}(\hat{\boldsymbol\beta}) = \sigma^2\mathbb{E}[(X^\top X)^{-1}]$
- Gaussian rows: $\mathbb{E}[(X^\top X)^{-1}] = \Sigma^{-1}/(n - p - 1)$ for $n > p + 1$, infinite at $n = p + 1$

> [!QUESTION] What breaks no matter how much data I collect?
> Feedback from $Y$ to a predictor, or measurement error in one. Both make $X$ depend on $\boldsymbol\varepsilon$ and bias $\hat{\boldsymbol\beta}$ for every $n$.

Note:
Collinearity hurts individual coefficients, not fitted values. With a random design, everything we did holds conditionally on X, and extending it needs X independent of the errors. The inverse-Wishart identity shows conditional and unconditional statements can differ sharply: with p equal to 3 and n equal to 10, simulation gives diagonals of about one sixth, and at n equal to p plus 1 the variance is infinite.

# Summary

The projection view in five lines.

Note:
We close with what to keep, the formulas, and where the theory goes next.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- Least squares is the orthogonal projection $H$ onto $\operatorname{col}(X)$
- Normal errors: $\hat{\boldsymbol\beta}$ normal, $\operatorname{RSS}/\sigma^2 \sim \chi^2_{n-p}$, and the two independent
- So $t$ and $F$ are **exact**; power depends only on $\lambda$
- Without full rank, only **estimable** $\mathbf c^\top\boldsymbol\beta$, with $\mathbf c \in \operatorname{row}(X)$, are pinned down
- Gauss-Markov is optimality within linear unbiased estimators, and the restriction has a cost

Note:
These five lines are the session. The projection is the single idea, and Cochran's theorem turns it into exact distributions. Estimability tells you which numbers to report from a rank-deficient model. And Gauss-Markov is a real theorem whose class restriction matters once errors are heavy-tailed or you accept bias.

### Formulas and when to use them {#formulas-summary book=s-the-general-linear-hypothesis}

$$H = X(X^\top X)^{-1}X^\top, \qquad F = \frac{(\operatorname{RSS}_0 - \operatorname{RSS}_1)/q}{\operatorname{RSS}_1/(n-p)} \sim F_{q,n-p}(\lambda)$$

| Situation | Tool |
|---|---|
| Spherical errors, full rank | OLS with exact $t$ and $F$ |
| Known error covariance $V$ | GLS |
| Unknown unequal variances | OLS with sandwich standard errors |
| Rank-deficient design | Report estimable functions only |
| Contrasts chosen after the fact | Scheffé intervals |

Note:
The hat matrix and the general F statistic carry almost everything. The table is the decision guide. Plain OLS when the assumptions hold; GLS when you know the covariance; sandwich standard errors when you don't; estimable functions when the design is rank deficient; Scheffé when the contrast was picked after seeing the data.

### What comes next {#whats-next book=s-stepping-up}

- **Research session:** $p$ comparable to $n$, where OLS can interpolate and the classical variance formula stops describing anything useful
- **Next chapter:** the linear model wants a continuous, roughly normal response
- Counts and yes-or-no answers are neither: **generalised linear models**
- Their fitting step is weighted least squares, so the projection view carries over

Note:
Two threads continue. The research session asks what remains of this theory when the number of inputs grows with n, which is where machine-learning models live. The next chapter keeps the linear predictor but changes the response distribution, for counts and binary outcomes. Each iteration of its fitting algorithm is a weighted projection, so today's geometry is the engine underneath.
