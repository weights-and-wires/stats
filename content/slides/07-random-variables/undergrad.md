---
title: Random variables, as functions
subtitle: Distribution functions, mixed laws, and transformations
notes: |
  The school level gave you two recipes: sum a mass function, or take the area under a density. Today we replace both recipes with one object, the distribution function, and use it to handle mixed measurements, simulation, and transformed variables.
---

# Introduction

One object instead of two recipes.

Note:
Open with a measurement that fits neither recipe, then set out the three questions this session answers.

### A measurement that fits neither recipe {#hook video=two-recipes book=s-what-you-already-know}

Daily rainfall at a weather station: on many days it is exactly 0, on the rest it is any positive amount.

- Not discrete: the positive amounts vary smoothly
- Not continuous: $P(X = 0) > 0$
- Three questions follow:
  - Why only two cases?
  - What describes a part-discrete, part-continuous measurement?
  - What is the distribution of $Y = g(X)$?

Note:
Rainfall is the motivating case. A mass function cannot describe the smooth positive amounts, and a density cannot put positive probability on the single value zero. So the two-recipe picture from school breaks on a measurement any data team meets. This session answers three questions: why only two cases, what to do with mixed measurements, and how to get the distribution of a variable built from another one.

### What you already know {#already-know book=s-what-you-already-know}

- Discrete: $p(x) \ge 0$ with $\sum_x p(x) = 1$
- Continuous: $f(x) \ge 0$ with $\int_{-\infty}^{\infty} f(x)\,dx = 1$, and $P(X = x) = 0$
- $F(x) = P(X \le x)$ is a running total, by summing $p$ or integrating $f$
- Interval probabilities come from $F$, or from summing or integrating

Note:
A quick recap of the school tier, so everyone starts from the same place. Stress the third bullet: the distribution function was built from the mass function or the density. Today we turn that around. We start from the distribution function and read the mass function and the density off it, which is what lets one object cover every case.

### The road ahead {#roadmap}

1. **Random variables and their distribution functions:** the definition and three properties
2. **Mixed distributions:** jumps and slopes in one function
3. **The probability integral transform:** turning uniforms into any distribution
4. **Functions of a random variable:** the cdf method and change of variables
5. **Summary:** formulas and a decision guide

Note:
Here is the route. First the formal definition and the properties every distribution function has. Then mixed distributions such as rainfall and censored lifetimes. Then the probability integral transform, which powers random number generation. Last, the cdf method for transformed variables, and the assumptions that each shortcut needs.

# Random variables and their distribution functions

The formal object, and what every $F$ must satisfy.

Note:
This section gives the definition, proves the three properties of a distribution function from the axioms, and shows how to read a mass function or a density off F.

## A function on outcomes

### A random variable is a function {#a-function video=a-function book=s-the-random-variable-as-a-function}

$X$ maps each outcome of an experiment to a real number.

```mermaid
flowchart LR
  O["Outcome: a pair of faces"] --> X["Rule X: add the faces"]
  X --> R["A real number, 2 to 12"]
  R --> D["Distribution: P(X ∈ A)"]
```

- The randomness lives in which outcome occurs
- Once it occurs, $X$ assigns its number with nothing random left

Note:
Formally, a random variable is a function from outcomes to real numbers. For two dice, the outcomes are 36 pairs and X sends each to its sum. Stress where the randomness lives: in the outcome, not in the rule. The last box in the diagram is what we work with from here on, the distribution that X induces on the real line.

### The distribution it induces {#induced book=s-the-random-variable-as-a-function}

For any set $A$ of real numbers:

$$P(X \in A) = P(\{\text{outcomes that } X \text{ sends into } A\})$$

- The distribution function is the case $A = (-\infty, x]$
- Every later definition is a statement about this distribution

> [!QUESTION] Why define a function if I only ever use the distribution?
> The function lets you build $Y = g(X)$ and combine variables on one experiment.

Note:
In practice you rarely touch the outcomes directly. You work with the distribution: the probability that X lands in a set A. The distribution function is one special family of sets, the half-lines up to x. The function view earns its keep when you build new variables from old ones, which is the last section of this session.

## Three properties

### Property 1: F never decreases {#non-decreasing video=properties book=s-properties-of-the-distribution-function}

Take $a \le b$. Any outcome with $X \le a$ also has $X \le b$:

$$\{X \le a\} \subseteq \{X \le b\} \implies F(a) \le F(b)$$

- Probability is monotone under set inclusion
- Nothing about the shape of the distribution was used

