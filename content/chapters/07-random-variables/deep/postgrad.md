---
tier: postgrad
minutes: 30
sources:
  - title: "Durrett, Probability: Theory and Examples, 5th edition, sections 1.1 to 1.3, 3.2, and Appendix A"
    url: "https://services.math.duke.edu/~rtd/PTE/PTE5_011119.pdf"
  - title: "Norris, Probability and Measure, Cambridge Part II lecture notes"
    url: "https://www.statslab.cam.ac.uk/~james/Lectures/pm.pdf"
  - title: "Tao, An Introduction to Measure Theory, sections 1.2 and 1.6"
    url: "https://terrytao.files.wordpress.com/2012/12/gsm-126-tao5-measure-book.pdf"
  - title: "MIT 18.175 Theory of Probability (Spring 2014), lecture notes"
    url: "https://ocw.mit.edu/courses/18-175-theory-of-probability-spring-2014/"
---

## Measurability in practice, and what the σ-field of X records

The core tier defined a random variable as a map with $X^{-1}(B) \in
\mathcal{F}$ for every Borel $B$. Checking that condition set by set is
hopeless. The following lemma, and the argument behind it, is how
measurability is checked in practice.

**Lemma 1.** $X : \Omega \to \mathbb{R}$ is a random variable if and only if
$\{X \le x\} \in \mathcal{F}$ for every real $x$.

*Proof.* One direction is immediate, since $(-\infty, x]$ is Borel. For the
other, let $\mathcal{G} = \{B \in \mathcal{B} : X^{-1}(B) \in \mathcal{F}\}$.
Preimages commute with complements and countable unions, so $\mathcal{G}$
is a $\sigma$-field. By hypothesis it contains every half-line
$(-\infty, x]$, and these generate $\mathcal{B}$. So
$\mathcal{G} \supseteq \mathcal{B}$. $\square$

The shape of this proof, "the good sets form a $\sigma$-field containing a
generating class", recurs throughout the subject. It gives the closure
properties everyone uses without comment. For random variables $X$ and $Y$,

$$\{X + Y < x\} = \bigcup_{q \in \mathbb{Q}} \bigl(\{X < q\} \cap \{Y < x - q\}\bigr)$$

a countable union of events, so $X + Y$ is measurable. The countability of
$\mathbb{Q}$ is the whole point: an uncountable union would not be an event.
Products, $\sup_n X_n$, $\inf_n X_n$, $\limsup_n X_n$, and $g(X)$ for Borel
$g$ follow the same way. The set where a sequence converges,
$\{\limsup X_n = \liminf X_n\}$, is therefore an event, which is what lets
"$X_n \to X$ almost surely" have a probability at all.

**A map that is not a random variable.** On $([0, 1], \mathcal{B},
\lambda)$ with $\lambda$ Lebesgue measure, let $V$ be a Vitali set, a set
containing one representative of each coset of $\mathbb{Q}$, which exists
by the axiom of choice and is not Borel. Then $X = \mathbf{1}_V$ is a
function to $\{0, 1\}$ whose event $\{X = 1\}$ has no probability. No
statement about the "distribution" of $X$ is meaningful. The counterexample
is artificial, and it is meant to be. Measurability fails only for objects
built by choice, which is why applied work never meets it, and why proofs
must still check it.

**The information in $X$.** Write $\sigma(X) = \{X^{-1}(B) : B \in
\mathcal{B}\}$, the smallest $\sigma$-field making $X$ measurable. It
records exactly which events can be decided by observing $X$.

**Lemma 2 (Doob-Dynkin).** A random variable $Y$ is
$\sigma(X)$-measurable if and only if $Y = g(X)$ for some Borel function
$g$.

*Proof.* If $Y = g(X)$, then $Y^{-1}(B) = X^{-1}(g^{-1}(B)) \in \sigma(X)$.
Conversely, suppose first that $Y = \mathbf{1}_A$ with $A \in \sigma(X)$.
Then $A = X^{-1}(B)$ for some Borel $B$, and $Y = \mathbf{1}_B(X)$. By
linearity the claim holds for simple $Y$. A general non-negative $Y$ is the
pointwise limit of increasing simple $Y_n = g_n(X)$. Set
$g = \limsup_n g_n$ where that limit is finite and $g = 0$ elsewhere,
which is Borel. At every $\omega$,
$g(X(\omega)) = \limsup_n g_n(X(\omega)) = Y(\omega)$. Split a general
$Y$ into positive and negative parts. $\square$

