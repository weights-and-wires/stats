---
title: Likelihood
subtitle: Which value makes the data you saw least surprising?
notes: |
  Welcome. Today's question sounds abstract but you answer it at work all the
  time: given the data in front of you, what is your best single guess for the
  number behind it? By the end you will have one rule that produces that guess
  for coins, defect rates, and arrival counts alike.
---

# Introduction

From a pile of data to one best guess.

Note:
We start with why this matters, connect it to what you saw last time, and lay
out the route for the session.

### The guess you already make at work {#hook}

- A QA lead reports "the defect rate is about 15%"
- A product team says "conversion is around 7 in 100"
- A clinic plans staff for "about 4 patients an hour"

Each number is a guess at a hidden quantity, made from a sample.

> [!KEY] This chapter answers one question: which value of the unknown makes the data you actually saw least surprising?

Note:
Open with familiar numbers. Every one of these is an estimate of something you
cannot see directly, a true defect rate or a true arrival rate, built from a
limited sample. Ask the room how they would justify the number if a sceptical
director pushed back. Today gives them a principled answer: pick the value under
which the data they hold looks routine rather than freakish.

### What you already know {#already-know}

- **Last chapter:** how to judge an estimator you already have, by bias, variance, and consistency
- **Still missing:** a rule that builds an estimator in the first place
- **Today:** that rule, called maximum likelihood

> [!QUESTION] Isn't the sample proportion the obvious answer anyway?
> Often it is. Today shows why it is the right answer, and gives a rule that still works when no obvious answer exists.

Note:
The previous chapter, What makes an estimator good, ranked estimators that
somebody handed you. It never said where they come from. Likelihood fills that
gap. Expect someone to say the answer is the proportion of successes; agree, and
promise that the same rule produces answers for problems where intuition runs out.

### Roadmap {#roadmap}

```mermaid
flowchart LR
  A["The idea: try every candidate"] --> B["Finding the peak: logs and calculus"]
  B --> C["Using it: a worked example and pitfalls"]
  C --> D["Summary"]
```

Note:
Three steps. First we build the idea with nothing but a table of numbers. Then
we find the best value with a short piece of calculus, after one trick with
logarithms. Finally we apply it to a factory problem and look at the mistakes
people make. Let's start with a coin.

# The idea

Try every candidate value and see which one fits.

Note:
This section builds the likelihood from scratch, with a coin and a table, no
calculus at all.

## A coin and a table

### Seven heads in ten flips {#found-coin book=s-the-idea video=found-coin}

- You find a coin, flip it 10 times, and see 7 heads
- You want one best guess for $p$, the true chance of heads
- Flips are independent, so probabilities multiply:

$$P(\text{your sequence}) = p^7(1-p)^3$$

> [!QUESTION] Does the order of the heads matter?
> No. Any order of 7 heads and 3 tails gives the same product, so only the counts matter.

Note:
Here is the running example. We want a number for this coin and a rule we could
reuse for any data. Walk through the multiplication: seven factors of p for the
heads, three of one minus p for the tails. Order changes nothing, because
multiplication does not care about order, so two sequences with the same counts
always give the same estimate. Next, put numbers into this formula.

### Try the candidates {#candidates book=s-the-idea video=try-candidates}

| Candidate $p$ | $p^7(1-p)^3$ |
|---|---|
| 0.3 | 0.000075 |
| 0.5 | 0.000977 |
| 0.6 | 0.001792 |
| **0.7** | **0.002224** |
| 0.8 | 0.001678 |
| 0.9 | 0.000478 |

> [!QUESTION] Why not assume a fair coin, $p = 0.5$?
> You can, but your data are about 2.3 times more probable under 0.7 than under 0.5.

Note:
Read down the column. At 0.3 your seven heads would have been very unlikely.
The number climbs, peaks at 0.7, and falls again. The winner, 0.7, is also the
proportion of heads you saw, and that is no coincidence. The ratio 0.002224
over 0.000977 is about 2.3. Next, join these points into a curve.

### The likelihood curve {#curve book=s-the-idea video=likelihood}

