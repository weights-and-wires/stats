---
tier: postgrad
minutes: 26
sources:
  - "Casella & Berger §11.3, ch. 12"
  - "Marden ch. 12"
questions:
  - q: "Explain why $H = X(X^\\top X)^{-1}X^\\top$ is idempotent and symmetric, and say what each property buys you."
    a: "Symmetry follows from $H^\\top = (X(X^\\top X)^{-1}X^\\top)^\\top = X((X^\\top X)^{-1})^\\top X^\\top = X(X^\\top X)^{-1}X^\\top = H$, using that $X^\\top X$ is symmetric so its inverse is too. Idempotence follows from $H^2 = X(X^\\top X)^{-1}X^\\top X (X^\\top X)^{-1}X^\\top = X(X^\\top X)^{-1}X^\\top = H$, because the middle $X^\\top X (X^\\top X)^{-1}$ collapses to the identity. Symmetry means $H$ represents an orthogonal projection rather than an oblique one, and idempotence means projecting a point already in the target subspace leaves it unchanged, which is exactly the geometric content of 'fitted values are the closest point in col(X) to y'."
  - q: "State Cochran's theorem well enough to explain why $\\hat{\\boldsymbol\\beta}$ and RSS are independent."
    a: "Cochran's theorem says that if $\\mathbf z$ is a standard multivariate normal vector in $\\mathbb R^n$ and $I = P_1 + \\dots + P_m$ is a sum of symmetric idempotent matrices with $P_iP_j = 0$ for $i \\neq j$, then $\\mathbf z^\\top P_i \\mathbf z$ are independent chi-square variables with degrees of freedom $\\operatorname{rank}(P_i)$. Here $I = H + (I-H)$, with $H$ and $I-H$ symmetric, idempotent, and satisfying $H(I-H) = 0$. Applied to the standardised error vector $\\boldsymbol\\varepsilon/\\sigma$, the theorem gives $\\operatorname{RSS}/\\sigma^2 \\sim \\chi^2_{n-p}$. The independence of $\\hat{\\boldsymbol\\beta}$ and RSS comes from the same orthogonal split: $H\\mathbf y$ and $(I-H)\\mathbf y$ are jointly normal with cross-covariance $\\sigma^2H(I-H) = 0$, so they are independent, and $\\hat{\\boldsymbol\\beta} = (X^\\top X)^{-1}X^\\top H\\mathbf y$ is a function of the first while RSS $= \\lVert(I-H)\\mathbf y\\rVert^2$ is a function of the second. That independence is what lets you plug an independent estimate of $\\sigma^2$ into the denominator of a $t$ or $F$ statistic and get an exact distribution."
  - q: "In an ANOVA parameterised with an intercept and one indicator per group (no baseline dropped), why is an individual group effect not estimable while the difference between two group effects is?"
    a: "With an intercept column of 1s and $k$ group-indicator columns that sum to that same column of 1s, $X$ has $k+1$ columns but rank $k$, so the normal equations have infinitely many solutions for $(\\beta_0, \\alpha_1, \\dots, \\alpha_k)$. A linear combination $c^\\top\\boldsymbol\\beta$ is estimable only when $c$ lies in the row space of $X$, and the row space cannot separate $\\beta_0$ from any single $\\alpha_i$, since only the sums $\\beta_0 + \\alpha_i$ correspond to actual fitted group means. A difference $\\alpha_i - \\alpha_j$ equals $(\\beta_0+\\alpha_i)-(\\beta_0+\\alpha_j)$, a difference of two estimable group means, so it is estimable and takes the same value under every generalised inverse, even though $\\alpha_i$ alone does not."
  - q: "Why does Gauss-Markov not settle whether OLS is a good estimator when the errors are heavy-tailed?"
    a: "Gauss-Markov guarantees minimum variance only within the class of linear unbiased estimators, under no assumption on the shape of the error distribution beyond a finite variance. When the errors are heavy-tailed, the maximum likelihood estimator for that specific distribution, such as least absolute deviations under Laplace errors, is typically nonlinear in $\\mathbf y$ and can have substantially smaller variance than OLS, especially in the presence of occasional large errors that OLS's squared loss penalises heavily. Gauss-Markov's optimality claim and the question 'which estimator is best here' are different questions once you leave the class of linear unbiased estimators."
---

