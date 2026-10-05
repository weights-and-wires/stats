---
title: Confidence intervals, derived
subtitle: One recipe, the pivot, behind every interval
notes: |
  The school version of this chapter handed out formulas. Today we derive every one of them from a single idea, the pivotal quantity, and then push that idea until it breaks. By the end you'll be able to build an interval for a parameter no textbook table covers, and say exactly when to distrust one.
---

# Introduction

How do you report a guess together with how wrong it might be?

Note:
We open with the gap the formulas left, list what you bring from earlier chapters, and lay out the road.

### Four formulas, no reasons {#four-formulas book=s-what-you-already-know}

- Your dashboard prints "conversion 4.1% ± 0.6%". Where does the ± come from?
- The school tier asserted $\bar x \pm z_{\alpha/2}\sigma/\sqrt n$ without derivation
- It gave a separate formula for $t$, for proportions, for sample size
- Today: one method that produces all of them
- And the conditions under which each one fails

> [!QUESTION] Why bother deriving what software computes?
> Because software won't tell you when its assumptions fail. The derivation shows you where to look.

Note:
Most of you have seen a plus-or-minus on a report and trusted it. Today we earn that trust. The payoff is practical: once you see the single method, you can build an interval for a parameter no formula sheet covers, and you can spot the cases where the printed margin is a lie.

### What you already know {#already-know book=s-what-you-already-know}

- Normal sample: $\bar X \sim N(\mu, \sigma^2/n)$
- Standardising a normal gives a standard normal
- Replacing $\sigma$ by $S$ gives a $t_{n-1}$ variable instead
- Normal sample: $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$
- Bias and variance describe repeated samples, not one estimate

Note:
These five facts are the raw materials. Each of the three distributions here, normal, t, and chi-square, becomes the engine of one family of intervals. The last bullet is a reminder that frequentist properties are about repetition, which matters a great deal when we interpret coverage.

### Roadmap {#roadmap}

The session climbs from one recipe to its limits.

```mermaid
flowchart LR
  A["Pivots: the recipe"] --> B["The mean: z, t, one-sided"]
  B --> C["Proportion and variance"]
  C --> D["Tests and assumptions"]
  D --> E["Summary"]
```

Note:
We start with the recipe itself, then apply it to the mean, where it reproduces the school formulas. Proportions and variances show the recipe under strain: one interval is only approximate, the other is lopsided. We end with the link to hypothesis tests and a hard look at the assumptions.

# Pivotal quantities

A general recipe for building intervals.

Note:
This section is the heart of the session. Everything later is this recipe applied to a different pivot.

## The recipe

### A pivot: a distribution free of the parameter {#pivot book=s-pivotal-quantities-the-general-recipe video=pivot}

A **pivotal quantity** $Q(X_1,\dots,X_n,\theta)$ depends on the data and $\theta$, but its distribution does not depend on $\theta$.

$$Q = \frac{\bar X - \mu}{\sigma/\sqrt n} \sim N(0,1) \quad \text{whatever } \mu$$

- $\bar X - \mu$ alone has spread $\sigma/\sqrt n$, which moves with $\sigma$
- Dividing by $\sigma/\sqrt n$ removes it

> [!QUESTION] Isn't $\bar X$ itself a pivot?
> No: its distribution is centred at $\mu$, so it depends on the parameter. A pivot must not.

Note:
The key words are "free of the parameter". If the distribution of Q contains no unknowns, you can read probabilities off a table even though theta is unknown. Stress that a pivot involves theta, so it isn't a statistic; it's the bridge between data and parameter.

### Three steps that never change {#recipe book=s-pivotal-quantities-the-general-recipe video=recipe}

Every interval in this chapter comes from these steps.

```mermaid
flowchart LR
  A["Step 1: find a, b with P(a ≤ Q ≤ b) = 1 − α"] --> B["Step 2: rearrange a ≤ Q ≤ b to isolate θ"]
  B --> C["Step 3: read off random endpoints L, U"]
```

> [!KEY]
> $P(L \le \theta \le U) = 1-\alpha$ for every value of $\theta$.

Note:
Step one uses only the known distribution of the pivot. Step two is algebra. Step three hands you an interval whose endpoints are random because they're built from data. The final guarantee holds for every theta, which is why it's useful when theta is unknown.

### The z interval falls out {#z-falls-out book=s-pivotal-quantities-the-general-recipe}

Take $a = -z_{\alpha/2}$, $b = z_{\alpha/2}$:

