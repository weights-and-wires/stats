---
tier: postgrad
minutes: 33
sources:
  - title: "Embrechts, McNeil, and Straumann (2002), Correlation and dependence in risk management: properties and pitfalls"
    url: "https://people.math.ethz.ch/~embrecht/ftp/pitfalls.pdf"
  - title: "Lehmann (1966), Some concepts of dependence, Annals of Mathematical Statistics"
    url: "https://doi.org/10.1214/aoms/1177699260"
  - title: "Rényi (1959), On measures of dependence, Acta Mathematica Academiae Scientiarum Hungaricae"
    url: "https://doi.org/10.1007/BF02024507"
  - title: "Lancaster (1957), Some properties of the bivariate normal distribution considered in the form of a contingency table, Biometrika"
    url: "https://doi.org/10.2307/2333274"
  - title: "Fisher (1915), Frequency distribution of the values of the correlation coefficient in samples from an indefinitely large population"
    url: "https://doi.org/10.2307/2331838"
---

## The limiting distribution of the sample correlation

The core tiers used Fisher's $z$ and the test of $\rho = 0$ as if normality
were a detail. This section proves the general limit theorem for $r$, and the
formula shows exactly what normality contributes.

**Theorem 1.** Let $(X_1, Y_1), \dots, (X_n, Y_n)$ be independent and identically
distributed, with $\mathbb{E}[X^4] < \infty$, $\mathbb{E}[Y^4] < \infty$, and
positive variances. Write $U = (X - \mu_X)/\sigma_X$ and
$V = (Y - \mu_Y)/\sigma_Y$, and let $\mu_{jk} = \mathbb{E}[U^jV^k]$. Then
$\sqrt n\,(r - \rho) \xrightarrow{d} N(0, \tau^2)$, where

$$\tau^2 = \Big(1 + \frac{\rho^2}{2}\Big)\mu_{22} - \rho\,(\mu_{31} + \mu_{13}) + \frac{\rho^2}{4}(\mu_{40} + \mu_{04}).$$

*Proof.* The sample correlation is unchanged by increasing affine maps of
either coordinate, so you can compute it from $(U_i, V_i)$ and assume
$\mu_X = \mu_Y = 0$ and $\sigma_X = \sigma_Y = 1$. Let
$m_{11} = \frac1n\sum U_iV_i$, $m_{20} = \frac1n\sum U_i^2$, and
$m_{02} = \frac1n\sum V_i^2$. Then

$$r = \frac{m_{11} - \bar U\bar V}{\sqrt{(m_{20} - \bar U^2)(m_{02} - \bar V^2)}}.$$

By the central limit theorem $\sqrt n\,\bar U$ and $\sqrt n\,\bar V$ are bounded
in probability, so $\sqrt n\,\bar U\bar V$, $\sqrt n\,\bar U^2$, and
$\sqrt n\,\bar V^2$ all tend to 0 in probability. The centring therefore
changes $\sqrt n\,r$ by $o_p(1)$, and it suffices to study
$g(m_{11}, m_{20}, m_{02})$ with $g(a, b, c) = a/\sqrt{bc}$.

Finite fourth moments make $(U_iV_i, U_i^2, V_i^2)$ square-integrable, since
$\mathbb{E}[U^2V^2] \le \sqrt{\mu_{40}\mu_{04}}$ by Cauchy-Schwarz. The
multivariate central limit theorem gives joint asymptotic normality of
$\sqrt n\,\big((m_{11}, m_{20}, m_{02}) - (\rho, 1, 1)\big)$. The function $g$ is
continuously differentiable near $(\rho, 1, 1)$ with gradient
$(1, -\rho/2, -\rho/2)$, so the delta method gives

$$\sqrt n\,(r - \rho) = \frac{1}{\sqrt n}\sum_{i=1}^n W_i + o_p(1), \qquad W_i = U_iV_i - \frac{\rho}{2}\big(U_i^2 + V_i^2\big).$$

The constant terms cancel because $\rho - \tfrac{\rho}{2} - \tfrac{\rho}{2} = 0$,
so $\mathbb{E}[W_i] = 0$. Expanding the square,

$$\mathbb{E}[W^2] = \mu_{22} - \rho(\mu_{31} + \mu_{13}) + \frac{\rho^2}{4}(\mu_{40} + 2\mu_{22} + \mu_{04}) = \tau^2,$$

