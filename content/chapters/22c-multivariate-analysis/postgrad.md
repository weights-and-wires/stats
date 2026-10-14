---
tier: postgrad
minutes: 28
sources:
  - "Anderson, An Introduction to Multivariate Statistical Analysis, ch. 3, 5, 7, 8, 11, 12, 14"
  - "Mardia, Kent & Bibby, Multivariate Analysis, ch. 3, 5, 8, 9, 10, 11"
  - "Johnson & Wichern, Applied Multivariate Statistical Analysis, ch. 5, 6, 8, 9, 10, 11"
  - "Bai & Saranadasa (1996), Effect of high dimension: by an example of a two sample problem, Statistica Sinica 6"
questions:
  - q: "Why does the one-sample Hotelling statistic need $n > p$, and what goes wrong at $n \\le p$?"
    a: >-
      The statistic is $T^2 = n(\bar X - \mu_0)^\top S^{-1}(\bar X - \mu_0)$, so it needs $S$ to be
      invertible. $S$ is a sum of $n$ outer products of centred vectors that sum to zero, so its rank
      is at most $n - 1$. When $n \le p$, $S$ is singular with probability one, $S^{-1}$ does not
      exist, and the $F_{p, n-p}$ reference distribution has no meaning because its second degrees
      of freedom would be zero or negative. Even when $n$ is only a little larger than $p$, the
      smallest eigenvalues of $S$ sit far below those of $\Sigma$, so the test has almost no power.
  - q: "Two univariate $t$ tests on thickness and strength are not significant, yet the two-sample $T^2$ test is. How can that happen?"
    a: >-
      $T^2$ equals the largest squared $t$ statistic over every linear combination $a^\top X$, not
      just the two coordinate axes. In the supplier example the two measurements are positively
      correlated, while the mean difference points one way on thickness and the other way on
      strength. That combination is rare under the common covariance, so a contrast of thickness
      against strength has a much larger $t$ statistic than either coordinate does. The squared Mahalanobis
      distance $2.28$ is far larger than either squared standardised coordinate difference, $0.49$ and $0.50$, and
      $T^2 = 12.43$ gives $F = 5.91$ on $(2, 19)$ degrees of freedom, $p \approx 0.010$.
  - q: "In what sense are MANOVA, Fisher's discriminant analysis, and canonical correlation the same calculation?"
    a: >-
      All three find the eigenvalues and eigenvectors of a matrix of the form $W^{-1}B$, a between
      variation measured against a within variation. MANOVA turns the eigenvalues $\theta_i$ of
      $W^{-1}B$ into a test statistic, such as Wilks' $\Lambda = \prod_i (1+\theta_i)^{-1}$. Fisher's
      discriminant directions are the eigenvectors of the same matrix. Canonical correlation between
      the measurements and a set of group indicator variables gives squared canonical correlations
      $r_i^2 = \theta_i/(1+\theta_i)$, so $\Lambda = \prod_i (1 - r_i^2)$.
  - q: "Why can a factor analysis fit be rotated freely, and what does a Heywood case signal?"
    a: >-
      The model only constrains $\Sigma = LL^\top + \Psi$, and for any orthogonal $m \times m$
      matrix $T$ the rotated loadings $LT$ give the same product, $LTT^\top L^\top = LL^\top$. The data
      cannot tell the two apart, so a rotation such as varimax is chosen for interpretability, not
      fitted. A Heywood case is a fit in which some uniqueness $\psi_j$ comes out zero or negative.
      A negative variance is impossible, so the case signals that the factor model with that number
      of factors does not fit the correlations, or that the sample is too small to pin it down.
---

Running $p$ separate $t$ tests on vector data ignores the correlations
between responses and inflates the false-alarm rate. This tier replaces the
$t$ statistic with its matrix version, derives its exact law from the
Wishart distribution, and then builds four descriptive tools, each an
eigenvalue problem in covariance matrices.

## What you already know

- $\mathbf X \sim N_p(\mu, \Sigma)$ is defined as an affine image of a standard
  normal vector, and $B\mathbf X + c \sim N(B\mu + c, B\Sigma B^\top)$.
- A symmetric $\Sigma$ factors as $Q\Lambda Q^\top$, and $\Sigma^{-1/2}$ whitens
  a normal vector.