$$-z_{\alpha/2} \le \frac{\bar X - \mu}{\sigma/\sqrt n} \le z_{\alpha/2}$$

Multiply through by $\sigma/\sqrt n$ and rearrange for $\mu$:

$$\bar X - z_{\alpha/2}\frac{\sigma}{\sqrt n} \le \mu \le \bar X + z_{\alpha/2}\frac{\sigma}{\sqrt n}$$

Nothing was special-cased: the school formula is the recipe applied to one pivot.

Note:
Walk through the algebra slowly; it's the only derivation you'll need to do by hand, because every other interval follows the same moves. Point out that multiplying by a negative to isolate mu flips the inequalities, which is why the minus sign ends up on the left.

## What the guarantee means

### Coverage belongs to the procedure {#coverage book=s-pivotal-quantities-the-general-recipe video=coverage}

Before data: $L, U$ are random, and $P(L \le \theta \le U) = 1-\alpha$. After data: no probability is left.

```demo
{ "id": "confidence-coverage", "caption": "Draw many samples, build an interval from each one, and count how often the procedure covers the true mean." }
```

Note:
Coverage is the frequency with which the procedure catches theta across repeated samples. The probability statement lives before the data arrive. Once you plug in numbers, the realised interval contains theta or it doesn't. Run the demo and count: roughly one interval in twenty misses at 95%.

# Intervals for a mean

Known variance, unknown variance, and one-sided bounds.

Note:
Next we apply the recipe to the mean. With sigma known we already have the answer, so the interesting case is sigma unknown.

## Unknown variance

### σ unknown: an exact t pivot {#t-pivot book=s-the-mean-known-and-unknown-variance video=t-pivot}

For a normal sample,

$$T = \frac{\bar X - \mu}{S/\sqrt n} \sim t_{n-1}$$

- Numerator: standard normal
- Denominator: $\sqrt{\chi^2_{n-1}/(n-1)}$, independent of the numerator
- That ratio is the definition of $t_{n-1}$
- Inverting gives $\bar X \pm t_{n-1,\alpha/2}\,S/\sqrt n$

Note:
Substituting S for sigma changes the pivot's distribution from normal to t. The bullets give the reason: a standard normal divided by the root of an independent chi-square over its degrees of freedom is exactly what a t variable is. The heavier tails widen the interval to pay for estimating sigma.

### Exact, not a large-sample approximation {#t-exact book=s-the-mean-known-and-unknown-variance}

- The $t$ result holds for a normal population at **any** $n$
- The CLT-based interval of Chapter 12 holds only as $n$ grows
- At $n = 10$: $t_{9,0.025} = 2.262$ against $z_{0.025} = 1.96$

> [!QUESTION] If my data aren't normal, is the t interval useless?
> No. For large $n$ the CLT rescues it. For small, skewed samples, coverage drops; we measure how much later.

Note:
Two different justifications are easy to blur. The t interval is exact under normality, at every sample size. The CLT gives approximate validity for any finite-variance population, but only for large n. Keep these separate; the assumptions section shows what happens when neither holds.

## One-sided bounds

### A one-sided bound {#one-sided book=s-the-mean-known-and-unknown-variance video=one-sided}

Question: how **large** could $\mu$ plausibly be?

- Two-sided: $\alpha/2$ in each tail, cut-off $z_{0.025} = 1.96$
- One-sided: all of $\alpha$ in the upper tail, cut-off $z_{0.05} \approx 1.645$

$$\mu \le \bar X + z_\alpha\frac{\sigma}{\sqrt n} \quad \text{with confidence } 1-\alpha$$

> [!QUESTION] When would I use a one-sided bound at work?
> Service-level promises: "average delivery time is at most X". Only one direction matters.

Note:
A one-sided bound spends all of alpha on one side, so its cut-off is smaller and the bound sits closer to the estimate. Choose one-sided or two-sided before seeing the data; picking the side after looking at the results quietly doubles your error rate.

## Worked example

### Ten trial runs on a trial route {#worked-example book=s-a-worked-example video=worked-example}

Times, in minutes: 41, 38, 44, 35, 39, 42, 37, 40, 36, 43.

```python
import numpy as np
from scipy import stats

data = np.array([41, 38, 44, 35, 39, 42, 37, 40, 36, 43])
se = data.std(ddof=1) / np.sqrt(data.size)
t_crit = stats.t.ppf(0.975, df=data.size - 1)
lower, upper = data.mean() - t_crit * se, data.mean() + t_crit * se
```

