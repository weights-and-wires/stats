---
tier: postgrad
minutes: 24
sources:
  - title: "Casella and Berger, Statistical Inference, chapters 11 and 12"
    url: "https://www.routledge.com/Statistical-Inference/Casella-Berger/p/book/9781032593036"
  - title: "Cambridge Part IB Statistics, lecture notes (linear models chapters)"
    url: "https://dec41.user.srcf.net/notes/IB_L/statistics.pdf"
  - title: "Shalizi, CMU 36-401 Modern Regression, lecture notes"
    url: "https://www.stat.cmu.edu/~cshalizi/mreg/15/"
  - title: "Pötscher and Preinerstorfer, A modern Gauss-Markov theorem? Really?"
    url: "https://arxiv.org/abs/2203.01425"
  - title: "Portnoy (2022), Linearity of unbiased linear model estimators"
    url: "https://pdxscholar.library.pdx.edu/mth_fac/350"
  - title: "White (1980), A heteroskedasticity-consistent covariance matrix estimator"
    url: "https://doi.org/10.2307/1912934"
---

The core tier stated Cochran's theorem with a one-line reason, gave two
formulas for the $F$ statistic and said they agree, defined estimability, and
proved Gauss-Markov. This page proves the parts it called standard and adds
what it left out. It proves Cochran's theorem in full, including the step
that complementary projections are mutually orthogonal. It derives the
restricted least-squares estimator, shows the two $F$ formulas are one
identity, and identifies the $F$ test as a likelihood ratio test with a
computable power function. It proves the estimability criterion and works it
on the gardener's data with three different generalised inverses. It
separates what Gauss-Markov claims from four stronger claims people read
into it. And it treats a random design properly, where one measure-theoretic
condition decides whether the unconditional variance of $\hat{\boldsymbol\beta}$
is finite at all.

## Cochran's theorem, proved

**Lemma 1.** A symmetric idempotent matrix $P$ has eigenvalues in
$\{0, 1\}$, $\operatorname{rank}(P) = \operatorname{tr}(P)$, and
$\mathbf v^\top P\mathbf v = \lVert P\mathbf v\rVert^2$. If $Q$ is an
$n \times r$ matrix whose columns form an orthonormal basis of
$\operatorname{col}(P)$, then $P = QQ^\top$.

*Proof.* If $P\mathbf v = \lambda\mathbf v$ with $\mathbf v \ne \mathbf 0$,
then $\lambda\mathbf v = P^2\mathbf v = \lambda^2\mathbf v$, so
$\lambda \in \{0,1\}$. A symmetric matrix is orthogonally diagonalisable, so
its rank is the number of unit eigenvalues, which is the trace. The identity
$\mathbf v^\top P\mathbf v = \mathbf v^\top P^\top P\mathbf v$ gives the third
claim. For the last, $QQ^\top$ and $P$ agree on $\operatorname{col}(P)$,
where both act as the identity, and on its orthogonal complement, where
both vanish, because $P\mathbf w = \mathbf 0$ for $\mathbf w \perp \operatorname{col}(P)$
by symmetry. $\square$

**Theorem 1 (Cochran).** Let $I_n = P_1 + \dots + P_m$ with each $P_i$
symmetric and idempotent of rank $r_i$. Then $P_iP_j = 0$ for $i \ne j$ and
$\sum_i r_i = n$. If $\mathbf z \sim N(\boldsymbol\mu, I_n)$, the quadratic
forms $\mathbf z^\top P_i\mathbf z$ are independent, and
$\mathbf z^\top P_i\mathbf z \sim \chi^2_{r_i}(\lVert P_i\boldsymbol\mu\rVert^2)$,
a noncentral chi-square that is central when $P_i\boldsymbol\mu = \mathbf 0$.

*Proof.* Taking traces, $n = \sum_i \operatorname{tr}(P_i) = \sum_i r_i$ by
Lemma 1. For orthogonality, fix $i \ne j$ and $\mathbf v \in \operatorname{col}(P_i)$.
Every $P_l$ is positive semidefinite, so

