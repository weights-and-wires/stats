---
title: What makes an estimator good
subtitle: Several recipes for one guess, and how to choose
notes: |
  Today's question sounds like a matter of taste but turns out to be measurable.
  When two honest methods give you two different numbers for the same thing,
  which one do you trust? By the end you will have two words that settle most
  arguments, aim and scatter, and one recipe for building a guess from scratch.
---

# Introduction

Three honest guesses, one target.

Note:
We start with a situation every analyst has met: the same data, several reasonable summaries, and no agreement. Let's see why that happens and what we need to decide between them.

### Two analysts, two answers {#two-answers book=s-the-idea video=two-answers}

- Your school wants the average daily commute time
- Priya surveys 40 students and reports their **average**
- Rohan takes the same 40 answers and reports the **middle value**
- Same data, same target, different numbers

> [!QUESTION] Can't we report both and let the reader pick?
> You can, but the reader then faces our problem. This chapter gives you a reason to prefer one.

Note:
Set the scene slowly. Both Priya and Rohan are being honest, and both numbers are sensible summaries of the same forty answers. Say Priya reports 30.5 minutes and Rohan reports 30. The point is that disagreement is normal, so we need a way to say which number deserves more trust. At work this is the analyst who reports a mean while a colleague reports a median, and the meeting stalls.

### What you already know {#already-know}

- A statistic is computed from a random sample
- A fresh sample gives a fresh value of the statistic
- So a statistic has a **sampling distribution**: a typical value and a spread

> [!KEY]
> Because a guess varies from sample to sample, you can judge it by how it behaves over many samples.

Note:
Remind the room what the last two chapters built. A sample mean is not one fixed number; it changes every time you draw a new sample. That is the tool we use today. If a recipe's values change from sample to sample, we can ask where those values centre and how widely they spread. Those two questions are the whole chapter.

### Roadmap {#roadmap}

```mermaid
flowchart LR
  A["Recipe vs number"] --> B["Aim: is it unbiased?"]
  B --> C["Scatter: is it precise?"]
  C --> D["Build a recipe: method of moments"]
  D --> E["Summary"]
```

Note:
Here is the route. First a vocabulary point that saves a lot of confusion: the recipe versus the number it produces. Then two separate ways a recipe can miss, its aim and its scatter. Then a recipe for building recipes, the method of moments, with a worked example. We finish with mistakes to avoid and a decision guide.

# Two ways to miss

Aim and scatter are separate questions.

Note:
This section gives us the two words that do most of the work. Keep asking the audience: is this a problem of aim, or a problem of scatter?

## Recipe and number

### Estimator and estimate {#estimator-estimate book=s-the-idea video=recipe-and-number}

- **Estimator**: the recipe, such as "average the sample"
- **Estimate**: the number the recipe gives on your sample

```mermaid
flowchart LR
  P["Population: all commuters"] --> S["Sample of 40"]
  S --> R["Recipe: average"]
  R --> E["Estimate: one number"]
```

Note:
Stress the distinction because the rest of the course leans on it. The estimator is the recipe, and it works on any sample. The estimate is what you get from one particular forty students. Draw a different forty and the same recipe gives a different estimate. So when we say one estimator is better than another, we are judging recipes, not single numbers.

## Aim

### Is the recipe aimed at the target? {#unbiased book=s-the-idea video=aimed}

- Repeat Priya's survey thousands of times, 40 fresh students each time
- Some averages land above the truth, some below
- **Unbiased**: the overs and unders cancel exactly
- For a symmetric population, the mean and the median are both unbiased for the centre

> [!QUESTION] Does unbiased mean my survey got the right answer?
> No. It means the recipe is right on average over many surveys. Your one survey can still miss.

Note:
Ask the audience to imagine running the survey over and over. Each run gives an average, and those averages pile up around some value. If that pile centres exactly on the true average commute, the recipe is unbiased. For a population spread symmetrically, the median is unbiased for the centre too, so on aim alone Priya and Rohan tie. Next we check this claim by counting instead of imagining.

### Counting bias on a tiny street {#tiny-street book=d-bias-you-can-count-every-sample-from-a-tiny-population}