- $\mathbf a^\top \Sigma \mathbf a = \operatorname{Var}(\mathbf a^\top \mathbf X)$,
  so a covariance matrix is positive semi-definite.
- For a normal sample, $\bar X$ and $S^2$ are independent, and
  $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$.

## The sample mean, the sample covariance, and the Wishart law

Let $\mathbf X_1, \dots, \mathbf X_n$ be independent $N_p(\mu, \Sigma)$ with
$\Sigma$ positive definite. Write

$$A = \sum_{i=1}^n (\mathbf X_i - \bar{\mathbf X})(\mathbf X_i - \bar{\mathbf X})^\top, \qquad S = \frac{A}{n-1}$$

**Theorem (maximum likelihood).** If $n > p$, then $\hat\mu = \bar{\mathbf X}$
and $\hat\Sigma = A/n$ maximise the likelihood. The log-likelihood is
$-\tfrac n2 \log|\Sigma| - \tfrac12 \operatorname{tr}(\Sigma^{-1}A) - \tfrac n2 (\bar{\mathbf x} - \mu)^\top \Sigma^{-1}(\bar{\mathbf x} - \mu)$
up to a constant. The last term vanishes at $\mu = \bar{\mathbf x}$. For the
rest, write the eigenvalues of $A^{1/2}\Sigma^{-1}A^{1/2}$ as
$\eta_1, \dots, \eta_p$. The first two terms become
$\tfrac12\sum_j (n \log \eta_j - \eta_j)$ plus a constant, and each summand
peaks at $\eta_j = n$, which means $\Sigma = A/n$. It needs $n > p$, which makes $A$ invertible
with probability one.

**Definition.** If $\mathbf Z_1, \dots, \mathbf Z_m$ are independent
$N_p(0, \Sigma)$, then $W = \sum_{i=1}^m \mathbf Z_i \mathbf Z_i^\top$ has the
**Wishart distribution** $W_p(m, \Sigma)$. For $p = 1$ and $\Sigma = \sigma^2$ it
is $\sigma^2\chi^2_m$.

The orthogonal rotation that proved $\bar X \perp S^2$ in
[Several variables at once](/book/10-several-variables-at-once) also works
when it is applied to the $n \times p$ data matrix. It gives
$A \sim W_p(n-1, \Sigma)$ independent of $\bar{\mathbf X}$. The tests below
need the following facts:

- $\mathbb E[W] = m\Sigma$, and $CWC^\top \sim W_q(m, C\Sigma C^\top)$ for a
  fixed $q \times p$ matrix $C$.
- For a fixed $\mathbf a \ne 0$, $\mathbf a^\top W \mathbf a / \mathbf a^\top \Sigma \mathbf a \sim \chi^2_m$.
- If $m \ge p$, then $\mathbf a^\top \Sigma^{-1}\mathbf a / \mathbf a^\top W^{-1}\mathbf a \sim \chi^2_{m-p+1}$.
- **Bartlett decomposition.** For $\Sigma = I$ and $m \ge p$, $W = TT^\top$ with $T$
  lower triangular and all entries independent, $T_{jj}^2 \sim \chi^2_{m-j+1}$ and
  $T_{jk} \sim N(0,1)$ below the diagonal. So $|W|/|\Sigma|$ is a product of
  independent $\chi^2_{m-j+1}$ variables.

## Hotelling's $T^2$

To test $H_0 : \mu = \mu_0$, use

$$T^2 = n(\bar{\mathbf X} - \mu_0)^\top S^{-1}(\bar{\mathbf X} - \mu_0), \qquad \frac{n-p}{p(n-1)}\,T^2 \sim F_{p,\,n-p} \text{ under } H_0$$

**Why the $F$ law holds.** Condition on $\mathbf d = \bar{\mathbf X} - \mu_0$,
which is independent of $A$. Then
$T^2/(n-1) = n\,\mathbf d^\top A^{-1}\mathbf d$, and the third Wishart fact gives
$\mathbf d^\top \Sigma^{-1}\mathbf d / \mathbf d^\top A^{-1}\mathbf d \sim \chi^2_{n-p}$
whatever $\mathbf d$ is. So $T^2/(n-1)$ is the ratio of
$n\,\mathbf d^\top\Sigma^{-1}\mathbf d \sim \chi^2_p$ to an independent
$\chi^2_{n-p}$.