and the univariate central limit theorem finishes the proof. $\square$

**The Gaussian case.** For a standardised bivariate normal pair,
$\mu_{22} = 1 + 2\rho^2$, $\mu_{31} = \mu_{13} = 3\rho$, and
$\mu_{40} = \mu_{04} = 3$. Substituting,
$\tau^2 = (1 + 2\rho^2)(1 + \rho^2/2) - 6\rho^2 + 3\rho^2/2 = 1 - 2\rho^2 + \rho^4 = (1 - \rho^2)^2$,
the variance Fisher's transformation stabilises.

**Counterexamples that the formula predicts.** Each departure from normality
changes $\tau^2$, and nothing in the value of $r$ warns you.

- *Uncorrelated but dependent, variance inflated.* Let $X \sim N(0, 1)$ and
  $Y = Xe$ with $e \sim N(0, 1)$ independent of $X$. Here $\rho = 0$, so
  $\tau^2 = \mu_{22} = \mathbb{E}[X^4]\mathbb{E}[e^2] = 3$. The nominal 5% test of
  $\rho = 0$ has asymptotic size $2\Phi(-1.96/\sqrt 3) \approx 0.258$.
- *Uncorrelated but dependent, variance deflated.* Let $\Theta$ be uniform on
  $[0, 2\pi)$, $U = \sqrt 2\cos\Theta$, and $V = \sqrt 2\sin\Theta$. Then
  $\rho = 0$ and $\tau^2 = 4\,\mathbb{E}[\cos^2\Theta\sin^2\Theta] = 1/2$. The same
  test becomes conservative, with asymptotic size $2\Phi(-1.96\sqrt 2) \approx 0.006$.
- *Independence restores $\tau^2 = 1$.* If $X$ and $Y$ are independent,
  $\mu_{22} = \mathbb{E}[U^2]\mathbb{E}[V^2] = 1$, whatever the marginals. The test
  of $\rho = 0$ is asymptotically valid as a test of *independence*, and not as a
  test of zero correlation.
- *Elliptical tails.* For an elliptical distribution with kurtosis parameter
  $\kappa = \mu_{40}/3 - 1$, every fourth moment is $(1 + \kappa)$ times its
  Gaussian value, so $\tau^2 = (1 + \kappa)(1 - \rho^2)^2$. A multivariate $t$
  with 9 degrees of freedom has $1 + \kappa = 1.4$, and a Fisher interval built
  from $1/(n-3)$ is then too narrow by a factor of about $\sqrt{1.4}$. A
  simulation at $n = 1000$ and $\rho = 0.5$ returns
  $n\operatorname{Var}(r)/(1-\rho^2)^2 \approx 1.38$.
- *No fourth moment.* With a multivariate $t$ on 3 degrees of freedom,
  $\mu_{40} = \infty$ and the theorem does not apply. The fluctuations of $r$
  then shrink more slowly than $1/\sqrt n$. In a simulation at $\rho = 0.5$, the
  90th percentile of $\sqrt n\,|r - \rho|$ grows from about 2.6 at $n = 100$ to
  about 6.2 at $n = 10{,}000$, instead of settling.

## Hoeffding's covariance identity

**Lemma 2 (Hoeffding).** If $X$ and $Y$ have finite second moments, joint
distribution function $H$, and marginals $F$ and $G$, then

$$\operatorname{Cov}(X, Y) = \int_{-\infty}^{\infty}\int_{-\infty}^{\infty}\big[H(u, v) - F(u)G(v)\big]\,du\,dv.$$

*Proof.* For real $a$ and $b$, $a - b = \int_{\mathbb{R}}\big[\mathbf 1\{b \le u\} - \mathbf 1\{a \le u\}\big]\,du$.
Let $(X_1, Y_1)$ and $(X_2, Y_2)$ be independent copies of $(X, Y)$. Then

$$(X_1 - X_2)(Y_1 - Y_2) = \iint \big[\mathbf 1\{X_2 \le u\} - \mathbf 1\{X_1 \le u\}\big]\big[\mathbf 1\{Y_2 \le v\} - \mathbf 1\{Y_1 \le v\}\big]\,du\,dv.$$

The absolute value of the integrand integrates to $|X_1 - X_2|\,|Y_1 - Y_2|$,
which is integrable because second moments are finite, so Fubini's theorem
lets you take expectations inside. Expanding the product of indicators and
using independence of the copies, the expected integrand is
$2H(u, v) - 2F(u)G(v)$. The left side has expectation $2\operatorname{Cov}(X, Y)$. $\square$