Note:
Three properties hold for every distribution function, and each follows from the axioms alone. The first is the easiest. A smaller cut-off gives a smaller event, and a smaller event cannot have larger probability. Stress that no assumption about X entered. That is the pattern for all three proofs: translate the property into a statement about events, then apply an axiom.

### Property 2: F is right-continuous {#right-continuous book=s-properties-of-the-distribution-function}

$$F(x) = \lim_{h \to 0^+} F(x + h)$$

- The events $\{X \le x + 1/n\}$ shrink down to $\{X \le x\}$
- Continuity of probability carries the limit through

> [!QUESTION] Why right, and not left?
> From the left, $\{X \le x - 1/n\}$ grows to $\{X < x\}$, so $F(x^-) = P(X < x)$. It misses $P(X = x)$.

Note:
Approach any point from the right and F settles on its value there. The proof uses continuity of probability along a shrinking sequence of events. The asymmetry is worth a minute, because someone will ask. From the left, the events grow to "X strictly less than x", which leaves out the mass at x itself. That gap between the two sides is exactly the jump we read off in two slides.

### Property 3: limits at the ends {#limits book=s-properties-of-the-distribution-function}

$$\lim_{x \to -\infty} F(x) = 0, \qquad \lim_{x \to \infty} F(x) = 1$$

- $\{X \le x\}$ shrinks to the impossible event, and grows to the certain event
- The three properties are also **sufficient**: any such function is the $F$ of some random variable

> [!QUESTION] So I can invent a distribution by writing down F?
> Yes. Any non-decreasing, right-continuous function with these limits works.

Note:
The third property is about the ends. As x runs to minus infinity, the event shrinks to nothing; as x runs to plus infinity, it grows to everything. The converse is the useful part for practitioners. You can design a distribution by writing down a function with the right shape, without first inventing an experiment. Wackerly section 4.2 gives the full argument.

## Reading F

### Jumps give the mass function {#recover-jumps video=recover book=s-recovering-the-pmf-and-the-density-from-f}

If $X$ is discrete, $F$ is a step function, and the jump at $x$ is the mass there:

$$p(x) = F(x) - F(x^-)$$

**Dice example.** At 7, $F(7) = 21/36$ and $F(7^-) = F(6) = 15/36$, so $p(7) = 6/36$.

Note:
Given F, you can read off what kind of variable you have. For a discrete variable F is a staircase, and the height of each step is the probability at that point. Check it on the dice: the running total jumps from 15 over 36 to 21 over 36 at 7, a jump of 6 over 36, which matches the count of six pairs.

### Slope gives the density {#recover-slope book=s-recovering-the-pmf-and-the-density-from-f}

If $F$ is differentiable, $f(x) = F'(x)$. Exponential, rate $\lambda = 2$: $F(x) = 1 - e^{-2x}$, $f(x) = 2e^{-2x}$.

```mermaid
xychart-beta
  title "Exponential F, rate 2"
  x-axis "x" [0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2]
  y-axis "F(x)" 0 --> 1
  line [0, 0.393, 0.632, 0.777, 0.865, 0.918, 0.95, 0.97, 0.982]
```

> [!KEY]
> Continuous means $F$ has no jumps at all.

Note:
For a continuous variable, the density is the slope of F, by the fundamental theorem of calculus. The exponential curve is steep near zero, where the density is highest, and flattens as the density falls away. So jumps give mass and slopes give density. A continuous random variable is exactly one whose F never jumps.

# Mixed distributions

Jumps and slopes in one function.

Note:
With jumps and slopes in hand, we can describe the rainfall from the opening slide.

### Rainfall: a jump and a slope {#mixed video=mixed book=s-mixed-distributions}

No rain on a fraction $p_0$ of days; on rainy days the amount has a continuous cdf $G$:

$$F(x) = \begin{cases} 0 & x < 0 \\ p_0 + (1 - p_0)\,G(x) & x \ge 0 \end{cases}$$

- A jump of size $p_0$ at $x = 0$: the point mass
- Smooth growth afterwards: the continuous part
- Neither a mass function alone nor a density alone describes $X$

Note:
Read the formula piece by piece. Below zero, nothing. At zero, F jumps to p nought, the share of dry days. After that it climbs smoothly, weighted by the share of rainy days. You need both a jump and a slope in the same function. This is the payoff of starting from F: it handles a case the two recipes could not.

### The picture {#mixed-picture book=s-mixed-distributions}

With $p_0 = 0.6$ and, for illustration, $G$ exponential with mean 5 mm:

```mermaid
xychart-beta
  title "Rainfall F with p0 = 0.6"
  x-axis "Rainfall in mm" [-4, -2, 0, 2, 4, 6, 8, 10, 12, 14, 16]
  y-axis "F(x)" 0 --> 1
  bar [0, 0, 0.6, 0.732, 0.82, 0.88, 0.919, 0.946, 0.964, 0.976, 0.984]
```

Note:
Here the jump is the step from 0 to 0.6 at zero millimetres: sixty per cent of days are dry. After that the bars creep upwards towards 1 as heavier rainfall becomes rarer. The exponential choice for G is only for the picture; the formula leaves G general. Ask the room to point at the jump and at the slope.

### Censoring: a second source of atoms {#censoring book=d-extended-examples-censored-lifetimes-and-the-weakest-link}

Bulb lifetime $T$ is exponential, mean 1000 hours. The rig stops at 1500 hours, so you record $Y = \min(T, 1500)$.

$$P(Y = 1500) = P(T \ge 1500) = e^{-1.5} \approx 0.223$$

- About 22 per cent of records sit exactly on 1500
- Below 1500, $F_Y$ rises smoothly like the exponential

> [!QUESTION] Where do mixed distributions turn up at work?
> Censored tests, insurance claims with many zeros, and rounded or capped values.

Note:
Censoring is the other everyday source of mixed distributions. The test rig switches off before some bulbs fail, so those bulbs are all recorded at 1500 hours. That creates an atom at 1500 holding about 22 per cent of the probability, while the rest is spread continuously. The same pattern appears whenever a measurement has a meaningful zero or a cap.

### What goes wrong if you ignore the atom {#ignore-atom book=d-extended-examples-censored-lifetimes-and-the-weakest-link}

- Fit a density to the records: the spike at 1500 looks like a real peak in lifetimes
- Average the records: you estimate $\mathbb{E}[\min(T, 1500)] \approx 777$ hours, not $\mathbb{E}[T] = 1000$

> [!WARNING]
> Treating a mixed measurement as purely continuous drops the point mass entirely.

Note:
Two mistakes follow from ignoring the atom. A fitted density reads the pile-up at 1500 as a feature of the bulbs, when it is a feature of the test. And the plain average underestimates the mean lifetime by more than 200 hours. The 777 comes from the next chapter's tail-sum formula. Survival analysis exists because censored data needs its own likelihood.

# The probability integral transform

Feed a variable into its own $F$.

Note:
This section proves one short result and turns it into the standard way to simulate continuous random variables.

### F(X) is uniform {#integral-transform video=integral-transform book=s-the-probability-integral-transform}

Let $X$ be continuous with strictly increasing $F$, and set $U = F(X)$. For $0 \le u \le 1$:

$$P(U \le u) = P(X \le F^{-1}(u)) = F(F^{-1}(u)) = u$$

- That is the cdf of Uniform(0, 1)
- Values of $X$ bunch where the density is high; $F$ spreads them evenly

Note:
Feed X into its own distribution function and the result is uniform on zero to one. The proof is one line, but each step needs an honest inverse of F, which is why we ask for F continuous and strictly increasing. The intuition: F stretches the dense regions of X and compresses the sparse ones until everything is spread evenly.

### Run it backwards: inverse transform sampling {#inverse-sampling book=s-the-probability-integral-transform}

```mermaid
flowchart LR
  U["Draw U from Uniform(0, 1)"] --> I["Apply the inverse cdf"]
  I --> X["X = F⁻¹(U) has cdf F"]
```

> [!QUESTION] Does F(X) stay uniform when X is discrete?
> No. F is a step function, so F(X) takes only the few values F jumps to.

Note:
Reverse the argument and you have a sampler. Draw a uniform, push it through the inverse cdf, and the result has distribution F. Most random number generation for continuous distributions works this way. Expect the discrete question. For a discrete variable, F skips values on its way up, so F of X lands on a handful of points, which is nothing like uniform.

### Worked example: exponential draws {#worked-example video=worked-example book=s-a-worked-example}

For rate $\lambda$, $F(x) = 1 - e^{-\lambda x}$ inverts to:

$$F^{-1}(u) = -\frac{\ln(1 - u)}{\lambda}$$

With $\lambda = 2$ and NumPy's generator at seed 0:

| Draw | $u$ | $x = F^{-1}(u)$ |
|---|---|---|
| 1 | 0.637 | 0.507 |
| 2 | 0.270 | 0.157 |
| 3 | 0.041 | 0.021 |
| 4 | 0.017 | 0.008 |
| 5 | 0.813 | 0.839 |
| 6 | 0.913 | 1.220 |

Note:
Solve u equals one minus e to the minus lambda x for x, and you get the inverse cdf. Then plug in six uniform draws. Check one with the room: minus the log of 0.363, over 2, is about 0.507. No step mentions the exponential density. You only needed a uniform draw and the inverse of the target cdf.