Two more derivations give $T^2$ its meaning.

- **Union-intersection.** For a fixed $\mathbf a$, the squared $t$
  statistic for $\mathbf a^\top\mu = \mathbf a^\top\mu_0$ is
  $n(\mathbf a^\top \mathbf d)^2/\mathbf a^\top S\mathbf a$. By Cauchy-Schwarz, its maximum over $\mathbf a$ is
  $T^2$, attained at $\mathbf a \propto S^{-1}\mathbf d$. So $T^2$ tests every
  linear combination at once, and the bound gives simultaneous intervals.
- **Likelihood ratio.** The likelihood ratio $\Lambda$ satisfies
  $\Lambda^{2/n} = (1 + T^2/(n-1))^{-1}$, so the two tests reject together.

For two independent samples with a common $\Sigma$, the pooled covariance
$S_p$ has $n_1 + n_2 - 2$ degrees of freedom, and

$$T^2 = \frac{n_1 n_2}{n_1 + n_2}\,\mathbf d^\top S_p^{-1}\mathbf d, \qquad \frac{n_1 + n_2 - p - 1}{p(n_1 + n_2 - 2)}\,T^2 \sim F_{p,\,n_1+n_2-p-1}$$

with $\mathbf d = \bar{\mathbf X}_1 - \bar{\mathbf X}_2$.

**The suppliers.** Supplier 1 sends $n_1 = 12$ sheets and supplier 2 sends
$n_2 = 10$, each measured for thickness and strength in lab units:

$$\bar{\mathbf x}_1 = \begin{bmatrix} 10.2 \\ 5.1 \end{bmatrix}, \quad \bar{\mathbf x}_2 = \begin{bmatrix} 9.5 \\ 5.6 \end{bmatrix}, \quad S_p = \begin{bmatrix} 1.0 & 0.4 \\ 0.4 & 0.5 \end{bmatrix}$$

so $\mathbf d = (0.7, -0.5)^\top$ and $|S_p| = 0.34$. The two univariate pooled
$t$ statistics are $1.63$ and $-1.65$ on 20 degrees of freedom, with two-sided
$p$-values $0.118$ and $0.114$. Neither is significant. The squared
Mahalanobis distance is
$\mathbf d^\top S_p^{-1}\mathbf d = (0.5 \cdot 0.49 + 2 \cdot 0.4 \cdot 0.35 + 1.0 \cdot 0.25)/0.34 = 2.279$,
so $T^2 = (120/22)(2.279) = 12.43$ and $F = (19/40)(12.43) = 5.91$ on $(2, 19)$
degrees of freedom. The 5% critical value is $3.52$, and $p = 0.010$. Supplier
1 is thicker but weaker, a pairing that the positive correlation in $S_p$ makes
rare.

## MANOVA and Wilks' lambda

With $g$ groups and $n$ units, split the total cross-product matrix into the
within-group matrix $W$ and the between-group matrix
$B = \sum_k n_k(\bar{\mathbf x}_k - \bar{\mathbf x})(\bar{\mathbf x}_k - \bar{\mathbf x})^\top$.
Under normality and a common $\Sigma$, $W \sim W_p(n-g, \Sigma)$. Under
equal means, $B \sim W_p(g-1, \Sigma)$, independent of $W$. This is the matrix
form of Cochran's theorem from [The linear model](/book/22-the-linear-model).
The likelihood ratio test gives **Wilks' lambda**

$$\Lambda = \frac{|W|}{|W + B|} = \prod_{i} \frac{1}{1 + \theta_i}$$

where the $\theta_i$ are the eigenvalues of $W^{-1}B$. Bartlett's approximation
$-\big(n - 1 - \tfrac{p+g}{2}\big)\log\Lambda \approx \chi^2_{p(g-1)}$ serves in
general, and exact $F$ forms exist for $p \le 2$ or $g \le 3$. Pillai's trace
$\sum_i \theta_i/(1+\theta_i)$, the Lawley-Hotelling trace $\sum_i \theta_i$, and
Roy's largest root $\theta_1$ summarise the same eigenvalues differently. None
is uniformly most powerful, because the alternative has several dimensions. With $g = 2$, $B$ has rank one and
$\Lambda = (1 + T^2/(n-2))^{-1}$. For the suppliers this gives
$\Lambda = 0.617$.

