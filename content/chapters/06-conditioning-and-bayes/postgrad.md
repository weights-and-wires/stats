---
tier: postgrad
minutes: 21
sources:
  - "Casella & Berger §1.3, §4.4"
  - "Marden ch. 6"
questions:
  - q: "Define $\\mathbb{E}[X \\mid \\mathcal{G}]$ and explain in what sense it is unique."
    a: "It is the $\\mathcal{G}$-measurable random variable $Y$ satisfying $\\int_G Y \\, dP = \\int_G X \\, dP$ for every $G \\in \\mathcal{G}$, guaranteed to exist by the Radon-Nikodym theorem applied to the signed measure $\\nu(G) = \\int_G X \\, dP$ against $P$ restricted to $\\mathcal{G}$. It is unique only almost surely: if $Y_1$ and $Y_2$ both satisfy the defining identity, they agree outside a $P$-null set, but nothing in the definition pins down their values on that set. Any statement about $\\mathbb{E}[X \\mid \\mathcal{G}]$ is really a statement about an equivalence class of random variables, not a single function."
  - q: "State the law of total variance and give the one step that makes the proof work."
    a: "For $Y$ with finite variance, $\\operatorname{Var}(Y) = \\mathbb{E}[\\operatorname{Var}(Y \\mid X)] + \\operatorname{Var}(\\mathbb{E}[Y \\mid X])$. The step that carries the proof is applying the tower property twice to $\\mathbb{E}[Y^2] = \\mathbb{E}\\big[\\mathbb{E}[Y^2 \\mid X]\\big]$ and writing $\\operatorname{Var}(Y \\mid X) = \\mathbb{E}[Y^2 \\mid X] - \\big(\\mathbb{E}[Y \\mid X]\\big)^2$, then subtracting $\\big(\\mathbb{E}[Y]\\big)^2$ from both sides and regrouping the resulting expectation of a square and square of an expectation into the two variance terms."
  - q: "Why does the ratio formula $P(A \\mid B) = P(A \\cap B)/P(B)$ fail to answer \"what is the distribution of $Y$ given $X = x$\" when $X$ is continuous, and what replaces it?"
    a: "A continuous random variable takes any specific value $x$ with probability zero, so $P(X = x) = 0$ and the ratio's denominator vanishes; the formula is not merely inconvenient here, it is undefined. What replaces it is a regular conditional distribution: a function $x \\mapsto P(A \\mid X = x)$ built so that averaging it against the distribution of $X$ recovers $P(A)$, constructed as a version of $\\mathbb{E}[\\mathbf{1}_A \\mid X]$ rather than as a ratio, and guaranteed to exist on the standard Borel spaces used throughout statistics."
  - q: "State the qualitative lesson of the Borel-Kolmogorov paradox and say what it implies about writing $P(Y \\mid X = x)$."
    a: "Conditioning on a set of probability zero, such as a great circle on a sphere, gives an answer that depends on which random variable's level sets you took a limit of, not on the geometric set alone; two coordinate systems that describe the same great circle can produce different limiting conditional distributions along it. The implication is that the notation $P(Y \\mid X = x)$ is only meaningful once you have fixed the random variable $X$ generating the conditioning $\\sigma$-algebra, and swapping in a different random variable with the same level set at $x$ can silently change the answer."
---

The undergraduate tier showed that fixing $B$ turns $P(\cdot \mid B)$ into a
full probability measure, and it built the law of total probability and
Bayes' rule on top of the ratio $P(A \mid B) = P(A \cap B)/P(B)$. That ratio
needs $P(B) > 0$, and the moment you ask "what is the distribution of $Y$
given $X = x$" for a continuous $X$, the ratio's denominator is zero. This
tier replaces the ratio with a construction that survives that case, and the
replacement turns out to answer a question the ratio could never have posed:
what conditioning on a single point even means.

## What you already know

- A probability space is a triple $(\Omega, \mathcal{F}, P)$, and a random
  variable is a map $X : \Omega \to \mathbb{R}$ measurable with respect to
  $\mathcal{F}$.
- Expectation is an integral, $\mathbb{E}[X] = \int_\Omega X \, dP$, defined
  for $X$ with $\mathbb{E}[|X|] < \infty$.
- The Radon-Nikodym theorem: if $\nu$ and $\mu$ are measures on the same
  space with $\nu \ll \mu$, meaning $\mu(A) = 0 \implies \nu(A) = 0$, there is
  a $\mu$-integrable function $f = d\nu/d\mu$ with $\nu(A) = \int_A f \, d\mu$
  for every measurable $A$, unique up to a $\mu$-null set.
- The ratio definition $P(A \mid B) = P(A \cap B)/P(B)$ for $P(B) > 0$, and
  the law of total probability and Bayes' theorem built from it.
