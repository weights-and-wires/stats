---
title: Counting
subtitle: Combinatorial tools for equally likely outcomes
notes: |
  Today extends the three counting formulas into a toolkit: four sampling schemes, multinomials, stars and bars, inclusion–exclusion, occupancy, and Stirling's formula. Along the way we meet the one place where a correct count gives a wrong probability.
---

# Introduction

Permutations and combinations answer a narrow set of questions.

Note:
This section states the gaps the basic formulas leave, recalls what the audience already has, and lays out the route.

### Where the basic formulas stop {#hook}

- Identical objects in boxes: no formula yet
- Overlapping conditions: adding cases overcounts
- $\binom{1000}{500}$: too large to evaluate directly
- One trap: a correct count that gives a **wrong probability**

> [!KEY]
> Every classical probability is a ratio of two counts, and both must count equally likely outcomes.

Note:
Open with the four gaps from the chapter's opening paragraph. The first three are about getting counts at all. The fourth is subtler and is the thing most worth remembering from the session: some outcome sets are easy to count but their members are not equally likely, so the ratio of counts is not a probability. We will meet it in the very first content section.

### What you already know {#already-know book=s-what-you-already-know}

- Multiplication principle: $n_1 n_2 \cdots n_k$
- $P^n_r = n!/(n-r)!$ and $\binom{n}{r} = n!/(r!(n-r)!)$
- $P(A) = |A|/|S|$ for equally likely outcomes
- Inclusion–exclusion for three events, and Boole's inequality
- Birthday problem: 30 people share a birthday with probability about 0.706

Note:
These are the stated facts from the previous chapter's undergraduate tier. Today we generalise inclusion–exclusion to any number of events and use it on the matching problem. We also revisit the birthday problem, this time with an approximation that explains why the threshold is near the square root of the number of days.

### The road ahead {#roadmap}

The session moves from counting tools to probability applications.

```mermaid
flowchart LR
  A["Four ways to sample"] --> B["Multinomials and stars and bars"]
  B --> C["Identities by counting twice"]
  C --> D["Inclusion–exclusion and matching"]
  D --> E["Occupancy and birthdays"]
  E --> F["Stirling"]
```

Note:
The first half builds counting tools, and the second half applies them to classic probability problems. The order follows the chapter. The worked example at the end is a gift exchange among eight colleagues, which uses derangements.

# Counting tools

Note:
This section sets out the four sampling schemes, the multinomial coefficient, stars and bars, and the identities that follow from counting one set two ways.

## Sampling

### Four ways to sample {#four-ways book=s-four-ways-to-sample}

Draw $k$ times from $n$ distinct objects.

| | Without replacement | With replacement |
|---|---|---|
| Ordered | $\dfrac{n!}{(n-k)!}$ | $n^k$ |
| Unordered | $\dbinom{n}{k}$ | $\dbinom{n+k-1}{k}$ |

With $n = 10$ and $k = 3$: 720, 1000, 120, and 220.

Note:
Two questions decide the cell: do you record the order, and does each object go back before the next draw? Three cells are familiar. The bottom-right cell is new and comes from stars and bars, which we derive shortly. Run the numbers for an urn of 10 balls and 3 draws so the audience sees how much the four answers differ.

### The cell that breaks the rule {#unequal-cell book=s-four-ways-to-sample}

Two balls into two boxes, each ball placed independently:

```mermaid
pie title "Unordered outcomes, n = 2, k = 2"
  "Both in box 1" : 25
  "One in each" : 50
  "Both in box 2" : 25
```

> [!QUESTION] So is the count of 3 wrong?
> No, the count is right. The three outcomes aren't equally likely, so it can't be a denominator.

Note:
The ordered outcomes 1-1, 1-2, 2-1, and 2-2 each have probability one quarter. "One in each" collects two of them. So the unordered outcomes have probabilities one quarter, one half, and one quarter, not one third each. The lesson for the whole session: for a probability computed from sampling with replacement, count ordered outcomes.

## Multinomials and stars and bars

### Multinomial coefficients {#multinomial book=s-multinomial-coefficients}

Split $n$ distinct objects into labelled groups of sizes $n_1, \dots, n_k$:

$$\binom{n}{n_1, \dots, n_k} = \frac{n!}{n_1! \cdots n_k!}$$