$$\lVert\mathbf v\rVert^2 = \mathbf v^\top I_n\mathbf v \ge \mathbf v^\top P_i\mathbf v + \mathbf v^\top P_j\mathbf v = \lVert\mathbf v\rVert^2 + \lVert P_j\mathbf v\rVert^2$$

which forces $P_j\mathbf v = \mathbf 0$. So $P_jP_i = 0$, and the column
spaces are mutually orthogonal. Choose an orthonormal basis $Q_i$ of each.
The dimensions add to $n$, so $Q = [Q_1, \dots, Q_m]$ is an $n \times n$
orthogonal matrix, and $\mathbf w = Q^\top\mathbf z \sim N(Q^\top\boldsymbol\mu, I_n)$
has independent coordinates. By Lemma 1,
$\mathbf z^\top P_i\mathbf z = \lVert Q_i^\top\mathbf z\rVert^2$, a sum of
squares over the $i$-th block of $\mathbf w$. Distinct blocks are
independent. Block $i$ has $r_i$ unit-variance normals with mean vector
$Q_i^\top\boldsymbol\mu$, whose squared length is
$\lVert Q_iQ_i^\top\boldsymbol\mu\rVert^2 = \lVert P_i\boldsymbol\mu\rVert^2$.
$\square$

**The linear model as an instance.** Let $\mathbf z = \mathbf y/\sigma$ and
decompose $I = H + (I - H)$. Then
$\text{RSS}/\sigma^2 = \mathbf z^\top(I-H)\mathbf z$ is central
$\chi^2_{n-p}$, because $(I-H)X\boldsymbol\beta = \mathbf 0$. The
independence of $\hat{\boldsymbol\beta}$ and RSS is not literally a statement
about two quadratic forms, since $\hat{\boldsymbol\beta}$ is a vector. The
same geometry gives it directly. $H\mathbf y$ and $(I-H)\mathbf y$ are jointly
Gaussian with cross-covariance $\sigma^2H(I-H) = 0$, so they are
independent. Then $\hat{\boldsymbol\beta} = (X^\top X)^{-1}X^\top H\mathbf y$
is a function of the first and RSS of the second.

## The restricted fit, the F statistic, and its power

Let $C$ be $q \times p$ of rank $q$, and test $H_0: C\boldsymbol\beta = \mathbf d$.
Write $A = (X^\top X)^{-1}$.

**Lemma 2 (restricted least squares).** The minimiser of
$\lVert\mathbf y - X\boldsymbol\beta\rVert^2$ subject to $C\boldsymbol\beta = \mathbf d$ is

$$\tilde{\boldsymbol\beta} = \hat{\boldsymbol\beta} - AC^\top(CAC^\top)^{-1}(C\hat{\boldsymbol\beta} - \mathbf d)$$

and $\operatorname{RSS}(\tilde{\boldsymbol\beta}) - \operatorname{RSS}(\hat{\boldsymbol\beta}) = (C\hat{\boldsymbol\beta} - \mathbf d)^\top(CAC^\top)^{-1}(C\hat{\boldsymbol\beta} - \mathbf d)$.

*Proof.* By the completing-the-square identity,
$\operatorname{RSS}(\boldsymbol\beta) = \operatorname{RSS}(\hat{\boldsymbol\beta}) + (\boldsymbol\beta - \hat{\boldsymbol\beta})^\top A^{-1}(\boldsymbol\beta - \hat{\boldsymbol\beta})$
for every $\boldsymbol\beta$. So the constrained problem is to minimise
$\boldsymbol\delta^\top A^{-1}\boldsymbol\delta$ over
$\boldsymbol\delta = \boldsymbol\beta - \hat{\boldsymbol\beta}$ subject to
$C\boldsymbol\delta = -(C\hat{\boldsymbol\beta} - \mathbf d) =: -\mathbf u$.
The Lagrange condition $A^{-1}\boldsymbol\delta = C^\top\boldsymbol\lambda$
gives $\boldsymbol\delta = AC^\top\boldsymbol\lambda$, and the constraint gives
$\boldsymbol\lambda = -(CAC^\top)^{-1}\mathbf u$. The objective is strictly
convex, so this is the minimiser. Substituting,
$\boldsymbol\delta^\top A^{-1}\boldsymbol\delta = \mathbf u^\top(CAC^\top)^{-1}CAC^\top(CAC^\top)^{-1}\mathbf u = \mathbf u^\top(CAC^\top)^{-1}\mathbf u$.
$\square$

