---
tier: postgrad
minutes: 26
sources:
  - title: "Durrett, Probability: Theory and Examples, 5th edition (free PDF)"
    url: "https://services.math.duke.edu/~rtd/PTE/PTE5_011119.pdf"
  - title: "MIT OCW 18.175 Theory of Probability, Spring 2014"
    url: "https://ocw.mit.edu/courses/18-175-theory-of-probability-spring-2014/"
  - title: "Lukacs (1942), A characterization of the normal distribution, Annals of Mathematical Statistics"
    url: "https://doi.org/10.1214/aoms/1177731647"
  - title: "Kawata and Sakamoto (1949), On the characterisation of the normal population by the independence of the sample mean and the sample variance"
    url: "https://doi.org/10.2969/jmsj/00120111"
  - title: "DasGupta, Probability for Statistics and Machine Learning (Springer, 2011)"
    url: "https://link.springer.com/book/10.1007/978-1-4419-9634-3"
  - title: "Keener, Theoretical Statistics (Springer, 2010)"
    url: "https://link.springer.com/book/10.1007/978-0-387-93839-4"
---

The core tier justified iterated integrals by Fubini-Tonelli, defined the
multivariate normal so that singular covariances are included, and proved
the independence of $\bar X$ and $S^2$ for a normal sample. It used the
conditional density $f(x, y)/f_X(x)$ throughout without asking what
conditioning on a probability-zero event means, and it asserted, without
proof, that independence is characterised by a factorising characteristic
function and that the conditional normal has the stated mean and variance.
This page supplies those proofs, shows two measure-theoretic traps with
explicit numbers, reads the precision matrix as a map of conditional
independence, and proves that the independence of $\bar X$ and $S^2$
characterises the normal.

## Conditional expectation as a projection

Let $Y \in L^1(\Omega, \mathcal{F}, P)$ and let $\mathcal{G} \subset \mathcal{F}$
be a sub-$\sigma$-field. A **conditional expectation** $\mathbb{E}[Y \mid \mathcal{G}]$
is any $\mathcal{G}$-measurable integrable $Z$ with

$$\mathbb{E}[Z\,\mathbf{1}_G] = \mathbb{E}[Y\,\mathbf{1}_G] \qquad \text{for every } G \in \mathcal{G}$$

