---
title: Probability as a measure
subtitle: The structure that survives an uncountable sample space
notes: |
  The undergraduate axioms never asked whether they can be satisfied on every
  subset of a sample space. Today we find that they can't, build the
  structure that replaces "every subset", and prove the tools the rest of
  the course stands on.
---

# Introduction

Can every subset of a sample space be an event?

Note:
We open with a question every simulation quietly answers, then set out what
the audience brings and where the session goes.

### Every simulation draws from Uniform(0,1) {#hook}

- Monte Carlo, A/B simulators, and samplers all start from a uniform draw on $[0,1]$
- Its probability should be **length**: $P([a,b]) = b - a$
- Length shouldn't change when a set is shifted

> [!QUESTION] Surely we can give every subset of $[0,1]$ its "length"?
> No. With countable additivity and shift invariance, some subsets can't be
> measured at all. The Vitali set proves it, and σ-fields are the fix.

Note:
Everyone here has called a uniform random number generator. The implicit
model is that the probability of landing in a set is its length. The
surprise of this session is that this model can't be defined on every subset.
The reason is a genuine limit on what probability can mean, and the fix
shapes every definition in the rest of the course.

### What you already know {#what-you-know video=setup book=s-what-you-already-know}

- The three axioms: $P(A) \ge 0$, $P(S) = 1$, countable additivity
- The complement rule, the addition rule, and Boole's inequality follow
- Countable additivity makes continuity along monotone sequences provable
- $P(A) = |A|/|S|$ is one probability function among many

Note:
These are the undergraduate results in four lines. On a finite or countable
sample space, the axioms can always be satisfied on every subset: assign
masses to points and add. The question today is what happens on an
uncountable space. Keep Boole's inequality in mind; it powers Borel-Cantelli
later.

### Three questions, six steps {#roadmap}

Can every subset be measured? How do you build a measure? What is a random
variable, formally?

```mermaid
flowchart LR
  A["σ-fields"] --> B["Vitali: a limit"]
  B --> C["Extension and uniqueness"]
  C --> D["Random variables"]
  D --> E["Borel-Cantelli and 0-1 law"]
  E --> F["Where conditions bite"]
```

Note:
These are the three questions. We set up the language of sigma-fields, show
with the Vitali set why the language is necessary, then build measures by
extension and prove they're unique. With measures in hand, random variables
become measurable maps. We finish with Borel-Cantelli and Kolmogorov's
zero-one law, the first theorems about infinitely many events, and close
with the hypotheses that do the real work.

# Measurable spaces

Restrict which subsets count as events.

Note:
This section introduces the vocabulary. Its justification arrives in the next
section, so ask the audience to hold the question "why restrict?" for a few
slides.

### σ-fields {#sigma-field video=sigma-field book=s-sample-spaces-sigma-fields-and-measurable-spaces}

A **σ-field** $\mathcal{F}$ on $\Omega$ is a collection of subsets with:

1. $\Omega \in \mathcal{F}$
2. $A \in \mathcal{F} \Rightarrow A^c \in \mathcal{F}$
3. $A_1, A_2, \dots \in \mathcal{F} \Rightarrow \bigcup_i A_i \in \mathcal{F}$

$(\Omega, \mathcal{F})$ is a **measurable space**. Only sets in $\mathcal{F}$
are events.

Note:
The three closure conditions match the three things we do with events: talk
about everything, negate, and take countable unions. Countable intersections
come for free by De Morgan. Stress that being an event is now a property a
set has or lacks. That is the conceptual shift of this tier.

### Probability spaces {#probability-space video=sigma-field book=s-sample-spaces-sigma-fields-and-measurable-spaces}

- A **probability measure** $P : \mathcal{F} \to [0,1]$ obeys the three axioms on $\mathcal{F}$
- $(\Omega, \mathcal{F}, P)$ is a **probability space**
- On a finite or countable $\Omega$, take $\mathcal{F} = 2^\Omega$: nothing is lost

> [!QUESTION] Why not always use the power set?
> On countable spaces you can. On $[0,1]$ the measure you want can't live
> there, as the next section shows.

Note:
The triple is the formal object every later chapter assumes. On discrete
spaces the sigma-field is invisible, because the power set works. The
restriction only bites on uncountable spaces, which is where continuous
distributions live. So this machinery is the price of having densities.

### The Borel σ-field {#borel book=s-sample-spaces-sigma-fields-and-measurable-spaces}

- $\mathcal{B}(\mathbb{R})$: the smallest σ-field containing every open interval
- Contains every set built from intervals by countably many operations
- Far smaller than the power set of $\mathbb{R}$

