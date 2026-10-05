---
tier: postgrad
minutes: 21
sources:
  - "Casella & Berger §1.4–1.6"
  - "Marden §1.3–1.6"
questions:
  - q: "State the Lebesgue decomposition of a probability measure on the real line, and say what distinguishes the singular continuous part from the other two."
    a: "Any probability measure $P_X$ on $(\\mathbb{R}, \\mathcal{B})$ decomposes uniquely as $P_X = a P_{\\text{disc}} + b P_{\\text{ac}} + c P_{\\text{sc}}$ with $a + b + c = 1$, where $P_{\\text{disc}}$ is concentrated on a countable set, $P_{\\text{ac}}$ has an ordinary density with respect to Lebesgue measure, and $P_{\\text{sc}}$ assigns zero probability to every single point yet is concentrated on a Lebesgue-null set. The singular continuous part is distinguished by having no atoms, like the absolutely continuous part, but also no density, because it lives entirely on a set the Lebesgue measure cannot see."
  - q: "Why does the Cantor distribution show that the singular continuous part is not a technicality?"
    a: "The Cantor distribution is the law of a number built from an infinite sequence of fair coin flips, each flip choosing digit 0 or 2 in a base-3 expansion. Its cdf, the Cantor function, is continuous and rises from 0 to 1, so the distribution has no atoms, but the function's derivative is 0 almost everywhere, because it is constant on every interval removed while constructing the Cantor set. A distribution with a continuous cdf and an almost-everywhere-zero derivative cannot have a Lebesgue density, since integrating that derivative would give the zero function, not the cdf. It is a genuine, constructible random variable, not a pathological edge case invented for a counterexample."
  - q: "What does it mean for a density to be a Radon-Nikodym derivative, and why does this unify the discrete and continuous cases?"
    a: "When $P_X$ is absolutely continuous with respect to a dominating measure $\\mu$, meaning $\\mu(A) = 0$ implies $P_X(A) = 0$, the Radon-Nikodym theorem guarantees a function $f = dP_X/d\\mu$ with $P_X(A) = \\int_A f \\, d\\mu$ for every measurable $A$. Taking $\\mu$ to be Lebesgue measure recovers the ordinary density; taking $\\mu$ to be counting measure on a countable set recovers the probability mass function, since integrating against counting measure is summation. Both are the same construction with a different reference measure, which is why a unified theory can state one theorem instead of two."
  - q: "Explain what problem the Skorokhod representation solves, and sketch how the construction uses the probability integral transform."
    a: "Convergence in distribution, $X_n \\xrightarrow{d} X$, says nothing about $X_n$ and $X$ living on the same probability space, so almost-sure arguments, such as applying a continuous function pathwise, do not directly apply. The Skorokhod representation theorem builds random variables $Y_n \\stackrel{d}{=} X_n$ and $Y \\stackrel{d}{=} X$ on one common probability space with $Y_n \\to Y$ almost surely. On the real line the construction is explicit: draw one $U \\sim \\text{Uniform}(0,1)$ and set $Y_n = F_n^{-1}(U)$, $Y = F^{-1}(U)$, using generalised inverse cdfs, which is the probability integral transform run in reverse to couple every $X_n$ and $X$ through the same source of randomness."
---

The undergraduate tier treated a probability mass function and a density as
two parallel recipes, patched together with a guessed formula whenever a
distribution mixed both. That patch works for the rainfall example, but it
gives no reason to believe discrete and continuous are the only two
ingredients, and no account of what a density is when there is no reference
measure to differentiate against. This tier replaces the guess with the
object both recipes are secretly instances of.

## What you already know

- A random variable is a function on the outcomes of an experiment, and its
  cumulative distribution function $F(x) = P(X \le x)$ is non-decreasing,
  right-continuous, with limits 0 and 1.
- A discrete random variable has $\sum_x p(x) = 1$; a continuous one has
  $\int f = 1$ and $P(X = x) = 0$ for every $x$.
- The cdf method computes the distribution of $g(X)$ from the distribution of
  $X$, and reduces to a change-of-variables formula when $g$ is monotonic.
- A mixed distribution combines a jump with continuous growth in one cdf.

## The random variable as a measurable map

Fix a probability space $(\Omega, \mathcal{F}, P)$. A **random variable** is a
function $X : \Omega \to \mathbb{R}$ that is $\mathcal{F}$-measurable:
$X^{-1}(B) \in \mathcal{F}$ for every Borel set $B$. Measurability is what
guarantees $P(X \in B)$ is a well-defined number for every $B$ you would want
to ask about.

$X$ induces a **law**, the pushforward measure $P_X = P \circ X^{-1}$ on
$(\mathbb{R}, \mathcal{B})$, defined by $P_X(B) = P(X^{-1}(B))$. Once $P_X$ is
in hand, $\Omega$ drops out of every subsequent calculation: every statement
about $X$'s distribution is a statement about the measure $P_X$, and
$(\Omega, \mathcal{F}, P)$ is scaffolding you no longer need.

The cumulative distribution function is $F(x) = P_X((-\infty, x])$, the
measure evaluated on one particular family of sets. Because the sets
$(-\infty, x]$ form a $\pi$-system generating $\mathcal{B}$, two measures that
agree on every $(-\infty, x]$ agree everywhere: $F$ determines $P_X$
completely. This is why the whole subject can be organised around a function
of one real variable rather than a measure on an abstract $\sigma$-field.

## Densities as Radon-Nikodym derivatives

Fix a **dominating measure** $\mu$ on $(\mathbb{R}, \mathcal{B})$: a measure
with the property that $P_X \ll \mu$, meaning $\mu(A) = 0$ implies
$P_X(A) = 0$ for every measurable $A$. The Radon-Nikodym theorem then
guarantees a measurable function $f = dP_X/d\mu$, unique up to a set of
$\mu$-measure zero, with

