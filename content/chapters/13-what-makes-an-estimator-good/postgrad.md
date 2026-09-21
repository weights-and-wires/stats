---
tier: postgrad
minutes: 23
sources:
  - "Casella & Berger §7.3, §10.1"
  - "Marden §11.1–11.3, ch. 20"
questions:
  - q: "Why does no estimator generally minimise risk at every value of $\\theta$ simultaneously?"
    a: "Consider the constant estimator $\\hat\\theta \\equiv c$ against squared-error loss. Its risk is $R(\\theta, c) = (c-\\theta)^2$, which is exactly zero at $\\theta = c$ and grows without bound as $\\theta$ moves away. Any data-based estimator with positive variance has strictly positive risk at $\\theta = c$, so the constant estimator beats it there, yet the constant estimator's risk explodes elsewhere while the data-based one stays bounded. Their risk functions cross, and this is typical: an estimator that is best at one $\\theta$ is rarely best at all of them, which is why comparing estimators needs a restricted class or a summary of the whole risk function rather than a single winner."
  - q: "State what it means for one estimator to dominate another, and explain why admissibility does not mean an estimator is good."
    a: "$\\hat\\theta$ dominates $\\hat\\theta'$ if $R(\\theta, \\hat\\theta) \\le R(\\theta, \\hat\\theta')$ for every $\\theta \\in \\Theta$, with strict inequality for at least one $\\theta$. An estimator is admissible if no other estimator dominates it. Admissibility only rules out the existence of a uniformly at-least-as-good, sometimes-better alternative; it says nothing about how large the risk actually is. An estimator can be admissible and still have unacceptably high risk everywhere, as long as every rival is worse somewhere else."
  - q: "What does Hodges' superefficient estimator show, and why does it not overturn the usual efficiency theory?"
    a: "Hodges' estimator shrinks the sample mean toward zero whenever it falls within a shrinking window around zero, which gives it asymptotic variance strictly below the usual efficient bound exactly at the true value $\\theta = 0$, at the cost of much worse behaviour at values of $\\theta$ near, but not equal to, zero. It shows that a pointwise limit, computed separately at each fixed $\\theta$, can be misleadingly optimistic. Standard efficiency claims are stated for estimators whose performance is controlled uniformly over compact sets of $\\theta$, a condition Hodges' estimator fails, so the theory is repaired by asking for uniform rather than pointwise convergence, not overturned."
  - q: "Explain, without invoking a specific estimator, why consistency alone gives no guarantee about performance at the sample size you actually have."
    a: "Consistency is defined by a limit as $n \\to \\infty$: the probability that $\\hat\\theta_n$ misses $\\theta$ by more than a fixed amount eventually goes to zero. Nothing in that definition bounds how slowly the probability shrinks, or how large the risk is at any one finite $n$ along the way. You can construct a consistent estimator that behaves arbitrarily badly, with arbitrarily high risk, at every sample size you could realistically collect, provided the badness is confined to an event whose probability eventually vanishes. Consistency is a statement about a destination, not about the route."
---

The undergraduate tier ranked estimators with a single loss, the squared
error, and folded bias and variance into one number, the mean squared error.
That number is not neutral: it is one choice of how to penalise an error, and
a different choice, absolute error or a loss that penalises overestimation
more than underestimation, ranks the same estimators differently. This tier
replaces "the mean squared error" with "a risk function under a chosen loss",
and the generalisation exposes a fact squared error alone hides well: risk
functions belonging to different estimators almost always cross, so "the best
estimator" is not a well-posed question until you say what you mean by best.

## What you already know

- A statistical model $\{P_\theta : \theta \in \Theta\}$ collects the
  distributions consistent with how the data could have arisen.
- $\operatorname{MSE}(\hat\theta) = \operatorname{Var}(\hat\theta) +
  \operatorname{Bias}(\hat\theta)^2$ under squared-error loss, and both terms
  are functions of $\theta$, not single numbers.
- An estimator's mean squared error need not be the same at every
  $\theta \in \Theta$.
- $\hat\theta_n$ is consistent for $\theta$ when $\hat\theta_n
  \xrightarrow{p} \theta$ as $n \to \infty$.
- Two estimators of the same quantity can be compared through the ratio of
  their mean squared errors.

## The decision-theoretic frame

A **loss function** $L(\theta, a) \ge 0$ measures the cost of reporting the
value $a$ when the truth is $\theta$. Squared-error loss $L(\theta, a) =
(a-\theta)^2$ is one choice among many; absolute-error loss $|a - \theta|$ and
asymmetric losses that penalise over- and underestimation differently are
others. Given an estimator $\hat\theta = \hat\theta(X)$, its **risk function**
is the expected loss under sampling from $P_\theta$:

$$R(\theta, \hat\theta) = \mathbb{E}_\theta\big[L(\theta, \hat\theta(X))\big]$$

Under squared-error loss, $R(\theta, \hat\theta) = \operatorname{MSE}(\hat\theta)$,
so everything the undergraduate tier computed is a special case of this
definition.

Risk functions belonging to different estimators generally cross. The constant
estimator $\hat\theta \equiv c$ has risk $(c - \theta)^2$ under squared error:
zero at $\theta = c$, unbounded elsewhere. A sensible data-based estimator has
positive variance everywhere and therefore positive risk at $\theta = c$, but
bounded risk as $\theta$ moves away. Neither dominates the other across all of
$\Theta$, and this pattern is the rule rather than the exception: an estimator
tuned to do well near one value of $\theta$ typically pays for it elsewhere.

