---
tier: postgrad
minutes: 28
sources:
  - title: "Brown, Fundamentals of Statistical Exponential Families (IMS Lecture Notes, 1986)"
    url: "https://projecteuclid.org/ebooks/institute-of-mathematical-statistics-lecture-notes-monograph-series/Fundamentals-of-statistical-exponential-families-with-applications-in-statistical-decision/toc/10.1214/lnms/1215466757"
  - title: "Jordan, The exponential family: basics (Berkeley CS 260 notes, chapter 8)"
    url: "https://people.eecs.berkeley.edu/~jordan/courses/260-spring10/other-readings/chapter8.pdf"
  - title: "Keener, Theoretical Statistics (Springer, 2010)"
    url: "https://link.springer.com/book/10.1007/978-0-387-93839-4"
  - title: "Lehmann and Casella, Theory of Point Estimation (Springer, 1998)"
    url: "https://link.springer.com/book/10.1007/b98854"
  - title: "Diaconis and Ylvisaker, Conjugate priors for exponential families (Annals of Statistics, 1979)"
    url: "https://doi.org/10.1214/aos/1176344611"
  - title: "Wijsman (1973), On the attainment of the Cramér-Rao lower bound (Annals of Statistics)"
    url: "https://doi.org/10.1214/aos/1176342419"
  - title: "MIT OCW 18.655 Mathematical Statistics, Spring 2016"
    url: "https://ocw.mit.edu/courses/18-655-mathematical-statistics-spring-2016/"
---

The core tier defined the exponential family, differentiated the
log-partition function to get cumulants, and asserted that the regularity
of a full family permits the swap of derivative and integral. It also named
completeness, conjugacy, and the Pitman-Koopman-Darmois theorem as reasons
the class matters. This page proves the analytic facts the core used, proves
completeness, shows that maximum likelihood in the class is moment matching
with an exact existence criterion, derives the Kullback-Leibler divergence
and the maximum-entropy property, and gives a rigorous test for when a
family is not exponential. Every condition comes with a counterexample.

## The natural parameter space, convexity, and analyticity

Fix a $\sigma$-finite measure $\nu$ on the sample space, a measurable
$h \ge 0$, and a measurable $T : \mathcal{X} \to \mathbb{R}^k$. The
**natural parameter space** is

$$\mathcal{N} = \left\{\eta \in \mathbb{R}^k : \int h(x)\,e^{\eta^\top T(x)}\,\nu(dx) < \infty\right\}$$

and on it $A(\eta) = \log\int h\,e^{\eta^\top T}\,d\nu$. The family
$p_\eta = h\,\exp\{\eta^\top T - A(\eta)\}$ is taken with respect to $\nu$.
The representation is **minimal** when no non-zero $u$ makes $u^\top T$
constant $\nu$-almost everywhere on $\{h > 0\}$, and **regular** when
$\mathcal{N}$ is open.

A measure-theoretic point settles the uniform before any algebra. Every
$p_\eta$ is positive exactly where $h$ is, so all members of an exponential
family have the same null sets: they are mutually absolutely continuous.
For $\theta_2 > \theta_1$, Uniform($0, \theta_2$) gives positive probability
to $(\theta_1, \theta_2)$ and Uniform($0, \theta_1$) gives it none, so the
two are not mutually absolutely continuous, and no choice of $h$, $T$, and
$\nu$ can represent both.

**Lemma 1 (convexity).** $\mathcal{N}$ is convex and $A$ is convex on it,
strictly so when the representation is minimal.

*Proof.* Take $\eta_1, \eta_2 \in \mathcal{N}$, $a \in (0,1)$, and
$\eta = a\eta_1 + (1-a)\eta_2$. Hölder's inequality with exponents $1/a$ and
$1/(1-a)$ gives

$$\int h\,e^{\eta^\top T}\,d\nu = \int \left(h\,e^{\eta_1^\top T}\right)^a\left(h\,e^{\eta_2^\top T}\right)^{1-a}d\nu \le \left(\int h\,e^{\eta_1^\top T}d\nu\right)^a\left(\int h\,e^{\eta_2^\top T}d\nu\right)^{1-a}$$

The right side is finite, so $\eta \in \mathcal{N}$, and taking logarithms
gives $A(\eta) \le aA(\eta_1) + (1-a)A(\eta_2)$. Equality in Hölder forces
$e^{\eta_1^\top T}$ and $e^{\eta_2^\top T}$ to be proportional almost
everywhere, so $(\eta_1 - \eta_2)^\top T$ is constant, which minimality
forbids unless $\eta_1 = \eta_2$. $\square$

