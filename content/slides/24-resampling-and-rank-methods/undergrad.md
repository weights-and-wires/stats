---
title: Resampling and rank methods
subtitle: Permutation tests, rank tests, and the bootstrap, stated precisely
notes: |
  The school session shuffled six plant labels and resampled three bus waits by hand. Today we say exactly what makes each procedure work, add a family of tests built on ranks, and find a statistic where the bootstrap gives the wrong answer however long you run it.
---

# Introduction

What is left once you refuse to name a distribution?

Note:
We open with the problem every analyst meets sooner or later: data or a statistic that fits none of the textbook models. Then we recall what you already have, and lay out the route.

### When the menu runs out {#menu-runs-out book=s-what-you-already-know}

Every method so far asked you to name a distribution first:

- The $t$ test wants normality
- The generalised linear model wants an exponential family
- $\sigma^2/n$ needs a finite variance

Nine measurements from a shape you cannot name, or a trimmed mean with no formula for its spread, leave those tools with nothing.

> [!QUESTION] Is this a corner case?
> No. A/B tests on skewed revenue, medians of latencies, and model-accuracy comparisons all hit it at work.

Note:
Set the scene. The last chapter widened the menu of distributions, but a wider menu still asks you to order from it. In practice you meet statistics like a trimmed mean, a median latency, or a correlation, where nobody has written down the sampling distribution. Today we answer that by using the data as a stand-in for the population. First, a reminder of the tools that carry over.

### What you already know {#already-know book=s-what-you-already-know}

- A random sample $X_1,\dots,X_n$ is independent with common distribution $F$
- A statistic has its own sampling distribution
- The empirical distribution $\hat F_n$ puts mass $1/n$ on each value
- A test reports the chance, under $H_0$, of a result at least as extreme
- $\operatorname{Var}(\bar X) = \sigma^2/n$ needs independence and a finite variance, not a shape

Note:
Five facts, and the third is the hero of the bootstrap section, so stress it. The empirical distribution is a real distribution you can sample from: it puts one nth of its mass on each observed value. The last fact is a reminder that even the familiar standard error needs only weak conditions. Today we push that further. Here is the plan.

### The road ahead {#roadmap}

The talk climbs in three steps, then a summary.

```mermaid
flowchart LR
  A["Permutation tests: exact level from exchangeability"] --> B["Rank tests: null law free of F"]
  B --> C["Bootstrap: plug in the empirical distribution"]
  C --> D["Summary and decision guide"]
```

Note:
First, the permutation test and the single property that makes it exact. Second, rank tests, whose null distribution does not depend on the shape of the data at all. Third, the bootstrap, built on the plug-in principle, and the cases where it fails. We finish with a decision guide.

# Permutation tests

Note:
This section states the school session's shuffle in general, proves it is exact, and shows the version software runs. Then it shows what breaks it.

## The exact test

### The sharp null and exchangeability {#exchangeability video=relabellings book=s-the-permutation-test-stated-in-general}

Eight volunteers, four randomly assigned to "no screens" and four to "screens". The no-screens group sleeps 1.125 hours more.

- **Sharp null:** the label changes no one's outcome
- Then the data are **exchangeable**: relabelling leaves their joint distribution unchanged
- Each of the $\binom{8}{4} = 70$ labellings was equally likely

> [!QUESTION] Is that the same as "equal means"?
> No. The sharp null says each person's outcome ignores the label, which is far stronger.

Note:
Here is the school session's sleep study again. The sharp null is a statement about every unit: whatever group you put a volunteer in, their sleep would have been the same. That makes the labels exchangeable. Stress the question on the slide. Equal means is a weaker null, and later in this section we see a case with equal means where the permutation test fails badly. Next, the p-value in general.

### The permutation p-value {#perm-p video=exact book=s-the-permutation-test-stated-in-general}

$$p = \frac{1}{\binom{n}{n_1}}\sum_{\text{relabellings}} \mathbf{1}\{|T_{\text{relabel}}| \ge |T_{\text{obs}}|\}$$

- **Exact:** $P_{H_0}(p \le \alpha) \le \alpha$ for every finite $n$
- No large-sample approximation anywhere
- Too many relabellings? Sample them at random: the **randomisation distribution** in practice