The identity turns statements about distribution functions into statements
about covariance. Two consequences follow.

**Positive quadrant dependence.** Lehmann (1966) calls $(X, Y)$ positively
quadrant dependent when $H(u, v) \ge F(u)G(v)$ for all $u, v$. The integrand is
then non-negative, so $\operatorname{Cov}(X, Y) \ge 0$. Moreover,
$(f(X), g(Y))$ is again positively quadrant dependent for any increasing $f$
and $g$, so every increasing transformation of a positively quadrant dependent
pair has non-negative covariance whenever $f(X)$ and $g(Y)$ have finite second
moments, which Lemma 2 needs.

**Attainable correlations.** Every joint distribution satisfies the
Fréchet-Hoeffding bounds

$$\max\{F(u) + G(v) - 1,\, 0\} \le H(u, v) \le \min\{F(u), G(v)\},$$

because $H(u, v) = P(A \cap B)$ with $A = \{X \le u\}$ and $B = \{Y \le v\}$, and
$P(A) + P(B) - 1 \le P(A\cap B) \le \min\{P(A), P(B)\}$. With the marginals held
fixed, $\sigma_X$ and $\sigma_Y$ are fixed, and Lemma 2 shows that $\rho$ is
increasing in $H$ pointwise. The upper bound is the distribution of the
comonotone pair $(F^{-1}(W), G^{-1}(W))$ and the lower bound that of the
countermonotone pair $(F^{-1}(W), G^{-1}(1 - W))$, with $W$ uniform on
$[0, 1]$. So, for given marginals, no attainable $\rho$ lies outside
$[\rho_{\min}, \rho_{\max}]$, and the endpoints come from perfectly monotone
relationships. Every value in between is attained too. A mixture
$tH_{\max} + (1 - t)H_{\min}$ of two joint laws with the same marginals has those
marginals, and covariance is linear in the mixing weight $t$, so $\rho$ runs
continuously from $\rho_{\min}$ to $\rho_{\max}$ as $t$ goes from 0 to 1. The
attainable set is exactly the interval.

That interval can be tiny. Take $X = e^Z$ and $Y = e^{\sigma Z}$ with
$Z \sim N(0, 1)$, a comonotone pair of lognormals. Using
$\mathbb{E}[e^{tZ}] = e^{t^2/2}$,

$$\rho_{\max} = \frac{e^\sigma - 1}{\sqrt{(e - 1)(e^{\sigma^2} - 1)}}, \qquad \rho_{\min} = \frac{e^{-\sigma} - 1}{\sqrt{(e - 1)(e^{\sigma^2} - 1)}},$$

the second from $Y = e^{-\sigma Z}$. At $\sigma = 3$ the interval is roughly
$[-0.008, 0.162]$. The variable $Y$ is a strictly increasing function of $X$,
the strongest positive dependence possible, and its correlation is 0.16. No
joint distribution with these marginals has $\rho = 0.5$. A small $|\rho|$
does not mean weak dependence, and a correlation matrix chosen without regard
to the marginals might not correspond to any distribution. Embrechts, McNeil,
and Straumann (2002) develop this point for risk management, where heavy-tailed
marginals are the rule.

## Rank correlations as functionals of the copula

Let $X$ and $Y$ be continuous, let $U = F(X)$ and $V = G(Y)$, and let $C$ be
their copula, the joint distribution function of $(U, V)$. Apply Lemma 2 to
$(U, V)$ on $[0, 1]^2$, using $\operatorname{Var}(U) = \operatorname{Var}(V) = 1/12$:

$$\rho_S = \operatorname{Corr}(U, V) = 12\int_0^1\!\!\int_0^1 \big[C(u, v) - uv\big]\,du\,dv.$$

Spearman's coefficient depends on the joint law only through $C$. It is
invariant under increasing transformations of either margin, which is the
property Pearson's $\rho$ lacked in the lognormal example. Kendall's $\tau$ is
also a copula functional, $\tau = 4\,\mathbb{E}[C(U, V)] - 1$, as you can
check by writing $P(\text{concordant})$ as twice $P(X_2 < X_1, Y_2 < Y_1)$.

