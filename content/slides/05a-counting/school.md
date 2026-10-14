---
title: Counting
subtitle: How many ways can it happen, without listing them all?
notes: |
  Today's question is how to count outcomes too many to list. Every classical probability is a ratio of two counts, so a good count is the whole job.
---

# Introduction

A probability is a ratio of two counts, and most counts are too big to list.

Note:
This section poses the drama-club question, reminds the class of the counting rule from the previous chapter, and lays out the route for the session.

### The drama-club question {#hook}

- The drama club has **10 members**: 6 boys and 4 girls
- A committee of **5** is drawn from a hat
- How likely is it to have **at least 2 girls**?
- There are **252** possible committees

> [!KEY]
> You need two counts, and you don't want to list either of them.

Note:
Open with the scenario that runs through the whole chapter. Ask the room to guess the probability before any working: most people guess near one half, because girls are only 40% of the club. The real answer, about 0.74, comes at the end of the session. Stress that 252 committees is already too many to list by hand, and a five-card hand from a pack has more than two and a half million.

### What you already know {#already-know}

- With equally likely outcomes, $P(A) = \dfrac{\text{outcomes in } A}{\text{outcomes in } S}$
- The complement rule: $P(A^c) = 1 - P(A)$
- Today adds the missing skill: **counting the outcomes** without a list

Note:
Link back to the previous chapter. Its counting rule was exact, but every example there had a sample space small enough to write out, like two dice with 36 outcomes. The complement rule matters today too, because "at least" questions are often fastest through the complement. Everything new in this session is about producing the two counts.

### The road ahead {#roadmap}

The session builds counts step by step, then turns them into probabilities.

```mermaid
flowchart LR
  A["Multiply steps"] --> B["Arrangements"]
  B --> C["Repeats, blocks, circles"]
  C --> D["Selections"]
  D --> E["Probabilities"]
```

Note:
First the one rule everything rests on, multiplying across steps. Then arrangements in a row, with the three twists that exams love: repeated letters, objects that must stay together, and round tables. Then selections, where order stops mattering. Finally the worked example, which answers the drama-club question.

# Building counts

Note:
This section builds every arrangement formula from a single rule: multiply across steps, add across separate cases.

## Steps and cases

### Multiply across steps {#multiplication book=s-the-idea}

Director, then stage manager, from 10 members, one job each:

```mermaid
flowchart LR
  S["Start"] -->|"10 choices"| D["Director chosen"]
  D -->|"9 choices"| M["Stage manager chosen"]
```

$$10 \times 9 = 90 \text{ ways}$$

> [!TIP]
> Multiply across steps. Add across cases that can't overlap.

Note:
State the multiplication principle in words: if step one has m ways and step two has n ways whatever happened at step one, the task has m times n ways. The phrase "whatever happened" matters, because the count at step two must not depend on which person was picked first. The addition principle is the partner rule: 3 named boys or 2 named girls give 5 choices, because nobody is in both groups.

### Factorials and arrangements {#factorials book=s-the-idea}

- All 10 members in a row for a photo: $10 \times 9 \times \cdots \times 1 = 10! = 3628800$
- By agreement, $0! = 1$
- An arrangement of $r$ from $n$ distinct objects is a **permutation**, ${}^nP_r$

$${}^nP_r = \frac{n!}{(n-r)!}, \qquad {}^{10}P_2 = 90$$

Note:
The photograph is the multiplication principle run to the end: 10 choices for the first place, 9 for the next, down to 1. Factorials grow very fast; 10 factorial is already over three and a half million. The formula for nPr is the same product stopped after r steps, which is why the leftover (n minus r) factorial is divided out. Check it against the director and stage-manager count from the last slide.

## Repeats, blocks, and circles

### Identical objects {#identical book=s-the-idea}

- ORANGE has 6 different letters: $6! = 720$ orders
- BANANA has A three times and N twice
- Each distinct word appears $3! \times 2! = 12$ times among the 720

$$\frac{6!}{3!\,2!} = 60$$

> [!QUESTION] Why divide rather than subtract?
> Every word is repeated the same number of times, 12, so the repeats form equal groups.

Note:
Write out a few BANANA arrangements with the A tiles labelled A1, A2, A3 to show the overcount. Swapping labelled A tiles gives 3 factorial versions of one word, and swapping the N tiles doubles that. Because every distinct word is counted exactly 12 times, division fixes the overcount. Subtraction would only work if you knew how many extras there were, and division tells you directly.

### Together, never together, fixed {#restrictions book=s-the-idea}

