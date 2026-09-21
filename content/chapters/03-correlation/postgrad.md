---
tier: postgrad
minutes: 19
sources:
  - "Casella & Berger §4.5"
  - "Marden §2.2"
  - "Marden §7.2"
questions:
  - q: "Explain why Cauchy-Schwarz for correlation is 'the same' inequality as Cauchy-Schwarz for vectors in $\\mathbb{R}^n$."
    a: "The space of mean-zero, finite-variance random variables on a fixed probability space is a vector space, and $\\langle U, V \\rangle = \\mathbb{E}[UV]$ satisfies the axioms of an inner product: it is bilinear, symmetric, and $\\langle U,U\\rangle = \\operatorname{Var}(U) \\ge 0$ with equality only for $U = 0$ almost surely. Cauchy-Schwarz, $|\\langle U,V\\rangle| \\le \\lVert U \\rVert \\lVert V \\rVert$, is a theorem about any inner product space, proved once from the axioms alone. The finite-dimensional dot product and the covariance of two random variables are two instances of the same geometric fact, not two separate results that happen to look alike."
  - q: "Why does zero correlation imply independence for the bivariate normal but not in general?"
    a: "The bivariate normal density has an exponent that is a quadratic form in $(x-\\mu_X, y-\\mu_Y)$, and the cross term in that quadratic form is proportional to $\\rho$. When $\\rho = 0$, the exponent splits into a sum of two separate terms, one in $x$ alone and one in $y$ alone, so the joint density factors into the product of the two marginal normal densities, which is exactly independence. This factorisation is a special feature of the Gaussian exponential-quadratic form. A general joint density has no such structure to exploit, so there is no reason for a vanishing linear-dependence summary to force the whole density to factor, and the $X$, $X^2$ example shows it need not."
  - q: "State Sklar's theorem and explain what it means for correlation to conflate the copula with the marginals."
    a: "Sklar's theorem says that for any joint distribution $H$ of $(X,Y)$ with continuous marginals $F_X$ and $F_Y$, there is a unique function $C:[0,1]^2 \\to [0,1]$, itself a distribution function with uniform marginals, such that $H(x,y) = C(F_X(x), F_Y(y))$. The copula $C$ carries the entire dependence structure, independently of what the marginals look like. A single value of $\\rho$ is a summary of both the copula and the marginal shapes at once, so two pairs with the identical copula but different marginals can have different $\\rho$, and two pairs with the same $\\rho$ can have different copulas. Correlation is a projection of the dependence structure onto one number, not a description of it."
  - q: "In a Gaussian graphical model, what does a zero entry in the precision matrix mean, and why is that a stronger statement than a zero correlation?"
    a: "For a jointly Gaussian vector $\\mathbf{X}$, the $(i,j)$ entry of the precision matrix $\\Omega = \\Sigma^{-1}$ is zero exactly when $X_i$ and $X_j$ are conditionally independent given every other coordinate of $\\mathbf{X}$, which is the same as the partial correlation $\\rho_{ij \\cdot \\text{rest}}$ being zero. A zero marginal correlation $\\rho_{ij}$ only says $X_i$ and $X_j$ are unrelated on average, ignoring the rest of the vector; they can still be strongly dependent once you condition on a common cause elsewhere in $\\mathbf{X}$. The precision matrix's zero pattern describes the direct dependence structure with every other variable held fixed, which is what a graphical model draws as a missing edge."
---

The undergraduate tier proved $|\rho| \le 1$ from the discriminant of a
quadratic and found the normal-but-dependent counterexample $Y = X^2$
without a framework to say why either fact should be expected. This tier
supplies the framework: covariance is an inner product, correlation is an
angle, and the failures of correlation as a summary of dependence turn out
to have a common structure once you have the geometry to see it.

## What you already know

- $\rho(X,Y) = \operatorname{Cov}(X,Y)/(\sigma_X\sigma_Y)$ is defined
  whenever $X$ and $Y$ have finite, positive variance.
- $|\rho| \le 1$, with equality exactly when $Y$ is an affine function of
  $X$ almost surely.
- Independence implies $\rho = 0$; the converse fails, as $X \sim N(0,1)$,
  $Y = X^2$ shows.
