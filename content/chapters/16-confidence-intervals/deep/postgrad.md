---
tier: postgrad
minutes: 34
sources:
  - title: "Bahadur and Savage (1956), The nonexistence of certain statistical procedures in nonparametric problems, Annals of Mathematical Statistics"
    url: "https://doi.org/10.1214/aoms/1177728077"
  - title: "Gleser and Hwang (1987), The nonexistence of 100(1-α)% confidence sets of finite expected diameter in errors-in-variables and related models, Annals of Statistics"
    url: "https://doi.org/10.1214/aos/1176350597"
  - title: "Brown, Cai, and DasGupta (2001), Interval estimation for a binomial proportion, Statistical Science"
    url: "https://doi.org/10.1214/ss/1009213286"
  - title: "Buehler and Feddersen (1963), Note on a conditional property of Student's t, Annals of Mathematical Statistics"
    url: "https://doi.org/10.1214/aoms/1177704034"
  - title: "Buehler (1959), Some validity criteria for statistical inferences, Annals of Mathematical Statistics"
    url: "https://doi.org/10.1214/aoms/1177706070"
  - title: "Brown (1967), The conditional level of Student's t test, Annals of Mathematical Statistics"
    url: "https://doi.org/10.1214/aoms/1177698776"
  - title: "Welch (1939), On confidence limits and sufficiency, with particular reference to parameters of location, Annals of Mathematical Statistics"
    url: "https://doi.org/10.1214/aoms/1177732246"
  - title: "Pierce (1973), On some difficulties in a frequency theory of inference, Annals of Statistics"
    url: "https://doi.org/10.1214/aos/1176342362"
  - title: "Robinson (1976), Properties of Student's t and of the Behrens-Fisher solution to the two means problem, Annals of Statistics"
    url: "https://doi.org/10.1214/aos/1176343594"
  - title: "Robinson (1979), Conditional properties of statistical procedures, Annals of Statistics"
    url: "https://doi.org/10.1214/aos/1176344725"
  - title: "Dufour (1997), Some impossibility theorems in econometrics with applications to structural and dynamic models, Econometrica"
    url: "https://doi.org/10.2307/2171740"
---

The core tier defined uniformly most accurate sets and stated that coverage
can be exact or only asymptotic. This page proves the identity that ties
accuracy to expected length, then separates two meanings of "valid" that the
core left together: coverage at each parameter, and coverage uniformly over
the model. Two impossibility theorems follow from one perturbation
argument, one for nonparametric means and one for ratios of means. The page
then turns to what coverage fails to say about the data in hand, through
relevant subsets, and ends with the priors whose credible sets are also
approximate confidence sets.