> [!KEY]
> The gap between $\mathcal{B}(\mathbb{R})$ and the power set is where
> non-measurable sets live.

Note:
The Borel sets are the standard event space for a real-valued outcome. Every
set a statistician writes down is Borel: intervals, their countable unions,
complements, limits. The power set is much larger, and the extra sets are
exactly the ones the next section shows we can't measure.

# Why you cannot measure every subset

The Vitali argument.

Note:
Here is the justification for restricting events. The argument is short,
and every step is worth seeing.

### The setup {#vitali-setup video=vitali book=s-why-you-cannot-measure-every-subset}

Take $S = [0,1)$ with addition modulo 1, like a clock face. Seek $\mu$ on
**every** subset with:

- The three axioms, including countable additivity
- **Translation invariance**: $\mu(A + t \bmod 1) = \mu(A)$ for every $t$

$\mu([a,b)) = b - a$ would satisfy both on intervals.

Note:
State the target precisely. We want a set function on the full power set,
countably additive, and unchanged by shifts. Length is the motivating
example. Wrapping modulo one keeps shifted sets inside the interval, so
invariance makes sense for every shift.

### The Vitali set {#vitali-set video=vitali book=s-why-you-cannot-measure-every-subset}

```mermaid
flowchart LR
  R["x ∼ y if x − y ∈ ℚ"] --> C["Equivalence classes"]
  C --> V["V: one point per class, by choice"]
  V --> S["Shifts V + q, q ∈ ℚ ∩ [0,1)"]
```

- The shifts are pairwise disjoint
- Their union is all of $[0,1)$

Note:
Group points by whether they differ by a rational. Use the axiom of choice to
pick one representative from each class: that's V. Two different rational
shifts can't share a point, or their representatives would be in the same
class. Every point is a rational shift of its representative, so the shifts
cover everything. Countably many disjoint pieces, covering the interval.

### The contradiction {#vitali-contradiction video=vitali book=s-why-you-cannot-measure-every-subset}

Countable additivity and invariance give:

$$1 = \mu([0,1)) = \sum_{q} \mu(V + q) = \sum_{q} \mu(V)$$

- $\mu(V) = 0$: the sum is 0
- $\mu(V) > 0$: the sum is $\infty$

No such $\mu$ exists on every subset.

Note:
Countably many copies of one number can't sum to one. Zero gives zero;
anything positive gives infinity. So the assumptions are contradictory. The
fix is to drop the power set: define the measure on a sigma-field that
excludes V, such as the Borel sets or their completion. Lebesgue measure is
length on that sigma-field.

### What Vitali does and doesn't show {#vitali-scope book=d-what-the-vitali-argument-does-and-does-not-show}

- $\delta_0$ is countably additive on every subset: invariance is what fails
- Drop countable additivity: Banach found a finitely additive invariant extension to bounded sets of the line
- Drop full choice: Solovay's model has every set of reals measurable

> [!QUESTION] Does any of this change statistical practice?
> No. Every set you can write down from intervals is Borel, and working on
> Borel sets costs nothing.

Note:
Be precise about the hypotheses. "No probability on all subsets" is false: a
point mass works. The obstruction is countable additivity plus invariance.
Each hypothesis can be traded away, and the set-theory results show how
delicate the boundary is. For practice the message is reassuring: the Borel
sets contain everything you'll ever compute with.

# Building a measure

Specify on a small class, extend, and prove uniqueness.

Note:
A sigma-field is too large to specify a measure on directly. This section
shows how to start small and extend, and why the extension is unique.

## Extension

### Carathéodory's extension theorem {#extension video=extension book=s-building-a-measure-extension-and-uniqueness}

- A **field** has the σ-field closure conditions for **finite** unions only
- **Theorem**: a countably additive $\mu$ on a field $\mathcal{A}_0$ extends to a measure on $\sigma(\mathcal{A}_0)$
- The extension is unique when $\mu$ is σ-finite

> [!QUESTION] Why not define the measure on the σ-field directly?
> You can't list its sets. Finite unions of intervals you can list, and their
> lengths you can write down.

Note:
For Lebesgue measure, the field is finite disjoint unions of half-open
intervals, and the set function is total length. That's something you can
write down. The theorem does the hard work of extending to every Borel set.
For probability measures, sigma-finiteness is automatic, since the total
mass is one.

### The construction in four steps {#construction book=d-carath-odory-s-construction-and-why-length-is-countably-additive}

The construction runs through an outer measure:

```mermaid
flowchart LR
  A["μ on field 𝒜₀"] --> B["Outer measure μ* by covers"]
  B --> C["Carathéodory-measurable sets"]
  C --> D["σ-field with a measure"]
```