**Lemma 2 (analyticity and cumulants).** For $\eta$ in the interior of
$\mathcal{N}$, the moment generating function of $T$ under $p_\eta$ is

$$\mathbb{E}_\eta\left[e^{u^\top T}\right] = \exp\{A(\eta + u) - A(\eta)\}$$

for all $u$ with $\eta + u \in \mathcal{N}$, so $T$ has moments of every
order, $A$ is infinitely differentiable at $\eta$, and the cumulants of $T$
are the partial derivatives of $A$.

*Proof.* The identity is one line: $\int e^{u^\top T}h\,e^{\eta^\top T - A(\eta)}\,d\nu = e^{A(\eta+u) - A(\eta)}$.
The cumulant generating function of $T$ is therefore
$K(u) = A(\eta + u) - A(\eta)$, and the $r$th cumulant is the $r$th
derivative of $K$ at 0, which is the $r$th derivative of $A$ at $\eta$,
provided these derivatives exist and can be taken under the integral. For
that, take $k = 1$ for readability and choose $\delta > 0$ with
$[\eta - 2\delta, \eta + 2\delta] \subset \mathcal{N}$. For $|s| \le \delta$
and any $r$, there is a constant $C_r$ with $|t|^r \le C_r e^{\delta|t|}$,
so

$$|T|^r e^{(\eta + s)T} \le C_r\,e^{\eta T}e^{2\delta|T|} \le C_r\left(e^{(\eta + 2\delta)T} + e^{(\eta - 2\delta)T}\right)$$

The right side is $h$-integrable and free of $s$. Dominated convergence
then licenses differentiating $\int h\,e^{\eta T}d\nu$ under the integral
any number of times. The same domination, applied to complex arguments
$\eta + s + iv$ with $|s| \le \delta$, shows that
$\int h\,e^{(\eta + s + iv)T}d\nu$ is holomorphic in that strip, so $A$ is
real analytic on the interior of $\mathcal{N}$. $\square$

The Poisson case shows the lemma's force: $A(\eta) = e^\eta$ has every
derivative equal to $e^\eta = \lambda$, so every cumulant of a Poisson
variable equals $\lambda$, a fact that takes real work by direct summation.

**Counterexample at the boundary.** Interior points matter. The inverse
Gaussian family has densities proportional to
$x^{-3/2}\exp\{\eta_1 x + \eta_2/x\}$ on $x > 0$, and its natural parameter
space is $\{\eta_1 \le 0, \eta_2 < 0\}$, which contains the boundary line
$\eta_1 = 0$. At $\eta_1 = 0$ the density is the Lévy distribution, which
integrates to 1 but has infinite mean. So $\mathcal{N}$ is not open, $T$ has
no mean at a point of $\mathcal{N}$, and $\partial A/\partial\eta_1$ is
infinite there. The identity $\nabla A = \mathbb{E}[T]$ holds on the
interior and genuinely fails on the boundary.

## Maximum likelihood as moment matching

For an i.i.d. sample from a minimal, regular family, the log-likelihood in
the natural parameter is

$$\ell(\eta) = \eta^\top \sum_{i=1}^n T(x_i) - nA(\eta) + \text{const}$$

It is strictly concave by Lemma 1, and its gradient vanishes where

$$\nabla A(\hat\eta) = \bar T = \frac1n\sum_{i=1}^n T(x_i)$$

So the maximum likelihood estimator, when it exists, is unique and sets the
model mean of $T$ equal to its sample mean. For the normal with
$T = (x, x^2)$, this reproduces $\hat\mu = \bar x$ and
$\hat\sigma^2 = n^{-1}\sum(x_i - \bar x)^2$ with no calculus beyond the
statement.

**When it fails to exist.** Let $C$ be the closed convex hull of the support
of $T$. If $\bar T$ lies on the boundary of $C$, there is no maximiser. The
proof is short. On the boundary there is a supporting direction $u \ne 0$
with $u^\top(T - \bar T) \le 0$ almost surely. For $s > 0$,

$$A(\eta + su) = \log\int h\,e^{\eta^\top T}e^{su^\top T}d\nu \le A(\eta) + s\,u^\top\bar T$$