Throughout, $C(X)$ is a confidence set for a real parameter
$\gamma = \gamma(P)$, with $\{(x, \gamma') : \gamma' \in C(x)\}$ jointly
measurable, and $\lambda$ is Lebesgue measure.

## Length, false coverage, and Pratt's identity

**Theorem (Pratt).** For every $P$ in the model,

$$\mathbb{E}_P\big[\lambda(C(X))\big] = \int_{\mathbb{R}} P\big(\gamma' \in C(X)\big)\,d\gamma' = \int_{\gamma' \ne \gamma(P)} P\big(\gamma' \in C(X)\big)\,d\gamma'$$

*Proof.* Write $\lambda(C(x)) = \int \mathbf 1\{\gamma' \in C(x)\}\,d\gamma'$ and
exchange the integrals by Tonelli's theorem, which needs only joint
measurability and non-negativity. The single point $\gamma(P)$ has measure
zero, which gives the second form. $\square$

The consequence is the reason uniform accuracy is worth having. Expected
length is the integral of the probabilities of covering false values. A set
that minimises each of those probabilities, as a uniformly most accurate set
does, therefore minimises expected length at every $P$ among sets with the
same coverage. The same holds for uniformly most accurate unbiased sets
within the class of unbiased sets.

A check with the normal mean, $\sigma/\sqrt n = 1$, and
$C = \bar X \pm 1.96$: the false-coverage probability at distance $\delta$ is
$\Phi(1.96 - \delta) - \Phi(-1.96 - \delta)$, and integrating over $\delta$
returns $3.92$, the length. The two-sided $z$ interval is uniformly most
accurate unbiased, so no unbiased 95% set for $\mu$ has smaller expected
length at any $\mu$.

A worked instance of the core tier's theorem on uniformly most accurate
bounds shows the whole chain. Let $X_1, \ldots, X_n$ be i.i.d. exponential
with rate $\lambda$ and $T = \sum_i X_i$, so $2\lambda T \sim \chi^2_{2n}$. The
family has monotone likelihood ratio in $-T$, so for each $\lambda_0$ the
uniformly most powerful test of $H_0: \lambda = \lambda_0$ against
$\lambda > \lambda_0$ rejects when $2\lambda_0 T < \chi^2_{2n, 1-\alpha}$ in
upper-tail notation. Accepting means $2\lambda_0 T \ge \chi^2_{2n,1-\alpha}$,
and collecting the accepted $\lambda_0$ gives the lower bound

$$\lambda \ge \frac{\chi^2_{2n,\,1-\alpha}}{2T}$$

which is therefore uniformly most accurate: among all $1-\alpha$ lower
bounds it has the smallest probability of falling below any false value
$\lambda' < \lambda$. The upper bound
$\lambda \le \chi^2_{2n,\alpha}/(2T)$ comes from the tests against
$\lambda < \lambda_0$ in the same way. With $n = 10$ and $T = 25$, the 95%
upper bound is $31.41/50 \approx 0.628$ events per unit time.

Pratt's identity has a one-sided form that says what this optimality buys.
For a lower bound $L$, writing $(\lambda - L)^+ = \int_{-\infty}^{\lambda}
\mathbf 1\{L \le \lambda'\}\,d\lambda'$ and applying Tonelli gives

$$\mathbb{E}_\lambda\big[(\lambda - L)^+\big] = \int_{\lambda' < \lambda} P_\lambda(L \le \lambda')\,d\lambda'$$

The uniformly most accurate bound minimises every integrand, so it has the
smallest expected shortfall below the true rate among all $1-\alpha$ lower
bounds, at every $\lambda$.

## Pointwise and uniform coverage

Say $C$ has **pointwise asymptotic coverage** $1-\alpha$ if
$\liminf_n P(\gamma(P) \in C_n) \ge 1-\alpha$ for each $P$, and **uniform
asymptotic coverage** if
$\liminf_n \inf_{P} P(\gamma(P) \in C_n) \ge 1-\alpha$. Only the second
supports a statement about a given $n$, because only the second says the
sample size needed does not depend on the unknown $P$.

**The Wald interval has infimum coverage zero at every $n$.** For
$X \sim \text{Binomial}(n,p)$, the count $X = 0$ gives the degenerate
interval $\{0\}$, which excludes every $p > 0$. So coverage is at most
$1 - (1-p)^n$, which tends to $0$ as $p \to 0$. At $n = 100$, exact
computation gives coverage $0.633$ at $p = 0.01$, $0.095$ at $p = 0.001$,
and $0.00995$ at $p = 0.0001$. The central limit theorem gives pointwise
coverage for every fixed $p \in (0,1)$ and nothing uniform. Clopper-Pearson,
by contrast, has coverage at least $1 - \alpha$ at every $p$ and every $n$,
as the undergraduate Going deeper page proves, which is uniform validity by
construction.

Clopper-Pearson overshoots because a discrete statistic cannot hit every
level. Randomisation removes the overshoot. Draw $U \sim U(0,1)$ independent
of $X$ and define

$$V_p(X, U) = P_p(X' > X) + U\,P_p(X' = X)$$

where $X'$ is an independent copy of $X$ under $p$. **Lemma.** $V_p(X, U)$ is
exactly $U(0,1)$ under $p$. *Proof.* Order the outcomes $x$ decreasingly.
On the event $X = x$, $V_p$ is uniform on the interval
$\big(P_p(X' > x),\ P_p(X' \ge x)\big]$ of length $P_p(X = x)$, and these
intervals tile $(0, 1]$ as $x$ runs over the support. $\square$ Since
$V_p = (1-U)P_p(X' > X) + U P_p(X' \ge X)$ increases in $p$, the set
$\{p : \alpha/2 \le V_p(X,U) \le 1 - \alpha/2\}$ is an interval with coverage
exactly $1-\alpha$ at every $p$. A simulation at $n = 20$, $p = 0.13$ gives
$0.949$. The price is that two analysts with the same data can report
different intervals, which is why randomised intervals are rare in practice
and common in proofs.

The failure is not special to the binomial. A clean way to see this is the
following theorem, whose proof is one inequality.

**Theorem (Bahadur and Savage).** Let $\mathcal P$ be the distributions on
$\mathbb{R}$ with finite variance, $\gamma(P)$ the mean, and $C$ a set based on
$n$ i.i.d. draws with $P^n(\gamma(P) \in C) \ge 1 - \alpha$ for every
$P \in \mathcal P$, and with $\sup C$ measurable. Then for every
$P \in \mathcal P$ and every $m \in \mathbb{R}$,
$P^n(m \in C) \ge 1 - \alpha$. In particular $\mathbb{E}_P[\lambda(C)] = \infty$
and $P^n(\sup C = \infty) \ge 1 - \alpha$.

*Proof.* Fix $P$ with mean $\mu_P$, a target $m$, and $\varepsilon \in (0,1)$.
Put $Q_\varepsilon = (1-\varepsilon)P + \varepsilon\,\delta_y$ with
$y = (m - (1-\varepsilon)\mu_P)/\varepsilon$, so $Q_\varepsilon$ has mean $m$
and finite variance. Total variation satisfies
$\lVert P - Q_\varepsilon \rVert_{\mathrm{TV}} \le \varepsilon$ and, for
product measures,
$\lVert P^n - Q_\varepsilon^n \rVert_{\mathrm{TV}} \le n\varepsilon$. So

$$P^n(m \in C) \ge Q_\varepsilon^n(m \in C) - n\varepsilon \ge 1 - \alpha - n\varepsilon$$

and $\varepsilon \to 0$ gives the first claim. Pratt's identity then gives
infinite expected length, and $P^n(\sup C \ge m) \ge 1-\alpha$ for every $m$
gives the last claim by continuity from above. $\square$

The same proof gives a stronger statement: if $C$ is bounded with
probability one under every $P$, then $\inf_P P^n(\gamma(P) \in C) = 0$ at
every $n$, since a positive infimum $c$ would force
$P^n(\sup C = \infty) \ge c$. The $t$ interval has correct pointwise
asymptotic coverage for every $P \in \mathcal P$, and it is always bounded,
so its infimum coverage is zero at every $n$: a population with a tiny mass far out has almost the same samples
as $P$ and a very different mean. Uniformly valid intervals for a mean need a
restriction that rules out such mass, such as known bounded support (where
Hoeffding's inequality gives a finite-length valid interval) or a bound on a
higher standardised moment.

## When every honest set must be unbounded

The same argument explains Fieller's problem. Observe $X \sim N(\mu_1, 1)$
and $Y \sim N(\mu_2, 1)$ independently and target $\theta = \mu_1/\mu_2$, with
$\mu_2 \ne 0$. Since $X - \theta Y \sim N(0, 1 + \theta^2)$, the quantity
$(X - \theta Y)/\sqrt{1 + \theta^2}$ is an exact pivot, and inverting it gives

$$C(X, Y) = \big\{\theta : (Y^2 - z^2)\theta^2 - 2XY\theta + (X^2 - z^2) \le 0\big\}, \qquad z = z_{\alpha/2}$$

with coverage exactly $1-\alpha$. The quadratic's discriminant is
$4z^2(X^2 + Y^2 - z^2)$, and the shape of $C$ depends on the data:

| Data | Case | Fieller set at 95% |
|---|---|---|
| $X = 3$, $Y = 2.5$ | $Y^2 > z^2$ | $[0.365,\ 5.863]$ |
| $X = 3$, $Y = 1$ | $Y^2 < z^2 < X^2 + Y^2$ | $(-\infty, -2.767] \cup [0.656, \infty)$ |
| $X = 1$, $Y = 1$ | $X^2 + Y^2 < z^2$ | all of $\mathbb{R}$ |

Unbounded answers are not a defect of Fieller's construction. They are
forced.

**Theorem (in the spirit of Gleser and Hwang).** Let $C$ have coverage at
least $1 - \alpha$ at every $(\mu_1, \mu_2)$ with $\mu_2 \ne 0$, and let
$z_\alpha$ be the upper-tail critical value. Then at every parameter with
$\mu_1 \ne 0$,

$$P_{(\mu_1,\mu_2)}(\sup C = \infty) \ge \Phi(z_\alpha - |\mu_2|) > 0$$

and $C$ has infinite expected length.

*Proof.* The data $(X, Y)$ are a unit-variance Gaussian shift in
$\mathbb{R}^2$. For such shifts the Neyman-Pearson lemma gives, for every
event $A$ and means $\nu, \nu'$,
$P_\nu(A) \ge \Phi\big(\Phi^{-1}(P_{\nu'}(A)) - \lVert \nu - \nu' \rVert\big)$,
with equality for half-planes. Fix $\nu = (\mu_1, \mu_2)$ and, for large
$|t|$, compare with $\nu' = (\mu_1, \mu_1/t)$, whose ratio is $t$. Coverage at
$\nu'$ gives $P_{\nu'}(t \in C) \ge 1 - \alpha$, so

$$P_\nu(t \in C) \ge \Phi\big(z_\alpha - |\mu_2 - \mu_1/t|\big) \to \Phi(z_\alpha - |\mu_2|) \quad (|t| \to \infty)$$

The integrand in Pratt's identity is bounded below by a positive constant
for all large $|t|$, so the expected length is infinite, and
$P_\nu(\sup C \ge t) \ge P_\nu(t \in C)$ gives the bound on unboundedness.
$\square$

At 95%, $z_{0.05} \approx 1.645$, so the probability of an unbounded set is at
least $0.74$ when $|\mu_2| = 1$ and at least $0.36$ when $|\mu_2| = 2$.
Fieller's set is unbounded exactly when $Y^2 < z_{\alpha/2}^2$, which has
probability $0.83$ and $0.48$ at those values, consistent with the bound. A
cruder argument with total variation in place of the Neyman-Pearson bound
gives the same conclusion only for $|\mu_2| < 2z_{\alpha/2}$.

The moral generalises to errors-in-variables regression, instrumental
variables with weak instruments, and any problem where the parameter becomes
unidentified on the boundary of the model: a confidence procedure that always
reports a finite interval has infimum coverage zero. For instrumental
variables this is the impossibility theorem of
[Dufour (1997)](https://doi.org/10.2307/2171740), and weak-instrument robust
intervals, which can be unbounded, are the econometric version of Fieller.

## Conditioning on an ancillary: relevant subsets

Coverage is an average over samples. Sometimes the sample in hand announces
which part of that average it came from.

The classic example is [Welch's (1939)](https://doi.org/10.1214/aoms/1177732246).
Let $X_1, X_2$ be i.i.d. $U(\theta - \tfrac12, \theta + \tfrac12)$ and
$C = [X_{(1)}, X_{(2)}]$. It covers $\theta$ exactly when one observation falls
on each side, so its coverage is $2 \cdot \tfrac12 \cdot \tfrac12 = \tfrac12$.
Condition instead on the range $R = X_{(2)} - X_{(1)}$, which is ancillary.
Given $R = r$, the midpoint $M = (X_{(1)} + X_{(2)})/2$ is uniform on
$\theta \pm (1-r)/2$, and $C$ covers exactly when $|M - \theta| \le r/2$, so

$$P_\theta(\theta \in C \mid R = r) = \min\Big(1,\ \frac{r}{1-r}\Big)$$

This is $0.111$ at $r = 0.1$, $0.429$ at $r = 0.3$, and $1$ for every
$r \ge \tfrac12$, an event of probability $P(R \ge \tfrac12) = \tfrac14$.
Averaging $\min(1, r/(1-r))$ against the density $2(1-r)$ of $R$ returns
$\tfrac12$. A reader told "50% confidence" when $r = 0.6$ has been told
something false about the data in hand: $\theta$ is certainly inside. The
conditional 50% interval given $R = r$ is $M \pm (1-r)/4$, which adapts its
length to the information the sample actually carries.

This is the same model the sufficiency chapter used as its counterexample:
$(X_{(1)}, X_{(2)})$ is minimal sufficient but not complete, and the range is
the ancillary piece. With a complete sufficient statistic, Basu's theorem
makes every ancillary independent of it, and this kind of conditioning has
nothing to act on.

Cox's two-instrument example shows the same tension without any uniform
distribution. A fair coin chooses between an instrument with
$X \sim N(\mu, 1)$ and one with $X \sim N(\mu, 10^2)$, and you know which was
used. The conditional interval reports $X \pm 1.96\sigma$ for the instrument
actually used, with expected length $1.96 + 19.6 = 21.56$. If you minimise
expected length subject only to 95% coverage over the coin toss, the optimum
uses half-widths $2.72$ and $1.68\sigma$, covering $99.4\%$ of the time with
the precise instrument and $90.6\%$ with the imprecise one, and has expected
length about $19.49$. It is about 10% shorter on average, and the "95%" it
reports is wrong for whichever instrument was used: a reader who knows the
imprecise instrument was used is owed 95%, not 90.6%. The unconditional optimum is a real optimum. It
optimises a quantity no user of a particular measurement cares about.

Buehler formalised the phenomenon. A set $B$ of samples is a **relevant
subset** for $C$ if, for some $\varepsilon > 0$,
$P_\theta(\theta \in C \mid X \in B) \ge 1 - \alpha + \varepsilon$ for all
$\theta$, or $\le 1 - \alpha - \varepsilon$ for all $\theta$. Relevant subsets
are not confined to contrived models. Buehler and Feddersen found one for
the Student $t$ interval with $n = 2$ at the 50% level, on sets of the form
$\{|\bar X|/S < c\}$, where the conditional coverage exceeds the nominal
level for every $(\mu, \sigma)$. [Brown (1967)](https://doi.org/10.1214/aoms/1177698776)
extended this to every level and every sample size. The bias runs one way
only: [Robinson (1976)](https://doi.org/10.1214/aos/1176343594) showed that
the $t$ interval has no negatively biased relevant subsets, so it is never
conditionally overconfident on a recognisable set.

A frequentist can respond by conditioning on an ancillary when one exists,
as Fisher urged, which fixes Welch's example. The general answer ties
relevant subsets to Bayes. [Pierce (1973)](https://doi.org/10.1214/aos/1176342362)
showed, for finite parameter spaces, that a confidence procedure whose stated
levels are not posterior probabilities under some prior lets Buehler's
betting adversary win, which means relevant subsets exist; for general
parameter spaces the same follows from the failure of weaker Bayes
properties. [Robinson (1979)](https://doi.org/10.1214/aos/1176344725)
systematised the definitions and their consequences. Freedom from relevant
subsets is, roughly, the property of being a posterior, which is the bridge
to [The Bayesian account](/book/17-the-bayesian-account).

## Matching priors and higher-order coverage

The core tier noted that a flat prior makes the normal credible interval a
confidence interval. The general statement concerns rates.

For a one-sided interval built from an asymptotically normal pivot, the
coverage error in a smooth continuous model is typically of order $n^{-1/2}$,
coming from the skewness term in an Edgeworth expansion. For the two-sided
interval the $n^{-1/2}$ terms from the two tails cancel by symmetry, and the
error is of order $n^{-1}$. This is why one-sided intervals deserve more
suspicion at a given $n$.

For Bayesian bounds the order depends on the prior. Welch and Peers showed
that, in a regular one-parameter model, the posterior $\alpha$-quantile has
frequentist coverage $\alpha + O(n^{-1/2})$ for a generic smooth prior, and
$\alpha + O(n^{-1})$ exactly when the prior is Jeffreys',
$\pi(\theta) \propto I(\theta)^{1/2}$. Jeffreys' prior is the unique
first-order **probability matching prior**. The argument expands the
posterior quantile and the sampling distribution of the estimator to second
order and asks which prior cancels the $n^{-1/2}$ term. The answer is a
differential equation whose solution is $I(\theta)^{1/2}$.

Discrete models spoil the rates through lattice effects, but the prior still
helps. For the binomial with $n = 20$, the equal-tailed Jeffreys interval,
built from the $\text{Beta}(x + \tfrac12, n - x + \tfrac12)$ posterior, has
coverage averaging $0.951$ over $p \in [0.01, 0.99]$ with a minimum of about
$0.893$, which puts it with Wilson among the intervals Brown, Cai, and
DasGupta recommend. With several parameters no single prior matches all
one-sided quantiles at once in general, which is one reason matching priors
remained a specialised tool rather than a reconciliation of the two schools.

## Further reading

- [Bahadur and Savage (1956)](https://doi.org/10.1214/aoms/1177728077). The
  original nonexistence theorem for nonparametric problems, of which the
  mean is one case.
- [Gleser and Hwang (1987)](https://doi.org/10.1214/aos/1176350597). The
  general form of the Fieller phenomenon, covering errors-in-variables and
  related models where the parameter is unidentified at the boundary.
- [Brown, Cai, and DasGupta (2001)](https://doi.org/10.1214/ss/1009213286).
  Binomial intervals examined through exact coverage, with the discussion
  that followed the paper.
- [Buehler (1959)](https://doi.org/10.1214/aoms/1177706070). The definition
  of relevant subsets and the validity criteria built on them.
- [Buehler and Feddersen (1963)](https://doi.org/10.1214/aoms/1177704034).
  The short paper that found a relevant subset for the Student $t$ interval
  with $n = 2$ at the 50% level.
- [Brown (1967)](https://doi.org/10.1214/aoms/1177698776). The extension of
  Buehler and Feddersen's result to every level and sample size.