**Proposition 3.** If $(X, Y)$ is bivariate normal with correlation $\rho$, then
$\tau = \frac{2}{\pi}\arcsin\rho$ and $\rho_S = \frac{6}{\pi}\arcsin\frac{\rho}{2}$.

The proof needs one lemma.

**Lemma (Sheppard's orthant formula).** If $(D_1, D_2)$ is bivariate normal
with mean zero, unit variances, and correlation $\gamma$, then
$P(D_1 > 0, D_2 > 0) = \frac14 + \frac{\arcsin\gamma}{2\pi}$.

*Proof.* Write $D_1 = \langle a, Z\rangle$ and $D_2 = \langle b, Z\rangle$ with $Z$
standard normal in $\mathbb{R}^2$ and unit vectors satisfying
$\langle a, b\rangle = \gamma$. The direction of $Z$ is uniform on the circle.
The event is the intersection of two half-planes whose boundary normals meet
at angle $\theta = \arccos\gamma$, a wedge of opening $\pi - \theta$. Its
probability is $(\pi - \theta)/(2\pi)$, and $\arccos\gamma = \pi/2 - \arcsin\gamma$
gives the formula. $\square$

*Proof of Proposition 3.* For Kendall, let $(X_1, Y_1)$ and $(X_2, Y_2)$ be
independent copies. The scaled differences
$D = \big((X_1 - X_2)/(\sqrt2\sigma_X), (Y_1 - Y_2)/(\sqrt2\sigma_Y)\big)$ are
standard bivariate normal with correlation $\rho$. By symmetry,
$P(\text{concordant}) = P(D_1D_2 > 0) = 2P(D_1 > 0, D_2 > 0) = \frac12 + \frac{\arcsin\rho}{\pi}$.
With no ties, $\tau = 2P(\text{concordant}) - 1 = \frac{2}{\pi}\arcsin\rho$.

For Spearman, $\operatorname{Corr}(U, V) = 12\,\mathbb{E}[F(X_1)G(Y_1)] - 3$. Let $X_2$
and $Y_3$ be independent draws from the two marginals, independent of
$(X_1, Y_1)$. Then $\mathbb{E}[F(X_1)G(Y_1)] = P(X_2 < X_1, Y_3 < Y_1)$, and the
same expansion shows $P(X_2 > X_1, Y_3 > Y_1)$ equals it too. So
$\rho_S = 6P\big((X_1 - X_2)(Y_1 - Y_3) > 0\big) - 3$. The pair
$(X_1 - X_2, Y_1 - Y_3)$ is bivariate normal with covariance $\rho\sigma_X\sigma_Y$
and variances $2\sigma_X^2$ and $2\sigma_Y^2$, so its correlation is $\rho/2$.
Sheppard's formula gives $P = \frac12 + \frac1\pi\arcsin\frac\rho2$ and hence
$\rho_S = \frac6\pi\arcsin\frac\rho2$. $\square$

Two numerical consequences are worth keeping. At $\rho = 0.5$, $\tau = 1/3$
and $\rho_S \approx 0.483$. Across all $\rho$, $|\rho - \rho_S|$ never exceeds
about 0.018, attained near $\rho = 0.59$. For Gaussian data, Spearman's
coefficient and Pearson's are nearly interchangeable. Any large gap between
them in a dataset is evidence against normality.

## Maximal correlation and Hermite polynomials

Rényi (1959) listed seven properties he required of a measure of dependence and showed
that the **maximal correlation**

$$\rho^{*}(X, Y) = \sup\big\{\operatorname{Corr}(f(X), g(Y)) : 0 < \operatorname{Var} f(X) < \infty,\ 0 < \operatorname{Var} g(Y) < \infty\big\}$$

has all of them. It lies in $[0, 1]$ and is at least $|\rho|$. It equals 1
whenever some non-constant $f(X)$ equals some $g(Y)$ almost surely, so
$\rho^{*}(X, X^2) = 1$ by taking $f(x) = x^2$ and $g(y) = y$. It equals 0 exactly
under independence. For the non-trivial direction of that claim, take $f$
and $g$ to be indicators. Then $\rho^* = 0$ forces
$P(X \in A, Y \in B) = P(X \in A)P(Y \in B)$ for all Borel sets, which is the
definition of independence.

**Theorem 4 (Gebelein, Lancaster).** If $(X, Y)$ is bivariate normal with correlation
$\rho$, then $\rho^{*}(X, Y) = |\rho|$.

*Proof.* Standardise both variables, which leaves $\rho^*$ unchanged. Let
$\mathrm{He}_k$ be the probabilists' Hermite polynomials, defined by the
generating function $e^{sx - s^2/2} = \sum_{k \ge 0}\mathrm{He}_k(x)\,s^k/k!$.
They are orthogonal in $L^2(\phi)$, with $\mathbb{E}[\mathrm{He}_j(Z)\mathrm{He}_k(Z)] = k!\,\delta_{jk}$
for $Z \sim N(0, 1)$, and they are complete in $L^2(\phi)$. For the pair,

$$\mathbb{E}\big[e^{sX - s^2/2}\,e^{tY - t^2/2}\big] = e^{-(s^2+t^2)/2}\,e^{(s^2 + 2\rho st + t^2)/2} = e^{\rho st} = \sum_{k\ge0}\frac{(\rho st)^k}{k!}.$$

Matching the coefficients of $s^jt^k$ gives
$\mathbb{E}[\mathrm{He}_j(X)\mathrm{He}_k(Y)] = k!\,\rho^k\,\delta_{jk}$. The
interchange of sum and expectation is justified because both series converge
in $L^2$.

Take $f(X)$ and $g(Y)$ with mean zero and finite variance. Completeness
gives the expansions $f = \sum_{j\ge1}a_j\mathrm{He}_j$ and
$g = \sum_{k\ge1}b_k\mathrm{He}_k$, with no $k = 0$ term because the means are
zero. Then $\operatorname{Var} f(X) = \sum a_k^2 k!$, $\operatorname{Var} g(Y) = \sum b_k^2 k!$, and

$$\big|\operatorname{Cov}(f(X), g(Y))\big| = \Big|\sum_{k\ge1}a_kb_k\,k!\,\rho^k\Big| \le |\rho|\sum_{k\ge1}|a_kb_k|\,k! \le |\rho|\sqrt{\operatorname{Var} f(X)\,\operatorname{Var} g(Y)},$$

using $|\rho|^k \le |\rho|$ for $k \ge 1$ and then Cauchy-Schwarz on the sequences
$(|a_k|\sqrt{k!})$ and $(|b_k|\sqrt{k!})$. Equality holds for $f = g = \mathrm{He}_1$,
the identity. $\square$

Gebelein proved the result in 1941, and [Lancaster (1957)](https://doi.org/10.2307/2333274) gave the proof through
this expansion. The identity
$\mathbb{E}[\mathrm{He}_j(X)\mathrm{He}_k(Y)] = k!\,\rho^k\delta_{jk}$ is Mehler's
expansion of the bivariate normal density,
$\phi_\rho(x, y) = \phi(x)\phi(y)\sum_{k\ge0}\rho^k\mathrm{He}_k(x)\mathrm{He}_k(y)/k!$,
read as a statement about moments.

The measure-theoretic ingredient is completeness of the Hermite system in
$L^2(\phi)$. Without it, the expansion would reach only polynomial $f$ and $g$,
and a supremum over all Borel functions would be out of reach. The theorem
says that no transformation of the margins of a Gaussian pair can make them
more correlated than they already are. It also recovers, with $\rho = 0$, the
core tier's result that uncorrelated jointly Gaussian variables are
independent.

**Why distance covariance characterises independence.** The core tier stated
that distance correlation vanishes exactly under independence. The proof is
short once the definition is written in Fourier form. For $X \in \mathbb{R}^p$
and $Y \in \mathbb{R}^q$ with finite first moments, Székely, Rizzo, and Bakirov
define

$$\operatorname{dCov}^2(X, Y) = \frac{1}{c_pc_q}\int_{\mathbb{R}^{p+q}}\frac{\big|\varphi_{X,Y}(t, s) - \varphi_X(t)\varphi_Y(s)\big|^2}{\lVert t\rVert^{1+p}\lVert s\rVert^{1+q}}\,dt\,ds,$$

with $\varphi$ the characteristic functions and $c_p$, $c_q$ explicit constants.
The key lemma is $\int_{\mathbb{R}^p}\big(1 - \cos\langle t, x\rangle\big)\lVert t\rVert^{-(1+p)}\,dt = c_p\lVert x\rVert$.
Expanding the squared modulus and applying it term by term turns the integral
into the expectation-of-distances formula that the sample statistic
estimates, and finite first moments make every term finite. The weight is
strictly positive, so $\operatorname{dCov} = 0$ forces
$\varphi_{X,Y} = \varphi_X\varphi_Y$ almost everywhere, hence everywhere by
continuity. Uniqueness of characteristic functions then gives independence.

## Lemmas on correlation matrices

The following three results are the exercises a qualifying examination sets on
this material, each with its proof.

**Lemma 5 (correlation is not transitive).** For any three variables with
correlations $\rho_{12}$, $\rho_{23}$, and $\rho_{13}$,

$$\rho_{12}\rho_{23} - \sqrt{(1 - \rho_{12}^2)(1 - \rho_{23}^2)} \;\le\; \rho_{13} \;\le\; \rho_{12}\rho_{23} + \sqrt{(1 - \rho_{12}^2)(1 - \rho_{23}^2)}.$$

*Proof.* The correlation matrix is positive semi-definite, so its determinant
$1 - \rho_{12}^2 - \rho_{13}^2 - \rho_{23}^2 + 2\rho_{12}\rho_{13}\rho_{23}$ is
non-negative. Read as a quadratic in $\rho_{13}$, this is
$-(\rho_{13} - \rho_{12}\rho_{23})^2 + (1 - \rho_{12}^2)(1 - \rho_{23}^2) \ge 0$,
which is the claim. $\square$

With $\rho_{12} = \rho_{23} = 0.5$, the lemma allows any $\rho_{13} \in [-0.5, 1]$.
The bound is attained: take $X_1$ and $X_3$ with unit variance and correlation
$-0.5$, and set $X_2 = X_1 + X_3$. Then $\operatorname{Var}(X_2) = 2 - 1 = 1$ and
$\operatorname{Cov}(X_1, X_2) = 1 - 0.5 = 0.5$, and the same holds for
$X_3$. The lower bound is positive, forcing $\rho_{13} > 0$, exactly when
$\rho_{12}\rho_{23} > 0$ and $\rho_{12}^2 + \rho_{23}^2 > 1$. Squaring the
inequality $\rho_{12}\rho_{23} > \sqrt{(1-\rho_{12}^2)(1-\rho_{23}^2)}$ and
cancelling $\rho_{12}^2\rho_{23}^2$ gives this. "A goes with B and B goes with C"
implies "A goes with C" only when both correlations are strong.

**Lemma 6 (equicorrelation).** If $X_1, \dots, X_p$ have unit variances and
every pairwise correlation equals $\rho$, then $\rho \ge -1/(p-1)$.

*Proof.* $0 \le \operatorname{Var}(X_1 + \dots + X_p) = p + p(p-1)\rho$. $\square$

The bound is attained by $X_i = c(Z_i - \bar Z)$ for independent standard normals
$Z_i$ and a suitable constant $c$. Many variables cannot all be strongly
negatively correlated with one another, while any number can be strongly
positively correlated.

**Lemma 7 (the angle metric).** On the unit sphere of $L^2_0$, the angle
$\theta(U, V) = \arccos\langle U, V\rangle$ is a metric.

*Proof sketch.* Symmetry and $\theta(U, U) = 0$ are immediate. For the triangle
inequality, the three unit vectors span a subspace of dimension at most three,
and in $\mathbb{R}^3$ the angle between unit vectors is the great-circle distance
on the sphere, which is a metric. $\square$

Lemma 5 is Lemma 7 in disguise. Write $\theta_{ij} = \arccos\rho_{ij}$. The
triangle inequality gives $|\theta_{12} - \theta_{23}| \le \theta_{13} \le \theta_{12} + \theta_{23}$.
Because cosine decreases on $[0, \pi]$, the left inequality gives the upper
bound of Lemma 5, since
$\cos(\theta_{12} - \theta_{23}) = \rho_{12}\rho_{23} + \sin\theta_{12}\sin\theta_{23}$.
When $\theta_{12} + \theta_{23} \le \pi$, the right inequality gives the lower
bound, since
$\cos(\theta_{12} + \theta_{23}) = \rho_{12}\rho_{23} - \sin\theta_{12}\sin\theta_{23}$.
When $\theta_{12} + \theta_{23} > \pi$, apply the triangle inequality through
$-X_2$ instead. Since $\theta(U, -V) = \pi - \theta(U, V)$, it gives
$\theta_{13} \le (\pi - \theta_{12}) + (\pi - \theta_{23}) = 2\pi - \theta_{12} - \theta_{23}$,
which lies in $[0, \pi]$ and has the same cosine as
$\theta_{12} + \theta_{23}$. The lower bound follows in this case as well.

## Partial correlation proved from projections

The core tier stated a closed form for $\rho_{XY\cdot Z}$ and the link between
partial correlations and the precision matrix. Both follow from projection in
$L^2_0$.

**Proposition 8.** Let $X$, $Y$, and $Z$ have unit variances and mean zero,
with $|\rho_{XZ}| < 1$ and $|\rho_{YZ}| < 1$. The residuals of the best linear
predictions of $X$ and $Y$ from $Z$ have correlation

$$\rho_{XY\cdot Z} = \frac{\rho_{XY} - \rho_{XZ}\rho_{YZ}}{\sqrt{(1 - \rho_{XZ}^2)(1 - \rho_{YZ}^2)}}.$$

*Proof.* The projection of $X$ onto the span of $Z$ is $\langle X, Z\rangle Z = \rho_{XZ}Z$,
so the residual is $e_X = X - \rho_{XZ}Z$, and similarly $e_Y = Y - \rho_{YZ}Z$.
Then $\operatorname{Var}(e_X) = 1 - \rho_{XZ}^2$, $\operatorname{Var}(e_Y) = 1 - \rho_{YZ}^2$,
and $\operatorname{Cov}(e_X, e_Y) = \rho_{XY} - 2\rho_{XZ}\rho_{YZ} + \rho_{XZ}\rho_{YZ} = \rho_{XY} - \rho_{XZ}\rho_{YZ}$. $\square$

**Proposition 9.** Let $\mathbf{X}$ have positive definite covariance $\Sigma$ and
precision $\Omega = \Sigma^{-1}$. For $i \ne j$, the partial correlation of
$X_i$ and $X_j$ given all the other coordinates is
$-\Omega_{ij}/\sqrt{\Omega_{ii}\Omega_{jj}}$.

*Proof.* Let $A = \{i, j\}$ and $B$ be the remaining indices. The residual of
$\mathbf{X}_A$ after linear projection onto $\mathbf{X}_B$ has covariance
$\Sigma_{AA} - \Sigma_{AB}\Sigma_{BB}^{-1}\Sigma_{BA}$, the Schur complement of
$\Sigma_{BB}$. The block-inverse formula says this Schur complement equals
$(\Omega_{AA})^{-1}$. Inverting the $2 \times 2$ matrix with entries
$\Omega_{ii}$, $\Omega_{ij}$, and $\Omega_{jj}$ gives off-diagonal entry
$-\Omega_{ij}/(\Omega_{ii}\Omega_{jj} - \Omega_{ij}^2)$ and diagonal entries
$\Omega_{jj}/(\cdot)$ and $\Omega_{ii}/(\cdot)$ over the same denominator.
The residual correlation is therefore $-\Omega_{ij}/\sqrt{\Omega_{ii}\Omega_{jj}}$. $\square$

Neither proposition uses normality. What normality adds is the reading of the
result: for a Gaussian vector, the residual covariance is the conditional
covariance given $\mathbf{X}_B$, so a zero in $\Omega$ means conditional
independence. For a non-Gaussian vector, the same zero means only that the
residuals of linear projections are uncorrelated, which is the gap the core
tier's last condition warns about.

## Further reading

- [Embrechts, McNeil, and Straumann, "Correlation and dependence in risk management: properties and pitfalls" (2002)](https://people.math.ethz.ch/~embrecht/ftp/pitfalls.pdf).
  The standard account of attainable correlations, the lognormal example, and
  why a correlation matrix is not a model.
- [Lehmann, "Some concepts of dependence" (1966)](https://doi.org/10.1214/aoms/1177699260).
  Defines quadrant dependence and related orderings, and uses Hoeffding's
  identity to connect them to covariance.
- [Rényi, "On measures of dependence" (1959)](https://doi.org/10.1007/BF02024507).
  The axioms for a dependence measure and the case for maximal correlation.
- [Fisher, "Frequency distribution of the values of the correlation coefficient in samples from an indefinitely large population" (1915)](https://doi.org/10.2307/2331838).
  The exact distribution of $r$ under normality, against which Theorem 1's
  approximation can be checked.
