---
tier: postgrad
minutes: 18
sources:
  - "Casella & Berger §1.1, §5.1"
  - "Marden §10.1–10.3"
questions:
  - q: "State identifiability and explain why an unidentifiable model cannot be rescued by more data."
    a: "A model $\\{P_\\theta\\}$ is identifiable when $\\theta_1 \\neq \\theta_2$ implies $P_{\\theta_1} \\neq P_{\\theta_2}$. If two parameter values induce the same distribution over the data, then every sample has exactly the same law under both, so no function of the data can have different behaviour under them. More data does not help, because the data's distribution is the only channel through which $\\theta$ can be learned. Identifiability is a property of the model, not of the sample size."
  - q: "What does de Finetti's theorem say, and why does it matter for the i.i.d. assumption?"
    a: "For an infinite exchangeable sequence of binary random variables, there is a unique distribution $\\pi$ on $[0,1]$ such that the sequence is i.i.d. Bernoulli($\\theta$) conditional on $\\theta \\sim \\pi$. It matters because exchangeability, meaning the joint law is invariant to permutation, is a far weaker and more defensible assumption than independence. The theorem says that assuming exchangeability is equivalent to assuming a parametric model plus a prior, so the i.i.d. sampling model is a consequence of a symmetry rather than an extra leap."
  - q: "Distinguish the design-based and model-based views of a finite population, and say when they disagree."
    a: "In the design-based view the population values $y_1,\\dots,y_N$ are fixed constants and the only randomness is the inclusion indicators from your sampling design. In the model-based view the $y_i$ are themselves draws from a superpopulation $F$, and the sampling design is secondary. They agree for a simple random sample with a large frame. They disagree when the design is informative, meaning the probability of inclusion depends on the response, and when you want to extrapolate beyond the frame, which only the superpopulation view licenses."
  - q: "Why is a nonparametric model still a model?"
    a: "A nonparametric model restricts $\\mathcal{P}$ to a set of distributions, such as all $F$ with a finite second moment, or all $F$ with a continuous density. That restriction is an assumption and it can fail: heavy tails break finite-variance results, and atoms break continuity arguments. Nonparametric means the parameter space is infinite-dimensional, not that nothing has been assumed."
---

The undergraduate tier treated the population as a distribution $F$ and a
parameter as a functional of it. That framing carries you a long way and then
stops, because it cannot express the questions that decide whether an inference
problem is well posed at all. Can any procedure distinguish these two states of
the world? What is the object an estimator is a function of? What is the
i.i.d. assumption standing in for?

This tier replaces the working picture with the formal one, and the payoff is
that those questions become askable.

## What you already know

- A probability space is a triple $(\Omega, \mathcal{F}, P)$ with $\mathcal{F}$
  a $\sigma$-field and $P$ a countably additive measure with $P(\Omega) = 1$.
- A random variable is an $\mathcal{F}$-measurable map $X : \Omega \to \mathbb{R}$,
  and it pushes $P$ forward to a law $P \circ X^{-1}$ on $(\mathbb{R}, \mathcal{B})$.
- $\mathbb{E}[\bar X] = \mu$ and $\operatorname{Var}(\bar X) = \sigma^2/n$ for
  an i.i.d. sample with finite second moment.
- $\operatorname{MSE} = \operatorname{Var} + \operatorname{Bias}^2$.
- Two measures are equal when they agree on a generating $\pi$-system.

## The statistical model

Fix a measurable space $(\mathcal{X}, \mathcal{A})$ in which the data live. A
**statistical model** is a family of probability measures on that space:

$$\mathcal{P} = \{P_\theta : \theta \in \Theta\}$$

The data $X$ is a random element of $\mathcal{X}$ whose law is some member of
$\mathcal{P}$, and the inference problem is to say which. For an i.i.d. sample
of size $n$ from $F_\theta$ on $\mathbb{R}$, take
$\mathcal{X} = \mathbb{R}^n$ and $P_\theta = F_\theta^{\otimes n}$, the $n$-fold
product measure. The product structure *is* the independence assumption, stated
as a property of the measure rather than as a sentence about observations.

The model is **parametric** when $\Theta \subseteq \mathbb{R}^k$ for finite
$k$, and **nonparametric** when $\Theta$ is infinite-dimensional, such as all
distributions on $\mathbb{R}$ with finite second moment. **Semiparametric**
models split $\theta = (\beta, \eta)$ into a finite-dimensional parameter of
interest and an infinite-dimensional nuisance.

An **estimator** of $g(\theta)$ is a measurable map
$\hat\theta : \mathcal{X} \to \mathbb{R}^d$ that does not depend on $\theta$.
Measurability is the condition that makes $\hat\theta(X)$ a random variable
with a law under each $P_\theta$, which is the object every later claim is
about.

### Identifiability

The model is **identifiable** when the map $\theta \mapsto P_\theta$ is
injective: $\theta_1 \neq \theta_2 \implies P_{\theta_1} \neq P_{\theta_2}$.

This condition is prior to every question about estimator quality. Suppose
$P_{\theta_1} = P_{\theta_2}$ for distinct $\theta_1, \theta_2$. Then for any
estimator $\hat\theta$ and any event $A$,
$P_{\theta_1}(\hat\theta \in A) = P_{\theta_2}(\hat\theta \in A)$, because the
two measures are the same measure. No procedure can behave differently under
the two, at any sample size. Unidentifiability is a defect of the model, and no
amount of data repairs it.