- Choose group 1, then group 2 from the rest: the product telescopes
- MISSISSIPPI: $11!/(1!\,4!\,4!\,2!) = 34650$
- It is the coefficient of $x_1^{n_1} \cdots x_k^{n_k}$ in $(x_1 + \cdots + x_k)^n$

Note:
This is the BANANA formula from the school tier with a name and a proof. The proof chooses the first group in n choose n1 ways, the second from what is left, and so on; the product of binomials collapses to the ratio of factorials. For MISSISSIPPI the groups are the letter positions for M, I, S, and P. The multinomial theorem follows because each term of the expansion chooses which brackets supply each variable.

### Stars and bars {#stars-bars book=s-stars-and-bars}

$k$ identical balls into $n$ labelled boxes:

$$\#\{x_1 + \cdots + x_n = k,\ x_i \ge 0\} = \binom{n+k-1}{k}$$

- $k$ stars, $n - 1$ bars: choose the bar positions
- Every box non-empty: $\binom{k-1}{n-1}$
- An upper limit: subtract the solutions that break it

> [!QUESTION] How many cups of 3 scoops from 8 flavours?
> $\binom{10}{3} = 120$. A cone, where order matters, gives $8^3 = 512$.

Note:
Draw a row like star star bar star bar bar star star star. That row means 2 in box one, 1 in box two, 0 in box three, and 3 in box four. Every filling is one such row of n plus k minus 1 symbols, fixed by where the bars go. For non-empty boxes, place one ball in each first. The ice cream question connects back to the four-way table: a cup is unordered with replacement.

## Identities

### Identities by counting twice {#identities book=s-identities-by-counting-twice}

- Binomial theorem: $(1+x)^n = \sum_k \binom{n}{k} x^k$
- $x = 1$: $\sum_k \binom{n}{k} = 2^n$, the number of subsets
- $x = -1$: even-sized and odd-sized subsets are equally many, for $n \ge 1$
- Pascal: split $k$-subsets by whether they contain a named element

> [!TIP]
> To prove an identity, find one set that both sides count.

Note:
Algebra proves these identities, but counting proves them in one line and explains them. Pascal's rule was the school tier's Meera argument. The alternating sum will reappear inside inclusion–exclusion in a few slides, where it shows that each outcome is counted exactly once.

### Vandermonde's identity {#vandermonde book=s-identities-by-counting-twice}

$$\sum_{j} \binom{m}{j}\binom{n}{r-j} = \binom{m+n}{r}$$

```mermaid
flowchart LR
  A["Committees of r from m women, n men"] --> B["j = 0 women"]
  A --> C["j = 1 woman"]
  A --> D["… j = r women"]
```

Note:
Split the committees by the number of women. Each case contributes m choose j times n choose r minus j, and the cases are disjoint. Divide both sides by m plus n choose r and the terms become hypergeometric probabilities, so the identity says those probabilities sum to 1. Setting m, n, and r equal gives the sum of squared binomial coefficients equal to 2n choose n.

### Squares of a row of Pascal's triangle {#vandermonde-check book=s-identities-by-counting-twice}

$$\sum_{j=0}^{n} \binom{n}{j}^2 = \binom{2n}{n}$$

- $n = 4$: $1 + 16 + 36 + 16 + 1 = 70 = \binom{8}{4}$
- Proof: Vandermonde with $m = n = r$, then $\binom{n}{n-j} = \binom{n}{j}$

> [!QUESTION] Where is Vandermonde used later?
> The hypergeometric distribution, and any draw without replacement from two kinds of object.

Note:
Check the identity numerically for n equals 4 so the audience trusts it. The proof needs only the symmetry of binomial coefficients. The hypergeometric distribution appears in the standard families chapter, and the lottery problem in the practice set is a direct application: 6 numbers on your ticket and 43 not on it.

# Inclusion–exclusion and the matching problem

Note:
This section extends inclusion–exclusion to n events and uses it to solve the matching problem, which produces derangements and the number 1 over e.

### Inclusion–exclusion for n events {#inclusion-exclusion book=s-inclusion-exclusion-and-the-matching-problem}

$$P\Big(\bigcup_{i=1}^n A_i\Big) = \sum_{j=1}^{n} (-1)^{j+1} \sum_{i_1 < \cdots < i_j} P(A_{i_1} \cap \cdots \cap A_{i_j})$$

