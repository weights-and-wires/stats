---
title: Sufficiency and data reduction
subtitle: The definition, the factorisation theorem, and Rao-Blackwell
notes: |
  The school course showed, one calculation at a time, that a count of heads
  keeps every scrap of evidence about a coin. Today we make that precise,
  turn the check into algebra, and use it to build better estimators.
---

# Introduction

From "the order does not matter" to a definition and a theorem.

Note:
We open with where these ideas show up at work, recall the tools we need,
and lay out the four steps of the session.

### Aggregates you already store {#hook}

Many systems keep summaries, not raw records:

- A monitoring service keeps counts and totals per minute
- A dashboard keeps a running sum and sum of squares
- An A/B platform keeps successes and trials per arm

**The chapter's question:** which summaries lose nothing, and what do you gain by using them?

> [!QUESTION] Is this about storage or about estimation?
> Both. The same idea says what to keep and how to improve an estimator built from it.

Note:
Most production systems already compress data into aggregates, usually for
cost reasons. This chapter tells you when that compression is lossless for a
given parameter. It also hands you a procedure, Rao-Blackwell, that turns a
crude estimator into a better one using exactly those aggregates.

### What you already know {#already-know book=s-what-you-already-know}

- Unbiased: $\mathbb{E}[\hat\theta] = \tau(\theta)$; variance measures sample-to-sample spread
- Law of total variance: $\operatorname{Var}(W) = \mathbb{E}[\operatorname{Var}(W\mid T)] + \operatorname{Var}(\mathbb{E}[W\mid T])$
- Tower property: $\mathbb{E}[\mathbb{E}[W \mid T]] = \mathbb{E}[W]$
- I.i.d. likelihood: $L(\theta \mid x) = \prod_i f(x_i;\theta)$
- A statistic depends on the sample, never on unknown parameters

Note:
These five facts carry the whole session. The law of total variance and the
tower property will prove Rao-Blackwell in two lines, so make sure the room
is comfortable with them. The school course showed that a count of heads
keeps all the evidence; it never said why, or how to check a model you have
not multiplied out by hand.

### Road map {#roadmap}

Four steps, from definition to estimator:

```mermaid
flowchart LR
  A["Sufficiency, precisely"] --> B["Factorisation theorem"]
  B --> C["Minimal sufficiency"]
  C --> D["Rao-Blackwell"]
  D --> E["Assumptions and failures"]
```

Note:
We define sufficiency through a conditional distribution. The factorisation
theorem turns that definition into an algebra check. Minimal sufficiency asks
for the smallest such summary. Rao-Blackwell uses sufficiency to improve
estimators, and we end with where each piece breaks.

# Sufficiency, precisely

A conditional distribution that forgets the parameter.

Note:
This section gives the definition everything else rests on, checks it on
five coin tosses, and explains why it deserves the name "sufficient".

### The definition {#definition video=definition book=s-sufficiency-precisely}

$T = T(X_1,\ldots,X_n)$ is **sufficient** for $\theta$ if the conditional distribution of $(X_1,\ldots,X_n)$ given $T = t$ does not depend on $\theta$, for every $t$.

> [!KEY]
> Once you know $t$, the rest of the sample has the same law whatever $\theta$ is.

> [!QUESTION] Why condition, instead of comparing likelihoods?
> Conditioning states exactly what is left after $T$: if that leftover is free of $\theta$, it cannot inform you about $\theta$.

Note:
Read the definition slowly; it is the one sentence the chapter is built on.
The conditional distribution of the sample given the statistic must not
involve the parameter. The question box links back to the school picture,
where we compared curves; conditioning is the version you can prove things
with.

### Five tosses, three heads {#five-tosses video=definition book=s-sufficiency-precisely}

Bernoulli$(p)$, $n = 5$, $T = \sum_i X_i = 3$. Each of the $\binom{5}{3} = 10$ arrangements has probability $p^3(1-p)^2$:

$$P(X = x \mid T = 3) = \frac{p^3(1-p)^2}{10\,p^3(1-p)^2} = \frac{1}{10}$$

- Change $p$, and the conditional distribution does not move
- So $T$ is sufficient for $p$

Note:
Each arrangement on its own has a probability that depends on p. Divide by
the chance of three heads and p cancels, leaving one tenth for every
arrangement. That cancellation is the definition in action. Next, why this
earns the word "sufficient".

### A fake sample is as good as the real one {#fake-sample video=fake-sample book=s-sufficiency-precisely}

Keep $t$, discard the sample, then rebuild one without knowing $\theta$:

```mermaid
flowchart LR
  A["Unknown θ"] --> B["Real sample"]
  B --> C["Record t only"]
  C --> D["Draw from X given T = t"]
  D --> E["Fake sample, same law"]
```

Anything beyond $t$ is noise a random generator could supply.

Note:
Record only the number of heads. Because the conditional distribution given
t has no theta in it, you can draw a fake sample from it: three heads placed
at random among five tosses. The fake sample has the same distribution as
the real one, so any inference works equally well on it. The real sample's
extra detail was never about theta.

# The factorisation theorem

Turn the definition into algebra.

Note:
Checking a conditional distribution from scratch is tedious. This section
gives a shortcut that works straight from the density, applies it to four
models, and then asks which sufficient statistic is smallest.

## The theorem

### Factorise the joint density {#factorisation video=factorisation book=s-the-factorisation-theorem}

$T$ is sufficient for $\theta$ **if and only if**

$$f(x;\theta) = g\big(T(x),\theta\big)\, h(x)$$

- $g$ may involve $\theta$, but sees the data only through $T(x)$
- $h$ may involve the data any way it likes, but contains no $\theta$
- All dependence on $\theta$ passes through $T$

Note:
This is the workhorse. Split the joint density into two factors. The first
may contain theta but touches the data only through T. The second may be any
function of the data, but has no theta. If you can do that split, T is
sufficient, and conversely. The proof is in the postgraduate course; here we
use it.

### Poisson, step by step {#poisson-factorised book=s-the-factorisation-theorem}

For an i.i.d. Poisson$(\lambda)$ sample:

$$\prod_{i=1}^n \frac{\lambda^{x_i}e^{-\lambda}}{x_i!} = \underbrace{e^{-n\lambda}\lambda^{\sum_i x_i}}_{g(T,\lambda)} \times \underbrace{\frac{1}{\prod_i x_i!}}_{h(x)}$$

- $g$ depends on the data only through $T = \sum_i X_i$
- $h$ holds the factorials, with no $\lambda$
- So the total is sufficient, as the café example promised

Note:
Collect the lambdas and the exponentials into one factor; they depend on the
data only through the sum. The factorials go into h. That is the school
café result, proved for every Poisson sample in one line instead of by
comparing patterns.

### Four models, four factorisations {#four-models video=four-models book=s-the-factorisation-theorem}

The theorem reads the statistic off each density:

| Model | Sufficient $T$ | Why it factors |
|---|---|---|
| Bernoulli$(p)$ | $\sum_i X_i$ | $p^{\sum x_i}(1-p)^{n-\sum x_i} \times 1$ |
| Poisson$(\lambda)$ | $\sum_i X_i$ | $e^{-n\lambda}\lambda^{\sum x_i} \times (\prod_i x_i!)^{-1}$ |
| Normal$(\mu,\sigma_0^2)$, $\sigma_0^2$ known | $\sum_i X_i$ | term in $\sum x_i$ and $\mu$, times a term in $\sum x_i^2$ alone |
| Uniform$(0,\theta)$ | $\max_i X_i$ | $\theta^{-n}\mathbf{1}\{\max_i x_i \le \theta\} \times \mathbf{1}\{\min_i x_i \ge 0\}$ |

Note:
Walk down the table. The first three have the familiar sum. For the normal
with known variance, expand the square in the exponent: the cross term pairs
mu with the sum, and the sum of squares sits in a factor with no mu. The last
row is different, and it gets the next two slides.

## The uniform

### The maximum carries θ {#uniform video=uniform book=s-the-factorisation-theorem}

The density is $1/\theta$ on $[0,\theta]$, so

$$f(x;\theta) = \theta^{-n}\,\mathbf{1}\{\max_i x_i \le \theta\} \times \mathbf{1}\{\min_i x_i \ge 0\}$$

- Every $x_i \le \theta$ exactly when $\max_i x_i \le \theta$
- $\theta$ enters through the edge of the support, not the shape

> [!QUESTION] Why not the sample mean?
> The mean does not tell you how close the largest observation sits to the boundary, and the boundary is where $\theta$ lives.

Note:
The uniform rewards a second look. The joint density is theta to the minus n
when every observation is below theta, and zero otherwise. Every observation
is below theta exactly when the largest one is. So the maximum, not the
mean, carries all the information about theta.

### Two samples, one likelihood {#uniform-likelihood video=uniform book=s-the-factorisation-theorem}

Samples $(1.2, 3.8, 0.5, 2.9)$ and $(3.1, 0.4, 3.8, 2.2)$ share $\max = 3.8$, $n = 4$:

```mermaid
xychart-beta
  title "Likelihood θ⁻⁴ × 1000, zero below 3.8"
  x-axis "θ" [3, 3.5, 3.8, 4, 4.5, 5, 5.5, 6, 7, 8]
  y-axis "likelihood × 1000" 0 --> 5
  line [0, 0, 4.796, 3.906, 2.439, 1.6, 1.093, 0.772, 0.416, 0.244]
```

The maximum likelihood estimate sits at the edge, $\hat\theta = 3.8$.

Note:
Both samples give the same likelihood: zero until theta reaches 3.8, then
theta to the minus four, falling away. The other three values in each sample
play no role at all. Notice the maximum likelihood estimate is the sample
maximum, which is biased low; we fix that later with Rao-Blackwell.

## Minimal sufficiency

### Sufficient statistics are not unique {#minimal video=minimal book=s-minimal-sufficiency}

- The whole sample is always sufficient: take $h(x) = 1$, $g = f$
- Any one-to-one function of a sufficient statistic is sufficient
- **Minimal sufficient**: a function of every other sufficient statistic
- It discards everything that can go, and no more

> [!QUESTION] Then why bother with "sufficient" at all?
> Because sufficiency alone allows the trivial answer. Ask for minimal sufficiency when you want the smallest summary.

Note:
Sufficiency is a floor, not a target. The full data trivially pass the test,
so "sufficient" alone tells you nothing about how much compression you got.
Minimal sufficiency is the most reduced version. Two samples share its value
exactly when they carry the same evidence about theta.

### Normal with both parameters unknown {#normal-pair book=s-minimal-sufficiency}

The exponent of the normal likelihood is

$$-\frac{1}{2\sigma^2}\Big(\sum_i x_i^2 - 2\mu\sum_i x_i + n\mu^2\Big)$$

- With $\sigma^2$ unknown, $\sum_i x_i^2$ no longer separates from $\theta$
- The pair $(\bar X, S^2)$ is minimal sufficient; $\bar X$ alone is not

> [!QUESTION] Why does a known variance need only one number?
> With $\sigma_0^2$ known, the $\sum x_i^2$ term has no unknown in it, so it moves into $h$.

Note:
Expand the square. When sigma squared is unknown, both the sum and the sum
of squares multiply unknowns, so g needs both. That is why your dashboard
keeps a running sum and a running sum of squares: together they are
sufficient for a normal mean and variance. The postgraduate course gives the
general test for minimality.

# Rao-Blackwell

Sufficiency becomes a procedure.

Note:
So far sufficiency describes what to keep. This section shows it also
improves estimators, proves the improvement with the law of total variance,
and works the five-toss example with numbers.

## The theorem

### Condition to improve {#rao-blackwell video=rao-blackwell book=s-rao-blackwell-sufficiency-produces-a-better-estimator}

Let $W$ be unbiased for $\tau(\theta)$ and $T$ sufficient. Define $\varphi(T) = \mathbb{E}[W \mid T]$. Then:

1. $\varphi(T)$ is a statistic: sufficiency makes the conditional law $\theta$-free
2. $\varphi(T)$ is unbiased: $\mathbb{E}[\varphi(T)] = \mathbb{E}[\mathbb{E}[W\mid T]] = \tau(\theta)$
3. For every $\theta$:

$$\operatorname{Var}(\varphi(T)) \le \operatorname{Var}(W)$$

Note:
Three claims. The first is subtle and uses sufficiency: the conditional
expectation is computed from a distribution with no theta in it, so you can
compute it from data. The second is the tower property. The third is the
payoff, and we prove it on the next slide.

### The proof: total variance, read the right way {#total-variance video=total-variance book=s-rao-blackwell-sufficiency-produces-a-better-estimator}

$$\operatorname{Var}(W) = \underbrace{\mathbb{E}[\operatorname{Var}(W\mid T)]}_{\ge 0} + \operatorname{Var}(\varphi(T))$$

- The first term averages variances, so it cannot be negative
- Hence $\operatorname{Var}(W) \ge \operatorname{Var}(\varphi(T))$
- Equality only when $\operatorname{Var}(W \mid T) = 0$: $W$ was already a function of $T$

> [!TIP]
> Conditioning throws away the first term: the part of $W$'s noise that $T$ cannot explain.

Note:
That is the entire proof. Split the variance of W into the expected
conditional variance plus the variance of phi. The first piece is an average
of variances, so it is at least zero. Strict improvement happens whenever W
uses information beyond T.

