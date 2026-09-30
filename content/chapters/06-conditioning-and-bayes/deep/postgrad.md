---
tier: postgrad
minutes: 30
sources:
  - title: "Durrett, Probability: Theory and Examples, 5th edition, chapter 4"
    url: "https://services.math.duke.edu/~rtd/PTE/PTE5_011119.pdf"
  - title: "Lalley, Conditional expectation, lecture notes for Statistics 385, University of Chicago"
    url: "https://galton.uchicago.edu/~lalley/Courses/385/ConditionalExpectation.pdf"
  - title: "Kolmogorov, Foundations of the Theory of Probability (1956 English edition), chapter 5"
    url: "https://www.york.ac.uk/depts/maths/histstat/kolmogorov_foundations.pdf"
  - title: "MIT 18.175 Theory of Probability, lecture notes"
    url: "https://ocw.mit.edu/courses/18-175-theory-of-probability-spring-2014/pages/lecture-notes/"
---

## Conditional expectation by orthogonal projection

The core tier obtained $\mathbb{E}[X \mid \mathcal{G}]$ from the
Radon-Nikodym theorem. A second construction, through Hilbert space, proves
existence from scratch, explains why conditional expectation is the best
predictor, and turns the law of total variance into Pythagoras' theorem.

**Step 1: square-integrable $X$.** The space $L^2(\mathcal{F})$ of
square-integrable random variables, modulo null sets, is a Hilbert space with
inner product $\langle U, V \rangle = \mathbb{E}[UV]$. The $\mathcal{G}$-measurable
members form a closed subspace $L^2(\mathcal{G})$: an $L^2$-convergent
sequence has an almost surely convergent subsequence, and an almost sure limit
of $\mathcal{G}$-measurable functions agrees almost surely with a
$\mathcal{G}$-measurable function. Let $Y$ be the orthogonal projection of $X$
onto $L^2(\mathcal{G})$. Then $\mathbb{E}[(X - Y) Z] = 0$ for every
$Z \in L^2(\mathcal{G})$, and $Z = \mathbf{1}_G$ gives the defining identity
$\int_G Y \, dP = \int_G X \, dP$. The projection also minimises
$\mathbb{E}[(X - Z)^2]$ over $Z \in L^2(\mathcal{G})$, since

$$\mathbb{E}[(X - Z)^2] = \mathbb{E}[(X - Y)^2] + \mathbb{E}[(Y - Z)^2]$$

by orthogonality. Conditional expectation is the least-squares prediction of
$X$ from the information in $\mathcal{G}$, which is the population version of
regression in [The linear model](/book/22-the-linear-model).

**Step 2: positivity.** If $X \ge 0$ then $Y \ge 0$ almost surely. Let
$G = \{Y < 0\} \in \mathcal{G}$. Then $\int_G Y \, dP = \int_G X \, dP \ge 0$,
but the left side is strictly negative unless $P(G) = 0$.

**Step 3: integrable $X$.** For $X \ge 0$ with $\mathbb{E}[X] < \infty$, put
$X_n = X \wedge n \in L^2$ with projections $Y_n$. Positivity applied to
$X_{n+1} - X_n \ge 0$ makes $Y_n$ increase almost surely, so $Y = \lim_n Y_n$
exists. Monotone convergence on both sides of $\int_G Y_n = \int_G X_n$ gives
$\int_G Y = \int_G X$, and $G = \Omega$ shows $Y$ is integrable. A general
integrable $X$ is $X^+ - X^-$.

**Step 4: uniqueness.** Suppose $Y_1$ and $Y_2$ both satisfy the identity.
For $G_\varepsilon = \{Y_1 - Y_2 > \varepsilon\} \in \mathcal{G}$,

$$0 = \int_{G_\varepsilon} (Y_1 - Y_2) \, dP \ge \varepsilon P(G_\varepsilon)$$

so $P(G_\varepsilon) = 0$. A union over $\varepsilon = 1/n$ gives
$Y_1 \le Y_2$ almost surely, and symmetry gives equality. $\blacksquare$

**The law of total variance as Pythagoras.** For $Y \in L^2$, write