- **Always together:** glue into one block, arrange the units, then arrange inside the block
- **Never together:** total minus the "together" count
- **Fixed position:** place that object first, arrange the rest

> [!WARNING]
> "Not all together" and "no two together" are different questions with different answers.

Note:
These three moves cover most restriction questions in board exams. The worked example uses the first two on the word ORANGE. Flag the warning now and come back to it in the worked example: for ORANGE the vowels are not all together in 576 arrangements, but no two vowels are adjacent in only 144. Students who mix these up lose marks on questions they could otherwise solve.

### Round a table {#circular book=s-the-idea}

- Turning everyone one seat changes no one's neighbours
- Fix one person, arrange the rest in a row: $(n-1)!$
- A necklace can also be flipped: $(n-1)!/2$

> [!QUESTION] Eight friends, and Asha and Ravi won't sit together?
> All seatings $7! = 5040$, together $6! \times 2 = 1440$, so $3600$ apart.

Note:
Draw a circle with 4 names and turn it to show the rotations are the same seating. Fixing one person removes the turning, so the other n minus 1 fill the remaining seats in a row. For the question, glue Asha and Ravi into one unit: 7 units round a table give 6 factorial seatings, times 2 for their order. Don't halve for people: a person's left and right are different seats.

# Selections and probability

Note:
This section drops order, builds combinations and Pascal's rule, and turns counts into probabilities.

### When order doesn't matter {#combinations book=s-the-idea}

- A committee has no first or last member
- Order the 5 chosen people: ${}^{10}P_5 = 30240$ arrangements
- Each committee appears $5! = 120$ times

$$\binom{10}{5} = \frac{30240}{120} = 252$$

> [!QUESTION] How do I know whether order matters?
> Swap two chosen people. If the outcome is the same, use ${}^nC_r$.

Note:
This is the BANANA trick again: an overcount where every outcome is repeated the same number of times. In general nPr equals r factorial times nCr. Give the swap test as the habit for every question: swapping the director and the stage manager changes the outcome, so that was a permutation; swapping two committee members does not, so this is a combination. Also mention the symmetry: choosing 5 to serve is choosing 5 to stay off.

### Pascal's rule {#pascal book=s-the-idea}

Split the committees by whether Meera is on them.

```mermaid
flowchart TD
  A["All committees of 5 from 10: 252"] --> B["With Meera: 4 more from 9 = 126"]
  A --> C["Without Meera: 5 from 9 = 126"]
```

$$\binom{n}{r} + \binom{n}{r-1} = \binom{n+1}{r}$$

Note:
Each committee either contains Meera or it does not, and no committee does both, so the two counts add. That is the whole proof of Pascal's rule, and it is shorter than the algebra. With Meera on board you need 4 more from the other 9; without her you need all 5 from those 9. Both are 126, which sums to 252. The rule builds each row of Pascal's triangle from the row before.

### From counts to probabilities {#to-probability book=s-the-idea}

- Drawn from a hat, all 252 committees are **equally likely**
- Every probability is a ratio of two counts
- "At least" and "at most" split into exact cases that you add
- When the unwanted cases are fewer, count the complement

Note:
This slide connects back to the previous chapter. The counting rule needs equally likely outcomes, and drawing names from a hat gives exactly that. The two habits on the slide do most of the work in exam questions: break "at least" into exact cases, and look for a shorter complement. The worked example uses both.

### The six formulas {#formulas book=s-the-formulas-you-need}

| Situation | Count |
|---|---|
| All $n$ in a row | $n!$ |
| Arrange $r$ of $n$ | ${}^nP_r = n!/(n-r)!$ |
| Row with $p$, $q$, $r$ alike | $n!/(p!\,q!\,r!)$ |
| Round table | $(n-1)!$ |
| Choose $r$ of $n$ | $\binom{n}{r} = n!/(r!(n-r)!)$ |
| Pascal's rule | $\binom{n}{r} + \binom{n}{r-1} = \binom{n+1}{r}$ |

Note:
Six formulas, and every one follows from the multiplication principle plus division for overcounting. Ask the class which situation each earlier example fits: the photograph, the director and stage manager, BANANA, Asha and Ravi, and the committee. The link nPr equals r factorial times nCr connects the second and fifth lines.

# The worked example

Note:
This section works the two-part example from the chapter: an arrangement with a restriction, then the drama-club probability.

### Vowels in ORANGE {#orange book=s-a-worked-example}

