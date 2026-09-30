---
tier: postgrad
minutes: 30
sources:
  - title: "Durrett, Probability: Theory and Examples, 5th edition, chapter 1 and section 2.3"
    url: "https://services.math.duke.edu/~rtd/PTE/PTE5_011119.pdf"
  - title: "Norris, Probability and Measure, Cambridge Part II lecture notes"
    url: "http://www.statslab.cam.ac.uk/~james/Lectures/pm.pdf"
  - title: "Tao, An Introduction to Measure Theory, chapter 1"
    url: "https://terrytao.files.wordpress.com/2012/12/gsm-126-tao5-measure-book.pdf"
  - title: "Kolmogorov, Foundations of the Theory of Probability (1956 English edition)"
    url: "https://www.york.ac.uk/depts/maths/histstat/kolmogorov_foundations.pdf"
---

## The π-λ theorem, proved

The core tier used Dynkin's theorem to conclude that a distribution function
determines a law. The proof is short enough to carry in your head, and its
pattern, "the sets with the property form a $\lambda$-system", recurs
throughout the subject.

Take the core tier's definitions. A $\pi$-system is closed under finite
intersections. A $\lambda$-system $\mathcal{L}$ contains $\Omega$ and is
closed under complements and under countable disjoint unions.

**Theorem.** If $\mathcal{P}$ is a $\pi$-system, $\mathcal{L}$ is a
$\lambda$-system, and $\mathcal{P} \subseteq \mathcal{L}$, then
$\sigma(\mathcal{P}) \subseteq \mathcal{L}$.

**Step 1: a $\lambda$-system that is also a $\pi$-system is a
$\sigma$-field.** Closure under complements and finite intersections gives
closure under finite unions, by De Morgan. For a countable union of sets
$A_n$, put $B_1 = A_1$ and $B_n = A_n \cap A_1^c \cap \cdots \cap A_{n-1}^c$.
Each $B_n$ is a finite intersection of members, so it is a member. The $B_n$
are disjoint with the same union as the $A_n$, so the union is a member.

**Step 2: the smallest $\lambda$-system containing $\mathcal{P}$ is a
$\pi$-system.** Let $\ell(\mathcal{P})$ be the intersection of all
$\lambda$-systems containing $\mathcal{P}$, itself a $\lambda$-system. For
$A \in \ell(\mathcal{P})$ define
$\mathcal{L}_A = \{B : A \cap B \in \ell(\mathcal{P})\}$. This is a
$\lambda$-system. It contains $\Omega$, since $A \cap \Omega = A$. It is closed
under countable disjoint unions, since $A \cap \bigcup_i B_i =
\bigcup_i (A \cap B_i)$ is again disjoint. For complements, write

$$A \cap B^c = \big(A^c \cup (A \cap B)\big)^c$$

where $A^c$ and $A \cap B$ are disjoint members of $\ell(\mathcal{P})$ when
$B \in \mathcal{L}_A$. Their union is a member, and so is its complement.

For $A \in \mathcal{P}$, the $\pi$-property gives
$\mathcal{P} \subseteq \mathcal{L}_A$, so minimality gives
$\ell(\mathcal{P}) \subseteq \mathcal{L}_A$. In words, $A \cap B \in
\ell(\mathcal{P})$ whenever $A \in \mathcal{P}$ and $B \in \ell(\mathcal{P})$.
Read the same statement the other way round: for $B \in \ell(\mathcal{P})$,
$\mathcal{P} \subseteq \mathcal{L}_B$, and minimality again gives
$\ell(\mathcal{P}) \subseteq \mathcal{L}_B$. So $\ell(\mathcal{P})$ is closed
under intersection. By step 1 it is a $\sigma$-field containing
$\mathcal{P}$, so $\sigma(\mathcal{P}) \subseteq \ell(\mathcal{P}) \subseteq
\mathcal{L}$. $\blacksquare$

**Corollary.** Two probability measures that agree on a $\pi$-system
$\mathcal{P}$ agree on $\sigma(\mathcal{P})$. The sets where they agree
contain $\Omega$, are closed under complements because both measures give
$\Omega$ mass 1, and are closed under countable disjoint unions by countable
additivity. That is a $\lambda$-system containing $\mathcal{P}$.

