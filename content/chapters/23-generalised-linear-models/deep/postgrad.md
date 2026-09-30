---
tier: postgrad
minutes: 28
sources:
  - title: "Fahrmeir and Kaufmann (1985), Consistency and asymptotic normality of the maximum likelihood estimator in generalized linear models, Annals of Statistics 13(1)"
    url: "https://doi.org/10.1214/aos/1176346597"
  - title: "Hjort and Pollard (1993, arXiv 2011), Asymptotics for minimisers of convex processes"
    url: "https://arxiv.org/abs/1107.3806"
  - title: "Kosmidis and Firth (2021), Jeffreys-prior penalty, finiteness and shrinkage in binomial-response generalized linear models"
    url: "https://arxiv.org/abs/1812.01938"
  - title: "Germán Rodríguez, Appendix B: Generalized linear model theory"
    url: "https://grodri.github.io/glms/notes/a2.pdf"
  - title: "Nelder and Wedderburn (1972), Generalized linear models, JRSS A 135(3)"
    url: "https://doi.org/10.2307/2344614"
---

The core tier proved concavity under the canonical link, stated the three
asymptotic tests, and named separation, Firth's correction, and generalised
estimating equations. This page supplies the proofs it pointed to and the
counterexamples that show each condition doing work. It derives every moment of
the family from one identity, proves exactly when the maximum likelihood
estimate exists for logistic and Poisson regression, proves asymptotic
normality by a convexity argument that needs no separate consistency step,
shows the Wald statistic shrinking as the evidence grows, computes Firth's
estimator in closed form for a two-by-two table, and proves the optimality of
the quasi-score.

## Cumulants of the family, and the variance function that pins it down

Let $\nu$ be a $\sigma$-finite measure on $\mathbb{R}$, counting measure for
counts and Lebesgue measure for continuous responses, and let

$$f(y\mid\theta,\phi) = \exp\left\{\frac{y\theta - b(\theta)}{a(\phi)} + c(y,\phi)\right\}$$

be a density with respect to $\nu$. Write $\Theta$ for the set of $\theta$ at
which $\int\exp\{y\theta/a(\phi) + c(y,\phi)\}\,d\nu(y)$ is finite. For such
$\theta$ the normalisation says
$e^{b(\theta)/a(\phi)} = \int e^{y\theta/a(\phi) + c(y,\phi)}\,d\nu(y)$.

**Lemma 1.** For $\theta$ in the interior of $\Theta$, the cumulant generating
function of $Y$ is $K(t) = [b(\theta + a(\phi)t) - b(\theta)]/a(\phi)$ for $t$
in a neighbourhood of zero, and the $r$-th cumulant is
$\kappa_r = a(\phi)^{r-1}b^{(r)}(\theta)$.

*Proof.* Write $a = a(\phi)$. For $|t|$ small enough that
$\theta + at \in \Theta$,

$$\mathbb{E}\,e^{tY} = \int \exp\left\{\frac{y(\theta + at) - b(\theta)}{a} + c(y,\phi)\right\}d\nu(y) = \exp\left\{\frac{b(\theta+at) - b(\theta)}{a}\right\}$$

by the normalisation identity at $\theta + at$. A moment generating function
finite on a neighbourhood of zero is analytic there, and its logarithm's
derivatives at zero are the cumulants. Differentiating $K$ $r$ times gives
$a^{r-1}b^{(r)}(\theta)$. $\square$