Four homes commute 10, 20, 30, 40 minutes. Draw 2 with replacement: 16 equally likely samples.

```mermaid
xychart-beta
  title "Largest value in a sample of 2"
  x-axis "Sample maximum" [10, 20, 30, 40]
  y-axis "Number of samples" 0 --> 8
  bar [1, 3, 5, 7]
```

- Sample means average exactly 25: unbiased
- Sample maximum averages 31.25, short of 40: biased

Note:
This is a population small enough to list every sample. The true mean is 25 and the sixteen sample means average exactly 25, so "unbiased" is something we can count. Now use the largest value in the sample to guess the longest commute, which is 40. The chart shows how often each maximum appears. Its average is 500 over 16, which is 31.25. It falls short because the largest value you saw can never exceed the largest value that exists.

### Steady but wrong {#steady-but-wrong book=s-the-idea video=steady-but-wrong}

- A third analyst always reports **30 minutes**, ignoring the survey
- No scatter at all: the guess never changes
- If the truth is 34, it misses by 4 every time, in the same direction
- More data never fixes it

> [!WARNING]
> Steadiness is not accuracy. Check what a recipe is aimed at before you admire how little it wobbles.

Note:
This is the cautionary recipe. It looks wonderfully stable, and it is, because it never looks at the data. Unless the true average happens to be exactly 30, it is wrong by the same amount every time. Stress that this is why we need two questions, not one. Low scatter with bad aim is still a bad guess, and that leads to the second question: how much does a well-aimed recipe wander?

## Scatter

### How much does the recipe wander? {#precision book=s-the-idea video=wander}

20,000 simulated surveys of 40 from a symmetric population, mean 30 minutes.

```mermaid
xychart-beta
  title "Means (taller) and medians (flatter)"
  x-axis "Estimate, minutes" [26, 27, 28, 29, 30, 31, 32, 33, 34]
  y-axis "Share of surveys" 0 --> 0.35
  line [0.003, 0.023, 0.096, 0.228, 0.305, 0.225, 0.096, 0.022, 0.002]
  line [0.011, 0.041, 0.113, 0.204, 0.254, 0.210, 0.110, 0.042, 0.012]
```

Both centre on 30. The means cluster tighter: they are more **precise**.

Note:
Being right on average is not the same as being close on any one survey. This chart is a simulation I ran with a normal population of commute times, mean 30 and standard deviation 8, and samples of 40. Both piles centre on 30, so both recipes are unbiased. The means bunch more tightly: a typical mean missed by about 1.3 minutes and a typical median by about 1.6. For this kind of population, Priya's recipe wins on precision.

### When a few commutes are very long {#long-commutes book=s-the-idea video=long-commutes}

- Add a few students who commute two or three hours
- Every value pulls on the mean equally, so the mean swings
- The median only cares about the middle, so it barely moves
- The winner depends on the shape of the population

> [!QUESTION] So which do I use for salaries or repair costs?
> Data with a few extreme values often favour the median or a trimmed mean. Choose on purpose, not by habit.

Note:
The mean's advantage is not a law of nature. A handful of very long commutes drags the mean a long way, and by different amounts from survey to survey, so its scatter grows. The median hardly reacts. Precision against resistance to extreme values is a trade-off. At work, income, house prices, and claim sizes all have this shape, which is why reports on them so often quote a median.

### Aim and scatter together {#aim-and-scatter book=s-the-idea}

```mermaid
quadrantChart
  title Aim and scatter
  x-axis Wide scatter --> Tight scatter
  y-axis Off target --> On target
  quadrant-1 What you want
  quadrant-2 Right on average, noisy
  quadrant-3 Worst of both
  quadrant-4 Steady but wrong
  Mean: [0.78, 0.85]
  Median: [0.6, 0.82]
  Always 30: [0.95, 0.15]
```

Note:
This picture puts the three recipes on one map. Up means well aimed, right means tight scatter. The mean and the median both sit near the top, with the mean further right for ordinary data. The "always 30" analyst sits far right but low: perfectly steady, wrongly aimed. You want the top-right corner, and the next slide gives one score that rewards being there.

### One score for both: the average squared miss {#squared-miss book=d-one-number-for-how-far-off-the-average-squared-miss}

