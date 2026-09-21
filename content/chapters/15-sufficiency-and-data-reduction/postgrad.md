---
tier: postgrad
minutes: 25
sources:
  - "Casella & Berger §6.2, §7.3"
  - "Marden §13.3–13.5, §19.3–19.5"
questions:
  - q: "State the factorisation theorem in the dominated discrete case and sketch why it holds in both directions."
    a: "If $\\mathcal P = \\{P_\\theta\\}$ has mass functions $f_\\theta$, then $T$ is sufficient for $\\theta$ if and only if $f_\\theta(x) = g_\\theta(T(x))h(x)$ for all $\\theta$, with $h \\ge 0$ not depending on $\\theta$. If the factorisation holds, $P_\\theta(X=x\\mid T=t) = f_\\theta(x)/P_\\theta(T=t) = h(x)/\\sum_{y:T(y)=t} h(y)$ for any $x$ with $T(x)=t$, which does not involve $\\theta$, so $T$ is sufficient. Conversely, if $T$ is sufficient, write $f_\\theta(x) = P_\\theta(X=x \\mid T=T(x))\\,P_\\theta(T=T(x))$; the first factor is $\\theta$-free by sufficiency and depends on $x$ only, and the second depends on $x$ only through $T(x)$, giving the factorisation."
  - q: "State Basu's theorem and use it to show $\\bar X$ and $S^2$ are independent for a normal sample, without computing a joint density."
    a: "Basu's theorem says that if $T$ is complete and sufficient for $\\theta$, and $S$ is ancillary for $\\theta$ (its distribution does not depend on $\\theta$), then $T$ and $S$ are independent. Fix an arbitrary value of $\\sigma^2$ and treat it as known: within that one-parameter family, $\\bar X$ is complete and sufficient for $\\mu$, and $S^2$ is ancillary for $\\mu$, since its distribution depends on $\\sigma^2$ but not on $\\mu$. Basu's theorem gives $\\bar X \\perp S^2$ for that $\\sigma^2$. Because $\\sigma^2$ was arbitrary, the independence holds for every $\\sigma^2$, and hence throughout the full two-parameter normal family."
  - q: "State the Cramér-Rao regularity conditions and explain why the uniform$(0,\\theta)$ model violates them."
    a: "The bound needs the support of $f_\\theta$ to not depend on $\\theta$, so that differentiating $\\int f_\\theta = 1$ under the integral sign is legitimate, along with enough smoothness in $\\theta$ to justify that interchange for any unbiased estimator's expectation too. For uniform$(0,\\theta)$, the support $[0,\\theta]$ depends on $\\theta$, so the interchange is illegal, and the telltale symptom shows up directly: the score $\\partial/\\partial\\theta \\log f_\\theta(x) = -1/\\theta$ has expectation $-1/\\theta$, not zero, which regularity requires. No valid Cramér-Rao bound exists for this model, and the actual minimum-variance unbiased estimator, $\\frac{n+1}{n}\\max_i X_i$, has variance $\\theta^2/(n(n+2))$, which shrinks like $1/n^2$ rather than the usual $1/n$."
  - q: "Why does Lehmann-Scheffé need completeness and not sufficiency alone?"
    a: "Sufficiency alone only guarantees, via Rao-Blackwell, that conditioning any unbiased estimator on $T$ cannot increase its variance; it does not guarantee that two different unbiased functions of $T$ agree. Completeness is exactly the condition that rules that out: if $\\mathbb{E}_\\theta[g(T)] = 0$ for every $\\theta$ forces $g(T) = 0$ almost surely, then any two unbiased functions of $T$ for the same $\\tau(\\theta)$ must coincide almost surely, since their difference is an unbiased estimator of zero. That uniqueness is what turns 'this function of $T$ is at least as good as $W$' into 'this function of $T$ is the only unbiased function of $T$, and therefore the best unbiased estimator there is.'"
---

The undergraduate tier established sufficiency through a conditional
distribution that "does not depend on $\theta$," verified it example by
example with the factorisation theorem, and used Rao-Blackwell to turn any
unbiased estimator into one that is no worse. It stopped short of proving the
factorisation theorem, of saying in general which sufficient statistic is
smallest, and of showing that a Rao-Blackwellized estimator is not merely
better but the best unbiased estimator available. This tier closes each gap
and adds two results that bound the enterprise from outside: Cramér-Rao,
which says how good any unbiased estimator could ever be, and the likelihood
principle, which asks what "the evidence in the data" should mean.

