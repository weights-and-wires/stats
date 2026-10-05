---
title: Expectation and moments
subtitle: What a random quantity is worth on average, and how far it strays
notes: |
  Today's question sounds simple: what is a random quantity worth on average, and how far does one outcome stray from that average? By the end you can price a game, or a policy, before you play it, using two numbers instead of a whole distribution.
---

# Introduction

A fair-stall game, two numbers, and the decision they settle.

Note:
We open with a game you can picture, then build the two numbers that decide whether it is worth playing.

### A ₹20 game at the school fair {#the-stall book=s-the-idea video=the-stall}

- A deck of 1,000 cards; one card wins ₹15,000
- Each play costs ₹20
- "Somebody has to win, so why not me?"

> [!KEY]
> The chapter's question: what is a random quantity worth on average, and how far does it stray?

Note:
Start with the stall. Ask the room whether they would pay ₹20, and take a show of hands. Most people answer from gut feeling: the prize is big, the ticket is cheap. By the end of the session we will answer it with arithmetic, and the same arithmetic prices an insurance policy, a warranty, or a sales bonus. Keep this game in mind; we return to it for the worked example.

### What you already know {#already-know book=s-the-idea}

- A random variable $X$ attaches a number to each outcome
- Its distribution lists every value and its probability
- That list is complete, and too long to carry into a decision

> [!QUESTION] Why not keep the whole distribution?
> You can, but a decision needs a summary. An insurer setting a premium needs the centre and the spread, not every probability.

Note:
The previous chapter gave us the full distribution of a random variable. It says everything, which is the problem: nobody carries a whole table into a meeting. This chapter pulls out two summary numbers. The first says where the outcomes are centred. The second says how far a typical outcome wanders from that centre.

### The road ahead {#roadmap}

The session climbs in four steps.

```mermaid
flowchart LR
  A["Expectation: the centre"] --> B["Variance: the spread"]
  B --> C["Worked example: the stall"]
  C --> D["Summary and next steps"]
```

Note:
Here is the plan. First, expectation: the average the outcomes settle on. Second, variance and standard deviation: how far a single outcome strays. Third, we use both on the stall and on a few traps people fall into. We finish with the formulas to keep and what the next chapter does with them.

# Expectation: the average that settles

Weight each outcome by how often it happens.

Note:
The first number is the expectation. We define it, picture it as a balance point, and learn the two rules that make it easy to compute.

### A value it settles towards {#settles book=s-the-idea video=weighted}

Weight each value by its probability and add:

$$\mathbb{E}[X] = \sum_{i=1}^{k} x_i \, p(x_i)$$

- Fair die: every face has weight $1/6$
- $\mathbb{E}[X] = (1+2+3+4+5+6)/6 = 3.5$

> [!QUESTION] Can the expectation be a value $X$ never takes?
> Yes. No roll shows 3.5. It is where the average of many rolls settles.

Note:
Roll a fair die a thousand times and keep a running average: it sits close to 3.5 and stays there. That settling value is the expectation. Stress that it is a weighted average, not the plain average of the distinct values. Here the weights happen to be equal, so it looks like an ordinary average. The next slide shows a case where the weights differ and pull the answer around.

### The balance point {#balance-point book=d-why-these-formulas-and-not-others}

$X$ is 1, 2, or 3 with probabilities 0.2, 0.5, 0.3.

```mermaid
xychart-beta
  title "Balances at E[X] = 2.1"
  x-axis "x" [1, 2, 3]
  y-axis "p(x)" 0 --> 0.6
  bar [0.2, 0.5, 0.3]
```

$\mathbb{E}[X] = 0.2 + 1.0 + 0.9 = 2.1$

Note:
Picture the bars as weights on a thin rod. The expectation is the point where the rod balances. The heavier bar at 3 than at 1 tips the balance slightly right of 2, to 2.1. Why these weights? Play many times: each value turns up a fraction p of the time, so the total divided by the number of plays is the sum of value times p. A rare bar far from the rest drags the balance a long way, which matters for the lottery.

### Expectation of a function of $X$ {#of-a-function book=s-the-idea video=of-a-function}