The standard example is the two-component mixture
$\frac{1}{2}N(\mu_1, 1) + \frac{1}{2}N(\mu_2, 1)$, which is invariant to
swapping $\mu_1$ and $\mu_2$. The model becomes identifiable once you restrict
to $\mu_1 \le \mu_2$, which is a relabelling, not new information.

## Exchangeability, and what i.i.d. is standing in for

Independence is a strong assumption to make about people you selected from a
list. A weaker one is available, and it turns out to be nearly as strong.

A sequence $X_1, X_2, \dots$ is **exchangeable** when for every $n$ and every
permutation $\pi$ of $\{1,\dots,n\}$,

$$(X_1,\dots,X_n) \stackrel{d}{=} (X_{\pi(1)},\dots,X_{\pi(n)})$$

Exchangeability says the labels carry no information. If you cannot tell which
observation is which except by the values, your beliefs about them must be
permutation-invariant.

**De Finetti's theorem.** If $X_1, X_2, \dots$ is an infinite exchangeable
sequence of $\{0,1\}$-valued random variables, there is a unique probability
measure $\pi$ on $[0,1]$ with

$$P(X_1 = x_1,\dots,X_n = x_n) = \int_0^1 \theta^{s}(1-\theta)^{n-s}\,\pi(d\theta), \qquad s = \sum_i x_i$$

The idea of the proof is that the empirical frequency $\bar X_n$ converges
almost surely by the exchangeable martingale argument, and its limit is the
mixing variable $\theta$. Conditional on that limit, the sequence is i.i.d.
Bernoulli.

The consequence is structural. An i.i.d. model with a prior is not an extra
assumption layered on top of exchangeability; it is what exchangeability
*means* for an infinite sequence. Hewitt and Savage extend this beyond the
binary case. The finiteness matters: a finite exchangeable sequence need not admit such a
representation. If a binary exchangeable sequence of length $n$ extends to
length $N$, the total-variation distance between the law of
$(X_1,\dots,X_n)$ and some mixture of i.i.d. Bernoulli laws is $O(n/N)$; that
linear rate needs a finite alphabet, while a general state space needs a
bound of order $n^2/N$.

## Two views of a finite population

Survey sampling carries a tension the i.i.d. model hides.

In the **design-based** view, the population values $y_1,\dots,y_N$ are fixed
unknown constants. The randomness lives entirely in the inclusion indicators
$I_1,\dots,I_N$ determined by your design, and the Horvitz-Thompson estimator

$$\hat{T} = \sum_{i=1}^{N} \frac{I_i y_i}{\pi_i}, \qquad \pi_i = P(I_i = 1)$$

is unbiased for $T = \sum_i y_i$ by linearity, with no assumption whatsoever
about the $y_i$. The inference is justified by the randomisation you performed.

In the **model-based** view, the $y_i$ are themselves realisations from a
superpopulation $F$, and the target is a functional of $F$ rather than of the
particular $N$ units.

The two agree under simple random sampling from a large frame. They part
company when the design is **informative**, meaning inclusion depends on the
response even after conditioning on the covariates in your model, and when the
question is about units outside the frame. Design-based inference has nothing
to say about a population you did not enumerate; model-based inference will say
something, and its licence is the model.

## Where the conditions bite

The formal apparatus makes the failure modes precise rather than removing them.

**The model may not contain the truth.** Everything above conditions on
$P \in \mathcal{P}$. Under misspecification, the maximum likelihood estimator
converges to the $\theta^\star$ minimising the Kullback-Leibler divergence
$\operatorname{KL}(P \| P_\theta)$, which is a well-defined limit and not the
parameter you named. Standard errors computed from the model's Fisher
information are then wrong in both directions, and the sandwich estimator is
the repair. A correct calculation inside a wrong model is still wrong.

**Exchangeability is an assumption about your beliefs, not a fact.** Data with
a time index is not exchangeable, and neither is data with a spatial or network
structure. Invoking de Finetti requires the symmetry to hold, and the symmetry
is usually the thing in doubt.

**Nonparametric is not assumption-free.** Restricting $\mathcal{P}$ to
distributions with finite variance is a restriction that heavy-tailed data
violates. Restricting to continuous distributions is one that rounded
measurements violate. Every result carries the conditions defining its
$\mathcal{P}$, and the infinite-dimensional case makes those conditions easier
to leave unstated, not less necessary.

**Measurability is occasionally a real obstruction.** The supremum of an
uncountable family of measurable functions need not be measurable, which is why
empirical process theory works with outer expectations and separability
conditions rather than waving the problem away.

## Stepping up

This tier presented the model $\{P_\theta\}$ as given, and in research the
model is the thing under construction. The research tier asks what happens when
the sampling assumption is the weakest link: what inference means when the data
are a non-probability sample of unknown provenance, why enormous datasets can
be *less* informative than small careful ones once bias enters, and what
statistical framework covers a dataset scraped rather than drawn. It also
follows the sampling question into machine learning, where the training
distribution is an artefact of collection and the test distribution is
something else.