```mermaid
xychart-beta
  title "L(p) = p⁷(1 − p)³, values × 1000"
  x-axis "p" [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95]
  y-axis "L(p) × 1000" 0 --> 2.4
  line [0.007, 0.026, 0.075, 0.177, 0.354, 0.622, 0.977, 1.387, 1.792, 2.102, 2.224, 2.086, 1.678, 1.082, 0.478, 0.087]
```

The data stay fixed; only $p$ moves. The peak sits at 0.7.

Note:
Same formula, every candidate at once. Emphasise the shift in viewpoint: the
data, ten flips and seven heads, are held fixed, and we slide p along the
horizontal axis. The curve has one clear peak at 0.7. Finding that peak is the
whole job, and the next slide names the curve.

## Naming the curve

### The likelihood {#likelihood-def book=s-the-idea video=likelihood}

For $x$ heads in $n$ independent flips, the **likelihood** is

$$L(p) = p^x(1-p)^{n-x}$$

The **maximum likelihood estimate** $\hat p$ is the value of $p$ where $L(p)$ peaks.

> [!QUESTION] The binomial formula has $\binom{n}{x}$ in front. Where did it go?
> It does not involve $p$, so it scales the curve without moving the peak.

Note:
This is the general version of what we did for the coin. It looks like the
binomial probability without the counting factor. Someone will spot that; the
answer is that multiplying the whole curve by a constant never changes where it
peaks. The hat on p means an estimate made from data. Before we hunt for the
peak, one warning about what this curve is not.

### A likelihood is not a probability of $p$ {#not-probability book=d-three-confusions-worth-untangling}

- The area under $p^7(1-p)^3$ from 0 to 1 is $1/1320 \approx 0.00076$, not 1
- Adding the factor $\binom{10}{7}$ only raises it to about $0.091$
- Only the shape matters: it ranks candidates against each other

> [!WARNING] "The likelihood at 0.7 is 0.0022, so $p = 0.7$ has a 0.2% chance" is wrong. It compares values; it does not give each one a probability.

Note:
This is the most common confusion, so linger on it. A probability distribution
over p would have area one under its curve, and this one does not. The
likelihood tells you how probable your data were under each candidate, which is
a different statement. Turning it into probabilities for p needs a starting
belief, which is the Bayesian approach later in the course. Now, how do we find
the peak without a table?

# Finding the peak

A logarithm, a derivative, and a rule.

Note:
Tables work for one example. This section turns the idea into a formula you can
use for any n and x.

## Logarithms

### Take logarithms first: the peak stays put {#log-scale book=s-the-idea video=log-scale}

```mermaid
xychart-beta
  title "ℓ(p) = 7 ln p + 3 ln(1 − p)"
  x-axis "p" [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95]
  y-axis "ℓ(p)" -12 --> -6
  line [-11.94, -10.57, -9.5, -8.64, -7.95, -7.38, -6.93, -6.58, -6.32, -6.16, -6.11, -6.17, -6.39, -6.83, -7.65, -9.35]
```

The logarithm turns a product into a sum, and its peak is still at 0.7.

Note:
The log-likelihood, written with a small ell, is the natural log of L. Because
the logarithm only ever increases, the highest point of L is also the highest
point of its log. What changes is the arithmetic: a product of many factors
becomes a sum of many terms, which is far easier to differentiate. There is a
practical reason too, on the next question.

### Why software always uses the log {#logs-in-numbers book=d-why-logarithms-in-numbers}

- 520 heads in 1000 tosses: $L \approx 2 \times 10^{-301}$ at $p = 0.52$
- Double the data and $L \approx 10^{-601}$
- A computer stores numbers only down to about $10^{-308}$, so it rounds that to 0
- At 2000 tosses the log, about $-1384.7$, is an ordinary number

> [!QUESTION] Is the log only a classroom trick?
> No. Every statistics package maximises $\ln L$, because $L$ itself underflows to zero on real datasets.

