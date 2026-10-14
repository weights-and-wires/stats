---
title: Multivariate analysis
subtitle: Tests and summaries when every observation is a vector
notes: |
  Every method so far has looked at one response at a time. Today each observation is a vector, and we build the tests and summaries that use how its coordinates move together.
---

# Introduction

Why one variable at a time is not enough.

Note:
This section sets up the problem with one running example, recalls the facts we build on, and lays out the route through the chapter.

### Two suppliers, two measurements {#hook}

- A lab measures sheet thickness and strength from two suppliers
- The $t$ test on thickness gives $p = 0.118$
- The $t$ test on strength gives $p = 0.114$
- Yet the suppliers differ at $p = 0.010$ once both are tested together

> [!KEY]
> A difference can live in the relationship between measurements, where no one-at-a-time test can see it.

Note:
This is the example we carry through the whole talk. Thicker sheet is usually stronger, so the two measurements are positively correlated. Supplier 1 sells sheet that is thicker but weaker, which is an unusual pairing. Each univariate test sees a modest shift and shrugs. The bivariate test sees a shift in a direction the common covariance says is rare. By the end of the next section you will be able to compute that 0.010 yourself.

### What you already know {#already-know book=s-what-you-already-know}

- $N_p(\mu, \Sigma)$ as an affine image of a standard normal vector
- Affine images stay normal: $B\mathbf X + c \sim N(B\mu + c, B\Sigma B^\top)$
- Spectral decomposition $\Sigma = Q\Lambda Q^\top$ and whitening
- $\mathbf a^\top\Sigma\mathbf a = \operatorname{Var}(\mathbf a^\top\mathbf X) \ge 0$
- For normal data, $\bar X \perp S^2$ and $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$

Note:
These come from the chapters on several variables and on correlation. The last bullet matters most. Today's Wishart distribution is the matrix version of that chi-squared fact, and the proof that the sample mean and the sample covariance are independent is the same orthogonal rotation, applied to a whole data matrix instead of a single column.

### The road ahead {#roadmap}

The talk moves from distribution theory to tests, then to descriptive tools.

```mermaid
flowchart LR
  A["Wishart law"] --> B["Hotelling T²"]
  B --> C["MANOVA"]
  C --> D["PCA and factor analysis"]
  D --> E["LDA and CCA"]
  E --> F["Where it breaks"]
```

Note:
We first find the joint law of the sample mean and sample covariance. That gives Hotelling's statistic and its exact F law, and then MANOVA for several groups. We then turn the covariance matrix into descriptive tools: principal components, factor analysis, discriminant analysis, and canonical correlation. The punchline is that the last three share one eigenvalue problem with MANOVA. We end with where each method fails.

# Distribution theory

Note:
This section gives the estimators of the mean vector and covariance matrix, and the Wishart law that describes the covariance estimator.

### Maximum likelihood for mean and covariance {#mle book=s-the-sample-mean-the-sample-covariance-and-the-wishart-law}

$$A = \sum_{i=1}^n (\mathbf X_i - \bar{\mathbf X})(\mathbf X_i - \bar{\mathbf X})^\top, \qquad \hat\mu = \bar{\mathbf X}, \quad \hat\Sigma = \frac An$$

- Needs $n > p$, so that $A$ is invertible
- Proof step: with $\eta_j$ the eigenvalues of $A^{1/2}\Sigma^{-1}A^{1/2}$, maximise $\sum_j(n\log\eta_j - \eta_j)$
- Each term peaks at $\eta_j = n$

> [!QUESTION] Why divide by $n$ and not $n - 1$?
> Maximum likelihood divides by $n$. The unbiased $S = A/(n-1)$ is what the tests use.

Note:
The mean term in the log-likelihood is a negative quadratic form, so it is maximised at the sample mean whatever the covariance. For the covariance, rewrite the log-determinant and the trace in terms of the eigenvalues of one matrix. The problem splits into p one-dimensional problems, each maximised at n. That forces Sigma to equal A over n. If n is at most p, A is singular and the likelihood has no maximum.

