---
title: Correlation
subtitle: Covariance as geometry, and where a linear summary of dependence stops
notes: |
  The undergraduate tier proved that rho lies between minus one and one, and found a variable fully determined by another with zero correlation. Today we give both facts a home. Covariance is an inner product, correlation is a cosine, and the failures of correlation as a summary of dependence share one structure once you see the geometry.
---

# Introduction

Note:
The introduction sets out why the framework matters at work, what we carry over from the undergraduate tier, and the route through the session.

### Why the geometry pays off {#hook}

- Cosine similarity between embeddings is a correlation in disguise
- A risk model fills a covariance matrix; can any symmetric table of correlations be one?
- Two features show $\rho = 0$; can you drop one as unrelated?
- Each question needs more than a formula: it needs a framework

> [!KEY]
> Covariance is an inner product, correlation is a cosine, and the limits of $\rho$ follow from that.

Note:
Open with three questions from practice. Embedding similarity in machine learning is a normalised inner product. Covariance matrices sit inside every portfolio and every Gaussian model, and not every table of numbers qualifies. And zero correlation is routinely misread as independence. By the end of the session each of these has a precise answer.

### What you already know {#what-you-know video=known book=s-what-you-already-know}

- $\rho(X,Y) = \operatorname{Cov}(X,Y)/(\sigma_X\sigma_Y)$ for finite, positive variances
- $|\rho| \le 1$, with equality exactly when $Y$ is affine in $X$ almost surely
- Independence implies $\rho = 0$; $X \sim N(0,1)$, $Y = X^2$ shows the converse fails
- $\operatorname{Var}(X+Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\operatorname{Cov}(X,Y)$

> [!QUESTION] What was left unexplained?
> Why a discriminant proves the bound, and why the $X^2$ counterexample keeps recurring.

Note:
Recap the four facts from the undergraduate tier. The bound came from the discriminant of a quadratic, which worked but looked like a trick. The counterexample showed correlation misses curved dependence, without saying when zero correlation would be enough. Both gaps close in the first half of today's session.

### The road ahead {#roadmap}

```mermaid
flowchart LR
  A["Inner product and cosine"] --> B["Covariance matrix"]
  B --> C["Bivariate normal"]
  C --> D["Beyond linearity"]
  D --> E["Copulas"]
  E --> F["Partial correlation"]
  F --> G["Conditions"]
```

Note:
We build the geometry first, extend it to a matrix of covariances, then ask when zero correlation means independence. That leads to measures that see beyond linearity and to copulas, which separate dependence from marginal shape. Partial correlation and graphical models come last, followed by the places where each result's conditions bite.

# Covariance as geometry

Note:
This section turns covariance into an inner product on a space of random variables. Once that is in place, the bound on rho is a fact about angles.

## The inner product


### A vector space of random variables {#l2-space video=inner-product book=s-covariance-as-an-inner-product}

Fix a probability space. Let $L^2_0$ be the random variables $U$ with

$$\mathbb{E}[U] = 0, \qquad \mathbb{E}[U^2] < \infty,$$

identifying variables that agree with probability 1.

- Sums and scalar multiples stay mean-zero and square-integrable
- So $L^2_0$ is a vector space

Note:
The objects are random variables, not numbers. Centring puts every variable at mean zero, and finite second moments keep everything square-integrable. Closure under addition and scaling follows from linearity of expectation and the inequality that the square of a sum is at most twice the sum of squares. The identification of almost-surely equal variables matters on the next slide.

### Covariance is an inner product {#inner-product book=s-covariance-as-an-inner-product}

$$\langle U, V \rangle = \mathbb{E}[UV], \qquad \lVert U \rVert = \sqrt{\operatorname{Var}(U)}$$

- Bilinear and symmetric, by linearity of expectation
- $\langle U, U \rangle = \operatorname{Var}(U) \ge 0$, with equality only when $U = 0$ almost surely

> [!QUESTION] Why identify variables that agree almost surely?
> Otherwise a non-zero variable could have zero norm, and positive definiteness, an inner-product axiom, would fail.

Note:
Check the axioms one by one. Bilinearity and symmetry come straight from linearity of expectation. Positive semi-definiteness holds because a variance can't be negative. Definiteness needs the identification: a variable that is zero except on a null set has zero variance, and we treat it as the zero vector. With the axioms checked, every theorem about inner product spaces applies.

### Correlation is a cosine {#as-cosine video=as-cosine book=s-covariance-as-an-inner-product}

Centre $U = X - \mu_X$, $V = Y - \mu_Y$: $\rho(X,Y) = \dfrac{\langle U, V \rangle}{\lVert U \rVert \lVert V \rVert} = \cos\theta$

```mermaid
xychart-beta
  title "Angle between centred X and Y"
  x-axis "ρ" [-1, -0.8, -0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6, 0.8, 1]
  y-axis "θ in degrees" 0 --> 180
  line [180, 143.1, 126.9, 113.6, 101.5, 90, 78.5, 66.4, 53.1, 36.9, 0]
```

Note:
The ratio of an inner product to the product of norms is the cosine of the angle between two vectors. So rho is the cosine of the angle between the centred variables. Uncorrelated means orthogonal, ninety degrees. A correlation of zero point six is an angle of about fifty-three degrees. Perfect correlation is zero or one hundred and eighty degrees, the vectors lying on one line.

### Cauchy-Schwarz is about angles {#cauchy-schwarz book=s-covariance-as-an-inner-product}

- $|\langle U,V\rangle| \le \lVert U\rVert \lVert V\rVert$ holds in every inner product space
- Same discriminant proof, run once from the axioms
- So $|\rho| \le 1$ is the fact that a cosine can't exceed 1
- Equality: $U$ and $V$ parallel, so $Y$ is affine in $X$

> [!QUESTION] Is the sample r a cosine too?
> Yes. Stack centred data into vectors in $\mathbb{R}^n$; $r$ is the cosine of the angle between them.

Note:
The undergraduate proof was this theorem in a particular space. Nothing about randomness was used beyond the axioms. Equality in Cauchy-Schwarz means the vectors are parallel, which is the affine relationship found earlier by a different route. The sample coefficient is the same object in a finite-dimensional space, the dot product of centred data vectors.

## The covariance matrix

### The covariance matrix is positive semi-definite {#cov-matrix video=cov-matrix book=s-the-covariance-matrix-as-an-operator}

$$\Sigma = \mathbb{E}\big[(\mathbf{X}-\boldsymbol{\mu})(\mathbf{X}-\boldsymbol{\mu})^\top\big], \qquad \Sigma_{ij} = \operatorname{Cov}(X_i,X_j)$$

$$\mathbf{a}^\top \Sigma \mathbf{a} = \operatorname{Var}(\mathbf{a}^\top \mathbf{X}) \ge 0 \quad \text{for every } \mathbf{a} \in \mathbb{R}^p$$

- Symmetric by construction; all eigenvalues non-negative
- The multivariate form of $|\rho| \le 1$

Note:
Stack every pairwise covariance into a matrix. It is symmetric because covariance is. The key line is the quadratic form: a transpose Sigma a is the variance of a linear combination of the coordinates, and a variance can't be negative. A negative eigenvalue with eigenvector a would make that variance negative, so all eigenvalues are non-negative. The two-by-two case is the scalar bound.

### Can any table of correlations be a correlation matrix? {#psd-check book=d-lemmas-on-correlation-matrices}

| Matrix | Off-diagonal entries | Eigenvalues | Valid? |
|---|---|---|---|
| $2 \times 2$ | $0.6$ | $1.6,\ 0.4$ | Yes |
| $3 \times 3$ | $\rho_{12} = \rho_{13} = 0.9$, $\rho_{23} = -0.9$ | $1.9,\ 1.9,\ -0.8$ | No |

> [!QUESTION] How does an invalid matrix arise in practice?
> Estimating each pair from different subsets of data, or editing entries by hand. Check the eigenvalues before using it.

Note:
The two-by-two matrix with zero point six off the diagonal has eigenvalues one point six and zero point four, both positive. The three-by-three table looks harmless entry by entry, but if X one is strongly tied to both X two and X three, those two can't be strongly opposed. Its smallest eigenvalue is minus zero point eight, so no random vector has these correlations. Correlation is not free to take any pattern.

# Beyond the Gaussian

Note:
The Gaussian family is the one place zero correlation upgrades to independence. This section proves it, then meets measures that see beyond linearity, and copulas.

## When zero correlation means independence


### The bivariate normal theorem {#bivariate-normal video=bivariate-normal book=s-correlation-under-the-bivariate-normal}

**Theorem.** If $(X,Y)$ is bivariate normal, $X$ and $Y$ are independent if and only if $\rho = 0$.

For standardised variables the density is

$$f(x,y) = \frac{1}{2\pi\sqrt{1-\rho^2}}\exp\!\left(-\frac{x^2 - 2\rho xy + y^2}{2(1-\rho^2)}\right)$$

- The only cross term, $-2\rho xy$, is proportional to $\rho$

Note:
State the theorem, then look at the exponent. It is a quadratic form, and the one term that mixes x and y carries a factor of rho. That single observation drives the proof on the next slide. The reverse direction, independence implying zero correlation, holds for any distribution.

### Why it works, and why only here {#factorise book=s-correlation-under-the-bivariate-normal}

```mermaid
flowchart TD
  I["Independent"] -->|"any distribution"| Z["ρ = 0"]
  Z -->|"jointly normal: density factors"| I
  Z -.->|"in general: no"| D["Dependent, as Y = X²"]
```

At $\rho = 0$: $f(x,y) = \phi(x)\,\phi(y)$.

> [!QUESTION] Are normal marginals enough?
> No. The theorem needs joint normality; $X$ and $X^2$ aren't jointly normal.

Note:
With rho zero the exponent splits into a term in x alone plus a term in y alone, so the density factors into two standard normal densities. That is independence. The factorisation is special to the exponential-quadratic form, so no general argument carries it over. The counterexample doesn't contradict the theorem; its hypothesis fails. Treat zero correlation as independence only when joint normality is independently justified.

## Dependence beyond linearity

### Mutual information {#mutual-information video=beyond book=s-dependence-beyond-linearity}

$$I(X;Y) = \mathbb{E}\left[\log\frac{p(X,Y)}{p(X)\,p(Y)}\right]$$

- $I(X;Y) = 0$ exactly when $X$ and $Y$ are independent
- Invariant under any invertible transform of $X$ or $Y$ alone
- Price: a functional of the joint density, hard to estimate from a sample
- No fixed upper bound comparable to $[-1, 1]$ to calibrate a value

Note:
Mutual information measures how far the joint density is from the product of the marginals. It sees every kind of dependence, including Y equals X squared, and it doesn't care about invertible relabelling of either variable. The cost is estimation: you need the joint density, and that is far harder to estimate than a covariance, especially as dimension grows.

### Distance correlation and MIC {#dcor-mic book=s-dependence-beyond-linearity}

- **Distance correlation** (Székely, Rizzo, Bakirov, 2007): built from pairwise distances
- $\operatorname{dCor}(X,Y) = 0$ if and only if independent, in any dimension
- Price: $O(n^2)$ computation; a non-zero value has no simple reading
- **MIC** (Reshef and colleagues, 2011): best grid partition of the scatter plot, scaled to $[0,1]$
- Price: a heuristic without clean sampling theory; later work questions its power

Note:
Distance correlation has the defining property we want: zero exactly under independence, for any form of dependence and any dimension. It costs order n squared to compute directly. The maximal information coefficient aims for an interpretable scale, near one for any clean functional pattern, but it is a heuristic rather than a population quantity. Here is the comparison side by side.

### Four measures compared {#compare-measures book=s-dependence-beyond-linearity}

| Measure | Zero iff independent? | Catches $Y = X^2$? | Main price |
|---|---|---|---|
| $\rho$ | No | No | Linear part only |
| Mutual information | Yes | Yes | Density estimation |
| Distance correlation | Yes | Yes | $O(n^2)$, size hard to read |
| MIC | Heuristic | Yes | No clean sampling theory |

> [!QUESTION] Which should I use at work?
> Report ρ for linear strength; add distance correlation to screen for any dependence.

Note:
The table is the takeaway. Correlation is cheap, interpretable, and blind to curves. Mutual information and distance correlation characterise independence, at a cost in estimation or computation. MIC trades theory for a readable scale. The answer to the practical question is a pairing: rho for linear strength, a characterising measure for screening. Each of the three pays a price rho never asks for.

## Copulas

### Sklar's theorem {#sklar video=copula book=s-copulas-and-sklar-s-theorem}

For any joint distribution $H$ with continuous marginals $F_X, F_Y$, there is a unique copula $C$ with

$$H(x,y) = C\big(F_X(x), F_Y(y)\big)$$

- $C$ is a distribution on $[0,1]^2$ with uniform marginals
- $C$ is the joint law of $(F_X(X), F_Y(Y))$: ranks with marginal shapes removed
- Copula carries dependence; marginals carry each variable's shape

Note:
Sklar's theorem splits any continuous joint distribution into two parts. Applying each variable's own distribution function makes both margins uniform while keeping the ranks; the joint law of those transformed variables is the copula. It carries all the information about how X and Y move together. A single rho mixes the two parts, as the next slide shows.

### Same copula, different ρ {#copula-rho book=s-copulas-and-sklar-s-theorem}

Gaussian copula with parameter 0.75; normal margins give $\rho = 0.75$. Lognormal margins $e^{\sigma Z}$:

```mermaid
xychart-beta
  title "Pearson ρ of the lognormal pair, same copula"
  x-axis "Log-scale SD σ" [0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2]
  y-axis "ρ" 0 --> 0.8
  line [0.744, 0.726, 0.695, 0.65, 0.591, 0.519, 0.439, 0.356]
```

Note:
Keep the dependence structure fixed and change only the marginals. With normal margins, rho is zero point seven five. Exponentiate both variables, which keeps every rank, and rho falls as the tails lengthen: about zero point five two at sigma one and a half, and zero point three six at sigma two. The dependence didn't change; the number did. So rho alone does not identify the dependence structure.

### Rank correlations depend only on the copula {#rank-copula book=d-rank-correlations-as-functionals-of-the-copula}

$$\rho_S = \operatorname{Corr}\big(F_X(X), F_Y(Y)\big) = 12\int_0^1\!\!\int_0^1 \big[C(u,v) - uv\big]\,du\,dv$$

- Spearman's $\rho_S$ ignores increasing transforms of either margin
- Gaussian copula: $\rho_S = \tfrac{6}{\pi}\arcsin\tfrac{\rho}{2} \approx 0.734$ at $\rho = 0.75$, for both pairs

> [!QUESTION] So should I report Spearman instead of Pearson?
> For heavy-tailed margins, report both. A large gap between them is evidence against normality.

Note:
Spearman's coefficient is Pearson's correlation of the probability-transformed variables, so it depends on the joint law only through the copula. In the lognormal example it stays at about zero point seven three four however long the tails, while Pearson's rho falls. For Gaussian data the two are nearly interchangeable, within about zero point zero two, so a big gap is a diagnostic.

# Partial correlation

Note:
Correlation between two variables ignores everything else. Partial correlation holds the rest fixed, and for Gaussian vectors it describes conditional independence exactly.

### Holding a third variable fixed {#partial video=partial book=s-partial-correlation-and-conditional-independence}

The correlation of the residuals after regressing $X$ on $Z$ and $Y$ on $Z$:

$$\rho_{XY \cdot Z} = \frac{\rho_{XY} - \rho_{XZ}\rho_{YZ}}{\sqrt{(1-\rho_{XZ}^2)(1-\rho_{YZ}^2)}}$$

- Example: $\rho_{XY} = 0.7$, $\rho_{XZ} = 0.8$, $\rho_{YZ} = 0.6$
- $\rho_{XY\cdot Z} = (0.7 - 0.48)/\sqrt{0.36 \times 0.64} = 0.22/0.48 \approx 0.46$

Note:
Partial correlation asks how X and Y move together once Z is held fixed. Regress each on Z, keep the residuals, and correlate those. In the geometry, the residual is the part of X orthogonal to Z. In the example a marginal correlation of zero point seven falls to about zero point four six, because a large part of the association ran through Z.

### A common driver {#common-driver book=s-partial-correlation-and-conditional-independence}

```mermaid
flowchart TD
  Z["Z: common driver"] --> X["X"]
  Z --> Y["Y"]
  X -.-|"marginal ρ = 0.7"| Y
```

Holding $Z$ fixed removes the part of the association that runs through $Z$.

> [!QUESTION] Does a drop in partial correlation prove Z is the cause?
> No. It shows the linear association runs through Z; causal claims need more structure.

Note:
Picture Z as a common driver, the season behind ice-cream sales and drownings in the school tier. Part of the association between X and Y is inherited from Z. Partial correlation subtracts that part. Be careful with the language: a falling partial correlation is a statement about linear association given Z, not proof that Z causes anything.

### Zeros in the precision matrix {#precision video=precision book=s-partial-correlation-and-conditional-independence}

For jointly Gaussian $\mathbf{X}$ with precision $\Omega = \Sigma^{-1}$:

$$\Omega_{ij} = 0 \iff \rho_{ij\cdot\text{rest}} = 0 \iff X_i \perp X_j \mid \mathbf{X}_{-\{i,j\}}$$

- Partial correlation given the rest: $-\Omega_{ij}/\sqrt{\Omega_{ii}\Omega_{jj}}$
- A **Gaussian graphical model** draws an edge exactly when $\Omega_{ij} \ne 0$
- Stronger than $\rho_{ij} = 0$, which ignores the rest of the vector

Note:
For a Gaussian vector, a zero in the precision matrix, the partial correlation given everything else, and conditional independence are the same statement. The formula linking partial correlation to the precision matrix holds without normality; normality is what turns it into conditional independence. A graphical model draws only the direct dependencies. A worked example follows.

### A chain: correlated but conditionally independent {#chain book=d-partial-correlation-proved-from-projections}

$\rho_{12} = \rho_{23} = 0.6$, $\rho_{13} = 0.36$. Inverting gives $\Omega_{13} = 0$.

```mermaid
flowchart LR
  X1["X₁"] --- X2["X₂"]
  X2 --- X3["X₃"]
```

$X_1$ and $X_3$ correlate at 0.36, yet are independent given $X_2$.

Note:
Take three standardised Gaussian variables in a chain, with correlation zero point six between neighbours and zero point three six, the product, between the ends. Invert the correlation matrix and the corner entry is exactly zero. So the graph has no edge between X one and X three: their correlation is entirely carried through X two. The marginal correlation is not zero, but the direct dependence is.

# Where the conditions bite

Note:
Each result today had a hypothesis. This section collects the four places where dropping it changes the conclusion.

### Normality and continuity {#conditions-1 video=conditions book=s-where-the-conditions-bite}

- **Uncorrelated is not independent outside the Gaussian family.** The factorisation uses the normal density's algebra; no other common family has an analogous theorem
- **Sklar's uniqueness needs continuous marginals.** For discrete variables, several copulas fit one joint law, and the separation is only partial

Note:
First, the bivariate normal theorem is about the Gaussian exponent, so assuming normality for convenience and then reading zero correlation as independence is circular. Second, with discrete data the marginal distribution functions have jumps, so more than one copula reproduces the joint law. Copula modelling of counts needs extra care for that reason.

### Estimation and linear residuals {#conditions-2 book=s-where-the-conditions-bite}

- **Mutual information and distance correlation need estimable quantities.** Density estimation degrades sharply with dimension; dCor needs finite first moments
- **Zero partial correlation means conditional independence only under joint normality.** Otherwise a non-linear channel can remain

> [!QUESTION] What's the non-Gaussian version of a graphical model test?
> A conditional independence test. Shah and Peters proved that no such test can be valid over the whole nonparametric null and still have power.

Note:
Third, the measures that characterise independence need things you can estimate, and that gets hard fast in high dimension. Fourth, zero partial correlation is a statement about linear residuals; outside the Gaussian case, X and Y can still depend on each other given Z through a curve. That parallels the unconditional story exactly, which is a good place to stop.

# Summary

Note:
Let's gather the framework, the formulas, a decision guide, and where the subject goes next.

### Key ideas {#key-ideas}

- Covariance is an inner product on $L^2_0$; $\rho$ is the cosine of an angle
- $\Sigma$ is positive semi-definite: not every table of correlations is valid
- Zero correlation means independence for the bivariate normal, and only there in general
- Copulas separate dependence from marginal shape; a single $\rho$ conflates them
- Partial correlation and $\Omega$ describe direct dependence with the rest held fixed

Note:
Five ideas. The geometry explains the bound. The matrix version constrains what patterns of correlation can exist. The Gaussian theorem is the one place zero correlation upgrades. Copulas explain why the same dependence can show different values of rho. And partial correlation is the conditional version, with an exact meaning for Gaussian vectors.

### Formulas to remember {#formulas}

| Idea | Formula |
|---|---|
| Inner product | $\langle U,V\rangle = \mathbb{E}[UV]$, $\rho = \cos\theta$ |
| Positive semi-definite | $\mathbf{a}^\top\Sigma\mathbf{a} = \operatorname{Var}(\mathbf{a}^\top\mathbf{X}) \ge 0$ |
| Sklar | $H(x,y) = C(F_X(x), F_Y(y))$ |
| Partial correlation | $(\rho_{XY} - \rho_{XZ}\rho_{YZ})/\sqrt{(1-\rho_{XZ}^2)(1-\rho_{YZ}^2)}$ |
| Graphical model edge | $\Omega_{ij} \ne 0$ |

Note:
These five lines are the skeleton of the session. If the audience keeps the first, the inner product and the cosine, most of the rest can be rebuilt: positive semi-definiteness is a variance being non-negative, and partial correlation is a correlation of orthogonal residuals.

### Which measure when {#which-measure}

```mermaid
flowchart TD
  A["Two variables"] --> B{"Need linear strength only?"}
  B -->|Yes| R["Pearson ρ"]
  B -->|No| C{"Margins heavy-tailed or transformed?"}
  C -->|Yes| S["Spearman ρs or the copula"]
  C -->|No| D["Distance correlation or mutual information"]
  A --> E{"Other variables in play?"}
  E -->|Yes| P["Partial correlation; Ω if Gaussian"]
```

Note:
Here is the guide. If linear strength is the question, Pearson's rho is fine. If the margins are heavy-tailed or arbitrary, work with ranks or the copula, which don't depend on marginal shape. To screen for any dependence, use distance correlation or mutual information. And when other variables are in play, move to partial correlations and, for Gaussian models, the precision matrix.

### What's next {#whats-next video=where-next book=s-stepping-up}

- Correlation says how tightly two quantities move together, not how to predict one
- Next chapter: fitting a line, a projection in the same geometry
- Further on: testing independence in high dimension, estimating $\Sigma$ when $p$ is close to $n$
- Also there: cosine similarity and attention as this chapter's object under other names

Note:
Close on the gap the next chapter fills: a correlation doesn't give a prediction rule. Fitting a line is a projection, so the geometry carries straight over. For the research-minded, the next questions are what happens when none of these quantities can be computed exactly, and follows correlation into machine learning, where it reappears as cosine similarity and attention.