Keep the same weights; average the new values.

$$\mathbb{E}[g(X)] = \sum_{i=1}^{k} g(x_i)\, p(x_i)$$

- Die, $g(x) = x^2$: $\mathbb{E}[X^2] = 91/6 \approx 15.17$
- Compare $(\mathbb{E}[X])^2 = 3.5^2 = 12.25$

> [!QUESTION] Is $\mathbb{E}[X^2]$ the same as $(\mathbb{E}[X])^2$?
> No: 15.17 against 12.25. You can move $g$ outside only when $g(x) = ax + b$.

Note:
This rule turns a game's payout rules straight into an expected payout. You never need the distribution of the payout itself. Square each face, keep the one-sixth weights, and add: 91 over 6. A game that pays the square of a die roll for a ₹15 fee is very slightly in your favour, at about ₹15.17. Squaring the average instead gives 12.25 and the wrong decision. That gap reappears in a moment as the variance.

### Linearity: shift and scale {#linearity book=s-the-idea video=linearity}

$$\mathbb{E}[aX + b] = a\,\mathbb{E}[X] + b$$

- Prize = die face in rupees: $\mathbb{E}[X] = 3.5$
- Add a ₹5 bonus: expected prize 8.5
- Double every prize: expected prize 7

> [!TIP]
> Linearity holds whatever the shape of the distribution.

Note:
Expectation behaves the way you hope it would. Add ₹5 to every prize and every weight slides five to the right, so the balance point does too. Double every prize and the balance point doubles. This is linearity. It needs nothing about the shape of the distribution, which is why it is the workhorse behind most quick calculations. Next, a place many of you have met expectation without naming it: exam guessing.

### Should you guess? Negative marking {#negative-marking book=d-where-this-shows-up-negative-marking-in-entrance-examinations}

Four options, $+4$ if right, $-1$ if wrong.

$$\mathbb{E}[X] = 4 \times \tfrac14 + (-1) \times \tfrac34 = 0.25$$

- Rule out one option: $\mathbb{E}[X] = \tfrac{4}{3} - \tfrac{2}{3} = \tfrac{2}{3}$
- Penalty that makes blind guessing worth zero: $4/3$

> [!QUESTION] So I should always guess?
> On average, yes. But a guess still loses a mark three times in four, and that risk is what the next section measures.

Note:
A blind guess earns a quarter of a mark on average, so the scheme tolerates guessing. Ruling out one option raises it to two thirds. A designer who wants guessing to be worth zero needs a penalty of four thirds. Notice the catch in the callout: two students with the same expectation can rationally choose differently, one needing a safe score and one a high score. The average is not the whole story. That is our bridge to variance.

# Variance: how far it strays

Two games can share a mean and feel nothing alike.

Note:
Expectation tells us the centre. This section builds the second number, the one that says how far a single outcome strays from that centre.

### Same average, different games {#same-mean book=s-the-idea video=same-mean}

Game A always pays ₹0. Game B pays $\pm$₹1,000, even chances.

```mermaid
xychart-beta
  title "Both games have E[X] = 0"
  x-axis "Winnings in ₹" [-1000, 0, 1000]
  y-axis "Probability" 0 --> 1
  bar [0, 1, 0]
  bar [0.5, 0, 0.5]
```

Note:
Game A is the single tall bar at zero: it never pays anything, never costs anything. Game B is the two bars at plus and minus a thousand. Both balance at zero, so expectation cannot tell them apart. Yet nobody would call them the same game. We need a number that is zero for Game A and large for Game B. That number is built from distances to the mean.

### Variance: the average squared distance {#variance-definition book=s-the-idea}

$$\operatorname{Var}(X) = \mathbb{E}\!\left[(X - \mathbb{E}[X])^2\right]$$

- Raw distances average to zero, so square them first
- Game A: variance 0
- Game B: $1000^2 \times 0.5 + 1000^2 \times 0.5 = 1{,}000{,}000$

> [!QUESTION] Why square instead of taking absolute values?
> Both measure spread. Squares give a shortcut formula, and variances of independent quantities add.

