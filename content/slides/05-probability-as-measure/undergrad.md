---
title: Probability as a measure
subtitle: From three axioms to every rule you use
notes: |
  The school tier computed probabilities by counting. Today we replace
  counting with three axioms, derive every familiar rule from them, and see
  exactly where each assumption earns its place.
---

# Introduction

Why counting equally likely outcomes is not enough.

Note:
We start by showing where the counting rule runs out, then set out what we
already know and the plan for the session.

### Where counting runs out {#where-counting-runs-out}

The rule $P(A) = |A|/|S|$ assumes a finite $S$ with equal weights. Work breaks
both:

- A sensor reading on a continuous scale
- Retrying a request until it succeeds, with no fixed limit
- Card draws that depend on earlier draws

> [!QUESTION] Can't we approximate everything with a fine enough grid?
> For some calculations, yes. But "the request eventually succeeds" is a union
> of infinitely many events, and no finite grid holds it.

Note:
Give the room examples from their own work. A retry loop has no fixed number
of attempts, and a sensor reading is continuous. Neither fits a finite list of
equally likely outcomes. This chapter replaces counting with rules general enough
to cover all of these, and then rebuilds every school result from them.

### What you already know {#what-you-know book=s-what-you-already-know}

- Sample space $S$ and events as subsets of $S$
- Disjoint events add
- The complement $A^c$ is everything outside $A$
- $P(A) = |A|/|S|$ for equally likely outcomes in a finite $S$
- Relative frequency settles down as trials accumulate

Note:
Everything on this slide carries over. What changes is the status of each
item. The counting rule stops being the definition and becomes one example.
The addition and complement rules stop being facts we observed and become
theorems we prove. Keep the previous chapter's goal in mind: reasoning about
unseen data needs exact arithmetic, and this is it.

### Roadmap {#roadmap}

The session climbs from axioms to an application:

```mermaid
flowchart LR
  A["Three axioms"] --> B["Consequences"]
  B --> C["Continuity"]
  C --> D["Counting"]
  D --> E["Assumptions"]
  E --> F["Birthday problem"]
```

Note:
Here is the route. Three axioms first. Then the consequences, which are the
rules you already use, now with proofs. Then continuity, the payoff of
countable additivity. Then counting tools for large sample spaces, the
assumptions and where they break, and a worked example that surprises almost
everyone.

# The axioms

Three statements that define a probability.

Note:
This section states the axioms and argues that the third one, in its
countable form, is the right choice.

### Three axioms replace counting {#axioms video=axioms book=s-the-axioms-of-probability}

A **probability function** $P$ assigns a number to every event, with:

1. $P(A) \ge 0$ for every event $A$
2. $P(S) = 1$
3. **Countable additivity**: for pairwise disjoint $A_1, A_2, \dots$

$$P\left(\bigcup_{i=1}^{\infty} A_i\right) = \sum_{i=1}^{\infty} P(A_i)$$

Note:
These three lines are the whole foundation. Compare with the school rules:
the first two match, and the third has grown from two disjoint events to a
countably infinite sequence of them. Stress that nothing here mentions
equally likely outcomes or a finite sample space. The next slide shows why
the countable version matters.

### Why countably many, not two {#countable video=countable book=s-the-axioms-of-probability}

Toss a fair coin until the first head. Let $B_i$ = first head on toss $i$.

- The $B_i$ are disjoint, with $P(B_i) = (1/2)^i$
- "A head ever appears" is $\bigcup_i B_i$, infinitely many events

$$P\Big(\bigcup_i B_i\Big) = \tfrac12 + \tfrac14 + \tfrac18 + \cdots = 1$$

> [!QUESTION] Why not stop at finite additivity?
> Finite additivity says nothing about events built from infinitely many
> trials, which is where the law of large numbers and the CLT live.

Note:
This is the retry loop from the introduction. The event "eventually succeeds"
is a countable union, and only the countable axiom lets us compute its
probability as an infinite sum. Without it, a probability defined on finite
unions would be silent about long-run behaviour. Several chapters ahead, the
limit theorems depend on this axiom.

### Counting is a special case {#special-case book=s-the-axioms-of-probability}