**The $\pi$-condition cannot be dropped.** On $\Omega = \{1, 2, 3, 4\}$ take
$\mathcal{C} = \{\{1,2\}, \{1,3\}\}$, which is not closed under intersection.
It generates the power set, since $\{1\} = \{1,2\} \cap \{1,3\}$ and the other
singletons follow by differences and complements. Let $P_1$ be uniform and let
$P_2$ put mass $1/2$ on each of $1$ and $4$. Both give each set in
$\mathcal{C}$ probability $1/2$. They disagree on $\{1\}$, with $1/4$ against
$1/2$.

For finite measures that are not probabilities, the corollary needs equal
total mass. Include $\Omega$ in the $\pi$-system, or check it separately.

## Carathéodory's construction and why length is countably additive

The core tier stated the extension theorem. Here is the construction with the
steps that carry weight proved, in the probability case where
$\sigma$-finiteness is automatic.

Let $\mathcal{A}_0$ be a field on $\Omega$ and $\mu$ a countably additive set
function on $\mathcal{A}_0$ with $\mu(\Omega) = 1$. Define the **outer
measure** of any $E \subseteq \Omega$ by covering it:

$$\mu^*(E) = \inf\Big\{ \sum_{i=1}^{\infty} \mu(A_i) : A_i \in \mathcal{A}_0, \ E \subseteq \bigcup_i A_i \Big\}$$

**(a) $\mu^*$ is countably subadditive.** Given $E_1, E_2, \dots$ and
$\varepsilon > 0$, cover each $E_n$ with total cost at most
$\mu^*(E_n) + \varepsilon 2^{-n}$. The union of all those covers covers
$\bigcup_n E_n$ at cost at most $\sum_n \mu^*(E_n) + \varepsilon$.

**(b) $\mu^* = \mu$ on $\mathcal{A}_0$.** The bound $\mu^*(A) \le \mu(A)$
comes from covering $A$ by itself. For the reverse, suppose
$A \subseteq \bigcup_i A_i$. The sets
$B_i = A \cap A_i \setminus (A_1 \cup \cdots \cup A_{i-1})$ lie in
$\mathcal{A}_0$, are disjoint, and have union $A$. Countable additivity **on
the field** gives $\mu(A) = \sum_i \mu(B_i) \le \sum_i \mu(A_i)$. This is the
only step that uses countable additivity of $\mu$, and without it the
construction produces something that disagrees with $\mu$.

**(c) The Carathéodory-measurable sets form a $\sigma$-field carrying a
measure.** Call $E$ measurable if $\mu^*(T) = \mu^*(T \cap E) + \mu^*(T \cap
E^c)$ for every test set $T$. Every $A \in \mathcal{A}_0$ is measurable: a
cover $\{A_i\}$ of $T$ splits into covers $\{A_i \cap A\}$ of $T \cap A$ and
$\{A_i \cap A^c\}$ of $T \cap A^c$, whose costs add to the cost of the
original cover, so $\mu^*(T \cap A) + \mu^*(T \cap A^c) \le \mu^*(T)$.
Subadditivity gives the other inequality. Closure under complements is built
into the symmetric definition. For finite intersections, take measurable $E$
and $F$ and split twice:

$$\mu^*(T) = \mu^*(T \cap E \cap F) + \mu^*(T \cap E \cap F^c) + \mu^*(T \cap E^c)$$

The last two sets have union $T \cap (E \cap F)^c$, so subadditivity bounds
their sum below by $\mu^*(T \cap (E \cap F)^c)$, and $E \cap F$ passes the
test. For countable additivity, take disjoint measurable
$E_1, E_2, \dots$ with union $E$. Induction on the definition gives
$\mu^*(T \cap \bigcup_{i \le n} E_i) = \sum_{i \le n} \mu^*(T \cap E_i)$, so

$$\mu^*(T) \ge \sum_{i \le n} \mu^*(T \cap E_i) + \mu^*(T \cap E^c)$$

Let $n \to \infty$ and apply subadditivity to $T \cap E$: the right-hand side
is at least $\mu^*(T \cap E) + \mu^*(T \cap E^c)$. So $E$ is measurable, and
taking $T = E$ gives $\mu^*(E) = \sum_i \mu^*(E_i)$. The measurable sets
therefore form a field closed under countable disjoint unions, which is a
$\sigma$-field by step 1 of the π-λ proof. Uniqueness on
$\sigma(\mathcal{A}_0)$ is the π-λ corollary, since a field is a
$\pi$-system.

