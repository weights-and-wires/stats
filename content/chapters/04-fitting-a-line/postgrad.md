---
tier: postgrad
minutes: 20
sources:
  - "Casella & Berger §11.3"
  - "Marden §12.1"
questions:
  - q: "Show that the residual vector is orthogonal to every column of the design matrix, and explain why that fact alone gives SST = SSR + SSE."
    a: "The normal equations $X^\\top X \\hat\\beta = X^\\top y$ rearrange to $X^\\top (y - X\\hat\\beta) = X^\\top e = 0$, so $e$ is orthogonal to every column of $X$ and hence to the whole column space, including $\\hat y = X\\hat\\beta$ and, since the intercept column is in that space, the vector $\\bar y \\mathbf{1}$. Decompose $y - \\bar y\\mathbf{1} = (\\hat y - \\bar y\\mathbf{1}) + e$. Because $e$ is orthogonal to $\\hat y - \\bar y \\mathbf{1}$, the Pythagorean theorem in $\\mathbb{R}^n$ gives $\\lVert y - \\bar y\\mathbf{1}\\rVert^2 = \\lVert \\hat y - \\bar y\\mathbf{1}\\rVert^2 + \\lVert e \\rVert^2$, which is SST = SSR + SSE."
  - q: "State the Gauss-Markov theorem precisely, including every condition it needs."
    a: "Under the linear model $Y = X\\beta + \\varepsilon$ with $\\mathbb{E}[\\varepsilon] = 0$, $\\operatorname{Cov}(\\varepsilon) = \\sigma^2 I$, and $X$ of full column rank, the ordinary least squares estimator $\\hat\\beta = (X^\\top X)^{-1}X^\\top y$ has the smallest variance, in the positive semidefinite ordering, among all estimators that are linear in $y$ and unbiased for $\\beta$. The theorem needs no assumption that $\\varepsilon$ is normal, only that its mean is zero and its covariance is a constant multiple of the identity."
  - q: "Explain why $\\mathbb{E}[Y \\mid X = x]$ can differ from the least squares line, and when the two coincide."
    a: "$\\mathbb{E}[Y \\mid X = x]$ is whatever function of $x$ minimises $\\mathbb{E}[(Y - g(X))^2]$ over every measurable function $g$, with no restriction to lines. The least squares fit minimises the same squared error but only over linear functions $g(x) = a + bx$, so it equals $\\mathbb{E}[Y \\mid X = x]$ only when that conditional expectation happens to be linear in $x$, which holds exactly, for instance, when $(X, Y)$ is bivariate normal. When the true regression function curves, the fitted line is still the best linear approximation to it, but it is no longer the best predictor available."
  - q: "Derive the attenuation factor when the predictor is observed with error, and say what it implies about measurement error in general."
    a: "Suppose the true model is $Y = \\beta_0 + \\beta_1 X + \\varepsilon$ but you observe $W = X + U$ with $U$ independent of $X$ and $\\varepsilon$, mean zero, variance $\\sigma_u^2$. Regressing $Y$ on $W$ gives a probability limit $\\beta_1 \\cdot \\sigma_X^2/(\\sigma_X^2 + \\sigma_u^2)$, strictly smaller in magnitude than $\\beta_1$ whenever $\\sigma_u^2 > 0$. The implication is general: measurement error in a predictor does not add noise around the right answer, it biases the estimate towards zero, and no amount of additional data shrinks that bias, because it comes from a probability limit, not from sampling variability."
---

The undergraduate tier derived $\hat\beta_0$ and $\hat\beta_1$ with two
partial derivatives and proved their properties one scalar sum at a time.
That machinery re-derives from nothing every time the model changes shape —
add a second predictor and every sum needs redoing. It also cannot state, in
one line, what the best possible unbiased estimator is, or say precisely
what $y_i - \bar y = (\hat y_i - \bar y) + e_i$ actually is as a mathematical
object. This tier replaces the scalar derivation with a geometric one that
answers both questions at once and extends without modification to any
number of predictors.

## What you already know

- $\hat\beta_1 = S_{xy}/S_{xx}$ is unbiased for $\beta_1$, with
  $\operatorname{Var}(\hat\beta_1) = \sigma^2/S_{xx}$, under independent,
  mean-zero, constant-variance errors.
- $\text{SST} = \text{SSR} + \text{SSE}$ and $R^2 = \text{SSR}/\text{SST}$.
- $\hat\sigma^2 = \text{RSS}/(n-2)$ is unbiased for $\sigma^2$.
- The predicted $z$-score is $r$ times the observed $z$-score, so fitted
  values sit closer to their own mean than the $x$ that produced them,
  whenever $|r| < 1$.