Lemma 2 is the bridge from this chapter to conditional expectation.
$\mathbb{E}[Y \mid X]$ is defined as a $\sigma(X)$-measurable random
variable, and Lemma 2 says that this is the same as a function of $X$,
which is what a regression function is.

## Why F determines the law, and why the generating class must be a π-system

The core tier stated that $F$ determines $P_X$ because half-lines form a
$\pi$-system generating $\mathcal{B}$. Here is the full argument, a
counterexample showing the $\pi$-system hypothesis is needed, and the
matching existence result.

**Uniqueness.** Let $P$ and $Q$ be probability measures on $\mathcal{B}$
with $P((-\infty, x]) = Q((-\infty, x])$ for all $x$. Let $\mathcal{D} =
\{B : P(B) = Q(B)\}$. It contains $\mathbb{R}$, it is closed under proper
differences (if $A \subseteq B$ are in $\mathcal{D}$, then
$P(B \setminus A) = P(B) - P(A) = Q(B \setminus A)$), and it is closed
under increasing unions by continuity from below. So $\mathcal{D}$ is a
Dynkin system, or $\lambda$-system. Dynkin's $\pi$-$\lambda$ theorem states
that a $\lambda$-system containing a $\pi$-system contains the
$\sigma$-field it generates. The half-lines are closed under
intersection, $(-\infty, x] \cap (-\infty, y] = (-\infty, \min(x, y)]$, so
$\mathcal{D} \supseteq \mathcal{B}$.

**The hypothesis is needed.** A $\lambda$-system is not closed under
intersections, so agreement on a generating class that is not a
$\pi$-system proves nothing. On $\Omega = \{1, 2, 3, 4\}$, let $P$ be
uniform and let $Q$ put mass $1/2$ on each of 2 and 3. The class
$\{\{1, 2\}, \{1, 3\}\}$ generates every subset, since
$\{1\} = \{1, 2\} \cap \{1, 3\}$ and the other singletons follow by
differences and complements. Both measures give each generating set
probability $1/2$, yet $P(\{1\}) = 1/4 \ne 0 = Q(\{1\})$. The missing
intersection $\{1\}$ is exactly where they disagree.

**Existence.** Given any $F$ with the three properties, is there a
probability measure with that distribution function? The standard route is
Carathéodory's extension of $\mu((a, b]) = F(b) - F(a)$, the
Lebesgue-Stieltjes construction. The undergraduate deep file gives a
shorter route. On $((0, 1), \mathcal{B}, \lambda)$ set
$X(u) = F^{-1}(u) = \inf\{x : F(x) \ge u\}$. This $X$ is non-decreasing,
hence Borel, and $\lambda(X \le x) = \lambda(u \le F(x)) = F(x)$. So every
distribution on the line is the pushforward of Lebesgue measure on the unit
interval under a monotone map. Once Lebesgue measure exists, every other
law on $\mathbb{R}$ comes free.

## Singular distributions, constructed and proved

The core tier named the Cantor distribution and asserted its properties.
Here they are proved, together with two further examples that remove the
impression that singular laws are exotic.

**The Cantor distribution.** Let $D_1, D_2, \dots$ be independent, each
uniform on $\{0, 2\}$, and set $X = \sum_{i \ge 1} D_i 3^{-i}$. Such digits
exist on $((0, 1), \mathcal{B}, \lambda)$ itself: the binary digits of a
Uniform(0, 1) variable are independent fair bits, so doubling them gives
$D_1, D_2, \dots$, and Lebesgue measure supplies the Cantor law.

*No atoms.* A number in $[0, 1]$ has at most two ternary expansions, and
at most one of them uses only the digits 0 and 2. So $X = x$ forces the
first $n$ digits to be specific values, and
$P(X = x) \le 2^{-n}$ for every $n$. Hence $P(X = x) = 0$ and $F$ is
continuous.