### Many draws settle onto the density {#many-draws video=many-draws book=s-a-worked-example}

5000 draws, bins of width 0.25 (bars), against $2e^{-2x}$ (line):

```mermaid
xychart-beta
  title "Inverse transform draws, rate 2"
  x-axis "Bin midpoint x" [0.125, 0.375, 0.625, 0.875, 1.125, 1.375, 1.625, 1.875]
  y-axis "Density" 0 --> 1.8
  bar [1.59, 0.96, 0.56, 0.35, 0.21, 0.12, 0.08, 0.05]
  line [1.56, 0.94, 0.57, 0.35, 0.21, 0.13, 0.08, 0.05]
```

Note:
Repeat the recipe five thousand times and the histogram, scaled to density, lies on top of the exponential curve. The small gaps are sampling noise. The lesson is that sampling from any continuous distribution with an invertible cdf reduces to sampling from a uniform.

# Functions of a random variable

From the distribution of $X$ to the distribution of $g(X)$.

Note:
The third opening question: given X, what is the distribution of a variable built from it? We work through F, then derive a shortcut, then see where the shortcut breaks.

## The cdf method

### Work through the cdf {#cdf-method video=cdf-method book=s-functions-of-a-random-variable-the-cdf-method}

For $Y = g(X)$:

$$F_Y(y) = P(g(X) \le y) = P\big(X \in g^{-1}((-\infty, y])\big)$$

1. Write the event $\{Y \le y\}$ as an event about $X$
2. Compute its probability from $X$'s distribution
3. Differentiate if you want $f_Y$

Note:
The cdf method always works because it goes back to the definition. Rewrite "Y at most y" as a statement about X, compute that probability with what you know about X, and differentiate if you need the density. The next slide runs it on a concrete example.

### Example: squaring a uniform {#square-uniform book=s-functions-of-a-random-variable-the-cdf-method}

$X \sim$ Uniform(0, 1), $Y = X^2$. For $0 \le y \le 1$, $F_Y(y) = P(X \le \sqrt{y}) = \sqrt{y}$, so $f_Y(y) = \tfrac{1}{2}y^{-1/2}$.

```mermaid
xychart-beta
  title "Density of Y = X², X uniform"
  x-axis "y" [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
  y-axis "f(y)" 0 --> 1.8
  line [1.58, 1.12, 0.91, 0.79, 0.71, 0.65, 0.6, 0.56, 0.53, 0.5]
```

Note:
Squaring keeps values in zero to one, but pushes them towards zero: 0.5 squared is 0.25. So Y piles up near zero, and its density blows up there. The cdf method gets this in two lines: Y at most y is the same as X at most root y, which has probability root y. Differentiate and you have the density.

### The change-of-variables formula {#change-of-variables video=change-of-variables book=s-functions-of-a-random-variable-the-cdf-method}

If $g$ is monotonic and differentiable:

$$f_Y(y) = f_X(g^{-1}(y)) \left| \frac{d}{dy} g^{-1}(y) \right|$$

- A thin band of $y$ holds the same probability as the band of $x$ it came from
- The derivative rescales for the stretch or squeeze

> [!QUESTION] Why the absolute value?
> A decreasing $g$ gives a negative derivative, and a density cannot be negative.

Note:
When g is one-to-one, the cdf method collapses to this formula. The intuition is conservation: a narrow band of y values came from a narrow band of x values, and the two bands carry the same probability. If g squeezes the band, the density goes up; if it stretches, the density goes down. The same idea scales up to transformations of many variables.

## When the shortcut breaks

### Many-to-one maps {#many-to-one video=many-to-one book=s-assumptions-and-when-they-fail}

$X \sim$ Uniform(−1, 1), $Y = X^2$: each $y$ comes from $x = \sqrt{y}$ and $x = -\sqrt{y}$. Sum the branches:

$$f_Y(y) = \tfrac{1}{2}\cdot\tfrac{1}{2\sqrt{y}} + \tfrac{1}{2}\cdot\tfrac{1}{2\sqrt{y}} = \frac{1}{2\sqrt{y}}, \quad 0 < y < 1$$

> [!QUESTION] What if I apply the formula once?
> You get $1/(4\sqrt{y})$, which integrates to $1/2$. Half the probability goes missing.

Note:
The formula needs g one-to-one on the range of X. Squaring on minus one to one is two-to-one, so every y has two sources. Each branch contributes its share, and you add them. Applying the formula once gives a function whose area is only one half, which is a quick way to spot the mistake. When in doubt, go back to the cdf method.