- An inner product $\langle u, v\rangle = \sum_i u_i v_i$ on $\mathbb{R}^n$
  makes orthogonality and projection meaningful for vectors of data.

## Least squares as projection

Write the model in matrix form. Stack the observations into $y \in \mathbb{R}^n$,
and let $X$ be the $n \times 2$ **design matrix** whose first column is all
ones and whose second column holds $x_1,\dots,x_n$, so that
$X\beta = \beta_0 \mathbf{1} + \beta_1 x$ for $\beta = (\beta_0, \beta_1)^\top$.
The model is $Y = X\beta + \varepsilon$ with $\mathbb{E}[\varepsilon] = 0$
and $\operatorname{Cov}(\varepsilon) = \sigma^2 I_n$.

Least squares minimises $\lVert y - X\beta \rVert^2$ over $\beta \in \mathbb{R}^2$.
Setting the gradient to zero,
$\nabla_\beta \lVert y - X\beta \rVert^2 = -2X^\top(y - X\beta) = 0$, gives
the **normal equations** $X^\top X \beta = X^\top y$ in matrix form — the
same two scalar equations the undergraduate tier derived, written as one
vector equation. When $X$ has full column rank, $X^\top X$ is invertible and

$$\hat\beta = (X^\top X)^{-1} X^\top y$$

Geometrically, $\hat y = X\hat\beta$ is the point in the column space of $X$
closest to $y$ in Euclidean distance: least squares is orthogonal
projection of $y$ onto $\operatorname{col}(X)$, and nothing about that
statement depends on $X$ having two columns rather than fifty.

## The hat matrix and the geometry of residuals

Define $H = X(X^\top X)^{-1}X^\top$, so $\hat y = Hy$. The matrix $H$ is
symmetric and idempotent ($H^2 = H$), the algebraic signature of an
orthogonal projection, and it projects onto $\operatorname{col}(X)$.
The residual vector is $e = y - \hat y = (I - H)y$, and $I - H$ projects onto
the orthogonal complement of $\operatorname{col}(X)$.

The normal equations $X^\top(y - X\hat\beta) = X^\top e = 0$ say precisely
that $e$ is orthogonal to every column of $X$, hence to all of
$\operatorname{col}(X)$, hence to $\hat y$ itself. This single orthogonality
fact is the proof of the variance decomposition the undergraduate tier
established by expanding squares: since $\mathbf{1} \in \operatorname{col}(X)$
and $e \perp \operatorname{col}(X)$, the vectors $\hat y - \bar y\mathbf{1}$
and $e$ are orthogonal, and the Pythagorean theorem in $\mathbb{R}^n$ gives

$$\lVert y - \bar y \mathbf{1} \rVert^2 = \lVert \hat y - \bar y \mathbf{1} \rVert^2 + \lVert e \rVert^2$$

which is $\text{SST} = \text{SSR} + \text{SSE}$, exact for any $n$ and any
number of predictors, with no algebra beyond one orthogonality fact.

**Gauss-Markov.** Under $\mathbb{E}[\varepsilon] = 0$ and
$\operatorname{Cov}(\varepsilon) = \sigma^2 I$, $\hat\beta$ is the **best
linear unbiased estimator** of $\beta$: among every estimator linear in $y$
and unbiased for $\beta$, $\hat\beta$ has the smallest variance, in the
positive semidefinite ordering on covariance matrices. The proof compares
$\hat\beta$ to an arbitrary linear unbiased competitor $\tilde\beta = Cy$,
shows unbiasedness forces $CX = I$, and shows the difference in covariance
matrices is positive semidefinite; see Casella and Berger §11.3 for the
full argument. Normality of $\varepsilon$ is not a condition of the
theorem, and $R^2$ as a squared cosine, covered below, does not need it
either.

## Conditional expectation as the target

Treat $X$ and $Y$ as jointly distributed random variables rather than fixed
numbers and random noise. Among **every** measurable function $g$, the one
minimising $\mathbb{E}[(Y - g(X))^2]$ is $g^\star(x) = \mathbb{E}[Y \mid X = x]$,
the $L^2$-optimal predictor of $Y$ given $X$. The argument is the tower
property applied to the bias-variance identity: for any $g$,

