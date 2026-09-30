---
tier: undergrad
minutes: 24
sources:
  - title: "MIT 18.05, Reading 1b: Counting and sets"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class01-prep-b_pdf/"
  - title: "MIT 6.041SC Probabilistic Systems Analysis and Applied Probability, unit 1"
    url: "https://ocw.mit.edu/courses/6-041sc-probabilistic-systems-analysis-and-applied-probability-fall-2013/"
  - title: "Blitzstein and Hwang, Introduction to Probability, chapter 1"
    url: "http://probabilitybook.net/"
  - title: "Grinstead and Snell, Introduction to Probability, chapters 3 and 4"
    url: "https://math.dartmouth.edu/~prob/prob/prob.pdf"
  - title: "Kolmogorov, Foundations of the Theory of Probability (1956 English edition)"
    url: "https://www.york.ac.uk/depts/maths/histstat/kolmogorov_foundations.pdf"
---

## Inclusion-exclusion for any number of events

The core tier stated inclusion-exclusion for two and three events. The general
statement for events $A_1, \dots, A_n$ is

$$P\Big(\bigcup_{i=1}^{n} A_i\Big) = \sum_{k=1}^{n} (-1)^{k+1} S_k, \qquad S_k = \sum_{i_1 < i_2 < \cdots < i_k} P(A_{i_1} \cap A_{i_2} \cap \cdots \cap A_{i_k})$$

so $S_1$ is the sum of the single probabilities, $S_2$ the sum over pairs, and
so on.

**Proof by induction.** The case $n = 2$ is the general addition rule. Assume
the formula for $n$ events and write $U = A_1 \cup \cdots \cup A_n$. The
two-event rule gives

$$P(U \cup A_{n+1}) = P(U) + P(A_{n+1}) - P(U \cap A_{n+1})$$

The last term is the probability of a union of $n$ events,
$U \cap A_{n+1} = \bigcup_{i=1}^{n} (A_i \cap A_{n+1})$, so the inductive
hypothesis expands it too. Each $k$-fold intersection in that expansion is an
intersection of $k+1$ of the original events that includes $A_{n+1}$. Collecting
terms, every intersection of size $k$ from $\{A_1, \dots, A_{n+1}\}$ appears
once with sign $(-1)^{k+1}$: those without $A_{n+1}$ come from $P(U)$, and
those with it come from $P(A_{n+1})$ or from the subtracted term, whose minus
sign shifts the parity by one. That is the formula for $n+1$ events.

**Why the signs alternate.** On a finite or countable sample space there is a
per-outcome check that explains the formula. An outcome lying in exactly
$m \ge 1$ of the events is counted in $S_k$ exactly $\binom{m}{k}$ times, so
its total weight on the right-hand side is

$$\sum_{k=1}^{m} (-1)^{k+1} \binom{m}{k} = 1 - (1 - 1)^m = 1$$

by the binomial theorem. Every outcome in the union is counted exactly once,
and an outcome in none of the events is counted zero times.

The same check gives the **Bonferroni inequalities**: stopping the sum after
an odd number of terms gives an upper bound, and after an even number a lower
bound. The first is Boole's inequality. The second,

$$P\Big(\bigcup_{i} A_i\Big) \ge S_1 - S_2$$

holds because an outcome in $m \ge 1$ events receives weight
$m - \binom{m}{2}$, and $m - m(m-1)/2 \le 1$ is equivalent to
$(m-1)(m-2) \ge 0$, which is true for every integer $m$. When the events
rarely overlap, $S_2$ is small and the two bounds pinch the true value
between them.

A numerical case shows how tight the pinch can be. A plant has five
independent smoke alarms, each giving a false alarm on a given night with
probability 0.02. The exact probability of at least one false alarm is
$1 - 0.98^5 \approx 0.0961$. Boole's inequality gives $S_1 = 5 \times 0.02 =
0.1$. The pairwise term is $S_2 = \binom{5}{2} \times 0.02^2 = 0.004$, so the
second Bonferroni bound gives $0.096$. The true value lies in
$[0.096, 0.1]$, and the two bounds need nothing but the single and pairwise
probabilities. Independence was used here only to compute those two sums. The
bounds themselves hold for any dependence, which is what makes them useful
when the joint behaviour of many events is unknown.

## The matching problem

Inclusion-exclusion earns its keep on a problem that looks hopeless by direct
counting. Hand back $n$ exam scripts to $n$ students completely at random,
every one of the $n!$ orderings equally likely. What is the probability that
no student receives their own script?

Let $A_i$ be the event that student $i$ receives their own script. Fixing $k$
particular students to receive their own scripts leaves $(n-k)!$ ways to hand
out the rest, so

$$P(A_{i_1} \cap \cdots \cap A_{i_k}) = \frac{(n-k)!}{n!}$$

There are $\binom{n}{k}$ such $k$-fold intersections, all with the same
probability, so

$$S_k = \binom{n}{k} \frac{(n-k)!}{n!} = \frac{1}{k!}$$

Inclusion-exclusion then gives $P(\text{at least one match}) =
\sum_{k=1}^{n} (-1)^{k+1}/k!$, and the complement is