Note:
Take each outcome's distance from the mean. Positive and negative distances cancel, so their plain average is always zero. Squaring stops the cancelling. Game A never moves, so its variance is zero. Game B moves a thousand every time, so its variance is a million. The average absolute distance is a fair alternative and is used in practice. Squares win as the default because of the shortcut on the next slide and because variances of independent quantities add.

### The shortcut, and standard deviation {#shortcut book=s-the-formulas-you-need video=variance}

$$\operatorname{Var}(X) = \mathbb{E}[X^2] - \left(\mathbb{E}[X]\right)^2$$

$$\operatorname{SD}(X) = \sqrt{\operatorname{Var}(X)}$$

- Die: $91/6 - 3.5^2 = 35/12 \approx 2.92$
- Die: $\operatorname{SD}(X) \approx 1.71$, back in the original units

> [!WARNING]
> Variance is in squared units. Rupees become rupees squared.

Note:
Expanding the square and using linearity gives the faster formula: the average of the squares minus the square of the average. This is the gap we saw between 15.17 and 12.25. For the die it is about 2.92. Because variance is squared, a prize in rupees gives a variance in rupees squared, which nobody can picture. The square root, the standard deviation, brings us back to rupees: about 1.71 for the die.

### Shifting and scaling the spread {#shift-and-scale book=s-the-formulas-you-need video=shift-and-scale}

$$\operatorname{Var}(aX + b) = a^2 \operatorname{Var}(X)$$

- Add 5 to every face: variance stays 2.92
- Double every face: variance $4 \times 2.92 \approx 11.67$
- Standard deviation doubles, to about 3.42

> [!QUESTION] Why four times, not two?
> Doubling doubles every distance, and variance squares each distance.

Note:
A shift slides the whole picture along without changing any distance from the centre, so b vanishes from the variance. A scale stretches every distance by a, and since variance squares distances, it picks up a squared. Contrast this with expectation, where a and b both pass straight through. The standard deviation, being a square root, only doubles. We now have both tools, so let us return to the stall.

# Worked example: the fair stall

Both numbers, applied to the game we opened with.

Note:
Here we run the full calculation on the stall, then read what the two numbers say, and finish with the mistakes that trip people up.

### Step 1: list the outcomes {#stall-outcomes book=s-a-worked-example video=worked-example}

Let $X$ be the net result: winnings minus the ₹20 fee.

| Outcome | Net result $x$ | Probability |
|---|---|---|
| Win | ₹14,980 | 0.001 |
| Lose | $-$₹20 | 0.999 |

> [!TIP]
> Always work with the net result, so the fee is inside $X$.

Note:
First write down what X can be. A win nets fifteen thousand minus twenty, which is 14,980. A loss nets minus twenty. The probabilities come from the cards: one winner in a thousand. Putting the fee inside X means a single expectation answers the whole question, rather than comparing two separate numbers afterwards.

### Steps 2 and 3: the two averages {#stall-averages book=s-a-worked-example}

$$\mathbb{E}[X] = (14{,}980)(0.001) + (-20)(0.999) = -5$$

$$\mathbb{E}[X^2] = (14{,}980)^2(0.001) + (-20)^2(0.999) = 224{,}800$$

- The first term of $\mathbb{E}[X^2]$ is 224,400.4
- The second is 399.6

Note:
The expectation is 14.98 minus 19.98, which is minus 5. For the variance we need the average of the squares: 224,400.4 from the win, 399.6 from the loss, total 224,800. Point out how the rare win dominates the second average. That single bar, a long way from the rest, is exactly the effect the balance picture warned us about.

### Steps 4 and 5: spread, and what it means {#stall-spread book=s-a-worked-example}

$$\operatorname{Var}(X) = 224{,}800 - (-5)^2 = 224{,}775, \qquad \operatorname{SD}(X) \approx 474$$

- Many tickets: you lose about ₹5 per ticket
- One ticket: the result swings by about ₹474

> [!QUESTION] No ticket loses exactly ₹5. What does −₹5 mean?
> It is the weighted average. Buy thousands of tickets and your total divided by the count settles near −₹5.

