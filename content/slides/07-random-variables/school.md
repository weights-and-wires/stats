---
title: Random variables
subtitle: Turning an uncertain outcome into a number you can calculate with
notes: |
  Today's question is how you turn an uncertain outcome into a number you can calculate with. We use one running example, the sum of two dice, and by the end you will have three tools: the mass function, the distribution function, and the density.
---

# Introduction

How do you turn an uncertain outcome into a number?

Note:
Start with the problem, not the definitions. Everyone here has made a plan around a number they did not know in advance.

### A number you plan around {#hook book=s-the-idea}

- Board game: will your two dice total enough to reach the good square?
- Shop: how many phone covers will sell tomorrow?
- Commute: how long will you wait for the bus?
- Each total from 2 to 12 is possible, but they are not equally likely

> [!KEY]
> Knowing how likely each value is turns a guess into a plan.

Note:
Open with the board game, then point out that the same shape of question turns up at work: tomorrow's sales, today's wait. In every case the thing you care about is a number, and you do not know it before you look. Stress the last bullet: possible is not the same as equally likely. The rest of the session is about measuring how likely each value is.

### What you already have {#already-know}

- The last chapter gave you the probability of one **event** at a time
- "The two faces match" or "the sum is above nine" are events
- Probabilities never go negative, and the certain event has probability 1
- Missing: a way to describe every value a number can take, all at once

Note:
Link back to the previous chapter. The tools there answer questions about events, one at a time. That works, but it does not scale: you do not want to ask eleven separate questions to describe the sum of two dice. What we add today is a single object that describes the whole spread of values. The rules of probability you already know carry over unchanged.

### The road ahead {#roadmap}

1. **Random variables and mass functions:** a rule that turns outcomes into numbers
2. **Running totals:** the cumulative distribution function
3. **Continuous random variables:** when probability becomes area
4. **Summary:** the formulas, the mistakes, and what comes next

Note:
Here is the plan. We start with values you can list, like dice totals, where probabilities are bars you count. Then we build running totals, which answer "at most" questions in one step. Last, we meet quantities you cannot list, like waiting times, where probability becomes area under a curve.

# Random variables and mass functions

Values you can list, probabilities you count.

Note:
This section starts with the definition, then counts our way to the probability of every dice total.

### A rule, not a die {#a-rule video=a-rule book=s-the-idea}

A **random variable** $X$ turns each outcome into a number. Its possible values are written $x$.

```mermaid
flowchart LR
  A["Faces 1 and 1"] --> S2["X = 2"]
  B["Faces 3 and 4"] --> S7["X = 7"]
  C["Faces 5 and 2"] --> S7
  D["Faces 6 and 6"] --> S12["X = 12"]
```

> [!QUESTION] Is the rule random?
> No. The rule is fixed; only the roll is uncertain.

Note:
The outcome of a roll is not a number. It is a pair of faces. The random variable is the rule that sends each pair to one number, here their sum. Point at the diagram: two different pairs land on 7. That many-to-one pattern is why some totals are more likely than others, which is the next slide. Capital X names the rule; lower-case x names a value it might take.

### Count the ways {#count-the-ways video=count-the-ways book=s-a-worked-example}

There are 36 equally likely pairs. Sort them by the sum they give.

```mermaid
xychart-beta
  title "Pairs of faces giving each sum"
  x-axis "Sum x" [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
  y-axis "Number of pairs" 0 --> 7
  bar [1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1]
```

> [!QUESTION] Why isn't each sum 1 in 11?
> Count the ways, not the values: six pairs make 7, one makes 2.

Note:
A sum of 2 needs a one and a one, so there is one way. A sum of 7 comes from one and six, two and five, three and four, and each of those reversed, so six ways. The counts climb from 1 to 6 and fall back to 1, and they add up to 36. Expect someone to ask why all eleven sums are not equally likely. The dice are fair, but the rule groups the pairs unevenly.

### The probability mass function {#mass-function video=mass-function book=s-the-idea}