$$P(\text{no match}) = \sum_{k=0}^{n} \frac{(-1)^k}{k!} \;\longrightarrow\; e^{-1} \approx 0.3679$$

The partial sums converge fast. For $n = 3$ the value is $1/3$, for $n = 4$ it
is $9/24 = 0.375$, and for $n = 10$ it agrees with $e^{-1}$ to six decimal
places. The striking feature is that the answer barely depends on $n$: a class
of 10 and a hall of 10,000 both leave nobody with their own script about 37% of
the time.

The following code checks the formula against simulation for $n = 10$:

```python
import numpy as np
from math import factorial

n, reps = 10, 200_000
rng = np.random.default_rng(0)
perms = np.argsort(rng.random((reps, n)), axis=1)   # random permutations
no_match = np.mean(~(perms == np.arange(n)).any(axis=1))
exact = sum((-1) ** k / factorial(k) for k in range(n + 1))
print(round(no_match, 4), round(exact, 4))           # both near 0.3679
```

## Counting without overcounting

Most mistakes in combinatorial probability are overcounts: an outcome counted
twice because the description that built it had a hidden choice of order. The
defence is to describe each outcome by a sequence of choices that produces it
in exactly one way. Poker hands, five cards dealt from 52, show the method.
There are $\binom{52}{5} = 2{,}598{,}960$ equally likely hands.

**A full house**, three of one rank and two of another. Choose the rank of the
triple (13 ways), its three suits ($\binom{4}{3} = 4$), the rank of the pair
from the remaining 12 ranks, and its two suits ($\binom{4}{2} = 6$). The triple
and the pair play different roles, so choosing them in order counts each hand
once:

$$13 \times 4 \times 12 \times 6 = 3744, \qquad P(\text{full house}) = \frac{3744}{2{,}598{,}960} \approx 0.00144$$

**Two pairs**, two ranks appearing twice and a fifth card of a third rank. The
tempting count repeats the full-house pattern: $13 \times 6 \times 12 \times 6
\times 44 = 247{,}104$. That is wrong by a factor of 2. The two pairs play the
same role, so "kings then fives" and "fives then kings" describe the same
hand. Choosing the two ranks as an unordered set fixes it:

$$\binom{13}{2} \times 6^2 \times 44 = 123{,}552, \qquad P(\text{two pairs}) \approx 0.0475$$

The test that catches this is to take one particular hand and ask how many
times your procedure produces it. For the full house the answer is once. For
the naive two-pairs count it is twice.

Wackerly's two methods, the **sample-point method** (list the equally likely
outcomes and count those in the event) and the **event-composition method**
(build the event from unions, intersections, and complements of simpler
events and apply the rules), are two routes to the same number. The matching
problem is event composition. The poker counts are sample points. Choosing the
route that avoids overcounting is most of the skill.

## Where the axioms and the modelling break

The core tier listed the assumptions. Each one has a concrete case where
dropping it changes the answer.

**Countable additivity fails for "a whole number chosen uniformly".** Try to
put a uniform probability on $\{1, 2, 3, \dots\}$, with $P(\{n\}) = c$ for
every $n$. Countable additivity forces $\sum_n c = 1$, which is impossible:
the sum is 0 if $c = 0$ and infinite if $c > 0$. The closest substitute is
**natural density**, the limiting fraction of $\{1, \dots, N\}$ lying in a set
as $N \to \infty$. The even numbers have density $1/2$, and density is finitely
additive where it exists. It is not countably additive, and continuity fails
in plain view. The sets $A_N = \{1, \dots, N\}$ increase to the whole of the
natural numbers, and each has density 0, yet their union has density 1. The
limit of the probabilities is 0, and the probability of the limit is 1. This
is why "pick a whole number at random" is not a probability model at all, and
why the axioms insist on countable additivity.

**"Equally likely" can be ambiguous.** Bertrand's paradox of 1889 asks for the
probability that a chord drawn "at random" in a circle is longer than the side
of the inscribed equilateral triangle. Choose the chord's two endpoints
uniformly on the circle and the answer is $1/3$. Choose a random radius and a
uniform point on it as the chord's midpoint and the answer is $1/2$. Choose the
midpoint uniformly over the disc and the answer is $1/4$. Each method treats
some description of a chord as equally likely, and they disagree because they
are different probability functions on the same set of chords. The axioms do
not choose among them. The model does, and the phrase "at random" does not
specify a model until you say what is uniform.

**Equally likely descriptions are not equally likely outcomes.** The
d'Alembert error from the school deep tier, giving the three cases "heads
first", "tails then heads", and "two tails" probability $1/3$ each, is a
failure of modelling, not of the rules. The three-case assignment satisfies
all three axioms. It is a valid probability
function that describes some other experiment, not two fair coins. The axioms
tell you whether an assignment is coherent, and only the physical situation
tells you whether it is right.