$$\mu^*(E) = \inf\Big\{\textstyle\sum_i \mu(A_i) : A_i \in \mathcal{A}_0,\ E \subseteq \bigcup_i A_i\Big\}$$

Note:
Outer measure is the cheapest countable cover by field sets. It's defined on
every subset, but only countably subadditive. Restrict to sets that split
every test set additively: those form a sigma-field, and outer measure is
countably additive there. The step that uses countable additivity on the
field is showing outer measure agrees with mu on the field itself.

### Why length is countably additive {#compactness book=d-carath-odory-s-construction-and-why-length-is-countably-additive}

**Lemma.** If $(a,b] = \bigcup_i (a_i, b_i]$ disjointly, then $b - a = \sum_i (b_i - a_i)$.

- $\ge$: finitely many pieces fit inside $(a,b]$
- $\le$: enlarge each piece by $\varepsilon 2^{-i}$; Heine-Borel gives a finite subcover of $[a+\varepsilon, b]$

> [!QUESTION] What if the space has holes?
> On $\mathbb{Q} \cap (0,1]$ the rationals can be covered by pieces of total
> length $\varepsilon$. Length there is not countably additive.

Note:
This lemma is where the real line's completeness enters. Compactness is the
whole content: without it, as on the rationals, you can cover everything
with arbitrarily small total length, and no extension exists. So Lebesgue
measure exists because closed bounded intervals are compact.

## Uniqueness

### The π-λ theorem {#pi-lambda video=pi-lambda book=s-building-a-measure-extension-and-uniqueness}

- **π-system**: closed under finite intersections
- **λ-system**: contains $\Omega$, closed under complements and countable disjoint unions
- **Theorem (Dynkin)**: π-system $\mathcal{P} \subseteq$ λ-system $\mathcal{L}$ implies $\sigma(\mathcal{P}) \subseteq \mathcal{L}$

**Proof idea.** A class that is both π and λ is a σ-field; the smallest
λ-system containing $\mathcal{P}$ is a π-system.

Note:
The theorem splits the sigma-field conditions into two easier halves.
Intersections come from the generating class; complements and disjoint
unions come from the property you want to prove. The full proof is half a
page, and its pattern, "the good sets form a
lambda-system", recurs everywhere.

### Uniqueness, and the CDF determines the law {#uniqueness video=pi-lambda book=s-building-a-measure-extension-and-uniqueness}

- Sets where $P_1 = P_2$ form a λ-system
- Agreement on a generating π-system gives agreement on $\sigma(\mathcal{P})$
- $\{(-\infty, x]\}$ is a π-system generating $\mathcal{B}(\mathbb{R})$

> [!QUESTION] Is the π condition needed?
> Yes. On $\{1,2,3,4\}$, uniform and mass $\tfrac12$ on each of 1 and 4 agree
> on $\{1,2\}$ and $\{1,3\}$, but not on $\{1\}$.

Note:
This is why a distribution function pins down a distribution. Two laws with
the same distribution function agree on half-lines, which are closed under
intersection and generate the Borel sets. The counterexample shows the
intersection condition is essential: the two sets generate the power set,
but they aren't closed under intersection.

# Random variables

Measurable maps and their laws.

Note:
With probability spaces built, we can say precisely what a random variable
is, and why every later chapter works with its law rather than with omega.

### Random variables as measurable maps {#random-variables video=random-variables book=s-random-variables-as-measurable-maps}

$X : \Omega \to \mathbb{R}$ with $X^{-1}(B) \in \mathcal{F}$ for every Borel $B$.

```mermaid
flowchart LR
  O["(Ω, 𝓕, P)"] -->|X| R["(ℝ, 𝓑(ℝ), P_X)"]
```

$$P_X(B) = P\big(X^{-1}(B)\big)$$

Note:
Measurability is what makes P of X in B meaningful: it means P of the
preimage, and the preimage has to be an event. The induced law is the
pushforward of P. Every later chapter on distributions works with this law
on the real line, not with the underlying sample space, which usually stays
unnamed.

### Checking and constructing random variables {#measurable-maps book=d-measurable-maps-checking-composing-and-constructing}

- **Check**: $\{X \le x\} \in \mathcal{F}$ for all $x$ suffices
- **Countable** sups of random variables are measurable; uncountable ones need not be
- **Construct**: for any CDF $F$, $X(u) = \inf\{x : F(x) \ge u\}$ on Uniform(0,1) has CDF $F$