So $\mathbb{E}Y = b'(\theta)$, $\operatorname{Var}Y = a\,b''(\theta)$, and the
third cumulant is $a^2 b'''(\theta)$, with no interchange of derivative and
integral to justify beyond analyticity of the moment generating function. One
proof covers discrete and continuous families at once because everything is an
integral against $\nu$.

**Where the interior matters.** The inverse Gaussian family has natural
parameter $\theta = -1/(2\mu^2)$ and $\Theta = (-\infty, 0]$, closed at zero.
The boundary member, $\theta = 0$, is the Lévy distribution, with density
proportional to $y^{-3/2}e^{-\lambda/(2y)}$. It is a proper distribution with
infinite mean. The lemma fails there: $b(\theta) = -\sqrt{-2\theta}$ has no
derivative at zero, matching the missing mean. A
generalised linear model whose linear predictor can reach the boundary of
$\Theta$ has left the family.

**Lemma 2 (Morris, 1982).** A natural exponential family, with $a(\phi)$ fixed, is determined
by its variance function $V$ together with the set of means it covers.

*Proof.* Since $d\mu/d\theta = b''(\theta) = V(\mu)$, the natural parameter is
$\theta(\mu) = \int d\mu/V(\mu)$ up to an additive constant, and
$b(\theta) = \int\mu(\theta)\,d\theta$ up to another. Then
$e^{b(\theta)/a}$ is the Laplace transform of the base measure
$e^{c(y,\phi)}d\nu(y)$, and a Laplace transform finite on an open interval
determines its measure. The additive constants correspond to shifting
$\theta$ and rescaling the base measure, which leave the family of
distributions unchanged. $\square$

The lemma turns a modelling assumption about spread into a choice of
distribution. $V(\mu) = \mu^2$ integrates to $\theta = -1/\mu$ and
$b(\theta) = -\ln(-\theta)$, the gamma family with $a(\phi)$ the reciprocal of
the shape. $V(\mu) = \mu + \mu^2/k$ gives the negative binomial with fixed $k$.
It also marks the limit of quasi-likelihood. The exponential dispersion model
with $V(\mu) = \mu$ and $a(\phi) = \phi$ is $Y = \phi N$ with
$N \sim \text{Poisson}(\mu/\phi)$, which lives on the lattice
$\{0, \phi, 2\phi, \dots\}$. For integer counts with $\phi = 1.8$, no member of
any exponential dispersion family has $\operatorname{Var}Y = 1.8\,\mu$.
Quasi-Poisson inference uses the two moments and nothing else, which is why it
needs the estimating-function theory at the end of this page rather than
likelihood theory.

## Existence of the estimate: a proof for logistic and Poisson regression

Concavity gives uniqueness. Existence is a separate condition on the data,
first settled for logistic regression by Albert and Anderson (1984). Write
$s_i = 2y_i - 1 \in \{-1, 1\}$. The logistic log-likelihood is

$$\ell(\boldsymbol\beta) = -\sum_{i=1}^n \ln\left(1 + e^{-s_i\mathbf{x}_i^\top\boldsymbol\beta}\right)$$

**Theorem 1.** Let $X$ have full column rank. The logistic maximum likelihood
estimate exists, and is unique, if and only if there is no
$\mathbf{v} \ne \mathbf{0}$ with $s_i\mathbf{x}_i^\top\mathbf{v} \ge 0$ for
every $i$.

*Proof.* Suppose such a $\mathbf{v}$ exists. Each term of $\ell$ is
non-decreasing in $t$ along $\boldsymbol\beta + t\mathbf{v}$. Full rank gives
$X\mathbf{v} \ne \mathbf{0}$, so some $s_i\mathbf{x}_i^\top\mathbf{v} > 0$, and
that term strictly increases. Then $\ell(\boldsymbol\beta + t\mathbf{v}) >
\ell(\boldsymbol\beta)$ for every $\boldsymbol\beta$ and $t > 0$, so no point is
a maximiser.

Suppose no such $\mathbf{v}$ exists. The function
$m(\mathbf{v}) = \min_i s_i\mathbf{x}_i^\top\mathbf{v}$ is continuous and
strictly negative on the unit sphere, which is compact, so
$m(\mathbf{v}) \le -\delta$ for some $\delta > 0$. For any
$\boldsymbol\beta \ne \mathbf{0}$, pick the $i$ attaining
$m(\boldsymbol\beta/\lVert\boldsymbol\beta\rVert)$. That single term gives

$$\ell(\boldsymbol\beta) \le -\ln\left(1 + e^{\delta\lVert\boldsymbol\beta\rVert}\right) < -\delta\lVert\boldsymbol\beta\rVert$$

The superlevel set $\{\boldsymbol\beta : \ell(\boldsymbol\beta) \ge \ell(\mathbf{0}) = -n\ln 2\}$
therefore lies inside the ball $\lVert\boldsymbol\beta\rVert \le n\ln2/\delta$.
It is closed and bounded, so the continuous $\ell$ attains its maximum there,
and strict concavity makes the maximiser unique. $\square$

The condition with "$\ge$" covers two cases. **Complete separation** has
strict inequality for every $i$. **Quasi-complete separation** allows
equality for some. The second is easy to produce. With an intercept and a
yes-or-no predictor, suppose every unit with $x_i = 1$ is a success while the
$x_i = 0$ group is mixed. The direction $\mathbf{v} = (0, 1)$ gives
$s_i\mathbf{x}_i^\top\mathbf{v} = 0$ in the mixed group and $+1$ in the other.
The slope runs to infinity while the intercept converges to the logit of the
$x = 0$ proportion.

**Theorem 2 (Poisson; Haberman, 1974; Santos Silva and Tenreyro, 2010).** Let $X$ have full column rank. The Poisson log-linear
maximum likelihood estimate exists if and only if there is no
$\mathbf{v} \ne \mathbf{0}$ with $X\mathbf{v} \le \mathbf{0}$ componentwise and
$\mathbf{x}_i^\top\mathbf{v} = 0$ at every $i$ with $y_i > 0$.

*Proof sketch.* Along $\boldsymbol\beta + t\mathbf{v}$, write
$a_i = \mathbf{x}_i^\top\mathbf{v}$. The $i$-th term
$y_i(\eta_i + ta_i) - e^{\eta_i + ta_i}$ tends to $-\infty$ if $a_i > 0$, or if
$a_i < 0$ and $y_i > 0$. It increases towards zero if $a_i < 0$ and $y_i = 0$,
and it is constant if $a_i = 0$. A direction of the stated kind makes every
term non-decreasing and at least one strictly increasing, so, as in Theorem 1,
no point is a maximiser. If no such
direction exists, $\ell$ tends to $-\infty$ along every ray. A closed concave
function with that property has bounded superlevel sets, a standard fact of
convex analysis on recession cones, and the maximum is attained. $\square$

The typical failure is a group of cells with zero counts. If the design has an
indicator for a group and every count in that group is zero, then
$\mathbf{v} = -\mathbf{e}_{\text{group}}$ satisfies the condition, and the
group's coefficient runs to $-\infty$. The fitted rate for the group converges
to zero, which is the correct limit, but the coefficient, its standard error,
and any Wald test on it are meaningless.

## Consistency and asymptotic normality through convexity

The general maximum likelihood theorem of [likelihood](/book/14-likelihood)
needs a consistency argument first, usually through a compact parameter space
or uniform convergence. Under a canonical link, concavity makes that step free.

**Theorem 3.** Let $(\mathbf{x}_i, Y_i)$ be independent and identically
distributed, with $Y_i \mid \mathbf{x}_i$ following a canonical-link
generalised linear model at $\boldsymbol\beta_0$. Suppose
$J = \mathbb{E}[b''(\mathbf{x}^\top\boldsymbol\beta_0)\mathbf{x}\mathbf{x}^\top]/a(\phi)$
is positive definite and
$\mathbb{E}[\sup_{\lVert\boldsymbol\beta-\boldsymbol\beta_0\rVert\le\varepsilon} b''(\mathbf{x}^\top\boldsymbol\beta)\lVert\mathbf{x}\rVert^2] < \infty$
for some $\varepsilon > 0$. Then with probability tending to one the maximum
likelihood estimate exists, and
$\sqrt n(\hat{\boldsymbol\beta} - \boldsymbol\beta_0) \xrightarrow{d} N(\mathbf{0}, J^{-1})$.

*Proof.* Define the concave random function
$A_n(\mathbf{u}) = \ell(\boldsymbol\beta_0 + \mathbf{u}/\sqrt n) - \ell(\boldsymbol\beta_0)$,
maximised at $\hat{\mathbf{u}}_n = \sqrt n(\hat{\boldsymbol\beta}-\boldsymbol\beta_0)$
whenever the estimate exists. A second-order Taylor expansion with integral
remainder gives, for each fixed $\mathbf{u}$,

$$A_n(\mathbf{u}) = \mathbf{u}^\top Z_n - \tfrac12\mathbf{u}^\top J\mathbf{u} + r_n(\mathbf{u}), \qquad Z_n = \frac{U(\boldsymbol\beta_0)}{\sqrt n}$$

The score has mean zero and covariance $nJ$, so $Z_n \xrightarrow{d} N(\mathbf{0}, J)$
by the central limit theorem. The remainder is
$r_n(\mathbf{u}) = -\tfrac12\mathbf{u}^\top(J_n^\dagger - J)\mathbf{u}$, where
$J_n^\dagger$ averages $b''\mathbf{x}_i\mathbf{x}_i^\top/a(\phi)$ along the
segment to $\boldsymbol\beta_0 + \mathbf{u}/\sqrt n$. The dominating moment and
the law of large numbers give $r_n(\mathbf{u}) \xrightarrow{p} 0$ for each
$\mathbf{u}$.

Here convexity does its work. The convexity lemma of Hjort and Pollard says
that when concave random functions converge pointwise in probability to a
limit, they converge uniformly on compact sets, and that when the limit is the
strictly concave quadratic $\mathbf{u}^\top Z_n - \frac12\mathbf{u}^\top J\mathbf{u}$,
the maximisers satisfy $\hat{\mathbf{u}}_n = J^{-1}Z_n + o_p(1)$. The core of
that lemma is elementary: a concave function that is close to a quadratic at
finitely many points of a grid around the quadratic's peak is close to it on
the grid's convex hull, and it cannot rise again outside, because a concave
function that has started to fall keeps falling. So the maximiser lies in a
bounded set with probability tending to one, which is existence, and
$\sqrt n(\hat{\boldsymbol\beta} - \boldsymbol\beta_0) = J^{-1}Z_n + o_p(1)
\xrightarrow{d} N(\mathbf{0}, J^{-1}JJ^{-1}) = N(\mathbf{0}, J^{-1})$. $\square$

**A design that breaks it.** Fahrmeir and Kaufmann (1985) prove the
fixed-design analogue under a condition that the smallest eigenvalue of
$X^\top X$ grows without bound. The condition is not decoration. Take an
intercept and a second column $x_{i2} = \mathbf{1}\{i \le 5\}$ in a logistic
model, and let $n \to \infty$. The score equations force the fitted proportion
among the first five units to equal their observed proportion, so
$\hat\beta_0 + \hat\beta_1$ is the logit of a proportion out of five, whatever
$n$ is. That estimate never concentrates. If the true probability for those
units is 0.7, then with probability $0.7^5 + 0.3^5 \approx 0.170$ all five
outcomes agree, the data are quasi-completely separated, and the estimate does
not exist at any sample size. The smallest eigenvalue of $X^\top X$ stays
bounded because only five rows carry information about $\beta_1$.

## The Wald statistic can fall as the effect grows

The three tests of the core tier agree to first order. They disagree sharply
in logistic regression when the effect is large, and the Wald test is the one
that goes wrong. Hauck and Donner (1977) found that the Wald statistic is not
monotone in the size of the effect.

Take two groups of 50. Group 0 has 25 successes. Group 1 has $k$ successes.
The model with an intercept and a group indicator is saturated, so
$\hat\beta_1 = \ln(k/(50-k))$ is the log odds ratio, and the inverse information
gives the familiar
$\operatorname{se}^2(\hat\beta_1) = 1/25 + 1/25 + 1/k + 1/(50-k)$. The
following table compares the Wald statistic $z = \hat\beta_1/\operatorname{se}$
with the likelihood ratio statistic for $H_0: \beta_1 = 0$:

| $k$ | $\hat\beta_1$ | $\operatorname{se}$ | Wald $z$ | Wald $z^2$ | Likelihood ratio |
|---|---|---|---|---|---|
| 30 | 0.405 | 0.404 | 1.00 | 1.01 | 1.01 |
| 40 | 1.386 | 0.453 | 3.06 | 9.37 | 10.13 |
| 44 | 1.992 | 0.519 | 3.84 | 14.74 | 17.81 |
| 47 | 2.752 | 0.659 | 4.17 | 17.42 | 26.58 |
| 48 | 3.178 | 0.775 | 4.10 | 16.81 | 30.54 |
| 49 | 3.892 | 1.049 | 3.71 | 13.76 | 35.49 |

The likelihood ratio statistic rises steadily as the evidence grows. The Wald
statistic peaks at $k = 47$ and then falls, so 49 successes out of 50 look
*less* significant than 47 by Wald's measure.

**Why it happens.** Write $f = 50 - k$ for the failures in group 1, and treat
$f$ as a continuous quantity to see the trend. As $f \to 0$,
$\hat\beta_1 \approx \ln(50/f)$ grows like a logarithm, while the
standard error is dominated by $1/\sqrt f$ and grows like a power. Their ratio
behaves like $\sqrt f\ln(50/f)$, which tends to zero. Hauck and Donner state the general version: with the
sample fixed, the Wald statistic tends to zero as $|\beta_1| \to \infty$.
The Wald statistic
measures distance from the null in units of the curvature at
$\hat{\boldsymbol\beta}$, and the logistic log-likelihood flattens as
$\hat\beta_1$ moves out, so the unit of measurement grows faster than the
distance. The likelihood ratio uses the actual drop in log-likelihood between
the two fits and has no such defect. The Wald statistic also changes under
reparametrisation, while the likelihood ratio does not. For logistic
regression, report likelihood ratio tests and profile-likelihood intervals, and
treat a Wald p-value on a large coefficient with suspicion.

## Firth's penalty in a two-by-two table

Firth's estimator maximises
$\ell^\star(\boldsymbol\beta) = \ell(\boldsymbol\beta) + \tfrac12\ln\det I(\boldsymbol\beta)$.
For logistic regression the modified score has an explicit form. Since
$dw_i/d\eta_i = p_i(1-p_i)(1-2p_i)$, the derivative of the penalty is

$$\frac{\partial}{\partial\beta_j}\,\tfrac12\ln\det I = \tfrac12\operatorname{tr}\left(I^{-1}X^\top\operatorname{diag}\{w_i(1-2p_i)x_{ij}\}X\right) = \sum_{i=1}^n h_i\left(\tfrac12 - p_i\right)x_{ij}$$

where $h_i = w_i\mathbf{x}_i^\top I^{-1}\mathbf{x}_i$ is the $i$-th diagonal
entry of the hat matrix $W^{1/2}X(X^\top WX)^{-1}X^\top W^{1/2}$. The modified
score is therefore $\sum_i[y_i + h_i/2 - (1 + h_i)p_i]\mathbf{x}_i$. At the
solution, a fixed point because the $h_i$ and $p_i$ depend on
$\boldsymbol\beta$, Firth's estimator is the ordinary maximum likelihood
estimate for pseudo-data in which unit $i$ records $y_i + h_i/2$ successes out of $1 + h_i$ trials. Every unit
gets a fractional success and a fractional failure, so no fitted probability
can reach 0 or 1.

**The saturated two-group case in closed form.** Parametrise by
$\beta_0 = \operatorname{logit}p_0$ and $\beta_1 = \operatorname{logit}p_1 - \operatorname{logit}p_0$,
with $y_j$ successes out of $n_j$ in group $j$. The map from $\boldsymbol\beta$
to $(\operatorname{logit}p_0, \operatorname{logit}p_1)$ is triangular with
determinant 1, and $dp_j/d\operatorname{logit}p_j = p_j(1-p_j)$. The
information for $(p_0, p_1)$ is $\operatorname{diag}\{n_j/(p_j(1-p_j))\}$.
The Jacobian rule for information gives

$$\det I(\boldsymbol\beta) = \prod_{j=0}^{1}\frac{n_j}{p_j(1-p_j)}\,\bigl(p_j(1-p_j)\bigr)^2 = \prod_{j=0}^{1} n_j\,p_j(1-p_j)$$

so the penalised log-likelihood is, up to a constant,

$$\ell^\star = \sum_{j=0}^{1}\left[\left(y_j + \tfrac12\right)\ln p_j + \left(n_j - y_j + \tfrac12\right)\ln(1-p_j)\right]$$

It separates across groups, and each group is maximised at
$\tilde p_j = (y_j + \frac12)/(n_j + 1)$. Firth's estimator of the log odds
ratio in a two-by-two table is the log odds ratio after adding one half to
every cell, the old Haldane correction, derived rather than assumed.

Take 3 successes out of 10 in group 0 and 10 out of 10 in group 1. The maximum
likelihood slope is infinite by quasi-complete separation. Firth's estimate is

$$\tilde\beta_1 = \ln\frac{10.5/0.5}{3.5/7.5} = \ln 45 \approx 3.807$$

A general Firth implementation on these data returns
$\tilde{\boldsymbol\beta} = (-0.762, 3.807)$, matching the closed form.

Two facts make the method more than a patch. Firth (1993) shows the penalty
removes the $O(n^{-1})$ term of the maximum likelihood estimator's bias, so the
estimator's bias is $O(n^{-2})$ when the ordinary estimate exists. Kosmidis and
Firth (2021) prove that for binomial-response models with full-rank $X$ the
penalised estimate is finite for every dataset, and that it shrinks the
fitted probabilities towards equiprobability relative to maximum likelihood.
The logistic maximum likelihood estimate is biased away from zero, so a bias
correction and a pull of the fitted probabilities towards one half move in the
same direction.

## Estimating functions: the sandwich and Wedderburn's optimality

Quasi-likelihood and generalised estimating equations solve an estimating
equation of the form

$$\boldsymbol\psi(\boldsymbol\beta) = \sum_{i=1}^K D_i^\top V_i^{-1}\bigl(\mathbf{y}_i - \boldsymbol\mu_i(\boldsymbol\beta)\bigr) = \mathbf{0}, \qquad D_i = \frac{\partial\boldsymbol\mu_i}{\partial\boldsymbol\beta^\top}$$

where $i$ indexes independent clusters, $\mathbf{y}_i$ has $m_i$ components,
and $V_i$ is a working covariance.

**Theorem 4.** Suppose the mean model is correct,
$\mathbb{E}\mathbf{y}_i = \boldsymbol\mu_i(\boldsymbol\beta_0)$, and write
$\Sigma_i = \operatorname{Cov}(\mathbf{y}_i)$. Under standard smoothness and
moment conditions, as $K \to \infty$ the root is consistent and

$$\sqrt K(\hat{\boldsymbol\beta} - \boldsymbol\beta_0) \xrightarrow{d} N\left(\mathbf{0}, A^{-1}BA^{-1}\right), \quad A = \lim\frac1K\sum D_i^\top V_i^{-1}D_i, \quad B = \lim\frac1K\sum D_i^\top V_i^{-1}\Sigma_iV_i^{-1}D_i$$

The one step is a Taylor expansion of $\boldsymbol\psi$ at
$\boldsymbol\beta_0$. The estimating function has mean zero because the mean is
right, whatever $V_i$ is, so a central limit theorem applies to
$\boldsymbol\psi(\boldsymbol\beta_0)/\sqrt K$ with covariance $B$, and its
derivative converges to $-A$. The **sandwich estimator** replaces $\Sigma_i$ by
$(\mathbf{y}_i - \hat{\boldsymbol\mu}_i)(\mathbf{y}_i - \hat{\boldsymbol\mu}_i)^\top$.
If $V_i$ is correct up to a scale, $\Sigma_i = \phi V_i$, then $B = \phi A$ and
the covariance collapses to $\phi A^{-1}$, the model-based formula with the
quasi-likelihood dispersion.

**Theorem 5 (optimality of the quasi-score; Godambe, 1960; McCullagh, 1983).** Among estimating functions
$\sum_i C_i(\mathbf{y}_i - \boldsymbol\mu_i)$ with non-random $p \times m_i$
weights $C_i$, the asymptotic covariance
$G^{-1}\bigl(\sum_i C_i\Sigma_iC_i^\top\bigr)G^{-\top}$, where
$G = \sum_i C_iD_i$, is minimised in the positive semidefinite order by
$C_i = D_i^\top\Sigma_i^{-1}$, with minimum $H^{-1}$ for
$H = \sum_i D_i^\top\Sigma_i^{-1}D_i$.

*Proof.* Stack the two weightings. The matrix

$$M = \sum_{i=1}^K\begin{bmatrix}C_i \\ D_i^\top\Sigma_i^{-1}\end{bmatrix}\Sigma_i\begin{bmatrix}C_i \\ D_i^\top\Sigma_i^{-1}\end{bmatrix}^\top = \begin{bmatrix}\sum C_i\Sigma_iC_i^\top & G \\ G^\top & H\end{bmatrix}$$

is positive semidefinite as a sum of such matrices. Its Schur complement
$\sum C_i\Sigma_iC_i^\top - GH^{-1}G^\top$ is therefore positive semidefinite.
Multiply on the left by $G^{-1}$ and on the right by $G^{-\top}$. $\square$

This is the Gauss-Markov theorem of [the linear model](/book/22-the-linear-model)
transplanted to estimating equations, and it is the precise sense of
Wedderburn's claim that the quasi-score behaves like a likelihood score: with
the right variance function it is the most efficient linear estimating
function, and nothing about the distribution beyond two moments enters.

**Where the conditions bite.** Both theorems need the mean model right. If the
true mean has a curvature the link omits, $\boldsymbol\psi$ has non-zero
expectation at $\boldsymbol\beta_0$, and the root converges to the pseudo-true
value solving $\mathbb{E}\boldsymbol\psi(\boldsymbol\beta) = \mathbf{0}$
instead. The sandwich then gives an honest standard error for the wrong
target. The asymptotics also run in $K$, the number of independent clusters,
not in the total number of observations. With 10 clusters of 1,000 patients
each, the sandwich averages 10 outer products, and it underestimates the
variance noticeably. Small-sample corrections to the sandwich exist for
exactly this case.

## Further reading

- [Fahrmeir and Kaufmann (1985)](https://doi.org/10.1214/aos/1176346597). The
  fixed-design consistency and asymptotic normality theorem for generalised
  linear models, with the eigenvalue conditions that the five-unit
  counterexample violates.
- [Hjort and Pollard, Asymptotics for minimisers of convex processes](https://arxiv.org/abs/1107.3806).
  The convexity lemma behind Theorem 3, with applications well beyond
  generalised linear models, including least absolute deviations and Cox
  regression.
- [Kosmidis and Firth, Jeffreys-prior penalty, finiteness and shrinkage](https://arxiv.org/abs/1812.01938).
  The proof that Firth's estimate is always finite in binomial-response models,
  and a precise account of the shrinkage towards equiprobability it applies.
- [Germán Rodríguez, Generalized linear model theory](https://grodri.github.io/glms/notes/a2.pdf).
  A compact reference for the score, information, and deviance of every
  standard family and link, useful for checking the calculations on this page.
- [Nelder and Wedderburn (1972)](https://doi.org/10.2307/2344614). The founding
  paper. Read it for the original argument that one algorithm fits every model
  in the family, and compare it with the proofs here.
