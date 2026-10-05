---
title: Expectation and moments
subtitle: Integrals, generating functions, and bounds on a tail
notes: |
  This session rebuilds expectation so it covers continuous quantities, packs every moment into one function, and asks what you can still say about a tail when you know only a mean or a variance. It ends with a distribution that has no mean at all.
---

# Introduction

From finite sums to the tools that make expectation computable.

Note:
We start from what the school level gave us, say why it is not enough, and lay out the road for the session.

### Why finite sums are not enough {#why-integrals book=s-what-you-already-know video=already}

- Waiting times, measurement errors, stock returns: values on an interval
- A finite sum cannot average over a continuum
- Some tails are so heavy that no mean exists

> [!KEY]
> What is a random quantity worth on average, how far does it stray, and when is that question meaningless?

Note:
The school tier averaged dice and lottery tickets, where a short sum does the job. Most quantities you model at work, such as server response times, forecast errors, and returns, live on an interval. We rebuild expectation for those, then extract tools that make it computable. The third bullet is the twist: some reasonable-looking models have no mean, and we need to know when that happens before we average anything.

### What you already know {#already-know book=s-what-you-already-know}

- $\mathbb{E}[X] = \sum_x x\,p(x)$ and $\operatorname{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2$
- Linearity: $\mathbb{E}[aX + b] = a\,\mathbb{E}[X] + b$
- Scaling by $a$ multiplies variance by $a^2$
- A density satisfies $f \ge 0$ and $\int f = 1$
- Independence: probabilities of joint events multiply

Note:
Five facts we lean on. The first three come from the school tier of this chapter, the density from the previous chapter, and independence from earlier still. If anyone is shaky on the variance shortcut, rebuild it now: expand the square and apply linearity. Everything that follows is these five facts plus calculus.

### The road ahead {#roadmap}

The session runs in five steps.

```mermaid
flowchart LR
  A["Integrals and LOTUS"] --> B["Moments and the MGF"]
  B --> C["Tail bounds"]
  C --> D["When no mean exists"]
  D --> E["Worked example"]
```

Note:
First we replace the sum with an integral and state when it exists. Then we package all the moments into one function, the moment generating function. Then come three inequalities that bound a tail from a mean or a variance alone. Then we meet the Cauchy distribution, where the whole machine breaks. We finish with a real data check and a summary.

# Expectation for continuous variables

The sum becomes an integral, with one condition attached.

Note:
This section gives the continuous definition, the condition for it to exist, and the shortcut that lets us average a function of X directly.

## From sums to integrals

### The definition {#continuous-definition book=s-expectation-for-a-continuous-random-variable video=continuous}

If $X$ has density $f$:

$$\mathbb{E}[X] = \int_{-\infty}^{\infty} x\, f(x)\, dx$$

- Exponential with rate 1: $f(x) = e^{-x}$ for $x \ge 0$
- $\mathbb{E}[X] = \int_0^\infty x e^{-x}\,dx = 1$

> [!TIP]
> Same weighted average as before: $f(x)\,dx$ plays the role of $p(x)$.

Note:
The integral is the sum with the weights spread continuously. A thin slice near x has probability about f of x times dx, and we weight x by that. For the exponential with rate 1, integration by parts gives 1. Stress that nothing conceptual has changed: it is still the balance point of the distribution. What does change is that an integral over the whole line can fail to converge, which is the next slide.

### When the expectation exists {#existence book=s-expectation-for-a-continuous-random-variable}

$$\mathbb{E}|X| = \int_{-\infty}^{\infty} |x|\, f(x)\, dx < \infty$$

- Without it, the positive and negative halves can each diverge
- Two infinities do not cancel to a well-defined number

> [!QUESTION] Why demand absolute convergence, not plain convergence?
> A sum of mixed signs can change value when you reorder it. Absolute convergence makes both halves finite, so their difference is one number.

Note:
This condition is not a technicality. If the positive half of the integral is infinite and the negative half is too, writing infinity minus infinity tells you nothing, and different ways of taking the limit give different answers. Requiring the absolute integral to be finite rules that out. Whenever we quote a mean without comment from here on, this condition holds. We will see a famous distribution that fails it.

### The law of the unconscious statistician {#lotus book=s-expectation-for-a-continuous-random-variable video=lotus}

$$\mathbb{E}[g(X)] = \int_{-\infty}^{\infty} g(x)\, f(x)\, dx$$

- No need for the distribution of $g(X)$
- $X \sim \text{Uniform}(0,1)$, $g(x) = x^2$: $\mathbb{E}[X^2] = \int_0^1 x^2\,dx = 1/3$

> [!QUESTION] Why the odd name?
> People use it so often without stating it that it became a joke. It still needs proof.

Note:
You rarely want the mean of X alone. You want the mean of a cost, a payoff, or X squared for a variance. This law lets you weight g of x with the density of X directly. For the uniform, E of X squared is one third, with no detour through the density of X squared. The discrete proof groups the x values that share the same g of x. The continuous proof runs through the tail-sum formula on the next slide.

### Additivity and the tail-sum formula {#additivity-tail-sum book=d-linearity-the-tail-sum-formula-and-the-unconscious-statistician}

$$\mathbb{E}[X + Y] = \mathbb{E}[X] + \mathbb{E}[Y] \quad \text{(no independence needed)}$$

$$\mathbb{E}[X] = \int_0^\infty P(X > x)\,dx \quad \text{for } X \ge 0$$

- Geometric: $\sum_{k \ge 1} (1-p)^{k-1} = 1/p$
- Bulb life $\min(T, 1500)$, $T$ exponential with mean 1000: $1000(1 - e^{-1.5}) \approx 777$ hours

Note:
Two results we use later. Additivity follows by summing the joint mass function over each variable in turn, and independence never enters. The tail-sum formula writes X as the integral of an indicator and swaps the order of integration. It gives the geometric mean with no series tricks, and it handles censored data: integrate the survival curve up to the censoring point and stop. The censored bulb averages about 777 hours.

## Moments and shape

### Moments, central moments, and shape {#moments book=s-moments-and-central-moments video=moments}

- $k$th moment $\mathbb{E}[X^k]$; $k$th central moment $\mathbb{E}[(X - \mu)^k]$
- Skewness $\mathbb{E}[(X-\mu)^3]/\sigma^3$; kurtosis $\mathbb{E}[(X-\mu)^4]/\sigma^4$
- Exponential(1): skewness 2, kurtosis 9; normal: 0 and 3

```mermaid
xychart-beta
  title "Exponential(1) density: a long right tail"
  x-axis "x" [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5]
  y-axis "f(x)" 0 --> 1
  line [1, 0.607, 0.368, 0.223, 0.135, 0.082, 0.05, 0.03, 0.018, 0.011, 0.007]
```

Note:
Central moments describe shape around the mean. The second is variance. The third, standardised, is skewness: zero when the distribution is symmetric, positive when the right tail is longer, as in this exponential. The fourth, standardised, is kurtosis, which measures how much mass sits in the tails relative to a normal, whose kurtosis is 3. The exponential's 9 says its tail is far heavier than a normal's. Writing out every moment by hand is tedious, which motivates the next section.

# Moment generating functions

One function that carries every moment.

Note:
The moment generating function packages the moment sequence into a single function. We define it, see why it is so useful for sums, and derive the standard cases.

### The definition and the derivative property {#mgf book=s-moment-generating-functions video=mgf}

$$M_X(t) = \mathbb{E}\!\left[e^{tX}\right], \quad t \text{ in an open interval around } 0$$

$$M_X^{(k)}(0) = \mathbb{E}[X^k]$$

- Uniqueness: equal MGFs near 0 mean equal distributions

> [!QUESTION] If I can compute moments by integrating, why bother?
> Uniqueness. Recognise an MGF and you know the whole distribution, which is how we identify sums.

Note:
Differentiate under the expectation and set t to zero. The first derivative gives E of X, the second E of X squared, and so on. That is the derivative property. The second property is uniqueness: if two moment generating functions agree on an interval around zero, the distributions are the same. Uniqueness is the real payoff, because it lets us identify the distribution of a sum, which is often hard to get any other way.

### Sums of independent variables {#mgf-sums book=s-moment-generating-functions video=mgf-sums}

$$M_{X+Y}(t) = \mathbb{E}[e^{tX}]\,\mathbb{E}[e^{tY}] = M_X(t)\,M_Y(t)$$

- Poisson: $M(t) = \exp(\lambda(e^t - 1))$
- Poisson(3) + Poisson(2): $\exp(5(e^t - 1))$, so Poisson(5)
- Normal: means add, variances add, the sum stays normal

> [!WARNING]
> The product rule needs independence. Dependent cross terms do not factor.

Note:
Independence lets the expectation of a product split into a product of expectations. So the distribution of a sum, normally a convolution, becomes multiplication of two known functions. Multiply two Poisson functions and the exponents add, giving a Poisson with the summed rate; uniqueness finishes the argument. The same multiplication shows sums of independent normals are normal. Without independence, you have to go back to the joint distribution.

### The standard cases {#mgf-table book=d-moment-generating-functions-worked-in-full}

The following table lists five MGFs worth knowing.

| Distribution | $M(t)$ | Finite for |
|---|---|---|
| Bernoulli($p$) | $1 - p + pe^t$ | all $t$ |
| Binomial($n, p$) | $(1 - p + pe^t)^n$ | all $t$ |
| Poisson($\lambda$) | $\exp(\lambda(e^t - 1))$ | all $t$ |
| Exponential, rate $\lambda$ | $\lambda/(\lambda - t)$ | $t < \lambda$ |
| $N(\mu, \sigma^2)$ | $\exp(\mu t + \sigma^2 t^2/2)$ | all $t$ |

Note:
Each row is a short derivation. The binomial is a sum of n independent Bernoullis, so its function is the Bernoulli one to the n. The Poisson sums an exponential series. The exponential integral converges only for t below lambda, which still covers an interval around zero, and that is all we need. The normal comes from completing the square. The next chapter builds on exactly these families.

### Reading moments off the series {#mgf-series book=d-moment-generating-functions-worked-in-full}

$$M(t) = \sum_{k} \mathbb{E}[X^k]\,\frac{t^k}{k!}$$

- Exponential: $\lambda/(\lambda - t) = \sum_k (t/\lambda)^k$, so $\mathbb{E}[X^k] = k!/\lambda^k$
- Standard normal: $e^{t^2/2}$ gives $\mathbb{E}[Z^4] = 3$
- Cumulants: $K(t) = \log M(t)$ adds over independent sums

> [!QUESTION] Where does the normal's kurtosis of 3 come from?
> From the $t^4$ coefficient of $e^{t^2/2}$: $\tfrac18 = \mathbb{E}[Z^4]/4!$, so $\mathbb{E}[Z^4] = 3$.

Note:
Differentiating repeatedly is one route; expanding the series is often faster. The kth moment is k factorial times the coefficient of t to the k. For the exponential that gives every moment at once. For the normal, the fourth moment is 3, which is why 3 is the kurtosis benchmark. Taking the log gives the cumulant generating function: its derivatives give mean and variance, and every cumulant adds over independent sums. For the normal, every cumulant past the second is zero, a first hint at the central limit theorem.

# Bounding a tail without the distribution

What a mean, or a mean and a variance, still guarantee.

Note:
Often you know a mean, or a mean and a variance, and nothing about shape. This section shows what you can still promise about a tail, and how much more you gain with more information.

## Markov and Chebyshev

### Markov's inequality {#markov book=s-bounding-a-tail-without-knowing-the-distribution video=markov}

For $Y \ge 0$ and $a > 0$:

$$P(Y \ge a) \le \frac{\mathbb{E}[Y]}{a}$$

- Proof: $Y \ge a \cdot \mathbf{1}\{Y \ge a\}$ at every outcome
- Take expectations, divide by $a$

> [!QUESTION] How is this used at work?
> Mean ticket time is 2 hours, so at most a quarter of tickets take 8 hours or more, whatever the shape.

Note:
Markov needs only non-negativity and a mean. The proof is one line: the indicator is zero, making the claim trivial, or one, in which case it restates Y at least a. Taking expectations gives a times the probability on the right. The ticket example is the kind of guarantee you can give a manager with no data on shape. It is crude, and we will see how crude, but it is never wrong.

### Chebyshev's inequality {#chebyshev book=s-bounding-a-tail-without-knowing-the-distribution video=chebyshev}

Apply Markov to $(X - \mu)^2$ with threshold $k^2\sigma^2$:

$$P(|X - \mu| \ge k\sigma) \le \frac{1}{k^2}$$

- At most $1/4$ of any distribution lies 2 or more SDs from its mean
- Needs a finite variance

> [!TIP]
> The event $(X-\mu)^2 \ge k^2\sigma^2$ is exactly $|X - \mu| \ge k\sigma$.

Note:
Chebyshev is Markov applied to the squared distance from the mean. The expectation of that squared distance is sigma squared, so the bound is sigma squared over k squared sigma squared, which is one over k squared. However oddly shaped the distribution, at most a quarter of its mass lies two standard deviations or more from the mean. The next slide puts that guarantee next to what a normal distribution actually does.

### How loose is Chebyshev? {#chebyshev-vs-normal book=s-bounding-a-tail-without-knowing-the-distribution}

```mermaid
xychart-beta
  title "P(|X − μ| ≥ kσ): Chebyshev bound vs normal"
  x-axis "k" [1.5, 2, 2.5, 3, 3.5, 4]
  y-axis "Probability" 0 --> 0.5
  line [0.444, 0.25, 0.16, 0.111, 0.082, 0.062]
  line [0.134, 0.046, 0.012, 0.003, 0.0005, 0.0001]
```

> [!QUESTION] Can any bound from a mean and variance do better?
> No. A three-point law at $0, \pm k$ hits $1/k^2$ exactly. Doing better needs more information.

Note:
The upper line is Chebyshev's guarantee and the lower line is the true two-sided normal tail. At two standard deviations, the normal puts 0.0455 outside, while Chebyshev only promises 0.25. That looks wasteful, but Chebyshev cannot be improved in general: a law placing mass one over two k squared at plus and minus k, and the rest at zero, attains the bound exactly. To do better you must use more of the distribution, which is the next slide.

### Chernoff: use the whole MGF {#chernoff book=d-sharper-tails-from-chebyshev-to-chernoff}

$$P(X \ge a) \le \inf_{s > 0} e^{-sa} M(s)$$

Fair coin, 100 tosses, $P(\text{at least } 70 \text{ heads})$:

| Method | Uses | Value |
|---|---|---|
| Markov | mean | 0.714 |
| Chebyshev | variance | 0.0625 |
| Chernoff | full MGF | 0.000267 |
| Exact | distribution | 0.0000393 |

Note:
Apply Markov to e to the s X and optimise over s. For sums of independent variables the moment generating function factorises, which is where Chernoff shines. The table shows the ladder: Markov is nearly useless, Chebyshev gains about a factor of 11, and Chernoff gains a further factor of over 200, landing within a factor of about 7 of the truth. Each rung uses more information. The one-sided Cantelli bound would give about 0.059 here.

## Jensen's inequality

### Jensen's inequality {#jensen book=s-bounding-a-tail-without-knowing-the-distribution video=jensen}

For convex $g$ and finite $\mathbb{E}[X]$:

$$\mathbb{E}[g(X)] \ge g(\mathbb{E}[X])$$

- Proof: $g(x) \ge g(\mu) + g'(\mu)(x - \mu)$; the linear term averages to 0
- $X = \pm 1.5$, $g(x) = x^2$: $\mathbb{E}[g(X)] = 2.25 > 0 = g(0)$

> [!QUESTION] My forecast error averages zero. Is my average cost zero too?
> No. With a convex cost, average cost is at least $g(0)$ and usually more. Variability is expensive.

Note:
A convex function lies above each of its tangent lines. Take the tangent at the mean and average both sides: the linear term vanishes because the deviations average to zero. With the two-point law at plus and minus 1.5, the average squared value is 2.25 while the square of the average is zero. For concave g the inequality reverses. The forecasting question is the practical reading: unbiased errors still cost money when costs are convex.

### Jensen at work {#jensen-at-work book=d-jensen-at-work}

- $g(x) = x^2$: $\mathbb{E}[X^2] \ge (\mathbb{E}[X])^2$, so variance $\ge 0$
- $g(x) = 1/x$: average trip speed $1/\mathbb{E}[1/V] \le \mathbb{E}[V]$
- $\log$ concave: geometric mean $\le$ arithmetic mean
- Kullback-Leibler divergence $\ge 0$ (Gibbs' inequality)

> [!WARNING]
> Convex on part of the range is not enough. $X = -2$ or $1$ with probabilities $1/3$, $2/3$, so $\mathbb{E}[X] = 0$, and $g(x) = x^3$ gives $\mathbb{E}[X^3] = -2 < 0 = g(\mathbb{E}[X])$.

Note:
Many familiar inequalities are Jensen in disguise. Variance is non-negative. If you drive each kilometre at a random speed, your overall speed is the harmonic mean, which never beats the arithmetic mean. The arithmetic-geometric mean inequality is Jensen for the logarithm. Gibbs' inequality, which we need for likelihood later, is the same move. The warning shows the condition bites: x cubed is convex only for positive x, and X spends time where it is concave.

# When the mean does not exist

A symmetric, harmless-looking density with no mean.

Note:
Every tool so far assumed a finite mean. Here is a distribution that breaks that assumption, and what it does to data.

### The Cauchy distribution {#cauchy book=s-when-the-mean-does-not-exist video=cauchy}

$f(x) = 1/(\pi(1 + x^2))$, symmetric about 0.

```mermaid
xychart-beta
  title "Cauchy vs standard normal density"
  x-axis "x" [-4, -3, -2, -1, 0, 1, 2, 3, 4]
  y-axis "f(x)" 0 --> 0.42
  line [0.019, 0.032, 0.064, 0.159, 0.318, 0.159, 0.064, 0.032, 0.019]
  line [0.0001, 0.004, 0.054, 0.242, 0.399, 0.242, 0.054, 0.004, 0.0001]
```

> [!QUESTION] It is symmetric, so isn't the mean 0?
> No. $|x| f(x) \approx 1/(\pi|x|)$ for large $|x|$, and that integral diverges.

Note:
The Cauchy curve is lower in the middle and fatter in the tails than the normal. Those tails decay only like one over x squared, so x times the density decays like one over x, and its integral diverges on each side. The condition E of absolute X finite fails outright. Symmetry would only give zero if we were allowed to cancel two infinities, and that is exactly what the condition forbids. Markov, Chebyshev, and Jensen are all silent here.

### The sample mean never settles {#running-mean book=d-heavy-tails-when-the-mean-is-fragile-or-missing}

Running mean after $n$ draws, one simulation (seed 3).

```mermaid
xychart-beta
  title "Running mean: normal vs Cauchy"
  x-axis "n" ["100", "1,000", "10,000", "100,000"]
  y-axis "Running mean" -6 --> 1
  line [-0.062, 0.039, 0.0, 0.001]
  line [-1.84, -5.11, -1.07, -2.27]
```

> [!KEY]
> The mean of $n$ standard Cauchy draws is again standard Cauchy.

Note:
The flat line near zero is the normal running mean, closing in on zero. The jagged line is the Cauchy: minus 1.84, minus 5.11, minus 1.07, minus 2.27. It never settles, because one enormous draw can move it by any amount, and such draws keep arriving. The postgraduate tier proves that averaging n Cauchy draws gives the same Cauchy distribution as one draw. More data does not recover a mean the model never had.

### Assumptions and when they fail {#assumptions book=s-assumptions-and-when-they-fail video=assumptions}

The following table pairs each tool with its condition.

| Tool | Needs | Fails for |
|---|---|---|
| A mean | $\mathbb{E}\lvert X \rvert < \infty$ | Cauchy |
| Chebyshev | finite variance | infinite variance |
| MGF | finite near $t = 0$ | some laws with all moments |
| $M_{X+Y} = M_X M_Y$ | independence | dependent $X, Y$ |
| Jensen | convex where $X$ lives | $x^3$ on $\{-2, 1\}$ |

Note:
Five places the conditions bite. The Cauchy fails the first. Without a finite variance, Chebyshev's bound refers to a quantity that is not finite. Some distributions have every moment finite and still no moment generating function, because the tail decays too slowly for e to the t X to have a finite mean at any t other than zero. The product rule needs independence, and Jensen needs convexity on the range X actually visits.

# Worked example

Checking a Poisson model with two moments.

Note:
We close the content with a small data check that uses the fact that a Poisson's mean and variance are equal, then a longer example that uses every tool on one problem.

### Errors per hour: is Poisson plausible? {#poisson-check book=s-a-worked-example video=worked-example}

Ten hours of error counts: 2, 4, 1, 3, 5, 2, 3, 4, 2, 3.

- Poisson: $\mathbb{E}[X] = \operatorname{Var}(X) = \lambda$
- Sample mean $\bar X = 2.9$
- Sample variance $S^2 \approx 1.43$

```python
import numpy as np
data = np.array([2, 4, 1, 3, 5, 2, 3, 4, 2, 3])
print(data.mean(), data.var(ddof=1))   # 2.9, 1.4333
```

Note:
A Poisson model ties the mean and variance to the same parameter, so comparing the sample mean and sample variance is a quick plausibility check. The sample mean is 2.9 and the sample variance, dividing by n minus 1, is about 1.43. Both are estimates of lambda if the model holds. The next slide asks how to read a gap of this size.

### Reading the gap {#reading-the-gap book=s-a-worked-example}

- Same neighbourhood, not equal
- Ten observations produce gaps by chance alone
- This gap is not, on its own, evidence against Poisson
- Variance well above the mean would signal **overdispersion**

> [!QUESTION] How large a gap is too large?
> Later chapters give formal tests. Here, treat a variance well above the mean as a warning sign.

Note:
Under a true Poisson both numbers estimate the same lambda, so some gap from ten observations is expected. A gap this size is not evidence against the model by itself. A variance far above the mean would point to overdispersion, often caused by hours that differ systematically, such as busy and quiet periods. That is a pattern a single Poisson cannot capture. Formal tests come later in the course; for now, this is a sanity check.

### Every tool at once: the sticker album {#sticker-album book=d-an-extended-example-completing-a-sticker-album}

50 stickers, one random sticker per packet. $T$ = packets to finish.

- $T = G_1 + \cdots + G_{50}$, each $G_i$ geometric
- $\mathbb{E}[T] = 50 H_{50} \approx 225$; $\operatorname{SD}(T) \approx 62$

| $P(T \ge 450)$ | Value |
|---|---|
| Markov | 0.5 |
| Chebyshev | 0.076 |
| Cantelli | 0.070 |
| Exact | 0.0057 |

Note:
Split the wait into stages: once you hold i minus 1 stickers, each packet brings a new one with probability 51 minus i over 50. Linearity gives the mean, 50 times the 50th harmonic number, about 225 packets. The last sticker alone costs 50 packets on average. Independent stages let variances add, giving a standard deviation of about 62. The bounds on waiting twice the mean are valid but loose; the exact answer, by inclusion-exclusion, is ten times smaller.

# Summary

What to keep, and which tool to reach for.

Note:
We collect the key ideas, the formulas, a decision guide for the tail bounds, and where the course goes next.

### Key ideas {#key-ideas}

- Continuous expectation is an integral, valid when $\mathbb{E}|X| < \infty$
- LOTUS averages $g(X)$ without the distribution of $g(X)$
- The MGF gives every moment and turns independent sums into products
- Markov, Chebyshev, and Jensen work with almost no information
- More information gives sharper bounds: Chernoff
- A heavy enough tail leaves no mean to estimate

Note:
Six ideas. The thread through all of them is information: the less you know about the distribution, the weaker the conclusion you can draw, and the bounds make that trade precise. The last idea is the one people forget in practice. Before averaging data from a heavy-tailed process, ask whether the model has a mean at all.

### Formulas to remember {#formulas}

$$\mathbb{E}[g(X)] = \int g(x) f(x)\,dx, \qquad M_X^{(k)}(0) = \mathbb{E}[X^k]$$

$$P(Y \ge a) \le \frac{\mathbb{E}[Y]}{a}, \qquad P(|X - \mu| \ge k\sigma) \le \frac{1}{k^2}$$

- Jensen: $\mathbb{E}[g(X)] \ge g(\mathbb{E}[X])$ for convex $g$
- Sums: $M_{X+Y} = M_X M_Y$ for independent $X, Y$

Note:
Six formulas on one slide. The first line is about computing: averaging a function, and reading moments off the generating function. The second line is about bounding: Markov from a mean, Chebyshev from a variance. The bullets carry Jensen and the product rule. Each formula has a condition attached, and the assumptions table earlier is the place to check them.

### Which bound when? {#which-bound}

```mermaid
flowchart TD
  A["What do you know?"] --> B["Only the mean, Y ≥ 0"]
  A --> C["Mean and variance"]
  A --> D["The full MGF"]
  B --> E["Markov"]
  C --> F["Chebyshev, or Cantelli for one tail"]
  D --> G["Chernoff"]
```

Note:
Match the bound to the information you have. A non-negative quantity with a known mean gets Markov. A known mean and variance get Chebyshev, or Cantelli if you care about one tail only. If you know the moment generating function, typically because the quantity is a sum of independent pieces, Chernoff is far sharper. Jensen sits apart: it compares the average of a convex cost with the cost of the average.

### What comes next {#whats-next book=s-stepping-up video=where-next}

- A handful of distributions account for most of what you meet
- Moments and MGFs are how you tell them apart
- Next chapter: *The standard families*
- Postgraduate tier: one Lebesgue integral for every case

Note:
The next chapter meets the standard families, and the moment generating functions we derived today are how we identify and compare them. The postgraduate tier replaces our two definitions, sum and integral, with one Lebesgue integral, adds theorems for swapping limits and expectations, and swaps the moment generating function for the characteristic function, which always exists. Take questions.