$$Y - \mathbb{E}[Y] = \big(Y - \mathbb{E}[Y \mid X]\big) + \big(\mathbb{E}[Y \mid X] - \mathbb{E}[Y]\big)$$

The second bracket lies in $L^2(\sigma(X))$ and the first is orthogonal to that
subspace, so the squared norms add:

$$\operatorname{Var}(Y) = \mathbb{E}\big[(Y - \mathbb{E}[Y \mid X])^2\big] + \operatorname{Var}(\mathbb{E}[Y \mid X])$$

The tower property identifies the first term with
$\mathbb{E}[\operatorname{Var}(Y \mid X)]$. The core tier's algebra and this
one-line geometric argument prove the same identity. The geometric version
also shows why the within-group term is exactly the mean squared error of the
best predictor.

## The working properties, each with its proof

Every calculation with conditional expectations uses a handful of properties.
Each follows from the defining identity and uniqueness. Assume every random
variable written is integrable.

**Taking out what is known.** If $Z$ is $\mathcal{G}$-measurable and $ZX$ is
integrable, then $\mathbb{E}[ZX \mid \mathcal{G}] = Z \,\mathbb{E}[X \mid
\mathcal{G}]$. *Proof.* For $Z = \mathbf{1}_B$ with $B \in \mathcal{G}$ and any
$G \in \mathcal{G}$, $\int_G \mathbf{1}_B \mathbb{E}[X \mid \mathcal{G}] =
\int_{G \cap B} \mathbb{E}[X \mid \mathcal{G}] = \int_{G \cap B} X =
\int_G \mathbf{1}_B X$, because $G \cap B \in \mathcal{G}$. Linearity extends
this to simple $Z$. Monotone convergence with simple $Z_n \uparrow Z$ extends
it to $Z, X \ge 0$, and splitting into positive and negative parts handles
the rest.

**Independent information drops out.** If $\sigma(X)$ is independent of
$\mathcal{G}$, then $\mathbb{E}[X \mid \mathcal{G}] = \mathbb{E}[X]$.
*Proof.* The constant is $\mathcal{G}$-measurable, and for
$G \in \mathcal{G}$, $\int_G X = \mathbb{E}[X \mathbf{1}_G] = \mathbb{E}[X]
P(G) = \int_G \mathbb{E}[X]$ by independence.

**Countable partitions recover the ratio.** If $\mathcal{G}$ is generated by a
countable partition $B_1, B_2, \dots$ of $\Omega$, then

$$\mathbb{E}[X \mid \mathcal{G}] = \sum_{i : P(B_i) > 0} \frac{\mathbb{E}[X \mathbf{1}_{B_i}]}{P(B_i)} \, \mathbf{1}_{B_i} \quad \text{almost surely}$$

*Proof.* A $\mathcal{G}$-measurable function is constant on each $B_i$, and
every $G \in \mathcal{G}$ is a union of cells. The defining identity on a
single cell with $P(B_i) > 0$ forces the constant to be
$\mathbb{E}[X \mathbf{1}_{B_i}]/P(B_i)$, and countable additivity extends the
identity to unions of cells. Cells of probability zero form a null set, on
which any value will do. This is the undergraduate law of total probability
for a countable partition, restated as an identity between random variables,
and it is the case in which conditional expectation reduces to division.

**Conditional Jensen.** If $\varphi$ is convex and $\varphi(X)$ is integrable,
then $\varphi(\mathbb{E}[X \mid \mathcal{G}]) \le \mathbb{E}[\varphi(X) \mid
\mathcal{G}]$ almost surely. *Proof.* A convex function is the supremum of
countably many affine functions, $\varphi(x) = \sup_n (a_n x + b_n)$, taking
supporting lines at rational points. For each $n$, $\varphi(X) \ge a_n X +
b_n$, so positivity and linearity give $\mathbb{E}[\varphi(X) \mid
\mathcal{G}] \ge a_n \mathbb{E}[X \mid \mathcal{G}] + b_n$ outside a null set
$N_n$. Outside $\bigcup_n N_n$, still null, take the supremum over $n$. The
countable representation is essential: each inequality holds only almost
surely, and an uncountable union of null sets need not be null.