This proves that the core tier's two expressions for $F$, the Wald form in
$C\hat{\boldsymbol\beta} - \mathbf d$ and the compare-two-fits form, are the
same number. Write $\operatorname{RSS}_0 = \operatorname{RSS}(\tilde{\boldsymbol\beta})$
and $\operatorname{RSS}_1 = \operatorname{RSS}(\hat{\boldsymbol\beta})$.

**Distribution under any $\boldsymbol\beta$.** Since
$C\hat{\boldsymbol\beta} - \mathbf d \sim N\big(C\boldsymbol\beta - \mathbf d,\ \sigma^2CAC^\top\big)$
and is independent of $\operatorname{RSS}_1$,

$$F = \frac{(\operatorname{RSS}_0 - \operatorname{RSS}_1)/q}{\operatorname{RSS}_1/(n-p)} \sim F_{q,\,n-p}(\lambda), \qquad \lambda = \frac{(C\boldsymbol\beta - \mathbf d)^\top(CAC^\top)^{-1}(C\boldsymbol\beta - \mathbf d)}{\sigma^2}$$

a noncentral $F$ that is central exactly under $H_0$. The power of the level
$\alpha$ test is $P\big(F_{q,n-p}(\lambda) > F_{q,n-p,\alpha}\big)$. It depends
on $\boldsymbol\beta$ and $\sigma$ only through $\lambda$ and increases in
$\lambda$. For one-way ANOVA, $\lambda = \sum_j n_j(\mu_j - \bar\mu)^2/\sigma^2$,
the quantity the undergraduate deep dive found in $\mathbb{E}[\text{SSB}]$.

A worked instance: three groups with true means $11, 13, 12$ and $\sigma = 1.5$,
with $n$ plants per group. Then $\lambda = 2n/2.25$. With the gardener's $n = 4$,
$\lambda = 3.56$ and the power at $\alpha = 0.05$ is only $0.28$. It reaches
$0.71$ at $n = 10$ and first exceeds $0.8$ at $n = 12$, where it is $0.804$.

**The likelihood ratio.** Under normal errors the profile log-likelihood is
$-\tfrac n2\log(\operatorname{RSS}(\boldsymbol\beta)/n) - \tfrac n2$ plus a
constant. So

$$-2\log\Lambda = n\log\frac{\operatorname{RSS}_0}{\operatorname{RSS}_1} = n\log\left(1 + \frac{q}{n-p}F\right)$$

a strictly increasing function of $F$. The exact $F$ test is therefore the
likelihood ratio test of [optimal tests](/book/19-optimal-tests), with the
chi-square calibration replaced by an exact one. As $n \to \infty$ with $q$
and $p$ fixed, $n\log(1 + qF/(n-p)) - qF \xrightarrow{p} 0$, and Wilks's
$\chi^2_q$ limit is recovered. No uniformly most powerful test exists,
even for $q = 1$ against two-sided alternatives, where the $t$ test is
uniformly most powerful unbiased instead. The $F$ test is
uniformly most powerful among tests invariant under the natural group of
translations within the null space, rotations, and rescaling. That is the
content of the linear-hypothesis chapter of Lehmann and Romano, and it is
why its power depends only on $\lambda$.

**Scheffé's intervals come from the same ellipsoid.** Take $C = I_p$, so
$q = p$. Cauchy-Schwarz in the inner product defined by $A$ gives, for every
$\mathbf c \ne \mathbf 0$,