- $P(A) = |A|/|S|$ on a finite $S$ with uniform weights satisfies all three axioms
- So it is **one** probability function, not the definition
- A biased die, blood groups, or a model are others

> [!QUESTION] So was the school formula wrong?
> No. It's correct whenever its conditions hold. The axioms tell you which
> results survive when they don't.

Note:
Reassure the room that nothing learned earlier is wrong. The counting formula
is a valid probability function, and it obeys the axioms. What we gain is a
framework where results proved from the axioms hold for every probability
function at once: counting, data-driven, or model-based. That is the next
section.

# Consequences of the axioms

Every school rule, proved by cutting events into disjoint pieces.

Note:
One technique proves everything in this section: write an event as a disjoint
union, then apply axiom 3. Watch for it on every slide.

## The complement and monotonicity

### The complement rule {#complement video=complement-monotone book=s-basic-consequences-of-the-axioms}

- $A$ and $A^c$ are disjoint with union $S$
- Axioms 2 and 3: $P(A) + P(A^c) = P(S) = 1$

$$P(A^c) = 1 - P(A)$$

- With $A = S$: $P(\varnothing) = 0$
- Combined with axiom 1: every $P(A) \le 1$

Note:
The school tier stated the complement rule as a rule. Here it's a two-line
proof. Point out a bonus: the upper bound of 1 isn't an axiom at all. It
follows from the complement rule and non-negativity. The axioms are
deliberately minimal, and everything extra is derived.

### Monotonicity {#monotonicity video=complement-monotone book=s-basic-consequences-of-the-axioms}

If $A \subseteq B$, split $B$ into disjoint pieces:

```mermaid
flowchart LR
  B["B"] --> A["A"]
  B --> R["B \ A"]
```

$$P(B) = P(A) + P(B \setminus A) \ge P(A)$$

A bigger event never has a smaller probability.

Note:
Here is the disjoint-pieces technique at its simplest. B is A together with
the part of B outside A. Axiom 3 adds the two pieces, and axiom 1 says the
second piece is non-negative. Monotonicity sounds obvious, but we'll use it
inside the proof of Boole's inequality in a few slides.

## Addition and inclusion-exclusion

### The general addition rule {#addition-rule video=addition-rule book=s-basic-consequences-of-the-axioms}

Two disjoint decompositions:

- $A \cup B = A \cup (B \setminus A)$, so $P(A \cup B) = P(A) + P(B \setminus A)$
- $B = (A \cap B) \cup (B \setminus A)$, so $P(B) = P(A \cap B) + P(B \setminus A)$

Eliminate $P(B \setminus A)$:

$$P(A \cup B) = P(A) + P(B) - P(A \cap B)$$

Note:
Same move, used twice. Both equations contain the piece of B outside A.
Subtract one from the other and that piece cancels, leaving the addition rule.
Stress that this is now a theorem for every probability function, including
ones with no equally likely outcomes anywhere in sight.

### Inclusion-exclusion for three events {#three-events video=three-events book=s-basic-consequences-of-the-axioms}

$$P(A \cup B \cup C) = \textstyle\sum P(A) - \sum P(A \cap B) + P(A \cap B \cap C)$$

- Adding three terms counts each pairwise overlap twice, the centre three times
- Subtracting pairs removes the centre three times
- Adding the triple overlap back counts it once

> [!QUESTION] Does it extend to $n$ events?
> Yes: alternate signs over all $k$-fold intersections. An outcome in $m$
> events gets weight $1 - (1-1)^m = 1$.

Note:
Here the sums run over the three single events and the three pairs. Draw the
three-circle picture on the board and write the count in each region after
each step. The general version alternates signs, and the binomial theorem
shows every outcome in the union ends up counted exactly once. An induction
on the number of events gives the full proof.

## Boole's inequality

### Boole's inequality {#boole video=boole book=s-basic-consequences-of-the-axioms}

$$P\Big(\bigcup_{i=1}^{n} A_i\Big) \le \sum_{i=1}^{n} P(A_i)$$

- Disjointify: $B_1 = A_1$, $B_i = A_i \setminus (A_1 \cup \dots \cup A_{i-1})$
- Same union, so axiom 3 adds the $B_i$ exactly
- Each $B_i \subseteq A_i$, so monotonicity gives $P(B_i) \le P(A_i)$