Note:
This answers the sceptic who thinks logs are a convenience for exam questions.
With a few thousand observations, the raw likelihood is too small for a
computer to store, and every candidate would score zero. The log keeps the
numbers ordinary. So we will always work on the log scale. Next, the calculus.

## Calculus

### Differentiate and set to zero {#calculus book=s-the-idea video=calculus}

$$\ell(p) = x\ln p + (n-x)\ln(1-p), \qquad \ell'(p) = \frac{x}{p} - \frac{n-x}{1-p}$$

At the top of a smooth hill the slope is zero. Set $\ell'(p) = 0$ and cross-multiply:

$$x(1-p) = (n-x)p \implies x = np \implies \hat p = \frac{x}{n}$$

For your coin, $\hat p = 7/10 = 0.7$, matching the table.

Note:
Take it line by line. Differentiate each log term. Set the slope to zero, since
the peak of a smooth curve is where it is flat. Cross-multiply, and the x times
p terms cancel, leaving x equals n p. So the estimate is the observed
proportion, which agrees with the table. Next, the same steps as a recipe.

### The recipe works for any model {#recipe book=s-the-idea}

```mermaid
flowchart LR
  A["Write L: multiply the probabilities of each observation"] --> B["Take ln: product becomes sum"]
  B --> C["Differentiate and set to 0"]
  C --> D["Solve for the estimate"]
  D --> E["Check it beats its neighbours"]
```

Note:
These five steps are the whole method. They do not depend on coins. Any model
that gives a probability for each observation can go through the same steps.
The last step, checking neighbours, guards against finding a flat point that is
not a peak. Let's run the recipe on a different kind of data.

### The same question for counts {#counts book=s-the-idea video=counts}

Clinic arrivals in five hours: 3, 5, 4, 6, 2. Model each hour as Poisson with mean $\lambda$.

```mermaid
xychart-beta
  title "ℓ(λ) = 20 ln λ − 5λ, constant dropped"
  x-axis "λ" [2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6]
  y-axis "ℓ(λ)" 3 --> 8
  line [3.86, 5.83, 6.97, 7.56, 7.73, 7.58, 7.19, 6.59, 5.84]
```

The peak is $\hat\lambda = \bar x = 20/5 = 4$ patients an hour.

> [!QUESTION] Does every model give the average?
> No. Each model gives its own formula; the question asked stays the same.

Note:
The data now are counts, not yes or no. The Poisson probability of each count
multiplies across hours, and the same recipe gives the rule lambda hat equals
the average count. The counts add to twenty over five hours, so four patients
an hour. Stress that the answer depends on the model; what never changes is the
question we ask of each candidate. Now let's use this at work.

# Using it

A factory problem, a check, and the mistakes to avoid.

Note:
We apply the method to a quality problem, check the answer, ask how much to
trust it, and list the common mistakes.

## A worked example

### Forty items, six defective {#worked-example book=s-a-worked-example video=worked-example}

A factory tests 40 items and finds 6 defective. Estimate $p$, the chance one item is defective.

1. Identify the counts: $n = 40$, $x = 6$
2. Apply the formula:

$$\hat p = \frac{6}{40} = 0.15$$

Note:
This is the worked example to slow down on. Ask the audience to name n and x
before you reveal them. The formula gives fifteen percent. The answer feels
obvious, but the next slide checks it the long way, so they can see the formula
and the idea agree.

### Check it beats its neighbours {#check-neighbours book=s-a-worked-example video=worked-example}

```mermaid
xychart-beta
  title "ℓ(p) = 6 ln p + 34 ln(1 − p)"
  x-axis "p" [0.10, 0.15, 0.20]
  y-axis "ℓ(p)" -17.5 --> -16.8
  bar [-17.40, -16.91, -17.24]
```

Both neighbours score lower, so 15% sits at the peak. It is the defect rate that makes 6 in 40 least surprising.

Note:
The log-likelihood at 0.15 is about minus 16.91. At 0.10 it is about minus
17.40 and at 0.20 about minus 17.24. Both are lower, which confirms the peak.
State the answer in plain words for the manager: fifteen percent is the defect
rate under which six defectives in forty is the least surprising outcome. A
manager will then ask how sure we are.