so $\ell(\eta + su) - \ell(\eta) = n[s\,u^\top\bar T - A(\eta + su) + A(\eta)] \ge 0$.
The inequality is strict because minimality stops $u^\top T$ from being
almost surely constant. Every $\eta$ is beaten by $\eta + su$, so the
supremum is not attained. For a regular family, the converse also holds:
$\bar T$ in the interior of $C$ guarantees a maximiser, a result in Brown's
monograph (chapter 5). Ten Bernoulli trials that all succeed give
$\bar T = 1$, the edge of $C = [0, 1]$. The log-likelihood is
$\ell(\eta) = -10\log(1 + e^{-\eta})$, which increases towards its
supremum 0 as $\eta \to \infty$ and never reaches it. Separable data in
logistic regression is the same phenomenon in more dimensions: the
likelihood approaches a finite supremum along a direction in which the
coefficients diverge, which is why software reports them growing without
limit.

**Efficiency.** The Fisher information for $\eta$ is
$I(\eta) = \nabla^2 A(\eta) = \operatorname{Var}_\eta(T)$, the curvature of
$\ell$ per observation. In the mean parameter $\mu = \nabla A(\eta)$, the
chain rule gives $I(\mu) = \operatorname{Var}(T)^{-1}$, so the unbiased
estimator $\bar T$ has variance $\operatorname{Var}(T)/n = [nI(\mu)]^{-1}$
and attains the Cramér-Rao bound exactly. For a real parameter the
converse also holds. If $\theta$ ranges over an open interval, $g$ is
differentiable with $g' \ne 0$, and an unbiased estimator of $g(\theta)$
attains the bound for every $\theta$, then the family is exponential, the
estimator is an affine function of its sufficient statistic $T$, and
$g(\theta)$ is an affine function of $\mathbb{E}_\theta[T]$. Lehmann and
Casella (section 2.5) give the argument under the usual regularity
conditions, and [Wijsman (1973)](https://doi.org/10.1214/aos/1176342419)
studies the regularity under which attaining the bound forces an
exponential family.

## Divergence and maximum entropy

The Kullback-Leibler divergence between two members has a closed form in
$A$ alone. Using $\log(p_{\eta_1}/p_{\eta_2}) = (\eta_1 - \eta_2)^\top T - A(\eta_1) + A(\eta_2)$
and $\mathbb{E}_{\eta_1}[T] = \nabla A(\eta_1)$,

$$\mathrm{KL}(p_{\eta_1} \,\|\, p_{\eta_2}) = A(\eta_2) - A(\eta_1) - (\eta_2 - \eta_1)^\top\nabla A(\eta_1)$$

This is the **Bregman divergence** of the convex function $A$: the gap
between $A$ at $\eta_2$ and its tangent plane drawn at $\eta_1$. It is
non-negative because $A$ is convex, and zero only when
$\eta_1 = \eta_2$ under minimality. For the Poisson, with $A = e^\eta$, it
gives $\lambda_1\log(\lambda_1/\lambda_2) - \lambda_1 + \lambda_2$; at
$\lambda_1 = 2$ and $\lambda_2 = 3.5$ that is 0.3808, which a direct
summation of the two pmfs confirms.

The same inequality answers the chapter's question, which distributions keep
appearing and why those, in one theorem.

**Theorem (maximum entropy).** Among all densities $q$ with respect to $\nu$
that satisfy $\mathbb{E}_q[T] = \mu$, where $\mu = \nabla A(\eta)$ for some
interior $\eta$, the entropy relative to $h$, $-\int q\log(q/h)\,d\nu$, is maximised
uniquely by $p_\eta$.

*Proof.* For such a $q$,

$$0 \le \mathrm{KL}(q \,\|\, p_\eta) = \int q\log\frac{q}{h}\,d\nu - \eta^\top\mu + A(\eta)$$

and the same computation with $q = p_\eta$ gives exactly
$\int p_\eta\log(p_\eta/h)\,d\nu = \eta^\top\mu - A(\eta)$. So
$\int q\log(q/h) \ge \int p_\eta\log(p_\eta/h)$, with equality only when
$\mathrm{KL}(q\,\|\,p_\eta) = 0$, that is, $q = p_\eta$. $\square$

With Lebesgue measure on $\mathbb{R}$, $h = 1$, and $T = (x, x^2)$, the
normal is the maximum-entropy density for a given mean and variance. On
$(0, \infty)$ with $T = x$, the exponential is maximum entropy for a given
mean. The standard families are what you get when you fix a few moments and
assume nothing else, which is why they recur whenever a modeller knows
little.

**Theorem (mean-value parameterisation).** In a minimal regular family, the
map $\eta \mapsto \mu(\eta) = \nabla A(\eta)$ is a smooth bijection from
$\mathcal{N}$ onto the interior of $C$, with a smooth inverse.

*Proof.* Strict convexity makes the map injective: for $\eta_1 \ne \eta_2$,
$(\nabla A(\eta_1) - \nabla A(\eta_2))^\top(\eta_1 - \eta_2) > 0$. Its
Jacobian $\nabla^2 A = \operatorname{Var}(T)$ is positive definite under
minimality, so the inverse function theorem gives a smooth local inverse,
which injectivity makes global. The image avoids the boundary of $C$: if
$\mu(\eta)$ had a supporting direction $u$, then $u^\top(T - \mu) \le 0$
almost surely with mean zero, so $u^\top T$ would be almost surely
constant, contradicting minimality. That every interior point is reached is
the existence half of the maximum likelihood criterion, proved in Brown's
monograph for regular families, which are steep. $\square$

The inverse map turns the Legendre transform
$A^*(\mu) = \sup_\eta\{\eta^\top\mu - A(\eta)\}$ into something concrete.
For $\mu$ in the interior of $C$ the supremum is attained at $\eta(\mu)$, so
$A^*(\mu) = \eta(\mu)^\top\mu - A(\eta(\mu)) = \int p_\eta\log(p_\eta/h)\,d\nu$,
minus the entropy relative to $h$, and $\nabla A^*(\mu) = \eta(\mu)$.
Substituting into the divergence formula gives

$$\mathrm{KL}(p_{\eta_1} \,\|\, p_{\eta_2}) = A^*(\mu_1) - A^*(\mu_2) - (\mu_1 - \mu_2)^\top\nabla A^*(\mu_2)$$

the Bregman divergence of $A^*$ in mean coordinates, with the arguments in
the opposite order. Three results on this page are one theorem seen from
three sides: the maximum-entropy hypothesis $\mu = \nabla A(\eta)$ is the
condition $\mu \in \operatorname{int} C$, the maximum likelihood estimator
exists exactly when $\bar T \in \operatorname{int} C$, and it equals
$\nabla A^*(\bar T)$.

## Conjugate priors and linear posterior means

The core tier described conjugacy as closure of the exponential form under
Bayes' rule. That closure has a sharper consequence, due to Diaconis and
Ylvisaker: the posterior mean of $\mu = \nabla A(\eta)$ is an exact weighted
average of a prior guess and the sample mean $\bar T$. For $k = 1$ it reads
as follows.

**Lemma 3.** Let $\mathcal{N} = (a, b)$ be open and take the prior density
$\pi(\eta) \propto \exp\{\tau_0\eta - n_0A(\eta)\}$ with $n_0 > 0$, assumed
integrable and tending to 0 at both ends of $(a, b)$. Then
$\mathbb{E}_\pi[A'(\eta)] = \tau_0/n_0$.

*Proof.* Differentiate the prior: $\pi'(\eta) = (\tau_0 - n_0A'(\eta))\,\pi(\eta)$.
Integrate over $(a, b)$. The left side gives $\pi(b^-) - \pi(a^+) = 0$ by
the boundary assumption, so $\int(\tau_0 - n_0A'(\eta))\,\pi(\eta)\,d\eta = 0$. $\square$

After $n$ observations the posterior has the same form with
$\tau_0 + n\bar T$ and $n_0 + n$ in place of $\tau_0$ and $n_0$, so

$$\mathbb{E}[\mu \mid x_1, \dots, x_n] = \frac{\tau_0 + n\bar T}{n_0 + n} = \frac{n_0}{n_0 + n}\cdot\frac{\tau_0}{n_0} + \frac{n}{n_0 + n}\cdot\bar T$$

The prior acts as $n_0$ pseudo-observations with mean $\tau_0/n_0$. For the
Poisson, a Gamma($\alpha$, $\beta$) prior on $\lambda$ becomes
$\pi(\eta) \propto \exp\{\alpha\eta - \beta e^\eta\}$ on $\eta = \log\lambda$,
so $\tau_0 = \alpha$ and $n_0 = \beta$, and the posterior mean of $\lambda$
is $(\alpha + \sum x_i)/(\beta + n)$, the familiar formula, derived without
computing a single posterior integral. For the Bernoulli, a
Beta($a$, $b$) prior on $p$ gives $\tau_0 = a$ and $n_0 = a + b$.

**Counterexample: an improper prior.** The lemma needs $\pi$ to be a proper
density. For the Bernoulli with $a = 0$, the prior on $\eta$ is proportional
to $(1 + e^\eta)^{-b}$, which tends to 1 as $\eta \to -\infty$. It is not
integrable, so there is no proper prior, and the weighted-average identity
has nothing to average over. Diaconis and Ylvisaker give the exact
condition: the conjugate prior is proper precisely when $n_0 > 0$ and
$\tau_0/n_0$ lies in the interior of $C$, the convex support of $T$. For the
Bernoulli, $C = [0, 1]$ and $\tau_0/n_0 = a/(a + b)$, so the condition is
$a, b > 0$, the familiar requirement on a beta prior. Diaconis and Ylvisaker also prove the
converse: under mild conditions, a prior that makes the posterior mean of
$\mu$ linear in $\bar T$ for every $n$ must be conjugate. Linearity of the
posterior mean characterises the conjugate family, which is the precise
sense in which conjugacy belongs to exponential families and to nothing
else.

## Completeness, proved

**Theorem.** In a minimal exponential family whose parameter set contains an
open subset of $\mathbb{R}^k$, the statistic $T$ is complete: if
$\mathbb{E}_\eta[g(T)] = 0$ for every $\eta$ in that open set, then
$g(T) = 0$ almost surely.

*Proof for $k = 1$.* Let $\mu_T$ be the image of $h\,d\nu$ under $T$, so that
$T$ has law $e^{\eta t - A(\eta)}\mu_T(dt)$. The hypothesis says, for
$\eta \in (a, b)$,

$$\int g^+(t)\,e^{\eta t}\,\mu_T(dt) = \int g^-(t)\,e^{\eta t}\,\mu_T(dt)$$

Fix $\eta_0 \in (a, b)$ and define finite measures
$m_\pm(dt) = g^\pm(t)\,e^{\eta_0 t}\mu_T(dt)$. Setting $\eta = \eta_0$ shows
$m_+$ and $m_-$ have the same total mass $c$. If $c = 0$, then $g = 0$
$\mu_T$-almost everywhere. Otherwise $m_\pm/c$ are probability measures whose
moment generating functions agree for $s \in (a - \eta_0, b - \eta_0)$, an
interval around 0, and so they are equal. Then $g^+ = g^-$ almost
everywhere, and since the two have disjoint supports, both vanish. The case
$k > 1$ uses the multivariate uniqueness theorem for moment generating
functions in the same way. $\square$

**Counterexample without the open set.** In the curved family
$N(\theta, \theta^2)$, the minimal sufficient statistic is
$(\bar X, S^2)$, two-dimensional for a one-dimensional parameter. Since
$\mathbb{E}[\bar X^2] = \theta^2 + \theta^2/n$ and $\mathbb{E}[S^2] = \theta^2$,

$$g(\bar X, S^2) = \frac{n}{n+1}\bar X^2 - S^2$$

has mean zero for every $\theta$ but is not zero. The statistic is sufficient
and not complete, so Lehmann-Scheffé does not apply, and the family has no
uniformly minimum-variance unbiased estimator of $\theta$ constructed by that
route. A simulation with $n = 5$ and $\theta \in \{0.5, 2, -3\}$ returns
sample means of $g$ within two standard errors of zero, as it must.

## Proving that a family is not exponential

The core tier gave the uniform and the Cauchy as families outside the class.
The uniform falls to the null-set argument in the first section. For a
family with fixed support, such as the Cauchy, a sharper tool is needed.

**Lemma 4 (finite span).** If $\{p_\theta\}$ is a $k$-parameter exponential
family, then for any fixed $\theta_0$ the functions

$$x \mapsto \log p_\theta(x) - \log p_{\theta_0}(x), \qquad \theta \in \Theta$$

all lie in the linear span of $\{1, T_1, \dots, T_k\}$, a space of dimension
at most $k + 1$.

*Proof.* The difference equals $(\eta(\theta) - \eta(\theta_0))^\top T(x) - A(\eta(\theta)) + A(\eta(\theta_0))$. $\square$

For the Cauchy location family, the difference is
$\log(1 + x^2) - \log(1 + (x - \theta)^2)$. Suppose that for distinct
$\theta_1, \dots, \theta_m$ and constants $c_0, \dots, c_m$,

$$c_0 + \sum_{j=1}^m c_j\log\left(1 + (x - \theta_j)^2\right) = 0 \qquad \text{for all real } x$$

Differentiate in $x$:

$$\sum_{j=1}^m c_j\,\frac{2(x - \theta_j)}{(x - \theta_j)^2 + 1} = 0$$

The left side is a rational function whose partial fraction expansion has
simple poles at $\theta_j \pm i$, distinct for distinct $\theta_j$, with
residue $c_j$ at each. A rational function that vanishes on $\mathbb{R}$
vanishes identically, and uniqueness of partial fractions forces every
$c_j = 0$. So the functions $\log(1 + (x - \theta)^2)$, together with
constants, span an infinite-dimensional space, and Lemma 4 rules out every
finite $k$. The same argument disposes of the Student $t$ location family
with $\nu$ degrees of freedom, whose log-density differences produce poles
at $\theta_j \pm i\sqrt\nu$ instead.

**Why Pitman-Koopman-Darmois needs its conditions.** The theorem says that
among smooth families with support free of $\theta$, only exponential
families admit a *continuous* sufficient statistic of fixed dimension for
every $n$. Both hypotheses carry weight.

The regularity of the statistic is not a technicality. Every family has a
one-dimensional sufficient statistic if measurability is all you ask for.
Take $n$ observations in $(0, 1)$ and interleave their decimal digits:
$x_1 = 0.a_1a_2\ldots$ and $x_2 = 0.b_1b_2\ldots$ map to
$0.a_1b_1a_2b_2\ldots$, and so on for more coordinates. With a fixed
convention for expansions ending in repeated 9s, this is a measurable
injection of $(0, 1)^n$ into $(0, 1)$ with a measurable inverse, so the
single number it produces carries the whole sample and is sufficient for
any family. It is wildly discontinuous. The theorem's continuity
requirement is what rules this out, and it is why the result is about
statistics that summarise, not ones that encode.

The support condition matters too. The shifted exponential
$f(x \mid \theta) = e^{-(x - \theta)}$ on $x > \theta$ has the
one-dimensional sufficient statistic $X_{(1)}$ for every $n$, and
Uniform($0, \theta$) has $X_{(n)}$. Neither is exponential, by the null-set
argument. What these families have instead is a boundary that moves with
the parameter, which gives the rate-$n$ estimation the core tier derived
for the uniform. Both kinds of reduction, the exponential family's and the
moving boundary's, return in [sufficiency and data
reduction](/book/15-sufficiency-and-data-reduction).

## Further reading

- [Brown, Fundamentals of Statistical Exponential Families](https://projecteuclid.org/ebooks/institute-of-mathematical-statistics-lecture-notes-monograph-series/Fundamentals-of-statistical-exponential-families-with-applications-in-statistical-decision/toc/10.1214/lnms/1215466757).
  The standard monograph. It proves the existence criterion for the maximum
  likelihood estimator, steepness, and the convex duality this page used,
  in full generality.
- [Jordan, The exponential family: basics](https://people.eecs.berkeley.edu/~jordan/courses/260-spring10/other-readings/chapter8.pdf).
  A readable chapter that derives the cumulant, moment-matching, and
  maximum-entropy results with a machine learning reader in mind.
- [Keener, Theoretical Statistics](https://link.springer.com/book/10.1007/978-0-387-93839-4).
  The early chapters treat exponential families, completeness, and
  sufficiency at the measure-theoretic level of this page, with many
  exercises.
- [Lehmann and Casella, Theory of Point Estimation](https://link.springer.com/book/10.1007/b98854).
  The reference for completeness, Lehmann-Scheffé, and the converse to the
  Cramér-Rao equality case.
- [Diaconis and Ylvisaker, Conjugate priors for exponential families](https://doi.org/10.1214/aos/1176344611).
  The paper behind Lemma 3, with the converse that linear posterior means
  force a conjugate prior.
- [MIT OCW 18.655 Mathematical Statistics](https://ocw.mit.edu/courses/18-655-mathematical-statistics-spring-2016/).
  Lecture notes that move from exponential families to sufficiency and
  optimal estimation in the order this book follows.
