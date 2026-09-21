---
tier: postgrad
minutes: 23
sources:
  - "Casella & Berger §9.1–9.3"
  - "Marden §11.2"
questions:
  - q: "State the general correspondence between a family of level-$\\alpha$ tests and a $1-\\alpha$ confidence set, and give the one line that proves it."
    a: "For each $\\theta_0 \\in \\Theta$, let $A(\\theta_0)$ be the acceptance region of a level-$\\alpha$ test of $H_0:\\theta=\\theta_0$, so $P_{\\theta_0}(X \\in A(\\theta_0)) \\ge 1-\\alpha$. Define $C(x) = \\{\\theta_0 : x \\in A(\\theta_0)\\}$. Then $P_\\theta(\\theta \\in C(X)) = P_\\theta(X \\in A(\\theta)) \\ge 1-\\alpha$ for every $\\theta$, because the event that $\\theta$ lands in $C(X)$ is, by construction, exactly the event that $X$ lands in $\\theta$'s own acceptance region. Coverage of the confidence set and the level of the test are the same probability, read in two directions."
  - q: "Why does an unbiased Wald interval for a binomial proportion fail to have monotone coverage in $n$, and why doesn't that contradict the central limit theorem?"
    a: "The central limit theorem guarantees that the Wald interval's coverage converges to the nominal level as $n \\to \\infty$, but convergence in the limit says nothing about monotonicity along the way. Coverage at a fixed $n$ is a function of the true $p$ through the discrete binomial distribution, and small changes in $n$ shift which integer counts fall inside or outside the interval, producing large, non-monotone jumps in coverage at particular combinations of $n$ and $p$. The asymptotic guarantee and the erratic finite-sample behaviour are both true; they describe different regimes."
  - q: "Contrast a Bayesian credible set with a frequentist confidence set for the same parameter, and say what would have to be true for them to coincide."
    a: "A credible set is a fixed set with a stated posterior probability of containing $\\theta$, conditional on the observed data and a chosen prior; the randomness is in $\\theta$, not in the set. A confidence set is a random set, over hypothetical repetitions of the data, with a stated long-run coverage probability for the fixed, unknown $\\theta$. They answer different questions and generally give different numerical intervals for the same data. They coincide only in special cases, such as a location family with a flat, improper prior, where the posterior for $\\theta$ given the data has exactly the same shape as the sampling distribution of the pivot, up to a location shift."
  - q: "Why is a nonparametric confidence band still subject to the phrase \"the tiers must agree\" from the content contract, even though it makes no distributional assumption about the population shape?"
    a: "Nonparametric only means the model $\\mathcal P$ is a large, infinite-dimensional set of distributions rather than a small parametric family; it is still a restricted set, typically requiring a finite second moment, a bounded density, or a smoothness condition on the functional being estimated. A confidence band built under that restriction states coverage conditional on the restriction holding, exactly like a parametric interval states coverage conditional on the parametric form holding, so the same discipline about naming the condition applies to both."
---

The undergraduate tier built every interval in this chapter from a pivot you
found by trial: standardise, recognise the resulting distribution, invert.
That method works, but it hides two questions it has no language to ask. Is
there a best interval among all the valid ones, the way there is a best
estimator among unbiased ones? And what, precisely, is a confidence
statement, once you strip away the mean and the normal distribution and ask
about an arbitrary parameter in an arbitrary model? This tier answers both by
replacing the search for a pivot with a general theorem connecting confidence
sets to hypothesis tests.

## What you already know

- A statistical model is a family $\mathcal P = \{P_\theta : \theta \in
  \Theta\}$, and an estimator is a measurable map into $\Theta$.
- A pivotal quantity is a function of the data and $\theta$ whose
  distribution under $P_\theta$ does not depend on $\theta$; inverting a
  probability statement about one produced every interval in the
  undergraduate tier.
- $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$ for a normal sample, and inverting
  this pivot gives an asymmetric interval for $\sigma^2$ because the
  chi-square distribution is not symmetric.
- Fisher information $I(\theta)$ measures the curvature of the log-likelihood
  at its maximum and bounds how tightly an efficient estimator can
  concentrate around $\theta$.
- A sufficient statistic carries everything the sample knows about $\theta$,
  so an interval built from one throws nothing away.

## Confidence sets as inverted acceptance regions

