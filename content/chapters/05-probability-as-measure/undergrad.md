---
tier: undergrad
minutes: 17
sources:
  - "Wackerly §2.3–2.9"
  - "Weiss ch. 4"
questions:
  - q: "Prove that P(A^c) = 1 - P(A) from the three axioms alone, without appealing to a counting argument."
    a: "A and A^c are disjoint and their union is the whole sample space S, since every outcome is either in A or not. Axiom 3 gives P(A ∪ A^c) = P(A) + P(A^c). Axiom 2 gives P(S) = 1, and A ∪ A^c = S, so P(A) + P(A^c) = 1. Rearranging gives P(A^c) = 1 - P(A). Nothing here used counting or equally likely outcomes, only the axioms and the definition of a complement."
  - q: "Why does Boole's inequality not require the events to be disjoint, while the axiom it generalises does?"
    a: "The third axiom states that disjoint events' probabilities add exactly, which is an equality that needs the disjointness to hold. Boole's inequality, P(union of A_i) ≤ sum of P(A_i), is an upper bound rather than an equality, and it holds for any events because you can always rewrite the union as a union of disjoint pieces (each event minus everything before it) whose probabilities sum to at most the original probabilities. The inequality survives the overlap; only the equality needs it absent."
  - q: "A class has 30 students. What is the probability that at least two share a birthday, ignoring leap years?"
    a: "Complement the event: compute the probability that all 30 birthdays are different, then subtract from 1. The number of ways to assign 30 different birthdays out of 365 days, in order, is 365 × 364 × ⋯ × 336, and the total number of ways to assign any birthdays is 365^30. The ratio works out to about 0.294, so P(at least one shared birthday) ≈ 1 − 0.294 = 0.706. With 30 people the chance of a shared birthday is above 70%, which is far higher than most people's intuition."
  - q: "State the continuity property of probability for an increasing sequence of events, and say what fails if you only have finite additivity."
    a: "If A_1 ⊆ A_2 ⊆ A_3 ⊆ ⋯ is an increasing sequence of events with union A, then P(A_n) → P(A) as n → ∞. The proof writes A as a disjoint union of the 'new' pieces B_1 = A_1, B_n = A_n \\ A_{n-1}, and applies countable additivity to get P(A) as the sum of the P(B_n), whose partial sums are exactly P(A_n). Without countable additivity, only finite unions of these pieces would be guaranteed to add correctly, and the infinite sum, and therefore the limit statement, would have no justification."
---

The school tier computed probabilities by counting equally likely outcomes,
and every rule it used, the complement rule, the addition rule, quietly
assumed a finite sample space where every outcome carries the same weight.
Neither restriction survives contact with a continuous measurement, a card
game with dependent draws, or an experiment repeated without a fixed limit.
This tier replaces the counting rule with three axioms general enough to cover
all of those cases, and rebuilds every result the school tier used as a
consequence of those axioms rather than of counting.

## What you already know

- A sample space $S$ is the set of every outcome a random experiment can
  produce, and an event is a subset of $S$.
- Two events are disjoint when they share no outcome, and their probabilities
  add.
- The complement $A^c$ of an event $A$ is everything in $S$ outside $A$.
- $P(A) = |A|/|S|$ when every outcome in a finite $S$ is equally likely.
- Relative frequency settles down toward a probability as the number of
  identical trials grows.

## The axioms of probability

A **probability function** $P$ assigns a real number to every event in a
sample space $S$, subject to three axioms.

1. $P(A) \ge 0$ for every event $A$.
2. $P(S) = 1$.
3. **Countable additivity.** For any sequence of pairwise disjoint events
   $A_1, A_2, A_3, \dots$,
   $$P\left(\bigcup_{i=1}^{\infty} A_i\right) = \sum_{i=1}^{\infty} P(A_i)$$

The school tier's third rule covered two disjoint events. This axiom covers a
countably infinite collection of them, and that extension is not a technical
nicety: without it, a probability defined on finite unions would say nothing
about the long-run behaviour of an experiment repeated forever, which is
exactly the setting the law of large numbers and the central limit theorem
live in, several chapters ahead.

Nothing here requires $S$ to be finite or the outcomes to be equally likely.
The counting rule $P(A) = |A|/|S|$ is one particular probability function,
valid on a finite $S$ with uniform weights, and it satisfies all three axioms.
It is a special case, not the definition.

## Basic consequences of the axioms

Every rule the school tier used follows from the three axioms by argument
alone.

**Complement.** $A$ and $A^c$ are disjoint with union $S$, so axioms 2 and 3
give $P(A) + P(A^c) = P(S) = 1$, hence $P(A^c) = 1 - P(A)$.

**Monotonicity.** If $A \subseteq B$, write $B$ as the disjoint union
$A \cup (B \setminus A)$. Axiom 3 gives
$P(B) = P(A) + P(B \setminus A) \ge P(A)$, since axiom 1 makes the second term
non-negative. A bigger event never has a smaller probability.

**The general addition rule.** For any two events,
$$P(A \cup B) = P(A) + P(B) - P(A \cap B)$$
The proof writes $A \cup B$ as the disjoint union of $A$, $B \setminus A$, and
notes $P(B) = P(A \cap B) + P(B \setminus A)$, then eliminates
$P(B \setminus A)$ between the two equations.