### The Wishart distribution {#wishart book=s-the-sample-mean-the-sample-covariance-and-the-wishart-law}

$$W = \sum_{i=1}^m \mathbf Z_i\mathbf Z_i^\top \sim W_p(m, \Sigma), \qquad \mathbf Z_i \sim N_p(0, \Sigma)$$

- $A \sim W_p(n-1, \Sigma)$, independent of $\bar{\mathbf X}$
- $\mathbb E[W] = m\Sigma$ and $CWC^\top \sim W_q(m, C\Sigma C^\top)$
- $\mathbf a^\top W\mathbf a / \mathbf a^\top\Sigma\mathbf a \sim \chi^2_m$
- $\mathbf a^\top\Sigma^{-1}\mathbf a / \mathbf a^\top W^{-1}\mathbf a \sim \chi^2_{m-p+1}$
- Bartlett: $|W|/|\Sigma|$ is a product of independent $\chi^2_{m-j+1}$

Note:
For p equal to 1 the Wishart is sigma squared times a chi-squared, so this is the matrix chi-squared. The first fact is the multivariate version of the independence of the sample mean and variance. Of the rest, the fourth is the one we use next: it is the fact that gives Hotelling's statistic an exact F law. The Bartlett decomposition writes W as T T transpose with independent chi and normal entries, which is how the determinant's law and Wilks' lambda are handled.

# Testing mean vectors

Note:
This section builds the multivariate t test, checks it on the suppliers, and extends it to several groups.

## Hotelling's T²

### One sample: the statistic and its law {#t2-one-sample book=s-hotelling-s-t-2}

$$T^2 = n(\bar{\mathbf X} - \mu_0)^\top S^{-1}(\bar{\mathbf X} - \mu_0)$$

$$\frac{n-p}{p(n-1)}\,T^2 \sim F_{p,\,n-p} \quad\text{under } H_0$$

- For $p = 1$ this is $t^2_{n-1} \sim F_{1, n-1}$
- $S^{-1}$ measures distance in the units of the noise: Mahalanobis distance

Note:
Read T squared as n times a squared Mahalanobis distance between the sample mean and the hypothesised mean. The scaling constant and the degrees of freedom look arbitrary until you see the proof on the next slide. The second degrees of freedom, n minus p, already warns you that the test needs more observations than variables.

### Why the F law holds {#t2-proof book=s-hotelling-s-t-2}

- Condition on $\mathbf d = \bar{\mathbf X} - \mu_0$, which is independent of $A$
- $T^2/(n-1) = n\,\mathbf d^\top A^{-1}\mathbf d$
- The Wishart ratio fact: $\mathbf d^\top\Sigma^{-1}\mathbf d / \mathbf d^\top A^{-1}\mathbf d \sim \chi^2_{n-p}$, whatever $\mathbf d$ is
- So $T^2/(n-1)$ is $\chi^2_p$ over an independent $\chi^2_{n-p}$

> [!QUESTION] Why is the denominator independent of the numerator?
> Its conditional law does not depend on $\mathbf d$, so it is independent of $\mathbf d$.

Note:
This is the one step that carries the proof. Multiply and divide by d transpose Sigma inverse d. The numerator, n times d transpose Sigma inverse d, is chi-squared with p degrees of freedom under the null. The denominator is the Wishart ratio, chi-squared with n minus p degrees of freedom, and since its conditional law given d is free of d, it is independent of d. A ratio of independent chi-squares, each divided by its degrees of freedom, is F.

### Every direction at once {#union-intersection book=s-hotelling-s-t-2}

$$\max_{\mathbf a \ne 0}\frac{n(\mathbf a^\top\mathbf d)^2}{\mathbf a^\top S\mathbf a} = T^2, \qquad \text{at } \mathbf a \propto S^{-1}\mathbf d$$

