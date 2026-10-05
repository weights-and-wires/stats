---
title: What statistics answers
subtitle: A sample as random variables, and what that lets you prove
notes: |
  Welcome. The school version of this chapter handed you a rule: draw at random and your error becomes predictable, with a standard error of sigma over root n. Today we earn that rule. One change of viewpoint, treating the sample as random variables, gives the formula, its conditions, and the ways it fails in real studies.
---

# Introduction

From a rule you apply to a result you can derive.

Note:
We open with the problem, recall the probability tools you need, and lay out the route.

### From rule to reason {#from-rule-to-reason book=s-the-sampling-model video=sample-as-variables}

- A university has 12,000 students; you will survey a few hundred about study hours
- The school rule: sample at random, report $\bar x \pm \sigma/\sqrt{n}$
- Unexplained: where the $\sqrt{n}$ comes from, what it assumes, and what breaks it

> [!KEY]
> Stop treating a sample as $n$ numbers you have. Treat it as $n$ random variables whose values you have seen.

Note:
Set the scene with the study-hours survey; we'll return to it with real numbers at the end. The school tier asserted the standard error formula. Stress that neither claim, the predictability or the root n, is obvious. The single move in the key box is what makes them provable: a list of numbers admits arithmetic, while random variables admit probability. Before using that, let's check the tools.

### What you already know {#what-you-already-know book=s-what-you-already-know}

Four facts carry every derivation in this session:

- Expectation is linear: $\mathbb{E}[aX + bY] = a\mathbb{E}[X] + b\mathbb{E}[Y]$, with no condition on dependence
- For independent $X, Y$: $\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y)$
- $\operatorname{Var}(aX) = a^2\operatorname{Var}(X)$
- A distribution is often summarised by its mean $\mu$ and variance $\sigma^2$, when they exist

Note:
Run through these quickly but stress the contrast between the first two. Linearity of expectation holds always. Additivity of variance needs independence, or more exactly zero covariances. That contrast will reappear as the difference between why the sample mean is unbiased and why its variance is sigma squared over n. Here is the route.

### Roadmap {#roadmap}

The session climbs from model to practice:

1. **The sampling model:** sample, statistic, estimator
2. **How the sample mean behaves:** its mean, its variance, and the MSE
3. **Sampling designs:** frames, stratification, clustering
4. **Assumptions and failures:** what each result needs
5. **A worked example**, then the **summary**

Note:
The first two sections are the theory, and they are short. The third and fourth are where working statisticians spend their time: choosing a design and checking assumptions. The worked example ties it together with a survey you could run next week.

# The sampling model

Population as a distribution, sample as random variables.

Note:
Three definitions: a random sample, a statistic, and an estimator. Everything later is a calculation on these objects.

### The population as a distribution {#population-as-distribution book=s-the-sampling-model video=sampling-model}

- Write the population as a distribution $F$, not as a list
- The quantities you want are functionals of $F$: mean $\mu = \mathbb{E}[X]$, variance $\sigma^2$, a proportion $p = P(X \in A)$, a median
- Call the one you want $\theta$

> [!QUESTION] Why a distribution, when my population is 12,000 named people?
> Picking one person at random gives a random value with a distribution. That distribution is the population, seen through one draw.

Note:
The move from a list to a distribution is what lets probability in. For a finite population, the distribution of one random draw puts weight one over N on each person's value, so the population mean is the mean of that distribution. Stress that a parameter is a feature of F: a number that F determines. With the population as F, we can say what a random sample is.

### A random sample is i.i.d. {#random-sample-iid book=s-the-sampling-model video=sampling-model}

A random sample of size $n$ from $F$ is $X_1,\dots,X_n$ with:

- **Identically distributed:** every $X_i$ has distribution $F$, so every observation comes from the same population
- **Independent:** no observation tells you anything about another

> [!QUESTION] Is a survey without replacement i.i.d.?
> Not exactly. The draws are slightly dependent. The fix is a correction factor we meet under assumptions.

Note:
Identically distributed is about the population: all draws come from the same F. Independent is about the draws: knowing one tells you nothing about the next. Both are assumptions, and the assumptions section shows what each failure costs. For a small sampling fraction, the dependence from not replacing is negligible. Next, the objects we compute from the sample.

### Statistics are random variables {#statistic-is-random book=s-the-sampling-model video=statistic-is-random}

```mermaid
flowchart LR
  F["Population F"] --> X["Sample X₁ … Xₙ"]
  X --> T["Statistic T(X₁ … Xₙ)"]
  T --> D["Sampling distribution of T"]
  D --> C["Claims about θ before seeing data"]
```