**Conditioning on a random variable gives a function of it.** If
$\mathcal{G} = \sigma(W)$ for a real $W$, then $\mathbb{E}[X \mid
\mathcal{G}] = h(W)$ for some Borel $h$. This is the Doob-Dynkin lemma. Every
$\sigma(W)$-set is $W^{-1}(B)$, so its indicator is $\mathbf{1}_B(W)$. Simple
$\sigma(W)$-measurable functions are therefore functions of $W$, and a limit
of $h_n(W)$ is $h(W)$ with $h = \limsup_n h_n$ where that is finite and
$h = 0$ elsewhere. The function $h$ is what
$\mathbb{E}[X \mid W = w]$ means, and it is determined only for
$P_W$-almost every $w$.

**A counterexample: independent of each, determined by both.** Let $X$ and
$Y$ be independent, each $\pm 1$ with probability $1/2$, and let $Z = XY$.
Then $Z$ is also $\pm 1$ with probability $1/2$, and $P(X = 1, Z = 1) =
P(X = 1, Y = 1) = 1/4 = P(X = 1)P(Z = 1)$, so $X$ is independent of $Z$. It is
also independent of $Y$. So $\mathbb{E}[X \mid Y] = \mathbb{E}[X \mid Z] = 0$.
But $X = YZ$, so $\mathbb{E}[X \mid \sigma(Y, Z)] = X$. Independence of $X$
from each of two $\sigma$-fields says nothing about independence from the
$\sigma$-field they generate together. This is the pairwise-versus-mutual
counterexample of the undergraduate tier, lifted to $\sigma$-fields, and it
is why the independence property above needs $\sigma(X)$ independent of all
of $\mathcal{G}$.

## Bayes' formula for densities, as a statement about versions

The posterior of every later chapter is a regular conditional distribution of
a parameter given data. Its familiar density formula is a theorem, and its
proof shows precisely what "the posterior at the observed $x$" can mean.

**Setup.** A prior $\Pi$ on a parameter space $\Theta$. Given $\theta$, data
$X$ have law $P_\theta$ with density $f(x \mid \theta)$ with respect to a
$\sigma$-finite measure $\mu$, with $(x, \theta) \mapsto f(x \mid \theta)$
jointly measurable. Let $m(x) = \int_\Theta f(x \mid \theta) \, \Pi(d\theta)$.

**Theorem.** The set $\{x : 0 < m(x) < \infty\}$ has probability 1 under the
marginal law of $X$, and for $x$ in it,

$$\Pi(B \mid x) = \frac{\int_B f(x \mid \theta) \, \Pi(d\theta)}{m(x)}$$

defines a version of the conditional distribution of $\theta$ given $X = x$.

**Proof.** By Fubini, the marginal law of $X$ has density $m$ with respect to
$\mu$. The set $\{m = 0\}$ has marginal probability $\int_{\{m = 0\}} m \,
d\mu = 0$, and $\int m \, d\mu = 1$ forces $m < \infty$ almost everywhere.
For measurable $A$ and $B$, Fubini again gives

$$P(X \in A, \theta \in B) = \int_A \int_B f(x \mid \theta) \, \Pi(d\theta) \, \mu(dx) = \int_A \Pi(B \mid x) \, m(x) \, \mu(dx)$$

which is the defining identity of a conditional distribution, integrated
against the marginal law $m \, d\mu$. For each $x$, $B \mapsto \Pi(B \mid x)$
is a probability measure, so the version is regular. $\blacksquare$

**The measure-theoretic point.** The formula depends on the chosen version of
the density, and densities are defined only up to $\mu$-null sets. Take
$X \mid \theta \sim N(\theta, 1)$ and $\theta \sim N(0, 1)$. The usual
continuous density gives posterior $N(x/2, 1/2)$, so at $x = 0$ half the
posterior mass lies on $\theta > 0$. Next, redefine $f(0 \mid \theta) = 0$ for
every $\theta > 0$. This is still a density for every $P_\theta$, since
$\{0\}$ is Lebesgue-null, and the theorem applies. The resulting posterior at
$x = 0$ puts no mass on $\theta > 0$. Both are valid versions, differing only
on the null set $\{x = 0\}$. For continuous data, "the posterior at the
observed value" is meaningful only after a version is fixed, and the
convention of using a density continuous in $x$ is what fixes it.