- Cauchy-Schwarz gives the bound and the maximiser
- $T^2$ is the largest squared $t$ statistic over all linear combinations
- The likelihood ratio gives the same test: $\Lambda^{2/n} = (1 + T^2/(n-1))^{-1}$

> [!QUESTION] Why not run $p$ separate $t$ tests with Bonferroni?
> Bonferroni guards only the $p$ coordinate axes. $T^2$ guards every direction, including the one the data pick out.

Note:
This union-intersection view is the best way to understand what T squared does. For each direction a, form the ordinary t statistic for a transpose mu. The largest of these over all directions is exactly T squared. So T squared asks whether any linear combination of the measurements shows a significant shift, and its critical value pays for that search. The same bound gives simultaneous confidence intervals for every linear combination.

### Two samples {#t2-two-sample book=s-hotelling-s-t-2}

$$T^2 = \frac{n_1n_2}{n_1 + n_2}\,\mathbf d^\top S_p^{-1}\mathbf d, \qquad \mathbf d = \bar{\mathbf X}_1 - \bar{\mathbf X}_2$$

$$\frac{n_1 + n_2 - p - 1}{p(n_1 + n_2 - 2)}\,T^2 \sim F_{p,\,n_1 + n_2 - p - 1}$$

- $S_p$ pools the two sample covariances, with $n_1 + n_2 - 2$ degrees of freedom
- Assumes a common $\Sigma$ in both groups

Note:
The two-sample statistic has the same structure. The factor in front is the reciprocal of one over n1 plus one over n2, as in the pooled t test. The F conversion follows from the same Wishart argument, with the pooled matrix having n1 plus n2 minus 2 degrees of freedom. The common covariance assumption is the multivariate version of equal variances, and we return to it at the end.

### The suppliers, one variable at a time {#suppliers-univariate book=s-hotelling-s-t-2}

$$\bar{\mathbf x}_1 = \begin{bmatrix} 10.2 \\ 5.1 \end{bmatrix}, \quad \bar{\mathbf x}_2 = \begin{bmatrix} 9.5 \\ 5.6 \end{bmatrix}, \quad S_p = \begin{bmatrix} 1.0 & 0.4 \\ 0.4 & 0.5 \end{bmatrix}$$

- $n_1 = 12$, $n_2 = 10$, so $\mathbf d = (0.7, -0.5)^\top$
- Thickness: $t = 1.63$, $p = 0.118$
- Strength: $t = -1.65$, $p = 0.114$
- The correlation in $S_p$ is $0.4/\sqrt{0.5} = 0.57$

Note:
Here are the numbers. Neither univariate test is significant at five percent. Now look at the sign pattern. Thickness and strength are positively correlated, with correlation about 0.57, yet supplier 1 is higher on thickness and lower on strength. Under the common covariance, a shift in that direction is unusual. Ask the room to predict whether T squared will be larger or smaller than the univariate squared t statistics, which are about 2.7.

### The suppliers, both variables together {#suppliers-t2 book=s-hotelling-s-t-2}

$$\mathbf d^\top S_p^{-1}\mathbf d = \frac{0.245 + 0.28 + 0.25}{0.34} = 2.279, \qquad T^2 = \frac{120}{22}(2.279) = 12.43$$

```mermaid
xychart-beta
  title "Squared statistics for the suppliers"
  x-axis ["t² thickness", "t² strength", "T²"]
  y-axis "value" 0 --> 14
  bar [2.67, 2.73, 12.43]
```

$F = (19/40)(12.43) = 5.91$ on $(2, 19)$; critical $3.52$; $p = 0.010$.

Note:
The determinant of S p is 0.34, and the three terms in the numerator come from the inverse. T squared is 12.43, far above either squared t statistic. Converting, F is 5.91 against a five percent critical value of 3.52, so the p-value is about 0.010. The bar chart makes the point: T squared is always at least as large as every squared t, because it maximises over directions, and here the best direction is far better than either axis.

## MANOVA

### Several groups: Wilks' lambda {#wilks book=s-manova-and-wilks-lambda}