Note:
This is the tier's worked example. The code uses ddof equals one so the standard deviation divides by n minus one, matching S. The t quantile at 0.975 with nine degrees of freedom gives the two-sided 95% cut-off. Next slide: the numbers.

### The numbers {#worked-numbers book=s-a-worked-example}

- $\bar x = 39.5$, $s \approx 3.03$, standard error $\approx 0.96$
- $t_{9,0.025} = 2.262$
- Interval: $39.5 \pm 2.262 \times 0.96 \approx 39.5 \pm 2.17$
- From about **37.3 to 41.7** minutes

> [!QUESTION] Why so wide from ten runs?
> The $t$ tails at 9 degrees of freedom are covering the extra uncertainty in estimating $\sigma$ from ten values.

Note:
A spread of more than four minutes on an average of 39.5 is wide, and the width has a specific, quantifiable cause. With z the margin would be about 1.88; t widens it to 2.17. That extra width is the honest price of not knowing sigma.

# Proportions and variances

The recipe under strain: an approximate pivot, then a skewed one.

Note:
Two cases stretch the recipe. For a proportion there's no exact pivot, so we approximate, and the approximation fails in a measurable way. For a variance the pivot is exact but skewed, so the interval is lopsided.

## The proportion

### The Wald interval: approximate twice over {#wald book=s-a-proportion-and-where-it-breaks video=wald}

For large $n$, the CLT gives $\hat p \approx N(p, p(1-p)/n)$. Replace $p(1-p)$ by $\hat p(1-\hat p)$ (Slutsky):

$$\hat p \pm z_{\alpha/2}\sqrt{\frac{\hat p(1-\hat p)}{n}}$$

- Approximation 1: normal in place of binomial
- Approximation 2: $\hat p$ in place of $p$ in the standard error
- Both degrade for small $n$ or $p$ near 0 or 1

Note:
This is the school formula, and you can see it rests on two approximations stacked on top of each other. Neither is exact at any finite n. The next slide measures how badly they fail when n is small or p is extreme.

### Where the Wald interval breaks {#wald-coverage book=d-computing-coverage-exactly video=wald-coverage}

Exact coverage at $n = 20$ (nominal 0.95).

```mermaid
xychart-beta
  title "Coverage at n = 20: Wald, lower line; Wilson, upper line"
  x-axis "true p" ["0.05", "0.10", "0.15", "0.20", "0.25", "0.30", "0.35", "0.40", "0.45", "0.50"]
  y-axis "coverage" 0.6 --> 1
  line [0.639, 0.876, 0.819, 0.921, 0.895, 0.947, 0.936, 0.928, 0.923, 0.959]
  line [0.925, 0.957, 0.978, 0.956, 0.935, 0.975, 0.968, 0.963, 0.960, 0.959]
```

Note:
Coverage here is computed exactly by summing binomial probabilities over the counts whose interval contains p, so there's no simulation noise. The Wald line falls to 64% at p equal to 0.05 and is jagged everywhere because counts are whole numbers. The Wilson line stays near 95% almost everywhere.

### Wilson: invert the pivot directly {#wilson book=s-a-proportion-and-where-it-breaks video=wilson}

Keep $p$ in the standard error and solve $Z^2 \le z_{\alpha/2}^2$ for $p$, a quadratic:

$$\tilde p = \frac{\hat p + \dfrac{z_{\alpha/2}^2}{2n}}{1 + \dfrac{z_{\alpha/2}^2}{n}} \;\pm\; \frac{z_{\alpha/2}}{1 + \dfrac{z_{\alpha/2}^2}{n}}\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z_{\alpha/2}^2}{4n^2}}$$

- Centre pulled from $\hat p$ towards 0.5
- Coverage near nominal where Wald fails

Note:
The fix follows the recipe more faithfully: don't plug in an estimate before inverting; invert the exact standardised quantity and solve. Because p appears in both numerator and denominator, the inequality is quadratic, and its two roots are the endpoints. Don't memorise the formula; remember the move.

### Wald and Wilson side by side {#wald-vs-wilson book=d-deriving-the-wilson-interval-and-two-relatives}

Three successes in 20 trials, $\hat p = 0.15$, 95%:

| Method | Interval |
|---|---|
| Wald | $(-0.006,\ 0.306)$ |
| Wilson | $(0.052,\ 0.360)$ |

> [!QUESTION] How small is "too small" for Wald?
> The tier's rule of thumb: need $n\hat p$ and $n(1-\hat p)$ comfortably above about 10. Here $n\hat p = 3$.