For each sample, square (estimate − truth), then average over all samples.

| Tiny-street variance recipe | Average estimate | Average squared miss |
|---|---|---|
| Divide by $n-1$ | 125 (unbiased) | 20,625 |
| Divide by $n$ | 62.5 (biased) | 9,062.5 |

> [!QUESTION] Why square the miss?
> Squaring counts low and high misses alike, and it punishes a big miss far more than a small one.

Note:
Back to the tiny street, true variance 125. Dividing by n minus 1 averages exactly 125, so it is unbiased. Dividing by n averages only 62.5. Yet the biased recipe has the smaller average squared miss, because halving every estimate also halves every swing. Stress the lesson, not the winner: unbiased is not the same as closest on average. With samples of forty, the two divisors barely differ.

# Building a recipe

When no recipe is obvious, build one.

Note:
So far we judged recipes that already existed. Now we write the two common ones down precisely, then learn a recipe for making recipes, and use it on real-looking data.

## Writing recipes down

### The two recipes, written down {#formulas book=s-the-formulas-you-need video=mean-and-median}

Sort the values: $x_{(1)} \le x_{(2)} \le \dots \le x_{(n)}$.

$$\bar x = \frac{1}{n}\sum_{i=1}^n x_i$$

$$\text{median} = \begin{cases} x_{((n+1)/2)} & n \text{ odd} \\[2pt] \tfrac{1}{2}\big(x_{(n/2)} + x_{(n/2+1)}\big) & n \text{ even} \end{cases}$$

Note:
The sample mean adds the values and divides by how many there are. The median needs the values sorted first. With an odd count you take the middle one; with an even count you average the two middle ones. Point out the notation with brackets in the subscript: it means the sorted position, not the order in which the data arrived.

### The method of moments {#method-of-moments book=s-the-formulas-you-need video=method-of-moments}

```mermaid
flowchart LR
  A["Find a fact: population mean = g(θ)"] --> B["Replace the population mean by x̄"]
  B --> C["Solve x̄ = g(θ̂) for θ̂"]
```

For exponential waiting times, $\mathbb{E}[X] = 1/\lambda$, so

$$\hat\lambda = \frac{1}{\bar x}$$

Note:
Here is a recipe for building an estimator. Step one, find a fact linking the population mean to the parameter you want. Step two, put the sample mean in its place. Step three, solve. For exponential waiting times the population mean is one over lambda, so the estimate of lambda is one over the sample mean. Next, numbers.

## Worked example

### Worked example: bus breakdowns {#worked-example-data book=s-a-worked-example video=worked-example}

Distances between breakdowns, thousand km, assumed exponential with rate $\lambda$:

2.1, 3.4, 1.2, 4.5, 2.8, 1.9, 3.0, 2.1

**Step 1.** Add: $2.1 + 3.4 + 1.2 + 4.5 + 2.8 + 1.9 + 3.0 + 2.1 = 21.0$

**Step 2.** Divide by $n = 8$:

$$\bar x = \frac{21.0}{8} = 2.625$$

Note:
A bus company assumes the distance between consecutive breakdowns of a vehicle follows an exponential distribution. The mechanic logged eight distances in thousands of kilometres. Add them to get 21.0, then divide by eight. The sample mean is 2.625 thousand kilometres. Let the audience check the sum themselves; it builds trust in the next step.

### Worked example: the estimate {#worked-example-estimate book=s-a-worked-example video=worked-example}

**Step 3.** Apply the recipe:

$$\hat\lambda = \frac{1}{\bar x} = \frac{1}{2.625} \approx 0.381$$

**Step 4.** Read it: about 0.38 breakdowns per thousand km, or one breakdown every 2.6 thousand km on average.

> [!QUESTION] What if breakdowns aren't exponential?
> Then the fact in step one is wrong, and the estimate inherits the error. Check the model before trusting the number.

Note:
One over 2.625 is about 0.381. Translate it back into plain language for the room: roughly 0.38 breakdowns per thousand kilometres, which is the same as one breakdown every 2.6 thousand kilometres. Stress the question on the slide. The method of moments is only as good as the fact you feed it.

## Comparing three recipes