**When there is no dominating measure.** Let $P_\theta = \delta_\theta$ on
$\mathbb{R}$, so the data reveal $\theta$ exactly. No $\sigma$-finite measure
dominates every point mass on the line, so the density formula has nothing to
apply to. A regular conditional distribution still exists, namely
$\delta_x$, by the construction in the next section. Nonparametric priors
such as the Dirichlet process are often in this undominated situation, which
is why their posteriors are derived by other means.

## Regular conditional distributions on the real line, constructed

The core tier stated that regular conditional distributions exist on standard
Borel spaces. For a real random variable $Y$ and any sub-$\sigma$-field
$\mathcal{G}$, the construction is short, and it shows exactly where
countability does the work.

**Step 1: countably many versions.** For each rational $q$ choose a version
$F(q, \omega)$ of $P(Y \le q \mid \mathcal{G})$. Monotonicity of conditional
expectation gives $F(q, \cdot) \le F(r, \cdot)$ almost surely for each pair
$q < r$. Conditional monotone convergence gives $F(q, \cdot) \to 0$ as
$q \to -\infty$, $F(q, \cdot) \to 1$ as $q \to \infty$, and
$F(q + 1/n, \cdot) \to F(q, \cdot)$ as $n \to \infty$, each almost surely.
There are countably many such statements, so they all hold outside a single
null set $N$.

**Step 2: fill in the reals.** For $\omega \notin N$ define
$F(y, \omega) = \inf\{F(q, \omega) : q \in \mathbb{Q}, q > y\}$. This is
non-decreasing, right-continuous, and has limits 0 and 1, so it is a
distribution function. For $\omega \in N$ use any fixed distribution
function. Each $F(q, \cdot)$ is $\mathcal{G}$-measurable and $N \in
\mathcal{G}$, so the patched map stays $\mathcal{G}$-measurable. Let $\mu_\omega$ be the law with distribution function
$F(\cdot, \omega)$.

**Step 3: every Borel set.** For $B = (-\infty, y]$, $\mu_\omega(B) =
\lim_{q \downarrow y} F(q, \omega)$, which is a version of
$P(Y \le y \mid \mathcal{G})$ by conditional monotone convergence. The Borel
sets $B$ for which $\omega \mapsto \mu_\omega(B)$ is a version of
$P(Y \in B \mid \mathcal{G})$ form a $\lambda$-system, again by conditional
monotone convergence. The half-lines are a $\pi$-system generating
$\mathcal{B}(\mathbb{R})$, so the π-λ theorem gives every Borel set.
$\blacksquare$

The argument transfers to any standard Borel space, because such a space is
Borel-isomorphic to a Borel subset of $\mathbb{R}$. Without some such
structure the countable reduction in step 1 is unavailable, and Dieudonné
gave an example in 1948 of a probability space and sub-$\sigma$-field with no
regular conditional probability at all.

## Two limits, two answers: the Borel-Kolmogorov paradox computed

The core tier described the paradox on the sphere. A version on the unit
square can be computed in a few lines, and it shows the mechanism with no
geometry to distract from it.

Let $(X, Y)$ be uniform on $(0,1)^2$ and condition on the diagonal
$\{X = Y\}$, an event of probability zero. Two random variables have the
diagonal as a level set: $U = Y - X$ at $U = 0$, and $V = Y/X$ at $V = 1$.

**Through $U$.** The map $(x, y) \mapsto (x, u)$ with $u = y - x$ has
Jacobian 1, so $(X, U)$ has density 1 on $\{0 < x < 1, 0 < x + u < 1\}$. At
$u = 0$ the section is $0 < x < 1$ with constant density, and

$$f_{X \mid U}(x \mid 0) = 1, \qquad 0 < x < 1$$