$$p(x) = P(X = x)$$

Divide each count by 36. A few of the values:

| Sum $x$ | Pairs | $p(x)$ |
|---|---|---|
| 2 | 1 | 1/36 |
| 3 | 2 | 2/36 |
| 4 | 3 | 3/36 |
| 7 | 6 | 6/36 |
| 12 | 1 | 1/36 |

So $p(2) = 1/36$ and $p(7) = 6/36 = 1/6$.

Note:
The probability mass function gives the chance that X lands exactly on x. For dice you get it by dividing each count by 36. Read two values aloud: a total of 2 has probability 1 in 36, a total of 7 has probability 1 in 6. This table is the complete description of X: any question about the sum of two dice can be answered from it.

### Two rules every mass function obeys {#pmf-rules book=s-the-formulas-you-need}

$$p(x) \ge 0 \quad \text{for every } x, \qquad \sum_{x} p(x) = 1$$

- No probability can be negative
- Every roll gives some value, so the probabilities add to 1
- Both follow from what a probability is; they are not extra assumptions

> [!QUESTION] What if my table adds to 0.97?
> A value is missing or a count is wrong. Find it before you use the table.

Note:
These two rules are your first check on any mass function, whether it came from counting or from data. Stress that they are consequences, not assumptions: probabilities are never negative, and something always happens. When a table does not add to 1, the usual cause is a forgotten value, such as leaving out the 12. Every later answer inherits that mistake, so check the total first.

# Running totals

The cumulative distribution function answers "at most" questions in one step.

Note:
Most practical questions are about ranges, not single values: at most, at least, between. This section builds the tool for those.

### The distribution function is a staircase {#running-total video=running-total book=s-the-idea}

$$F(x) = P(X \le x) = \sum_{t \le x} p(t)$$

```mermaid
xychart-beta
  title "F(x) for the sum of two dice"
  x-axis "x" [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
  y-axis "F(x)" 0 --> 1
  bar [0.028, 0.083, 0.167, 0.278, 0.417, 0.583, 0.722, 0.833, 0.917, 0.972, 1]
```

> [!QUESTION] Why does F never go down?
> Raising the cut-off only adds outcomes.

Note:
F of x is a running total of the mass function: everything at or below x. Picture a staircase. It is 0 below 2, jumps by p of x at every value X can take, stays flat in between, and reaches 1 at 12. It is flat between whole numbers because the dice cannot total 4.5. The running total can never fall, because moving the cut-off to the right only adds outcomes to the event.

### Worked example: a total of 4 or less {#worked-example video=worked-example book=s-a-worked-example}

1. The event "4 or less" covers the sums 2, 3, and 4
2. Their counts are 1, 2, and 3 pairs
3. Add and divide by 36:

$$F(4) = p(2) + p(3) + p(4) = \frac{1 + 2 + 3}{36} = \frac{6}{36} = \frac{1}{6}$$

> [!TIP]
> $F(4) = p(7) = 1/6$ is a coincidence of these dice, not a rule.

Note:
Walk through it slowly. The question "what is the chance of 4 or less" is F of 4. Add the bars for 2, 3, and 4, which is 6 pairs out of 36, so one in six. Point out the coincidence: the chance of 4 or less equals the chance of exactly 7. That is a feature of this pair of dice, not something that holds for every random variable.

### At work: "less than" or "at most"? {#less-than book=d-a-second-worked-example-sales-recorded-in-a-shop}

A shop's record of covers sold per day, over 200 days:

| $x$ | Days | $p(x)$ | $F(x)$ |
|---|---|---|---|
| 0 | 18 | 0.09 | 0.09 |
| 1 | 42 | 0.21 | 0.30 |
| 2 | 60 | 0.30 | 0.60 |
| 3 | 44 | 0.22 | 0.82 |
| 4 | 24 | 0.12 | 0.94 |
| 5 | 12 | 0.06 | 1.00 |