The undergraduate tier fit $\mathbf y = X\boldsymbol\beta + \boldsymbol\varepsilon$
by minimising a sum of squares and stated what the resulting estimator's mean
and variance are. It did not say why $\hat{\boldsymbol\beta}$ has a normal
distribution, why the $t$ and $F$ statistics built from it have exact
finite-sample distributions rather than approximate ones, or what happens when
$X$'s columns are not linearly independent. This tier answers all three from
one geometric idea: least squares is a projection.

## What you already know

- $\hat{\boldsymbol\beta} = (X^\top X)^{-1}X^\top\mathbf y$ minimises
  $\operatorname{RSS}(\boldsymbol\beta)$, and under
  $\mathbb E[\boldsymbol\varepsilon]=\mathbf 0$,
  $\operatorname{Var}(\boldsymbol\varepsilon) = \sigma^2 I$, it is unbiased
  with $\operatorname{Var}(\hat{\boldsymbol\beta}) = \sigma^2(X^\top X)^{-1}$.
- A one-way ANOVA's F statistic is the F statistic of a regression on
  group-indicator variables, testing whether the indicator coefficients are
  jointly zero.
- A chi-square variable with $k$ degrees of freedom is a sum of $k$
  independent squared standard normals, and a ratio of two independent
  chi-squares, each divided by its own degrees of freedom, is F-distributed.
- A linear transformation of a multivariate normal vector is multivariate
  normal, with mean and covariance given by the usual linear-transformation
  rules.
- A square matrix $A$ is idempotent when $A^2 = A$, and an idempotent
  matrix's eigenvalues are all 0 or 1.

## Least squares as projection

Let $\operatorname{col}(X) \subseteq \mathbb R^n$ be the column space of $X$,
a subspace of dimension $p$ when $X$ has full column rank. Minimising
$\|\mathbf y - X\boldsymbol\beta\|^2$ over $\boldsymbol\beta$ is the same
problem as finding the point of $\operatorname{col}(X)$ closest to
$\mathbf y$ in Euclidean distance, since $X\boldsymbol\beta$ ranges over
exactly that subspace as $\boldsymbol\beta$ ranges over $\mathbb R^p$.

The fitted values are $\hat{\mathbf y} = X\hat{\boldsymbol\beta} = H\mathbf y$,
where $H = X(X^\top X)^{-1}X^\top$ is the **hat matrix**. $H$ is symmetric and
idempotent, $H^2 = H$, which is exactly what it means for $H$ to be an
orthogonal projection onto $\operatorname{col}(X)$: applying it twice does
nothing new, and it is self-adjoint with respect to the standard inner
product. The residual vector $\mathbf e = \mathbf y - \hat{\mathbf y} = (I-H)\mathbf y$
is the projection onto the orthogonal complement of $\operatorname{col}(X)$,
$I - H$ is also symmetric and idempotent, and $H(I - H) = 0$, so the fitted
values and the residuals are orthogonal to each other. The trace of $H$
equals $\operatorname{rank}(X) = p$, which is where "$p$ degrees of freedom
used up in fitting" comes from as a literal count of dimensions.

## Distribution theory: Cochran's theorem

Add normal errors, $\boldsymbol\varepsilon \sim N(\mathbf 0, \sigma^2 I)$, so
$\mathbf y \sim N(X\boldsymbol\beta, \sigma^2 I)$. Since
$\hat{\boldsymbol\beta}$ is a linear function of $\mathbf y$, it is normal:

$$\hat{\boldsymbol\beta} \sim N\big(\boldsymbol\beta,\ \sigma^2(X^\top X)^{-1}\big)$$

For the residual sum of squares, use $(I-H)X = 0$ to write
$\operatorname{RSS} = \mathbf y^\top(I-H)\mathbf y = \boldsymbol\varepsilon^\top(I-H)\boldsymbol\varepsilon$,
a quadratic form in a standard-normal-scaled vector built from the idempotent
matrix $I - H$ of rank $n - p$. A standard result on quadratic forms in
normal vectors gives

$$\frac{\operatorname{RSS}}{\sigma^2} \sim \chi^2_{n-p}$$