$$\Lambda = \frac{|W|}{|W + B|} = \prod_i\frac{1}{1 + \theta_i}, \qquad \theta_i \text{ eigenvalues of } W^{-1}B$$

- $W \sim W_p(n-g, \Sigma)$; under equal means $B \sim W_p(g-1, \Sigma)$, independent
- Bartlett: $-\big(n - 1 - \tfrac{p+g}{2}\big)\log\Lambda \approx \chi^2_{p(g-1)}$
- Exact $F$ forms for $p \le 2$ or $g \le 3$

Note:
With g groups, W is the within-group sum of squares and cross-products, and B is the between-group version. Their independence and Wishart laws are the matrix form of Cochran's theorem from the linear model chapter. Wilks' lambda is the likelihood ratio statistic. It is a ratio of generalised variances, and small values are evidence against equal mean vectors. Bartlett's chi-squared approximation is the workhorse when no exact form applies.

### Four statistics, one set of eigenvalues {#four-stats book=s-manova-and-wilks-lambda}

| Statistic | Formula |
|---|---|
| Wilks | $\prod_i (1 + \theta_i)^{-1}$ |
| Pillai | $\sum_i \theta_i/(1 + \theta_i)$ |
| Lawley-Hotelling | $\sum_i \theta_i$ |
| Roy | $\theta_1$ |

With $g = 2$: $\Lambda = (1 + T^2/(n-2))^{-1}$, so $0.617$ for the suppliers.

> [!QUESTION] Which one should I use?
> None is uniformly most powerful. Pillai is usually the most robust to unequal covariances.

Note:
All four summarise the eigenvalues of W inverse B. They differ in how they weight one large eigenvalue against several small ones. Roy's root is strongest when the group means lie along a single line. Pillai's trace holds its size best when covariances differ. With two groups, B has rank one, there is a single eigenvalue, and all four tests agree with Hotelling's two-sample test. For the suppliers, lambda is 1 over 1.62, or 0.617.

# Describing covariance

Note:
This section turns the covariance matrix into summaries: the directions of greatest variance, and a model of hidden factors.

## Principal components

### Directions of greatest variance {#pca book=s-principal-components}

- First component: $\mathbf g_1$ maximises $\operatorname{Var}(\mathbf a^\top\mathbf X)$ over unit $\mathbf a$
- Rayleigh quotient: $\mathbf g_1$ is the leading eigenvector, with variance $\lambda_1$
- The $k$th maximises variance orthogonally to the first $k - 1$
- Components are uncorrelated and split $\operatorname{tr}\Sigma = \sum_j\lambda_j$
- Sample version: eigenvectors of $S$

Note:
Expand any unit vector in the eigenvector basis, and its variance is a weighted average of the eigenvalues with weights summing to one. The largest such average is the top eigenvalue. Each later component repeats the argument in the orthogonal complement. Principal components are a change of basis, not a model. They assume nothing about the distribution, which is why the sampling theory on the slide after next needs normality.

### Variance is not separation {#pca-suppliers book=s-principal-components}

For $S_p$: $\lambda = 1.222, 0.278$; the first component, along $(0.875, 0.485)$, carries 81%.

```mermaid
xychart-beta
  title "Share of the supplier distance 2.279"
  x-axis ["PC1, 81% of variance", "PC2, 19% of variance"]
  y-axis "contribution" 0 --> 2.5
  bar [0.112, 2.167]
```

Note:
Split the squared Mahalanobis distance by component. Each component contributes its squared projection of d divided by its eigenvalue. The first component, which carries 81 percent of the variance, contributes only 0.112. The second, with 19 percent, contributes 2.167. Dropping the low-variance components before testing would have thrown away nearly all of the evidence. This is the most common misuse of principal components in practice.

### How sample eigenvalues behave {#pca-asymptotics book=s-principal-components}

Anderson (1963): for normal data, fixed $p$, and distinct $\lambda_j$,

$$\sqrt n(l_j - \lambda_j) \xrightarrow{d} N(0, 2\lambda_j^2)$$

