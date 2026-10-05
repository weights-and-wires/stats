---
title: The standard families
subtitle: Three questions, three shapes of randomness
notes: |
  Welcome. Last time you learned to compute a mean and a variance for any
  distribution you were handed. Today's question is the step before that:
  which distribution do you reach for in the first place? We answer it with
  one factory, three questions, and three named families: the binomial, the
  Poisson, and the normal.
---

# Introduction

One factory, three questions, and the families that answer them.

Note:
We start with a factory that makes light bulbs, because its everyday
questions need three different kinds of randomness. By the end of this
section you will know where we are going and why.

### One factory, three questions {#three-questions video=three-questions book=s-the-idea}

A light-bulb factory asks three things every day.

```mermaid
flowchart LR
  F[Bulb factory] --> Q1["Defective bulbs in a batch of 20?"]
  F --> Q2["Complaint calls tomorrow?"]
  F --> Q3["Hours until a bulb burns out?"]
  Q1 --> A1[Count out of a fixed number]
  Q2 --> A2[Count over a span of time]
  Q3 --> A3[Measurement on a continuum]
```

> [!KEY] Each question describes a different kind of randomness.

Note:
Here is our running example for the whole talk. All three questions are
about chance, but they are not the same kind of chance. The first counts
successes out of a fixed number of tries. The second counts events that can
happen at any moment. The third is not a count at all; it is a measurement.
Ask the room which of these they meet at work. Most people meet all three.
Those three shapes are the three families we study today.

### Where we are, and where we are going {#roadmap}

- **Already known:** a mean and a variance, once a distribution is given
- **Today:** which distribution to pick, from the story of the data
- **Binomial:** successes in a fixed number of trials
- **Poisson:** events in a span of time or space
- **Normal:** measurements from many small variations
- **Summary:** a decision guide

> [!QUESTION] Why learn named families at all?
> A few stories cover most real problems, and each story gives its formula.

Note:
The previous chapter gave you tools that work on any distribution. What it
did not give you is a way to choose one. That is the job of this chapter.
Stress the answer to the question on the slide: a named family is a story,
and once you recognise the story you get the formula, the mean, and the
variance for free. Let's begin with the simplest story, a single yes-or-no
outcome.

# Counting successes: the binomial

How many successes out of a fixed number of tries?

Note:
The first family counts successes in a fixed number of independent tries.
It is the workhorse of quality control, surveys, and A/B tests.

### From one bulb to a batch {#bernoulli-to-binomial video=binomial book=s-the-idea}

- One bulb, defective or not: a **Bernoulli trial** with probability $p$
- Testing 20 bulbs is 20 Bernoulli trials
- The defective count $X$ is **binomial** when:
  - the number of trials $n$ is fixed
  - every trial has the same $p$
  - the trials are independent

> [!QUESTION] Is independence realistic on a production line?
> Yes, on a long, uniform line. A fault that hits a whole run of bulbs breaks it.

Note:
A trial with exactly two outcomes and a fixed chance of the one you count
is called a Bernoulli trial. String together a fixed number of them, keep
the chance the same, and make them independent, and the count is binomial.
Spend a moment on independence, because it is the condition people forget.
If a machine drifts and produces ten bad bulbs in a row, the trials are no
longer independent, and the binomial will understate how often you see
clusters of defects. Next, where the formula comes from.

### Why the formula has its shape {#binomial-formula book=d-why-each-formula-has-the-shape-it-does}

Test $n = 4$ bulbs and ask for exactly $k = 2$ defective ($D$) and two good ($G$).

- One order, $DDGG$, has probability $p \cdot p \cdot (1-p) \cdot (1-p) = p^2(1-p)^2$
- There are $\binom{4}{2} = 6$ orders: $DDGG, DGDG, DGGD, GDDG, GDGD, GGDD$
- Every order has the same probability

$$P(X=k) = \binom{n}{k}p^k(1-p)^{n-k}, \qquad k = 0, 1, \dots, n$$