$$\mathbb{E}[(Y-g(X))^2] = \mathbb{E}\big[(Y - \mathbb{E}[Y\mid X])^2\big] + \mathbb{E}\big[(\mathbb{E}[Y\mid X] - g(X))^2\big]$$

and the second term is minimised, at zero, exactly when $g(X) = \mathbb{E}[Y\mid X]$
almost surely.

The least squares line $a + bx$ minimises the same squared error, but only
over the restricted class of linear functions of $x$. It equals
$\mathbb{E}[Y \mid X = x]$ exactly when that conditional expectation happens
to be linear — which holds, for instance, whenever $(X,Y)$ is bivariate
normal — and otherwise the fitted line is the **best linear approximation**
to a possibly nonlinear $\mathbb{E}[Y\mid X]$, still meaningful as a summary,
but no longer the best predictor available if you are willing to leave the
linear class.

## Best linear prediction and R² as a squared cosine

Because $\hat y - \bar y\mathbf{1}$ and $e$ are orthogonal legs of a right
triangle with hypotenuse $y - \bar y\mathbf{1}$, the angle $\theta$ between
$y - \bar y\mathbf{1}$ and its projection $\hat y - \bar y\mathbf{1}$
satisfies

$$\cos^2\theta = \frac{\lVert \hat y - \bar y\mathbf{1}\rVert^2}{\lVert y - \bar y\mathbf{1}\rVert^2} = \frac{\text{SSR}}{\text{SST}} = R^2$$

$R^2$ is the squared cosine of the angle between the centred response and
its fitted values, which is $1$ exactly when the two vectors are parallel —
every point on the line — and $0$ when they are orthogonal, which is why
$R^2 = r^2$ was never a coincidence in the earlier tiers.

The projection view also gives **leverage**: the diagonal entries $h_{ii}$
of $H$, which for simple linear regression equal
$h_{ii} = 1/n + (x_i - \bar x)^2/S_{xx}$. A point far from $\bar x$ has a
large $h_{ii}$ and pulls the fitted line towards itself more than a point
near $\bar x$ does; **influence** combines leverage with the size of a
point's residual, since a high-leverage point with a small residual is
sitting where the line already predicted it well, while the same leverage
with a large residual can move the whole fit.

## Where the conditions bite

**Measurement error attenuates the slope.** If $X$ itself is unobserved and
you regress $Y$ on a noisy proxy $W = X + U$, with $U$ independent, mean
zero, and variance $\sigma_u^2$, the least squares slope converges not to
$\beta_1$ but to $\beta_1 \cdot \sigma_X^2/(\sigma_X^2 + \sigma_u^2)$. This
is strictly smaller in magnitude than $\beta_1$ whenever $\sigma_u^2 > 0$,
and it is a bias in the probability limit, not a variance that shrinks with
more data. Assuming your predictor is measured exactly, when it is not,
understates every effect you fit.

**Heteroscedasticity costs efficiency, not consistency.** If
$\operatorname{Var}(\varepsilon_i)$ varies with $i$, $\hat\beta$ from
ordinary least squares stays unbiased, since unbiasedness only used
$\mathbb{E}[\varepsilon] = 0$, but it is no longer the Gauss-Markov optimum,
and the formula $\operatorname{Var}(\hat\beta_1) = \sigma^2/S_{xx}$ is the
wrong variance to report. Weighted least squares, which down-weights
high-variance observations, restores the optimality Gauss-Markov promises.

**A single point can dominate the fit.** A point with both high leverage
and a large residual is not merely an outlier in the usual sense; it can
single-handedly determine $\hat\beta_1$'s sign. The projection view makes
this visible directly through $h_{ii}$, where the scalar derivation gave no
comparable diagnostic.

**Normality is not required for estimation, only for exact inference.**
Gauss-Markov and the projection geometry hold under finite variance alone.
Exact $t$ and $F$ distributions for testing $\beta_1$, covered in a later
chapter, do need $\varepsilon$ normal, or a large enough $n$ for the central
limit theorem to stand in for it.

## Stepping up

Everything here assumed $n$ comfortably larger than the number of columns
in $X$, so that $X^\top X$ is invertible and the projection lands on a
lower-dimensional subspace with room to spare. The research tier asks what
happens when that room disappears: when the number of predictors grows to
match or exceed $n$, the projection either fails to exist or interpolates
the data exactly, and classical unbiasedness and Gauss-Markov optimality
stop being the questions worth asking. It also follows this chapter's
geometry into machine learning, where a linear model with more parameters
than data points is not a pathology to avoid but the first case in which
double descent and benign overfitting were proved.