### Why the statistic must be sufficient {#why-sufficient book=d-rao-blackwell-three-times-with-the-numbers}

Condition on something that is not sufficient, and the result may not be computable.

- $X_1, X_2$ independent $N(\mu, 1)$
- $\mathbb{E}[X_1 \mid X_2] = \mu$
- A perfect "estimator" that depends on the unknown

> [!QUESTION] Can I condition on any summary I like?
> Only on a sufficient one. Sufficiency is what keeps $\mathbb{E}[W \mid T]$ free of $\theta$.

Note:
This is the trap. Conditioning on X2, which is independent of X1, gives back
mu itself: a perfect answer you cannot calculate. The sufficiency condition
is not decoration. It is exactly what makes the improved estimator a
statistic.

## Worked example

### Conditioning the first toss on the total {#worked-conditioning video=worked-conditioning book=s-a-worked-example}

Bernoulli$(p)$, $n = 5$, crude estimator $W = X_1$: unbiased, variance $p(1-p)$.

- Given $T = 3$, toss 1 is a head in 6 of the 10 arrangements: $3/5$
- By symmetry, each position holds a head with chance $t/5$

$$P(X_1 = 1 \mid T = t) = \frac{t}{5} \implies \varphi(T) = \frac{T}{5} = \bar X$$

Rao-Blackwellizing the first toss reproduces the sample mean.

Note:
Start from the laziest unbiased estimator: look at the first toss and
ignore the other four. Condition on the total. Every position is equally
likely to hold each head, so the conditional chance that toss 1 is a head is
t over 5. The improved estimator is the sample mean, which is reassuring.

### Same centre, a fifth of the variance {#worked-gain video=worked-gain book=s-a-worked-example}

With $p = 0.4$, $\bar X$ spreads over six values near the centre:

```mermaid
xychart-beta
  title "Distribution of x̄, n = 5, p = 0.4"
  x-axis "x̄" [0, 0.2, 0.4, 0.6, 0.8, 1]
  y-axis "probability" 0 --> 0.4
  bar [0.0778, 0.2592, 0.3456, 0.2304, 0.0768, 0.0102]
```

$X_1$ is $0$ or $1$: $\operatorname{Var} = 0.24$. $\bar X$: $0.24/5 = 0.048$.

Note:
The first toss alone puts all its mass at the two extremes, 0 with chance
0.6 and 1 with chance 0.4. The sample mean spreads over six values clustered
around 0.4. Its variance is 0.048 against 0.24, a factor of five, which is
exactly n. Both still average to 0.4.

### Where the variance went {#variance-split video=total-variance book=s-a-worked-example}

The law of total variance, with $p = 0.4$ and $n = 5$:

```mermaid
xychart-beta
  title "Splitting the variance of W, p = 0.4, n = 5"
  x-axis ["Var of W", "Expected conditional var", "Var of φ"]
  y-axis "variance" 0 --> 0.26
  bar [0.24, 0.192, 0.048]
```

Conditioning removes the $0.192$ that $T$ cannot explain.

Note:
Put numbers on the proof. The crude estimator's variance, 0.24, splits into
0.192 of noise that the total cannot explain, plus 0.048 that remains in the
sample mean. Conditioning discards the first piece and keeps the bias at
zero.

### Three more improvements {#more-examples book=d-rao-blackwell-three-times-with-the-numbers}

The same recipe on other models:

| Target | Crude $W$ | $\varphi(T)$ | Variance |
|---|---|---|---|
| $e^{-\lambda}$, Poisson, $n=10$, $\lambda=2$ | $\mathbf{1}\{X_1 = 0\}$ | $(1-1/n)^T$ | $0.1170 \to 0.004055$ |
| $p(1-p)$, $n=6$, $p=0.3$ | $X_1(1-X_2)$ | $T(n-T)/(n(n-1))$ | $0.1659 \to 0.00854$ |
| $\theta$, Uniform, $n=5$ | $2X_1$ | $\frac{n+1}{n}\max_i X_i$ | $\theta^2/3 \to \theta^2/35$ |

Note:
Three more runs of the recipe. The Poisson zero-probability estimator
improves by a factor of about 29. The second row rediscovers the n minus one
divisor of the sample variance for 0-1 data. The third fixes the low bias of
the uniform maximum by scaling it up. Starting from twice the sample mean
gives the same answer, a hint of the uniqueness the postgraduate course
proves.

# Assumptions and when they fail

What each result needs.

Note:
Every result today has conditions. This section lists them, then shows a
case where the part of the data that sufficiency discards is exactly the
part you need.