Note:
Do not present the binomial formula as something to memorise. Build it.
Pick one order of defective and good bulbs. Because the trials are
independent, its probability is a product of p's and one-minus-p's. Every
other order uses the same factors in a different sequence, so it has the
same probability. The binomial coefficient counts how many orders there
are. That is the whole formula: one order's probability times the number of
orders. Next, its mean and variance.

### Mean and variance of the binomial {#binomial-mean-variance book=s-the-formulas-you-need}

$$\mu = np, \qquad \sigma^2 = np(1-p)$$

- Each trial adds $p$ on average, so $n$ trials add $np$
- The factor $p(1-p)$ measures how unpredictable one trial is

| $p$ | 0.1 | 0.3 | 0.5 | 0.7 | 0.9 |
|---|---|---|---|---|---|
| $p(1-p)$ | 0.09 | 0.21 | 0.25 | 0.21 | 0.09 |

> [!QUESTION] Why is the variance largest at $p = 0.5$?
> A trial that almost always fails or almost always succeeds is predictable. A fair coin is the hardest to predict.

Note:
The mean is addition and nothing more. Each bulb contributes one defect
with probability p, so on average it contributes p, and twenty bulbs
contribute twenty p. The variance carries an extra factor, p times one
minus p, and the table shows it peaks in the middle. A common slip is to
write the variance as n p, forgetting that factor. Let's use the formula on
real numbers.

### Worked example: exactly one defective in 15 {#worked-binomial video=worked-binomial book=s-a-worked-example}

The defect rate is 4%. In a batch of 15 bulbs, what is the chance that exactly one is defective?

- $n = 15$, $p = 0.04$, $k = 1$
- $\binom{15}{1} = 15$ and $(0.96)^{14} \approx 0.565$

$$P(X=1) = \binom{15}{1}(0.04)^1(0.96)^{14} = 15 \times 0.04 \times 0.565 \approx 0.339$$

> [!KEY] About a 34% chance that exactly one bulb in the batch is defective.

Note:
Walk through this slowly. Identify n, p, and k first, before touching the
formula; most errors happen at this step. Fifteen choose one is fifteen,
because there are fifteen positions where the single defect could sit. Zero
point nine six to the fourteenth is about zero point five six five. Multiply
the three pieces and you get about zero point three three nine. Next we see
the whole distribution, not one value.

### The shape of the batch count {#binomial-chart book=s-a-worked-example}

```mermaid
xychart-beta
  title "Binomial with n = 15, p = 0.04"
  x-axis "Defective bulbs k" [0, 1, 2, 3, 4, 5]
  y-axis "P(X = k)" 0 --> 0.6
  bar [0.542, 0.339, 0.099, 0.018, 0.002, 0.000]
```

> [!QUESTION] What about "at least one" defective?
> Use the complement: $1 - 0.96^{15} \approx 0.458$, not 0.339.

Note:
Here is every possible count for the batch of fifteen. Zero defects is the
most likely outcome at about fifty-four percent, and one defect is the
0.339 we computed. Beyond three the bars are almost invisible. Stress the
question on the slide, because it is the most common exam and workplace
slip: at least one is not exactly one. At least one means one minus the
chance of none, which is about forty-six percent. Now a count that has no
fixed number of trials.

# Counting events: the Poisson

How many events in a fixed span of time or space?

Note:
Complaint calls do not come in batches of twenty. They arrive whenever they
like. This section gives the family for counts like that.

### Calls have no fixed number of trials {#poisson-story video=poisson book=s-the-idea}

- Calls arrive at random moments, at an average **rate** $\lambda$ per span
- Each moment is essentially independent of the last
- The count of calls in the span is **Poisson**

$$P(X=k) = \frac{e^{-\lambda}\lambda^k}{k!}, \qquad k = 0, 1, 2, \dots$$

$$\mu = \lambda, \qquad \sigma^2 = \lambda$$

