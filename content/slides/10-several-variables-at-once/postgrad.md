---
title: Several variables at once
subtitle: Product measures, the multivariate normal, and the independence of the sample mean and variance
notes: |
  Welcome. The undergraduate tier used joint densities as given objects and swapped integrals freely. Today we justify those moves, define the multivariate normal so that it covers degenerate cases, and prove the theorem the next chapter rests on: for a normal sample, the sample mean and sample variance are independent.
---

# Introduction

Two loose ends, and the theorem they lead to.

Note:
This section names what the previous tier left unexamined, lists the prerequisites, and shows how the pieces fit together on the way to the main theorem.

### Two loose ends and a payoff {#loose-ends video=left-open book=s-what-you-already-know}

- **Loose end 1.** Every marginal and every $\mathbb{E}[XY]$ swapped integrals. What licenses that?
- **Loose end 2.** A multivariate normal with a singular $\Sigma$ has no density. What is it?
- **Payoff.** For a normal sample, $\bar X$ and $S^2$ are **independent**: the basis of exact $t$ results.

> [!QUESTION] Why should a practitioner care about measure theory here?
> The payoff fails outside the normal family, and only the proof shows where.

Note:
Frame the talk around three items. The first two are gaps: the undergraduate tier swapped integrals freely, and wrote the normal density without asking what happens when the covariance matrix can't be inverted. Both show up in practice, the second whenever variables are linear combinations of each other, such as shares that sum to one. The payoff is the independence of the sample mean and variance, which makes the t-test exact. Stress that rigour tells you where the result stops holding. Next, what you bring.

### What you already know {#already-know book=s-what-you-already-know}

- Joint densities, marginals by integration, conditionals by division.
- Independence as factorisation of the density, on a rectangular support.
- $\operatorname{Cov}(X, Y) = \mathbb{E}[XY] - \mu_X\mu_Y$; independence gives zero covariance, not conversely.
- $\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\operatorname{Cov}(X, Y)$.
- The Jacobian change-of-variables formula for one-to-one maps.

Note:
These are the undergraduate results we build on. The third bullet is the one to keep in mind, because the multivariate normal is the one family where the converse does hold, under the right hypothesis. The Jacobian formula returns in two dimensions for polar coordinates and in k dimensions later. Here is the plan.

### Roadmap {#roadmap}

```mermaid
flowchart LR
  F["Fubini–Tonelli"] --> E["Conditional expectation"]
  F --> D["MVN as affine image"]
  D --> P["Affine closure"]
  P --> Z["Zero covariance ⇒ independence, jointly"]
  Z --> C["Conditional normal"]
  E --> C
  P --> W["Whitening and Jacobians"]
  Z --> T["X̄ independent of S²"]
  W --> T
```

- Foundations first, then the normal family, then transformations, then the theorem.

Note:
Read the diagram left to right. Fubini and Tonelli underwrite every iterated integral, and conditional expectation makes conditioning on a null event precise. The affine definition of the multivariate normal makes closure under affine maps a one-line proof. Closure plus a characteristic function argument gives the result that zero covariance implies independence for jointly normal vectors. That result, plus orthogonal transformations, proves the main theorem. Let's start with foundations.

# Foundations

Product measures, iterated integrals, and what conditioning means.

Note:
Two subsections. The first justifies swapping the order of integration. The second makes conditional expectation precise and shows why conditioning on a probability-zero event needs care.

## Product measures and Fubini–Tonelli

### The product measure {#product-measure video=fubini book=s-product-measures-and-fubini-tonelli}

For independent $X, Y$ with laws $P_X, P_Y$, the joint law is the **product measure**:

$$(P_X \times P_Y)(A \times B) = P_X(A)\, P_Y(B)$$

- Defined on rectangles, then extended uniquely to the product $\sigma$-field.
- $f(x, y) = f_X(x) f_Y(y)$ is its density with respect to the product reference measure.

> [!KEY]
> Independence is a statement about the joint law: it is the product measure.