### The weakest link: minima at work {#weakest-link book=d-extended-examples-censored-lifetimes-and-the-weakest-link}

20 independent disks, each lifetime exponential with mean 5 years. First failure $m$:

$$P(m > t) = \left(e^{-t/5}\right)^{20} = e^{-4t}, \qquad P(m > 1) = e^{-4} \approx 0.018$$

> [!QUESTION] What if the disks share a power supply?
> Independence fails. With a shared supply failing at rate 0.1 and own faults at 0.1 each, $P(m > 1) = e^{-2.1} \approx 0.122$.

Note:
The cdf method in one line: the first failure is after t only if every disk survives past t, and independence turns "every" into a product. A disk that lasts five years on average gives an array that almost surely needs a repair in its first year. The power-supply case keeps every disk's lifetime at mean 5, yet the answer changes by a factor of about 6.7. The marginals alone cannot tell you whether you have independence.

### Assumptions and what breaks {#assumptions video=assumptions book=s-assumptions-and-when-they-fail}

| Tool | Needs | If it fails |
|---|---|---|
| Change of variables | $g$ one-to-one | Sum over branches |
| $f = F'$ | $F$ differentiable | Misses mass at jumps |
| $F(X) \sim$ Uniform | $F$ continuous, strictly increasing | Jumps: not uniform |
| One recipe only | Purely discrete or continuous | Drops point masses |

Note:
Four assumptions carried this session, and each fails quietly. The change-of-variables shortcut needs a one-to-one g. Reading density off F needs differentiability; at a jump the derivative misses the mass. The integral transform needs F continuous and strictly increasing; flat stretches need a generalised inverse. And censored, rounded, or zero-heavy measurements are mixed, so a single recipe drops their atoms.

# Summary

What to keep, and where it leads.

Note:
Pull the threads together: the one object, the formulas, and when to use which tool.

### Key ideas {#key-ideas}

- A random variable is a function from outcomes to real numbers
- Every $F$ is non-decreasing, right-continuous, with limits 0 and 1
- Jumps of $F$ give the mass function; its slope gives the density
- Mixed distributions need both: rainfall, censoring
- $F(X)$ is uniform, so $F^{-1}(U)$ samples from $F$
- The cdf method finds the law of $g(X)$

Note:
Here is what to keep. Everything rests on the random variable as a function and the distribution function it induces. The three properties come from the axioms, and they are enough to define a distribution. Jumps and slopes cover discrete, continuous, and mixed cases in one picture. The integral transform and the cdf method are the two working tools.

### Formulas to remember {#formulas}

| Result | Formula |
|---|---|
| Mass at a point | $p(x) = F(x) - F(x^-)$ |
| Density | $f(x) = F'(x)$ |
| Mixed cdf, $x \ge 0$ | $F(x) = p_0 + (1 - p_0)G(x)$ |
| Inverse transform | $X = F^{-1}(U)$, $U \sim$ Uniform(0, 1) |
| Change of variables | $f_Y(y) = f_X(g^{-1}(y))\,\lvert (g^{-1})'(y) \rvert$ |

Note:
These five lines are the working formulas from this session. Point out that the first two read F, the third builds F, the fourth inverts F, and the fifth transforms it. Each one has a condition from the assumptions slide attached, so learn the condition with the formula.

### Which tool when {#which-tool}

```mermaid
flowchart TD
  S["You have X with cdf F"] --> A["Need its mass or density"]
  S --> B["Need samples"]
  S --> C["Need the law of g of X"]
  A --> A1["Jumps give mass, slope gives density"]
  B --> B1["Draw U, return F⁻¹ of U"]
  C --> C2["g one-to-one: change of variables"]
  C --> C3["Otherwise: cdf method, sum branches"]
```

Note:
Here is the decision guide. To describe X, read jumps and slopes off F. To simulate X, use the inverse transform. To find the law of a transformed variable, use the change-of-variables formula when g is one-to-one, and fall back on the cdf method, summing branches, when it is not.

### What comes next {#where-next video=where-next book=s-stepping-up}

- Next chapter: what a random variable is worth **on average**, and how far it wanders
- Expectation and variance are built from $p$, $f$, or $F$
- Still open: is "discrete plus continuous" the whole story?
- The postgraduate level answers with a third case, singular continuous

Note:
Once outcomes are numbers, you can ask about their average and their spread, and that is the next chapter. Leave one question hanging. We patched rainfall together from a jump and a slope, but we never proved those are the only two ingredients. They are not, and the postgraduate level shows a distribution with neither jumps nor a density.