- A $\sigma$-algebra $\mathcal{G} \subseteq \mathcal{F}$ can be read as
  encoding a state of partial information: the events whose occurrence you
  can determine from what $\mathcal{G}$ reveals.

## Conditional expectation as a Radon-Nikodym derivative

Fix an integrable random variable $X$ and a sub-$\sigma$-algebra
$\mathcal{G} \subseteq \mathcal{F}$. Define a signed measure on $\mathcal{G}$
by $\nu(G) = \int_G X \, dP$ for $G \in \mathcal{G}$. This $\nu$ is absolutely
continuous with respect to $P$ restricted to $\mathcal{G}$, because
$P(G) = 0$ forces $\nu(G) = 0$. The Radon-Nikodym theorem then guarantees a
$\mathcal{G}$-measurable random variable, written $\mathbb{E}[X \mid
\mathcal{G}]$, satisfying

$$\int_G \mathbb{E}[X \mid \mathcal{G}] \, dP = \int_G X \, dP \qquad \text{for every } G \in \mathcal{G}$$

and this random variable is unique up to a $P$-null set. That defining
identity, not a ratio, is what conditional expectation *is*.

**Recovering the ratio.** For an event $B$ with $P(B) > 0$, take
$\mathcal{G} = \sigma(B) = \{\varnothing, B, B^c, \Omega\}$. A
$\mathcal{G}$-measurable random variable is constant on $B$ and constant on
$B^c$. Solving the defining identity with $G = B$ gives exactly
$\mathbb{E}[X \mid \mathcal{G}] = \mathbb{E}[X \mid B]$ on $B$, the ordinary
conditional expectation, and the case $X = \mathbf{1}_A$ recovers
$P(A \mid B) = P(A \cap B)/P(B)$. The measure-theoretic definition specialises
to everything the previous tier used; it does not replace those results, it
generalises the construction that produced them. Define
$P(A \mid \mathcal{G}) = \mathbb{E}[\mathbf{1}_A \mid \mathcal{G}]$ for a
general $\mathcal{G}$, and every conditional probability in this book is an
instance of this one object.

## The tower property and conditional variance

**Tower property.** For $\mathcal{G} \subseteq \mathcal{H} \subseteq
\mathcal{F}$,

$$\mathbb{E}\big[\mathbb{E}[X \mid \mathcal{H}] \mid \mathcal{G}\big] = \mathbb{E}[X \mid \mathcal{G}]$$

and taking $\mathcal{G} = \{\varnothing, \Omega\}$ gives the familiar
$\mathbb{E}\big[\mathbb{E}[X \mid \mathcal{H}]\big] = \mathbb{E}[X]$: averaging
a conditional expectation over the conditioning information reproduces the
unconditional mean. The proof checks the defining identity directly: for
$G \in \mathcal{G}$, $G$ is also in $\mathcal{H}$, so
$\int_G \mathbb{E}[X \mid \mathcal{H}] \, dP = \int_G X \, dP$ by definition of
the inner conditional expectation, which is exactly the identity
$\mathbb{E}[X \mid \mathcal{G}]$ needs to satisfy.

**Law of total variance.** For $X$, $Y$ with $\mathbb{E}[Y^2] < \infty$,

$$\operatorname{Var}(Y) = \mathbb{E}\big[\operatorname{Var}(Y \mid X)\big] + \operatorname{Var}\big(\mathbb{E}[Y \mid X]\big)$$

The step that carries the proof: write
$\operatorname{Var}(Y \mid X) = \mathbb{E}[Y^2 \mid X] - \big(\mathbb{E}[Y
\mid X]\big)^2$, take expectations, and apply the tower property to
$\mathbb{E}\big[\mathbb{E}[Y^2 \mid X]\big] = \mathbb{E}[Y^2]$. Subtracting
$\big(\mathbb{E}[Y]\big)^2$ and regrouping the two terms involving
$\mathbb{E}[Y \mid X]$ into a variance produces the identity; see Casella and
Berger §4.4 for the full line-by-line algebra. The decomposition says a
quantity's total variance splits into variation left over within each value
of $X$, averaged across $X$, plus variation in the conditional mean as $X$
itself varies. Read against the previous tier, $\mathbb{E}[Y \mid X]$ plays
the role a stratum mean played in the stratified sampling calculation of
earlier chapters: the between-stratum term is exactly
$\operatorname{Var}(\mathbb{E}[Y \mid X])$.

## Regular conditional distributions

$\mathbb{E}[\mathbf{1}_A \mid X]$ exists for each fixed $A$ as a
$\sigma(X)$-measurable random variable, hence as a function $x \mapsto
P(A \mid X = x)$ up to a null set of $x$ values, but nothing so far
guarantees that this collection of functions, indexed by all events $A$
simultaneously, forms a genuine probability measure in $A$ for each fixed
$x$. A **regular conditional distribution** is a choice of such functions
that does form a probability measure for (almost) every $x$, letting you
write $P(A \mid X = x) = \mu_x(A)$ for an honest measure $\mu_x$ on each
fiber.

