---
tier: postgrad
minutes: 30
sources:
  - title: "Wasserman, 36-705 Intermediate Statistics, lecture notes 14 (decision theory)"
    url: "https://www.stat.cmu.edu/~larry/=stat705/"
  - title: "Stein (1981), Estimation of the mean of a multivariate normal distribution, Annals of Statistics"
    url: "https://projecteuclid.org/journals/annals-of-statistics/volume-9/issue-6/Estimation-of-the-Mean-of-a-Multivariate-Normal-Distribution/10.1214/aos/1176345632.full"
  - title: "James and Stein (1961), Estimation with quadratic loss"
    url: "https://projecteuclid.org/proceedings/berkeley-symposium-on-mathematical-statistics-and-probability/Proceedings-of-the-Fourth-Berkeley-Symposium-on-Mathematical-Statistics-and/Chapter/Estimation-with-Quadratic-Loss/bsmsp/1200512173"
  - title: "van der Vaart, Asymptotic Statistics, chapter 8 (efficiency, Hodges, local asymptotic minimax)"
    url: "https://www.cambridge.org/core/books/asymptotic-statistics/A3C7DAD3F7E66A1FA60E9C8FE132EE1D"
  - title: "MIT 18.655 Mathematical Statistics, Spring 2016"
    url: "https://ocw.mit.edu/courses/18-655-mathematical-statistics-spring-2016/"
---

## Bayes rules minimise posterior loss, and unbiased rules are Bayes only with zero risk

The core tier defined a Bayes estimator as a minimiser of the Bayes risk
$r(\pi, \hat\theta)$ over all estimators. That is a minimisation over a space of
functions, which looks hard. It reduces to a minimisation over numbers, one data
set at a time.

**Theorem (posterior-risk reduction).** Let $L \ge 0$ be jointly measurable, let
$\pi$ be a prior on $\Theta$, and suppose the posterior $\pi(\cdot \mid x)$
exists as a regular conditional distribution, which holds whenever $\Theta$ is a
standard Borel space. Write $m$ for the marginal law of $X$. If for $m$-almost
every $x$ the posterior expected loss
$\rho(a \mid x) = \int L(\theta, a)\,\pi(d\theta \mid x)$ attains its infimum at
some $\delta^*(x)$, with $\delta^*$ measurable, then $\delta^*$ is a Bayes rule.

*Proof.* The joint law of $(\theta, X)$ disintegrates in two ways: prior times
model, or marginal times posterior. Because $L \ge 0$, Tonelli's theorem lets
you swap the order of integration with no integrability hypothesis:

$$r(\pi, \delta) = \int_\Theta \int L(\theta, \delta(x))\,P_\theta(dx)\,\pi(d\theta) = \int \rho(\delta(x) \mid x)\,m(dx) \ge \int \rho(\delta^*(x) \mid x)\,m(dx) = r(\pi, \delta^*)$$

for every estimator $\delta$. $\square$

Under squared error with $\int \theta^2\,\pi(d\theta) < \infty$,
$\rho(a \mid x) = \operatorname{Var}(\theta \mid x) + (a - \mathbb{E}[\theta \mid x])^2$,
so the Bayes rule is the posterior mean. Under absolute error it is a posterior
median, and under zero-one loss on a discrete $\Theta$ it is a posterior mode.
The measurability of $\delta^*$ is automatic in these three cases and is the
technical point that needs a measurable-selection theorem in general.

**Lemma.** Under squared error, if $\delta$ is both unbiased for $\theta$ and a
Bayes rule for a prior with $\int \theta^2\, d\pi < \infty$, then
$r(\pi, \delta) = 0$.

*Proof.* A Bayes rule under squared error is $\delta(X) = \mathbb{E}[\theta \mid X]$.
Condition on $X$ and on $\theta$ in turn:
$\mathbb{E}[\delta\theta] = \mathbb{E}\big[\delta\,\mathbb{E}[\theta \mid X]\big] = \mathbb{E}[\delta^2]$
and
$\mathbb{E}[\delta\theta] = \mathbb{E}\big[\theta\,\mathbb{E}[\delta \mid \theta]\big] = \mathbb{E}[\theta^2]$,
the second using unbiasedness. So
$r(\pi, \delta) = \mathbb{E}[\delta^2] - 2\mathbb{E}[\delta\theta] + \mathbb{E}[\theta^2] = 0$. $\square$