$$\frac{\big(\mathbf c^\top(\hat{\boldsymbol\beta} - \boldsymbol\beta)\big)^2}{\mathbf c^\top A\mathbf c} \le (\hat{\boldsymbol\beta} - \boldsymbol\beta)^\top A^{-1}(\hat{\boldsymbol\beta} - \boldsymbol\beta)$$

with equality at $\mathbf c = A^{-1}(\hat{\boldsymbol\beta} - \boldsymbol\beta)$.
The right side divided by $p\hat\sigma^2$ is $F_{p,n-p}$. So the supremum
over all $\mathbf c$ of the squared $t$ statistics is exactly $p$ times an
$F$ variable, and

$$P\left(\mathbf c^\top\boldsymbol\beta \in \mathbf c^\top\hat{\boldsymbol\beta} \pm \sqrt{p\,F_{p,n-p,\alpha}}\;\hat\sigma\sqrt{\mathbf c^\top A\mathbf c} \ \text{for every } \mathbf c\right) = 1 - \alpha$$

These intervals hold simultaneously for infinitely many linear combinations,
including every contrast chosen after looking at the data. That is the
family-wise error control of [many tests at once](/book/21-many-tests-at-once),
obtained exactly rather than through Bonferroni. Restricting $\mathbf c$ to
the row space of a $q \times p$ matrix $C$ replaces $p$ by $q$. The $F$ test
rejects $H_0: C\boldsymbol\beta = \mathbf d$ exactly when some interval in
that family excludes its hypothesised value.

## Estimability, proved and computed

Let $\operatorname{rank}(X) = r < p$. A linear function $\mathbf c^\top\boldsymbol\beta$
is **estimable** if some linear unbiased estimator $\mathbf a^\top\mathbf y$
exists, meaning $\mathbb{E}[\mathbf a^\top\mathbf y] = \mathbf c^\top\boldsymbol\beta$
for every $\boldsymbol\beta$.

**Theorem 2.** The following are equivalent.

1. $\mathbf c^\top\boldsymbol\beta$ is estimable.
2. $\mathbf c \in \operatorname{row}(X)$, that is, $\mathbf c = X^\top\mathbf a$
   for some $\mathbf a$.
3. $\mathbf c^\top\hat{\boldsymbol\beta}$ takes the same value for every
   solution $\hat{\boldsymbol\beta}$ of the normal equations.

In that case $\mathbf c^\top\hat{\boldsymbol\beta}$ is the best linear
unbiased estimator of $\mathbf c^\top\boldsymbol\beta$.

*Proof.* Statements 1 and 2 are equivalent because
$\mathbb{E}[\mathbf a^\top\mathbf y] = \mathbf a^\top X\boldsymbol\beta$ equals
$\mathbf c^\top\boldsymbol\beta$ for all $\boldsymbol\beta$ exactly when
$X^\top\mathbf a = \mathbf c$. Solutions of the normal equations differ by
elements of $\operatorname{null}(X^\top X) = \operatorname{null}(X)$. Statement
3 says $\mathbf c \perp \operatorname{null}(X)$, which is the same as
$\mathbf c \in \operatorname{row}(X)$. For the last claim, write
$\mathbf c^\top\hat{\boldsymbol\beta} = \mathbf a^\top X\hat{\boldsymbol\beta} = \mathbf a^\top H\mathbf y$,
which is well defined because $H$ is the projection onto $\operatorname{col}(X)$
whatever generalised inverse builds it. Any other linear unbiased estimator
is $(\mathbf a^\top H + \mathbf g^\top)\mathbf y$ with $\mathbf g^\top X = \mathbf 0$.
Then $H\mathbf g = \mathbf 0$, so the cross-covariance
$\sigma^2\mathbf a^\top H\mathbf g$ vanishes and the variance is
$\sigma^2(\lVert H\mathbf a\rVert^2 + \lVert\mathbf g\rVert^2)$, minimised at
$\mathbf g = \mathbf 0$. $\square$