**Through $V$.** The map $(x, y) \mapsto (x, v)$ with $y = vx$ has Jacobian
$x$, so $(X, V)$ has density $x$ on $\{0 < x < 1, 0 < vx < 1\}$. At $v = 1$
the section is $0 < x < 1$ with density proportional to $x$. Since
$f_V(1) = \int_0^1 x \, dx = 1/2$,

$$f_{X \mid V}(x \mid 1) = 2x, \qquad 0 < x < 1$$

The same set of points carries a uniform law in one account and a law with
mean $2/3$ in the other. A simulation with 4 million points, keeping those
with $|Y - X| < 10^{-3}$ and those with $|Y/X - 1| < 10^{-3}$, gives average
$X$ values of 0.498 and 0.669.

**Why.** Conditioning on $U = 0$ is the limit of conditioning on the band
$\{|Y - X| < \varepsilon\}$, whose width is the same everywhere along the
diagonal. Conditioning on $V = 1$ is the limit of conditioning on the wedge
$\{|Y/X - 1| < \varepsilon\}$, whose width grows in proportion to $x$. The
two limits weight the diagonal differently, and each is correct for its own
$\sigma$-field. Nothing is contradictory, because $\mathbb{E}[\,\cdot \mid
U]$ and $\mathbb{E}[\,\cdot \mid V]$ are each determined only up to null
sets of their conditioning variable, and $\{U = 0\}$ and $\{V = 1\}$ are such
null sets.

**The sphere, in the same terms.** With colatitude $\Phi$ and longitude
$\Theta$, the uniform law on the sphere has density $\sin\varphi / (4\pi)$ on
$[0, \pi] \times [0, 2\pi)$. Conditioning on $\Phi = \pi/2$ gives
$f_{\Theta \mid \Phi}(\theta \mid \pi/2) = 1/(2\pi)$, uniform along the
equator. Conditioning on $\Theta = \theta_0$ gives
$f_{\Phi \mid \Theta}(\varphi \mid \theta_0) = \sin\varphi / 2$ along a
half-meridian, which puts only $1 - \cos(\pi/6) \approx 0.134$ of the mass
within $30°$ of the poles, against $1/3$ for arc-length uniform. By symmetry
every great circle is an equator in some coordinate system and a pair of
meridians in another, so the same circle receives both answers.

Kolmogorov drew the conclusion in chapter 5 of the *Foundations*: a
conditional probability given a single event of probability zero is not
defined, and only conditioning on a $\sigma$-field or a random variable is.
The point has practical force. An approximate Bayesian computation scheme
that accepts simulations whose summary statistic lands within $\varepsilon$
of the observed value converges, as $\varepsilon \to 0$, to the posterior
given that summary. Two summary statistics whose level sets through the
observed data coincide, such as $Y - X$ at 0 and $Y/X$ at 1, can converge to
different posteriors, while the choice of distance on one fixed summary does
not change the limit.

## Further reading

- [Durrett, Probability: Theory and Examples](https://services.math.duke.edu/~rtd/PTE/PTE5_011119.pdf),
  chapter 4. Conditional expectation, its properties with proofs, and regular
  conditional probabilities, as the entry point to martingales.
- [Lalley, Conditional expectation](https://galton.uchicago.edu/~lalley/Courses/385/ConditionalExpectation.pdf).
  Short lecture notes that build conditional expectation from the $L^2$
  projection, as the first section of this page does, then derive its
  properties, the convergence theorems, and regular conditional distributions
  on Borel spaces.
- [Kolmogorov, Foundations of the Theory of Probability](https://www.york.ac.uk/depts/maths/histstat/kolmogorov_foundations.pdf),
  chapter 5. The original definition of conditional probability with respect
  to a $\sigma$-field, with the sphere paradox discussed in its second
  section.
- [MIT 18.175 Theory of Probability, lecture notes](https://ocw.mit.edu/courses/18-175-theory-of-probability-spring-2014/pages/lecture-notes/).
  A graduate course whose later lectures on conditional expectation and
  martingales cover the same ground at a brisker pace, with exercises.