Note:
The product measure is the formal object behind the undergraduate factorisation. You specify it on measurable rectangles, where it multiplies, and the extension theorem gives a unique measure on the whole product sigma-field. The product density is then the density of this measure. Stress the key idea: independence is a property of the joint law, not of the marginals. Next, when iterated integrals against it can be swapped.

### Tonelli and Fubini {#tonelli-fubini video=fubini book=s-product-measures-and-fubini-tonelli}

- **Tonelli.** Non-negative measurable integrand: both orders agree, finite or infinite.
- **Fubini.** Signed or complex integrand: the orders agree if $\iint |h| < \infty$, such as $\mathbb{E}[|XY|] < \infty$.
- Every "integrate the other variable out" step is Tonelli on a non-negative density.

> [!QUESTION] Can Tonelli fail for a non-negative integrand?
> Yes, without $\sigma$-finiteness: Lebesgue against counting measure on $[0, 1]$ gives 1 and 0 for the diagonal. Probability measures are finite, so random variables are safe.

Note:
Tonelli covers non-negative integrands with no integrability condition, because a non-negative double integral can't hide a cancellation. Fubini covers signed integrands, at the cost of absolute integrability. Tonelli has a hypothesis people forget, sigma-finiteness. Pair Lebesgue measure with counting measure on an uncountable set, integrate the indicator of the diagonal, and the two orders give 1 and 0. Probability measures are finite, so the trap is harmless for random variables. Next, a signed example where Fubini's condition fails.

### When the orders disagree {#orders-disagree book=s-where-the-conditions-bite}

$$h(x, y) = \frac{x^2 - y^2}{(x^2 + y^2)^2} \quad \text{on } (0, 1)^2$$

- Inner integral over $y$: $\int_0^1 h\, dy = \dfrac{1}{1 + x^2}$, so one order gives $\pi/4$.
- By antisymmetry, the other order gives $-\pi/4$.
- Tonelli fails: $h$ changes sign. Fubini fails: $\iint |h| = \infty$.

Note:
Here is the concrete failure. The inner integral over y has a closed form, because x squared minus y squared over the square of x squared plus y squared is the y-derivative of y over x squared plus y squared. Integrating that gives one over one plus x squared, and then pi over 4. Swapping the roles of x and y flips the sign of h, so the other order gives minus pi over 4. Neither theorem applies: the integrand changes sign, and its absolute value has infinite integral near the origin. Next, conditioning.

## Conditional expectation

### Conditional expectation, defined {#cond-exp-def book=d-conditional-expectation-as-a-projection}

For $Y \in L^1$ and a sub-$\sigma$-field $\mathcal{G}$, $\mathbb{E}[Y \mid \mathcal{G}]$ is any $\mathcal{G}$-measurable integrable $Z$ with

$$\mathbb{E}[Z\,\mathbf{1}_G] = \mathbb{E}[Y\,\mathbf{1}_G] \quad \text{for every } G \in \mathcal{G}$$