## Principal components

The first principal component of $\mathbf X$ is $\mathbf g_1^\top \mathbf X$, where
$\mathbf g_1$ maximises $\operatorname{Var}(\mathbf a^\top \mathbf X)$ over unit
vectors. By the Rayleigh quotient, $\mathbf g_1$ is the leading
eigenvector of $\Sigma$, and the variance it captures is the largest eigenvalue
$\lambda_1$. The $k$th component maximises the same quantity orthogonally to the
first $k-1$ components. The components are uncorrelated, and they split the
total variance $\operatorname{tr}\Sigma = \sum_j \lambda_j$.

The sample version replaces $\Sigma$ with $S$. For the suppliers' $S_p$, the
eigenvalues are $(1.5 \pm \sqrt{0.89})/2$, which gives $1.222$ and $0.278$. The
first component, along $(0.875, 0.485)$, carries 81% of the variance. The mean
difference, however, lies mostly along the second component: of
$\mathbf d^\top S_p^{-1}\mathbf d = 2.279$, the second component contributes
$2.167$. The direction with the most spread need not be the direction that
separates groups.

**Theorem (Anderson, 1963).** Suppose the data are normal, $p$ is fixed, and the
eigenvalues $\lambda_1 > \dots > \lambda_p$ are distinct. Then the sample
eigenvalues $l_j$ of $S$ satisfy
$\sqrt n(l_j - \lambda_j) \xrightarrow{d} N(0, 2\lambda_j^2)$, independently
across $j$. The scaled sample eigenvectors $\sqrt n(\hat{\mathbf g}_j - \mathbf g_j)$ are
asymptotically normal too, with covariance $\sum_{k \ne j} \lambda_j\lambda_k(\lambda_j - \lambda_k)^{-2}\mathbf g_k\mathbf g_k^\top$.
The proof perturbs the eigen-equation to first order. Outside
normality, the $2\lambda_j^2$ picks up a fourth-moment term.

## Factor analysis

The $m$-factor model writes $\mathbf X = \mu + L\mathbf F + \boldsymbol\varepsilon$,
with $p \times m$ loadings $L$, uncorrelated factors
$\operatorname{Cov}(\mathbf F) = I_m$, and independent errors with diagonal
covariance $\Psi$. It implies

$$\Sigma = LL^\top + \Psi$$

**Identifiability.** For orthogonal $T$, the loadings $LT$ fit equally well, so
$L$ is identified at best up to rotation. Maximum likelihood fixes a rotation by
requiring $L^\top\Psi^{-1}L$ to be diagonal. After that constraint, the model
leaves $s = \tfrac12[(p-m)^2 - (p+m)]$ degrees of freedom, and $s \ge 0$ is
necessary for the model to be testable. One factor on three variables has
$s = 0$, so it is just-identified. After fitting, the analyst rotates for
interpretation. Varimax maximises the variance of the squared loadings in each
column.
The likelihood ratio test of $m$ factors is asymptotically $\chi^2_s$.

## Discriminant analysis

Suppose class $k$ has prior $\pi_k$ and is $N_p(\mu_k, \Sigma_k)$. The Bayes rule
assigns $\mathbf x$ to the class with the largest
$\log\pi_k - \tfrac12\log|\Sigma_k| - \tfrac12(\mathbf x - \mu_k)^\top\Sigma_k^{-1}(\mathbf x - \mu_k)$.
This is **quadratic discriminant analysis**. When all $\Sigma_k = \Sigma$, the
quadratic terms cancel, and for two classes the rule becomes linear:

$$\text{assign to class 1 if } (\mu_1 - \mu_2)^\top\Sigma^{-1}\Big(\mathbf x - \frac{\mu_1 + \mu_2}{2}\Big) > \log\frac{\pi_2}{\pi_1}$$