Note:
The p-value is the share of relabellings at least as extreme as the observed one. Its guarantee holds at every sample size, with no appeal to a central limit theorem. For two groups of four, the p-value can only be a multiple of one seventieth, so its distribution is a staircase that never rises above the diagonal. When you cannot list every relabelling, sample them. Next, why it is exact.

### Why it is exact {#why-exact book=d-why-the-permutation-p-value-is-exact-including-the-monte-carlo-version}

Fix the observed values. Under the sharp null the observed assignment $g_0$ is a uniform draw from the $M$ assignments.

- Let $k = \lfloor \alpha M \rfloor$
- Call $g$ **high** if at most $k$ assignments have a statistic $\ge T_g$
- At most $k$ assignments are high
- So $P(p \le \alpha) = P(g_0 \text{ is high}) \le k/M \le \alpha$

Note:
The proof is counting. If there were k plus one high assignments, the one with the smallest statistic among them would have k plus one statistics at or above it, so it would not be high. That contradiction caps the high set at k. Because the observed assignment is uniform, the chance it lands in the high set is at most k over M. Nothing used a shape or a limit, and ties only make the test conservative. Next, the version your software runs.

### The Monte Carlo version {#monte-carlo-p book=d-why-the-permutation-p-value-is-exact-including-the-monte-carlo-version}

With $B$ random relabellings:

$$\hat p = \frac{1 + \#\{b : T_{g_b} \ge T_{\text{obs}}\}}{B + 1}$$

- Exactly valid for every $B$: the observed and $B$ random statistics are exchangeable
- Drop the "$1 +$" and the level slips: $51/1001 \approx 0.051$ at $B = 1000$, $\alpha = 0.05$

> [!QUESTION] Have I used this before?
> Yes. Fisher's exact test for a two-by-two table is a permutation test with the hypergeometric as its null law.

Note:
The plus one is the observed assignment counting itself among the draws. With it, the observed statistic and the B random ones are B plus one exchangeable values, and the same counting proof applies. Without it, the test rejects slightly too often. The excess is small but the guarantee is gone. A practical habit: use B equal to 999, so the smallest reportable p-value is 0.001. Next, what breaks exchangeability.

## When exchangeability fails

### Equal means, unequal spreads {#unequal-variance book=s-assumptions-and-when-they-fail}

Group one: 10 values from $N(0, 4^2)$. Group two: 40 values from $N(0, 1)$. The means are equal.

- The labels carry information about spread, so the data are not exchangeable
- A permutation test on the mean difference rejected **31%** of the time at nominal 5%
- Pooling understates how variable the small, noisy group's mean is

> [!WARNING]
> A permutation test protects the sharp null. It does not protect "equal means" when variances differ: the Behrens-Fisher problem.

Note:
This is from 4,000 simulated datasets with 499 random relabellings each. The means agree, so a naive reading says the null is true and the test should reject 5% of the time. It rejected 31% of the time. The permutation distribution pools the two groups and so treats the noisy small group as if it were as quiet as the large one. The postgraduate session shows that permuting a studentised statistic repairs this. Next, a family of tests that throw away scale altogether.

# Rank tests

Note:
This section replaces values with their ranks. The payoff is a null distribution that is the same for every continuous population, and robustness to extreme values.

## The rank-sum test

### Wilcoxon rank-sum {#rank-sum video=ranks book=s-rank-tests}

Pool all $n_1 + n_2$ values, rank them, and sum the ranks in one group: $W$.

| Value | 6.5 | 6.9 | 7.0 | **7.2** | 7.4 | **7.9** | **8.4** | **8.8** |
|---|---|---|---|---|---|---|---|---|
| Rank | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |

No-screens ranks (bold): $W = 4 + 6 + 7 + 8 = 25$.

> [!QUESTION] Rank-sum or Mann-Whitney?
> The same test. $U = W - n_1(n_1+1)/2 = 15$ counts the pairs a no-screens person wins.

Note:
Pool the eight sleep values and rank them from 1 to 8. The no-screens volunteers hold ranks 4, 6, 7, and 8, so W is 25. The Mann-Whitney U subtracts the smallest possible W, which is 10, and gives 15: the number of the 16 cross-group pairs in which the no-screens person slept longer. Next, the null distribution of W.

### The null law of $W$ {#rank-null video=rank-null book=s-rank-tests}

Under the null, every set of 4 ranks from 8 is equally likely. Counts out of 70:

```mermaid
xychart-beta
  title "Null distribution of W, n₁ = n₂ = 4"
  x-axis "W" [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26]
  y-axis "Number of splits" 0 --> 9
  bar [1, 1, 2, 3, 5, 5, 7, 7, 8, 7, 7, 5, 5, 3, 2, 1, 1]
```

$P(W \ge 25) = 2/70 \approx 0.029$, whatever the continuous $F$.

Note:
This distribution depends only on the two group sizes. It is symmetric about 18 and runs from 10 to 26. W of 25 or more happens in 2 of the 70 splits, so the one-sided p-value is about 0.029, the same answer the school session got by counting wins. The important point is the last line: you can tabulate this once for every continuous population. Next, its mean and variance in general.

### Mean and variance of $W$ {#w-moments book=d-the-null-distributions-of-the-rank-statistics-derived}

Group one's ranks are a sample without replacement from $\{1,\dots,n\}$. Each has variance $(n^2-1)/12$, and all $n$ ranks sum to a constant, so pairs have covariance $-(n+1)/12$.

$$\mathbb{E}W = \frac{n_1(n+1)}{2}, \qquad \operatorname{Var}W = \frac{n_1 n_2 (n+1)}{12}$$

Sleep data: mean 18, variance 12, $z = (25 - 0.5 - 18)/\sqrt{12} \approx 1.88$, one-sided $p \approx 0.030$.

Note:
The covariance trick is worth showing. The variance of the sum of all n ranks is zero, because the sum is fixed at n times n plus one over two. Expanding that variance gives n variances plus n times n minus one covariances, and solving gives the covariance. Plugging in gives the variance of W. For the sleep data the normal approximation with continuity correction gives 0.030, against the exact 0.029. A pooled t test gives 0.014, smaller because it uses the sizes of the gaps.

### Wilcoxon signed-rank {#signed-rank video=signed-rank book=s-rank-tests}

For paired data or one sample against a centre $\theta_0$: take $D_i = X_i - \theta_0$, drop zeros, rank $|D_i|$, and sum the ranks of positive differences, $T^+$.

$$\mathbb{E}T^+ = \frac{m(m+1)}{4}, \qquad \operatorname{Var}T^+ = \frac{m(m+1)(2m+1)}{24}$$

For $m = 10$ nonzero differences: mean 27.5, variance 96.25.

Note:
Under the null that the differences are symmetric about zero, each difference's sign is independent of its size and positive with probability one half. So T plus is a sum of ranks r, each switched on by an independent fair coin. That independence is exact, which makes this derivation simpler than the rank-sum one. Ties get midranks and a smaller variance, and the exact permutation distribution stays valid. Next, what these tests actually detect.

## What ranks buy and cost

### What the rank-sum test detects {#what-it-detects book=d-what-a-rank-test-detects-and-where-it-parts-from-the-t-test}

It tests $P(X > Y) = 1/2$, not equal means.

- $X \sim \text{Exponential}(1)$, $Y \sim N(1, 0.1^2)$: both have mean 1
- But $P(X > Y) = e^{-1 + 0.005} \approx 0.370$
- With 40 per group: rank-sum rejected **52%**, Welch's $t$ rejected **7%**

> [!QUESTION] So which test was wrong?
> Neither. They answer different questions. A significant rank-sum result says one population tends to give smaller values.

Note:
This example surprises people. Both populations have mean 1, yet the exponential puts most of its mass below 1 and balances with a long right tail. So exponential values usually lose the pairwise comparison, and the rank-sum test notices. Welch's test, which tests means, rejects close to its nominal rate. Report what each test tests. The estimate that goes with the rank-sum test is the Hodges-Lehmann shift: the median of all pairwise differences, 1.2 hours for the sleep data. Next, power.

### Power: what ranks cost and save {#power-table video=outlier book=d-what-a-rank-test-detects-and-where-it-parts-from-the-t-test}

Rejection rates, 20 per group, true shift 0.8, 4,000 simulations:

| Population | $t$ test | Rank-sum |
|---|---|---|
| Normal | 0.70 | 0.67 |
| $t$ with 2 degrees of freedom | 0.24 | 0.40 |
| Normal, 10% contaminated by $N(0, 5^2)$ | 0.35 | 0.54 |

> [!KEY]
> Ranks lose a little under normality and gain a great deal under heavy tails.

Note:
Under normality the rank test loses three points of power. Under heavy tails it gains sixteen to nineteen points. The reason is that a few extreme values inflate the t test's standard error, while one value, however extreme, changes the Mann-Whitney count by at most the size of the other group. The postgraduate session turns these rows into limits and shows the normal-case loss is close to the worst possible. Next we turn to estimation.

# The bootstrap

Note:
This section builds the bootstrap from one principle, checks it where the answer is known, and then breaks it.

## The plug-in principle

### Plug in the empirical distribution {#plug-in video=plug-in book=s-the-nonparametric-bootstrap}

A parameter is a functional of the population: $\theta = T(F)$. The mean, median, and correlation all qualify.

$$\hat\theta = T(\hat F_n), \qquad \hat\theta^* = T(\hat F_n^*)$$

- Sampling from $\hat F_n$ means drawing $n$ values from the data **with replacement**
- Each resample gives one $\hat\theta^*$; $B$ resamples give a distribution

Note:
The plug-in principle: you do not know F, so evaluate the same functional at the empirical distribution, which you know exactly. Sampling from the empirical distribution is resampling the data with replacement, because each observed value carries mass one over n. Repeat B times and you have a whole distribution of the statistic built from one sample. The next slide shows the loop.

### The bootstrap loop {#boot-loop video=plug-in book=s-the-nonparametric-bootstrap}

The procedure:

```mermaid
flowchart LR
  F["Data x₁ … xₙ, which define F̂ₙ"] --> R["Draw n values with replacement"]
  R --> T["Compute θ̂* on the resample"]
  T --> S["Repeat B times"]
  S --> O["SE, percentile and basic intervals"]
```

> [!QUESTION] Does a larger $B$ make the interval narrower?
> No. $B$ only reduces Monte Carlo noise. Only more data narrows it.

Note:
Stress the question, because it is the most common misreading of the bootstrap. The bootstrap distribution is fixed once the data are fixed. Raising B measures it more precisely, but it does not change it, and its width reflects the original sample size. We come back to choosing B shortly. First, what you read off the loop.

### Three outputs {#three-outputs video=intervals book=s-the-nonparametric-bootstrap}

- **Standard error:** the sample standard deviation of $\hat\theta_1^*,\dots,\hat\theta_B^*$
- **Percentile interval:** the $\alpha/2$ and $1-\alpha/2$ quantiles of the replicates
- **Basic interval:** reflect those quantiles through $\hat\theta$

$$\left(2\hat\theta - \hat\theta^{*}_{(1-\alpha/2)},\ 2\hat\theta - \hat\theta^{*}_{(\alpha/2)}\right)$$

Note:
Three quantities. The standard error is the standard deviation of the replicates. The percentile interval reads the quantiles straight off. The basic interval reflects them through the estimate, which is meant to correct a bootstrap distribution that is skewed relative to the sampling distribution of theta hat minus theta. Whether that correction helps depends on the data, as a later slide shows. First, a case where we can check the bootstrap by hand.

## Checking it

### The mean, by hand {#mean-by-hand book=d-the-bootstrap-where-you-can-check-it-by-hand}

One draw from $\hat F_n$ has mean $\bar x$ and variance $\hat\sigma^2 = \frac1n\sum(x_i - \bar x)^2$, so

$$\mathbb{E}^*\bar X^* = \bar x, \qquad \operatorname{Var}^*\bar X^* = \frac{\hat\sigma^2}{n} = \frac{n-1}{n}\cdot\frac{S^2}{n}$$

For 3.1, 4.7, 2.2, 5.9, 4.0: bootstrap SE 0.571 against $S/\sqrt n = 0.638$, ratio $\sqrt{4/5} \approx 0.894$.

Note:
The star means probability over resampling with the data held fixed. The bootstrap targets the plug-in answer, which divides by n, so it is slightly optimistic in small samples. For the mean you can fix that by hand. For a median or a correlation there is no textbook formula, and the plug-in answer is the best you have. The same idea estimates bias: the bootstrap bias of the plug-in variance is minus sigma hat squared over n. Next, the worked example.

### Worked example: a median of five {#worked-example video=worked-example book=s-a-worked-example}

Reaction times 0.42, 0.51, 0.39, 0.58, 0.47 s. Probability each value is the resample median:

```mermaid
xychart-beta
  title "Bootstrap distribution of the median"
  x-axis "Resample median, s" [0.39, 0.42, 0.47, 0.51, 0.58]
  y-axis "Probability" 0 --> 0.4
  bar [0.058, 0.260, 0.365, 0.260, 0.058]
```

SE roughly 0.05 s; 95% percentile interval (0.39, 0.58).

Note:
These are the exact probabilities; ten thousand random resamples land close to them. A median of five resampled values must be one of the five data points. Each extreme is the median in about 6% of resamples, more than the 2.5% in each tail, so the percentile interval runs from the smallest observation to the largest. That width is correct: five measurements pin the median down poorly. Next, how many resamples you need.

### How many resamples? {#how-many video=how-many book=s-how-many-resamples}

Monte Carlo error shrinks like $1/\sqrt B$.

| Target | $B = 200$ | $B = 1000$ | $B = 10{,}000$ |
|---|---|---|---|
| Coefficient of variation of the SE, $1/\sqrt{2B}$ | 5% | 2.2% | 0.7% |
| SD of a 2.5% endpoint, $\approx 2.67s/\sqrt B$ | $0.19s$ | $0.084s$ | $0.027s$ |

> [!TIP]
> A few hundred for a standard error; several thousand for an interval.

Note:
Here s is the bootstrap standard deviation, and the second row assumes a roughly normal bootstrap distribution. A standard error stabilises quickly. An interval endpoint is a tail quantile, which is estimated from few resamples, so it needs about ten times as many. If two colleagues rerun your bootstrap with different seeds and get visibly different intervals, raise B. That costs computer time, not data. Next, which interval to trust on skewed data.

### Percentile or basic on skewed data? {#percentile-vs-basic book=d-the-bootstrap-where-you-can-check-it-by-hand}

Mean of exponential data, $n = 20$, nominal 95%, 20,000 samples:

| Interval | Upper bound | Lower bound | Two-sided |
|---|---|---|---|
| Percentile | 0.883 | 0.967 | 0.902 |
| Basic | 0.863 | 0.977 | 0.884 |

> [!QUESTION] Wasn't the basic interval meant to fix skew?
> Only when the spread of $\hat\theta - \theta$ ignores $\theta$. For exponential data spread grows with the mean, so reflection moves the upper limit too little.

Note:
This table corrects a natural expectation. The basic interval is worse here, in the upper tail that matters. Samples with a low mean also have a narrow bootstrap distribution, and reflecting it does not reach high enough. Neither interval handles that link between level and spread. Studentising does, and the postgraduate session shows the bootstrap-t upper bound gets much closer to 0.95. Next we break the bootstrap outright.

## Where it fails

### The maximum {#maximum video=maximum book=s-where-the-bootstrap-fails}

For $\text{Uniform}(0, \theta)$, estimate $\theta$ by $X_{(n)}$. A resample contains $X_{(n)}$ with probability $1 - (1-1/n)^n$:

```mermaid
xychart-beta
  title "Chance the resample maximum equals the sample maximum"
  x-axis "n" [1, 2, 3, 5, 10, 20, 50, 100, 500]
  y-axis "Probability" 0.5 --> 1
  line [1, 0.75, 0.704, 0.672, 0.651, 0.642, 0.636, 0.634, 0.632]
```

The limit $1 - e^{-1} \approx 0.632$ is an atom at zero that never goes away.

Note:
The true law of n times theta minus the maximum is smooth, close to an exponential with no atom. The bootstrap law of n times the sample maximum minus the resample maximum puts about 63% of its mass at exactly zero, for every n. This is not sampling noise that more resamples remove. It is structural: the maximum does not respond smoothly to small changes in the data. Next, two ways round it.

### Two repairs {#two-repairs book=d-the-uniform-maximum-made-visible-and-two-repairs}

$n = 500$, $\theta = 1$, 20,000 draws:

| Method | $P(\text{stat} = 0)$ | Median | 90th percentile |
|---|---|---|---|
| True distribution | 0.000 | 0.684 | 2.29 |
| Naive bootstrap | 0.636 | 0.000 | 3.67 |
| Parametric bootstrap | 0.000 | 0.688 | 2.30 |
| $m$-out-of-$n$, $m = 25$ | 0.049 | 0.809 | 2.09 |

Note:
The naive bootstrap is wrong in every column. The parametric bootstrap resamples from the fitted uniform on zero to the sample maximum, which has no atom, and matches the truth; the price is trusting the model. The m out of n bootstrap draws resamples of size 25 and scales by 25. A resample then contains the maximum only about 5% of the time. It needs no model but is noisier and needs a choice of m. Next, the full list of conditions.

### Assumptions and when they fail {#assumptions video=assumptions book=s-assumptions-and-when-they-fail}

- **Permutation tests:** exchangeability under the sharp null, not only equal means
- **Bootstrap:** independent observations; for a series, resample blocks
- **Bootstrap:** a smooth statistic; check extremes and kinks
- **Rank tests:** a continuous $F$; ties need a variance correction
- **All:** enough resamples for the tail you care about

> [!QUESTION] How badly does dependence hurt?
> For lag-one correlation 0.5, single-point resampling understates the variance of the mean by a factor of 3.

Note:
A checklist for work. The dependence case deserves a sentence. Resampling single points from a time series destroys its autocorrelation, so the bootstrap targets sigma squared over n while the true variance is larger. At correlation 0.5 the factor is 3, so the standard error is off by about 1.73. The block bootstrap resamples runs of consecutive points and keeps that structure. That brings us to the summary.

# Summary

Note:
We close with the ideas to keep, the formulas, a decision guide, and what the next chapter picks up.

### Key ideas {#key-ideas video=where-next book=s-stepping-up}

- Exchangeability under the sharp null makes permutation p-values exact at every $n$
- Use $(1 + \#)/(B+1)$ for random relabellings
- Rank tests have a null law free of $F$, and test $P(X > Y) = 1/2$
- The bootstrap plugs $\hat F_n$ in for $F$; $B$ controls only Monte Carlo noise
- It fails for non-smooth statistics, such as the maximum, and for dependent data

Note:
Five ideas. The permutation test buys exactness with exchangeability, and loses it when variances differ. Rank tests trade a little power under normality for robustness and a universal null law, and they test a different hypothesis from the t test. The bootstrap is the plug-in principle run by computer, and it needs a smooth statistic and independent data.

### Formulas to remember {#formulas-summary book=s-stepping-up}

$$\hat p = \frac{1 + \#\{b : T_{g_b} \ge T_{\text{obs}}\}}{B + 1}, \qquad \operatorname{Var}W = \frac{n_1 n_2 (n+1)}{12}$$

$$\operatorname{Var}T^+ = \frac{m(m+1)(2m+1)}{24}, \qquad \left(2\hat\theta - \hat\theta^{*}_{(1-\alpha/2)},\ 2\hat\theta - \hat\theta^{*}_{(\alpha/2)}\right)$$

| Quantity | Value |
|---|---|
| $\mathbb{E}W$, $\mathbb{E}T^+$ | $n_1(n+1)/2$, $m(m+1)/4$ |
| Resample contains the maximum | $1 - (1-1/n)^n \to 0.632$ |

Note:
The Monte Carlo p-value with its plus one, the rank-sum and signed-rank moments for the normal approximation, the basic interval, and the atom that sinks the bootstrap of a maximum. The other formulas, such as the bootstrap standard error, are ordinary standard deviations of replicates.

### Which tool when? {#which-tool}

```mermaid
flowchart TD
  Q["Goal?"] -->|Compare groups| E["Randomised, sharp null plausible?"]
  E -->|Yes| P["Permutation test"]
  E -->|"Spreads differ"| W["Studentised statistic"]
  P --> H["Heavy tails or outliers: rank test"]
  Q -->|Precision of an estimate| S["Smooth statistic, independent data?"]
  S -->|Yes| B["Bootstrap, B in thousands"]
  S -->|No| R["Parametric, m-out-of-n, or block bootstrap"]
```

Note:
A decision guide. To compare groups under random assignment, permute, and switch to ranks when tails are heavy or values may be wrong. If spreads differ and you care about means, permute a studentised statistic. To measure precision, bootstrap a smooth statistic from independent data, and reach for a repair when either condition fails.

### What comes next {#whats-next video=where-next book=s-stepping-up}

- The postgraduate session: bootstrap consistency as a theorem, second-order accuracy, and the 0.864 efficiency bound for rank tests
- Refusing to name a distribution still leaves you choosing a model
- Next chapter: **model selection and regularisation**, where cross-validation resamples to estimate prediction error

Note:
The postgraduate session proves what we used today: when the bootstrap is consistent, why a studentised interval beats the percentile interval, and how much a rank test can cost you against the t test. The next chapter takes resampling into model choice. Choosing a model on the same data that fitted it is how you fool yourself, and cross-validation is the resampling answer.