### Three recipes for the number of tanks {#german-tanks book=d-the-german-tank-problem-three-recipes-for-one-unknown}

Captured serials 19, 40, 42, 60 from tanks numbered 1 to $N$.

| Recipe | Estimate of $N$ |
|---|---|
| Largest serial seen | 60 (biased low) |
| Method of moments, $2\bar x - 1$ | 79.5 |
| Largest + average gap, $m(1 + 1/k) - 1$ | 74 |

> [!QUESTION] Both of the last two are unbiased. Which wins?
> In simulation the largest-plus-gap recipe scatters half as much, and it never reports fewer tanks than you have seen.

Note:
This is the Second World War problem that made estimator choice famous. The largest serial can never overshoot, so it undershoots on average. The method of moments doubles the average. The third recipe adds one average gap above the maximum. Both of the last two are unbiased, but the third uses the maximum, which carries most of the information. For June 1941 the serial method said 244 tanks, intelligence said about 1550, and the records showed 271.

# Summary

What to keep, and where this leads.

Note:
Let's gather the ideas: the mistakes to avoid, what to remember, how to choose, and where the next chapter goes.

### Common mistakes {#mistakes book=s-common-mistakes video=mistakes}

- Treating "unbiased" as "always accurate"
- Admiring a steady recipe without checking its aim
- Confusing the estimator (recipe) with the estimate (number)
- Assuming the mean is always the right centre
- Matching the wrong fact in the method of moments

Note:
Each of these mistakes comes from collapsing two ideas into one. Unbiased is about aim over many samples, not accuracy on one. Steadiness is about scatter, not aim. A recipe is not a number. The mean is a default, not a law. And the method of moments needs the fact that matches the quantity you plug in: the sample mean goes with the population mean.

### Key ideas {#key-ideas}

- An **estimator** is a recipe; an **estimate** is its number on one sample
- **Unbiased**: right on average over many repeated samples
- **Precise**: estimates cluster tightly from sample to sample
- You want both, and the average squared miss scores both at once
- The best recipe depends on the shape of the population

> [!KEY]
> Judge a recipe by its aim and its scatter, never by one estimate.

Note:
If the audience remembers one slide, make it this one. Aim and scatter are separate, a good recipe needs both, and which recipe wins depends on the data's shape. The average squared miss is the bridge to the next tier, where it gets a proper name and a formula.

### Formulas to remember {#formulas-to-remember}

| Quantity | Formula |
|---|---|
| Sample mean | $\bar x = \frac{1}{n}\sum x_i$ |
| Sample median | middle sorted value, or the average of the two middle ones |
| Method of moments | solve $\bar x = g(\hat\theta)$ where $\mathbb{E}[X] = g(\theta)$ |
| Exponential rate | $\hat\lambda = 1/\bar x$ |

Note:
Four formulas cover everything we computed today. The mean and the median are the two competing recipes for a centre. The method of moments is the recipe builder, and the exponential rate is its most common use. Encourage people to remember the method of moments as three steps, not as a formula.

### Which recipe when? {#which-recipe}

```mermaid
flowchart TD
  Q{"Is there an obvious recipe?"} -->|No| M["Build one: method of moments"]
  Q -->|Yes, for a centre| S{"A few extreme values?"}
  S -->|No| A["Sample mean: most precise"]
  S -->|Yes| B["Median or trimmed mean"]
```

Note:
Here is the decision in one picture. If no recipe is obvious, build one with the method of moments. If you are estimating a centre, ask whether the data have a few extreme values. Without them, the mean is usually the most precise. With them, the median or a trimmed mean usually serves the reader better. Always say which you chose and why.

### What's next {#whats-next book=s-stepping-up video=where-next}

- Next tier: bias and spread become numbers you calculate
- Mean squared error = spread + bias squared
- A little bias can buy a big cut in spread
- Next chapter: comparing guesses is not producing one; a single principle, likelihood, produces a guess for almost any model

Note:
Close by pointing forward. The undergraduate version of this chapter turns aim and scatter into bias and variance, and proves that the average squared miss is variance plus bias squared. The next chapter moves from judging recipes to generating them: one principle, likelihood, gives an estimator for almost any model.