With equal priors, each misclassification probability is $\Phi(-\Delta/2)$,
where $\Delta^2 = (\mu_1 - \mu_2)^\top\Sigma^{-1}(\mu_1 - \mu_2)$. Fisher reached
the same direction without normality, by maximising
$(\mathbf a^\top(\mu_1 - \mu_2))^2/\mathbf a^\top\Sigma\mathbf a$, which gives
$\mathbf a \propto \Sigma^{-1}(\mu_1 - \mu_2)$, the maximiser in the
union-intersection argument. For the suppliers,
$S_p^{-1}\mathbf d = (1.62, -2.29)^\top$. Treating the estimates as the truth,
$\Delta = 1.51$ and the error rate is $\Phi(-0.755) = 0.225$. A test can
reject strongly while classification of a single sheet stays poor. With $g$
classes, Fisher's discriminants are the eigenvectors of $W^{-1}B$, and there
are at most $\min(p, g-1)$ of them.

## Canonical correlation

Partition $\mathbf X = (\mathbf X^{(1)}, \mathbf X^{(2)})$ with covariance
blocks $\Sigma_{11}, \Sigma_{12}, \Sigma_{22}$. The first canonical pair
maximises $\operatorname{corr}(\mathbf a^\top\mathbf X^{(1)}, \mathbf b^\top\mathbf X^{(2)})$.
Whitening both blocks turns this into a singular value problem for
$\Sigma_{11}^{-1/2}\Sigma_{12}\Sigma_{22}^{-1/2}$, so the squared canonical
correlations $\rho_i^2$ are the eigenvalues of
$\Sigma_{11}^{-1}\Sigma_{12}\Sigma_{22}^{-1}\Sigma_{21}$. There are
$\min(p_1, p_2)$ of them. With sample canonical correlations $r_i$, the
likelihood ratio test of $\Sigma_{12} = 0$ uses

$$-\Big(n - 1 - \frac{p_1 + p_2 + 1}{2}\Big)\sum_i \log(1 - r_i^2) \approx \chi^2_{p_1p_2}$$

If $\mathbf X^{(2)}$ is a set of $g - 1$ group indicator variables, then
$r_i^2 = \theta_i/(1+\theta_i)$ and $\prod_i(1 - r_i^2)$ is Wilks' $\Lambda$.
MANOVA, Fisher's discriminants, and canonical correlation are one calculation.

## Where the conditions bite

**$T^2$ does not exist when $p \ge n$.** $S$ has rank at most $n-1$, so it is
singular. When $p$ is a sizeable fraction of $n$, the test exists but is weak,
because inverting the small eigenvalues of $S$ amplifies noise. Bai and
Saranadasa (1996) showed that, as $p/n$ approaches one, the two-sample $T^2$
loses power that a statistic built on $\lVert\bar{\mathbf X}_1 - \bar{\mathbf X}_2\rVert^2$,
which never inverts $S$, keeps.

**Equal eigenvalues make components arbitrary.** If $\lambda_1 = \lambda_2$,
any rotation of the two eigenvectors is equally valid, and the sample
eigenvectors wander from sample to sample, as the
$(\lambda_1 - \lambda_2)^{-2}$ in Anderson's formula predicts. Components are
also not scale invariant: a correlation matrix and a covariance matrix give
different components.

**Heywood cases.** For one factor on three standardised variables,
$\ell_1^2 = \rho_{12}\rho_{13}/\rho_{23}$. Correlations $0.9$, $0.7$, and $0.5$
give $\ell_1^2 = 1.26$, so $\psi_1 = 1 - \ell_1^2 = -0.26$. The matrix is a valid
correlation matrix that no one-factor model can produce.

**MANOVA rests on a common $\Sigma$.** With unequal group covariances and
unequal group sizes, Wilks' $\Lambda$ can have a size far from nominal. Pillai's
trace is usually the most robust. Box's $M$, a corrected likelihood ratio test of
equal group covariances, and the sphericity test of $\Sigma = \sigma^2 I$ are
built from the same Wishart determinants, but $M$ is too sensitive to
non-normality to act as a gatekeeper.

## Stepping up

Every result here fixes $p$ and lets $n$ grow. The research tier lets them
grow together. Then the eigenvalues of $S$ spread along the Marchenko-Pastur
law even when $\Sigma = I$, and a large population eigenvalue shows in the
sample only above a sharp threshold, the BBP phase transition. Sparse principal
components can be detected from few samples, but no known fast algorithm does
it. $T^2$ gives way to tests built for $p > n$. The eigenvectors of covariance
and cross-covariance reappear in linear autoencoders, in similarity measures
between neural networks, and in self-supervised learning objectives.