- **Unique** almost surely: test with $G = \{Z > Z'\}$.
- A random variable defined up to a null set, not a pointwise function.

Note:
This is the general definition. The conditional expectation is a G-measurable random variable that has the same averages as Y over every event in G. Uniqueness takes one line: if two candidates exist, take the event where one exceeds the other; its defining identity forces it to have probability zero. Stress the last bullet: conditional expectation is only defined up to null sets. That detail drives the paradox two slides on. Next, existence.

### Existence by projection {#projection book=d-conditional-expectation-as-a-projection}

- For $Y \in L^2$: $\mathbb{E}[Y \mid \mathcal{G}]$ is the orthogonal projection onto the closed subspace $L^2(\mathcal{G})$.
- Orthogonality with $W = \mathbf{1}_G$ gives the defining identity.
- Extend to $L^1$ by truncation and monotone convergence, or by Radon–Nikodym.
- **Tower**, **taking out what is known**, and **Doob–Dynkin** follow in a line each.

> [!QUESTION] Is this why the conditional mean is the best predictor?
> Yes. The projection is the closest point of $L^2(\mathcal{G})$ to $Y$, which is minimal mean squared error.

Note:
For square-integrable Y, the conditional expectation is a projection in Hilbert space. Orthogonality of the residual to every G-measurable W, and in particular to indicators, is exactly the defining identity. Truncation extends this to integrable Y. The standard properties drop out: the tower property is projecting onto a big subspace then a small one. Doob-Dynkin says a sigma of X measurable variable is a Borel function of X, which recovers the undergraduate formula as one version. Next, why "one version" matters.

### The Borel–Kolmogorov paradox {#borel-kolmogorov book=d-two-measure-theoretic-traps}

$X, Y$ independent Uniform(0, 1). Find $\mathbb{E}[X \mid X = Y]$.

```mermaid
xychart-beta
  title "Conditional density of X on the diagonal"
  x-axis "x" [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]
  y-axis "density" 0 --> 2
  line [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
  line [0, 0.2, 0.4, 0.6, 0.8, 1, 1.2, 1.4, 1.6, 1.8, 2]
```

- Via $D = Y - X = 0$: uniform, mean $1/2$. Via $Q = Y/X = 1$: density $2x$, mean $2/3$.

Note:
Condition on the same null event two ways. Written as D equals zero, the Jacobian is 1 and the conditional density of X is flat, mean one half. Written as Q equals one, the Jacobian is x and the density is 2x, mean two thirds. Both are correct: they are versions of conditional expectations given different sigma-fields that happen to meet on a null set. A simulation of ten million points confirms 0.50 and 0.67. The strip around the diagonal has constant width in one case and width proportional to x in the other. Next, the multivariate normal.

# The multivariate normal

A definition that survives singular covariance matrices.

Note:
Two subsections: the definition and why the density formula can't serve as one, then the properties that follow almost for free.

## Definition

### The affine definition {#mvn-def video=mvn-def book=s-the-multivariate-normal}

$\mathbf{X}$ on $\mathbb{R}^k$ is $N(\mu, \Sigma)$ when

$$\mathbf{X} = \mu + A\mathbf{Z}, \qquad \mathbf{Z} = (Z_1, \dots, Z_m) \text{ i.i.d. } N(0, 1), \qquad AA^\top = \Sigma$$

- Equivalent: $\varphi(t) = \exp\!\big(it^\top\mu - \tfrac12 t^\top\Sigma t\big)$.
- Any $k \times m$ matrix $A$ is allowed, including rank-deficient ones.

Note:
Define the multivariate normal as an affine image of independent standard normals. The matrix A can be any k by m matrix with A A transpose equal to Sigma, so many A's give the same distribution. The characteristic function definition is equivalent and depends only on mu and Sigma. The point of both is that they never invert Sigma, so a rank-deficient A is fine. Next, what that buys.

### Singular $\Sigma$: no density, still normal {#singular video=singular book=s-the-multivariate-normal}

- If $A$ is not full rank, $\mathbf{X}$ lives on a lower-dimensional affine subspace.
- It has no density with respect to Lebesgue measure on $\mathbb{R}^k$.
- The formula with $|\Sigma|^{-1/2}$ and $\Sigma^{-1}$ is the invertible special case only.

> [!QUESTION] Where does a singular $\Sigma$ show up in practice?
> Whenever coordinates are linearly tied: shares that sum to 1, or residuals from a fitted regression.

Note:
When the covariance is singular, the vector lies on a line or plane inside the full space. There is no density with respect to area or volume, so the familiar formula with the inverse and determinant doesn't exist; it isn't a numerical inconvenience. The affine definition still describes the law exactly. The question gives two common sources: compositional data where proportions sum to one, and regression residuals, which satisfy linear constraints. Next, the properties.

## Properties

### Affine images stay normal {#affine video=affine book=s-the-multivariate-normal}

$$\mathbf{X} \sim N(\mu, \Sigma) \implies B\mathbf{X} + c \sim N(B\mu + c,\ B\Sigma B^\top)$$

- Proof: $B\mathbf{X} + c = (B\mu + c) + (BA)\mathbf{Z}$, again an affine image of $\mathbf{Z}$.
- Marginals are normal: selecting coordinates is a selection matrix.
- Sums, differences, and contrasts of normal coordinates are normal.

Note:
This is why the affine definition is the right one: closure under affine maps is a one-line proof. Substitute and regroup, and you have another affine image of the same standard normal vector. Marginals follow because picking out coordinates is multiplication by a selection matrix. Every linear statistic of a normal sample, including the sample mean, is therefore normal. Next, the tools for independence.

### Characteristic-function tools {#cf-tools book=d-characteristic-functions-and-the-cram-r-wold-device}

- **Lemma 1.** Blocks $\mathbf{X}_1, \mathbf{X}_2$ are independent iff $\varphi_{\mathbf{X}}(s, t) = \varphi_{\mathbf{X}_1}(s)\,\varphi_{\mathbf{X}_2}(t)$.
- Proof: the product measure has that characteristic function by Fubini; uniqueness does the rest.
- **Lemma 2 (Cramér–Wold).** The laws of all projections $t^\top\mathbf{X}$ determine the law of $\mathbf{X}$.
- **Corollary.** $\mathbf{X}$ is multivariate normal iff every $t^\top\mathbf{X}$ is univariate normal.

Note:
Two lemmas carry the theory. Lemma 1: independence of blocks is equivalent to the joint characteristic function splitting into a product. One direction is the expectation of a product of independent bounded variables. The other uses Fubini to compute the product measure's characteristic function, then uniqueness. Lemma 2: the characteristic function at t is the characteristic function of the projection t transpose X evaluated at 1. The corollary is a working test for joint normality. Next, the headline property.

### Zero covariance is independence, jointly {#zero-cov video=zero-cov book=s-the-multivariate-normal}

If $\mathbf{X} \sim N(\mu, \Sigma)$ and $\Sigma$ is block-diagonal, the blocks are independent.

- Block-diagonal $\Sigma$ splits $t^\top\Sigma t$, so $\varphi$ factors into the blocks.
- Lemma 1 turns the factorisation into independence.
- The hypothesis is **joint** normality of the whole vector.

> [!WARNING]
> Each coordinate being normal is not enough. The next slide shows why.

Note:
With a block-diagonal covariance, the quadratic form in the exponent of the characteristic function splits into one piece per block, so the characteristic function is a product. Lemma 1 converts that product into independence. This is the one family where zero covariance implies independence. Stress the warning: the hypothesis is that the whole vector is jointly normal, and people routinely check only the marginals. Here is the counterexample.

### Normal marginals are not enough {#marginal-not-joint video=zero-cov book=s-where-the-conditions-bite}

$X \sim N(0, 1)$, independent sign $W = \pm 1$, and $Y = WX$.

- $Y \sim N(0, 1)$ and $\operatorname{Cov}(X, Y) = \mathbb{E}[W]\,\mathbb{E}[X^2] = 0$.
- Yet $|Y| = |X|$: strongly dependent.
- $X + Y = X(1 + W)$ equals 0 with probability $\tfrac12$: an atom, so not normal.
- By the corollary, $(X, Y)$ is not jointly normal. No contradiction.

> [!QUESTION] Does this matter in finance or risk?
> Yes. Normal marginals glued with the wrong dependence understate joint extremes; copulas make the gluing explicit.

Note:
Here is the standard counterexample. Y is X with a random sign, so Y is standard normal and the covariance is zero, yet the absolute values match exactly. The Cramer-Wold corollary turns this into a proof that the pair isn't jointly normal: X plus Y is zero half the time, and a normal with positive variance has no atom. The question links to practice: modelling each risk factor as normal says nothing about how they fail together, which is what copulas, in the research tier, address. Next, conditional distributions.

### The conditional normal {#conditional-normal video=conditionals book=s-the-multivariate-normal}

$(\mathbf{Y}, \mathbf{X})$ jointly normal, $\Sigma_{XX}$ invertible. Then $\mathbf{Y} \mid \mathbf{X} = x$ is normal with

$$\mathbb{E}[\mathbf{Y} \mid \mathbf{X} = x] = \mu_Y + \Sigma_{YX}\Sigma_{XX}^{-1}(x - \mu_X)$$

$$\operatorname{Cov}(\mathbf{Y} \mid \mathbf{X} = x) = \Sigma_{YY} - \Sigma_{YX}\Sigma_{XX}^{-1}\Sigma_{XY}$$

- Mean linear in $x$; covariance, the Schur complement, free of $x$.

Note:
The conditional distribution of one block given another is normal, with a mean that is linear in x and a covariance that doesn't depend on x at all. The covariance is the Schur complement of Sigma X X. This is the engine of Kalman filtering, Gaussian process regression, and imputation under normality. A Moore-Penrose inverse in place of the ordinary inverse gives the same result without assuming invertibility. Next, the proof idea.

### Proof idea: split off the residual {#conditional-proof book=d-the-conditional-normal-and-the-precision-matrix}

Let $B = \Sigma_{YX}\Sigma_{XX}^{-1}$ and $\mathbf{R} = \mathbf{Y} - B\mathbf{X}$.

- $\operatorname{Cov}(\mathbf{R}, \mathbf{X}) = \Sigma_{YX} - B\Sigma_{XX} = 0$.
- $(\mathbf{R}, \mathbf{X})$ is an affine image of a normal vector, so jointly normal; zero covariance gives independence.
- $\mathbf{Y} = \mathbf{R} + B\mathbf{X}$: given $\mathbf{X} = x$, add the constant $Bx$ to $\mathbf{R}$.

> [!QUESTION] Which normal property makes the mean linear?
> Closure under affine maps: conditioning is realised as an affine transformation of the joint vector.

Note:
The proof never touches a density. Define the residual from regressing Y on X with the population coefficient B. Its covariance with X vanishes by construction. The pair of residual and X is an affine image of the original vector, so it is jointly normal, and zero covariance makes the residual independent of X. Then Y is an independent residual plus a linear function of X, and conditioning only shifts the residual by B x. Next, the inverse of Sigma.

### The precision matrix reads conditional independence {#precision book=d-the-conditional-normal-and-the-precision-matrix}

$\Theta = \Sigma^{-1}$: $X_i \perp X_j \mid \text{rest} \iff \Theta_{ij} = 0$. Example: $\Sigma_{ij} = 0.5^{|i - j|}$ on three coordinates.

```mermaid
flowchart LR
  X1["X₁"] ---|"Θ₁₂ = −0.67"| X2["X₂"]
  X2 ---|"Θ₂₃ = −0.67"| X3["X₃"]
```

- $\operatorname{Cov}(X_1, X_3) = 0.25$, yet $\Theta_{13} = 0$.
- All dependence between $X_1$ and $X_3$ passes through $X_2$.

Note:
The block-inversion formula says the inverse of the conditional covariance of a pair, given the rest, is the corresponding block of the precision matrix. A two by two matrix has zero off-diagonal exactly when its inverse does, so a zero in Theta means conditional independence. The autoregressive example makes it concrete: every covariance is non-zero, but Theta one three is zero, so the first and third values are independent given the middle one. The graph of non-zero precision entries is a Gaussian graphical model. Next, transformations.

# Transformations

Whitening, polar coordinates, and Jacobians in many dimensions.

Note:
Three slides on transformations: whitening, the polar-coordinate Jacobian behind Box-Muller, and the general change-of-variables theorem with its conditions.

### Spectral decomposition and whitening {#whitening video=whitening book=s-spectral-decomposition-whitening-and-a-jacobian-in-two-dimensions}

$$\Sigma = Q\Lambda Q^\top, \qquad \mathbf{Z} = \Sigma^{-1/2}(\mathbf{X} - \mu), \quad \Sigma^{-1/2} = Q\Lambda^{-1/2}Q^\top$$

- $Q$ orthogonal, $\Lambda$ diagonal and non-negative.
- For invertible $\Sigma$, whitening turns any $N(\mu, \Sigma)$ into $N(0, I)$ by an affine map.
- Prove a result for $N(0, I)$, then transport it by affine closure.

Note:
Every covariance matrix has a spectral decomposition with orthogonal Q and non-negative diagonal Lambda. When Sigma is invertible, the inverse square root defines the whitening transform, which maps any normal vector to a standard one. Stress the proof strategy in the last bullet: reduce to independent standard normals, where calculations are easy, then use affine closure to carry the result back. Next, a Jacobian in two dimensions.

### Polar coordinates and Box–Muller {#polar book=s-spectral-decomposition-whitening-and-a-jacobian-in-two-dimensions}

$Z_1, Z_2$ i.i.d. $N(0, 1)$; $dz_1\, dz_2 = r\, dr\, d\theta$, so $f(r, \theta) = \tfrac{1}{2\pi} e^{-r^2/2}\, r$.

```mermaid
flowchart LR
  U["Two independent uniforms"] --> T["Θ uniform on 0 to 2π"]
  U --> R["R² exponential, rate ½, that is χ²₂"]
  T --> Z["Z₁ = R cos Θ, Z₂ = R sin Θ"]
  R --> Z
```

- The density factors: $R \perp \Theta$, $\Theta$ uniform, $R^2 \sim \chi^2_2$.

Note:
Switch two independent standard normals to polar coordinates. The Jacobian contributes a factor r, and the joint density factors into a function of r times the constant one over two pi. So the radius and angle are independent, the angle is uniform, and substituting s equals r squared shows R squared is exponential with rate one half, which is chi-squared with two degrees of freedom. Read in reverse, the diagram is the Box-Muller method for generating normals from uniforms. Next, the general theorem.

### Change of variables in $k$ dimensions {#change-of-variables book=d-change-of-variables-in-many-dimensions}

$g: U \to V$ a $C^1$ bijection of open sets with non-vanishing Jacobian. Then $\mathbf{Y} = g(\mathbf{X})$ has density

$$f_{\mathbf{Y}}(y) = f\big(g^{-1}(y)\big)\,\big|\det Dg^{-1}(y)\big|$$

- Not injective: split $U$ into pieces where $g$ is, and sum over preimages.
- Where $\det Dg = 0$, the density of $\mathbf{Y}$ can blow up: $x \mapsto x^2$ makes the $\chi^2_1$ density infinite at 0.

Note:
This is the general theorem. The conditions matter: open sets, continuously differentiable, bijective, and a Jacobian that never vanishes. Non-injective maps are handled by splitting the domain and summing contributions from each preimage. Where the Jacobian vanishes, the inverse has an infinite Jacobian, and the transformed density can be unbounded even when the original is bounded. Squaring a standard normal is the one-dimensional case. Next, the payoff.

# The payoff: $\bar X$ and $S^2$

Independence of the sample mean and sample variance for a normal sample.

Note:
This section proves the theorem the next chapter needs, then shows that it characterises the normal family, and finishes with where each condition bites.

### Set-up: rotate the sample {#rotate video=sum-of-squares book=s-independence-of-the-sample-mean-and-sample-variance}

$X_1, \dots, X_n$ i.i.d. $N(\mu, \sigma^2)$. Standardise: $Z_i = (X_i - \mu)/\sigma$, so $\mathbf{Z} \sim N(0, I)$.

- Choose an orthogonal $O$ with first row $(1/\sqrt n, \dots, 1/\sqrt n)$.
- Set $\mathbf{Y} = O\mathbf{Z}$.
- Then $Y_1 = \sqrt n\,\bar Z = \sqrt n\,(\bar X - \mu)/\sigma$.

> [!QUESTION] Does such an $O$ always exist?
> Yes. Extend the unit vector $(1, \dots, 1)/\sqrt n$ to an orthonormal basis by Gram–Schmidt; Helmert's matrix is one explicit choice.

Note:
Standardise the sample so it is a standard normal vector. Pick an orthogonal matrix whose first row is the constant unit vector. Then the first coordinate of the rotated vector is root n times the standardised sample mean. The question comes up every time: such a matrix always exists, since any unit vector extends to an orthonormal basis, and the Helmert matrix writes one down explicitly. Next, the step that does all the work.

### Orthogonality does two jobs {#two-jobs video=mean-var-indep book=s-independence-of-the-sample-mean-and-sample-variance}

```mermaid
flowchart TD
  O["O orthogonal"] --> A["Cov(Y) = O I Oᵀ = I"]
  O --> B["Length preserved: Σ Yᵢ² = Σ Zᵢ²"]
  A --> C["Y jointly normal, diagonal Σ ⇒ Y₁, …, Yₙ independent"]
  B --> D["Σ from i = 2 of Yᵢ² = (n − 1)S² / σ²"]
  C --> E["X̄ depends on Y₁; S² on Y₂, …, Yₙ ⇒ independent"]
  D --> E
```

Note:
This is the heart of the proof. Orthogonality is used twice, for two different purposes. First, the covariance of Y is O times the identity times O transpose, which is the identity; Y is a linear image of a normal vector, so it is jointly normal with diagonal covariance, and its coordinates are independent by the zero-covariance theorem. Second, orthogonal maps preserve length, which turns the sum of the last n minus one squared coordinates into the scaled sample variance. The next slide checks that algebra.

### The algebra {#algebra video=sum-of-squares book=s-independence-of-the-sample-mean-and-sample-variance}

$$\sum_{i=2}^n Y_i^2 = \sum_{i=1}^n Z_i^2 - Y_1^2 = \sum_i \left(\frac{X_i - \mu}{\sigma}\right)^2 - n\left(\frac{\bar X - \mu}{\sigma}\right)^2 = \frac{(n-1)S^2}{\sigma^2}$$

- Last step: $\sum_i (X_i - \mu)^2 - n(\bar X - \mu)^2 = \sum_i (X_i - \bar X)^2$.
- $\bar X$ is a function of $Y_1$; $S^2$ is a function of $Y_2, \dots, Y_n$.
- So $\bar X \perp S^2$, and $(n - 1)S^2/\sigma^2 \sim \chi^2_{n-1}$ as a bonus.

Note:
Subtract the first squared coordinate from the total squared length. The total is the sum of squared standardised deviations from mu, and Y one squared is n times the squared standardised distance of the sample mean from mu. The classical decomposition of squared deviations finishes the job. Now the sample mean depends only on Y one and the sample variance only on the other coordinates, which are independent of Y one. As a bonus, a sum of n minus one independent squared standard normals is chi-squared with n minus one degrees of freedom. Next, the converse.

### Lukacs: the converse characterises the normal {#lukacs book=d-independence-of-the-mean-and-variance-characterises-the-normal}

**Theorem (Lukacs, 1942).** $X_1, \dots, X_n$ i.i.d., $n \ge 2$, finite $\sigma^2 > 0$. If $\bar X \perp S^2$, the $X_i$ are normal.

- Independence gives $\mathbb{E}[(n-1)S^2 e^{itW}] = (n-1)\sigma^2\varphi(t)^n$, with $W = \sum X_j$.
- Expanding the left side yields $(\log\varphi)'' = -\sigma^2$ near 0.
- Integrate twice: $\varphi(t) = \exp(i\mu t - \sigma^2 t^2/2)$, which never vanishes, so it holds on all of $\mathbb{R}$.

Note:
The independence we proved is not a convenience of the normal; it defines it. Lukacs's proof writes the independence as an identity between characteristic functions, expands S squared into squares and cross products, and uses the derivatives of phi to express each term. Dividing through gives a second-order differential equation for log phi with constant right side. Integrating twice gives the normal characteristic function, and since it never vanishes, continuity extends it everywhere. Next, all the places the conditions bite.

### Where the conditions bite {#conditions video=conditions book=s-where-the-conditions-bite}

| Condition | Fails when | Consequence |
|---|---|---|
| Joint normality | $Y = WX$ | Zero covariance, still dependent |
| $\iint \lvert h \rvert < \infty$ | $(x^2 - y^2)/(x^2 + y^2)^2$ | Orders give $\pm\pi/4$ |
| Invertible $\Sigma$ | Linear ties | No density; use the affine definition |
| Normal population | Skewed data | $\operatorname{Cov}(\bar X, S^2) = \mu_3/n \ne 0$ |

> [!QUESTION] How badly does a skewed population break it?
> Exponential(1) has $\mu_3 = 2$, so with $n = 10$, $\operatorname{Cov}(\bar X, S^2) = 0.2$, and exact $t$ results no longer hold.

Note:
This table gathers the failures. Joint normality, not marginal normality, is what the zero-covariance theorem needs. Fubini needs absolute integrability. A singular covariance has no density, so the affine definition is the only correct one. And for a non-normal population with finite fourth moment, the covariance of the sample mean and variance is the third central moment over n. Even when that is zero, the two are generally dependent. The question puts a number on it for a right-skewed population. Let's summarise.

# Summary

The theorems to keep, and where they lead.

Note:
Three closing slides: the key results, a guide to which tool settles which question, and what comes next.

### Key results {#key-results video=where-next}

- Tonelli for non-negative integrands; Fubini with absolute integrability.
- Conditional expectation is an $L^2$ projection, unique up to null sets.
- MVN is $\mu + A\mathbf{Z}$: singular $\Sigma$ allowed, closed under affine maps.
- Jointly normal and block-diagonal $\Sigma$ means independent blocks.
- Conditionals: linear mean, Schur-complement covariance; zeros of $\Theta$ give conditional independence.
- Normal sample: $\bar X \perp S^2$, and by Lukacs only for the normal.

Note:
Six results, in the order we met them. The first two are foundations: when iterated integrals can be swapped, and what conditioning means. The next three are the multivariate normal toolkit, all resting on the affine definition. The last is the payoff, with its converse showing the result belongs to the normal family alone. Next, a guide for applying them.

### Which tool settles which question {#which-tool}

```mermaid
flowchart TD
  Q["What do you need?"] --> S["Swap an iterated integral"]
  Q --> I["Show independence"]
  Q --> D["Distribution of a transformed vector"]
  S --> S1["Non-negative: Tonelli. Signed: check absolute integrability, then Fubini"]
  I --> I1["Jointly normal? Check Σ is block-diagonal. Otherwise factor the characteristic function"]
  D --> D1["Affine: closure. Smooth bijection: Jacobian. Normal sample: rotate"]
```

> [!TIP]
> Before quoting "uncorrelated, so independent", prove joint normality with Cramér–Wold.

Note:
Here is a decision guide. To swap integrals, check the sign first: non-negative means Tonelli, signed means verify absolute integrability for Fubini. To show independence, joint normality reduces the question to the covariance matrix; otherwise work with the characteristic function. For the distribution of a transformed vector, affine maps use closure, smooth bijections use the Jacobian, and statistics of a normal sample often yield to a rotation. Last slide: what comes next.

### What's next {#whats-next video=where-next book=s-stepping-up}

- A statistic is a function of many random variables, so it has a distribution.
- The next chapter, **sampling distributions**, uses $\bar X \perp S^2$ to derive the exact $t$ and $\chi^2$ results.
- The research tier lets the dimension grow, where $\Sigma$ outruns the data, and turns to copulas and graphical models.

Note:
Close by pointing forward. The sample mean and variance are functions of many random variables, and today's theorem says that for normal data they are independent. The next chapter builds the t and chi-squared sampling distributions from exactly that fact. The research tier asks what happens when the dimension is comparable to the sample size, where estimating Sigma is the hard part and the precision matrix's zero pattern becomes the target. Thank the room and take questions.