- $P(X < 3) = F(2) = 0.60$, but $P(X \le 3) = F(3) = 0.82$
- $P(X > 3) = 1 - F(3) = 0.18$

Note:
Here probabilities come from data rather than counting: divide each day count by 200. Treating these frequencies as probabilities assumes tomorrow behaves like the days you recorded. For a discrete variable, the endpoint matters: less than 3 leaves out the 22 per cent of days with exactly 3 sales. One subtraction also answers "more than 3": about 18 per cent of days, so stocking only 3 of a design leaves the shop short on nearly one day in five.

# Continuous random variables

When you can't list the values, probability becomes area.

Note:
Dice totals come in whole numbers. Waiting times and weights do not, and that breaks the counting approach. This section shows what replaces it.

### When you can't list the values {#area video=area book=s-the-idea}

- The exact weight of a bag of rice, the exact seconds you wait for a bus
- Any value in a stretch of the number line is possible
- You cannot list "every value" between two numbers
- Such an $X$ is **continuous**, and it needs a different tool

> [!QUESTION] Isn't every measurement rounded anyway?
> Recorded values are rounded, but the quantity being measured varies smoothly.

Note:
A continuous random variable can take any value in an interval. There is no list of values to put in a table, so the mass function has nothing to attach to. Someone will point out that a scale only shows two decimals. That is true of the record, but the model describes the underlying quantity, and the continuous tools are what make questions about it answerable.

### The density: probability is area {#density book=s-the-idea}

A bus comes every 10 minutes and you arrive at a random moment. Your wait $X$ has a flat **density** $f(x) = 0.1$ from 0 to 10.

$$P(a \le X \le b) = \int_a^b f(x)\,dx$$

- $P(3 \le X \le 6)$ is a rectangle: width $3 \times$ height $0.1 = 0.3$
- The whole area, $10 \times 0.1$, is exactly 1

Note:
In place of a mass function, a continuous variable has a density, a curve. The density itself is not a probability. Probability is the area under the curve between two points. For the bus, the curve is flat, so every area is a rectangle: a three-minute band has probability 0.3. The total area of 1 plays the same role as "the probabilities add to 1" for a mass function.

### A single point has no area {#single-point video=single-point}

Shrink the band around 3 minutes and watch the probability fall.

```mermaid
xychart-beta
  title "Bus wait: probability of a band"
  x-axis "Band width in minutes" ["3", "1", "0.1", "0.01"]
  y-axis "Probability" 0 --> 0.35
  bar [0.3, 0.1, 0.01, 0.001]
```

> [!QUESTION] So is a wait of exactly 3 minutes impossible?
> No. It has probability 0, yet waits near 3 are common.

Note:
Narrow the band from three minutes to one, to a tenth, to a hundredth. The area shrinks each time, towards zero. A single exact value has no width, so it carries no area: P of X equals 3 is 0. Stress that probability zero does not mean impossible here. The same goes for a height of exactly 170 centimetres: plenty of people are close to it, but nobody hits that infinitely precise value.

### A density is not a probability {#not-a-probability video=not-a-probability book=s-common-mistakes}

$$f(x) \ge 0 \quad \text{for every } x, \qquad \int_{-\infty}^{\infty} f(x)\,dx = 1$$

- Bus every half minute: the wait spreads over 0 to 0.5
- The area must still be 1, so the height is $f(x) = 2$

> [!QUESTION] Can a density be bigger than 1?
> Yes. Only areas must stay at or below 1; a tall, narrow bump is valid.

Note:
A density has its own two rules: never negative, and total area exactly 1. Squeeze the bus wait into half a minute and the curve must rise to height 2 to keep the area at 1. So a density value of 2 is perfectly valid. Height is probability per unit of x, a rate, and it only becomes a probability when you multiply by a width.

### The distribution function rises smoothly {#smooth-f video=smooth-f book=s-the-idea}

$F(x) = P(X \le x)$ is the area from the far left up to $x$. For the bus, $F(x) = x/10$.