> [!QUESTION] Why not use the binomial for calls?
> The binomial needs a fixed $n$. A call can arrive at any instant, so there is nothing to count trials against, only a rate.

Note:
The key contrast with the binomial is that there is no n. You know only the
average number of calls per day, lambda. The Poisson formula needs nothing
else. Point out the unusual property on the second line: the mean and the
variance are both lambda. Of the two counts we study today, only the
Poisson forces them to be equal. Let's see what the shape looks like for a
helpline that gets five calls a day.

### A helpline with 5 calls a day {#poisson-chart book=s-the-idea}

```mermaid
xychart-beta
  title "Poisson with λ = 5"
  x-axis "Calls in a day k" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
  y-axis "P(X = k)" 0 --> 0.2
  bar [0.007, 0.034, 0.084, 0.140, 0.175, 0.175, 0.146, 0.104, 0.065, 0.036, 0.018, 0.008, 0.003]
```

- The peak sits near the mean, $\lambda = 5$
- $e^{-\lambda}$ is the chance of no event: $e^{-5} \approx 0.007$

Note:
The bars climb to a peak near five and then thin out to the right. A quiet
day with no calls at all has probability e to the minus five, under one
percent; that is what the e to the minus lambda term in the formula means.
At work, the tail matters more than the peak. A hospital or call centre
staffs for how often eight or more arrive, not for the average. Next, a
surprise: the Poisson also stands in for the binomial.

### The Poisson as a shortcut for the binomial {#poisson-shortcut video=poisson-shortcut book=s-the-idea}

Test 10,000 bulbs at a 0.02% defect rate: on average $np = 2$ defects.

```mermaid
xychart-beta
  title "Binomial n = 10000, p = 0.0002 (bars) vs Poisson λ = 2 (line)"
  x-axis "Defective bulbs k" [0, 1, 2, 3, 4, 5, 6, 7, 8]
  y-axis "Probability" 0 --> 0.3
  bar [0.135, 0.271, 0.271, 0.180, 0.090, 0.036, 0.012, 0.003, 0.001]
  line [0.135, 0.271, 0.271, 0.180, 0.090, 0.036, 0.012, 0.003, 0.001]
```

When $n$ is large and $p$ is small, use Poisson with $\lambda = np$.

Note:
This is a binomial count: ten thousand bulbs, each defective or not. But
look at the chart. The bars are the exact binomial and the line is a
Poisson with the same average of two. To three decimal places they agree
everywhere. So when n is large and p is small, you can swap the awkward
binomial for the simpler Poisson. The next slide shows when that shortcut
stops working.

### When the shortcut fails, and a trap with rates {#shortcut-limits book=d-the-classic-confusions-taken-apart}

- 500 pages, misprint chance 0.004 per page: binomial $P(X=0) = 0.1348$, Poisson $e^{-2} = 0.1353$
- 500 coin tosses with $p = 0.5$: the shortcut is useless
- It needs $p$ small, not only $n$ large

> [!WARNING] Match $\lambda$ to the span: 3 calls an hour gives $\lambda = 1.5$ for half an hour.

> [!QUESTION] Does the Poisson fit real data?
> Yes. Horse-kick deaths in 200 Prussian corps-years fit $\lambda = 0.61$ closely.

Note:
Two lessons here. First, a large n alone does not license the shortcut;
p must be small too. With a fair coin, the Poisson gives nonsense. Second,
lambda belongs to a span. If the rate is per hour and the question is about
half an hour, rescale lambda before you use the formula. The horse-kick
data is the classic real-world check: rare events with many independent
chances to happen, which is the Poisson story. Now we leave counts behind.

# Measuring: the normal

When the outcome is a measurement, not a count.

Note:
Bulb lifetimes are measured in hours, and can take any value. That changes
the kind of distribution we need. This section covers the normal and how
to read probabilities from it.

### Lifetimes pile up into a bell {#normal-story video=normal book=s-the-idea}