**Uniqueness.** If $Z$ and $Z'$ both qualify, take
$G = \{Z > Z'\} \in \mathcal{G}$. Then $\mathbb{E}[(Z - Z')\mathbf{1}_G] = 0$
with a non-negative integrand, so $P(Z > Z') = 0$, and by symmetry
$Z = Z'$ almost surely. Conditional expectation is a random variable
defined up to a null set, not a function defined pointwise.

**Existence for $Y \in L^2$.** $L^2(\mathcal{G})$ is a closed subspace of the
Hilbert space $L^2(\mathcal{F})$. Let $Z$ be the orthogonal projection of $Y$
onto it. Orthogonality says $\mathbb{E}[(Y - Z)W] = 0$ for every
$W \in L^2(\mathcal{G})$, and $W = \mathbf{1}_G$ is one such $W$. So the
projection satisfies the definition. For $Y \ge 0$ in $L^1$, project the
truncations $Y \wedge n$, which gives an almost surely increasing sequence
by positivity of the projection, and pass to the limit by monotone
convergence; a general $Y$ splits as $Y^+ - Y^-$. The Radon-Nikodym theorem
gives the same object in one step, as the density of
$G \mapsto \mathbb{E}[Y\mathbf{1}_G]$ with respect to $P$ on $\mathcal{G}$.

The projection picture explains the undergraduate result that the
conditional mean is the best predictor under squared error: it is the
closest point in $L^2(\mathcal{G})$. It also gives the standard properties,
each in a line from the definition:

- **Tower.** For $\mathcal{G} \subset \mathcal{H}$,
  $\mathbb{E}[\mathbb{E}[Y \mid \mathcal{H}] \mid \mathcal{G}] = \mathbb{E}[Y \mid \mathcal{G}]$,
  since projecting onto a large subspace and then a smaller one is
  projecting onto the smaller one.
- **Taking out what is known.** For bounded $\mathcal{G}$-measurable $W$,
  $\mathbb{E}[WY \mid \mathcal{G}] = W\,\mathbb{E}[Y \mid \mathcal{G}]$. Check
  the defining identity for indicators $W = \mathbf{1}_{G'}$, then extend
  by linearity and limits.
- **Doob-Dynkin.** If $\mathcal{G} = \sigma(X)$, every
  $\mathcal{G}$-measurable $Z$ equals $m(X)$ for a Borel function $m$. The
  undergraduate formula $m(x) = \int y\,f(x, y)\,dy/f_X(x)$ is one version
  of $m$, and any function equal to it $P_X$-almost everywhere is another.

## Two measure-theoretic traps

**Conditioning on a null event depends on how you approach it.** The last
bullet says that $m(x)$ is pinned down only up to a $P_X$-null set. Every
single value $x$ is such a set for continuous $X$, so "the conditional
distribution given $X = x$" has meaning only as part of a family indexed by
the $\sigma$-field it comes from. The Borel-Kolmogorov paradox makes this
concrete.

Let $X$ and $Y$ be independent Uniform$(0, 1)$, and ask for
$\mathbb{E}[X \mid X = Y]$. The event $\{X = Y\}$ has probability zero, and
it can be written two ways.

- As $\{D = 0\}$ with $D = Y - X$. The map $(x, y) \mapsto (x, d)$ has
  Jacobian 1, so $f_{X,D}(x, d) = 1$ on its support, and the conditional
  density of $X$ given $D = 0$ is uniform on $(0, 1)$. The conditional
  mean is $\tfrac12$.
- As $\{Q = 1\}$ with $Q = Y/X$. The inverse $y = xq$ has Jacobian $x$, so
  $f_{X,Q}(x, q) = x$ on its support, and near $q = 1$ the conditional
  density of $X$ is proportional to $x$, that is $2x$ on $(0, 1)$. The
  conditional mean is $\tfrac23$.

Both computations are correct. They are versions of
$\mathbb{E}[X \mid \sigma(D)]$ and $\mathbb{E}[X \mid \sigma(Q)]$, two
different random variables that happen to be evaluated on the same null
set. A simulation of $10^7$ points keeps about 20,000 with
$|D| < 10^{-3}$, whose mean of $X$ is 0.50, and about 10,000 with
$|Q - 1| < 10^{-3}$, whose mean is 0.67, each with a standard error near
0.002. The thin strip around the diagonal has constant width in the
first case and width proportional to $x$ in the second. **Regular
conditional distributions** exist whenever $Y$ takes values in a standard
Borel space, such as $\mathbb{R}^k$, which is what licenses writing
$P(Y \in \cdot \mid X = x)$ at all, but the theorem delivers them only up
to $P_X$-null sets.

**Tonelli needs $\sigma$-finiteness.** Let $\mu$ be Lebesgue measure on
$[0, 1]$, let $\nu$ be counting measure on $[0, 1]$, and let
$D = \{(x, x)\}$ be the diagonal. Then

$$\int\left(\int \mathbf{1}_D(x, y)\,\nu(dy)\right)\mu(dx) = \int 1\,d\mu = 1, \qquad \int\left(\int \mathbf{1}_D(x, y)\,\mu(dx)\right)\nu(dy) = \int 0\,d\nu = 0$$

The integrand is non-negative and measurable, and the two orders still
disagree, because counting measure on an uncountable set is not
$\sigma$-finite. Probability measures are always finite, so the trap
never springs for two random variables. Lebesgue measure on $\mathbb{R}$
and counting measure on a countable set are $\sigma$-finite, so Tonelli
applies to them as well. It fails for constructions that pair a measure
with counting measure on an uncountable set, or with any other measure
that is not $\sigma$-finite.

## Characteristic functions and the Cramér-Wold device

Write $\varphi_{\mathbf{X}}(t) = \mathbb{E}[e^{it^\top\mathbf{X}}]$ for
$t \in \mathbb{R}^k$. The uniqueness theorem says this function determines
the law of $\mathbf{X}$. Two consequences carry most of the multivariate
normal theory.

**Lemma 1 (independence).** $\mathbf{X} = (\mathbf{X}_1, \mathbf{X}_2)$ has
independent blocks if and only if
$\varphi_{\mathbf{X}}(s, t) = \varphi_{\mathbf{X}_1}(s)\,\varphi_{\mathbf{X}_2}(t)$
for all $s, t$.

*Proof.* If the blocks are independent, $e^{is^\top\mathbf{X}_1}$ and
$e^{it^\top\mathbf{X}_2}$ are independent bounded variables and their
expectation factors. Conversely, the product measure
$P_{\mathbf{X}_1} \times P_{\mathbf{X}_2}$ has characteristic function
$\varphi_{\mathbf{X}_1}(s)\varphi_{\mathbf{X}_2}(t)$ by Fubini. If this equals
$\varphi_{\mathbf{X}}$, uniqueness makes the law of $\mathbf{X}$ the product
measure, which is independence. $\square$

**Lemma 2 (Cramér-Wold).** The law of $\mathbf{X}$ is determined by the
laws of all the scalar projections $t^\top\mathbf{X}$.

*Proof.* $\varphi_{\mathbf{X}}(t) = \mathbb{E}[e^{i \cdot 1 \cdot t^\top\mathbf{X}}] = \varphi_{t^\top\mathbf{X}}(1)$,
so knowing every projection's law gives $\varphi_{\mathbf{X}}$ everywhere. $\square$

**Corollary.** $\mathbf{X}$ is multivariate normal if and only if every
linear combination $t^\top\mathbf{X}$ is univariate normal, where a constant
counts as a normal with variance zero. For the forward direction, a linear
combination is an affine image. For the converse, each coordinate is normal,
so $\mathbf{X}$ has a mean $\mu$ and covariance $\Sigma$. Then
$t^\top\mathbf{X} \sim N(t^\top\mu, t^\top\Sigma t)$, and evaluating its
characteristic function at 1 gives
$\varphi_{\mathbf{X}}(t) = \exp(it^\top\mu - \tfrac12 t^\top\Sigma t)$, the
multivariate normal one.

The corollary turns the core tier's counterexample into a proof. With
$X \sim N(0, 1)$, an independent sign $S$, and $Y = SX$, the combination
$X + Y = X(1 + S)$ equals 0 with probability $\tfrac12$ and has variance 2.
A normal with positive variance has no atom, so $X + Y$ is not normal, and
the pair is not jointly normal. Lemma 1 then says exactly what the
factorisation argument for block-diagonal $\Sigma$ needed: a jointly normal
characteristic function with block-diagonal $\Sigma$ splits into a product.
Lemma 2 is also the standard route to the multivariate central limit
theorem in [large samples](/book/12-large-samples): prove the scalar
theorem for every projection and assemble.

## The conditional normal, and the precision matrix

**Theorem.** Let $(\mathbf{Y}, \mathbf{X})$ be jointly normal with covariance
blocks $\Sigma_{YY}, \Sigma_{YX}, \Sigma_{XX}$, and let
$B = \Sigma_{YX}\Sigma_{XX}^{+}$, with $\Sigma_{XX}^+$ the Moore-Penrose
inverse. Then $\mathbf{Y} \mid \mathbf{X} = x$ is normal with mean
$\mu_Y + B(x - \mu_X)$ and covariance $\Sigma_{YY} - B\Sigma_{XY}$.

*Proof.* Define the residual $\mathbf{R} = \mathbf{Y} - B\mathbf{X}$. Then
$\operatorname{Cov}(\mathbf{R}, \mathbf{X}) = \Sigma_{YX} - \Sigma_{YX}\Sigma_{XX}^+\Sigma_{XX}$.
This vanishes, because positive semi-definiteness of the joint covariance
forces the rows of $\Sigma_{YX}$ into the row space of $\Sigma_{XX}$, on
which $\Sigma_{XX}^+\Sigma_{XX}$ acts as the identity. The pair
$(\mathbf{R}, \mathbf{X})$ is an affine image of a normal vector, so it is
jointly normal, and zero cross-covariance makes $\mathbf{R}$ independent of
$\mathbf{X}$ by Lemma 1. Writing $\mathbf{Y} = \mathbf{R} + B\mathbf{X}$,
conditioning on $\mathbf{X} = x$ leaves $\mathbf{R}$'s law unchanged and adds
the constant $Bx$. The covariance of $\mathbf{R}$ is
$\Sigma_{YY} - B\Sigma_{XY}$. $\square$

Here "conditioning on $\mathbf{X} = x$" means a regular conditional
distribution given $\sigma(\mathbf{X})$, in the sense of the
Borel-Kolmogorov discussion: the kernel
$x \mapsto N(\mu_Y + B(x - \mu_X),\ \Sigma_{YY} - B\Sigma_{XY})$ is one
version, and it is the natural one because it is continuous in $x$. Any
other version agrees with it for $P_{\mathbf{X}}$-almost every $x$.

The proof never needs a density, so it covers the singular case the core
tier's definition was designed for. When $\Sigma_{XX}$ is invertible,
$B = \Sigma_{YX}\Sigma_{XX}^{-1}$ and the covariance is the Schur complement
$\Sigma_{YY} - \Sigma_{YX}\Sigma_{XX}^{-1}\Sigma_{XY}$.

**The precision matrix reads off conditional independence.** For an
invertible $\Sigma$ with $\Theta = \Sigma^{-1}$, the block-inversion formula
says the $(\mathbf{Y}, \mathbf{Y})$ block of $\Theta$ is the inverse of that
Schur complement:

$$\operatorname{Cov}(\mathbf{Y} \mid \mathbf{X}) = (\Theta_{YY})^{-1}$$

Take $\mathbf{Y} = (X_i, X_j)$ and $\mathbf{X}$ the other coordinates. A
$2 \times 2$ matrix has zero off-diagonal exactly when its inverse does, so
the conditional covariance of $X_i$ and $X_j$ given the rest is zero exactly
when $\Theta_{ij} = 0$. The conditional law is normal, so zero conditional
covariance is conditional independence:

$$X_i \perp X_j \mid \text{rest} \iff \Theta_{ij} = 0$$

The same algebra with $\mathbf{Y} = X_i$ alone gives the regression of one
coordinate on the others: $\mathbb{E}[X_i - \mu_i \mid \text{rest}] = -\sum_{j \ne i}(\Theta_{ij}/\Theta_{ii})(X_j - \mu_j)$,
with residual variance $1/\Theta_{ii}$.

**An example where covariance and precision disagree.** Take
$\Sigma_{ij} = \rho^{|i - j|}$ on three coordinates, the covariance of three
consecutive values of a stationary autoregression, with $\rho = 0.5$. Every
entry of $\Sigma$ is non-zero, and $\operatorname{Cov}(X_1, X_3) = 0.25$.
Its inverse is

$$\Theta = \frac{1}{1 - \rho^2}\begin{bmatrix} 1 & -\rho & 0 \\ -\rho & 1 + \rho^2 & -\rho \\ 0 & -\rho & 1 \end{bmatrix}$$

and $\Theta_{13} = 0$. The first and third values are correlated but
conditionally independent given the middle one: all their dependence
passes through $X_2$. The zero pattern of $\Theta$, not of $\Sigma$, is the
graph of a Gaussian graphical model, and estimating that pattern when the
dimension is large is the research tier's first problem.

## Change of variables in many dimensions

**Theorem.** Let $\mathbf{X}$ have density $f$ on an open set
$U \subset \mathbb{R}^k$, and let $g : U \to V$ be a bijection onto an open
set $V$, continuously differentiable with non-vanishing Jacobian
determinant. Then $\mathbf{Y} = g(\mathbf{X})$ has density
$f(g^{-1}(y))\,|\det Dg^{-1}(y)|$ on $V$. If $g$ is not injective but $U$
splits, up to a null set, into open pieces $U_1, \dots, U_m$ on each of
which it is, the density of $\mathbf{Y}$ is the sum of these terms over the
preimages of $y$, one from each piece that reaches $y$.

The proof is the change-of-variables theorem for Lebesgue integrals applied
to $P(\mathbf{Y} \in B) = \int_{g^{-1}(B)} f$. The conditions matter in a
specific way: at a point where $\det Dg = 0$, the inverse has an infinite
Jacobian, and the density of $\mathbf{Y}$ can blow up there even when $f$
is bounded. The map $x \mapsto x^2$ at 0 is the one-dimensional instance,
and it is why $\chi^2_1$ has a density that is infinite at the origin.

**Lemma (Dirichlet from gammas).** Let $G_1, \dots, G_k$ be independent with
$G_j \sim \text{Gamma}(a_j, 1)$, and set $S = \sum_j G_j$ and
$D_j = G_j/S$. Then $S \sim \text{Gamma}(\sum_j a_j, 1)$, the vector
$(D_1, \dots, D_{k-1})$ has the Dirichlet($a_1, \dots, a_k$) density
$\frac{\Gamma(\sum a_j)}{\prod\Gamma(a_j)}\prod_j d_j^{a_j - 1}$ on the
simplex, with $d_k = 1 - \sum_{j<k}d_j$, and $S$ is independent of the
proportions.

*Proof.* The inverse map is $g_j = s\,d_j$ for $j < k$ and
$g_k = s(1 - \sum_{j<k}d_j)$. Its Jacobian matrix has first column
$(d_1, \dots, d_k)$ and, for each $j < k$, a column equal to
$s(e_j - e_k)$. Adding every row to the last replaces the last row by
$(1, 0, \dots, 0)$, since the $d_j$ sum to 1 and the columns $s(e_j - e_k)$
sum to 0 down each column. Expanding along that row gives
$|\det| = s^{k-1}$. The joint density is therefore

$$\prod_{j=1}^k\frac{(s\,d_j)^{a_j - 1}e^{-s\,d_j}}{\Gamma(a_j)}\cdot s^{k-1} = \frac{s^{\sum a_j - 1}e^{-s}}{\Gamma(\sum a_j)}\cdot\frac{\Gamma(\sum a_j)}{\prod_j\Gamma(a_j)}\prod_{j=1}^k d_j^{a_j - 1}$$

which factors into a function of $s$ and a function of $(d_1, \dots, d_{k-1})$
on a product set. $\square$

The case $k = 2$ is the beta-gamma calculation of the undergraduate deep
page. The general case is how Dirichlet vectors are sampled in practice:
draw independent gammas and normalise. Its discrete analogue, that
independent Poisson counts conditioned on their total are multinomial, is
why [counts and categories](/book/20-counts-and-categories) can treat the
cells of a table as independent Poisson counts in a log-linear model and
still recover the multinomial analysis.

## Independence of the mean and variance characterises the normal

The core tier proved that a normal sample has $\bar X$ independent of
$S^2$ and remarked that this has no counterpart elsewhere. That remark is a
theorem.

**Theorem (Lukacs, 1942).** Let $X_1, \dots, X_n$, $n \ge 2$, be i.i.d. with
finite variance $\sigma^2 > 0$. If $\bar X$ and $S^2$ are independent, the
$X_i$ are normal.

*Proof.* Let $\varphi$ be the characteristic function of $X_1$ and
$W = \sum_j X_j$. Independence of $S^2$ from $W$ gives

$$\mathbb{E}\left[(n-1)S^2\,e^{itW}\right] = (n-1)\sigma^2\,\varphi(t)^n$$

Expand the left side using
$(n-1)S^2 = \frac{n-1}{n}\sum_j X_j^2 - \frac1n\sum_{j \ne k}X_jX_k$, and the
identities $\mathbb{E}[X_1^2e^{itX_1}] = -\varphi''(t)$ and
$\mathbb{E}[X_1e^{itX_1}] = -i\varphi'(t)$, both valid because the second
moment is finite. By independence across $j$,

$$\mathbb{E}\left[(n-1)S^2\,e^{itW}\right] = (n-1)\left[-\varphi''(t)\,\varphi(t)^{n-1} + \varphi'(t)^2\,\varphi(t)^{n-2}\right]$$

On an interval around 0 where $\varphi \ne 0$, divide by
$(n-1)\varphi(t)^n$:

$$-\frac{\varphi''}{\varphi} + \left(\frac{\varphi'}{\varphi}\right)^2 = \sigma^2, \qquad \text{that is,} \qquad (\log\varphi)'' = -\sigma^2$$

Integrate twice with $\log\varphi(0) = 0$ and $(\log\varphi)'(0) = i\mu$:
$\varphi(t) = \exp(i\mu t - \sigma^2t^2/2)$ on that interval. This function
never vanishes, so by continuity the maximal interval on which
$\varphi \ne 0$ is all of $\mathbb{R}$, and $\varphi$ is the normal
characteristic function everywhere. $\square$

The finite-variance assumption was later removed, starting with
[Kawata and Sakamoto (1949)](https://doi.org/10.2969/jmsj/00120111). The theorem belongs to a
family of characterisations: Cramér's theorem says that if $X + Y$ is normal
for independent $X$ and $Y$, both are normal, and the Darmois-Skitovich
theorem says that two linear forms in independent variables, both with
non-zero coefficients on some $X_j$, can be independent only if that $X_j$
is normal. Each one says that some algebraic property of the normal
family, used as a convenience in [sampling
distributions](/book/11-sampling-distributions), is in fact a definition of
it.

## Further reading

- [Durrett, Probability: Theory and Examples](https://services.math.duke.edu/~rtd/PTE/PTE5_011119.pdf).
  The chapter on martingales opens with conditional expectation defined and
  constructed as on this page, and the chapter on central limit theorems
  covers characteristic functions and the Cramér-Wold device.
- [MIT OCW 18.175 Theory of Probability](https://ocw.mit.edu/courses/18-175-theory-of-probability-spring-2014/).
  Lecture notes covering product measures, Fubini-Tonelli, and conditional
  expectation at the level of this page.
- [Lukacs, A characterization of the normal distribution](https://doi.org/10.1214/aoms/1177731647).
  The three-page original of the characteristic-function argument.
- [DasGupta, Probability for Statistics and Machine Learning](https://link.springer.com/book/10.1007/978-1-4419-9634-3).
  A graduate reference whose chapters on the multivariate normal,
  characteristic functions, and conditional distributions carry many
  worked exercises.
- [Keener, Theoretical Statistics](https://link.springer.com/book/10.1007/978-0-387-93839-4).
  A statistics-first treatment of conditional distributions and the
  multivariate normal, with measure-theoretic detail where it matters.