> [!QUESTION] How does software sample from an arbitrary distribution?
> Exactly this: apply the quantile function to a uniform draw. Existence of
> every law reduces to Lebesgue measure on $(0,1)$.

Note:
These three lemmas make the definition usable. The good-sets argument
reduces measurability to half-lines. The uncountable supremum is the warning
that resurfaces in empirical process theory. And the quantile construction
closes the loop with the hook: every distribution comes from the uniform draw
we started with.

# Borel-Cantelli and the zero-one law

Theorems about infinitely many events.

Note:
The last content section asks how often a sequence of events happens. The
answers are sharp: never after a point, infinitely often, or a probability
that must be zero or one.

### Borel-Cantelli, first half {#bc-one video=bc-one book=s-borel-cantelli-and-kolmogorov-s-zero-one-law}

$\limsup A_n$: infinitely many $A_n$ occur. If $\sum_n P(A_n) < \infty$, then $P(\limsup A_n) = 0$.

```mermaid
xychart-beta
  title "Partial sums: Σ 1/n² converges, Σ 1/n diverges"
  x-axis "N" [1, 2, 5, 10, 20, 50, 100, 200]
  y-axis "Partial sum" 0 --> 6
  line [1, 1.25, 1.464, 1.55, 1.596, 1.625, 1.635, 1.64]
  line [1, 1.5, 2.283, 2.929, 3.598, 4.499, 5.187, 5.878]
```

Note:
The proof is Boole's inequality on the tail union: its probability is at
most the tail sum, which goes to zero. No independence needed. The chart
shows the dividing line. Events with probabilities one over n squared happen
finitely often. With one over n the first half is silent, and the second half
takes over.

### Borel-Cantelli, second half {#bc-two video=bc-two book=s-borel-cantelli-and-kolmogorov-s-zero-one-law}

If the $A_n$ are **independent** and $\sum_n P(A_n) = \infty$, then $P(\limsup A_n) = 1$.

$$P\Big(\bigcap_{n=N}^{M} A_n^c\Big) = \prod_{n=N}^{M} \big(1 - P(A_n)\big) \le e^{-\sum_{n=N}^{M} P(A_n)} \to 0$$

> [!QUESTION] Is a divergent sum alone enough?
> No. Take every $A_n = A$ with $P(A) = \tfrac12$: the sum diverges, but
> $P(\limsup A_n) = \tfrac12$.

Note:
Independence lets the probability that none occur in a block factor into a
product. The bound one minus x at most e to the minus x, with a divergent
sum, drives it to zero for every starting point N. The counterexample is the
one to remember: a single repeated event has a divergent sum and still
happens with probability one half.

### Kolmogorov's zero-one law {#zero-one video=zero-one book=s-borel-cantelli-and-kolmogorov-s-zero-one-law}

For independent $X_1, X_2, \dots$, the tail σ-field is
$\mathcal{T} = \bigcap_n \sigma(X_n, X_{n+1}, \dots)$.

- **Theorem**: $P(A) \in \{0, 1\}$ for every $A \in \mathcal{T}$
- **Proof idea**: $\mathcal{T}$ is independent of $\sigma(X_1, \dots, X_n)$ for all $n$, so by π-λ independent of itself

$$P(A) = P(A \cap A) = P(A)^2$$

Note:
Tail events don't depend on any finite initial stretch of the sequence. The
proof shows the tail is independent of itself, using the pi-lambda theorem
to pass from finite stretches to the generated sigma-field. An event
independent of itself has probability zero or one. That is why "the sample
average converges" is all or nothing, before any calculation says which.

### At work: long runs of heads {#long-runs book=d-borel-cantelli-at-work-long-runs-of-heads}

$\ell_n$ = run of heads starting at toss $n$, so $P(\ell_n \ge r) = 2^{-r}$.

$$\limsup_{n \to \infty} \frac{\ell_n}{\log_2 n} = 1 \quad \text{almost surely}$$

- Upper bound: first half, since $\sum_n n^{-(1+\varepsilon)} < \infty$
- Lower bound: independent disjoint windows inside blocks $[2^k, 2^{k+1})$
- In $10^6$ tosses, $\log_2 10^6 \approx 19.9$; the longest run is typically 17 to 22

Note:
This example uses everything at once. The zero-one law says the limsup is a
constant. The first half gives the upper bound even though the events overlap
heavily. The lower bound uses independence across disjoint windows. In
practice, streak detectors in monitoring need this: a long streak of
failures is expected at the scale of log base two of n.

# Where the conditions bite

Three hypotheses that are load-bearing.

Note:
We close the content by naming the hypotheses that do real work and showing
each one failing.