**The hard part for Lebesgue measure is (b).** On $(0, 1]$ let
$\mathcal{A}_0$ be the finite disjoint unions of intervals $(a, b]$, with
$\mu$ the total length. Finite additivity is bookkeeping. Countable
additivity reduces to the following lemma.

**Lemma.** If $(a, b] = \bigcup_{i=1}^{\infty} (a_i, b_i]$ with the pieces
disjoint, then $b - a = \sum_i (b_i - a_i)$.

For $\ge$, any finitely many of the pieces sit disjointly inside $(a, b]$, so
their lengths sum to at most $b - a$. Let the number of pieces grow. For $\le$,
fix $\varepsilon$ with $0 < \varepsilon < b - a$. The open intervals
$(a_i, b_i + \varepsilon 2^{-i})$ cover the compact set $[a + \varepsilon,
b]$, so finitely many of them do, by Heine-Borel. Finitely many intervals
covering an interval have total length at least its length, so

$$b - a - \varepsilon \le \sum_i \big(b_i - a_i + \varepsilon 2^{-i}\big) \le \sum_i (b_i - a_i) + \varepsilon$$

Let $\varepsilon \to 0$. $\blacksquare$

Compactness is the whole content, and it fails where the line has holes. On
the rationals $\mathbb{Q} \cap (0, 1]$ with the field of finite unions of
$(a, b] \cap \mathbb{Q}$, list the rationals as $q_1, q_2, \dots$ and cover
$q_n$ by $I_n = (q_n - \varepsilon 2^{-n}, q_n] \cap (0,1] \cap \mathbb{Q}$.
The disjointified pieces $I_n \setminus (I_1 \cup \cdots \cup I_{n-1})$ are
field members whose union is the whole space, with total length at most
$\varepsilon$, while the whole space has length 1. Length on this field is
finitely additive and not countably additive, so step (b) fails and no
extension exists.

**Two more counterexamples, one per hypothesis.**

- *Finite additivity on the field is not enough.* On $\Omega = \mathbb{N}$ let
  $\mathcal{A}_0$ be the finite and cofinite sets, with $\mu = 0$ on finite
  sets and $\mu = 1$ on cofinite ones. Two disjoint sets cannot both be
  cofinite, so $\mu$ is finitely additive. But $\mathbb{N} = \bigcup_n \{n\}$
  gives $1 \ne \sum_n 0$. The generated $\sigma$-field is the power set, and
  no countably additive extension exists.
- *Uniqueness needs $\sigma$-finiteness.* On $\Omega = \mathbb{Q}$ take the
  field generated by the sets $(a, b] \cap \mathbb{Q}$. Every nonempty member
  is infinite. Counting measure and twice counting measure both give every
  nonempty member the value $\infty$ and agree on the field. The generated
  $\sigma$-field contains every singleton, as a countable intersection of such
  sets, and there the two measures give 1 and 2. The field has no countable
  cover by sets of finite measure, which is exactly the hypothesis that fails.

## What the Vitali argument does and does not show

The core tier's Vitali argument proves a precise statement: there is no
countably additive $\mu$ on all subsets of $[0, 1)$ with $\mu([0,1)) = 1$ that
is invariant under translation modulo 1. It is worth being exact about which
hypotheses the contradiction used, because each one can be traded away.

**Countable additivity plus invariance is the obstruction, not the power set
alone.** The point mass $\delta_0$ is defined and countably additive on every
subset of $[0, 1)$. It fails translation invariance, and nothing else. So the
statement "no probability can be defined on all subsets" is false as it
stands. The correct statement needs a condition that rules out atoms.

**Removing invariance but keeping diffuseness.** Banach and Kuratowski showed
in 1929 that, under the continuum hypothesis, no countably additive
probability on all subsets of $[0, 1]$ gives every singleton measure 0. Ulam
extended the analysis the following year, tying the question to large
cardinals. Existence of a diffuse probability on the full power set is
therefore not provable from the usual axioms, and Solovay showed in 1971 that
it is consistent if a measurable cardinal is.

**Removing countable additivity.** Banach proved in 1923 that length extends
to a finitely additive, translation-invariant function on all bounded subsets
of the line, and the same holds in the plane. In three dimensions the
Banach-Tarski paradox rules this out even for finitely additive measures
invariant under rotations as well as translations. Finite additivity is weak
enough to survive on the power set in low dimensions, which is one more
reason the axioms insist on countable additivity: it is what the rest of the
theory needs, and it is also what forces a restricted event space.