```mermaid
xychart-beta
  title "F(x) for the bus wait"
  x-axis "Wait x in minutes" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
  y-axis "F(x)" 0 --> 1
  line [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]
```

> [!QUESTION] Where would I meet F at work?
> An exam percentile is $100 \times F(\text{your score})$.

Note:
The distribution function keeps its meaning, the chance of landing at or below x. For a continuous variable it is the area swept out from the left. At 5 minutes half the area is behind you, so F of 5 is one half. Unlike the dice staircase, this F has no jumps, because no single point carries probability. Percentiles are the everyday version: your percentile places you on F.

### Bars you count, area you measure {#bars-and-area}

Compare a discrete family with a continuous one.

```demo
{ "id": "distribution-explorer", "caption": "Switch between a discrete and a continuous family and watch probability change from bars you count to area you have to measure." }
```

Note:
Use the demo to make the contrast concrete. Show a discrete family first and point out that each bar is a probability you can read off. Then switch to a continuous family and point out that the height is no longer a probability; you need an area. Ask the room which of their own work quantities are discrete and which are continuous.

# Summary

The tools, the traps, and what comes next.

Note:
Pull it together: what to remember, what to avoid, and how to choose the right tool.

### Discrete and continuous side by side {#key-ideas book=s-the-formulas-you-need}

| | Discrete | Continuous |
|---|---|---|
| Describe it with | $p(x) = P(X = x)$ | density $f(x)$ |
| Rules | $p(x) \ge 0$, $\sum_x p(x) = 1$ | $f(x) \ge 0$, $\int f(x)\,dx = 1$ |
| A probability is | a bar | an area, $\int_a^b f(x)\,dx$ |
| $P(X = x)$ | can be positive | always 0 |
| $F(x) = P(X \le x)$ | a staircase | a smooth rise |

Note:
This table is the chapter on one slide. A random variable is a rule that turns each outcome into a number. Discrete ones have a mass function, continuous ones a density, and both obey "never negative, total 1". The distribution function works for both: a staircase when values can be listed, a smooth curve when they cannot.

### Five mistakes to avoid {#mistakes video=mistakes book=s-common-mistakes}

- Treating all 11 dice sums as equally likely
- Leaving a value out, so the table no longer adds to 1
- Reading a density value as a probability
- Mixing up $P(X = x)$, a single bar, with $P(X \le x)$, a running total
- Taking "probability 0" to mean "impossible" for a continuous variable

Note:
These five come up again and again. The first two are counting errors; check the total before using a table. The third and fifth come from forgetting that continuous probability lives in area. The fourth is about reading the question carefully: exactly, or at most? Ask yourself which one the question means before you compute.

### Which tool when {#which-tool}

```mermaid
flowchart TD
  Q["What do you need?"] --> E["Chance of one exact value"]
  Q --> R["Chance of a range"]
  E --> D1["Discrete: read p(x)"]
  E --> C1["Continuous: it is 0"]
  R --> D2["Discrete: add the bars"]
  R --> C2["Continuous: area under f"]
  R --> FF["Either: use F, F(b) − F(a)"]
```

Note:
Here is the decision in one picture. For one exact value, read the mass function, or remember that a continuous variable gives zero. For a range, add bars or measure area. The shortcut for both is the distribution function: F of b minus F of a gives the chance of landing above a and at most b, with one subtraction.

### What comes next {#where-next video=where-next book=s-stepping-up}

- Outcomes are numbers, so you can ask what they are worth **on average**
- And how far from that average they **wander**
- The next chapter, expectation and moments, answers both
- Deeper still: a quantity that is part discrete, part continuous, such as rainfall

Note:
Close by looking forward. Once outcomes are numbers, two questions follow naturally: what is the typical value, and how spread out are the values. The next chapter builds both from the mass function and the density you met today. The next level up handles measurements that mix jumps with smooth growth, such as rainfall, where a dry day is a jump at zero.
