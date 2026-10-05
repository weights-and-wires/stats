---
title: Several variables at once
subtitle: Joint tables, conditionals, independence, and the average of a sum
notes: |
  Welcome. Every tool so far has described one quantity at a time: one mean, one spread, one distribution. Today we look at two quantities together, because the questions that matter at work almost always involve a pair. By the end you will be able to read a two-way table four different ways and test whether two things are connected.
---

# Introduction

What happens when the quantities you care about are tangled together?

Note:
This section sets up the problem. We start with a familiar situation, a marked quiz, and see why looking at one question at a time misses something important.

### Two questions, one quiz {#hook video=quiz book=s-the-idea}

Your teacher hands back a two-question quiz to 40 students.

- How did the class do on Q1? One variable answers that.
- Does getting Q1 right say anything about Q2? One variable can't answer that.
- To see a connection, you must look at both answers, for every student, together.

> [!KEY]
> A connection between two quantities lives in their joint behaviour, not in either one alone.

Note:
Start with the quiz because everyone has sat one. The first question, how the class did on Q1, is the kind of question earlier chapters handled: one variable, one distribution. The second question is different. It asks whether two things move together, and no amount of studying Q1 by itself answers it. Stress that the same shape of question appears at work: do customers who open the email also buy, do late deliveries go with bad reviews. Next, a quick reminder of what we already have.

### What you already know {#already-know book=s-the-idea}

- Probabilities lie between 0 and 1, and all outcomes together make 1.
- A random variable turns an outcome into a number.
- The average, or expectation, is the probability-weighted mean of the values.
- Earlier chapters described one variable at a time.

> [!QUESTION] Why not study each variable separately and compare?
> Separate summaries throw away which answers belong to the same person, and that pairing is where any connection lives.

Note:
Remind the room of the vocabulary we lean on today: probabilities add to 1, a random variable is a number attached to an outcome, and expectation is a weighted average. The previous chapter gave a family of named distributions, each describing one quantity. The question on the slide comes up every time: why not keep using those one-variable tools? The answer is that separate summaries lose the pairing. Once you split the class into a Q1 list and a Q2 list, you can no longer tell who got both right. Here is where we are heading.

### Roadmap {#roadmap}

```mermaid
flowchart LR
  A["Joint table"] --> B["Marginals"]
  A --> C["Conditionals"]
  B --> D["Independence test"]
  C --> D
  D --> E["Average of a sum"]
```

- Read one table four ways, then test for a connection.
- Finish with a rule about sums that never needs independence.

Note:
This is the whole talk on one slide. Everything comes out of one object, the joint table. Adding along its edges gives marginals. Restricting to one row gives conditionals. Comparing the two tells us whether the variables are independent. The last part is a surprisingly robust rule: the average of a sum is the sum of the averages, connected or not. Let's build the table.

# Reading a joint table

Joint, marginal, and conditional: three views of the same counts.

Note:
In this section we build the joint distribution from raw counts and then read it three ways. Keep the quiz table in view; every number today comes from it.

## The joint distribution

### The quiz in a table {#quiz-table video=quiz book=s-the-idea}

$X = 1$ if Q1 is right, $Y = 1$ if Q2 is right. Counting all 40 students by their pair of answers:

| | $Y = 0$ (Q2 wrong) | $Y = 1$ (Q2 right) | Row total |
|---|---|---|---|
| $X = 0$ (Q1 wrong) | 8 | 12 | 20 |
| $X = 1$ (Q1 right) | 5 | 15 | 20 |
| Column total | 13 | 27 | 40 |

- Each student lands in exactly one of the four cells.

Note:
Walk through the table cell by cell. Eight students missed both questions. Twelve got only Q2. Five got only Q1. Fifteen got both. Point out that every student sits in exactly one cell, which is why the four counts add to 40. This kind of table is called a two-way table or a cross-tab, and it is one of the most common objects in any business report. Next we turn counts into probabilities.

### From counts to the joint distribution {#joint video=joint book=s-the-idea}

Divide every cell by 40:

$$P(X = x, Y = y) = \frac{\text{count in that cell}}{n}$$

| | $Y = 0$ | $Y = 1$ |
|---|---|---|
| $X = 0$ | 0.200 | 0.300 |
| $X = 1$ | 0.125 | 0.375 |

- The four probabilities sum to 1: a quick check on the counting.

> [!QUESTION] Why bother dividing by 40?
> Probabilities let you compare tables of different sizes and plug straight into formulas.