Note:
Boole's inequality gives up exactness for generality. The disjointified
pieces have the same union and add exactly, and each piece is smaller than
its original event. Stress that it holds whatever the overlaps and whatever
the dependence between events. That makes it the tool for "something goes
wrong somewhere" questions, as the next slide shows.

### Boole at work: five smoke alarms {#smoke-alarms book=d-inclusion-exclusion-for-any-number-of-events}

Five independent alarms, each false-alarming with probability 0.02 a night.

```mermaid
xychart-beta
  title "P(at least one false alarm)"
  x-axis ["S₁ − S₂ bound", "Exact", "Boole bound S₁"]
  y-axis "Probability" 0.09 --> 0.101
  bar [0.096, 0.0961, 0.1]
```

> [!QUESTION] Does the bound need independence?
> No. Independence only computed the exact value. Both bounds hold for any
> dependence.

Note:
The exact answer is one minus 0.98 to the fifth, about 0.0961. Boole gives
five times 0.02, which is 0.1. Subtracting the pairwise term, ten pairs at
0.0004 each, gives a lower bound of 0.096. The truth is pinched in a narrow
band. This is the Bonferroni correction for multiple tests, which we meet in
chapter 21.

# Continuity of probability

Where countable additivity earns its keep.

Note:
So far, finite additivity would have been enough for every proof. This
section is where the countable axiom does work that nothing else can.

### Increasing sequences {#continuity video=continuity book=s-continuity-of-probability}

If $A_1 \subseteq A_2 \subseteq \cdots$ with union $A$:

$$\lim_{n \to \infty} P(A_n) = P(A)$$

```mermaid
flowchart LR
  B1["B₁ = A₁"] --> B2["B₂ = A₂ \ A₁"] --> B3["B₃ = A₃ \ A₂"] --> D["…"]
```

Partial sums of $P(B_i)$ are $P(A_n)$; axiom 3 says the full sum is $P(A)$.

Note:
Cut the union into rings: each new piece is the part of the next event not
already covered. The pieces are disjoint. Adding the first n of them gives
the probability of the n-th event. Axiom 3 says the infinite sum is the
probability of the union. That is the limit statement. The same argument on
complements handles decreasing sequences.

### What continuity buys later {#continuity-later book=d-what-continuity-buys-later-in-the-book}

- Decreasing sequences: run the argument on complements
- $F(x) = P(X \le x)$ is right-continuous: $\{X \le x + 1/n\}$ decreases to $\{X \le x\}$
- $F(x) \to 1$ as $x \to \infty$
- The left limit is $P(X < x)$; the jump at $x$ is $P(X = x)$

> [!QUESTION] Where would I ever use this?
> Every distribution function in chapter 7 relies on it, and so do the limit
> theorems.

Note:
Continuity looks technical, but it is why distribution functions behave the
way you expect. The events "X at most x plus one over n" shrink to "X at most
x", and continuity from above gives right-continuity. The jump at a point is
the probability of that point, which is why discrete distribution functions
are step functions.

### When countable additivity fails {#uniform-integers book=d-where-the-axioms-and-the-modelling-break}

Try "a whole number chosen uniformly": $P(\{n\}) = c$ for every $n$.

- Countable additivity forces $\sum_n c = 1$: impossible
- Natural density is finitely additive, not countably additive
- $\{1, \dots, N\}$ each have density 0; their union has density 1

> [!KEY]
> "Pick a whole number at random" is not a probability model.

Note:
This is the cleanest example of what goes wrong without the countable axiom.
If every integer has probability zero, the sum is zero; if positive, the sum
is infinite. Natural density is the best substitute, and it breaks
continuity in plain view: probabilities of zero increasing to a limit of
probability one. The axioms rule this out on purpose.

# Counting large sample spaces

When outcomes are equally likely but too many to list.

Note:
Back to equally likely outcomes, but with sample spaces far too large to
write out. Three counting rules do the work.

### The multiplication principle and permutations {#permutations video=counting book=s-counting-for-large-or-structured-sample-spaces}

- $k$ steps with $n_1, \dots, n_k$ choices: $n_1 \times n_2 \times \cdots \times n_k$ outcomes
- Ordered choice of $r$ from $n$:

$$P_r^n = \frac{n!}{(n-r)!}$$

- Two of $\{a, b, c, d\}$ in order: $4 \times 3 = 12$

Note:
The multiplication principle is the engine; permutations are one use of it.
Four choices for the first letter, three for the second, twelve ordered
pairs. Stress that the number of choices shrinks at each step because we draw
without replacement. Next, what happens when order stops mattering.

### Combinations: divide out the orderings {#combinations video=counting book=s-counting-for-large-or-structured-sample-spaces}

Each unordered selection appears $r!$ times among the permutations:

$$\binom{n}{r} = \frac{n!}{r!(n-r)!}$$

- Two of $\{a, b, c, d\}$, any order: $12 / 2! = 6$

> [!QUESTION] How do I know whether order matters?
> Ask whether swapping two chosen items gives a different outcome. If not,
> use combinations, on the top and bottom of the fraction alike.

Note:
The pair a then b and the pair b then a are the same selection, so twelve
ordered pairs collapse to six. The most common error is mixing methods:
ordered counts on top and unordered on the bottom. Either works, as long as
both are the same. The next slide shows the subtler trap of overcounting.

### Overcounting: two pairs in poker {#overcounting book=d-counting-without-overcounting}

$\binom{52}{5} = 2{,}598{,}960$ equally likely hands.

- Naive count: $13 \times 6 \times 12 \times 6 \times 44 = 247{,}104$
- Each hand counted twice: "kings then fives" equals "fives then kings"
- Correct: $\binom{13}{2} \times 6^2 \times 44 = 123{,}552$, so $P \approx 0.0475$

> [!TIP]
> Take one specific outcome and count how many times your procedure builds it.

Note:
A full house counts correctly in order, because the triple and the pair play
different roles: 3,744 hands. Two pairs looks the same but isn't: the two
pairs play the same role, so ordering them double-counts. Choosing the two
ranks as an unordered set fixes it. The tip is the test that catches every
overcount.

# Assumptions and when they fail

Each assumption, and a case where dropping it changes the answer.

Note:
The axioms are short, but the modelling around them carries assumptions.
This section names them and shows each one failing.

### Two choices behind the theory {#assumptions video=assumptions book=s-assumptions-and-when-they-fail}

- **Countable additivity is an axiom**, chosen because finite additivity is too weak for limits
- **Equally likely is a modelling assumption**, not a default
- In ten rolls, "at least one 6" has probability $1 - (5/6)^{10} \approx 0.838$
- Calling it and "no 6" equally likely gives a wrong answer silently

> [!QUESTION] Does "at random" pin down the model?
> No. Bertrand's chord paradox gets 1/3, 1/2, or 1/4 depending on what you
> make uniform.

Note:
The axioms check whether an assignment is coherent. Only the physical
situation tells you whether it is right. Bertrand's paradox makes the point:
three reasonable meanings of a random chord give three different answers,
and each is a valid probability function. At work, the equivalent is a model
that says "uniform" without saying uniform over what.

### Dependence and drawing without replacement {#dependence book=s-assumptions-and-when-they-fail}

- Boole's inequality holds for dependent events: that's its value
- Without replacement, factors shrink: $n, n-1, n-2, \dots$

> [!QUESTION] Second card from a shuffled pack: is it still an ace with probability 4/52?
> Yes. By symmetry, every position is equally likely to hold any card.
> Dependence changes the second draw only once you know the first.

Note:
Boole's inequality is useful precisely because it ignores dependence, which
is why multiple testing leans on it. The second-card question catches most
students: dependence makes the answer change once you see the first card,
but unconditionally the second card is an ace with probability 4 in 52. That
conditional statement is the next chapter.

# Worked example: the birthday problem

How likely is a shared birthday among $n$ people?

Note:
We finish the content with a classic that uses the complement, the
multiplication principle, and a surprising amount of intuition-breaking.

### Seat people one at a time {#birthday video=birthday book=s-a-worked-example}

Ignoring 29 February, count the complement: no shared birthday.

- First person: any of 365 days
- Second: avoid 1 day; third: avoid 2 days

$$P(\text{no shared birthday}) = \frac{365 \times 364 \times \cdots \times (365-n+1)}{365^n}$$