A statistic is any function of the sample that does not depend on unknown parameters. An estimator $\hat\theta$ is a statistic meant as a guess at $\theta$.

Note:
Because a statistic is a function of random variables, it is itself a random variable, with its own distribution: the sampling distribution. That distribution is the central object of the next several chapters. Stress the notation: theta hat as a random variable is what you reason about, and theta hat of your data, a number, is what you report. Next we compute two features of the most important estimator.

# How the sample mean behaves

Its expectation, its variance, and how they combine into one error measure.

Note:
We take the sample mean as our estimator of mu and compute its two moments. Watch which assumption each step uses.

## Two moments

### The sample mean is unbiased {#mean-unbiased book=s-the-two-moments-of-the-sample-mean video=mean-unbiased}

Take $\bar X = n^{-1}\sum_i X_i$ as an estimator of $\mu$. Linearity alone gives:

$$\mathbb{E}[\bar X] = \frac{1}{n}\sum_{i=1}^{n}\mathbb{E}[X_i] = \frac{1}{n}\cdot n\mu = \mu$$

An estimator with $\mathbb{E}[\hat\theta] = \theta$ is **unbiased**.

> [!QUESTION] Did that use independence, or normality?
> Neither. Only linearity of expectation and identical means.

Note:
Walk the line slowly: expectation passes inside the sum, each term is mu, the n cancels. Stress what the argument did not use. Correlated observations, skewed data, it doesn't matter: the sample mean is still unbiased for mu as long as every observation has mean mu. Independence enters at the next step.

### The variance of the sample mean {#variance-of-mean book=s-the-two-moments-of-the-sample-mean video=variance-of-mean}

$$\operatorname{Var}(\bar X) = \frac{1}{n^2}\operatorname{Var}\Big(\sum_{i=1}^{n} X_i\Big) = \frac{1}{n^2}\sum_{i=1}^{n}\operatorname{Var}(X_i) = \frac{\sigma^2}{n}$$

$$\operatorname{SE}(\bar X) = \frac{\sigma}{\sqrt{n}}$$

- The first step uses $\operatorname{Var}(aX) = a^2\operatorname{Var}(X)$
- The middle step uses independence: all covariances vanish

Note:
The one over n comes out squared. Then the variance of the sum splits into a sum of n variances, but only because the covariances are zero. That leaves n sigma squared over n squared. Stress the takeaway: the root n is not a convention, it is what you get when variances add and you divide by n squared. Here is what the result does and does not need.

### What the result needs {#what-sigma-over-root-n-needs book=s-the-two-moments-of-the-sample-mean}

| Result | Needs | Does not need |
|---|---|---|
| $\mathbb{E}[\bar X] = \mu$ | Each $\mathbb{E}[X_i] = \mu$ | Independence, normality |
| $\operatorname{Var}(\bar X) = \sigma^2/n$ | Finite $\sigma^2$, zero covariances | Normality |

> [!QUESTION] What if my observations are positively correlated?
> Covariance terms add, and the true variance exceeds $\sigma^2/n$. The formula then understates your uncertainty.

Note:
This table is the honest version of the school formula. Point out that normality appears in neither row; it will matter later for intervals, not here. The correlated case is the common one in practice: users within one team, repeated measures on one patient, days in a time series. We return to it with a formula under clustering. Next, a way to score estimators that captures both kinds of miss.

## Bias, variance, and MSE

### Two different failures {#two-failures book=s-bias-and-variance-are-different-failures video=bias-and-variance}

$$\operatorname{Bias}(\hat\theta) = \mathbb{E}[\hat\theta] - \theta$$

- **Bias:** where the estimator points on average, against the truth
- **Variance** $\operatorname{Var}(\hat\theta)$: how far it moves from sample to sample
- These match the school tier's bias and sampling error

Note:
These are the two ways an estimator misses. Bias is a property of the sampling scheme and the estimator together; variance is the sample-to-sample scatter. The school tier called the second one sampling error. The next slide combines them into a single number, the mean squared error, and shows they add.

### The MSE decomposition {#mse book=s-bias-and-variance-are-different-failures video=mse}

$$\operatorname{MSE}(\hat\theta) = \mathbb{E}[(\hat\theta - \theta)^2] = \operatorname{Var}(\hat\theta) + \operatorname{Bias}(\hat\theta)^2$$

- Add and subtract $\mathbb{E}[\hat\theta]$ inside the square
- The cross term has factor $\mathbb{E}\big[\hat\theta - \mathbb{E}[\hat\theta]\big] = 0$, so it vanishes
- As $n$ grows, $\sigma^2/n \to 0$, but the bias term does not move