- $\operatorname{Var}(X+Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\operatorname{Cov}(X,Y)$
  for any $X, Y$ with finite variance.

## Covariance as an inner product

Fix a probability space and let $L^2_0$ be the set of random variables $U$
on it with $\mathbb{E}[U] = 0$ and $\mathbb{E}[U^2] < \infty$, identifying
two variables that agree with probability 1. This is a vector space:
sums and scalar multiples of mean-zero, square-integrable variables stay
mean-zero and square-integrable. Define

$$\langle U, V \rangle = \mathbb{E}[UV]$$

This is bilinear and symmetric by linearity of expectation, and
$\langle U, U \rangle = \mathbb{E}[U^2] = \operatorname{Var}(U) \ge 0$, with
equality only when $U = 0$ almost surely. These are exactly the axioms of an
inner product, and $\lVert U \rVert = \sqrt{\operatorname{Var}(U)}$ is the
norm it induces.

For $X, Y$ with means $\mu_X, \mu_Y$, centre them as
$U = X - \mu_X$, $V = Y - \mu_Y$, both in $L^2_0$. Then
$\langle U, V \rangle = \operatorname{Cov}(X,Y)$, and

$$\rho(X,Y) = \frac{\langle U, V \rangle}{\lVert U \rVert \lVert V \rVert} = \cos\theta$$

where $\theta$ is the angle between $U$ and $V$ in $L^2_0$. Cauchy-Schwarz,
$|\langle U,V\rangle| \le \lVert U\rVert \lVert V\rVert$, holds in every
inner product space by the same discriminant argument the undergraduate
tier ran by hand, so $|\rho| \le 1$ is not a fact about random variables in
particular. It is the geometric fact that a cosine cannot exceed 1,
transported into probability. Equality holds exactly when $U$ and $V$ are
parallel vectors, which is exactly the affine relationship the earlier
proof found by a different route.

## The covariance matrix as an operator

For a random vector $\mathbf{X} = (X_1,\dots,X_p)^\top$ with mean
$\boldsymbol{\mu}$ and finite second moments, the **covariance matrix**

$$\Sigma = \operatorname{Cov}(\mathbf{X}) = \mathbb{E}\big[(\mathbf{X}-\boldsymbol{\mu})(\mathbf{X}-\boldsymbol{\mu})^\top\big], \qquad \Sigma_{ij} = \operatorname{Cov}(X_i,X_j)$$

is symmetric, and positive semi-definite: for any $\mathbf{a} \in
\mathbb{R}^p$,

$$\mathbf{a}^\top \Sigma \mathbf{a} = \operatorname{Var}(\mathbf{a}^\top \mathbf{X}) \ge 0$$

because a variance cannot be negative. Every pairwise correlation
$\rho_{ij} = \Sigma_{ij}/\sqrt{\Sigma_{ii}\Sigma_{jj}}$ is one entry of this
operator, rescaled, and the multivariate generalisation of "$|\rho|\le 1$"
is that $\Sigma$'s eigenvalues are all non-negative, since a negative
eigenvalue with eigenvector $\mathbf{a}$ would make
$\mathbf{a}^\top\Sigma\mathbf{a} < 0$.

## Correlation under the bivariate normal

**Theorem.** If $(X,Y)$ is bivariate normal with correlation $\rho$, then
$X$ and $Y$ are independent if and only if $\rho = 0$.

The bivariate normal density has an exponent that is a quadratic form in
$(x-\mu_X, y-\mu_Y)$, and the cross term in that form is proportional to
$\rho$. When $\rho = 0$ the exponent separates into a term in $x$ alone
plus a term in $y$ alone, so the joint density factors as
$f(x,y) = f_X(x)f_Y(y)$, which is independence. The "only if" direction is
the general fact that independence always implies zero correlation.

This factorisation is special to the Gaussian exponential-quadratic form,
not a general feature of zero correlation. A joint density without that
algebraic structure has no reason to factor merely because one linear
summary of its dependence vanishes, and $X \sim N(0,1)$, $Y = X^2$ is the
standing counterexample: $Y$ is not even jointly normal with $X$, so the
theorem's hypothesis fails and there is no contradiction.

## Dependence beyond linearity

Correlation, and $\rho = 0$ in particular, describes only the linear part
of a relationship. Three measures built to see further, each with a
different price.

**Mutual information**,
$I(X;Y) = \mathbb{E}\big[\log\frac{p(X,Y)}{p(X)p(Y)}\big]$, is zero exactly
when $X$ and $Y$ are independent, and is invariant under any invertible
transformation of $X$ or $Y$ alone, linear or not. Its cost is estimation:
$I$ is a functional of the joint density, which is far harder to estimate
from a sample than a covariance, and $I$ carries no fixed upper bound
comparable to $[-1,1]$ to calibrate a value against.

**Distance correlation** (Székely, Rizzo, and Bakirov,
["Measuring and testing dependence by correlation of distances"](https://doi.org/10.1214/009053607000000505),
Annals of Statistics, 2007) is built from the characteristic functions of
pairwise distances rather than from moments, and its defining property is
that $\operatorname{dCor}(X,Y) = 0$ if and only if $X$ and $Y$ are
independent, in any dimension and for any form of dependence, linear or
not. The cost is computational: the direct statistic costs $O(n^2)$ in the
sample size, and, like mutual information, a nonzero value does not come
with a simple, interpretable size comparable to a linear $\rho$.

**The maximal information coefficient** (Reshef and colleagues,
["Detecting novel associations in large data sets"](https://doi.org/10.1126/science.1205438),
Science, 2011) searches over grid partitions of the scatter plot for the one
that maximises an information-based score, then normalises it to lie in
$[0,1]$ so that a clean functional relationship scores close to 1 regardless
of its shape. It buys an interpretable scale for arbitrary functional
patterns, at the cost of being a heuristic rather than a population
quantity with a clean sampling theory, and subsequent work has questioned
its statistical power relative to simpler alternatives on many alternatives
of practical interest.

## Copulas and Sklar's theorem

**Sklar's theorem.** For any joint distribution $H$ of $(X,Y)$ with
continuous marginals $F_X$ and $F_Y$, there is a unique function
$C : [0,1]^2 \to [0,1]$ such that

$$H(x,y) = C\big(F_X(x), F_Y(y)\big)$$

and $C$ is itself a distribution function on $[0,1]^2$ with uniform
marginals, called a **copula**. Applying $F_X$ and $F_Y$ to $X$ and $Y$
maps each marginal to a uniform distribution while preserving the ranks,
and $C$ is exactly the joint distribution of $(F_X(X), F_Y(Y))$: the
dependence structure with the marginal shapes stripped away.

The theorem separates two things that a single correlation coefficient
conflates. The copula $C$ carries all the information about how $X$ and $Y$
move together; the marginals $F_X, F_Y$ carry all the information about
each variable's own shape; and $\rho$ is a scalar summary of a joint
distribution built from both. The same copula paired with different
marginals produces different values of $\rho$, so a value of $\rho$ alone
does not identify the dependence structure, only one number derived from it.

## Partial correlation and conditional independence

The **partial correlation** of $X$ and $Y$ given $Z$ is the correlation
between the residuals left after linearly regressing $X$ on $Z$ and $Y$ on
$Z$, and for three variables it has the closed form

$$\rho_{XY \cdot Z} = \frac{\rho_{XY} - \rho_{XZ}\rho_{YZ}}{\sqrt{(1-\rho_{XZ}^2)(1-\rho_{YZ}^2)}}$$

For a jointly Gaussian vector $\mathbf{X}$, partial correlation carries an
exact probabilistic meaning: $\rho_{ij \cdot \text{rest}} = 0$ if and only
if $X_i$ and $X_j$ are conditionally independent given every other
coordinate of $\mathbf{X}$. This equivalence is also exactly the zero
pattern of the precision matrix $\Omega = \Sigma^{-1}$: $\Omega_{ij} = 0$
if and only if $X_i \perp X_j \mid \mathbf{X}_{-\{i,j\}}$. A **Gaussian
graphical model** draws an edge between $i$ and $j$ exactly when
$\Omega_{ij} \ne 0$, turning a matrix of partial correlations into a graph
of direct dependencies with every other variable held fixed.

## Where the conditions bite

**Uncorrelated is not independent outside the Gaussian family.** The
factorisation argument above uses the specific algebraic form of the normal
density, and no other common family has an analogous theorem. Treating
$\rho = 0$ as license to assume independence is safe only when normality is
independently justified, not merely assumed for convenience.

**Sklar's uniqueness needs continuous marginals.** For discrete $X$ or $Y$,
a joint distribution can be represented by more than one copula, because
the marginal cumulative distribution functions are not invertible at every
point, and the separation the theorem promises becomes only partial.

**Mutual information and distance correlation need moments or entropies to
exist and be estimable.** Consistent estimation of $I(X;Y)$ from a sample
generally requires density estimation, which degrades sharply as dimension
grows; distance correlation needs finite first moments of $X$ and $Y$ to be
well defined at all.

**Zero partial correlation implies conditional independence only under
joint normality.** Outside the Gaussian case, $\rho_{XY\cdot Z} = 0$ still
describes only the linear part of the relationship between the residuals,
and $X$ and $Y$ can be conditionally dependent given $Z$ through a
non-linear channel that a linear partial correlation cannot see, in exact
parallel to the unconditional case.

## Stepping up

This tier treated the dependence measures beyond correlation as fixed
objects with known properties. The research tier asks what happens when
you cannot compute any of them exactly: how to test independence when $X$
and $Y$ are themselves high-dimensional vectors, how to estimate an entire
covariance matrix $\Sigma$ when the number of variables $p$ grows to be
comparable with the sample size $n$, and what Shah and Peters proved about
conditional independence testing: that requiring a test to be valid
uniformly over the full nonparametric null strips it of power against even
one fixed alternative. It also follows correlation into machine learning, where
cosine similarity between embeddings, representational similarity between
neural networks, and the normalised inner products inside an attention
mechanism are all this chapter's object wearing a different name.