- An outcome in exactly $m$ events is counted $\sum_{j=1}^m (-1)^{j+1}\binom{m}{j} = 1$ time
- Use it when cases overlap and intersections are easy

Note:
The three-event formula from the previous chapter generalises directly: add singles, subtract pairs, add triples, and so on. The correctness proof is the alternating binomial sum from the identities slide. An outcome lying in m of the events gets counted m times, uncounted m choose 2 times, and so on, netting exactly once. The method pays off when the intersections have a simple form, as in the matching problem next.

### Letters in envelopes {#matching book=s-inclusion-exclusion-and-the-matching-problem}

- $n$ letters into $n$ envelopes, all $n!$ orders equally likely
- $A_i$: letter $i$ in its own envelope
- $j$ named letters all matched: $(n-j)!$ orders, $\binom{n}{j}$ choices of letters
- Inner sum: $\binom{n}{j}(n-j)!/n! = 1/j!$

$$P(\text{no match}) = \sum_{j=0}^{n} \frac{(-1)^j}{j!} \to e^{-1}$$

Note:
Walk through the intersection count carefully, because it is the step students find hard. Fix j letters in their own envelopes; the remaining n minus j letters go anywhere, in n minus j factorial ways. The binomial coefficient and the factorials cancel to 1 over j factorial. What remains is a partial sum of the series for e to the minus 1.

### Derangements settle fast {#derangement-chart book=s-inclusion-exclusion-and-the-matching-problem}

```mermaid
xychart-beta
  title "P(no match) for n letters"
  x-axis "n" [2, 3, 4, 5, 6, 7, 8]
  y-axis "Probability" 0 --> 0.6
  line [0.5, 0.3333, 0.375, 0.3667, 0.3681, 0.3679, 0.3679]
```

$D_n = n!\sum_{j=0}^n (-1)^j/j!$: $D_4 = 9$, $D_5 = 44$, $D_8 = 14833$.

Note:
The probability alternates above and below 1 over e and is correct to four decimal places by n equals 7. So the chance that nobody gets their own letter is essentially the same for 8 people as for 8 million. Derangement counts are the nearest integer to n factorial over e for n at least 1.

### Exactly m matches {#exact-matches book=s-inclusion-exclusion-and-the-matching-problem}

- Choose the $m$ matched letters, derange the rest: $\binom{n}{m} D_{n-m}$
- $P(\text{exactly } m) \to e^{-1}/m!$
- The number of matches tends to a **Poisson(1)** distribution

> [!QUESTION] Is it a coincidence that no match and one match are both near 0.368?
> No. Poisson(1) gives $e^{-1}/0! = e^{-1}/1!$.

Note:
This is the first appearance of the Poisson distribution, arriving from pure counting. For large n, the matches behave like rare independent events with mean 1, which is the Poisson story. The standard families chapter develops the distribution properly. The worked example at the end of the session checks the two probabilities numerically for 8 people.

# Occupancy, birthdays, and big numbers

Note:
This section throws distinguishable balls into boxes, asks about collisions and empty boxes, and then approximates factorials too large to compute.

### Collisions: the birthday problem {#birthday book=s-occupancy-and-the-birthday-problem}

$k$ balls into $N$ boxes, all $N^k$ ordered outcomes equally likely:

$$P(\text{some box holds two}) = 1 - \prod_{i=0}^{k-1}\Big(1 - \frac{i}{N}\Big) \approx 1 - e^{-k(k-1)/(2N)}$$

- $N = 365$, $k = 23$: exact 0.507, approximation 0.500
- Threshold near $\sqrt{2N\ln 2} \approx 1.18\sqrt{N}$

Note:
The approximation uses one minus x at most e to the minus x, then sums the exponents. The key quantity is k choose 2 over N: the number of pairs times the chance each pair collides. That is why collisions arrive near the square root of N, not near N. Mention hash tables: 1000 slots reach an even chance of a collision at 38 keys.

### Square-root growth {#birthday-chart book=s-occupancy-and-the-birthday-problem}

```mermaid
xychart-beta
  title "P(shared birthday) with k people"
  x-axis "k" [5, 10, 15, 20, 23, 30, 40, 50]
  y-axis "Probability" 0 --> 1
  line [0.027, 0.117, 0.253, 0.411, 0.507, 0.706, 0.891, 0.970]
```