> [!QUESTION] Would I ever accept a biased estimator?
> Yes, when its saving in variance exceeds its bias squared. MSE is the fair comparison.

Note:
Do the derivation on the board if you have one: split theta hat minus theta into theta hat minus its mean, plus its mean minus theta. Square, take expectations, and the cross term dies because the first piece has mean zero. Stress the third bullet: this identity is why the warning about bias is not a matter of taste. A biased scheme converges, rapidly and confidently, to the wrong answer. A simulation shows it.

### Watching bias survive {#bias-survives book=d-simulating-bias-against-sampling-error}

```mermaid
xychart-beta
  title "Root MSE: random frame against a frame missing the top 10%"
  x-axis "Sample size n" [100, 400, 1600]
  y-axis "Root MSE in hours" 0 --> 2
  line [0.8, 0.392, 0.188]
  line [1.937, 1.861, 1.855]
```

Upper line: the bad frame, whose bias stays near −1.85 hours at every $n$. Lower line: the random frame.

> [!WARNING]
> The bad frame's SE is smaller than the random frame's. Biased designs can look more precise.

Note:
The simulation draws from a skewed population of 12,000 values with mean about 15.9 hours. The lower line is a simple random sample, whose root MSE is its standard error and falls like one over root n. The upper line samples from a frame that misses the top tenth; its root MSE flattens at the bias of about 1.85. Stress the warning: cutting off a tail also cuts spread, so the biased design reports a tighter standard error. That is how a large convenience sample persuades people. Next, where bias comes from in practice.

# Sampling designs

Where bias starts, and how design buys precision.

Note:
Theory said a random sample needs a list to draw from and a method for drawing. This section is about both.

## Frames and designs

### The sampling frame {#sampling-frame book=s-where-sampling-designs-come-from video=designs}

- A **sampling frame** is an enumerable list of the population you can draw from
- The frame and the population rarely coincide
- A telephone frame misses people without telephones
- A frame of registered users misses people who left

> [!QUESTION] Can a formula correct for a bad frame?
> No formula in this chapter can. Coverage error enters as bias, bounded only by argument about the mechanism.

Note:
Most real bias starts here, before any data are collected. Ask the audience what their own frames miss: churned customers, people who never signed up, offline users. The fix is a better frame or an argument about who is missing and how they differ. Given a frame, several designs give valid probability samples.

### Four probability designs {#four-designs book=s-where-sampling-designs-come-from video=designs}

The following table compares the four designs:

| Design | How it draws | Why you would |
|---|---|---|
| Simple random | Every $n$-subset equally likely | The baseline |
| Stratified | Split into strata, sample within each | Cuts variance when strata differ |
| Cluster | Sample whole groups | Cuts cost; raises variance |
| Systematic | Every $k$th unit from a list | Cheap, unless the list has period $k$ |

Note:
Simple random sampling is the baseline: the formulas we derived hold exactly when sampling with replacement. Stratification and clustering pull in opposite directions, one buys precision with knowledge, the other buys cheapness with precision. Systematic sampling is fine unless the list repeats with the same period as your step: every seventh day from daily sales gives you the same weekday every time. Let's quantify the first two.

## Stratification

### Stratification buys precision {#stratification book=s-where-sampling-designs-come-from video=stratification}

With $H$ strata, weights $w_h$, within-stratum variances $\sigma_h^2$, and $n_h$ draws from stratum $h$:

$$\operatorname{Var}(\bar X_{\text{strat}}) = \sum_{h=1}^{H} \frac{w_h^2\,\sigma_h^2}{n_h}$$

- Only the variation *inside* strata appears
- When most variance lies *between* strata, this is far below $\sigma^2/n$

> [!QUESTION] When does stratifying not help?
> When the strata means barely differ. Then the within-stratum variance is close to $\sigma^2$.

Note:
The formula follows from independence across strata: each stratum mean has variance sigma h squared over n h, weighted by w h squared. Stress the intuition: you bought precision by knowing something about the population before you sampled. If year of study predicts study hours, stratifying on year removes the between-year variation from your error. The opposite design, clustering, adds error.

## Clustering

### Clustering and the design effect {#design-effect book=d-clustering-and-the-design-effect}

Sample $k$ groups of $m$ and measure everyone, with intraclass correlation $\rho$:

$$\operatorname{Var}(\bar X) = \frac{\sigma^2}{n}\big[1 + (m-1)\rho\big]$$