**Cochran's theorem** supplies the chi-square laws for the quadratic forms
built from $H$ and $I-H$. The theorem states: if $\mathbf z$ is standard
multivariate normal and $I = P_1 + \dots + P_m$ decomposes the identity into
symmetric idempotent matrices with $P_i P_j = 0$ for $i \ne j$, then the
quadratic forms $\mathbf z^\top P_i \mathbf z$ are mutually independent
chi-square variables with degrees of freedom $\operatorname{rank}(P_i)$. The
one step that carries the proof is that complementary symmetric idempotent
matrices are simultaneously diagonalisable, so in a suitable orthonormal
basis each $\mathbf z^\top P_i \mathbf z$ is a sum of squares of standard
normals over a disjoint block of coordinates, and independent blocks of an
independent vector are independent. Applying this with $P_1 = H$ and
$P_2 = I - H$ yields $\operatorname{RSS}/\sigma^2 \sim \chi^2_{n-p}$. The
independence of $\hat{\boldsymbol\beta}$ and $\operatorname{RSS}$ comes from
the same orthogonal split of the data: $H\mathbf y$ and $(I-H)\mathbf y$ are
jointly normal with cross-covariance $\sigma^2 H(I-H) = 0$, so they are
independent, and $\hat{\boldsymbol\beta}$ is a function of the first while
$\operatorname{RSS}$ is a function of the second. That independence is what
makes the $t$ and $F$ statistics below exact at every sample size, not only
in the limit. See Casella and Berger for the full proof.

## The general linear hypothesis

The general linear hypothesis $H_0: C\boldsymbol\beta = \mathbf d$, for a
$q \times p$ matrix $C$ of full row rank, subsumes testing a single
coefficient, testing a block of coefficients, and testing whether a set of
ANOVA group effects are all equal. Under $H_0$,

$$F = \frac{(C\hat{\boldsymbol\beta} - \mathbf d)^\top \big[C(X^\top X)^{-1}C^\top\big]^{-1}(C\hat{\boldsymbol\beta} - \mathbf d)/q}{\operatorname{RSS}/(n-p)} \sim F_{q,\,n-p}$$

which agrees with the undergraduate tier's compare-two-fitted-models formula
because both count the same quantity two ways. Geometrically, the constrained
model's column space is a $(p - q)$-dimensional subspace nested inside
$\operatorname{col}(X)$, and
$\operatorname{RSS}_{\text{reduced}} - \operatorname{RSS}_{\text{full}}$ is the
squared length of the projection of $\mathbf y$ onto the $q$-dimensional
subspace separating the two column spaces. That projection is symmetric,
idempotent, of rank $q$, and orthogonal to $I - H$, so Cochran's theorem again
delivers an exact, independent numerator and denominator.

## Rank deficiency, generalised inverses, and estimability

When $\operatorname{rank}(X) = r < p$, $X^\top X$ is singular and the normal
equations $X^\top X\boldsymbol\beta = X^\top\mathbf y$ have infinitely many
solutions. A **generalised inverse** $(X^\top X)^-$, satisfying
$X^\top X (X^\top X)^- X^\top X = X^\top X$, produces one such solution,
$\hat{\boldsymbol\beta} = (X^\top X)^- X^\top \mathbf y$, but different choices
of generalised inverse give different $\hat{\boldsymbol\beta}$. What does not
change is the fitted vector $\hat{\mathbf y} = X\hat{\boldsymbol\beta}$: $H$
still projects onto $\operatorname{col}(X)$ regardless of which generalised
inverse builds it.

A linear combination $c^\top\boldsymbol\beta$ is **estimable** when $c$ lies
in the row space of $X$, equivalently when $c^\top\hat{\boldsymbol\beta}$
takes the same value under every choice of generalised inverse. The classic
example is a one-way ANOVA parameterised with an intercept and one indicator
per group rather than $k-1$ indicators against a baseline: the $k$ indicator
columns sum to the intercept column, so $X$ has $k+1$ columns but rank $k$.
The individual group effects are not estimable on their own, only the
combinations $\beta_0 + \alpha_j$, the actual group means, and their pairwise
differences $\alpha_i - \alpha_j$.

## Generalised least squares

When $\operatorname{Var}(\boldsymbol\varepsilon) = \sigma^2 V$ for a known
positive-definite $V \ne I$, ordinary least squares stays unbiased but is no
longer minimum variance. Transforming the model by $V^{-1/2}$ gives errors
with covariance $\sigma^2 I$ again, and applying ordinary least squares to the
transformed model gives the **generalised least squares** estimator

$$\hat{\boldsymbol\beta}_{\text{GLS}} = (X^\top V^{-1} X)^{-1}X^\top V^{-1}\mathbf y$$