$$P_X(A) = \int_A f \, d\mu \qquad \text{for every measurable } A$$

Choosing $\mu$ to be **Lebesgue measure** recovers the ordinary density from
the undergraduate tier. Choosing $\mu$ to be **counting measure** on a
countable set recovers the probability mass function, since integrating
against counting measure is exactly summation:
$\int_A f \, d\mu = \sum_{x \in A} f(x)$. A probability mass function and a
density are the same object, a Radon-Nikodym derivative, differing only in
which measure they are taken against.

## The Lebesgue decomposition

Every probability measure $P_X$ on $(\mathbb{R}, \mathcal{B})$ decomposes
uniquely as

$$P_X = a\,P_{\text{disc}} + b\,P_{\text{ac}} + c\,P_{\text{sc}}, \qquad a + b + c = 1$$

$P_{\text{disc}}$ is purely atomic, concentrated on a countable set, and
recovered by the probability mass function above. $P_{\text{ac}}$ is
absolutely continuous with respect to Lebesgue measure and has an ordinary
density. $P_{\text{sc}}$ is **singular continuous**: it has no atoms, so no
single point carries positive probability, yet it is concentrated on a set of
Lebesgue measure zero, so it has no density either.

The standard example of the third part is the **Cantor distribution**: the
law of $\sum_{i=1}^{\infty} D_i 3^{-i}$, where each $D_i$ is 0 or 2 with equal
probability, independently. Its cdf is the Cantor function, continuous and
rising from 0 to 1, yet constant on every interval removed in constructing
the Cantor set, so its derivative is 0 almost everywhere. A function that
integrates its own almost-everywhere-zero derivative back to itself would
have to be constant, but the Cantor function is not, so no density exists for
it. The "discrete plus continuous" picture from the undergraduate tier is not
an approximation missing a small correction; it is missing an entire third
category that a random variable can realise.

## Distributions with no density at all

The Cantor distribution has no density with respect to Lebesgue measure, full
stop, not merely a density that is hard to write down. The undergraduate
tier's trick of differentiating $F$ to recover $f$ fails silently here:
$F'(x) = 0$ almost everywhere, and treating that zero function as "the
density" would say $P_X$ is the zero measure, which contradicts $F$ rising
from 0 to 1.

More generally, absolute continuity with respect to a fixed reference measure
is an assumption, not a guarantee. On spaces without a canonical analogue of
Lebesgue measure, such as function spaces or manifolds, the question of what
measure, if any, should dominate a distribution of interest stops having an
obvious answer, and the research tier returns to exactly this point.

## Skorokhod representation

Convergence in distribution, $X_n \xrightarrow{d} X$, is a statement about
laws: $P_{X_n}(B) \to P_X(B)$ for suitable $B$. It carries no information
about whether $X_n$ and $X$ live on the same probability space, so an
almost-sure argument, such as applying a continuous function pathwise and
concluding $g(X_n) \to g(X)$ almost surely, has no target to apply to.

The **Skorokhod representation theorem** repairs this: if $X_n \xrightarrow{d}
X$, there exist random variables $Y_n \stackrel{d}{=} X_n$ and $Y
\stackrel{d}{=} X$, built on one common probability space, with $Y_n \to Y$
almost surely. On the real line, the construction is the probability integral
transform run backwards: draw a single $U \sim \text{Uniform}(0, 1)$ and set
$Y_n = F_n^{-1}(U)$, $Y = F^{-1}(U)$, using the generalised inverse
$F^{-1}(u) = \inf\{x : F(x) \ge u\}$ to handle jumps and flat spots. Because
$F_n \to F$ at continuity points, $F_n^{-1}(U) \to F^{-1}(U)$ almost surely
for this shared $U$, coupling every $X_n$ and $X$ through one source of
randomness.

## Where the conditions bite

**Absolute continuity is an assumption you can silently violate.** Blindly
computing $F'(x)$ and calling it "the density" only works when $P_X \ll
\text{Lebesgue}$. A model with a singular continuous component, which arises
in some fractal and multifractal models of financial returns, loses that
component entirely under this shortcut, with no error message to warn you.

**The generating $\pi$-system has to actually generate the $\sigma$-field.**
The uniqueness argument for $F$ determining $P_X$ relies on
$\{(-\infty, x] : x \in \mathbb{R}\}$ being a $\pi$-system that generates
$\mathcal{B}$. Checking two distributions against an insufficient collection
of sets can understate how much they actually agree, or miss a genuine
difference concentrated on sets outside that collection.

**Skorokhod's theorem needs separability.** The construction above is
explicit on $\mathbb{R}$. The general theorem is usually stated for a Polish
space, one that is separable and completely metrisable, but separability is
what the proof uses, and any separable metric space suffices. On spaces
without that structure, weak convergence need not admit an almost-sure
coupling at all.

## Stepping up

This tier fixed the sample space at $\mathbb{R}$, with Lebesgue measure and
counting measure standing ready as the two dominating measures anyone needs.
The research tier drops that convenience. Distributions on manifolds,
function spaces, and discrete combinatorial structures often have no
canonical dominating measure to differentiate against, which makes
constructing a workable density, or even deciding what "workable" should
mean, a live problem rather than a solved one. The same shift shows up
directly in generative machine learning, where the change-of-variables
formula from the undergraduate tier and the reparameterisation trick built on
the probability integral transform are the tools researchers reach for first,
and where sampling a discrete random variable inside a model you want to
train by gradient descent runs into exactly the differentiability question
this tier's cdf-recovery formula depends on.