- Independent across $j$ in the limit
- Eigenvector covariance has $(\lambda_j - \lambda_k)^{-2}$ terms
- Non-normal data add a fourth-moment term

> [!QUESTION] What happens when two eigenvalues are close?
> The eigenvectors become unstable, and at a tie they are not identified at all.

Note:
The proof perturbs the eigen-equation to first order. For eigenvalues, the variance is proportional to the eigenvalue squared, so an interval on the log scale is natural: log l plus or minus 1.96 times root 2 over n. For eigenvectors, the variance blows up as neighbouring eigenvalues approach each other. A sample component whose eigenvalue is close to the next one should not be interpreted.

## Factor analysis

### The factor model and rotation {#factor-model book=s-factor-analysis}

$$\mathbf X = \mu + L\mathbf F + \boldsymbol\varepsilon, \qquad \Sigma = LL^\top + \Psi$$

- $L$ is $p \times m$; $\operatorname{Cov}(\mathbf F) = I_m$; $\Psi$ diagonal
- $LT$ fits as well as $L$ for any orthogonal $T$
- ML fixes a rotation with $L^\top\Psi^{-1}L$ diagonal
- Degrees of freedom $s = \tfrac12[(p-m)^2 - (p+m)]$, and $s \ge 0$ is needed

> [!QUESTION] If rotation is arbitrary, are the factors meaningful?
> The fitted subspace is. A rotation such as varimax is chosen for interpretability, not estimated.

Note:
Unlike principal components, factor analysis is a model. It says the correlations come from a few common factors plus independent noise. The covariance only sees L times L transpose, so any rotation of the loadings is invisible to the data. Maximum likelihood picks one rotation by a constraint, and the analyst then rotates for readability. The degrees-of-freedom count tells you whether the model restricts the covariance at all.

### One factor, three variables {#one-factor book=s-factor-analysis}

- $\rho_{jk} = \ell_j\ell_k$, so $\ell_1^2 = \rho_{12}\rho_{13}/\rho_{23}$
- Correlations $0.48, 0.40, 0.30$ give loadings $0.8, 0.6, 0.5$
- Uniquenesses $\psi_j = 1 - \ell_j^2$: $0.36, 0.64, 0.75$
- $s = \tfrac12[(3-1)^2 - 4] = 0$: just-identified

> [!TIP]
> Always check the uniquenesses. One near zero is the first sign of a bad fit.

Note:
Work this on the board. Multiply two correlation equations and divide by the third to get the first loading squared, 0.64. The other loadings follow by division, and the check rho 2 3 equals 0.6 times 0.5 equals 0.30 holds. With zero degrees of freedom the model fits any three positive correlations exactly, so there is nothing to test. We see on the last content slides what happens when the formula gives a loading above one.

# Separating and relating groups

Note:
This section asks which combination of measurements best separates groups, and which combinations of two sets of variables track each other.

### From quadratic to linear discriminants {#lda-bayes book=s-discriminant-analysis}

Bayes rule with class densities $N_p(\mu_k, \Sigma_k)$ and priors $\pi_k$:

- QDA: maximise $\log\pi_k - \tfrac12\log|\Sigma_k| - \tfrac12(\mathbf x - \mu_k)^\top\Sigma_k^{-1}(\mathbf x - \mu_k)$
- Equal $\Sigma_k$: quadratic terms cancel, and the rule is linear

$$(\mu_1 - \mu_2)^\top\Sigma^{-1}\Big(\mathbf x - \frac{\mu_1 + \mu_2}2\Big) > \log\frac{\pi_2}{\pi_1}$$

Note:
Discriminant analysis starts from the Bayes rule. With class-specific covariances the boundary is a quadric. With a shared covariance, x transpose Sigma inverse x appears in every class score and cancels, so the boundary is a hyperplane. The priors shift the hyperplane along the discriminant direction without tilting it. QDA estimates a covariance per class, which costs many parameters, so LDA often wins in small samples even when the covariances differ.

