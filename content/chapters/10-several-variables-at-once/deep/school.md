---
tier: school
minutes: 13
sources:
  - title: "NCERT Mathematics Part II, class 12, chapter 13 (Probability)"
    url: "https://ncert.nic.in/textbook/pdf/lemh207.pdf"
  - title: "OpenIntro Statistics, chapters 2 and 3 (contingency tables and conditional probability)"
    url: "https://www.openintro.org/book/os/"
  - title: "Charig, Webb, Payne, and Wickham (1986), Comparison of treatment of renal calculi, BMJ"
    url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC1339981/"
  - title: "Julious and Mullee (1994), Confounding and Simpson's paradox, BMJ"
    url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC2541623/"
  - title: "Stanford Encyclopedia of Philosophy, Simpson's paradox"
    url: "https://plato.stanford.edu/entries/paradox-simpson/"
---

The core tier used one two-by-two table, the quiz, to introduce joint,
marginal, and conditional probabilities, independence, and the rule that
averages of sums add. This page explains why each of those rules has to be
true, works a larger table with three values per variable, shows what
dependence does to the spread of a total, and ends with a real medical
study in which reading a joint table carelessly gives exactly the wrong
answer.

## Why the rules are true

**Marginals add because the cells do not overlap.** The event "the student
got Q1 right" is made of two cells: right on Q1 and wrong on Q2, and right
on both. A student cannot sit in both cells at once, so their probabilities
add: $P(X = 1) = 0.125 + 0.375 = 0.5$. Adding a row is the addition rule for
events that cannot happen together, applied once per row.

**A conditional probability shrinks the world, then rescales.** Knowing
$X = 1$ throws away every student in the $X = 0$ row. Twenty students
remain, and they are the whole world for the question you are asking. Of
them, 15 got Q2 right, so the answer is 15 out of 20. Dividing by
$P(X = 1)$ in the formula does the same thing with probabilities instead of
counts: it rescales the remaining row so that it adds to 1 again.

**The product rule for independence comes from the conditional rule.**
Rearranging the conditional formula gives, for any table,

$$P(X = x, Y = y) = P(X = x)\,P(Y = y \mid X = x)$$

If learning $X$ tells you nothing about $Y$, then
$P(Y = y \mid X = x) = P(Y = y)$, and substituting gives the product
$P(X = x)\,P(Y = y)$. So the product test is not a separate definition; it
is what "knowing $X$ does not change the odds for $Y$" looks like in the
table.

**Averages of sums add, because every cell is counted once.** Write the
average of $X + Y$ as a sum over all four cells of the table:

$$\mathbb{E}[X + Y] = \sum_{\text{cells}} (x + y)\,P(x, y) = \sum_{\text{cells}} x\,P(x, y) + \sum_{\text{cells}} y\,P(x, y)$$

The first sum collects each row's $x$ times the row's total probability,
which is $\mathbb{E}[X]$. The second collects each column's $y$ times the
column total, which is $\mathbb{E}[Y]$. Nothing in this argument asked
whether the cells obey the product rule, which is why independence is not
needed.

## A larger table, worked in full

A survey of 200 households records the number of children, $C$, and the
number of cars, $K$, each capped at 2. The counts are as follows.

| | $K = 0$ | $K = 1$ | $K = 2$ | Row total |
|---|---|---|---|---|
| $C = 0$ | 30 | 14 | 6 | 50 |
| $C = 1$ | 20 | 40 | 20 | 80 |
| $C = 2$ | 10 | 30 | 30 | 70 |
| Column total | 60 | 84 | 56 | 200 |

**Step 1: the marginals.** Divide the totals by 200. The children marginal
is $P(C = 0, 1, 2) = 0.25, 0.40, 0.35$, and the cars marginal is
$P(K = 0, 1, 2) = 0.30, 0.42, 0.28$.

**Step 2: a conditional distribution.** Given $C = 2$, look only at the
bottom row, 70 households:

$$P(K = 0 \mid C = 2) = \tfrac{10}{70} = 0.143, \quad P(K = 1 \mid C = 2) = \tfrac{30}{70} = 0.429, \quad P(K = 2 \mid C = 2) = \tfrac{30}{70} = 0.429$$

These three add to 1, as a conditional distribution must.

**Step 3: an average inside each row.** The average number of cars among
households with two children is

$$\mathbb{E}[K \mid C = 2] = \frac{0(10) + 1(30) + 2(30)}{70} = \frac{90}{70} \approx 1.29$$

The same calculation on the other rows gives $26/50 = 0.52$ for no children
and $80/80 = 1.00$ for one child. More children goes with more cars.

**Step 4: the average of the averages.** The overall average number of
cars is $\mathbb{E}[K] = (84 + 2 \times 56)/200 = 0.98$. Weight each row's
average by the fraction of households in that row and you get the same
number:

$$0.25(0.52) + 0.40(1.00) + 0.35(1.29) = 0.13 + 0.40 + 0.45 = 0.98$$

The overall average is always the weighted average of the row averages.
The undergraduate tier calls this the law of total expectation.

**Step 5: independence.** $P(C = 0, K = 0) = 30/200 = 0.15$, but
$P(C = 0)\,P(K = 0) = 0.25 \times 0.30 = 0.075$. One failing cell is
enough, so $C$ and $K$ are not independent. Childless households are twice
as likely to have no car as independence would predict.

## What dependence does to the spread

The core tier said that dependence leaves the average of a sum alone but
changes its spread. The quiz table shows by how much. The total score
$X + Y$ is 0 for 8 students, 1 for $12 + 5 = 17$, and 2 for 15, so

$$\mathbb{E}[X + Y] = \frac{17 + 2(15)}{40} = 1.175, \qquad \mathbb{E}[(X + Y)^2] = \frac{17 + 4(15)}{40} = 1.925$$

$$\operatorname{Var}(X + Y) = 1.925 - 1.175^2 = 0.544$$

Each question on its own has $\operatorname{Var}(X) = 0.5 \times 0.5 = 0.25$
and $\operatorname{Var}(Y) = 0.675 \times 0.325 = 0.219$, which add to only
0.469. The total varies more than the parts suggest because the questions
move together: a student who gets Q1 right tends to get Q2 right too, so
scores pile up at 0 and 2 rather than spreading evenly. The gap,
$0.544 - 0.469 = 0.075$, is exactly twice the amount by which
$P(X = 1, Y = 1) = 0.375$ exceeds the independent value $0.3375$. The
undergraduate tier names that excess the covariance.

## Try it yourself

A school records how 100 students travel and whether they arrived late on
a given day.

| | Late | On time | Total |
|---|---|---|---|
| Bus | 12 | 38 | 50 |
| Cycle | 3 | 27 | 30 |
| Walk | 5 | 15 | 20 |
| Total | 20 | 80 | 100 |

1. What is $P(\text{late})$, and what is $P(\text{late} \mid \text{bus})$?
2. What is $P(\text{bus} \mid \text{late})$? Why does it differ from the
   second answer to question 1?
3. Are travel mode and lateness independent?

**Answers.**

1. $P(\text{late}) = 20/100 = 0.20$ and
   $P(\text{late} \mid \text{bus}) = 12/50 = 0.24$.
2. $P(\text{bus} \mid \text{late}) = 12/20 = 0.60$. The two conditionals
   divide the same cell, 12, by different totals: the bus row (50) in one
   case and the late column (20) in the other. They answer different
   questions: "how often are bus riders late?" against "how many late
   students came by bus?"
3. No. $P(\text{bus})\,P(\text{late}) = 0.5 \times 0.2 = 0.10$, but
   $P(\text{bus}, \text{late}) = 0.12$. Walkers are late a quarter of the
   time and cyclists a tenth of the time, so the mode of travel changes the
   chance of being late.

## The classic confusions, taken apart