**Computed on the gardener's data.** Parameterise one-way ANOVA with an
intercept and all three indicators, so $\boldsymbol\beta = (\beta_0, \alpha_A, \alpha_B, \alpha_C)$
and $X$ is $12 \times 4$ of rank 3. The table below shows three solutions of
the normal equations, each from a valid generalised inverse $G$ with
$X^\top XGX^\top X = X^\top X$.

| Generalised inverse | $\beta_0$ | $\alpha_A$ | $\alpha_B$ | $\alpha_C$ | $\alpha_B - \alpha_A$ | $\beta_0 + \alpha_A$ |
|---|---|---|---|---|---|---|
| Moore-Penrose | 9.0 | 2.5 | 6.0 | 0.5 | 3.5 | 11.5 |
| Delete row and column for $\beta_0$ | 0 | 11.5 | 15.0 | 9.5 | 3.5 | 11.5 |
| Delete row and column for $\alpha_A$ | 11.5 | 0 | 3.5 | $-2.0$ | 3.5 | 11.5 |

The individual entries move freely. The contrast $\alpha_B - \alpha_A$ and
the group mean $\beta_0 + \alpha_A$ do not, as Theorem 2 says. The
Moore-Penrose solution is the one of minimum Euclidean norm. The third row is
the core tier's baseline coding, recovered as one generalised inverse among
many.

## What Gauss-Markov does not claim

Gauss-Markov is optimality within linear unbiased estimators under
$\operatorname{Var}(\boldsymbol\varepsilon) = \sigma^2 I$. Three stronger
readings are common, and each needs its own argument or fails outright.

**Among all unbiased estimators, under normality: true.** With Gaussian
errors, $(\hat{\boldsymbol\beta}, \operatorname{RSS})$ is a complete
sufficient statistic for $(\boldsymbol\beta, \sigma^2)$ in a full-rank
exponential family. Each $\mathbf c^\top\hat{\boldsymbol\beta}$ is unbiased
and a function of it, so Lehmann-Scheffé makes it the uniformly minimum
variance unbiased estimator, beating nonlinear unbiased rivals too. See
[sufficiency and data reduction](/book/15-sufficiency-and-data-reduction).
This argument needs the Gaussian family. Gauss-Markov does not.

**Among all estimators, under other errors: false.** With Laplace errors of
scale $b$, least absolute deviations has asymptotic variance
$(4f(0)^2)^{-1}(X^\top X)^{-1}$ with $f(0) = 1/(2b)$, which is
$b^2(X^\top X)^{-1}$. OLS has $2b^2(X^\top X)^{-1}$. The asymptotic relative
efficiency is 2. In the location case, a simulation with $n = 201$ gives a
variance ratio of $1.80$ for mean against median, approaching 2 as $n$
grows. The general ratio is $4f(0)^2\sigma^2$, which is $2/\pi \approx 0.64$
for normal errors, so the median is worse there. Neither estimator dominates
across error laws. The maximum likelihood estimator for the true law is the
efficient one.

**Among all estimators, under squared-error risk: false for $p \ge 3$.** In
the canonical model with $X^\top X = I_p$, $\hat{\boldsymbol\beta} \sim N(\boldsymbol\beta, \sigma^2 I_p)$,
and the James-Stein estimator
$\big(1 - (p-2)\sigma^2/\lVert\hat{\boldsymbol\beta}\rVert^2\big)\hat{\boldsymbol\beta}$
has strictly smaller total mean squared error than $\hat{\boldsymbol\beta}$
for every $\boldsymbol\beta$ when $p \ge 3$. OLS is inadmissible. The
estimator is biased and nonlinear, so no theorem is contradicted.
Shrinkage returns in [model selection and regularisation](/book/25-model-selection-and-regularisation).