## Restricting the class, or summarising the risk

Because a single best estimator over all of $\Theta$ rarely exists, there are
two standard escapes.

The first restricts the **class** of estimators under consideration.
Requiring unbiasedness, $\mathbb{E}_\theta[\hat\theta] = \theta$ for every
$\theta$, rules out the constant estimator and many others, and within the
unbiased class you can search for the one with uniformly smallest variance,
the uniformly minimum variance unbiased estimator. A different restriction,
equivariance, requires the estimator to respect a symmetry of the problem: for
a location parameter, $\hat\theta(x_1+c,\dots,x_n+c) = \hat\theta(x_1,\dots,x_n)+c$
for every constant $c$, which rules out estimators that ignore how the data
were measured.

The second escape summarises the **risk function itself** into one number.
Given a prior distribution $\pi$ on $\Theta$, the **Bayes risk** of $\hat\theta$
is the average risk under that prior:

$$r(\pi, \hat\theta) = \int_\Theta R(\theta, \hat\theta)\,\pi(d\theta)$$

and a **Bayes estimator** minimises $r(\pi, \hat\theta)$ over all estimators.
The alternative summary looks at the worst case rather than the average: the
**minimax risk** is $\sup_\theta R(\theta, \hat\theta)$, and a **minimax
estimator** minimises this quantity. Bayes and minimax estimators need not
agree, and the choice between them is a choice about whether you are willing
to average over $\theta$ or must guard against the worst value it could take.

## Admissibility, domination, and a limit on the sample mean

An estimator $\hat\theta$ **dominates** $\hat\theta'$ if $R(\theta, \hat\theta)
\le R(\theta, \hat\theta')$ for every $\theta$, with strict inequality
somewhere. An estimator is **admissible** if no other estimator dominates it,
and **inadmissible** otherwise. Admissibility is a weak property: it says
nothing was found that beats $\hat\theta$ everywhere, not that $\hat\theta$'s
risk is small.

The sample mean $\bar X$ is admissible for estimating a single normal mean
under squared-error loss. It is not admissible for estimating a normal mean
*vector* in three or more dimensions: James and Stein showed in 1961 that a
shrinkage estimator, pulling $\bar X$ toward a common point, has strictly
smaller risk than $\bar X$ at every value of the parameter vector once the
dimension is three or higher. The natural, unbiased, maximum-likelihood
estimator turns out to be dominated everywhere it is applied in that setting,
which is one of the results the research tier returns to.

## Minimaxity

Minimax estimators are rarely found by checking $\sup_\theta R(\theta,
\hat\theta)$ directly across candidates, because the supremum is hard to
compute for an arbitrary estimator. The standard route uses a connection to
Bayes estimators: a Bayes estimator with respect to the prior that maximises
the Bayes risk, called the **least favourable prior**, is typically minimax,
and its constant risk across $\Theta$ under that prior is itself the minimax
value. Locating the least favourable prior turns a search over estimators into
a search over priors, which is usually the more tractable problem.

## Asymptotic efficiency

As $n \to \infty$, many reasonable estimators are asymptotically normal, with
variance shrinking at rate $c(\theta)/n$ for a constant $c(\theta)$ that
depends on the model. An estimator achieving the smallest such $c(\theta)$
among a suitable class is called asymptotically efficient; the smallest
possible value comes from a bound tied to the model's Fisher information,
which the next chapter defines. Given that bound, "efficient" and "consistent"
sound like two ends of the same question, but they are not, and the next
section shows where a naive reading of efficiency breaks.

## Where the conditions bite

**Pointwise asymptotics can be misleading.** Hodges constructed an estimator
that shrinks $\bar X_n$ toward zero whenever $|\bar X_n|$ falls inside a
window that narrows as $n$ grows, and leaves it unchanged otherwise. At the
single point $\theta = 0$, this estimator's asymptotic variance drops below
the bound that governs ordinary, well-behaved estimators, appearing to beat
the efficiency theory outright. The cost appears at values of $\theta$ close
to, but not equal to, zero, where the estimator's risk is much worse than an
ordinary estimator's, and that cost does not vanish as $n$ grows. The
resolution is not to abandon efficiency theory but to state it for behaviour
that is uniform over compact sets of $\theta$, rather than computed separately
at each fixed $\theta$; a superefficient estimator like Hodges' fails the
uniform version even as it appears to satisfy the pointwise one.

**Consistency bounds a limit, not a sample size.** Because consistency is
defined as $n \to \infty$, it places no bound on how large an estimator's risk
is at the actual $n$ you have. It is possible to build a consistent estimator
whose risk at every realistic finite sample size is arbitrarily large,
provided the bad behaviour is confined to an event whose probability shrinks
to zero slowly enough not to violate the limit. A statistician who reports "my
estimator is consistent" and stops there has said nothing about whether it
works at the sample size on the table.

## Stepping up

This tier fixed $\Theta$ and the model $\{P_\theta\}$ and asked how to compare
estimators within them. The research tier asks how well *any* estimator can
do over an entire class of models at once, a question answered through
minimax rates and lower bounds proved by reducing estimation to a testing
problem. It also asks what happens when the estimator with the best statistical
risk is not one any computer can run in a reasonable time, or when the data
must be processed under a privacy constraint that rules out the unconstrained
optimum entirely. In machine learning, the same bias-variance vocabulary
reappears attached to models with far more parameters than data points, where
the classical picture of risk needed genuine revision rather than a bigger
sample size.