Note:
The joint distribution is the probability of every combination of outcomes, all in one table. Here 0.200 is the chance a randomly chosen student missed both, and 0.375 is the chance they got both. Always check that the cells sum to 1; if they don't, someone was miscounted. Someone usually asks why we bother converting from counts. Probabilities don't depend on class size, so a table from a class of 40 and one from a class of 400 become directly comparable. Next, we add along the edges.

## Marginals and conditionals

### Marginals: add along the edges {#marginals video=marginal book=s-the-idea}

$$P(X = x) = \sum_{y} P(X = x, Y = y)$$

- Row for $X = 1$: $0.125 + 0.375 = 0.5$
- Column for $Y = 1$: $0.300 + 0.375 = 0.675$
- These are the answers you'd get by studying each question alone.

> [!KEY]
> The marginal is the one-variable distribution from earlier chapters, sitting inside the joint table as its row and column sums.

Note:
A marginal distribution is one variable on its own, ignoring the other. You get it by adding across a row or down a column, which is where the name comes from: the totals sit in the margins. The marginal for Q1 says half the class got it right. The marginal for Q2 says 67.5 percent did. Stress the key idea: nothing is lost going from the joint to the marginals, but something is lost going back. You can't rebuild the joint table from the margins alone. Next, conditionals.

### Conditionals: shrink the world, then rescale {#conditionals video=conditional book=s-the-idea}

$$P(Y = y \mid X = x) = \frac{P(X = x, Y = y)}{P(X = x)}$$

- Keep only the 20 students with $X = 1$.
- Of those, 15 got Q2 right: $P(Y = 1 \mid X = 1) = 15/20 = 0.75$.
- Compare the marginal $P(Y = 1) = 0.675$.

> [!QUESTION] Is that the same as $P(X = 1 \mid Y = 1)$?
> No. That divides by the Q2-right column, 27: $15/27 \approx 0.56$. Swapping the condition swaps the denominator.

Note:
A conditional distribution answers: once I know X, what is the distribution of Y? Knowing X equals 1 throws away the whole X equals 0 row. Twenty students remain, and they are the whole world for this question. Dividing by P of X equals 1 in the formula does the same rescaling with probabilities. Spend a moment on the question: the reverse conditional uses the same cell, 15, but a different total. In medicine this matters a great deal: the chance a sick person tests positive is not the chance a positive tester is sick. Next, a picture of the gap.

### Does Q1 change the odds on Q2? {#conditional-chart book=d-why-the-rules-are-true}

```mermaid
xychart-beta
  title "Chance of getting Q2 right"
  x-axis ["Q1 wrong", "All students", "Q1 right"]
  y-axis "P(Y = 1)" 0 --> 1
  bar [0.6, 0.675, 0.75]
```

- Q1 wrong: $12/20 = 0.60$. Q1 right: $15/20 = 0.75$.
- The gap between the bars is what "connected" means.

Note:
Here are the three numbers side by side. Among students who missed Q1, 60 percent got Q2 right. Among all students, 67.5 percent did. Among those who got Q1 right, 75 percent did. The middle bar is the weighted average of the outer two, because half the class is in each row. If the three bars were the same height, knowing Q1 would tell you nothing about Q2. They aren't, and the next section turns that observation into an exact test.

# Independence

When knowing one variable tells you nothing about the other.

Note:
We have seen a gap between a conditional and a marginal. This section names the situation where that gap is zero, independence, and gives a test you can run on any table.

### What independence means {#independence video=independence book=s-the-idea}

$X$ and $Y$ are **independent** when knowing $X$ doesn't change the odds for $Y$:

$$P(X = x, Y = y) = P(X = x)\, P(Y = y) \text{ for every } x, y$$

- It follows from the conditional formula: if $P(Y = y \mid X = x) = P(Y = y)$, the joint becomes a product.
- You don't guess independence. You multiply and compare.

Note:
Independence has an exact test: every cell of the joint table must equal the product of its row and column marginals. The product rule is not a separate definition. Rearranging the conditional formula gives joint equals marginal times conditional, and if the conditional equals the marginal, you get the product. Stress the habit: never assume two things are independent because they look unrelated. Run the test. Let's run it on the quiz.

### The product test on the quiz {#product-test video=independence book=s-a-worked-example}

