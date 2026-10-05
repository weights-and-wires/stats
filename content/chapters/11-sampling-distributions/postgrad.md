---
tier: postgrad
minutes: 23
sources:
  - "Casella & Berger §5.3"
  - "Marden §7.4–7.5"
questions:
  - q: "State Cochran's theorem and identify the two quadratic forms, with their ranks, that arise in the decomposition of a normal sum of squares underlying $(n-1)S^2/\\sigma^2$."
    a: "Cochran's theorem: if $\\mathbf Z \\sim N(0, I_n)$ and $\\|\\mathbf Z\\|^2 = Q_1 + \\dots + Q_k$ with each $Q_j = \\mathbf Z^\\top A_j \\mathbf Z$ for symmetric $A_j$ of rank $r_j$, then $\\sum_j r_j = n$ implies each $Q_j \\sim \\chi^2_{r_j}$ and the $Q_j$ are mutually independent. For the sample variance, $\\|\\mathbf Z\\|^2 = \\sum_i(X_i-\\bar X)^2/\\sigma^2 + n(\\bar X-\\mu)^2/\\sigma^2$, with $A_1 = I - n^{-1}J$ of rank $n-1$ projecting onto the hyperplane orthogonal to $(1,\\dots,1)$, and $A_2 = n^{-1}J$ of rank 1 projecting onto that direction. Their ranks sum to $n$, so the theorem gives $\\chi^2_{n-1}$ and $\\chi^2_1$, independently."
  - q: "Explain the one step of the argument that lets you write down the density of $t_\\nu$ from the definition $T = Z/\\sqrt{V/\\nu}$, and say why $t_\\nu \\to N(0,1)$."
    a: "The one step is a change of variables from the independent pair $(Z, V)$ to $(T, V)$, computing the Jacobian of $Z = T\\sqrt{V/\\nu}$, and then integrating the nuisance variable $V$ out against its $\\chi^2_\\nu$ density; because that density is itself a Gamma form, the integral over $V$ reduces to a standard Gamma integral with a closed-form value, leaving the $t_\\nu$ density in $t$ alone. As $\\nu \\to \\infty$, $V/\\nu \\xrightarrow{p} 1$ by the law of large numbers, and Slutsky's theorem then gives $T = Z/\\sqrt{V/\\nu} \\xrightarrow{d} Z \\sim N(0,1)$."
  - q: "Define the noncentral chi-square distribution and explain its role in a power calculation for a chi-square test."
    a: "If $Z_1,\\dots,Z_\\nu$ are independent with $Z_i \\sim N(\\mu_i, 1)$, then $\\sum_i Z_i^2$ follows a noncentral chi-square distribution with $\\nu$ degrees of freedom and noncentrality parameter $\\lambda = \\sum_i \\mu_i^2$, with mean $\\nu + \\lambda$. Under the null hypothesis the test statistic is central, $\\lambda=0$. Under a specific alternative, the same statistic follows the noncentral version with $\\lambda$ set by how far the alternative sits from the null, and the power of the test is the probability that a $\\chi^2_\\nu(\\lambda)$ variable exceeds the null's critical value, computed exactly rather than approximated."
  - q: "Why does independence of $\\bar X$ and $S^2$ fail for a non-normal population, and what does that say about how special the results in this chapter are?"
    a: "The argument for independence relies on the rotational symmetry of the multivariate normal distribution: an orthogonal transformation of a standard normal vector is again a vector of independent standard normal coordinates, so quantities built from orthogonal projections, such as $\\bar X$ and the deviations behind $S^2$, come out independent. No other family of distributions with finite variance has this property for any sample size $n \\ge 2$, which is a classical characterization result due to Lukacs: independence of $\\bar X$ and $S^2$ at a single sample size $n \\ge 2$ forces normality. The chi-square, t, and F results are therefore not simplifications that a bigger toolkit later extends to every population; they are specific to the normal family in a way that no amount of generalization removes."
---

The undergraduate tier derived the chi-square, t, and F distributions from an
ad hoc moment generating function argument and one asserted fact, the
independence of $\bar X$ and $S^2$. That approach reaches the right formulas
but gives no account of where the degrees of freedom actually come from, no
general recipe for a more complicated sum of squares, and no way to compute
power against a specific alternative. This tier replaces the ad hoc argument
with the geometric statement that generates it, and states the exact
densities and their generalizations as theorems.

## What you already know

- For a normal i.i.d. sample, $\bar X \sim N(\mu,\sigma^2/n)$ and
  $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$, independent of $\bar X$.
- $T = Z/\sqrt{V/\nu}$ for independent $Z\sim N(0,1)$, $V\sim\chi^2_\nu$
  defines the $t_\nu$ distribution, and $t_\nu \to N(0,1)$ as $\nu\to\infty$.