## What you already know

- A statistic $T$ is sufficient for $\theta$ when the conditional
  distribution of the sample given $T$ does not depend on $\theta$, verified
  in practice by the factorisation theorem $f(x;\theta) = g(T(x),\theta)h(x)$.
- Rao-Blackwell: for $T$ sufficient and $W$ unbiased for $\tau(\theta)$,
  $\varphi(T) = \mathbb{E}[W\mid T]$ is unbiased with
  $\operatorname{Var}(\varphi(T)) \le \operatorname{Var}(W)$, from the law of
  total variance $\operatorname{Var}(W) = \mathbb{E}[\operatorname{Var}(W\mid
  T)] + \operatorname{Var}(\varphi(T))$.
- A probability space is a triple $(\Omega,\mathcal F,P)$, and a family
  $\{P_\theta\}$ is dominated by a $\sigma$-finite measure $\mu$ when every
  $P_\theta$ is absolutely continuous with respect to $\mu$, giving each a
  density $f_\theta = dP_\theta/d\mu$ by the Radon-Nikodym theorem.
- $\operatorname{MSE}(\hat\theta) = \operatorname{Var}(\hat\theta) +
  \operatorname{Bias}(\hat\theta)^2$.
- The likelihood function $L(\theta\mid x) \propto f_\theta(x)$, viewed as a
  function of $\theta$ for the observed $x$.

## Sufficiency as a $\sigma$-field statement

Fix a statistical model $\mathcal P = \{P_\theta : \theta \in \Theta\}$ on a
measurable space $(\mathcal X,\mathcal A)$, and let $\mathcal T \subseteq
\mathcal A$ be the $\sigma$-field generated by a statistic $T$. The pair
$(T,\mathcal T)$ is **sufficient** for $\theta$ if, for every $A \in
\mathcal A$, there is a version of the conditional probability
$P_\theta(A \mid \mathcal T)$ that is the same function of the outcome for
every $\theta$.

This is the undergraduate definition, restated so it no longer needs a
density to make sense. Conditional probability given a $\sigma$-field is
defined by the general theory of conditional expectation for any probability
measure, so the statement is meaningful even when $\mathcal P$ has no
dominating measure at all.

## The factorisation theorem, proved in the dominated case

**Theorem (Fisher-Neyman).** Suppose $\mathcal P$ is dominated by a
$\sigma$-finite measure $\mu$, with densities $f_\theta = dP_\theta/d\mu$.
Then $T$ is sufficient for $\theta$ if and only if there exist $g_\theta \ge
0$ and $h \ge 0$, with $h$ not depending on $\theta$, such that
$f_\theta(x) = g_\theta(T(x))\,h(x)$ for $\mu$-almost every $x$ and every
$\theta$.

The discrete case carries the whole argument. If the factorisation holds,
then for any $x$ with $T(x) = t$,

$$P_\theta(X=x \mid T=t) = \frac{f_\theta(x)}{\sum_{y:\,T(y)=t} f_\theta(y)} = \frac{g_\theta(t)h(x)}{g_\theta(t)\sum_{y:\,T(y)=t} h(y)} = \frac{h(x)}{\sum_{y:\,T(y)=t} h(y)}$$

and $g_\theta(t)$ cancels, leaving an expression free of $\theta$: $T$ is
sufficient. Conversely, if $T$ is sufficient, the identity $f_\theta(x) =
P_\theta(X=x\mid T=T(x))\,P_\theta(T=T(x))$ gives the factorisation directly,
with $h(x) = P_\theta(X=x\mid T=T(x))$, which does not depend on $\theta$ by
assumption, and $g_\theta(T(x)) = P_\theta(T=T(x))$. The general dominated
case, where $\mathcal X$ may be continuous, replaces sums with a
Radon-Nikodym argument (the Halmos-Savage extension) but the mechanism, that
$\theta$ enters only through $T$ and cancels from the conditional law, is
identical.

## Minimal sufficiency by a likelihood-ratio criterion

**Theorem.** Suppose $f_\theta(x)/f_\theta(y)$ is constant in $\theta$
exactly when $T(x) = T(y)$. Then $T$ is minimal sufficient.