```mermaid
xychart-beta
  title "Normal lifetimes, μ = 800 h, σ = 50 h"
  x-axis "Hours" [650, 675, 700, 725, 750, 775, 800, 825, 850, 875, 900, 925, 950]
  y-axis "Density × 1000" 0 --> 8.5
  line [0.089, 0.351, 1.080, 2.590, 4.839, 7.041, 7.979, 7.041, 4.839, 2.590, 1.080, 0.351, 0.089]
```

- Symmetric, centred on the mean, thinning equally on both sides
- The standard shape for a measurement built from many small, independent variations

Note:
Plot the lifetimes of thousands of bulbs and they pile up into this
symmetric bell, centred on eight hundred hours. Why a bell? Each lifetime
is the result of many small, independent variations, like filament
thickness and gas pressure, and adding up many small effects tends to
produce this shape. Stress that a measurement has a density, not bar
heights; probability lives on intervals. Next, the one rule everyone should
memorise about this curve.

### The 68-95-99.7 rule {#rule video=rule book=s-the-idea}

For any normal distribution:

| Distance from mean | Share | Bulbs |
|---|---|---|
| 1 standard deviation | 68% | 750 to 850 h |
| 2 standard deviations | 95% | 700 to 900 h |
| 3 standard deviations | 99.7% | 650 to 950 h |

> [!QUESTION] Is any bell-shaped histogram normal?
> No. Lifetimes cannot go below zero, so the normal is only an approximation near the low tail.

Note:
This rule lets you sanity-check a normal model in your head. Sixty-eight
percent within one standard deviation, ninety-five within two, ninety-nine
point seven within three. For our bulbs, about sixty-eight percent last
between seven fifty and eight fifty hours. The question on the slide is an
honest caveat: the normal is a model, and a real variable's limits matter
at the edges. To get exact probabilities, not the rough rule, we need the
standard score.

### Standard scores {#standard-score book=s-the-formulas-you-need}

$$Z = \frac{x-\mu}{\sigma}$$

- $Z$ counts how many standard deviations $x$ sits from the mean
- Subtracting $\mu$ centres every normal curve on zero
- Dividing by $\sigma$ gives every curve a spread of 1
- After both steps, one printed table serves every normal

> [!WARNING] Subtract the mean from the value: $(x-\mu)/\sigma$, not $(\mu-x)/\sigma$. The wrong sign sends you to the wrong tail.

Note:
There are infinitely many normal curves, one for each mean and standard
deviation, and nobody can print a table for each. Standardising solves
that. Subtract the mean to slide the curve to zero, divide by the standard
deviation to rescale it, and every normal becomes the same standard normal.
The sign matters: a value below the mean must give a negative Z. Let's use
it.

### Worked example: a bulb that fails before 750 hours {#worked-normal video=worked-normal book=s-a-worked-example}

Lifetimes are normal with $\mu = 800$ and $\sigma = 50$ hours. Find $P(X < 750)$.

**Step 1.** Standardise.

$$Z = \frac{750 - 800}{50} = -1$$

**Step 2.** Read the standard normal table at $Z = -1$: 0.1587.

> [!KEY] About 15.9% of bulbs fail before 750 hours: not rare, but well short of typical.

Note:
Two steps, every time. First standardise: seven fifty minus eight hundred
is minus fifty, divided by fifty is minus one. Second, read the table at
minus one, which gives zero point one five eight seven. Connect it to the
rule: sixty-eight percent lie within one standard deviation, so the
remaining thirty-two percent split equally between the two tails, about
sixteen percent each. The table and the rule agree. Before we summarise,
try the shapes yourself.

### Try the three shapes {#explorer book=s-the-idea}

```demo
{ "id": "distribution-explorer", "caption": "Move the sliders on the binomial, Poisson, and normal distributions and watch each shape respond to its parameters." }
```

Try $n = 15$, $p = 0.04$; then $\lambda = 5$; then $\mu = 800$, $\sigma = 50$.