> [!QUESTION] Real birthdays aren't uniform. Does that break the answer?
> It raises the collision chance, so the uniform answer is a lower bound.

Note:
The curve crosses one half at 23 people and passes 0.97 by 50. The 30-person value, 0.706, is the one from the previous chapter. Non-uniform birthdays, from seasonal patterns or twins, make collisions more likely, not less. So the textbook model understates the real-world chance.

### Every box filled {#no-empty-box book=s-occupancy-and-the-birthday-problem}

Inclusion–exclusion over "box $j$ is empty":

$$P(\text{no empty box}) = \sum_{j=0}^{N} (-1)^j \binom{N}{j}\Big(1 - \frac{j}{N}\Big)^k$$

- Eight rolls of a die show all six faces: $191520/6^8 \approx 0.114$
- Six rolls: only $6!/6^6 \approx 0.015$

Note:
This is the occupancy problem in its other direction. Any j named boxes are all empty with probability one minus j over N, to the power k, and inclusion–exclusion assembles the answer. Ask the audience to guess how often eight dice show every face before you reveal it: most guess far higher than one in nine.

### Stirling's formula {#stirling book=s-stirling-s-approximation}

$$n! \sim \sqrt{2\pi n}\,\Big(\frac{n}{e}\Big)^n$$

- $\sim$ means the **ratio** tends to 1
- Relative error about $1/(12n)$: at $n = 10$, ratio 0.9917
- $\binom{2n}{n} \sim 4^n/\sqrt{\pi n}$

> [!WARNING]
> The absolute error grows without bound. Use Stirling inside ratios.

Note:
Students sometimes read the tilde as "close in value". It means close in ratio, and the difference between the two sides grows without bound. That is why Stirling works well for probabilities, which are ratios of factorials, so the relative errors largely cancel. The central binomial result follows by substituting the formula three times.

### Exactly half heads {#half-heads book=s-stirling-s-approximation}

$$P(n \text{ heads in } 2n \text{ tosses}) = \binom{2n}{n}4^{-n} \approx \frac{1}{\sqrt{\pi n}}$$

| Tosses | Exact | Stirling |
|---|---|---|
| 100 | 0.0796 | 0.0798 |
| 1000 | 0.02522 | 0.02523 |

> [!QUESTION] Why does the most likely outcome get less likely as tosses grow?
> The probability spreads over about $\sqrt{n}$ plausible head counts.

Note:
The most likely single result of 1000 tosses happens only about one time in forty. The square root of n in the denominator is the first sign of the normal approximation in the large samples chapter: the spread of the head count grows like the square root of n, so each value near the centre gets a share of about one over root n.

# Worked example and pitfalls

Note:
This section works the gift-exchange example, takes one step past counting to continuous outcomes, and lists the assumptions that each formula needs.

### A gift exchange among eight {#gift-exchange book=s-a-worked-example}

- $8! = 40320$ equally likely draws
- Nobody draws their own name: $D_8 = 14833$
- Exactly one does: $8 \times D_7 = 8 \times 1854 = 14832$

$$P(\text{none}) \approx 0.3679, \qquad P(\text{exactly one}) \approx 0.3679$$

Note:
This is the chapter's worked example. Both probabilities are essentially 1 over e, as the Poisson limit predicted. So the organiser should expect a redraw, because someone drew their own name, a little under two times in three, about 63% of the time, whatever the size of the office.

### Check it by simulation {#gift-simulation book=s-a-worked-example}

The chapter checks the count with 100,000 random permutations.

```python
rng = np.random.default_rng(1)
fixed = [(rng.permutation(8) == np.arange(8)).sum()
         for _ in range(100_000)]
print(np.mean(np.array(fixed) == 0))  # close to 0.368
```

> [!TIP]
> When a count feels slippery, simulate it. Agreement to two decimals catches most slips.

Note:
Each simulated draw is a random permutation, and the number of fixed points counts people who drew their own name. The fraction with none settles near 0.368. Simulation never proves a count, but it reliably catches the common errors, such as a missing factor of 2 or a double count.

### When outcomes form a continuum {#continuum book=s-when-the-outcomes-form-a-continuum}