**Without replacement does not mean every draw is different.** Draw two cards
from a shuffled pack without replacement. The second draw depends on the
first, so many students conclude that $P(\text{second card is an ace})$
cannot be $4/52$. It is $4/52$. Every ordered pair of distinct cards is
equally likely, and by symmetry the second position is as likely to hold any
given card as the first. Dependence changes the probability of the second
draw once you know the first, a conditional statement for the next chapter.
It does not change the unconditional probability of each position. Mistaking
one for the other is the most common error in problems about drawing without
replacement.

## Computing the birthday problem three ways

The core tier computed the birthday probability exactly. Two further routes
show what the answer depends on.

The exact probability of no shared birthday among $n$ people is
$\prod_{i=0}^{n-1} (1 - i/365)$. Taking logarithms and using
$\log(1 - x) \approx -x$ for small $x$,

$$\log P(\text{no match}) \approx -\sum_{i=0}^{n-1} \frac{i}{365} = -\frac{n(n-1)}{730}$$

so $P(\text{match}) \approx 1 - \exp\{-n(n-1)/730\}$. The exponent counts the
$\binom{n}{2} = n(n-1)/2$ pairs, each matching with probability $1/365$. The
approximation shows why the answer grows like $n^2$, not $n$: it is driven by
pairs.

For $n = 23$ the exact value is 0.5073 and the approximation gives 0.5000, and
23 is the smallest group for which a match is more likely than not. For
$n = 50$ the exact value is 0.9704 against an approximation of 0.9651. The
approximation always sits slightly low, because $\log(1-x) < -x$ makes the
true no-match probability smaller than the estimate.

The following code runs the exact product, the approximation, and a
simulation side by side:

```python
import numpy as np

rng = np.random.default_rng(1)
for n in (23, 30, 50):
    exact = 1 - np.prod([(365 - i) / 365 for i in range(n)])
    approx = 1 - np.exp(-n * (n - 1) / 730)
    days = rng.integers(0, 365, size=(100_000, n))
    sims = np.sort(days, axis=1)
    sim = np.mean((np.diff(sims, axis=1) == 0).any(axis=1))
    print(n, round(exact, 4), round(approx, 4), round(sim, 4))
```

A simulation is the right check whenever the equally-likely model is in
doubt. Real birthdays are not uniform over the year, and a non-uniform
distribution only makes a shared birthday more likely, because spreading
probability unevenly raises the chance that two draws land together.

## What continuity buys later in the book

Continuity along monotone sequences looks like a technicality in this
chapter. It does real work in the next few.

**Distribution functions are right-continuous.** For a random variable $X$,
the distribution function $F(x) = P(X \le x)$ of
[Random variables](/book/07-random-variables) satisfies
$F(x + 1/n) \to F(x)$ as $n \to \infty$. The events
$\{X \le x + 1/n\}$ decrease to $\{X \le x\}$, and continuity from above gives
the limit. The same argument with $\{X \le n\}$ increasing to the whole sample
space gives $F(x) \to 1$ as $x \to \infty$. From the left the limit is
$P(X < x)$, not $F(x)$, because $\{X \le x - 1/n\}$ increases to $\{X < x\}$.
The gap between them is $P(X = x)$, which is why a distribution function jumps
exactly at the values a discrete variable can take.

**Boole's inequality controls many tests.** If $m$ hypothesis tests each have
false-alarm probability at most $\alpha/m$, Boole's inequality bounds the
probability of any false alarm by $m \times \alpha/m = \alpha$, with no
assumption about how the tests depend on each other. That is the Bonferroni
correction of [Many tests at once](/book/21-many-tests-at-once), and the
Bonferroni inequalities of the first section say how conservative it is.

**Conditioning produces another probability function.** The next chapter,
[Conditioning and Bayes](/book/06-conditioning-and-bayes), fixes an event $B$
and defines $P(A \mid B)$. Checking that it satisfies the three axioms is
enough to inherit every result in this chapter, including inclusion-exclusion
and continuity, with no further proof.

## Further reading

- [MIT 18.05, Reading 1b: Counting and sets](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class01-prep-b_pdf/).
  Permutations, combinations, and inclusion-exclusion with worked poker and
  birthday examples at first-course level.
- [Blitzstein and Hwang, Introduction to Probability](http://probabilitybook.net/),
  chapter 1. A strong undergraduate treatment of counting by story proofs, with
  the matching problem (de Montmort's problem) and many overcounting traps.
- [Grinstead and Snell, Introduction to Probability](https://math.dartmouth.edu/~prob/prob/prob.pdf),
  chapter 3. Combinatorics with simulation, including the hat-check version
  of the matching problem worked by inclusion-exclusion.
- [MIT 6.041SC Probabilistic Systems Analysis](https://ocw.mit.edu/courses/6-041sc-probabilistic-systems-analysis-and-applied-probability-fall-2013/),
  unit 1. Lecture videos and recitation problems on the axioms, counting, and
  continuity, one level more formal than 18.05.
- [Kolmogorov, Foundations of the Theory of Probability](https://www.york.ac.uk/depts/maths/histstat/kolmogorov_foundations.pdf),
  chapters 1 and 2. The 1933 original in translation. Chapter 1 states the
  axioms with finite additivity only, and chapter 2 adds the axiom of
  continuity, which is exactly the step from finite to countable additivity.