Fix a model $\{P_\theta : \theta \in \Theta\}$ on data $X$. For each
candidate value $\theta_0$, suppose you have a level-$\alpha$ test of
$H_0 : \theta = \theta_0$ against some alternative, with acceptance region
$A(\theta_0) \subseteq \mathcal X$ satisfying
$P_{\theta_0}(X \in A(\theta_0)) \ge 1 - \alpha$.

**Theorem.** The set $C(x) = \{\theta_0 : x \in A(\theta_0)\}$ satisfies
$P_\theta(\theta \in C(X)) \ge 1 - \alpha$ for every $\theta \in \Theta$; that
is, $C(X)$ is a $1-\alpha$ confidence set.

The proof is one line: $\theta \in C(X)$ holds exactly when $X \in A(\theta)$,
by the definition of $C$, so the coverage probability of $C(X)$ at the true
$\theta$ is literally the acceptance probability of $\theta$'s own test. The
converse holds too — any confidence set $C$ of this coverage defines a valid
level-$\alpha$ test family via $A(\theta_0) = \{x : \theta_0 \in C(x)\}$ — so
constructing a good confidence set and constructing a good family of tests
are the same problem. See Casella and Berger, Theorem 9.2.2, for the full
statement with both directions spelled out.

This is why every interval in the undergraduate tier can be read as a test:
the $t$ interval for $\mu$ is exactly the set of $\mu_0$ that the one-sample
$t$-test would not reject, and the chi-square interval for $\sigma^2$ is the
set of $\sigma_0^2$ that a chi-square test on $(n-1)S^2/\sigma_0^2$ would not
reject.

## Optimality: uniformly most accurate sets

Coverage alone does not rule out useless sets: $C(X) = \Theta$ always has
coverage 1. A good confidence set should also make it unlikely to cover
values other than the truth. Call $C^\star$ **uniformly most accurate** at
level $1-\alpha$ if, for every true $\theta$ and every false value
$\theta' \ne \theta$,

$$P_\theta(\theta' \in C^\star(X)) \le P_\theta(\theta' \in C(X))$$

for every other valid $1-\alpha$ set $C$.

**Theorem.** If a uniformly most powerful level-$\alpha$ test exists for
$H_0 : \theta = \theta_0$ against a one-sided alternative, for every
$\theta_0$, inverting that test family produces a uniformly most accurate
one-sided confidence bound.

The proof step is the same correspondence as before, read through the lens of
power: covering a false $\theta'$ under the true $\theta$ is, by the
inversion, the same event as accepting $H_0 : \theta = \theta'$ when $\theta$
is true, so minimising the probability of covering $\theta'$ is exactly
maximising the power of the test of $\theta'$ against $\theta$. A test that
is uniformly most powerful minimises that acceptance probability
simultaneously over every alternative, which is precisely what uniform
accuracy demands. Two-sided problems rarely admit a uniformly most powerful
test, so the two-sided version of this result falls back to uniformly most
powerful *unbiased* tests and uniformly most accurate *unbiased* sets; see
Casella and Berger §9.3 for the unbiased case in full.

## Pivots from group structure

The pivots used throughout the undergraduate tier were not found by luck. A
**location family** $\{f(x - \theta) : \theta \in \mathbb{R}\}$ is invariant
under the group of translations: if $X \sim f(x-\theta)$, then $Y = X - \theta$
has density $f(y)$ for every $\theta$, so $Y$'s distribution is free of
$\theta$ automatically. That is the entire reason $\bar X - \mu$ is a pivot
for any location family, not only the normal one. A **scale family** is
invariant under the group of positive rescalings, which is why a ratio such
as $S^2/\sigma^2$, rather than a difference, is the natural pivot for a scale
parameter. A **location-scale family** combines both groups, and the
studentised quantity $(\bar X - \mu)/S$ is a pivot because it is invariant
under the joint action of translating and rescaling the data. Marden §11.2
develops this equivariance argument in general and shows it is the structural
reason a pivot exists at all, rather than a coincidence specific to the
normal distribution.

## Exact versus asymptotic coverage

An interval has **exact** coverage $1-\alpha$ when the equality
$P_\theta(\theta \in C(X)) = 1-\alpha$ holds for every $n$ and every $\theta$
in the model, as the $t$ and chi-square intervals do for an exactly normal
population. An interval has only **asymptotic** coverage when this holds in
the limit as $n \to \infty$, as the Wald proportion interval does under the
central limit theorem.