```mermaid
xychart-beta
  title "Joint table: actual bars, independence line"
  x-axis ["X=0 Y=0", "X=0 Y=1", "X=1 Y=0", "X=1 Y=1"]
  y-axis "Probability" 0 --> 0.4
  bar [0.2, 0.3, 0.125, 0.375]
  line [0.1625, 0.3375, 0.1625, 0.3375]
```

- If independent: $P(X{=}1, Y{=}1) = 0.5 \times 0.675 = 0.3375$.
- Actual: $0.375$. The test fails, so the questions are connected.

Note:
The bars are the real joint probabilities. The line shows what each cell would be if the questions were independent: row marginal times column marginal. The both-right cell is 0.375 against an independent value of 0.3375, and the both-wrong cell is 0.2 against 0.1625. Students cluster in the agree cells, both right or both wrong, more than independence predicts. One failing cell is enough to show dependence. Next, two confusions that trip people up.

### Two traps with independence {#independence-traps book=d-the-classic-confusions-taken-apart}

- **Independent is not mutually exclusive.** "Q1 right" and "Q1 wrong" can't both happen, so knowing one tells you the other for certain. That is maximum dependence.
- **One matching cell proves nothing in a big table.** To show independence, check every cell. To show dependence, one failing cell is enough.

> [!QUESTION] Is one cell enough in a two-by-two table?
> Yes. In a two-by-two table, one cell obeying the product rule forces the other three to obey it.

Note:
Two confusions come up in every class. First, people say "independent" when they mean "can't happen together". Those are opposites: if two outcomes exclude each other, learning one happened tells you for certain the other didn't. Second, one cell matching the product rule is not enough in a larger table. A three-by-three table can match in its first cell and still have an empty cell where independence predicts several people. The two-by-two table is special, as the question explains. Next, sums.

# Sums of variables

The average of a total, and what dependence does to its spread.

Note:
The last content section asks about the total score, X plus Y. It gives one rule that holds no matter how the variables are connected, and shows what dependence does change.

### The average of a sum always adds {#sum-adds video=sum-adds book=s-the-formulas-you-need}

$$\mathbb{E}[X + Y] = \mathbb{E}[X] + \mathbb{E}[Y]$$

- True whether or not $X$ and $Y$ are independent.
- Every cell is counted once: its $x$ part goes to $\mathbb{E}[X]$, its $y$ part to $\mathbb{E}[Y]$.

> [!QUESTION] Two colleagues share a commute and the same traffic jams. Does the rule still hold?
> Yes. Their times are dependent, yet the average combined time is the sum of the two averages.

Note:
This fact matters more than it looks. The average of a sum is the sum of the averages, always. The reason is bookkeeping: when you average x plus y over every cell of the table, the x parts add up to the average of X and the y parts to the average of Y. Nothing in that argument asks whether the cells obey the product rule. In the commute example, a shared traffic jam makes the times dependent, but the average total still adds. Let's check this on the quiz.

### Worked example, steps 1 to 3 {#worked-1 video=worked book=s-a-worked-example}

**Step 1.** Probabilities: $0.200, 0.300, 0.125, 0.375$, summing to 1.

**Step 2.** Marginals: $P(X{=}1) = 0.5$ and $P(Y{=}1) = 0.675$.

**Step 3.** Independence check:

$$0.5 \times 0.675 = 0.3375 \ne 0.375$$

- The questions are not independent.

Note:
Here is the full worked example, in two slides. The first three steps recap what we have done: divide by 40, add rows and columns, and test the product rule. The test fails. Keep that result in mind, because the next slide computes the average total score and shows the dependence doesn't disturb it.

### Worked example, steps 4 and 5 {#worked-2 video=worked book=s-a-worked-example}

**Step 4.** Averages on each question:

$$\mathbb{E}[X] = 0.5, \qquad \mathbb{E}[Y] = 0(0.325) + 1(0.675) = 0.675$$

**Step 5.** Add, then check against every cell:

$$0(0.200) + 1(0.300) + 1(0.125) + 2(0.375) = 1.175 = 0.5 + 0.675$$

- The class averages 1.175 marks out of 2, despite the dependence.

Note:
For a zero-one variable, the average is the probability of a 1, so E of X is 0.5 and E of Y is 0.675. Adding gives 1.175. Then the direct check: each cell's total score times its probability. Missed both scores 0, the two mixed cells score 1, both right scores 2. The sum is again 1.175. The two routes agree even though Step 3 showed dependence. Next: if the average doesn't care about dependence, what does?

### What dependence does change: the spread {#spread book=d-what-dependence-does-to-the-spread}