- Counts become lengths, areas, or volumes
- Two uniform numbers on $[0, 1]$ differ by less than $1/2$ with probability $3/4$
- Buffon's needle, $\ell \le d$: crosses a line with probability $2\ell/(\pi d)$
- Bertrand's chord: $1/3$, $1/2$, or $1/4$, depending on how it is drawn

> [!QUESTION] Which answer to Bertrand is right?
> Each one, for its own mechanism. "Random" means nothing until the mechanism is named.

Note:
This is the same equally likely rule with measure in place of counting. For the two numbers, draw the unit square and shade the band where the gap is under one half: the two corner triangles left out have total area one quarter. Bertrand's chord is the continuous version of the session's opening trap. Random endpoints give one third, a random distance from the centre gives one half, and a random midpoint gives one quarter, so the word random must name its mechanism.

### Assumptions and when they fail {#assumptions book=s-assumptions-and-when-they-fail}

- **Equally likely outcomes:** unordered samples with replacement aren't
- **Distinguishable or not:** stars and bars and occupancy answer different questions
- **Uniform, independent birthdays:** departures raise the collision chance
- **Disjoint cases:** otherwise use inclusion–exclusion
- **Stirling:** a ratio, not a difference

Note:
Each line names a condition and what goes wrong without it. The first two are the same trap seen from two sides: stars and bars counts fillings correctly, but when balls are thrown independently those fillings are not equally likely. Ten balls in four boxes shows it sharply: 84 of 286 fillings have no empty box, a ratio of 0.29, while the true probability is 0.78.

# Summary

Note:
We close with the ideas to keep, the formulas, a guide to choosing a tool, and where the counting tools reappear.

### Key ideas {#key-ideas}

- Choose the sampling cell first: ordered or not, replacement or not
- Count **equally likely** outcomes, or the ratio isn't a probability
- Prove identities by counting one set twice
- Overlapping conditions call for inclusion–exclusion
- Huge factorials: Stirling, inside ratios

Note:
These five sentences are the chapter. The second is the one that separates correct answers from plausible wrong ones. If the audience remembers one result, make it the matching problem: inclusion–exclusion, derangements, and the limit 1 over e, all in a few lines.

### Formulas to remember {#formulas-recap}

| Tool | Formula |
|---|---|
| Multinomial | $n!/(n_1! \cdots n_k!)$ |
| Stars and bars | $\binom{n+k-1}{k}$, positive $\binom{k-1}{n-1}$ |
| Vandermonde | $\sum_j \binom{m}{j}\binom{n}{r-j} = \binom{m+n}{r}$ |
| Derangements | $D_n = n!\sum_{j=0}^n (-1)^j/j!$ |
| Birthday | $1 - e^{-k(k-1)/(2N)}$ |
| Stirling | $n! \sim \sqrt{2\pi n}(n/e)^n$ |

Note:
Six formulas. Each was derived today from the multiplication principle, a division for overcounting, or inclusion–exclusion. In the stars-and-bars line, n is the number of boxes and k the number of balls. Point the audience to the practice problems, which use every line of this table.

### Which tool, when {#which-tool}

A guide for the next combinatorial probability question.

```mermaid
flowchart TD
  Q["Objects identical?"] -->|yes| SB["Stars and bars, count only"]
  Q -->|no| O["Conditions overlap?"]
  O -->|yes| IE["Inclusion–exclusion"]
  O -->|no| G["Labelled groups?"]
  G -->|yes| MN["Multinomial"]
  G -->|no| BC["Four-way sampling table"]
```

Note:
Walk through two examples. Letters in envelopes: distinguishable letters, overlapping "own envelope" events, so inclusion–exclusion. Dealing bridge hands: labelled groups of 13, so multinomial. The label "count only" on the stars-and-bars branch is the warning from the start of the session: never use those fillings as equally likely outcomes.

### What's next {#whats-next book=s-stepping-up}

- Hypergeometric and multinomial distributions: Vandermonde and multinomials with probabilities attached
- Permutation tests count rearrangements of data
- Stirling returns in the normal approximation to the binomial
- Next chapter, **Conditioning and Bayes**: evidence changes which outcomes remain possible

Note:
This chapter has no postgraduate tier: counting becomes a tool in later chapters rather than a topic. The next chapter changes the setting. Today every probability was fixed before anything happened. Once you see the first card, the remaining outcomes change, and conditional probability is the arithmetic of that change.