**Unbiased for every error law: the 2022 debate.** Hansen (2022) published a
"modern" Gauss-Markov theorem, which drops the linearity restriction and asks
instead for unbiasedness over every error distribution with the given first
two moments. Pötscher and Preinerstorfer showed that the published results
either coincide with the classical Gauss-Markov and Aitken theorems or add
assumptions foreign to them.
[Portnoy (2022)](https://pdxscholar.library.pdx.edu/mth_fac/350) proved the
underlying fact in general: a measurable estimator unbiased over a
moderately large family of error distributions must be linear. The mechanism
is visible in the smallest case.

**Lemma 3.** Let $n = 1$, $y = \mu + \varepsilon$, and suppose $T(y)$
satisfies $\mathbb{E}[T(\mu + \varepsilon)] = \mu$ for every $\mu \in \mathbb{R}$
and every $\varepsilon$ with mean zero and finite variance. Then $T(y) = y$.

*Proof.* The degenerate law $\varepsilon = 0$ gives $T(\mu) = \mu$. For
$a, b > 0$, the two-point law putting mass $b/(a+b)$ at $-a$ and $a/(a+b)$ at
$b$ has mean zero. Unbiasedness gives
$b\,(T(\mu - a) - \mu) + a\,(T(\mu + b) - \mu) = 0$, that is,

$$\frac{T(\mu - a) - \mu}{-a} = \frac{T(\mu + b) - \mu}{b}$$

So $(T(x) - \mu)/(x - \mu)$ equals a constant $c_\mu$ for all $x \ne \mu$,
and $T(x) = \mu + c_\mu(x - \mu)$. Comparing the formulas for two
values of $\mu$ at a common $x$ shows that $c_\mu$ is a constant $c$ and
$(1 - c)\mu$ does not depend on $\mu$, so $c = 1$. $\square$

Unbiasedness over a nonparametric family already forces linearity here.
Asking for it adds nothing that the linear class did not already contain.

**When OLS is already GLS.** The core tier stated Aitken's theorem. Its proof
is Gauss-Markov applied to $V^{-1/2}\mathbf y = V^{-1/2}X\boldsymbol\beta + V^{-1/2}\boldsymbol\varepsilon$,
whose errors have covariance $\sigma^2 I$. A sharper question is when the
two estimators coincide for every $\mathbf y$. The GLS normal equations are
$X^\top V^{-1}(\mathbf y - X\boldsymbol\beta) = \mathbf 0$. The OLS
residual ranges over all of $\operatorname{col}(X)^\perp$ as $\mathbf y$
varies, so OLS solves them for every $\mathbf y$ exactly when
$V^{-1}X$ is orthogonal to that complement, that is,
$\operatorname{col}(V^{-1}X) \subseteq \operatorname{col}(X)$. Since $V$ is
invertible, this is equivalent to $\operatorname{col}(VX) = \operatorname{col}(X)$,
Kruskal's condition. Equicorrelated errors with an intercept in the model
satisfy it. Unequal variances usually do not. With $X = \mathbf 1_2$ and
$V = \operatorname{diag}(1, 4)$, $V\mathbf 1 = (1, 4)^\top$ is not a multiple
of $\mathbf 1$. GLS then weights the two observations $4/5$ and $1/5$, and
OLS weights them equally.

## Random design, and when the variance is finite

The core tier conditioned on $X$ throughout. When the rows $\mathbf x_i$ are
random, unbiasedness needs $\mathbb{E}[\boldsymbol\varepsilon \mid X] = \mathbf 0$
almost surely. Then $\mathbb{E}[\hat{\boldsymbol\beta} \mid X] = \boldsymbol\beta$,
and the tower property gives $\mathbb{E}[\hat{\boldsymbol\beta}] = \boldsymbol\beta$,
provided $\hat{\boldsymbol\beta}$ is integrable. Mere uncorrelatedness,
$\mathbb{E}[\mathbf x_i\varepsilon_i] = \mathbf 0$, is enough for
consistency but not for finite-sample unbiasedness. If
$\operatorname{Var}(\boldsymbol\varepsilon \mid X) = \sigma^2 I$, the law of
total variance gives

$$\operatorname{Var}(\hat{\boldsymbol\beta}) = \sigma^2\,\mathbb{E}\big[(X^\top X)^{-1}\big]$$

and this expectation need not be finite. For Gaussian rows,
$\mathbf x_i \sim N(\mathbf 0, \Sigma)$ independently, $X^\top X$ is Wishart
with $n$ degrees of freedom, and

$$\mathbb{E}\big[(X^\top X)^{-1}\big] = \frac{\Sigma^{-1}}{n - p - 1} \qquad (n > p + 1)$$

A simulation with $p = 3$, $n = 10$, and $\Sigma = I$ returns diagonal
entries of $0.166$ to $0.168$, against $1/6$. At $n = p + 1$ the
expectation is infinite. For $p = 1$, $n = 2$, and $\Sigma = 1$, the scalar
$X^\top X$ is $\chi^2_2$, and $\mathbb{E}[1/\chi^2_2] = \int_0^\infty \tfrac{1}{2x}e^{-x/2}\,dx = \infty$.
So OLS with two Gaussian design points has a finite variance given every
design, and an infinite unconditional variance. Conditional and
unconditional statements genuinely differ, and the difference sits in the
lower tail of the smallest eigenvalue of $X^\top X$. The research deep dive
builds its exact ridgeless risk formulas on this inverse-Wishart identity.

**The sandwich as the random-design variance.** Drop the assumption of
constant conditional variance, and even the assumption that the conditional
mean is linear. Take independent and identically distributed pairs
$(\mathbf x_i, y_i)$, define $\boldsymbol\beta$ as the coefficient of the
best linear predictor of $y_i$ given $\mathbf x_i$, so that
$\varepsilon_i = y_i - \mathbf x_i^\top\boldsymbol\beta$ satisfies only
$\mathbb{E}[\mathbf x_i\varepsilon_i] = \mathbf 0$, and write
$Q = \mathbb{E}[\mathbf x_i\mathbf x_i^\top]$ and
$\Omega = \mathbb{E}[\varepsilon_i^2\mathbf x_i\mathbf x_i^\top]$. The
law of large numbers and the central limit theorem applied to
$n^{-1}X^\top X$ and $n^{-1/2}X^\top\boldsymbol\varepsilon$ give

$$\sqrt n(\hat{\boldsymbol\beta} - \boldsymbol\beta) \xrightarrow{d} N\big(\mathbf 0,\ Q^{-1}\Omega Q^{-1}\big)$$

when $Q$ is invertible and $\Omega$ is finite. White's estimator replaces
$Q$ and $\Omega$ by their sample analogues with $e_i^2$ in place of
$\varepsilon_i^2$. It is consistent when the regressors and errors have
enough finite moments, fourth moments in the usual statement. The sandwich
is not a correction bolted onto the model. It is the sampling variance of
OLS as an estimate of the best linear predictor, which is what OLS estimates
when the linear model is only an approximation, and it reduces to
$\sigma^2Q^{-1}$ exactly when $\Omega = \sigma^2 Q$.

## Further reading

- [Casella and Berger, Statistical Inference](https://www.routledge.com/Statistical-Inference/Casella-Berger/p/book/9781032593036),
  chapters 11 and 12. ANOVA and regression at this tier's level, with the
  distribution theory and the simultaneous-inference material.
- [Cambridge Part IB Statistics notes](https://dec41.user.srcf.net/notes/IB_L/statistics.pdf).
  Compact student notes of the Cambridge course, whose linear-model chapters
  prove the projection results, the $F$ test, and Cochran-type
  decompositions.
- [Shalizi, CMU 36-401 Modern Regression](https://www.stat.cmu.edu/~cshalizi/mreg/15/).
  Long, careful lecture notes on the matrix theory, diagnostics, and the
  random-design point of view.
- [Pötscher and Preinerstorfer, A modern Gauss-Markov theorem? Really?](https://arxiv.org/abs/2203.01425).
  The reply to Hansen (2022), with the classical theorems restated precisely
  and a careful account of what unbiasedness over large families implies.
- [White (1980)](https://doi.org/10.2307/1912934). The sandwich covariance
  estimator, which keeps inference valid when the equal-variance assumption
  behind Gauss-Markov fails.