The Aitken theorem extends Gauss-Markov to this setting: $\hat{\boldsymbol\beta}_{\text{GLS}}$
is the best linear unbiased estimator when $V$ is known, and it reduces to
ordinary least squares exactly when $V = I$.

## Gauss-Markov proved, and its cost

**Theorem.** Under $\mathbb E[\boldsymbol\varepsilon] = \mathbf 0$ and
$\operatorname{Var}(\boldsymbol\varepsilon) = \sigma^2 I$, for any estimable
$c^\top\boldsymbol\beta$, the ordinary least squares estimator
$c^\top\hat{\boldsymbol\beta}$ has the smallest variance among all linear
unbiased estimators of $c^\top\boldsymbol\beta$.

Let $\tilde{\boldsymbol\beta} = A\mathbf y$ be any other linear unbiased
estimator of $\boldsymbol\beta$, so unbiasedness forces $AX = I$. Write
$A = (X^\top X)^{-1}X^\top + D$ for some matrix $D$; the constraint $AX = I$
then forces $DX = 0$. The variance of $\tilde{\boldsymbol\beta}$ works out to

$$\operatorname{Var}(\tilde{\boldsymbol\beta}) = \sigma^2(X^\top X)^{-1} + \sigma^2 DD^\top$$

and $DD^\top$ is positive semidefinite, so
$\operatorname{Var}(\tilde{\boldsymbol\beta}) - \operatorname{Var}(\hat{\boldsymbol\beta})$
is positive semidefinite for every choice of $D$. That is the theorem, and no
assumption about the shape of the error distribution entered anywhere.

The cost is in the word "linear". Under normal errors, ordinary least squares
coincides with the maximum likelihood estimator and is efficient among all
unbiased estimators, not merely linear ones. Under heavy-tailed errors, the
maximum likelihood estimator for the true error distribution is typically
nonlinear in $\mathbf y$ and can have substantially smaller variance,
precisely because it down-weights the large residuals that squared-error loss
penalises most heavily. Gauss-Markov is a genuine optimality result restricted
to a class of estimators, and the restriction is not free.

## Where the conditions bite

**Non-normal errors.** The $t$ and $F$ distributions above are exact under
normality. Without it, $\hat{\boldsymbol\beta}$ stays unbiased with the same
variance formula, but the finite-sample $t$ and $F$ distributions are only
approximately correct, with the approximation improving as $n$ grows through a
central limit argument on $\hat{\boldsymbol\beta}$ rather than through
Cochran's theorem.

**Heteroskedasticity.** When $\operatorname{Var}(\varepsilon_i)$ varies across
observations, ordinary least squares stays unbiased and consistent but is no
longer minimum variance, and $\sigma^2(X^\top X)^{-1}$ is the wrong variance
formula, so naive standard errors and the $t$ and $F$ tests built from them
are invalid. Heteroskedasticity-consistent (sandwich) standard errors replace
the wrong formula with one that remains valid without knowing the exact
pattern of variances, the same repair a misspecified likelihood needs
elsewhere in this book.

**Near collinearity.** Exact linear dependence among columns of $X$ makes
individual coefficients non-estimable. Near dependence, short of exact
singularity, leaves every coefficient estimable but inflates
$(X^\top X)^{-1}$'s diagonal entries, so individual coefficient estimates
become unstable and their standard errors large, even while the fitted values
$\hat{\mathbf y} = H\mathbf y$ stay well behaved.

**$X$ treated as fixed.** The entire theory conditions on $X$ as known
constants. When $X$ is random, as in most observational data, the results
above hold conditionally on the observed $X$, and extending them
unconditionally needs $X$ independent of $\boldsymbol\varepsilon$. Feedback
from $Y$ back to a predictor, or measurement error in a predictor, breaks that
independence and biases $\hat{\boldsymbol\beta}$ even as $n \to \infty$, a
failure no amount of data corrects.

## Stepping up

This tier assumed $p$ is fixed and small next to $n$, and treated
heteroskedasticity as a known repair rather than an open design question. The
research tier asks what remains of this theory when $p$ grows to be
comparable to $n$, where the ordinary least squares estimator can interpolate
the data exactly and the classical variance formula stops describing anything
useful. It follows the linear model into machine learning, where the same
projection geometry explains generalisation in overparameterised models, and
where a network's last layer, and the probes researchers attach to its
hidden layers, are literally the regression this chapter built.