For $X_1, \dots, X_n \sim N(\theta, \sigma^2)$, the Bayes risk of $\bar X$ is
$\sigma^2/n > 0$ under every proper prior, so the lemma rules out every prior
with $\int\theta^2\,d\pi < \infty$. Tweedie's formula closes the gap for the
rest. With $m$ the marginal density of $\bar X$, the posterior mean is
$\mathbb{E}[\theta \mid \bar x] = \bar x + (\sigma^2/n)\,(\ln m)'(\bar x)$, which
equals $\bar x$ for every $\bar x$ only if $m$ is constant, and no probability
density on $\mathbb{R}$ is. So $\bar X$ is Bayes for no proper prior at all.
The next two sections still prove that $\bar X$ is minimax and admissible. It
earns both properties as a *limit* of Bayes rules, which is the recurring
pattern of this theory.

## Minimax rules as Bayes rules with constant risk

**Theorem.** If $\delta_\pi$ is Bayes for $\pi$ and
$\sup_\theta R(\theta, \delta_\pi) \le r(\pi, \delta_\pi)$, then $\delta_\pi$ is
minimax and $\pi$ is least favourable.

*Proof.* For any $\delta$,
$\sup_\theta R(\theta, \delta) \ge \int R(\theta, \delta)\,d\pi = r(\pi, \delta) \ge r(\pi, \delta_\pi) \ge \sup_\theta R(\theta, \delta_\pi)$.
For any other prior $\pi'$ with Bayes rule $\delta_{\pi'}$,
$r(\pi', \delta_{\pi'}) \le r(\pi', \delta_\pi) \le \sup_\theta R(\theta, \delta_\pi) \le r(\pi, \delta_\pi)$. $\square$

A Bayes rule with constant risk satisfies the hypothesis with equality, so the
working recipe is: find a prior whose Bayes rule has flat risk.

**The binomial, worked.** Let $X \sim \operatorname{Bin}(n, p)$ with squared-error
loss. Under a $\operatorname{Beta}(a, a)$ prior the Bayes rule is
$\delta_a = (X + a)/(n + 2a)$, with risk

$$R(p, \delta_a) = \frac{np(1-p) + a^2(1-2p)^2}{(n+2a)^2} = \frac{a^2 + (n - 4a^2)\,p + (4a^2 - n)\,p^2}{(n+2a)^2}$$

The coefficients of $p$ and $p^2$ vanish together when $a = \sqrt n/2$. The risk
is then the constant $a^2/(n + 2a)^2 = 1/\big(4(\sqrt n + 1)^2\big)$, and
$\delta^* = (X + \sqrt n/2)/(n + \sqrt n)$ is minimax.

At $n = 16$, the minimax risk is $1/100 = 0.01$. The maximum likelihood estimate
$X/n$ has risk $p(1-p)/16$, which peaks at $1/64 \approx 0.0156$, so it is not
minimax. Yet it has the smaller risk whenever $p(1-p) < 0.16$, that is for
$p < 0.2$ or $p > 0.8$. In general, $\delta^*$ wins exactly on
$|p - \tfrac12| < \sqrt{2\sqrt n + 1}\,/\,\big(2(\sqrt n + 1)\big)$, an interval
of half-width roughly $n^{-1/4}/\sqrt 2$. The minimax rule buys a better worst
case by doing worse over most of $[0,1]$ once $n$ is large. That is a concrete
reason to distrust minimaxity as the sole criterion.

**Theorem (limits of Bayes rules).** If priors $\pi_k$ have Bayes risks
$r_k = r(\pi_k, \delta_{\pi_k})$ and
$\sup_\theta R(\theta, \delta) \le \limsup_k r_k$, then $\delta$ is minimax.

*Proof.* For any $\delta'$ and every $k$,
$\sup_\theta R(\theta, \delta') \ge r(\pi_k, \delta') \ge r_k$, so
$\sup_\theta R(\theta, \delta') \ge \limsup_k r_k \ge \sup_\theta R(\theta, \delta)$. $\square$

For the normal mean with $\pi_\tau = N(0, \tau^2)$, the Bayes risk is
$(\sigma^2/n)\,\tau^2/(\tau^2 + \sigma^2/n)$, which increases to $\sigma^2/n$ as
$\tau \to \infty$. That limit equals the constant risk of $\bar X$, so $\bar X$
is minimax, although no prior makes it Bayes.

## Admissibility: Blyth's argument in one dimension, Stein's identity in three

**Theorem.** For $X \sim N(\theta, 1)$ with $\theta \in \mathbb{R}$, the estimator
$\delta_0(X) = X$ is admissible under squared error. By sufficiency and scaling,
the same holds for $\bar X$ with $n$ observations and any known $\sigma^2$.

*Proof (Blyth's method).* Suppose $\delta'$ dominates $\delta_0$, so
$R(\theta, \delta') \le 1$ everywhere with strict inequality at some $\theta_0$.
The risk of $\delta'$ is continuous in $\theta$. To see this, write
$R(\theta, \delta') = e^{-\theta^2/2}\int (\delta'(x) - \theta)^2 e^{\theta x}\phi(x)\,dx$.
Since $(\delta' - \theta)^2 \ge \delta'^2/2 - \theta^2$, finite risk at every
$\theta$ makes $\int \delta'(x)^2 e^{\theta x}\phi(x)\,dx$ finite for every
$\theta$, and likewise for $\delta'$ and 1 in place of $\delta'^2$. A two-sided
Laplace transform that is finite on all of $\mathbb{R}$ is analytic there, and
the risk is a combination of three such transforms, so it is continuous. So there are $\varepsilon > 0$ and
an interval $[a, b]$ on which $R(\theta, \delta') \le 1 - \varepsilon$. Let
$M = \max(|a|, |b|)$ and use the prior $\pi_\tau = N(0, \tau^2)$, whose Bayes
rule $\delta_\tau = \tau^2 X/(1 + \tau^2)$ has Bayes risk $\tau^2/(1 + \tau^2)$.
Two gaps in Bayes risk are available:

$$r(\pi_\tau, \delta_0) - r(\pi_\tau, \delta') \ge \varepsilon \int_a^b \frac{\phi(\theta/\tau)}{\tau}\,d\theta \ge \frac{\varepsilon\,(b-a)\,e^{-M^2/(2\tau^2)}}{\sqrt{2\pi}\,\tau}$$

$$r(\pi_\tau, \delta_0) - r(\pi_\tau, \delta_\tau) = 1 - \frac{\tau^2}{1+\tau^2} = \frac{1}{1+\tau^2}$$

Because $\delta_\tau$ is Bayes, $r(\pi_\tau, \delta') \ge r(\pi_\tau, \delta_\tau)$,
so the first gap is at most the second. Multiplying both by $1 + \tau^2$ gives a
left side of order $\varepsilon(b - a)\,\tau/\sqrt{2\pi}$, which diverges, and a
right side of 1. That is a contradiction. $\square$

The same argument in $\mathbb{R}^p$ with $\pi_\tau = N(0, \tau^2 I_p)$ explains
where dimension enters. The prior mass of a fixed ball shrinks like
$\tau^{-p}$, while the Bayes-risk gap is $p/(1 + \tau^2)$, of order $\tau^{-2}$.
The contradiction needs $\tau^{-p} \gg \tau^{-2}$, which holds only for $p = 1$.
At $p = 2$, $X$ is still admissible. The result goes back to
[Stein (1956)](https://projecteuclid.org/euclid.bsmsp/1200501656), and the
proof usually given, with a more careful sequence of priors, is credited to
James and Stein (1961). At $p \ge 3$ the argument cannot be rescued, because the
conclusion is false.

**Lemma (Stein's identity).** Let $Z \sim N(\theta, 1)$ and let $g$ be absolutely
continuous with $\mathbb{E}|g'(Z)| < \infty$. Then
$\mathbb{E}[(Z - \theta)\,g(Z)] = \mathbb{E}[g'(Z)]$.

*Proof.* Since $\tfrac{d}{dt}\phi(t - \theta) = -(t - \theta)\phi(t - \theta)$,
the density itself is a tail integral:
$\phi(z - \theta) = \int_z^\infty (t - \theta)\phi(t - \theta)\,dt$ for
$z > \theta$, and $\phi(z - \theta) = -\int_{-\infty}^z (t - \theta)\phi(t - \theta)\,dt$
for $z < \theta$. Substitute these into $\mathbb{E}[g'(Z)] = \int g'(z)\phi(z - \theta)\,dz$
and exchange the order of integration, which Fubini's theorem licenses because
$\mathbb{E}|g'(Z)| < \infty$. On $z > \theta$ the inner integral becomes
$\int_\theta^t g'(z)\,dz = g(t) - g(\theta)$, and the half-line $z < \theta$
gives the mirror expression, so

$$\mathbb{E}[g'(Z)] = \int (t - \theta)\big(g(t) - g(\theta)\big)\phi(t - \theta)\,dt = \mathbb{E}[(Z - \theta)\,g(Z)]$$

where the $g(\theta)$ term drops because $\mathbb{E}[Z - \theta] = 0$. $\square$

In $\mathbb{R}^p$, with $X \sim N_p(\theta, I)$ and $g : \mathbb{R}^p \to \mathbb{R}^p$
weakly differentiable with $\mathbb{E}\sum_i |\partial_i g_i(X)| < \infty$,
applying the lemma coordinatewise gives
$\mathbb{E}[(X - \theta)^\top g(X)] = \mathbb{E}[\nabla \cdot g(X)]$. For an
estimator of the form $X - g(X)$,

$$\mathbb{E}\lVert X - g(X) - \theta\rVert^2 = p - 2\,\mathbb{E}[\nabla \cdot g(X)] + \mathbb{E}\lVert g(X)\rVert^2$$

and the right side involves no $\theta$ except through the law of $X$. Take
$g(x) = (p - 2)\,x/\lVert x\rVert^2$. Then
$\partial_i\big(x_i/\lVert x\rVert^2\big) = 1/\lVert x\rVert^2 - 2x_i^2/\lVert x\rVert^4$,
so $\nabla \cdot g = (p-2)^2/\lVert x\rVert^2$, and
$\lVert g\rVert^2 = (p - 2)^2/\lVert x\rVert^2$. The James-Stein risk is therefore

$$R(\theta, \delta_{\mathrm{JS}}) = p - (p-2)^2\,\mathbb{E}_\theta\!\left[\frac{1}{\lVert X\rVert^2}\right]$$

The measure-theoretic condition decides the dimension. In polar coordinates,
$\int_{\lVert x\rVert < 1} \lVert x\rVert^{-2}\,dx$ is a multiple of
$\int_0^1 r^{p-3}\,dr$, finite if and only if $p \ge 3$. So for $p \ge 3$ the
expectation is finite and positive, and the risk is strictly below $p$ at every
$\theta$. At $\theta = 0$, $\lVert X\rVert^2 \sim \chi^2_p$ with
$\mathbb{E}[1/\chi^2_p] = 1/(p-2)$, so the risk is exactly 2 in every dimension.
Jensen's inequality, $\mathbb{E}[1/\lVert X\rVert^2] \ge 1/(p + \lVert\theta\rVert^2)$,
gives the upper bound $R \le p - (p-2)^2/(p + \lVert\theta\rVert^2)$, so the gain
fades as $\lVert\theta\rVert$ grows but never vanishes. A simulation at $p = 10$
gives risks of about 2.01, 2.74, 5.99, and 9.39 at $\lVert\theta\rVert = 0, 1, 3, 10$,
against 10 for $X$. The positive-part rule, which replaces the shrinkage factor
$1 - (p-2)/\lVert X\rVert^2$ by its positive part, does better still, so
$\delta_{\mathrm{JS}}$ is itself inadmissible.

## Hodges' estimator in exact numbers

The core tier described Hodges' estimator. Its risk has a closed form, and the
closed form shows exactly how superefficiency is paid for.

Let $X_1, \dots, X_n \sim N(\theta, 1)$ and
$T_n = \bar X\,\mathbf{1}\{|\bar X| \ge n^{-1/4}\}$. Write
$\bar X = \theta + Z/\sqrt n$ with $Z \sim N(0,1)$. Because
$T_n - \theta = (\bar X - \theta)\mathbf 1\{|\bar X| \ge n^{-1/4}\} - \theta\,\mathbf 1\{|\bar X| < n^{-1/4}\}$
and the two indicators are disjoint,

$$n R(\theta, T_n) = \mathbb{E}\big[Z^2\,\mathbf 1\{|\sqrt n\,\theta + Z| \ge n^{1/4}\}\big] + n\theta^2\,P\big(|\sqrt n\,\theta + Z| < n^{1/4}\big)$$

Three regimes follow.

- At $\theta = 0$, the first term is $\mathbb{E}[Z^2\mathbf 1\{|Z| \ge n^{1/4}\}] \to 0$
  and the second vanishes, so $nR(0, T_n) \to 0$. At $n = 100$ it is already
  0.0186, against 1 for $\bar X$.
- At fixed $\theta \ne 0$, the probability in the second term decays faster
  than any power of $n$, so $nR(\theta, T_n) \to 1$. At
  every fixed $\theta$, $T_n$ is asymptotically at least as good as $\bar X$.
- Along $\theta_n = n^{-1/4}$, the probability in the second term is
  $P(-2n^{1/4} < Z < 0) \to 1/2$, so
  $nR(\theta_n, T_n) \approx \sqrt n/2$. The exact values are 5.5, 50.5, and
  500.5 at $n = 10^2, 10^4, 10^6$. The supremum over $\theta$ is larger still,
  about 5.58, 68.9, and 858, attained near $\theta = 0.9\,n^{-1/4}$.

So $\sup_\theta nR(\theta, T_n) \to \infty$ while $nR(\theta, \bar X) = 1$. In the
local parameterisation $\theta = h/\sqrt n$, the event $|\bar X| < n^{-1/4}$ has
probability tending to 1, so $\sqrt n(T_n - \theta) \to -h$ in probability. The
limit law depends on $h$, so $T_n$ is not *regular*.

The repair is the Hájek-Le Cam local asymptotic minimax theorem. Under
differentiability in quadratic mean at $\theta_0$, every estimator sequence
satisfies

$$\lim_{c \to \infty}\ \liminf_{n \to \infty}\ \sup_{|h| \le c}\ n\,\mathbb{E}_{\theta_0 + h/\sqrt n}\big(T_n - \theta_0 - h/\sqrt n\big)^2 \ge \frac{1}{I(\theta_0)}$$

For Hodges' estimator at $\theta_0 = 0$, the inner supremum behaves like $c^2$, so
the bound holds with room to spare. Le Cam proved in 1953 that the set of
parameter values where any estimator beats $1/I(\theta)$ in the pointwise sense
has Lebesgue measure zero. No stable online copy of his paper exists, and
chapter 8 of van der Vaart's *Asymptotic Statistics*, in Further reading, proves
the result. Superefficiency is possible, and it is always paid
for in a shrinking neighbourhood.

## Equivariance: the best location rule is a flat-prior posterior mean

The core tier named equivariance as the second way to restrict the class. Unlike
unbiasedness, it always delivers a best member, provided some equivariant
estimator has finite risk, and the proof is short enough to
give in full.

Let $X_1, \dots, X_n$ be i.i.d. with density $f(x - \theta)$, where $f$ is known
and $\theta \in \mathbb{R}$ is a location parameter. An estimator is
*location equivariant* if $\delta(x_1 + c, \dots, x_n + c) = \delta(x_1, \dots, x_n) + c$
for every $c$.

**Theorem (Pitman).** Under squared error, every equivariant estimator with
finite risk has constant risk, and the one with the smallest risk is

$$\delta^*(x) = \frac{\int \theta \prod_{i=1}^n f(x_i - \theta)\,d\theta}{\int \prod_{i=1}^n f(x_i - \theta)\,d\theta}$$

*Proof.* Equivariance gives $\delta(X) - \theta = \delta(X - \theta\mathbf 1)$, and
$X - \theta\mathbf 1$ has the same law for every $\theta$, so the risk does not
depend on $\theta$. Compute it at $\theta = 0$. Let
$Y = (X_2 - X_1, \dots, X_n - X_1)$, which is unchanged by shifts. Any
equivariant $\delta$ can be written $\delta(X) = X_1 - v(Y)$ with
$v(Y) = X_1 - \delta(X)$, a function of $Y$ alone, and conversely every
measurable $v$ gives an equivariant rule. Minimising
$\mathbb{E}_0[(X_1 - v(Y))^2]$ over functions of $Y$ is a conditional-expectation
problem, solved by $v^*(Y) = \mathbb{E}_0[X_1 \mid Y]$. Writing the conditional
density of $X_1$ given $Y = y$ as proportional to $f(u)\prod_{i \ge 2} f(u + y_i)$
and substituting $u = x_1 - \theta$ turns $x_1 - \mathbb{E}_0[X_1 \mid Y = y]$
into the displayed ratio. $\square$

The formula is the posterior mean under the improper flat prior
$\pi(\theta) \propto 1$, so the best equivariant rule is a generalised Bayes
rule, which is the same "limit of Bayes" pattern as before. A further theorem,
due to Girshick and Savage (1951), shows that under mild conditions the Pitman
estimator is also minimax.

The answer need not be the sample mean. For the uniform on
$(\theta - \tfrac12, \theta + \tfrac12)$, the likelihood is flat on
$[X_{(n)} - \tfrac12,\ X_{(1)} + \tfrac12]$ and zero elsewhere, so $\delta^*$ is
the midrange $(X_{(1)} + X_{(n)})/2$. Its variance is
$1/\big(2(n+1)(n+2)\big)$, against $1/(12n)$ for $\bar X$. At $n = 10$ that is
0.0038 against 0.0083, and the sample median is worse than both at about 0.019.
For the normal, $\delta^*$ is $\bar X$. The best rule within the class depends on
$f$ as sharply as the median-versus-mean comparison does.

## When restricting to unbiased estimators backfires

The core tier offered unbiasedness as one escape from crossing risk functions.
Two facts limit it.

**Unbiased estimators need not exist.** Let $X \sim \operatorname{Bin}(n, p)$.
For any estimator $\delta$,

$$\mathbb{E}_p[\delta(X)] = \sum_{x=0}^n \delta(x)\binom{n}{x}p^x(1-p)^{n-x}$$

is a polynomial in $p$ of degree at most $n$. So $g(p)$ has an unbiased
estimator if and only if $g$ is such a polynomial. The odds $p/(1-p)$, the
reciprocal $1/p$, and $p^{n+1}$ have none. The class you restricted to is empty.

**The unique unbiased estimator can be absurd.** Let $X \sim \operatorname{Poisson}(\lambda)$
and target $g(\lambda) = e^{-2\lambda}$, the chance of no events in two further
periods. Unbiasedness requires
$\sum_x \delta(x)\lambda^x/x! = e^{\lambda}e^{-2\lambda} = e^{-\lambda} = \sum_x (-1)^x\lambda^x/x!$
for all $\lambda > 0$. By uniqueness of power series coefficients,
$\delta(x) = (-1)^x$. That estimator reports $-1$ for an odd count, as an
estimate of a probability in $(0,1)$. It is dominated by
$\max(\delta, 0) = \mathbf 1\{X \text{ even}\}$: whenever $\delta = -1$, the loss
$(1 + g)^2$ drops to $g^2$, and $X$ is odd with positive probability at every
$\lambda$. So the only unbiased estimator is inadmissible, while the maximum
likelihood estimate $e^{-2X}$ is sensible.

The undergraduate tier's example, $S^2$ dominated by $W/(n+1)$ under normality, shows the
third limitation: even the best unbiased estimator can be inadmissible. Together
these are why unbiasedness is a tool for finding estimators, as in
[Sufficiency and data reduction](/book/15-sufficiency-and-data-reduction), and
not a criterion that justifies one.

## Further reading

- [Wasserman, 36-705 lecture notes](https://www.stat.cmu.edu/~larry/=stat705/).
  Lecture notes 14 prove the posterior-risk reduction and the constant-risk
  minimax theorem, with the binomial example at general $n$.
- [Stein (1981), Estimation of the mean of a multivariate normal distribution](https://projecteuclid.org/journals/annals-of-statistics/volume-9/issue-6/Estimation-of-the-Mean-of-a-Multivariate-Normal-Distribution/10.1214/aos/1176345632.full).
  The paper that introduced Stein's identity and the unbiased risk estimate,
  with the weak-differentiability conditions stated carefully.
- [James and Stein (1961), Estimation with quadratic loss](https://projecteuclid.org/proceedings/berkeley-symposium-on-mathematical-statistics-and-probability/Proceedings-of-the-Fourth-Berkeley-Symposium-on-Mathematical-Statistics-and/Chapter/Estimation-with-Quadratic-Loss/bsmsp/1200512173).
  The original dominance proof, by a different route from the identity used in
  this section.
- [van der Vaart, Asymptotic Statistics](https://www.cambridge.org/core/books/asymptotic-statistics/A3C7DAD3F7E66A1FA60E9C8FE132EE1D).
  Chapter 8 treats Hodges' estimator, regular estimators, the convolution
  theorem, and the local asymptotic minimax theorem in full.
- [MIT 18.655, Mathematical Statistics](https://ocw.mit.edu/courses/18-655-mathematical-statistics-spring-2016/).
  Lecture notes on the decision-theoretic framework, Bayes procedures, and
  minimax procedures at first-year graduate level.