- $F = (U/d_1)/(V/d_2)$ for independent $U\sim\chi^2_{d_1}$,
  $V\sim\chi^2_{d_2}$ defines $F_{d_1,d_2}$, and $T_\nu^2 \sim F_{1,\nu}$.
- The moment generating function determines a distribution uniquely wherever
  it exists on an interval around 0.
- A quadratic form built from an idempotent symmetric matrix is a sum of
  squared independent standard normals equal in number to the matrix's rank.

## Cochran's theorem

**Theorem.** Let $\mathbf Z = (Z_1,\dots,Z_n) \sim N(0, I_n)$, and suppose
$\|\mathbf Z\|^2 = \sum_{j=1}^{k} Q_j$, where each $Q_j = \mathbf Z^\top A_j
\mathbf Z$ for a symmetric matrix $A_j$ of rank $r_j$. If
$\sum_{j=1}^{k} r_j = n$, then $Q_j \sim \chi^2_{r_j}$ for each $j$, and
$Q_1,\dots,Q_k$ are mutually independent.

The one step that carries the proof: an idempotent symmetric matrix has
eigenvalues restricted to $\{0,1\}$, so an orthogonal change of basis
diagonalizes it, turning $Q_j$ into a sum of $r_j$ squared coordinates of
$\mathbf Z$ in the new basis. Because the multivariate standard normal
distribution is invariant under orthogonal transformations, those rotated
coordinates are themselves i.i.d. standard normal, which makes $Q_j$ exactly a
$\chi^2_{r_j}$ variable. The rank condition $\sum_j r_j = n$ forces the
subspaces the different $A_j$ project onto to be mutually orthogonal, and
coordinates of a standard normal vector along orthogonal subspaces are
independent, which delivers the independence claim. Casella and Berger §5.3
carries out the full argument, including the case with a general covariance
matrix.

Applying the theorem to the sample variance decomposition
$\|\mathbf Z\|^2 = \mathbf Z^\top(I - n^{-1}J)\mathbf Z + \mathbf Z^\top(n^{-1}J)\mathbf Z$,
where $J$ is the all-ones matrix, identifies $I - n^{-1}J$ as the projection
onto the hyperplane orthogonal to $(1,\dots,1)$, with rank $n-1$, and
$n^{-1}J$ as the projection onto that direction, with rank 1. The ranks sum to
$n$, so Cochran's theorem hands back $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$
independent of $n(\bar X-\mu)^2/\sigma^2 \sim \chi^2_1$, in one statement,
without the separate MGF-cancellation argument the undergraduate tier needed.
The "$n-1$" is the dimension of the constraint $\sum_i(X_i-\bar X)=0$ carves
out of $\mathbb{R}^n$, nothing more mysterious.

## Densities of $t$ and $F$ by transformation

**Theorem.** For independent $Z \sim N(0,1)$ and $V \sim \chi^2_\nu$, the
density of $T = Z/\sqrt{V/\nu}$ is

$$f_T(t) = \frac{\Gamma\!\left(\frac{\nu+1}{2}\right)}{\sqrt{\nu\pi}\,\Gamma\!\left(\frac{\nu}{2}\right)}\left(1 + \frac{t^2}{\nu}\right)^{-\frac{\nu+1}{2}}, \qquad t \in \mathbb{R}$$

**Theorem.** For independent $U \sim \chi^2_{d_1}$ and $V \sim \chi^2_{d_2}$,
the density of $F = (U/d_1)/(V/d_2)$ is

$$f_F(x) = \frac{\Gamma\!\left(\frac{d_1+d_2}{2}\right)}{\Gamma\!\left(\frac{d_1}{2}\right)\Gamma\!\left(\frac{d_2}{2}\right)}\left(\frac{d_1}{d_2}\right)^{d_1/2} x^{\frac{d_1}{2}-1}\left(1 + \frac{d_1}{d_2}x\right)^{-\frac{d_1+d_2}{2}}, \qquad x > 0$$

The one step that carries both derivations: change variables from the
independent pair $(Z, V)$, or $(U, V)$, to $(T, V)$, or $(F, V)$, compute the
Jacobian of the transformation, and integrate the nuisance variable $V$ out
against its own chi-square density. Because a chi-square density is a Gamma
density in disguise, that integral is again a Gamma-type integral with a
closed form, and no further approximation enters. Marden §7.4–7.5 works
through the Jacobian and the integral in full for both cases.

## Noncentral distributions and statistical power

Every result above assumed the mean sits where the null hypothesis says it
does. Under an alternative, the same statistics follow noncentral versions of
the same three families.