The two are not different sizes of the same guarantee; they can behave
completely differently at finite $n$. The Wald interval's actual coverage,
plotted as a function of the true $p$ for a fixed $n$, does not rise smoothly
towards the nominal level as $n$ grows. It oscillates: for many combinations
of $n$ and $p$ the true coverage sits well below $1-\alpha$, and a small
change in $n$ can shift which integer values of the observed count fall
inside the interval enough to move the coverage sharply. This is a well
documented pathology in the literature on binomial interval estimation, and
it is a genuine warning against reading "asymptotically valid" as "valid
enough for whatever $n$ you have."

## Credible sets are not confidence sets

A **credible set** at level $1-\alpha$ is a set $C$, computed from the data
and a prior, satisfying $P(\theta \in C \mid X = x) \ge 1-\alpha$: a
probability statement about $\theta$ conditional on the data actually
observed. A confidence set makes no reference to a prior and states a
probability about the *set*, over hypothetical repetitions of the data, for
whichever $\theta$ happens to be true. The two are answers to different
questions and, for a fixed dataset, need not overlap at all.

They agree in special cases. For a normal mean with a flat, improper prior on
$\mathbb{R}$, the posterior for $\mu$ given $\bar x$ is
$N(\bar x, \sigma^2/n)$, which has exactly the shape of the sampling
distribution of $\bar X$ centred at the unknown $\mu$, so the resulting 95%
credible interval and the 95% confidence interval are numerically identical
even though they answer different questions about it. That coincidence is
fragile: change the prior, the parameterisation, or the model, and it
disappears.

## Fiducial inference and confidence distributions

Fisher proposed treating the pivotal relationship itself as defining a
distribution for $\theta$, without invoking any prior: invert the pivot's
known distribution directly into a distribution over $\theta$ given the data,
and call it the **fiducial distribution**. For a single normal mean with one
pivot, this reproduces the confidence interval's endpoints as quantiles of a
proper distribution, which looked like getting a posterior for free.

The idea mostly failed for problems with more than one parameter, because
different valid pivots for related quantities can produce fiducial
distributions that are mutually inconsistent, most famously in the
Behrens–Fisher problem of comparing two normal means with unknown, unequal
variances. Fiducial inference never became a general theory for that reason,
but it survives today, reworked, as a **confidence distribution**: a
data-dependent distribution on $\Theta$ constructed so that its quantiles
reproduce a valid confidence interval at every level simultaneously, without
claiming to be anybody's posterior. Treated this way, as a compact encoding
of an entire family of confidence intervals rather than as a probability
statement about $\theta$, the construction is on solid ground.

## Where the conditions bite

**The chi-square interval is not asymptotically robust, unlike the mean
interval.** The central limit theorem protects $\bar X$'s interval from
non-normality as $n$ grows, because the CLT applies to $\bar X$ regardless of
the population's shape past finite variance. It does not protect $S^2$'s
interval: the asymptotic variance of $S^2$ is $(\mu_4 - \sigma^4)/n$, which
depends on the population's fourth moment and equals $2\sigma^4/n$ only when
the excess kurtosis is zero, as it is for the normal. A heavy-tailed
population makes the chi-square-based interval for $\sigma^2$ wrong at every
sample size, not merely slow to converge.

**A uniformly most accurate set requires a uniformly most powerful test to
invert, and most problems do not have one.** Two-sided hypotheses and
multi-dimensional parameters routinely lack a UMP test, and the optimality
theory then either restricts to unbiased or equivariant procedures or gives
up a clean optimality statement altogether.

**Equivariance requires the group structure to actually be present.** A
location-scale pivot exists because the model is invariant under the
corresponding group. A parameter that is not a location or scale parameter
in the model, such as a correlation coefficient or a tail index, generally
has no exact pivot, and the interval falls back to an asymptotic one whose
finite-sample coverage is not guaranteed by any invariance argument.

## Stepping up

The apparatus here still assumes the model is fixed in advance and the sample
size is fixed before you look at the data. The research tier follows both
assumptions to their breaking point. Confidence sequences give up the fixed
sample size and stay valid at every stopping time, under continuous
monitoring, which the theorem in this tier does not cover at all. Conformal
prediction gives up the parametric model entirely and produces a valid
interval, for a new observation rather than a parameter, using only an
exchangeability assumption. Post-selection inference gives up the assumption
that $\theta$ was named before the data were seen, which is exactly the
assumption every coverage statement above relied on, and asks what survives
once the target itself is chosen by looking at the data.