The "only if" direction gives minimality directly: if $S$ is any sufficient
statistic, the factorisation theorem gives $f_\theta(x) =
g_\theta(S(x))h(x)$, so $S(x) = S(y)$ forces the likelihood ratio
$f_\theta(x)/f_\theta(y) = g_\theta(S(x))h(x) \big/ g_\theta(S(y))h(y)$ to be
constant in $\theta$ whenever $h(y) \neq 0$, which by hypothesis forces
$T(x) = T(y)$. So $T$ is a function of $S$: every sufficient statistic can be
reduced to $T$.

This settles the loose end from the undergraduate tier. For the normal model
with $\mu$ and $\sigma^2$ both unknown, the ratio $f_\theta(x)/f_\theta(y)$
is constant in $(\mu,\sigma^2)$ exactly when $(\sum x_i, \sum x_i^2) = (\sum
y_i, \sum y_i^2)$, so $(\bar X, S^2)$ is minimal sufficient, and no
one-dimensional summary can be. For uniform$(0,\theta)$, the ratio of the two
indicator-weighted densities is constant in $\theta$ exactly when
$\max_i x_i = \max_i y_i$, confirming $\max_i X_i$ as minimal.

## Completeness and the Lehmann-Scheffé theorem

A statistic $T$ is **complete** for $\mathcal P$ if, for every measurable
$g$, $\mathbb{E}_\theta[g(T)] = 0$ for all $\theta$ implies
$P_\theta(g(T) = 0) = 1$ for all $\theta$. No non-trivial function of $T$ is
an unbiased estimator of zero.

**Theorem (Lehmann-Scheffé).** If $T$ is complete and sufficient for
$\theta$, and $\varphi(T)$ is unbiased for $\tau(\theta)$, then $\varphi(T)$
is the unique minimum-variance unbiased estimator of $\tau(\theta)$.

The proof needs one new step beyond Rao-Blackwell: uniqueness. If $\psi(T)$
is another unbiased function of $T$ for $\tau(\theta)$, then
$\mathbb{E}_\theta[\varphi(T) - \psi(T)] = 0$ for every $\theta$, so
completeness forces $\varphi(T) = \psi(T)$ almost surely. Combine this with
Rao-Blackwell: any unbiased estimator $W$ improves, weakly, to
$\mathbb{E}[W\mid T]$, an unbiased function of $T$ that must therefore equal
$\varphi(T)$ almost surely. Every unbiased estimator's variance is bounded
below by $\operatorname{Var}(\varphi(T))$, making $\varphi(T)$ the best
unbiased estimator, not merely a better one.

Full-rank exponential families have complete sufficient statistics, which is
why $\bar X$ is the unique minimum-variance unbiased estimator for a
binomial, Poisson, or known-variance normal mean. The uniform$(0,\theta)$
model is not an exponential family, but $\max_i X_i$ is complete there too,
which is how $\frac{n+1}{n}\max_i X_i$ earns the title of minimum-variance
unbiased estimator for $\theta$ despite the model's irregular support.

## Basu's theorem

A statistic $S$ is **ancillary** for $\theta$ if its distribution does not
depend on $\theta$. Ancillary statistics look uninformative in isolation, and
Basu's theorem says something sharper about their relationship to a complete
sufficient statistic.

**Theorem (Basu).** If $T$ is complete and sufficient for $\theta$, and $S$
is ancillary for $\theta$, then $T$ and $S$ are independent.

The standard application needs no integration. In the normal model, fix an
arbitrary $\sigma^2$ and regard it as known: within that one-parameter
family, $\bar X$ is complete and sufficient for $\mu$, and $S^2$ is
ancillary for $\mu$, since its distribution depends on $\sigma^2$ but not
$\mu$. Basu's theorem gives $\bar X \perp S^2$ for that $\sigma^2$, and since
$\sigma^2$ was arbitrary, the independence holds throughout the full
two-parameter family, even though $\bar X$ alone is not sufficient once
$\sigma^2$ is also unknown. The usual derivation of the $t$-distribution
leans on exactly this independence, without computing a joint density.

## The Cramér-Rao lower bound

Under regularity conditions, unbiased estimators face a limit no amount of
cleverness escapes.

**Regularity conditions.** The support of $f_\theta$ does not depend on
$\theta$; $f_\theta$ is differentiable in $\theta$ for almost every $x$; and
differentiation with respect to $\theta$ can be passed inside
$\int f_\theta\,d\mu = 1$ and inside $\int W f_\theta\,d\mu = \mathbb{E}_\theta
[W]$.