If $Z_1,\dots,Z_\nu$ are independent with $Z_i \sim N(\mu_i, 1)$, then
$\sum_i Z_i^2$ follows a **noncentral chi-square** distribution with $\nu$
degrees of freedom and noncentrality parameter $\lambda = \sum_i \mu_i^2$,
written $\chi^2_\nu(\lambda)$, with mean $\nu + \lambda$ and variance
$2\nu + 4\lambda$. The **noncentral t** and **noncentral F** distributions are
built the same way, replacing the central $Z$ in the $t$ or $F$ construction
with a shifted $N(\delta, 1)$ variable. A one-sample t-test's power against
$H_a: \mu = \mu_0 + \delta$ is the probability that a noncentral $t_{n-1}$
variable with noncentrality $\delta\sqrt n/\sigma$ exceeds the critical value
set by the central $t_{n-1}$ distribution under $H_0$. An analysis of variance
F-test's power is the analogous tail probability of a noncentral F. These are
exact statements, not large-sample approximations, and every statistical
software package that reports power for a t-test or an F-test evaluates one
of them.

## The sampling distribution of order statistics

For $X_1,\dots,X_n$ i.i.d. continuous with density $f$ and distribution
function $F$, the density of the $k$th order statistic $X_{(k)}$, the $k$th
smallest value in the sample, is

$$f_{X_{(k)}}(x) = \frac{n!}{(k-1)!\,(n-k)!}\,F(x)^{k-1}\bigl[1-F(x)\bigr]^{n-k} f(x)$$

This holds for any continuous population, with no normality assumption
anywhere: the combinatorial factor counts the orderings that place $k-1$
observations below $x$, one observation at $x$, and $n-k$ above it. The
minimum and maximum are the cases $k=1$ and $k=n$. For a normal population,
$F = \Phi$ has no closed form, so this exact density has no simpler closed
form either, and order-statistic quantiles for a normal sample are computed
numerically rather than read off a formula, unlike $\bar X$ and $S^2$.

## Where the conditions bite

**Non-normal populations give a genuinely different exact distribution, not
an approximate one.** Take $X_1,\dots,X_n$ i.i.d. Exponential with rate 1, so
$\mathbb{E}[X_i]=\operatorname{Var}(X_i)=1$. The sum $\sum_i X_i$ follows a
Gamma distribution with shape $n$ and rate 1 exactly, so $\bar X$ follows a
Gamma distribution with shape $n$ and rate $n$, for every finite $n$. It is
never normal, however large $n$ gets; a large-sample argument only shows the
Gamma distribution's shape approaches the normal one as $n$ grows, which is
the subject of the next chapter. Using the $\chi^2_{n-1}$ or $t_{n-1}$
formulas from this chapter on such a sample computes the wrong probability.
For $t_{n-1}$ the error is large at small $n$ and shrinks as $n$ grows. For
$\chi^2_{n-1}$ it does not shrink, because the variance of $S^2$ depends on
the population's fourth moment, which the chi-square formula fixes at the
normal value.

**Independence of $\bar X$ and $S^2$ is special to the normal family.** The
rotational-symmetry argument behind Cochran's theorem uses a property of the
multivariate normal distribution that no other family with finite variance
shares at any sample size $n \ge 2$. It is a classical characterization
result, due to Lukacs, that independence of $\bar X$ and $S^2$ at a single
sample size $n \ge 2$ forces the population to be normal. There is consequently no repair available: the t-distribution
is not a robust approximation waiting to be extended to other populations, and
a non-normal population needs a different exact argument or a large-sample
one.

**Cochran's theorem needs the quadratic forms to be fixed in advance.** The
rank-additivity argument assumes the matrices $A_j$ do not depend on the data.
In a linear model with estimated or unequal error variances, the natural
decomposition of the residual sum of squares no longer splits into
independent chi-squares this cleanly, and the exact F-tests standard
regression software reports rely on the homoscedastic, fixed-design case this
theorem covers.

## Stepping up

This tier treated the sampling distribution as something you can write down
exactly, because the normal family and its rotational symmetry make an exact
answer available. Most statistics of interest have no such closed form: a
median, a correlation coefficient, or an estimator from a nonlinear model
resists this kind of derivation entirely. The research tier asks what you do
instead, when to trust an asymptotic normal approximation against when to
refine it with a bootstrap or an Edgeworth expansion, and what changes when
the dimension of the problem grows along with the sample size, so that even
the chi-square approximations this chapter relies on start to fail. It also
follows the sampling distribution question into machine learning evaluation,
where a benchmark score is a sample mean whose standard error is rarely
reported at all.