- **Total:** $6! = 720$
- **Vowels O, A, E glued:** 4 units in $4! = 24$ ways, $3! = 6$ inside, so $144$
- **Not all together:** $720 - 144 = 576$
- **No two adjacent:** consonants $3! = 6$, vowels in 3 of 4 gaps ${}^4P_3 = 24$, so $144$

Note:
Steps one to three of part one, as in the chapter. The fourth line answers the stricter question from the warning earlier: arrange R, N, and G first, which leaves 4 gaps, then put the 3 different vowels in 3 different gaps. The two answers, 576 and 144, show why reading the question carefully matters. An arrangement such as O A R N G E is in the first count but not the second.

### Committees by number of girls {#committee-cases book=s-a-worked-example}

Committees of 5 from 6 boys and 4 girls, sorted by girls:

```mermaid
xychart-beta
  title "Committees of 5 by number of girls"
  x-axis "Girls" [0, 1, 2, 3, 4]
  y-axis "Committees" 0 --> 130
  bar [6, 60, 120, 60, 6]
```

Note:
Each bar is a product of two combinations: girls chosen from 4 times boys chosen from 6. For example, 2 girls gives 4C2 times 6C3, which is 6 times 20, or 120. The five bars add to 252, which checks the total. The two left-hand bars are the unwanted cases, and they hold only 66 committees, so the complement is the short route.

### At least two girls {#committee-answer book=s-a-worked-example}

$$P(\text{at least 2 girls}) = 1 - \frac{\binom{6}{5} + \binom{4}{1}\binom{6}{4}}{\binom{10}{5}} = 1 - \frac{6 + 60}{252}$$

$$= \frac{186}{252} = \frac{31}{42} \approx 0.738$$

> [!QUESTION] Why not choose 2 girls first, then any 3 of the other 8?
> That counts a 3-girl committee three times, once for each pair of its girls.

Note:
Compare the answer with the guesses from the start of the session. About three committees in four have two or more girls, even though girls make up only 40% of the club. The anticipated question is the most common error in these problems. Picking "the first two girls" labels them, and a committee with 3 girls can be built from any of its 3 pairs.

### Common mistakes {#mistakes book=s-common-mistakes}

- Using ${}^nP_r$ for a selection, overcounting by $r!$
- Forgetting to divide for identical objects: BANANA is 60, not 720
- Confusing "not all together" with "no two together"
- Choosing the minimum first for "at least", which overcounts

Note:
Every item on this slide appeared earlier, so use it as a recap. Ask the class to attach an example to each one: the committee, BANANA, ORANGE, and the 2-girls-first shortcut. Add the round-table slip from earlier as a fifth: seating people round a table as if in a row gives n factorial instead of n minus 1 factorial.

# Summary

Note:
We close with the ideas to keep, a guide for choosing a formula, and what the next tier and chapter add.

### Key ideas {#key-ideas}

- Every count is built by **multiplying steps** and **adding separate cases**
- Overcounting by a fixed factor is fixed by **dividing**
- Order matters for arrangements, not for selections
- Classical probability is a **ratio of two counts**

Note:
These four sentences are the chapter. The second one is the thread that ties BANANA, round tables, and combinations together: each time, every outcome was counted the same number of times, so dividing removed the repeats. If students keep one habit, it is the swap test for whether order matters.

### Which formula, when {#decision-guide}

A guide for the next counting question.

```mermaid
flowchart TD
  Q["Does order matter?"] -->|no| C["Combination nCr"]
  Q -->|yes| R["Any repeated objects?"]
  R -->|yes| M["n! divided by repeat factorials"]
  R -->|no| T["Round table?"]
  T -->|yes| CI["(n − 1)!"]
  T -->|no| P["Permutation nPr"]
```

Note:
Walk the class through two earlier examples using the chart. The committee: order does not matter, so combination. BANANA: order matters and letters repeat, so divide by repeat factorials. Restrictions sit on top of any branch: glue blocks for "together", subtract for "never together".

### What's next {#whats-next book=s-stepping-up}

- The undergraduate tier: the four ways to sample, balls in boxes, and letters in the wrong envelopes
- It also approximates huge factorials with Stirling's formula
- The next chapter, **Conditioning and Bayes**: evidence that arrives part-way through changes which outcomes are still possible

Note:
The undergraduate tier extends today's tools to distributing identical objects, overlapping conditions through inclusion and exclusion, and counts too large to compute exactly. The next chapter changes a different assumption: today every probability was fixed before anything happened. When you learn something, such as the first card dealt, the counts change, and conditional probability handles that.