```mermaid
xychart-beta
  title "Design effect 1 + (m − 1)ρ when ρ = 0.1"
  x-axis "Group size m" [1, 5, 10, 20, 40]
  y-axis "Design effect" 0 --> 5
  bar [1, 1.4, 1.9, 2.9, 4.9]
```

Note:
Here is the correlated case from earlier, made exact. Members of one group share a correlation rho, and the variance inflates by one plus m minus one times rho, the design effect. Thirty schools of 20 students with rho of 0.1 give a design effect of 2.9. So 600 students are worth about 207 independent ones, and treating them as independent understates the standard error by a factor of about 1.7. A small rho does damage because m minus one multiplies it. Next, the assumptions in full.

# Assumptions and when they fail

Every result above carried conditions. Here is what breaks each one.

Note:
Five assumptions carried our results. For each, ask what failure looks like and what it costs.

### Identical and independent {#identical-and-independent book=s-assumptions-and-when-they-fail video=assumptions}

- **Identically distributed:** pooling two schools with different sport cultures estimates a mixture that describes neither
- **Independent, finite population:** sampling without replacement gives negative dependence; multiply the variance by $(N-n)/(N-1)$
- Below a 5% sampling fraction the correction is under 2.5% on the SE; drop it

> [!QUESTION] When must I keep the correction?
> When you sample a noticeable share, such as 1,000 from 10,000: the SE falls by about 5%.

Note:
The finite population correction comes from the fact that including one unit uses up a slot, making others slightly less likely. The factor is capital N minus n, over capital N minus one. Check the ends: at n equals one it is one, and at n equals N it is zero, because a census has no sampling error. For 1,000 out of 10,000 the variance factor is about 0.9, so the standard error is about 5% smaller. The opposite dependence is the dangerous one.

### Correlation and heavy tails {#correlation-and-tails book=s-assumptions-and-when-they-fail video=failures}

- **Positive correlation** (clusters, repeated measures, time order) inflates the true variance above $\sigma^2/n$
- Ignoring it reports an SE that is too small: the most common way studies overstate evidence
- **Finite variance:** for a Cauchy population, $\bar X$ has the same distribution as one observation, whatever $n$ is

> [!QUESTION] Does averaging always help?
> Only when the variance is finite. With Cauchy data, averaging buys nothing.

Note:
Positive correlation is the failure that inflates evidence, and it is everywhere in workplace data: sessions from one user, sales from one store, readings from one machine. The Cauchy case is the extreme example of heavy tails. Its variance does not exist, so the derivation's first assumption fails, and the sample mean never settles down. Two assumptions remain, and no formula catches them.

### Frame and measurement {#frame-and-measurement book=s-assumptions-and-when-they-fail}

- **The frame equals the population:** coverage error and non-response enter as bias
- **Measurement is accurate:** a mis-calibrated instrument shifts $\mathbb{E}[X_i]$ away from $\mu$
- Both are bounded by argument about the mechanism, not by a calculation

> [!KEY]
> The standard error measures sampling error only. Bias needs a separate argument.

Note:
Stress that these two are invisible to the data. A survey with 40% non-response produces a perfectly well-behaved standard error. A scale that reads half a kilo heavy produces precise, wrong weights. The key box is the habit to build: whenever you report a standard error, add a sentence on bias. Next we put the pieces to work.

# A worked example

A study-hours survey, planned from scratch.

Note:
We plan a real survey: choose a sample size, check the correction, then see what stratification buys.

### Choosing the sample size {#worked-size book=s-a-worked-example video=worked-size}

$N = 12{,}000$ students; a pilot suggests $\sigma \approx 6$ hours; you want $\operatorname{SE}(\bar X) \le 0.5$ hours.

$$\frac{6}{\sqrt{n}} \le 0.5 \;\Longrightarrow\; \sqrt{n} \ge 12 \;\Longrightarrow\; n \ge 144$$

- Sampling fraction: $144/12{,}000 = 1.2\%$
- Correction: $(N-n)/(N-1) = 0.988$, which shaves 0.6% off the SE; drop it

> [!QUESTION] Why trust a pilot's $\sigma$?
> You need some guess to plan. A pilot or an earlier survey is the usual source.

Note:
Solve the inequality for n: root n at least 12, so n at least 144. Then check whether sampling without replacement matters. With a 1.2% sampling fraction, the correction factor is 0.988 on the variance, about 0.6% on the standard error, so you drop it. If the pilot's sigma is off, your achieved standard error will be off by the same ratio, so planners often round sigma up. Next, what knowing the year of study is worth.