Note:
Complementing is the move again: counting shared birthdays directly means
handling pairs, triples, and every overlap. Counting distinct birthdays is a
falling product, the permutation count. The denominator is every possible
assignment of birthdays. Ask the room to guess the group size for a fifty
percent chance before the next slide.

### It counts pairs, not people {#birthday-curve video=birthday-curve book=s-a-worked-example}

At $n = 23$ the chance passes one half; at $n = 30$ it is about 0.706.

```mermaid
xychart-beta
  title "P(at least one shared birthday)"
  x-axis "Group size n" [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60]
  y-axis "Probability" 0 --> 1
  line [0.027, 0.117, 0.253, 0.411, 0.569, 0.706, 0.814, 0.891, 0.941, 0.970, 0.986, 0.994]
```

Note:
Most people guess well over a hundred. The curve passes one half at 23. The
reason is pairs: thirty people make 435 pairs, and any of them could match.
The answer grows with the number of pairs, roughly n squared, not with n.
That's the next slide.

### Why the curve rises so fast {#birthday-approx book=d-computing-the-birthday-problem-three-ways}

Using $\log(1 - x) \approx -x$:

$$P(\text{match}) \approx 1 - \exp\left\{-\frac{n(n-1)}{730}\right\}$$

- $n(n-1)/2$ pairs, each matching with probability $1/365$
- $n = 23$: exact 0.5073, approximation 0.5000

> [!QUESTION] Real birthdays aren't uniform. Does that break it?
> It makes a match more likely, not less. Uneven spreading raises the chance
> that two draws coincide.

Note:
The approximation makes the pairs argument exact in the exponent: the number
of pairs times one over 365. It always sits slightly low, because log of one
minus x is below minus x. At work, this is the hash collision problem:
collisions appear long before the space of hash values is anywhere near full.

# Summary

The axioms, what follows, and what comes next.

Note:
Three slides to pull it together.

### Key ideas {#key-ideas}

- Three axioms define probability: non-negative, total 1, countably additive
- Every rule follows by cutting events into disjoint pieces
- Countable additivity gives continuity, and continuity gives distribution functions
- Equally likely outcomes are an assumption to check, not a default
- Count each outcome exactly once

Note:
The theme of the day is that three axioms carry everything. The disjoint
pieces technique proved every consequence. Countable additivity is what lets
probability talk about limits. And the modelling assumptions, especially
"equally likely", are where real errors come from.

### Results to remember {#formulas book=s-basic-consequences-of-the-axioms}

The following table lists each result and its conditions:

| Result | Statement | Needs |
|---|---|---|
| Complement | $P(A^c) = 1 - P(A)$ | Axioms 2, 3 |
| Monotonicity | $A \subseteq B \Rightarrow P(A) \le P(B)$ | Axioms 1, 3 |
| Addition | $P(A \cup B) = P(A) + P(B) - P(A \cap B)$ | Axiom 3 |
| Boole | $P(\bigcup A_i) \le \sum P(A_i)$ | Any dependence |
| Continuity | $A_n \uparrow A \Rightarrow P(A_n) \to P(A)$ | Countable additivity |
| Combinations | $\binom{n}{r} = n!/(r!(n-r)!)$ | Order doesn't matter |

Note:
Here is the reference card. Stress the Needs column. Boole needs nothing
about dependence. Continuity is the only result that needs the countable
version of axiom 3. Combinations need order not to matter and equally likely
outcomes to make them probabilities.

### What's next {#whats-next video=where-next book=s-stepping-up}

- Probabilities change the moment you learn something
- Next chapter: conditioning, $P(A \mid B)$, and Bayes' rule
- $P(\cdot \mid B)$ satisfies the three axioms, so every result today carries over

> [!QUESTION] Can every subset of $[0,1]$ get a probability?
> No, not if it must match length. The postgraduate tier restricts events to a
> σ-field for exactly this reason.

Note:
The next chapter fixes an event B and defines the probability of A given B.
Once we check it satisfies the three axioms, it inherits inclusion-exclusion,
Boole, and continuity for free. That's the return on today's investment. For
anyone curious, the postgraduate tier asks whether every subset can be an
event, and the answer is no.