Note:
The Wald interval reaches below zero, which no proportion can do. Wilson stays inside zero to one and shifts upward, because with p hat of 0.15 the binomial is skewed and a symmetric interval is the wrong shape. In practice, default to Wilson; it costs nothing.

## The variance

### A skewed pivot {#variance book=s-the-variance-an-asymmetric-interval video=variance}

$(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$: skewed, positive only. With 9 degrees of freedom the 2.5% cut-offs are 2.70 and 19.02.

```mermaid
xychart-beta
  title "Chi-square density, 9 degrees of freedom"
  x-axis "value" ["0", "2", "4", "6", "8", "10", "12", "14", "16", "18", "20", "22", "24"]
  y-axis "density" 0 --> 0.11
  line [0, 0.016, 0.066, 0.100, 0.101, 0.081, 0.056, 0.036, 0.021, 0.012, 0.006, 0.003, 0.002]
```

Note:
Look at the shape: a long right tail. The two cut-offs that hold 95% between them are 2.70 and 19.02, nowhere near mirror images around the peak. That lopsidedness carries straight into the interval on the next slide.

### An asymmetric interval {#variance-interval book=s-the-variance-an-asymmetric-interval video=variance}

Writing $\chi^2_{n-1,\alpha}$ for the upper-tail critical value and inverting for $\sigma^2$:

$$\left(\frac{(n-1)S^2}{\chi^2_{n-1,\alpha/2}},\ \frac{(n-1)S^2}{\chi^2_{n-1,1-\alpha/2}}\right)$$

- Courier data: $s^2 \approx 9.17$, so $9s^2 \approx 82.5$
- Interval: $82.5/19.02$ to $82.5/2.70$, about **4.34 to 30.6**

> [!QUESTION] The ends aren't equally far from 9.17. Is that an error?
> No. It is the exact shape, inherited from the skewed chi-square.

Note:
Inverting flips the cut-offs: the big upper quantile produces the lower end. The interval stretches far to the right of s squared because small samples can badly underestimate a variance. Stress that asymmetry here is correct, not an approximation artefact.

# Tests and assumptions

Two views of one inequality, and the conditions behind it.

Note:
We finish the content with the link to hypothesis testing, which the postgraduate tier makes exact, and with a candid list of the assumptions and what breaks without them.

## Intervals and tests

### An interval is every value a test would keep {#duality book=s-confidence-sets-and-tests-are-the-same-statement-inverted video=duality}

The $t$ statistic $|\bar x - \mu_0|/(s/\sqrt n)$ for the courier data. The test rejects above 2.262.

```mermaid
xychart-beta
  title "Test statistic against μ₀; flat line is the 2.262 cut-off"
  x-axis "μ₀, minutes" ["35.5", "36.5", "37.5", "38.5", "39.5", "40.5", "41.5", "42.5", "43.5"]
  y-axis "statistic" 0 --> 4.5
  line [4.18, 3.13, 2.09, 1.04, 0, 1.04, 2.09, 3.13, 4.18]
  line [2.262, 2.262, 2.262, 2.262, 2.262, 2.262, 2.262, 2.262, 2.262]
```

Note:
Sweep mu nought along the axis. Where the V sits below the flat line, the test keeps mu nought; above, it rejects. The kept values run from about 37.3 to 41.7, which is exactly the 95% interval from the worked example. Building the interval and running every test are the same inequality, solved two ways.

### Reading the duality {#duality-reading book=s-confidence-sets-and-tests-are-the-same-statement-inverted}

- Testing $H_0: \theta = \theta_0$ at level $\alpha$, two-sided, same pivot
- Reject exactly when $\theta_0$ lies outside the $(1-\alpha)$ interval
- At $\mu_0 = 42$: statistic 2.61, rejected
- At $\mu_0 = 40$: statistic 0.52, kept

> [!QUESTION] So should I report intervals instead of p-values?
> An interval reports every value you'd fail to reject, plus the scale of the effect. It carries more information.

Note:
The informal version is worth carrying forward: an interval is a compact report of every null value today's data can't rule out. A p-value tells you about one null value. That's why an interval is the better default in a report.

## Assumptions

### Normality and independence {#assumptions book=s-assumptions-and-when-they-fail video=assumptions}

- **Normal population.** $t$ and $\chi^2$ pivots are exact only then
- CLT rescues the mean interval for large $n$
- It does **not** rescue the variance interval: $S^2$'s spread depends on kurtosis
- **Independence.** Clustering inflates $\operatorname{Var}(\bar X)$ above $\sigma^2/n$
- An interval that ignores it is too narrow and undercovers

Note:
The asymmetry between mean and variance surprises people. The CLT protects x bar's interval because averages become normal whatever the population. The variance interval's width assumes normal-shaped tails, and heavy tails break that at every sample size. Independence is the silent killer in practice: repeated measurements on the same customers or drivers.

### Sample size and random sampling {#assumptions-two book=s-assumptions-and-when-they-fail}

- **Large enough for Wald.** Need $n\hat p$ and $n(1-\hat p)$ above about 10; otherwise use Wilson
- **Random sampling.** No interval width corrects a biased scheme

> [!WARNING]
> Coverage is a promise about genuine random samples. A biased sample was never one of those.

Note:
The last two assumptions are easier to check. For proportions, look at the counts of successes and failures. For sampling, ask how the data were collected. If a sample is biased, the interval is centred in the wrong place and its width is irrelevant.

### Breaking the assumptions on purpose {#breaking book=d-breaking-the-assumptions-on-purpose}

Simulated coverage of nominal 95% intervals.

```mermaid
xychart-beta
  title "Coverage when an assumption fails"
  x-axis ["t, skewed, n=10", "t, skewed, n=40", "χ² for σ², skewed, n=100", "t, clustered"]
  y-axis "coverage, %" 50 --> 100
  bar [90.1, 93.2, 69.1, 85.5]
```

Note:
Each bar comes from a simulation with at least fifty thousand samples; the skewed population is exponential. Skewness hurts the t interval but fades with n. Kurtosis wrecks the chi-square interval for the variance, and more data doesn't help. Clustering with intra-cluster correlation 0.2 in groups of five drops coverage to about 86%.

# Summary

Note:
Four slides to close: the key ideas, the formulas, a decision guide, and where the next chapter goes.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- A pivot's distribution is free of the parameter; inverting it gives an interval
- Coverage is a property of the procedure, true before data arrive
- $t$ is exact for normal data at any $n$
- Wald undercovers near 0 and 1; Wilson repairs it
- Variance intervals are asymmetric, and fragile to heavy tails
- An interval is the set of values a test would keep

Note:
If you remember only the first line, you can rebuild everything else. Every interval today was the same three steps applied to a different pivot. The remaining lines are the places where you have to be careful.

### Formulas to remember {#formulas}

The pivot decides the interval.

| Target | Pivot | Interval |
|---|---|---|
| $\mu$, $\sigma$ known | $N(0,1)$ | $\bar X \pm z_{\alpha/2}\sigma/\sqrt n$ |
| $\mu$, $\sigma$ unknown | $t_{n-1}$ | $\bar X \pm t_{n-1,\alpha/2}S/\sqrt n$ |
| $p$, large $n$ | approx. $N(0,1)$ | Wald, or Wilson |
| $\sigma^2$ | $\chi^2_{n-1}$ | $(n-1)S^2/\chi^2_{n-1,\alpha/2}$ to $(n-1)S^2/\chi^2_{n-1,1-\alpha/2}$ |

Note:
This table is the whole chapter in four rows. Read across: target, the pivot's distribution, the interval that falls out. The proportion row is the only one without an exact pivot, which is why it gave us the most trouble.

### Which interval when {#which-interval}

A decision guide for the common cases.

```mermaid
flowchart TD
  A{"What is the target?"} -->|Mean| B{"σ known?"}
  B -->|Yes| Z["z interval"]
  B -->|No| T["t interval; check skew and independence"]
  A -->|Proportion| P{"n p̂ and n(1 − p̂) above 10?"}
  P -->|Yes| W["Wald or Wilson"]
  P -->|No| WI["Wilson"]
  A -->|Variance| C["χ² interval; check tails"]
```

Note:
Use this as a desk reference. Each leaf carries its own warning: independence for the mean, counts for the proportion, tails for the variance. When in doubt on a proportion, Wilson is never worse in practice.

### What's next {#whats-next book=s-stepping-up}

- The confidence statement holds $\theta$ fixed and makes the interval random
- That feels like the wrong way round to many readers
- The next chapter gives $\theta$ itself a distribution
- It answers directly: what is the probability $\theta$ lies here, given the data?

> [!QUESTION] Will the two approaches give different numbers?
> They answer different questions, so they can differ. The next chapter shows when and why.

Note:
The awkwardness you may have felt all session, that we can't attach a probability to the parameter, is the starting point of the Bayesian account in the next chapter. Hold on to the pivot recipe; it returns in the postgraduate tier as the inversion of a family of tests.