**Inclusion-exclusion for three events.**
$$P(A \cup B \cup C) = P(A) + P(B) + P(C) - P(A \cap B) - P(A \cap C) - P(B \cap C) + P(A \cap B \cap C)$$
Each pairwise overlap is subtracted once, and the triple overlap, removed three
times by the pairwise terms, is added back once to restore it.

**Boole's inequality.** For any events $A_1, \dots, A_n$,
$$P\left(\bigcup_{i=1}^{n} A_i\right) \le \sum_{i=1}^{n} P(A_i)$$
Rewrite the union as a disjoint union $B_1 = A_1$, $B_i = A_i \setminus
(A_1 \cup \dots \cup A_{i-1})$, apply axiom 3 to the $B_i$, and note each
$P(B_i) \le P(A_i)$ by monotonicity. Unlike the addition rule, this holds
whether or not the events overlap, because it is an inequality rather than an
exact accounting.

## Continuity of probability

For an increasing sequence of events $A_1 \subseteq A_2 \subseteq \cdots$ with
union $A$, countable additivity gives
$$\lim_{n \to \infty} P(A_n) = P(A)$$
Write $A$ as the disjoint union of $B_1 = A_1$ and $B_n = A_n \setminus
A_{n-1}$ for $n \ge 2$. The partial sums $\sum_{i=1}^{n} P(B_i)$ equal
$P(A_n)$, and axiom 3 says the full infinite sum equals $P(A)$, which is
exactly the statement that $P(A_n) \to P(A)$. The same argument run on
complements gives the matching result for a decreasing sequence. This is where
countable, rather than merely finite, additivity earns its keep: the limit
statement has no meaning without it.

## Counting for large or structured sample spaces

When outcomes are equally likely but too numerous to list, three counting
rules replace direct enumeration.

The **multiplication principle**: if a procedure has $k$ steps with $n_1,
n_2, \dots, n_k$ choices at each step, the total number of outcomes is
$n_1 \times n_2 \times \cdots \times n_k$.

A **permutation** counts orderings. The number of ways to arrange $r$ items
chosen from $n$ distinct items, order mattering, is
$$P_r^n = \frac{n!}{(n-r)!}$$

A **combination** counts selections where order does not matter, dividing the
permutation count by the $r!$ orderings of each selection:
$$\binom{n}{r} = \frac{n!}{r!(n-r)!}$$

## Assumptions and when they fail

- **Countable additivity is an axiom, not a derived fact.** Some
  finitely-additive-only set functions satisfy axioms 1 and 2 but fail axiom
  3, and they cannot support limit statements such as continuity of
  probability or the law of large numbers. The axiom is a choice about which
  set functions deserve the name "probability", made because the alternative
  is too weak for the rest of the subject.
- **Equally likely outcomes are a modelling assumption, not a default.** The
  counting formula $P(A) = |A|/|S|$ answers the question correctly only when
  the physical situation, a fair die, a well-shuffled deck, genuinely gives
  every outcome the same weight. Applying it to unequal outcomes, such as
  treating "at least one 6 in ten rolls" and "no 6 in ten rolls" as equally
  likely, produces a wrong answer with no warning that anything went wrong.
- **The events in Boole's inequality can be dependent.** The bound holds
  regardless of dependence, which is what makes it useful for controlling the
  probability of "something goes wrong somewhere" across many events at once,
  as later chapters on multiple testing use it.
- **Sampling without replacement breaks the multiplication principle's
  independence flavour.** Each draw changes the count available for the next,
  so permutations and combinations without replacement use shrinking factorial
  terms rather than a constant number of choices at every step.

## A worked example

The birthday problem asks: with $n$ people in a room, ignoring 29 February,
what is the probability at least two share a birthday?

Complementing is easier than counting shared birthdays directly. The number of
ways to assign $n$ distinct birthdays, in order, out of 365 days is
$365 \times 364 \times \cdots \times (365 - n + 1)$, and the number of ways to
assign any birthdays at all is $365^n$. So

$$P(\text{no shared birthday}) = \frac{365 \times 364 \times \cdots \times (365-n+1)}{365^n}$$

```python
import numpy as np

n = 30
days = 365
no_match = np.prod([(days - i) / days for i in range(n)])
p_shared = 1 - no_match
print(round(p_shared, 3))  # 0.706
```

With 30 people, the probability at least two share a birthday is about 0.706.
The result surprises most people because it counts pairs, and 30 people give
$\binom{30}{2} = 435$ pairs to compare, far more than the 30 people
themselves suggest.

## Stepping up

This tier treated the sample space as a set and probability as a function
defined on its subsets, which works as long as every subset can be assigned a
probability. The postgraduate tier shows that assumption fails: for a
continuous sample space such as $[0,1]$, no translation-invariant probability
that gives each interval its length can be defined on every subset, and the fix is to restrict which subsets count as events at all,
via a $\sigma$-field, before defining a probability measure on them. It also
replaces "prove it from the axioms" with the general machinery, the
Carathéodory extension theorem, that constructs a probability measure on
infinitely many events from a simpler specification on a handful of them, the
same machinery that builds Lebesgue measure on the real line.