### What each result needs {#assumptions video=assumptions book=s-assumptions-and-when-they-fail}

- **Factorisation** needs a density or mass function you can write down
- **Sufficient is not small**: the whole sample always qualifies; ask for minimal
- **Rao-Blackwell** needs an unbiased starting point; some targets have none
- **Uniform-type models** put $\theta$ in the support, so handle the indicators directly

> [!QUESTION] What if my estimator is biased?
> The bias stays and the variance shrinks, so MSE falls. But it still aims at the wrong value.

Note:
Go through these four quickly, then dwell on the question. People hope
conditioning will repair a biased estimator. It cannot: the tower property
preserves the mean exactly, bias and all. You get a less noisy estimator of
the wrong thing.

### When the model is wrong, the discarded part is the evidence {#model-check book=d-when-the-model-is-wrong-the-discarded-part-is-the-evidence}

Walk-ins in 8 hourly slots: 0, 7, 1, 9, 2, 0, 8, 1. Under Poisson, $T = 28$ is sufficient, $\hat\lambda = 3.5$.

$$D = \frac{\sum_i (x_i - \bar x)^2}{\bar x} = \frac{102}{3.5} \approx 29.1$$

- Under the model, $D$ is about $\chi^2_7$, mean 7; tail probability about $0.00014$
- The Poisson model is untenable: the slots are not alike

> [!KEY]
> Estimate with the sufficient statistic; check the model with what it discards.

Note:
Sufficiency is a statement inside a model. If the model is wrong, the part
the total discards, the spread of the counts, is where the evidence lives.
Here the counts swing from 0 to 9 when a Poisson with mean 3.5 should not.
This is why residual plots matter: under the model they carry no
information about the parameters, so any pattern is evidence against the
model.

# Summary

What to keep, and what comes next.

Note:
Let's collect the session: key ideas, formulas, a decision guide, and the
link to the next chapter.

### Key ideas {#key-ideas}

- Sufficient: the sample given $T$ has a $\theta$-free law
- Factorisation: all dependence on $\theta$ passes through $T$
- The statistic can be a sum, a pair, or a maximum, depending on the model
- Minimal sufficient: a function of every other sufficient statistic
- Rao-Blackwell: conditioning an unbiased estimator on $T$ never raises variance
- Sufficiency holds inside a model; the discarded part checks the model

Note:
Six lines. The first two are the definition and the tool for checking it.
The middle two say what the summary looks like. The last two say what you
can do with it, and the caution that comes with it.

### Formulas to remember {#formulas-to-remember}

$$f(x;\theta) = g\big(T(x),\theta\big)\, h(x)$$

$$\operatorname{Var}(W) = \mathbb{E}[\operatorname{Var}(W\mid T)] + \operatorname{Var}(\varphi(T)), \qquad \varphi(T) = \mathbb{E}[W \mid T]$$

- Bernoulli, Poisson, known-variance normal: $T = \sum_i X_i$
- Normal, both unknown: $(\bar X, S^2)$
- Uniform$(0,\theta)$: $\max_i X_i$

Note:
Two formulas and three answers. The factorisation finds the statistic, the
total-variance identity proves the improvement. The three bullets are the
statistics worth knowing by heart, because they recur through the rest of
the course.

### Which tool when {#which-tool}

Use this sequence on an unfamiliar model:

```mermaid
flowchart TD
  A["Write the joint density"] --> B["Factorise: find T"]
  B --> C{"Smallest T needed?"}
  C -->|Yes| D["Check minimal sufficiency"]
  C -->|No| E{"Have an unbiased W?"}
  D --> E
  E -->|Yes| F["Compute E of W given T"]
  E -->|No| G["Rao-Blackwell does not apply"]
```

Note:
This is the working procedure. Write the density and factorise it to find
the sufficient statistic. If you need the smallest summary, check
minimality. If you have any unbiased estimator, condition it on T to get one
that is at least as good.

### What's next {#whats-next video=where-next book=s-stepping-up}

- A best single number is still a single number
- The next chapter, on confidence intervals, says how wrong it might be
- The postgraduate course proves the factorisation theorem, adds completeness, and turns "no worse" into "the unique best"

> [!QUESTION] Is the Rao-Blackwellized estimator the best possible?
> Not yet proven. That needs completeness, which the postgraduate course supplies with the Cramér-Rao bound.

Note:
Close the loop. We know what to keep and how to improve an estimator with
it. We have not shown the result is the best unbiased estimator, and we have
not said how uncertain any estimate is. The next chapter takes up
uncertainty with confidence intervals.