### Fisher's direction and the suppliers {#lda-fisher book=s-discriminant-analysis}

- Fisher maximises $(\mathbf a^\top(\mu_1 - \mu_2))^2/\mathbf a^\top\Sigma\mathbf a$ with no normality
- Maximiser $\mathbf a \propto \Sigma^{-1}(\mu_1 - \mu_2)$, the $T^2$ direction
- Suppliers: $S_p^{-1}\mathbf d = (1.62, -2.29)^\top$, $\Delta = 1.51$
- Equal-prior error rate $\Phi(-\Delta/2) = \Phi(-0.755) = 0.225$

> [!QUESTION] The test rejected at $p = 0.010$. Why is classification so poor?
> A test asks about means of 22 sheets; classification asks about one sheet. $T^2$ grows with $n$, but $\Delta$ does not.

Note:
Fisher's criterion is a signal-to-noise ratio along a direction, and its maximiser is the same vector that achieved T squared in the union-intersection argument. So the discriminant direction is the direction of the test. For the suppliers, the distance between the means is 1.51 standard units along that direction, and a single sheet is misclassified about 22.5 percent of the time. Significance and separability are different questions.

### Canonical correlation {#cca book=s-canonical-correlation}

- Maximise $\operatorname{corr}(\mathbf a^\top\mathbf X^{(1)}, \mathbf b^\top\mathbf X^{(2)})$
- $\rho_i^2$ are eigenvalues of $\Sigma_{11}^{-1}\Sigma_{12}\Sigma_{22}^{-1}\Sigma_{21}$; there are $\min(p_1, p_2)$
- Whitening reduces it to a singular value decomposition

$$-\Big(n - 1 - \frac{p_1 + p_2 + 1}2\Big)\sum_i\log(1 - r_i^2) \approx \chi^2_{p_1p_2}$$

Note:
Canonical correlation generalises the multiple correlation coefficient to two sets of variables. Whiten each block so that its covariance is the identity. Then the cross-covariance becomes a single matrix, and its singular values are the canonical correlations. The displayed statistic tests whether the two sets are uncorrelated. Dropping the largest correlations from the sum tests whether the remaining ones vanish, which is how you decide how many pairs to keep.

### One eigenvalue problem {#unification book=s-canonical-correlation}

```mermaid
flowchart TD
  E["Eigen-decompose W⁻¹B"] --> M["MANOVA: test with Λ = ∏ 1/(1+θ)"]
  E --> L["LDA: eigenvectors are discriminants"]
  E --> C["CCA with group dummies: r² = θ/(1+θ)"]
```

> [!KEY]
> MANOVA, Fisher's discriminants, and canonical correlation are one calculation.

Note:
Code the groups as g minus 1 indicator variables and run canonical correlation between them and the measurements. The squared canonical correlations are theta over 1 plus theta, so the product of 1 minus r squared is Wilks' lambda. MANOVA tests whether the eigenvalues are zero. Discriminant analysis uses the eigenvectors. Canonical correlation reports the eigenvalues on a correlation scale. Learning one teaches you all three.

# Where the conditions bite

Note:
This section collects the failures, each with the condition that causes it.

### Dimension and ties {#bite-dimension book=s-where-the-conditions-bite}

- $\operatorname{rank}S \le n - 1$, so $T^2$ does not exist when $p \ge n$
- For $p$ near $n$, inverting small eigenvalues of $S$ amplifies noise (Bai and Saranadasa, 1996)
- Tied eigenvalues: only the eigenspace is identified
- Components are not scale invariant: covariance and correlation matrices disagree

> [!WARNING]
> Running PCA on raw variables in different units mostly reports which variable has the largest units.

Note:
The rank bound is one line: the centred vectors sum to zero, so they span at most n minus 1 dimensions. Even below that bound, the smallest sample eigenvalues are biased far down, and the test's power collapses. Ties are common in structured problems such as equicorrelation, where all but one eigenvalue are equal. Scale dependence is the practical trap: standardise unless the units are common and the variances mean something.