**$P(A \mid B)$ is not $P(B \mid A)$.** In the quiz,
$P(Y = 1 \mid X = 1) = 15/20 = 0.75$, while
$P(X = 1 \mid Y = 1) = 15/27 \approx 0.56$. Swapping the condition swaps
the denominator. In medicine the swap is dangerous: the chance that a sick
person tests positive is not the chance that a person who tests positive is
sick, and the second is the one a patient cares about.

**Independent is not the same as mutually exclusive.** Two outcomes that
cannot happen together, such as "Q1 wrong" and "Q1 right", have joint
probability 0. If each has positive probability, the product of their
probabilities is positive, so the product rule fails. Mutually exclusive
events with positive probability are always dependent: learning that one
happened tells you for certain that the other did not.

**One matching cell does not prove independence.** In a two-by-two table,
one cell obeying the product rule forces the other three to obey it. In a
larger table it does not. The following table, out of 100, has
$P(X = 0, Y = 0) = 0.10 = 0.40 \times 0.25$ in its first cell, yet the
cell with $X = 1$ and $Y = 1$ is empty, where independence would put 7.5.

| | $Y = 0$ | $Y = 1$ | $Y = 2$ | Total |
|---|---|---|---|---|
| $X = 0$ | 10 | 20 | 10 | 40 |
| $X = 1$ | 10 | 0 | 20 | 30 |
| $X = 2$ | 5 | 5 | 20 | 30 |
| Total | 25 | 25 | 50 | 100 |

To show independence, check every cell. To show dependence, one failing
cell is enough.

## A real table that reverses itself

A 1986 study in the *British Medical Journal* compared two treatments for
kidney stones: open surgery (A) and percutaneous nephrolithotomy (B), a
less invasive procedure through a small incision. Taken
over all patients, the success counts were as follows.

| | Successes | Patients | Success rate |
|---|---|---|---|
| Treatment A | 273 | 350 | 78% |
| Treatment B | 289 | 350 | 83% |

Treatment B looks better. Split by stone size, a third variable, as Julious
and Mullee later tabulated the same data, and the
comparison flips.

| | Small stones | Large stones |
|---|---|---|
| Treatment A | 81 of 87 (93%) | 192 of 263 (73%) |
| Treatment B | 234 of 270 (87%) | 55 of 80 (69%) |

Treatment A does better on small stones and better on large stones, yet
worse overall. The explanation is in the joint distribution of treatment
and stone size. Doctors gave the harder cases, large stones, mostly to
treatment A: 263 of its 350 patients had large stones, against 80 of
treatment B's. The overall rate for A is a weighted average dominated by the
hard cases, exactly as Step 4 of the household example weighted the row
averages. This reversal is called **Simpson's paradox**. The lesson for
reading any table is that a marginal comparison can hide a third variable
that is tangled with both of the others, and only a table that includes it
can tell you which treatment is better, and then only if stone size is the
only variable of that kind. [Conditioning and
Bayes](/book/06-conditioning-and-bayes) returns to the paradox with
conditional probability, and [causal questions](/book/26-causal-questions)
asks when splitting by a third variable is the right thing to do.

## Further reading

- [NCERT Mathematics Part II, chapter 13](https://ncert.nic.in/textbook/pdf/lemh207.pdf).
  The sections on conditional probability, the multiplication rule, and
  independent events, with solved board-style examples.
- [OpenIntro Statistics](https://www.openintro.org/book/os/). Chapter 2
  introduces contingency tables with real data, and chapter 3 computes
  marginal and conditional probabilities from them.
- [Julious and Mullee, Confounding and Simpson's paradox](https://pmc.ncbi.nlm.nih.gov/articles/PMC2541623/).
  A short BMJ article that sets out the kidney stone data from Charig and
  colleagues' 1986 study as the stratified table used on this page.
- [Simpson's paradox, Stanford Encyclopedia of Philosophy](https://plato.stanford.edu/entries/paradox-simpson/).
  A careful account of why the reversal happens and what it says about
  drawing conclusions from tables.