## Trust and pitfalls

### How sharp is the peak? {#sharpness book=d-how-sharp-is-the-peak-10-tosses-against-100}

```mermaid
xychart-beta
  title "Relative likelihood: 7 of 10 against 70 of 100"
  x-axis "p" [0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9]
  y-axis "L(p) / L(0.7)" 0 --> 1
  line [0.159, 0.28, 0.439, 0.624, 0.806, 0.945, 1.0, 0.938, 0.755, 0.487, 0.215]
  line [0.0, 0.0, 0.0, 0.009, 0.115, 0.569, 1.0, 0.527, 0.06, 0.001, 0.0]
```

> [!QUESTION] Both give 0.7. Are they equally trustworthy?
> No. With 100 tosses the peak is far narrower, so $p = 0.5$ stops being believable.

Note:
Divide each likelihood by its own peak so both curves top out at one. The wide
curve is seven heads in ten; the narrow one is seventy in a hundred. With ten
tosses, a fair coin still makes your data about 44 percent as probable as the
best value. With a hundred, it makes them about 3700 times less probable. The
location of the peak gives the estimate; its sharpness tells you how much to
trust it. The undergraduate tier measures that sharpness.

### Common mistakes {#mistakes book=s-common-mistakes video=mistakes}

- Reading $L(p)$ as the probability that $p$ is correct
- Thinking the order of successes changes the estimate
- Reporting the count $x$ instead of $x/n$
- Using $x/n$ when trials are dependent or $p$ drifts, such as a machine wearing out
- Rounding $\hat p$ too early, before a later calculation

> [!TIP] Before using $\hat p = x/n$, ask: same $p$ on every trial, and no trial affects another?

Note:
Run through these quickly but give the fourth one weight, because it is the one
that bites in practice. If a machine wears out during testing, x over n
estimates an average of a moving target, not one defect rate. The tip is the
habit to build: check the assumptions before the arithmetic. That closes the
content; let's summarise.

# Summary

What to keep, and where it leads.

Note:
Three slides: the key ideas, the formulas, and what comes next.

### Key ideas {#key-ideas video=where-next}

- The likelihood is the probability of your data, read as a function of the unknown
- The estimate is the value at the peak of that curve
- Taking logs first keeps the peak and makes the calculus easy
- The width of the peak tells you how much to trust the estimate
- A likelihood ranks candidates; it is not a probability of any of them

Note:
Read these back as the story of the session. We fixed the data, let the
parameter move, and picked the peak. Logs made it practical. The sharpness of
the peak told us how far to trust the answer. And the curve ranks candidates
rather than giving them probabilities. Next, the formulas on one slide.

### The formulas you need {#formulas book=s-the-formulas-you-need video=formulas}

| What | Formula |
|---|---|
| Likelihood, $x$ successes in $n$ trials | $L(p) = p^x(1-p)^{n-x}$ |
| Log-likelihood | $\ell(p) = x\ln p + (n-x)\ln(1-p)$ |
| Estimate of a proportion | $\hat p = x/n$ |
| Estimate of a Poisson mean | $\hat\lambda = \bar x$ |

Note:
Four formulas cover today's problems. The first two describe the curve, and the
last two are where its peak lands for proportions and for counts. Remind the
room that the recipe, not the formulas, is the transferable skill: for a
different model, the same five steps give a different formula.

### What's next {#whats-next book=s-stepping-up}

- The coin's likelihood used the data only through two counts, $x$ and $n$
- The Poisson used only the total of the counts
- Next chapter: that observation has a name, sufficiency, and a theory behind it

> [!QUESTION] Does the method still work when a model has two unknowns?
> Yes. You find the peak over both at once. For normal data that gives the sample mean and a variance that divides by $n$, not $n-1$.

Note:
End with the thread to pull. Notice that the coin's likelihood never needed the
order of the flips, only the count of heads, and the clinic only needed the
total. The next chapter, Sufficiency and data reduction, explains why the
likelihood keeps depending on the data through so few numbers. Thank the room
and open the floor for questions.