**Removing choice.** The construction of $V$ picks one point from each of
uncountably many classes and uses the axiom of choice. Solovay showed in 1970
that, if an inaccessible cardinal is consistent, so is set theory with only
dependent choice in which every subset of the reals is Lebesgue measurable.
Non-measurable sets are a consequence of full choice, not of analysis. For
statistics none of this changes practice. Every set you can write down by a
countable sequence of operations on intervals is Borel, and working on the
Borel sets costs nothing.

**Why invariance mod 1 holds for Lebesgue measure.** The contradiction uses
$\mu(V + q \bmod 1) = \mu(V)$. For Lebesgue measure this follows by cutting a
set $A \subseteq [0,1)$ into $A \cap [0, 1 - q)$, which shifts to the right,
and $A \cap [1 - q, 1)$, which shifts and wraps. Each piece keeps its measure
under an ordinary translation, and the images are disjoint.

## Borel-Cantelli at work: long runs of heads

The two lemmas are most useful together, with the second applied to
carefully chosen independent blocks. Here is a complete instance.

Toss a fair coin forever. Let $\ell_n$ be the length of the run of heads
starting at toss $n$, so $\ell_n = 0$ if toss $n$ is tails. Then
$P(\ell_n \ge r) = 2^{-r}$.

**Theorem.** With probability 1, $\limsup_{n \to \infty} \ell_n / \log_2 n = 1$.

**The upper bound uses the first lemma only.** Fix $\varepsilon > 0$ and let
$A_n = \{\ell_n \ge (1 + \varepsilon) \log_2 n\}$. Then $P(A_n) \le
n^{-(1+\varepsilon)}$, which is summable. So only finitely many $A_n$ occur,
and $\limsup \ell_n / \log_2 n \le 1 + \varepsilon$. Intersect over rational
$\varepsilon$ to get $\le 1$. The events $A_n$ overlap heavily, since a long
run starting at $n$ usually means a long run starting at $n + 1$, and the
first lemma does not care.

**The lower bound uses independence inside blocks.** Fix
$\varepsilon \in (0,1)$. Block $k$ is the tosses $2^k \le n < 2^{k+1}$. Put
$m_k = \lceil (1 - \varepsilon) k \rceil$ and cut block $k$ into
$w_k = \lfloor 2^k / m_k \rfloor$ disjoint windows of $m_k$ tosses. Let $E_k$
be the event that no window in block $k$ is all heads. The windows use
disjoint tosses, so they are independent, and

$$P(E_k) = (1 - 2^{-m_k})^{w_k} \le \exp(-w_k 2^{-m_k})$$

using $1 - x \le e^{-x}$. Since $2^{-m_k} \ge 2^{-(1-\varepsilon)k - 1}$ and
$w_k \ge 2^k / (2 m_k)$ for large $k$, the exponent is at least a constant
times $2^{\varepsilon k} / k$, and $\sum_k P(E_k) < \infty$. The first lemma,
applied to the $E_k$, says that almost surely every block from some point on
contains an all-heads window. Such a window starts at some $n < 2^{k+1}$ with
$\ell_n \ge m_k \ge (1 - \varepsilon) k > (1 - \varepsilon)(\log_2 n - 1)$.
This happens for infinitely many $n$, so $\limsup \ell_n / \log_2 n \ge 1 -
\varepsilon$. $\blacksquare$

Two remarks make the example worth keeping. The lower bound never used the
second lemma as stated. It used independence to compute a product, then
applied the first lemma to the complements, which is the same mechanism as
the core tier's proof of the second lemma with the bookkeeping made
explicit. And before any of this, the zero-one law already told you the
answer was a constant: $\ell_n$ depends only on tosses from $n$ onwards, so
$\limsup \ell_n / \log_2 n$ is measurable with respect to the tail
$\sigma$-field and is almost surely equal to some constant in $[0, \infty]$.
The two bounds identify the constant.

The finite-sample picture matches. In $10^6$ fair tosses, $\log_2 10^6
\approx 19.9$, and in repeated simulations the longest run is typically between
17 and 22, with median 19. The longest run in $n$ tosses grows like
$\log_2 n$, and its fluctuations around that value stay of order one as $n$
grows.

## Measurable maps: checking, composing, and constructing

The core tier defined a random variable as a measurable map. Four short
lemmas make that definition usable.