Regular conditional distributions exist whenever the underlying space is
standard Borel — in particular, whenever the random variables involved take
values in $\mathbb{R}^n$ or a Polish space with its Borel
$\sigma$-algebra, which covers essentially every model in this book.
Existence can fail on more pathological measurable spaces, which is why the
theorem is stated with a hypothesis rather than claimed unconditionally.

## The Borel-Kolmogorov paradox, worked

Even once a regular conditional distribution exists, "condition on $X = x$"
is not a self-evidently unique operation, and the classical example making
this vivid uses a point distributed uniformly on the surface of a sphere.

Write a point's position using colatitude $\varphi \in [0, \pi]$, measured
from the north pole, and longitude $\theta \in [0, 2\pi)$. The uniform surface
measure has density proportional to $\sin\varphi$ with respect to
$d\varphi \, d\theta$, because circles of latitude shrink near the poles.

Consider the great circle through the poles at longitude $\theta_0$, a
meridian. Approach it as the limit of a thin longitude band,
$\{\theta_0 \le \theta < \theta_0 + \varepsilon\}$, and let $\varepsilon \to
0$. Within such a band, the conditional density of $\varphi$ is proportional
to $\sin\varphi$, because the width of the band in the $\theta$ direction does
not depend on $\varphi$, while the area element does. The limit gives a
distribution along the meridian that is denser near the equator and sparser
near the poles.

Now use the sphere's rotational symmetry: relabel this same meridian as the
equator of a rotated coordinate system, with a new pole sitting on the
original equator. Approach it this time as a thin band of the new colatitude,
$\{|\varphi' - \pi/2| < \varepsilon\}$, and take the same limit. Across that
band the factor $\sin\varphi'$ is close to 1 at every new longitude
$\theta'$, so the limit is uniform in $\theta'$, and $\theta'$ measures
position along the circle by arc length. The same great circle, approached
through two different but equally natural limiting sequences, yields two
different conditional distributions when both are expressed in the circle's
own arc-length coordinate: one uniform, one weighted by a sine factor.

The resolution is that $P(Y \mid X = x)$ is defined through the regular
conditional distribution associated with the random variable $X$, and it
depends on $X$'s full definition, not merely on the level set $\{X = x\}$
as a geometric object. Two random variables can share a level set at a point
and still generate different conditional distributions there, because the
$\sigma$-algebra $\sigma(X)$ they generate captures how nearby points are
grouped together, not only which points satisfy $X = x$ exactly. Writing
"condition on the meridian" without saying which coordinate function produces
it as a level set is not yet a fully specified question.

## Where the conditions bite

**Absolute continuity can fail.** The Radon-Nikodym construction needs
$\nu \ll P|_{\mathcal{G}}$, which holds automatically here because $\nu$ is
built from an integral against $P$ itself. The condition becomes a genuine
restriction in related constructions, such as defining a density for one
distribution with respect to another: if the two measures have a singular
component, no density exists for that part, and the Lebesgue decomposition,
not a Radon-Nikodym derivative, is the right tool.

**Regular conditional distributions are not automatic.** Existence relies on
the space being standard Borel. Working with $\sigma$-algebras generated by
processes on non-Polish spaces, which arises in some corners of stochastic
process theory, can lose this guarantee, and conditional distributions must
then be handled without the convenient fiber-by-fiber picture.

**"Condition on $X = x$" needs $X$ named, not only $\{X = x\}$ described.**
The Borel-Kolmogorov paradox is not a computational trap to route around; it
is the correct statement that a measure-zero conditioning event alone
underdetermines the answer. Any applied argument that conditions on a
geometric or verbal description of an event, rather than on an explicit
random variable, needs to say which random variable it means.

**The law of total variance needs finite variance.** If $\mathbb{E}[Y^2] =
\infty$, both sides of the decomposition can be undefined even when a
conditional mean $\mathbb{E}[Y \mid X]$ exists, so the identity is not a free
consequence of conditioning existing at all.

## Stepping up

This tier built conditional expectation as an exact object, defined by an
integral identity, with existence guaranteed by a theorem. Research practice
rarely gets that guarantee for free: the posterior distribution in a
realistic Bayesian model is exactly this kind of conditional distribution,
$P(\theta \mid \text{data})$, and for anything beyond a handful of
conjugate models it has no closed form to write down. The research tier takes
up the computational side of that gap — sampling algorithms that approximate
a posterior without ever writing its density, and the diagnostics that catch
an approximation quietly failing — and follows the same conditioning identity
into machine learning, where a language model's entire training objective is
a chain of conditional distributions, one per token, built from exactly the
definition this tier gave.