*Concentrated on a null set.* Let $C_n$ be the union of the $2^n$ closed
intervals of length $3^{-n}$ left after $n$ steps of removing middle
thirds. $X \in C_n$ for every $n$, because $X$ never uses the digit 1. So
$P(X \in C) = 1$, where $C = \bigcap_n C_n$ has
$\lambda(C) \le \lambda(C_n) = (2/3)^n \to 0$.

*No density.* If $P_X(A) = \int_A f \, d\lambda$ for some $f$, then
$P_X(C) = \int_C f \, d\lambda = 0$ because $\lambda(C) = 0$. This
contradicts $P_X(C) = 1$.

*Self-similarity gives the moments.* Write $X = (D_1 + X')/3$, where
$X' = \sum_{i \ge 1} D_{i+1} 3^{-i}$ has the same law as $X$ and is
independent of $D_1$. Replacing each digit $D_i$ by $2 - D_i$ gives
$1 - X \stackrel{d}{=} X$, so $\mathbb{E}[X] = 1/2$. Taking variances,
with $\operatorname{Var}(D_1) = 1$,

$$\operatorname{Var}(X) = \frac{1 + \operatorname{Var}(X)}{9}, \qquad \operatorname{Var}(X) = \frac{1}{8}$$

The same decomposition gives $F(x/3) = F(x)/2$ on $[0, 1]$, and it gives
values such as $F(1/4) = 1/3$. The ternary expansion
$1/4 = 0.020202\ldots_3$ maps, digit 2 to digit 1, to
$0.010101\ldots_2 = 1/3$.

**A singular law with a strictly increasing cdf.** One might hope that
singularity requires a thin support like $C$. It does not. Let
$B_1, B_2, \dots$ be independent Bernoulli($p$) with $p \ne 1/2$, and set
$Y = \sum_i B_i 2^{-i}$. Every dyadic interval of length $2^{-n}$ receives
probability $p^a (1-p)^{n-a} > 0$, where $a$ is the number of ones in its
address. So $F_Y$ is continuous (the same atom argument applies) and
strictly increasing on $[0, 1]$. Let $A_q$ be the set of $x$ whose binary
digits have limiting frequency of ones equal to $q$. The strong law of
large numbers gives $P(Y \in A_p) = 1$. Under Lebesgue measure the digits
are fair coin flips, so $\lambda(A_{1/2}) = 1$, and since $A_p$ and
$A_{1/2}$ are disjoint, $\lambda(A_p) = 0$. The law of $Y$ lives on a
Lebesgue-null set of full topological support. Its cdf is continuous,
strictly increasing, and has derivative zero at $\lambda$-almost every
point. That last fact follows from Lebesgue's differentiation theorem,
which says that the derivative of a measure singular to $\lambda$ is zero
$\lambda$-almost everywhere.

**Two singular laws whose sum is uniform.** Let $B_1, B_2, \dots$ be fair
bits, independent. Put the odd-position bits in
$U_1 = \sum_{i \text{ odd}} B_i 2^{-i}$ and the even-position bits in
$U_2 = \sum_{i \text{ even}} B_i 2^{-i}$. Each is atomless, because it
depends on infinitely many fair bits. Each is singular, because $U_1$
lives on the numbers whose even-position binary digits are all zero, a
set of Lebesgue measure $\lim_n 2^{-n} = 0$, and similarly for $U_2$. They
are independent, and $U_1 + U_2 = \sum_i B_i 2^{-i}$ is Uniform(0, 1). So
the singular continuous class is not closed under convolution, and a sum
of two variables with no density can have a perfectly smooth one.

Compare the opposite direction, which always works.

**Lemma 3.** If $X$ has a Lebesgue density $f_X$ and $Y$ is independent
of $X$ with any law at all, then $X + Y$ has the density
$z \mapsto \mathbb{E}[f_X(z - Y)]$.

*Proof.* For Borel $A$, condition on $Y$ and apply Tonelli's theorem:
$P(X + Y \in A) = \mathbb{E}\bigl[\int \mathbf{1}_A(x + Y) f_X(x)\,dx\bigr]
= \mathbb{E}\bigl[\int_A f_X(z - Y)\,dz\bigr] = \int_A
\mathbb{E}[f_X(z - Y)]\,dz$. $\square$

Adding independent absolutely continuous noise to anything produces a
density. That is the reason Gaussian smoothing is the standard device for
proving results about arbitrary laws, and the reason diffusion models,
discussed on the research tier, add noise before they estimate anything.

## Dominating measures and what they mean for statistical models

The core tier unified the pmf and the density as Radon-Nikodym derivatives.
Three points from that picture matter for the statistics chapters that
follow.

**Absolute continuity is an $\varepsilon$-$\delta$ condition on $F$.**
$P_X \ll \lambda$ holds if and only if $F$ is absolutely continuous: for
every $\varepsilon > 0$ there is $\delta > 0$ such that for any finite
disjoint intervals $(a_i, b_i)$ with $\sum (b_i - a_i) < \delta$,
$\sum (F(b_i) - F(a_i)) < \varepsilon$. When it holds, $F$ is
differentiable $\lambda$-almost everywhere and $F' = f$ almost everywhere.
Continuity of $F$ is strictly weaker, as the Cantor function shows. It is
continuous, but the intervals of $C_n$ have total length $(2/3)^n$ and
carry total increase 1.

**The decomposition, proved in two steps.** Let $A$ be the set of atoms of
$P_X$, countable by the jump-counting argument on the undergraduate deep
tier. The restriction of $P_X$ to $A$ is the discrete part. What remains
is atomless, and the Lebesgue decomposition theorem, a corollary of the
Radon-Nikodym theorem, splits it uniquely into a part $\ll \lambda$ and a
part singular to $\lambda$. Uniqueness in each step gives uniqueness of
the three-way split.

**The density depends on the reference measure, and likelihood ratios do
not.** The Bernoulli($p$) law has density $p^x (1-p)^{1-x}$ with respect to
counting measure on $\{0, 1\}$. With respect to
$\nu = (\delta_0 + \delta_1)/2$, its density is $2p^x(1-p)^{1-x}$. Both
are correct, since Radon-Nikodym derivatives obey the chain rule
$dP/d\nu = (dP/d\mu)(d\mu/d\nu)$. The factor $d\mu/d\nu$ does not involve
the parameter. So in a ratio $f_{\theta_1}(x)/f_{\theta_0}(x)$ it cancels,
and the likelihood ratio is the same whichever dominating measure you
pick. That is why [Likelihood](/book/14-likelihood) can speak of "the"
likelihood up to a factor free of $\theta$.

**Some models have no dominating measure at all.** A countable family
$\{P_1, P_2, \dots\}$ is always dominated by $\sum_i 2^{-i} P_i$. The
uncountable family of point masses $\{\delta_\theta : \theta \in
\mathbb{R}\}$ is not dominated by any $\sigma$-finite measure. A dominating
$\mu$ would need $\mu(\{\theta\}) > 0$ for every $\theta$. A
$\sigma$-finite measure has at most countably many points of positive
mass, since each of the countably many finite-measure pieces holds at most
countably many. The same obstruction rules out a dominating measure for
the nonparametric model of all laws on $\mathbb{R}$, which contains every
point mass. The factorisation theorem of
[Sufficiency and data reduction](/book/15-sufficiency-and-data-reduction)
assumes a dominated family for exactly this reason.

**A consequence of having no atoms.** If $X$ is atomless and $Y$
is independent of $X$, then by Fubini's theorem
$P(X = Y) = \int P(X = y)\,P_Y(dy) = 0$. So ties among independent
continuous observations have probability zero. The rank methods of
[Resampling and rank methods](/book/24-resampling-and-rank-methods) use
this fact to say the ranks of a continuous sample are almost surely a
permutation. Continuity alone suffices. A density is not needed, and the
Cantor distribution qualifies.

## The quantile coupling: Skorokhod on the line, proved

The core tier said that $Y_n = F_n^{-1}(U)$ converges to $Y = F^{-1}(U)$
almost surely. Here is the proof, which reuses the lemma from the
undergraduate deep file: $F^{-1}(u) \le x$ if and only if $u \le F(x)$.

**Theorem.** Suppose $F_n(x) \to F(x)$ at every continuity point $x$ of
$F$. Then $F_n^{-1}(u) \to F^{-1}(u)$ at every $u \in (0, 1)$ where
$F^{-1}$ is continuous.

*Proof.* Fix such a $u$.

*Lower bound.* Take a continuity point $x$ of $F$ with $x < F^{-1}(u)$.
By the lemma, $F(x) < u$. Since $F_n(x) \to F(x)$, eventually
$F_n(x) < u$, and the lemma for $F_n$ gives $F_n^{-1}(u) > x$. So
$\liminf_n F_n^{-1}(u) \ge x$. Continuity points of $F$ are dense, since
their complement is countable. Letting $x \uparrow F^{-1}(u)$ gives
$\liminf_n F_n^{-1}(u) \ge F^{-1}(u)$.

*Upper bound.* Take $v \in (u, 1)$ and a continuity point $x$ of $F$ with
$x > F^{-1}(v)$. Then $F(x) \ge v > u$, so eventually $F_n(x) > u$, and
$F_n^{-1}(u) \le x$. Letting $x \downarrow F^{-1}(v)$ gives
$\limsup_n F_n^{-1}(u) \le F^{-1}(v)$. Letting $v \downarrow u$ and using
continuity of $F^{-1}$ at $u$ gives $\limsup_n F_n^{-1}(u) \le
F^{-1}(u)$. $\square$

$F^{-1}$ is monotone, so its discontinuities are countable and $U$ avoids
them with probability 1. That completes the almost-sure coupling. Only the
upper bound used continuity of $F^{-1}$ at $u$. At a discontinuity, where
$F$ is flat on an interval, the limit can land anywhere in that interval.

**What the coupling buys.** The continuous mapping theorem becomes one
line. If $g$ is continuous at $P_X$-almost every point and
$X_n \xrightarrow{d} X$, couple as above. Then $g(Y_n) \to g(Y)$ almost
surely, almost-sure convergence implies convergence in distribution, and
$g(Y_n) \stackrel{d}{=} g(X_n)$. The same coupling gives the Wasserstein
distance between laws on the line in closed form. For $p \ge 1$,

$$W_p(P, Q)^p = \int_0^1 \bigl|F_P^{-1}(u) - F_Q^{-1}(u)\bigr|^p\,du$$

because the monotone coupling is optimal for every convex cost on
$\mathbb{R}$. For $p = 1$ this equals $\int |F_P(x) - F_Q(x)|\,dx$, the
area between the two cdfs. The research tier builds on this formula.

**Where the argument stops.** The proof used the order of $\mathbb{R}$
twice, once to define $F^{-1}$ and once to compare. In a general Polish
space there is no quantile function. Skorokhod's theorem still holds
there, and its proof partitions the space into small sets whose
boundaries carry no limit mass, then matches masses set by set.
Separability is what makes such countable partitions available.
Separability, not completeness, is doing the work: Dudley's extension of
the theorem needs only a limit law with separable support.

## Further reading

- [Durrett, *Probability: Theory and Examples*](https://services.math.duke.edu/~rtd/PTE/PTE5_011119.pdf),
  sections 1.1 to 1.3 and 3.2. Measurability, distribution functions, and
  the Skorokhod representation on the line (Theorem 3.2.8), with the
  $\pi$-$\lambda$ theorem proved in Appendix A.1 and a large set of
  exercises. Freely available from the author.
- [Norris, *Probability and Measure*](https://www.statslab.cam.ac.uk/~james/Lectures/pm.pdf),
  Cambridge Part II notes. Chapters 1 and 2 cover Dynkin's lemma,
  Lebesgue-Stieltjes measures, and the construction of a random variable
  with a given distribution function by the quantile map used here.
- [Tao, *An Introduction to Measure Theory*](https://terrytao.files.wordpress.com/2012/12/gsm-126-tao5-measure-book.pdf),
  sections 1.2 and 1.6. Lebesgue measure and non-measurable sets, then
  the differentiation theorems, absolute continuity, and the Cantor
  function, told with an unusual amount of motivation.
- [MIT 18.175 Theory of Probability](https://ocw.mit.edu/courses/18-175-theory-of-probability-spring-2014/).
  Lecture notes for a graduate probability course that follows Durrett,
  useful as a second voice on the same material.