### Heywood cases and unequal covariances {#bite-models book=s-where-the-conditions-bite}

- Correlations $0.9, 0.7, 0.5$ give $\ell_1^2 = 1.26$ and $\psi_1 = -0.26$
- A valid correlation matrix, yet no one-factor model fits it
- Wilks' $\Lambda$ can have the wrong size with unequal $\Sigma_k$ and unequal $n_k$
- Box's $M$ is too sensitive to non-normality to act as a gatekeeper

> [!QUESTION] What should I do when a uniqueness comes out negative?
> Treat it as a signal: try a different number of factors, or accept that the factor model does not fit.

Note:
The Heywood example uses the same formula as before. The determinant of this correlation matrix is 0.08, so it is valid, but the implied loading exceeds one. Software typically clamps the uniqueness at zero and carries on, which hides the problem. For MANOVA, the danger is the combination of unequal covariances and unequal group sizes. Pillai's trace is the safer default, and a preliminary Box test is not a reliable guard.

# Summary

Note:
This section collects the ideas, the formulas, and a guide to choosing a method, and it points to what comes next.

### What to remember {#summary-ideas book=s-stepping-up}

- The Wishart law is the matrix chi-squared, and it makes the tests exact
- $T^2$ is the largest squared $t$ over all directions
- Wilks, Pillai, Lawley-Hotelling, and Roy summarise the eigenvalues of $W^{-1}B$
- Principal components describe variance, not separation
- Factor loadings are identified only up to rotation
- LDA, MANOVA, and CCA share one eigenvalue problem

Note:
If the audience keeps one idea, it should be the union-intersection view of T squared, because it explains the suppliers, the link to discriminant analysis, and why the test pays for p dimensions. The second idea is that the descriptive tools are eigen-decompositions of covariance matrices, each asking a different question of the same object.

### Formulas to remember {#summary-formulas}

$$\frac{n-p}{p(n-1)}T^2 \sim F_{p, n-p}, \qquad \Lambda = \prod_i(1 + \theta_i)^{-1}$$

$$\mathbf a_{\text{LDA}} \propto \Sigma^{-1}(\mu_1 - \mu_2), \qquad \Sigma = LL^\top + \Psi$$

- First component: leading eigenvector of $\Sigma$
- Canonical correlations: eigenvalues of $\Sigma_{11}^{-1}\Sigma_{12}\Sigma_{22}^{-1}\Sigma_{21}$

Note:
These are the formulas worth memorising. Everything else, including the two-sample conversion and Bartlett's approximations, follows from them with a little bookkeeping. If you remember that the F degrees of freedom are p and n minus p, you will also remember that the test needs n greater than p.

### Which method answers which question {#decision-guide}

```mermaid
flowchart TD
  Q{"What is the question?"} --> T["Do mean vectors differ? T² or MANOVA"]
  Q --> P["Which directions carry variance? PCA"]
  Q --> F["Which hidden factors explain correlations? FA"]
  Q --> D["Which combination separates groups? LDA or QDA"]
  Q --> C["How do two sets of variables relate? CCA"]
```

Note:
Use this as a decision guide. The first branch is inferential, and the rest are mostly descriptive, although each has a test attached. The common mistake is to use the variance branch to answer the separation question. That is exactly what the supplier example showed: the top principal component carried almost none of the difference between suppliers.

### What comes next {#next}

- Research: $p$ and $n$ grow together, and the Marchenko-Pastur law takes over
- A spike shows in the sample only above the BBP threshold
- Sparse PCA: detectable with few samples, but no known fast algorithm
- Next chapter: responses that are counts or yes-or-no answers, through generalised linear models

Note:
Every result today fixed p and let n grow. The research tier asks what survives when p is comparable to n, which is the usual situation in genomics and in machine learning embeddings. The next chapter in the book changes direction: it keeps one response but drops the normal assumption, because counts and binary outcomes need their own models.