### Stratifying by year {#worked-strata book=s-a-worked-example video=worked-strata}

Four years of 3,000 students, so $w_h = 0.25$; within-year SD near 3.5 hours; $n_h = 36$ each.

$$\operatorname{Var}(\bar X_{\text{strat}}) = 4 \times \frac{0.25^2 \times 3.5^2}{36} = 4 \times \frac{0.0625 \times 12.25}{36} = 0.085$$

- SE $= \sqrt{0.085} = 0.29$ hours, against 0.5 for a simple random sample of 144

Note:
Final-year students study far more, so most of the variation is between years. Within a year the spread drops from 6 to about 3.5 hours. Plug into the stratified formula with 36 per year: 0.085, so a standard error of 0.29. Same 144 students, much tighter answer. The next slide puts the comparison in a picture.

### What the design was worth {#design-worth book=s-a-worked-example video=worked-strata}

```mermaid
xychart-beta
  title "Standard error with n = 144"
  x-axis ["Simple random", "Stratified by year"]
  y-axis "SE in hours" 0 --> 0.6
  bar [0.5, 0.29]
```

Matching 0.29 with simple random sampling needs about three times as many students.

Note:
The ratio of variances is 0.25 over 0.085, about 2.9, so a simple random sample would need roughly three times the size to match. That is the payoff of knowing something before you sample. Stress the lesson for work: if you have a variable in the frame that predicts the outcome, such as region, plan tier, or tenure, stratify on it. Let's summarise.

# Summary

What to keep, and where the next chapter goes.

Note:
Four closing slides: the key ideas, the formulas, a decision guide, and the next chapter.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- A random sample is $n$ i.i.d. draws from $F$, so every statistic has a sampling distribution
- Linearity alone makes $\bar X$ unbiased; independence gives $\operatorname{Var}(\bar X) = \sigma^2/n$
- $\operatorname{MSE} = \operatorname{Var} + \operatorname{Bias}^2$, and only the variance shrinks with $n$
- Design matters: stratifying helps, clustering hurts, frames create bias

Note:
Read the four bullets as the story of the session. The model gave us random statistics; two lines of algebra gave us the moments; the MSE showed why bias is the dangerous failure; and design is where you win or lose precision in practice. Here are the formulas on one page.

### Formulas to remember {#formulas-to-remember book=s-the-two-moments-of-the-sample-mean}

The following table collects the session's formulas:

| Quantity | Formula | Condition |
|---|---|---|
| Mean of $\bar X$ | $\mu$ | Each $\mathbb{E}[X_i] = \mu$ |
| Variance of $\bar X$ | $\sigma^2/n$ | Independent, finite $\sigma^2$ |
| Without replacement | $\frac{\sigma^2}{n}\cdot\frac{N-n}{N-1}$ | Simple random, no replacement |
| Stratified | $\sum_h w_h^2\sigma_h^2/n_h$ | Independent strata |
| Clustered | $\frac{\sigma^2}{n}[1 + (m-1)\rho]$ | Equal groups, common $\rho$ |
| MSE | $\operatorname{Var} + \operatorname{Bias}^2$ | Always |

Note:
This is the slide to keep. Each formula is the school formula with its conditions attached, or adjusted for a design. Stress the condition column: when someone quotes sigma over root n at you, the first question is whether the observations are independent. Next, a decision guide for choosing a design.

### Which design when {#which-design-when}

Start from what you know about the population:

```mermaid
flowchart TD
  Q1{"Is there a full list of the population?"} -->|No| F["Fix the frame first; else expect bias"]
  Q1 -->|Yes| Q2{"Does a known variable predict the outcome?"}
  Q2 -->|Yes| S["Stratify on it"]
  Q2 -->|No| Q3{"Is reaching each unit costly?"}
  Q3 -->|Yes| C["Cluster, and report the design effect"]
  Q3 -->|No| R["Simple random sample"]
```

Note:
Walk the tree from the top. No frame means bias before you start. A predictive variable in the frame means stratify. If reaching units one at a time is expensive, cluster, but pay for it in the design effect and say so in the report. Otherwise, a simple random sample is the honest default. One last slide.

### What's next {#whats-next book=s-stepping-up}

- A sample is useful once you compress it into a few numbers
- **Summarising one variable** asks which numbers are worth keeping
- It also proves the pairing identity behind dividing by $n - 1$

Note:
Today the sample mean and sample variance appeared as given. The next chapter asks which summaries a sample deserves and what each one hides, and it proves the identity that makes the sample variance with divisor n minus one unbiased. Thank the room and open the floor.