```mermaid
xychart-beta
  title "Total score X + Y"
  x-axis "Total marks" [0, 1, 2]
  y-axis "Probability" 0 --> 0.5
  bar [0.2, 0.425, 0.375]
```

- $\operatorname{Var}(X + Y) = 0.544$, but $\operatorname{Var}(X) + \operatorname{Var}(Y) = 0.25 + 0.219 = 0.469$.
- Scores pile up at 0 and 2, so the total varies more than the parts suggest.

Note:
The total is 0 for 8 students, 1 for 17, and 2 for 15, which gives the chart. Its variance works out to 0.544. Each question alone has variance 0.25 and 0.219, adding to only 0.469. The extra spread comes from students who get both right or both wrong more often than independence predicts. The gap, 0.075, is twice the excess of 0.375 over 0.3375; that excess is called the covariance, which the next level of this course builds on. Next, the mistakes to avoid.

### Common mistakes {#mistakes video=mistakes book=s-common-mistakes}

- Dividing a conditional by the grand total (40) instead of the row total (20).
- Confusing joint with conditional: 0.375 is not 0.75.
- Assuming independence instead of multiplying and checking.
- Thinking "averages of sums add" means "everything about a sum adds".
- Swapping which variable is the row and which is the column.

> [!WARNING]
> Every mistake here gives a plausible-looking number. Check which total you divided by.

Note:
Five mistakes come up again and again. The first two are about denominators: a conditional divides by the row you restricted to, and a joint divides by everything. The third is skipping the independence test. The fourth is the spread trap from the previous slide. The fifth is mixing up rows and columns, which silently swaps a conditional. Stress the warning: none of these produce a silly-looking answer, so the check has to be deliberate. Let's summarise.

# Summary

What to keep, and where it leads.

Note:
Three short slides: the key ideas, a guide for which calculation answers which question, and what the next chapter does with these ideas.

### Key ideas {#key-ideas video=where-next book=s-the-formulas-you-need}

| Question | Calculation | Quiz value |
|---|---|---|
| Both together? | Joint: cell over $n$ | $P(X{=}1,Y{=}1) = 0.375$ |
| One alone? | Marginal: row or column sum | $P(Y{=}1) = 0.675$ |
| One, given the other? | Conditional: joint over marginal | $P(Y{=}1 \mid X{=}1) = 0.75$ |
| Connected? | Every joint equals product of marginals? | $0.375 \ne 0.3375$ |
| Average total? | $\mathbb{E}[X] + \mathbb{E}[Y]$, always | $1.175$ |

Note:
Here is the whole chapter in one table. Each row is a question you might ask of two variables, the calculation that answers it, and the value from the quiz. Read the rows aloud and ask the room to recall where each number came from. The last row is the one people forget: the average of a sum adds, with or without independence. Next, a decision guide.

### Which calculation when {#which-when}

```mermaid
flowchart TD
  Q["What do you want to know?"] --> A{"About one variable or both?"}
  A -->|"One, ignoring the other"| M["Marginal: add the row or column"]
  A -->|"One, given the other"| C["Conditional: divide by that row total"]
  A -->|"Both together"| J["Joint: divide the cell by n"]
  J --> I{"Every cell equals row × column?"}
  I -->|"Yes"| Ind["Independent"]
  I -->|"No"| Dep["Connected"]
```

> [!QUESTION] How is this used at work?
> Any cross-tab, such as campaign by conversion or region by churn, is a joint table, read exactly this way.

Note:
Use this as a decision guide when facing a two-way table. First decide whether the question is about one variable ignoring the other, one variable given the other, or both together. That choice tells you which total to divide by. For connection, run the product test on every cell. The question on the slide is the one professionals ask: every cross-tab in a dashboard is a joint table, and these are the four readings of it. Last slide: what comes next.

### What's next {#whats-next video=where-next book=s-stepping-up}

- A statistic, such as a sample average, is a function of many random variables.
- So a statistic has a distribution of its own: the next chapter, **sampling distributions**.
- With more than two values, or a continuum, tables become formulas and the same rules still hold.

> [!TIP]
> Keep the habit: before combining two quantities, ask how they move together.

Note:
Close by pointing forward. Today we combined two variables into a sum and found its average and spread. A sample average combines many variables in the same way, so it too has a distribution, and that is the subject of the next chapter, sampling distributions. For anyone going further, the same ideas return with continuous variables, where summing a row becomes integrating. Thank the room and take questions.