Note:
Subtract 5 squared and take the root: about ₹474. Read the two numbers together. The expectation says a regular player loses about five rupees a ticket. The standard deviation says any single ticket is wildly unpredictable, because it either loses a small fixed amount or wins a fortune. A small negative average is hiding a lot of drama, and the standard deviation is the number that reveals it.

### Is a game fair? {#fair-game book=s-a-worked-example}

```mermaid
flowchart LR
  A["Expected payout"] --> B{"Equal to the fee?"}
  B -->|Yes| C["Fair game"]
  B -->|"Below the fee"| D["The stall profits"]
  B -->|"Above the fee"| E["The player profits"]
```

> [!QUESTION] ₹10 to play, ₹100 with chance 0.05. Fair?
> No. The expected payout is $0.05 \times 100$, or ₹5, below the ₹10 fee.

Note:
Fairness has a precise meaning: the expected payout equals the fee. For our stall the expected payout is ₹15, which is 15,000 times 0.001, against a ₹20 fee, so the stall keeps ₹5 per play. The second stall pays ₹5 on average for ₹10. Neither is fair, whatever any one player experiences. The size of the top prize never enters this test; only the weighted average does.

### Common mistakes {#mistakes book=s-common-mistakes video=mistakes}

- Treating $\mathbb{E}[X]$ as the most likely outcome: $X$ is never $-5$
- Averaging outcomes without their probabilities
- Calling a game fair because the prize sounds large
- Computing $(\mathbb{E}[X])^2 - \mathbb{E}[X^2]$: the wrong order
- Reporting variance in rupees instead of rupees squared

> [!WARNING]
> A negative variance means the subtraction ran backwards.

Note:
Five mistakes come up again and again. Spend a moment on the second: adding 14,980 and minus 20 and halving them ignores that losing is 999 times more likely. On the fourth, variance can never be negative, so a negative answer is a free error check. On the fifth, only the standard deviation is back in rupees. With these in hand, we can summarise.

# Summary

Two numbers, and when to use each.

Note:
Let us collect the ideas, the formulas, and where the course goes next.

### Key ideas {#key-ideas}

- Expectation is a probability-weighted average: the balance point
- It need not be a value $X$ can take
- Linearity: shifts and scales pass straight through $\mathbb{E}$
- Variance is the average squared distance from the mean
- Standard deviation brings the spread back to the original units
- Same mean does not mean same risk

Note:
Six ideas to take away. If you remember one, make it the last: two options with the same expected value can carry very different risk, and the standard deviation is how you see that. In practice, report both numbers together, the way we read the stall: an average loss of ₹5 with a swing of ₹474 per ticket.

### Formulas to remember {#formulas}

The following table collects the six formulas.

| Quantity | Formula |
|---|---|
| Expectation | $\mathbb{E}[X] = \sum x_i\, p(x_i)$ |
| Function of $X$ | $\mathbb{E}[g(X)] = \sum g(x_i)\, p(x_i)$ |
| Linearity | $\mathbb{E}[aX + b] = a\,\mathbb{E}[X] + b$ |
| Variance | $\operatorname{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2$ |
| Standard deviation | $\operatorname{SD}(X) = \sqrt{\operatorname{Var}(X)}$ |
| Shift and scale | $\operatorname{Var}(aX + b) = a^2 \operatorname{Var}(X)$ |

Note:
These six formulas are the whole toolkit for this level. Point out the contrast between the third and the last rows: under a shift and scale, the mean moves by a and b, while the variance ignores b and picks up a squared. If you can rebuild the shortcut formula for variance from the definition, you understand the chapter.

### What comes next {#whats-next book=s-stepping-up video=where-next}

- A handful of distributions account for most of what you meet
- Moments are how you tell them apart
- Next chapter: *The standard families*
- Later: sums becoming integrals, and bounds on how far $X$ strays

Note:
The next chapter meets the standard families, the handful of named distributions that cover most real problems, and the mean and variance are how we tell them apart. The undergraduate level then extends expectation to quantities that vary continuously and shows how to bound how far a random quantity strays using only its mean and variance. Thank the room and take questions.