Write the score for the full sample as $U = \sum_i
\partial/\partial\theta \log f_\theta(X_i)$. Regularity gives
$\mathbb{E}_\theta[U] = 0$ and $\operatorname{Var}_\theta(U) = nI(\theta) =:
I_n(\theta)$, where $I(\theta)$ is the Fisher information of a single
observation.

For $W$ unbiased for $\tau(\theta)$, differentiating $\mathbb{E}_\theta[W] =
\tau(\theta)$ under the integral gives $\operatorname{Cov}_\theta(W,U) =
\tau'(\theta)$. The Cauchy-Schwarz inequality,
$\operatorname{Cov}(W,U)^2 \le \operatorname{Var}(W)\operatorname{Var}(U)$,
is the one step that carries the whole proof:

$$\operatorname{Var}_\theta(W) \ge \frac{[\tau'(\theta)]^2}{I_n(\theta)}$$

Equality holds when $W - \tau(\theta)$ is proportional to $U$, exactly the
situation a full-rank exponential family's natural sufficient statistic sits
in: an estimator meets the bound precisely when it already is the sufficient
statistic, suitably rescaled.

## The likelihood principle

The **likelihood principle** states that all the evidence about $\theta$
contained in data $x$ lives in the likelihood function $L(\theta\mid x)$, so
two datasets, however produced, that give proportional likelihood functions
in $\theta$ should support identical conclusions about $\theta$. Sufficiency
already gestures at this: the factorisation theorem shows $L(\theta\mid x)
\propto g_\theta(T(x))$, so a sufficient statistic's likelihood is
proportional to the full sample's. The likelihood principle goes further,
treating the entire realised likelihood as the exhaustive summary, not only
a sufficient statistic derived from it.

The tension with frequentist procedures shows up in the classic stopping-rule
example. One experimenter tosses a coin a fixed $n$ times and records $x$
heads; another tosses until the $x$th head appears and records how many
tosses $n$ it took. If both happen to produce the same pair $(n,x)$, the two
likelihoods are proportional in $p$, so the likelihood principle says
inference about $p$ should not depend on which experiment ran. A frequentist
$p$-value depends on it anyway: it is computed from the probability of
results "at least as extreme" as $(n,x)$, and that reference set differs
between fixed-$n$ and fixed-$x$ sampling, so the two designs can disagree on
significance from identical data. Bayesian inference, using only the
likelihood up to proportionality, respects the principle automatically;
standard frequentist testing does not.

## Where the conditions bite

**Support-dependent models break Cramér-Rao outright.** For uniform$(0,
\theta)$, the score has mean $-1/\theta$, not zero, the direct symptom of a
support depending on $\theta$. No valid bound follows, and the actual
minimum-variance unbiased estimator, $\frac{n+1}{n}\max_i X_i$, has variance
$\theta^2/(n(n+2))$: it shrinks like $1/n^2$, faster than the $1/n$ rate
regular models are stuck with, because the irregularity that breaks the
bound also removes the barrier it would otherwise impose.

**Completeness is doing real work in Basu's theorem, not sufficiency alone.**
A merely sufficient statistic that is not complete need not be independent of
every ancillary statistic; standard texts give explicit examples of a
dependent pair, which is why the theorem names completeness specifically.

**Lehmann-Scheffé presumes an unbiased estimator exists to begin with.** Some
functionals $\tau(\theta)$ admit no unbiased estimator at all, such as $1/p$
for a binomial $p$, and completeness plus sufficiency cannot manufacture one
where none exists.

**Completeness needs full rank.** An exponential family's natural sufficient
statistic is complete only when the natural parameter space contains an open
set; a curved exponential family, where the parameter is constrained to a
lower-dimensional curve inside that space, can fail completeness even though
the same statistic remains sufficient.

## Stepping up

This tier treated the model $\{P_\theta\}$ and its likelihood as given, and
built sufficiency, completeness, and the Cramér-Rao bound on top of that
likelihood. The research tier asks what any of this means once there is no
likelihood to factorise: what "sufficient" should mean for a representation
learned by gradient descent rather than derived from a declared family, what
an approximate or lossy sufficiency looks like without an exact
factorisation theorem, and how the information-bottleneck idea of
compressing data down to what a task needs connects, and fails to connect
cleanly, to how modern models compress a context into a fixed-size summary.