**Lemma 1: checking measurability on a generating class.** $X : \Omega \to
\mathbb{R}$ is measurable if $\{X \le x\} \in \mathcal{F}$ for every $x$.
*Proof.* The collection $\mathcal{G} = \{B : X^{-1}(B) \in \mathcal{F}\}$ is a
$\sigma$-field, because preimages commute with complements and countable
unions. It contains every $(-\infty, x]$, which generate
$\mathcal{B}(\mathbb{R})$, so it contains $\mathcal{B}(\mathbb{R})$.
$\blacksquare$ This "good sets" argument is the everyday tool. Measurability
of $X + Y$, of $XY$, and of $g(X)$ for Borel $g$ all follow from it.

**Lemma 2: the law is a probability measure, fixed by its distribution
function.** $P_X(B) = P(X^{-1}(B))$ is countably additive because preimages of
disjoint sets are disjoint. The half-lines $(-\infty, x]$ form a $\pi$-system,
so by the π-λ corollary two laws with the same distribution function are
equal.

**Lemma 3: countable operations are safe, uncountable ones are not.** For
measurable $X_1, X_2, \dots$, the map $\sup_n X_n$ is measurable, since
$\{\sup_n X_n \le x\} = \bigcap_n \{X_n \le x\}$. The countability is
essential. On $([0, 1], \mathcal{B}, \text{Lebesgue})$ let $N$ be any
non-Borel set, and for $t \in [0,1]$ let $X_t = \mathbf{1}\{\omega = t\}$.
Each $X_t$ is the indicator of a single point, hence measurable. But
$\sup_{t \in N} X_t = \mathbf{1}_N$, which is not. Suprema over uncountable
index sets appear in every uniform convergence argument, which is why
empirical process theory insists on separability or countable reductions.

**Lemma 4: every distribution function is the law of some random variable.**
Let $F$ be non-decreasing and right-continuous with limits 0 and 1 at
$\mp\infty$. On $((0,1), \mathcal{B}, \text{Lebesgue})$ define
$X(u) = \inf\{x : F(x) \ge u\}$, which is finite for $u \in (0, 1)$ because of
the limits. *Claim:* $X(u) \le x$ if and only if $u \le F(x)$. If $u \le F(x)$
then $x$ belongs to the set whose infimum is $X(u)$, so $X(u) \le x$.
Conversely, points $y_n \downarrow X(u)$ with $F(y_n) \ge u$ exist, and
right-continuity gives $F(X(u)) \ge u$. Monotonicity then gives $F(x) \ge u$
for every $x \ge X(u)$. So $P(X \le x) = \text{Lebesgue}\{u : u \le F(x)\} =
F(x)$. $\blacksquare$

Lemma 4 closes a loop. The existence of a random variable with any prescribed
distribution reduces to the existence of Lebesgue measure on $(0,1)$, which is
the Carathéodory construction and the compactness lemma earlier on this page.
It is also how software generates non-uniform random numbers: apply the
quantile function to a uniform draw. For the joint laws of
[Several variables at once](/book/10-several-variables-at-once) and for
infinite sequences, the same role is played by Kolmogorov's extension
theorem, which builds a measure on $\mathbb{R}^\infty$ from consistent
finite-dimensional laws, again by extension from a field of cylinder sets.

## Further reading

- [Durrett, Probability: Theory and Examples](https://services.math.duke.edu/~rtd/PTE/PTE5_011119.pdf),
  chapter 1 and section 2.3. The standard graduate text. Its appendix proves
  the Carathéodory theorem in full, and section 2.3 has the head-runs
  example and many more Borel-Cantelli applications.
- [Norris, Probability and Measure](http://www.statslab.cam.ac.uk/~james/Lectures/pm.pdf).
  Cambridge Part II notes that prove Dynkin's lemma, Carathéodory's theorem,
  and the construction of Lebesgue measure in a compact, exam-oriented form.
- [Tao, An Introduction to Measure Theory](https://terrytao.files.wordpress.com/2012/12/gsm-126-tao5-measure-book.pdf),
  chapter 1. Builds Lebesgue measure from Jordan measure and outer measure
  with unusual care about why each step is needed, including the
  non-measurable set.
- [Kolmogorov, Foundations of the Theory of Probability](https://www.york.ac.uk/depts/maths/histstat/kolmogorov_foundations.pdf),
  chapters 2 and 3. The original statement of the extension theorem for
  probability and the construction of measures on infinite products.