Note:
Open the explorer and reproduce the three charts we have seen. Then push
the sliders. Raise p towards one half and watch the binomial become
symmetric. Raise lambda and watch the Poisson spread out, because its
variance grows with its mean. Change sigma and watch the normal flatten
without moving its centre. Ask the audience to predict each change before
you make it.

# Summary and common mistakes

Note:
Let's pull the three families together, look at the mistakes people make
with them, and finish with a guide for choosing among them.

### Common mistakes {#mistakes video=mistakes book=s-common-mistakes}

- **No independence:** drawing from a small batch changes $p$
- **Binomial for events in a span:** calls have no $n$
- **Wrong sign in $Z$:** flips the tail you read
- **Trusting a bell at its edges:** check the limits
- **Wrong spread:** binomial variance is $np(1-p)$, not $np$

> [!QUESTION] When does a small population break the binomial?
> Bag of 3 red, 2 blue, draw 2: two reds is $\tfrac35 \times \tfrac24 = 0.30$; the binomial says 0.36.

Note:
Each of these mistakes came up today. The bag example shows the first one
concretely: after one red ball is drawn, the chance of red on the second
draw is no longer three fifths, so the binomial overstates the answer. With
a bag of thousands of balls, the change would be negligible and the
binomial would be almost exact. The size of the population relative to the
sample decides. Next, the three families side by side.

### The three families at a glance {#families-at-a-glance book=s-the-formulas-you-need}

| Family | Story | Probability | Mean | Variance |
|---|---|---|---|---|
| Binomial | Successes in $n$ independent trials | $\binom{n}{k}p^k(1-p)^{n-k}$ | $np$ | $np(1-p)$ |
| Poisson | Events in a span, rate $\lambda$ | $\dfrac{e^{-\lambda}\lambda^k}{k!}$ | $\lambda$ | $\lambda$ |
| Normal | Measurement from many small variations | Standardise: $Z = \dfrac{x-\mu}{\sigma}$ | $\mu$ | $\sigma^2$ |

> [!KEY] Remember the story. The formula follows from it.

Note:
This table is the slide to photograph. Read it row by row as a story, not
a formula: successes out of a fixed number of tries, events in a span,
measurements from many small effects. If you remember the story, you can
rebuild the formula, as we did for the binomial. The last column is worth
a second look: only the Poisson has its mean equal to its variance. Now,
how to choose.

### Which family when? {#which-family book=s-common-mistakes}

```mermaid
flowchart TD
  S[What kind of outcome?] --> C{A count?}
  C -->|No, a measurement| N["Normal: standardise with Z"]
  C -->|Yes| T{Fixed number of trials?}
  T -->|Yes, independent, same p| B[Binomial]
  T -->|No, events in a span| P["Poisson with rate λ"]
  B -->|n large, p small| P
```

Note:
Here is the decision in one picture. First ask whether you are counting or
measuring. A measurement points to the normal. For a count, ask whether
there is a fixed number of trials. If yes, and the trials are independent
with the same chance, it is binomial. If you are counting events in a span
of time or space, it is Poisson. And the arrow from binomial to Poisson is
the shortcut for large n and small p.

### What comes next {#whats-next video=where-next book=s-stepping-up}

- Every family today described **one** variable on its own
- Real questions involve several quantities at once: marks in two papers, lifetime and temperature
- **Next chapter:** several variables at once
- **Going further:** the undergraduate tier builds each formula from its experiment and adds geometric, exponential, gamma, and beta

> [!TIP] Before you use a formula, say the story out loud: "count out of $n$", "count in a span", or "measurement".

Note:
To close, notice what all three families share: each describes a single
quantity. Real problems rarely come one variable at a time. A bulb's
lifetime depends on its operating temperature; a student's marks in two
papers move together. The next chapter asks how to describe several
variables at once. If you want to go deeper first, the undergraduate tier
builds every formula from scratch and adds the families we had no room for.
Thank you; let's take questions.