### Independence and σ-finiteness {#conditions video=conditions book=s-where-the-conditions-bite}

- **Second Borel-Cantelli half needs independence**: verify it, don't assume divergence suffices
- **Uniqueness needs σ-finiteness**: on $\mathbb{Q}$, counting measure and twice counting measure agree on the field from $(a,b] \cap \mathbb{Q}$, both $\infty$
- A singleton gets 1 from one and 2 from the other

> [!TIP]
> Every measure in this course is σ-finite, but it's a hypothesis, not a theorem.

Note:
For the second Borel-Cantelli half, applications such as random walk returns
check independence explicitly. For uniqueness, the rationals example shows
two measures agreeing on every nonempty field set, all infinite, yet
disagreeing on singletons. Lebesgue measure and every density or mass
function are sigma-finite, so this is a standing assumption in this course.

### Measurability is a real constraint {#measurability-bites video=conditions book=s-where-the-conditions-bite}

- Countable operations on measurable functions stay measurable
- A supremum over an **uncountable** family need not be
- Example: $X_t = \mathbf{1}\{\omega = t\}$, $\sup_{t \in N} X_t = \mathbf{1}_N$ for non-Borel $N$

> [!QUESTION] Where does this bite in statistics?
> In uniform convergence over a function class. Empirical process theory uses
> outer measures and separability to manage it.

Note:
Each indicator of a single point is measurable, but the supremum over a
non-Borel index set is the indicator of that set, which isn't. Suprema over
uncountable families appear in every uniform law of large numbers, which is
why later chapters assume separability or reduce to countable families.

# Summary

The framework, its theorems, and what comes next.

Note:
Four slides to tie the framework together.

### Key ideas {#key-ideas}

- Events form a σ-field, because invariant length can't measure every subset of $[0,1]$
- Carathéodory extends a measure from a field; π-λ makes it unique
- A random variable is a measurable map; its law is the pushforward $P_X$
- Borel-Cantelli and the zero-one law govern infinitely many events

Note:
The arc of the day: Vitali forces a restricted event space, extension builds
measures on it, and pi-lambda pins them down. Random variables are maps that
respect the structure. Borel-Cantelli and the zero-one law are the first
payoffs, and they return in the strong law of large numbers.

### Theorems to remember {#theorems book=s-building-a-measure-extension-and-uniqueness}

Each theorem needs one key hypothesis:

| Theorem | Conclusion | Needs |
|---|---|---|
| Vitali | No invariant $\mu$ on $2^{[0,1)}$ | Countable additivity |
| Carathéodory | Extension to $\sigma(\mathcal{A}_0)$ | Countable additivity on the field |
| π-λ | Equal on $\sigma(\mathcal{P})$ | $\mathcal{P}$ closed under $\cap$ |
| Borel-Cantelli I | $P(\limsup A_n) = 0$ | $\sum P(A_n) < \infty$ |
| Borel-Cantelli II | $P(\limsup A_n) = 1$ | Independence, $\sum = \infty$ |
| Zero-one law | $P(A) \in \{0,1\}$ on $\mathcal{T}$ | Independence |

Note:
Here is the reference card. Read across each row and stress the right-hand
column: every theorem fails when its hypothesis is dropped, and we've seen a
counterexample for each one today.

### Which tool when {#which-tool}

Ask what you need to show:

```mermaid
flowchart TD
  Q["What do you need?"] --> A["Two laws are equal"]
  Q --> B["A measure exists"]
  Q --> C["Events occur finitely or infinitely often"]
  A --> A1["π-λ on a generating π-system"]
  B --> B1["Carathéodory from a field"]
  C --> C1["Borel-Cantelli: check Σ and independence"]
```

Note:
This is the decision guide. To show equality of laws, find a pi-system that
generates the sigma-field and check agreement there. To build a measure, start
on a field and extend. To control how often events occur, compute the sum,
and if it diverges, check independence before claiming the second half.

### What's next {#whats-next video=where-next book=s-stepping-up}

- Probabilities change the moment you learn something
- Next chapter: conditioning, $P(\cdot \mid B)$, and Bayes' rule
- $P(\cdot \mid B)$ is a probability measure, so today's theorems carry over

> [!QUESTION] What lies beyond one fixed measure?
> Research asks about sets of plausible measures, wagers instead of
> distributions, and whether a language model's probabilities even sum to one.

Note:
The next chapter fixes an event B and defines a new probability measure,
conditional on B. Everything proved today applies to it at once. Beyond this
course, foundations research refuses to fix a single measure, or asks the
measurability question for spaces like all strings a language model can
generate.
