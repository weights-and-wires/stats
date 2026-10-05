---
title: What makes an estimator good
subtitle: Bias, variance, mean squared error, and consistency, in numbers
notes: |
  The school version of this chapter judged estimators by picture: where they
  centre and how much they scatter. Today both pictures become numbers you can
  compute, and one of those numbers, the mean squared error, shows when a biased
  estimator beats an unbiased one. We also ask what a good estimator does as the
  sample grows, and how to build estimators for models with several parameters.
---

# Introduction

From pictures to numbers.

Note:
We open with the problem and the tools you bring to it, then lay out the route through the chapter.

### Three estimators, one parameter {#three-estimators video=from-pictures}

- A city wants the mean daily commute time
- Analysts offer the sample mean, the sample median, and a trimmed mean
- All are honest, all use the same survey, and they rarely agree
- The question: which one do you report, and can you defend it with a number?

> [!KEY]
> A statistic has a sampling distribution, so "better" can be defined by how that distribution sits around the truth.

Note:
This is the chapter's hook. Three defensible recipes, one data set, three answers. The school tier said "aim and scatter" in words. Today we give each a formula, combine them into one score, and use that score to rank estimators, including in cases where the answer surprises people.

### What you already know {#already-know book=s-what-you-already-know video=from-pictures}

- A statistic $T(X_1,\dots,X_n)$ is a random variable
- $\mathbb{E}[\bar X] = \mu$ and $\operatorname{Var}(\bar X) = \sigma^2/n$ for i.i.d. data with finite variance
- Linearity of expectation; variances of independent terms add
- $X_n \xrightarrow{p} c$ means $P(|X_n - c| > \varepsilon) \to 0$ for every $\varepsilon > 0$
- Chebyshev: $P(|Y - \mathbb{E}[Y]| \ge k) \le \operatorname{Var}(Y)/k^2$

Note:
Five facts carry this whole chapter. The sampling distribution comes from the previous chapters. The mean and variance of the sample mean we derived in sampling distributions. Convergence in probability and Chebyshev come from the large-samples chapter. Chebyshev in particular is the bridge from mean squared error to consistency later today.

### Roadmap {#roadmap}

```mermaid
flowchart LR
  A["Bias, variance, MSE"] --> B["Relative efficiency"]
  B --> C["Consistency and the n − 1 divisor"]
  C --> D["Method of moments"]
  D --> E["Bias that pays"]
  E --> F["Summary"]
```

Note:
Here is the route. We define the two ways to miss and combine them. We compare the mean and the median with a number. We ask what happens as the sample grows, and why the sample variance divides by n minus 1. We build estimators with the method of moments. And we finish with an estimator that is biased on purpose and wins.

# Scoring an estimator

Two ways to miss, one number that combines them.

Note:
This section defines bias, variance, and mean squared error, proves the decomposition, and uses it to compare the mean against the median.

## Bias, variance, and mean squared error

### Two ways to miss {#bias-variance book=s-bias-variance-and-mean-squared-error video=bias-and-variance}

$$\operatorname{Bias}(\hat\theta) = \mathbb{E}[\hat\theta] - \theta$$

- **Bias**: where the estimator points on average, minus the truth
- **Variance** $\operatorname{Var}(\hat\theta)$: how far it moves around its own average
- **Unbiased** means $\operatorname{Bias}(\hat\theta) = 0$ for every $\theta$

> [!QUESTION] Is the bias a single number?
> It's a function of $\theta$. An estimator can be unbiased at one parameter value and biased at another.

Note:
Bias is about aim and variance is about scatter, which matches the school picture exactly. Stress that both are properties of the sampling distribution, not of one estimate. The bias of an estimator is computed by averaging over all possible samples. Next we combine the two into a single score.

### Mean squared error: add and subtract {#mse-setup book=s-bias-variance-and-mean-squared-error video=mse}

$$\operatorname{MSE}(\hat\theta) = \mathbb{E}[(\hat\theta - \theta)^2]$$

Add and subtract $\mathbb{E}[\hat\theta]$ inside the square:

$$\operatorname{MSE}(\hat\theta) = \mathbb{E}\big[\big((\hat\theta - \mathbb{E}[\hat\theta]) + (\mathbb{E}[\hat\theta] - \theta)\big)^2\big]$$

Note:
The mean squared error is the expected squared distance from the estimator to the truth. The trick is to insert the estimator's own mean. The first bracket is the estimator's deviation from its average, which is random. The second bracket is the bias, which is a constant. Expanding the square gives three terms, and one of them disappears.

### The decomposition {#mse-result book=s-bias-variance-and-mean-squared-error video=mse}

- Cross term: $2\,\operatorname{Bias}(\hat\theta)\,\mathbb{E}\big[\hat\theta - \mathbb{E}[\hat\theta]\big] = 0$
- The other two terms are the variance and the squared bias

$$\operatorname{MSE}(\hat\theta) = \operatorname{Var}(\hat\theta) + \operatorname{Bias}(\hat\theta)^2$$

> [!QUESTION] Why squared error and not absolute error?
> Squared error splits cleanly into variance plus squared bias. Other losses, such as absolute error, are legitimate and can favour different estimators.

Note:
The cross term vanishes because the expected deviation of anything from its own mean is zero. What remains is variance plus squared bias. For an unbiased estimator, mean squared error and variance coincide. Once bias enters they differ, and the mean squared error is what ranks estimators fairly whether or not they are unbiased.

## Relative efficiency

### Mean versus median under normality {#efficiency book=s-relative-efficiency-and-the-mean-versus-the-median video=efficiency}

$$\operatorname{eff}(\hat\theta_1, \hat\theta_2) = \frac{\operatorname{MSE}(\hat\theta_2)}{\operatorname{MSE}(\hat\theta_1)}$$

Normal data: $\operatorname{Var}(\bar X) = \sigma^2/n$; the median has large-sample variance $(\pi/2)\sigma^2/n$.

$$\operatorname{eff}(\bar X, \text{median}) = \frac{\pi}{2} \approx 1.571$$

Note:
Relative efficiency is a ratio of mean squared errors, and above one means the first estimator is better. Under normality both are unbiased for mu by symmetry, so it's a ratio of variances. The median's variance is larger by pi over 2. In practice, the median needs about 57 percent more observations to match the mean's precision when the data are normal.

### Where does π/2 come from? {#median-variance book=d-the-median-s-variance-derived-from-a-binomial-count}

The median is below $m + t/\sqrt n$ exactly when at least half the data are. Count them with a binomial, then apply the CLT:

$$\sqrt n\,(M_n - m) \xrightarrow{d} N\!\left(0,\ \frac{1}{4f(m)^2}\right)$$

Normal: $f(\mu) = 1/(\sigma\sqrt{2\pi})$, so $1/(4f(\mu)^2) = \pi\sigma^2/2$.

> [!QUESTION] What does the formula need?
> A density that is positive and continuous at the median. If $f(m) = 0$, the median may never settle.

Note:
Someone always asks where pi over 2 comes from. The median is at most a threshold exactly when at least half the observations are, and that count is binomial. A Taylor expansion of F at the median plus the central limit theorem gives this limit. The precision depends only on how much probability is packed at the centre, while the mean's precision depends on sigma squared, which is sensitive to the tails.

### The ranking flips with the tails {#tails-flip book=d-the-median-s-variance-derived-from-a-binomial-count}

Median relative to mean, $\operatorname{Var}(\bar X)$ divided by the median's large-sample variance. Above 1: the median wins.

```mermaid
xychart-beta
  title "Median relative to mean, symmetric populations"
  x-axis ["Uniform", "Normal", "Logistic", "t with 3 df", "Laplace"]
  y-axis "Efficiency of median" 0 --> 2.2
  bar [0.333, 0.637, 0.822, 1.621, 2.0]
```

Note:
This chart orders populations from no tails to heavy tails. The uniform favours the mean by a factor of three. The normal favours it by pi over 2. By the t with three degrees of freedom, the median has overtaken, and for the Laplace it is twice as efficient. For the Cauchy the mean is not even consistent, so there's no finite comparison at all. Which estimator is better is a property of the population.

### Scoring three estimators by simulation {#simulation book=d-scoring-the-mean-median-and-trimmed-mean-by-simulation}

Estimated MSE, 20,000 samples of 25, centre 0:

| Population | Mean | Median | 10% trimmed |
|---|---|---|---|
| Normal | 0.0399 | 0.0618 | 0.0415 |
| $t_3$ | 0.1135 | 0.0733 | 0.0677 |
| Contaminated | 0.1358 | 0.0734 | 0.0617 |

> [!QUESTION] So should I always trim?
> It costs 4% against the mean on normal data and cuts the mean's error 40% to 55% otherwise: cheap insurance.

Note:
When the algebra runs out, estimate mean squared error by simulation. The normal row matches theory: the mean scores close to 1 over 25. The contaminated normal mixes in a wide component 10 percent of the time, and the mean's error jumps to about 3.4 over 25. The trimmed mean is never far from the best in any row, which is a statement about the whole risk row, not one entry.

# Large samples and the n − 1 divisor

What a good estimator does as n grows.

Note:
Now we let the sample grow. We define consistency, get it from mean squared error with Chebyshev, separate it from unbiasedness, and then settle the n minus 1 question.

## Consistency

### Consistency via Chebyshev {#consistency book=s-consistency video=consistency}

$\hat\theta_n$ is **consistent** if $\hat\theta_n \xrightarrow{p} \theta$. Chebyshev applied to $\hat\theta_n - \theta$:

$$P(|\hat\theta_n - \theta| \ge \varepsilon) \le \frac{\operatorname{MSE}(\hat\theta_n)}{\varepsilon^2}$$

- If $\operatorname{MSE}(\hat\theta_n) \to 0$, the estimator is consistent
- That needs both bias and variance to vanish, not to be zero at any finite $n$
- $\bar X$: bias 0, variance $\sigma^2/n \to 0$, so consistent when $\sigma^2 < \infty$

Note:
Consistency says the estimator's distribution collapses onto the truth as n grows. Chebyshev turns a mean squared error bound into a probability bound. So if the mean squared error goes to zero, we're done. Because mean squared error is variance plus squared bias, both parts must vanish, though neither has to be zero at any finite sample size.

### Standard error {#standard-error book=s-consistency video=consistency}

$$\operatorname{SE}(\hat\theta) = \sqrt{\operatorname{Var}(\hat\theta)}$$

- $\sigma$ is unknown in practice, so report the **estimated** standard error
- For the mean: $\widehat{\operatorname{SE}}(\bar X) = S/\sqrt n$

> [!QUESTION] Is the standard error the same as the standard deviation?
> No. The standard deviation describes the data; the standard error describes how much the estimator varies between samples.

Note:
The standard error is the scale of an estimator's scatter, and it is what goes next to an estimate in a report. We can't compute the true one because sigma is unknown, so we substitute the sample standard deviation. Stress the distinction in the question box; mixing up standard deviation and standard error is one of the most common reporting errors.

### Unbiased and consistent are separate {#separate-properties book=d-consistency-and-unbiasedness-are-separate-properties}

| Estimator | Unbiased? | Consistent? |
|---|---|---|
| $X_1$, the first observation | Yes | No: its spread never shrinks |
| $\hat\sigma^2 = W/n$ | No: bias $-\sigma^2/n$ | Yes |
| $\bar X$ with finite $\sigma^2$ | Yes | Yes |

> [!QUESTION] Does consistency force MSE → 0?
> No. Report $n$ with probability $1/n$, else $\bar X_n$. It's consistent, but its MSE is at least $(n-\mu)^2/n$, which grows without bound.

Note:
The three rows and the question box show the properties are independent. The first observation alone is unbiased but never improves. The divide-by-n variance is biased at every n but consistent. And a rare event carrying an enormous error can vanish in probability while still blowing up the mean squared error. So mean squared error tending to zero is sufficient for consistency, not necessary.

## The n − 1 divisor

### Why S² divides by n − 1: the identity {#n-minus-one-identity book=s-why-s-2-divides-by-n-1 video=n-minus-one}

$$\sum_{i=1}^n (X_i - \bar X)^2 = \sum_{i=1}^n (X_i - \mu)^2 - n(\bar X - \mu)^2$$

- $\mathbb{E}\big[\sum_i (X_i - \mu)^2\big] = n\sigma^2$
- $\mathbb{E}[n(\bar X - \mu)^2] = n\operatorname{Var}(\bar X) = \sigma^2$

Note:
Here is the n minus 1 question settled with one identity. Deviations from the sample mean equal deviations from mu, minus a correction for how far the sample mean sits from mu. Take expectations of each piece. The first is n sigma squared. The second is n times the variance of the sample mean, which is sigma squared.

### Why S² divides by n − 1: the result {#n-minus-one-result book=s-why-s-2-divides-by-n-1 video=n-minus-one}

$$\mathbb{E}\Big[\sum_{i=1}^n (X_i - \bar X)^2\Big] = (n-1)\sigma^2$$

- Divide by $n - 1$: $\mathbb{E}[S^2] = \sigma^2$, unbiased
- Divide by $n$: expectation $(n-1)\sigma^2/n$, biased low for every finite $n$

> [!QUESTION] Then why do calculators offer the divide-by-$n$ version?
> It describes the spread of the data in front of you. Dividing by $n-1$ is for estimating a population's variance.

Note:
The data sit closer to their own mean than to mu, so the sum of squares around the sample mean understates the spread around mu, by exactly one sigma squared on average. Dividing by n minus 1 corrects that. With samples of 5, the two versions average 1.00 and 0.80 of sigma squared. Hold on to the divide-by-n version: it comes back as the winner later.

# Building estimators

Match moments, solve, and know when that wastes data.

Note:
So far we judged estimators someone handed us. The method of moments builds one for models with any number of parameters, and we'll see one place it does well and one where it does badly.

## The general recipe

### Method of moments in general {#mom-general book=s-method-of-moments-in-general video=method-of-moments}

```mermaid
flowchart LR
  A["k unknown parameters θ"] --> B["Population moments μⱼ(θ) = E[Xʲ], j = 1..k"]
  B --> C["Sample moments mⱼ = average of xᵢʲ"]
  C --> D["Solve mⱼ = μⱼ(θ̂) for θ̂"]
```

> [!QUESTION] Is it consistent?
> Usually, for free: sample moments converge by the law of large numbers, and a continuous inverse map carries that to $\hat\theta$.

Note:
With k parameters, write the first k population moments as functions of the parameters, match each to its sample counterpart, and solve the system. The consistency argument is pleasingly short: each sample moment converges in probability, and if the map back to theta is continuous, the continuous mapping theorem finishes the job. No variance calculation needed.

### The gamma case {#mom-gamma book=s-method-of-moments-in-general video=method-of-moments}

$\mu_1 = \alpha\beta$, $\mu_2 = \alpha\beta^2 + (\alpha\beta)^2$. With $\hat\sigma^2 = m_2 - m_1^2$, matching gives $\bar x = \hat\alpha\hat\beta$ and $\hat\sigma^2 = \hat\alpha\hat\beta^2$.

$$\hat\beta = \frac{\hat\sigma^2}{\bar x}, \qquad \hat\alpha = \frac{\bar x^2}{\hat\sigma^2}$$

> [!WARNING]
> The moment equations give the divide-by-$n$ variance $\hat\sigma^2$, not $s^2$.

Note:
For the gamma with shape alpha and scale beta, the first moment is alpha beta, and the second moment minus the first squared is alpha beta squared. Divide the second equation by the first to get beta hat, then substitute back for alpha hat. Stress the warning: the second sample moment minus the first squared is the divide-by-n variance.

## Worked example: rainfall

### Worked example: rainfall, steps 1 and 2 {#worked-example-data book=s-a-worked-example video=worked-example}

Six days of rainfall, mm, modelled as Gamma$(\alpha, \beta)$: 3.2, 5.1, 2.8, 6.4, 4.0, 3.9

**Step 1.**

$$\bar x = \frac{25.4}{6} \approx 4.233$$

**Step 2.** Squared deviations sum to about 8.733, so

$$\hat\sigma^2 \approx \frac{8.733}{6} \approx 1.456$$

Note:
Work this live if you can. The six values sum to 25.4, so the mean is about 4.233. The deviations from the mean are about minus 1.03, 0.87, minus 1.43, 2.17, minus 0.23, and minus 0.33. Their squares sum to 8.733. Divide by six, not five, because the moment equations call for the divide-by-n variance.

### Worked example: step 3 {#worked-example-estimates book=s-a-worked-example video=worked-example}

$$\hat\beta = \frac{1.456}{4.233} \approx 0.344, \qquad \hat\alpha = \frac{4.233^2}{1.456} \approx 12.31$$

- Shape near 12.3, scale near 0.34 mm
- Check: $\hat\alpha\hat\beta \approx 4.23$ recovers $\bar x$

> [!QUESTION] What if I use $s^2$ instead?
> You get $\hat\alpha \approx 10.26$ and $\hat\beta \approx 0.413$. Both versions are consistent; at $n = 6$ the factor $(n-1)/n$ shows.

Note:
Beta hat is about 0.344 and alpha hat about 12.31. The product recovers the sample mean, which the first moment equation guarantees, so it is a good arithmetic check. The question box shows how much the variance convention matters at six observations. At realistic sample sizes the two versions converge.

## A failure case

### When the method of moments wastes data {#uniform-endpoint book=d-when-the-method-of-moments-wastes-the-data-the-uniform-endpoint}

Waits uniform on $[0, \theta]$, ten waits, largest 9.2, mean 4.99.

| Estimator | Estimate | Variance |
|---|---|---|
| $2\bar X$ (moments) | 9.98 | $\theta^2/(3n)$ |
| $\tfrac{n+1}{n}X_{(n)}$ | 10.12 | $\theta^2/\big(n(n+2)\big)$ |

- Variance ratio $(n+2)/3$: four times worse at $n = 10$, unbounded as $n$ grows
- $2\bar X$ can fall below a wait you observed

Note:
Both estimators are unbiased, but the moment estimator averages away the one statistic that matters, the maximum. Its variance ratio grows with n, so the two don't even converge at the same rate: one over root n against one over n. With waits 1.2, 0.9, 2.0, 8.8, and 1.1, the moment estimate is 5.6 even though you waited 8.8 minutes. Likelihood, next chapter, produces the maximum directly.

# Bias that pays

A biased estimator of σ² that beats S².

Note:
This is the payoff of mean squared error. We'll find an estimator that is biased on purpose and has strictly smaller mean squared error than the unbiased sample variance.

## The optimal divisor

### A family of variance estimators {#biased-family book=s-an-example-where-a-biased-estimator-beats-the-unbiased-one video=biased-family}

Take $\hat\theta_c = cW$, $W = \sum_i (X_i - \bar X)^2$. Under normality $W/\sigma^2 \sim \chi^2_{n-1}$, so $\mathbb{E}[W] = (n-1)\sigma^2$, $\operatorname{Var}(W) = 2(n-1)\sigma^4$.

$$\operatorname{Bias}(\hat\theta_c) = c(n-1)\sigma^2 - \sigma^2, \qquad \operatorname{Var}(\hat\theta_c) = 2c^2(n-1)\sigma^4$$

Note:
Every variance estimator people use is some multiple of the sum of squares: one over n minus 1, one over n, and so on. So treat the multiplier as a dial. Under normality the chi-squared distribution gives the mean and variance of W, and the bias and variance of c W follow by scaling. Raising c reduces the downward bias but inflates the variance like c squared.

### Optimise the dial {#optimal-c book=s-an-example-where-a-biased-estimator-beats-the-unbiased-one video=biased-family}

With $k = n - 1$:

$$\operatorname{MSE}(c) = 2c^2 k \sigma^4 + (ck-1)^2\sigma^4$$

- Set the derivative to zero: $c^*(k+2) = 1$, so $c^* = 1/(n+1)$
- $\operatorname{MSE}(c^*) = 2\sigma^4/(n+1)$, against $2\sigma^4/(n-1)$ for $S^2$
- Smaller for every finite $n$, and it isn't the maximum likelihood choice $1/n$ either

Note:
The mean squared error is a quadratic in c, so one derivative finds the minimum. The optimal multiplier is one over n plus 1, which is smaller than one over n minus 1, so the winner is biased downward. Its mean squared error, two sigma to the fourth over n plus 1, beats the unbiased estimator at every sample size. The trade-off the school tier named is here an inequality.

### The trade-off at n = 10 {#mse-curve book=s-an-example-where-a-biased-estimator-beats-the-unbiased-one video=mse-curve}

MSE in units of $\sigma^4$, by divisor $1/c$:

```mermaid
xychart-beta
  title "MSE of W divided by d, normal data, n = 10"
  x-axis "Divisor d" [8, 9, 10, 11, 12, 13, 14]
  y-axis "MSE / σ⁴" 0 --> 0.32
  bar [0.2969, 0.2222, 0.19, 0.1818, 0.1875, 0.2012, 0.2194]
```

$n-1$: 0.222. $n$: 0.190. $n+1$: 0.182, the minimum.

Note:
Here is the curve for samples of ten. At divisor 9, the unbiased choice, all the error is variance: 0.222. Dividing by 10 trades a squared bias of 0.01 for a variance cut from 0.222 to 0.18. Dividing by 11 reaches the minimum, 0.182. Past that, the squared bias grows faster than the variance shrinks. A little bias bought a bigger cut in variance.

## When the assumptions change

### Without normality {#kurtosis book=d-the-best-multiple-of-the-sum-of-squares-for-any-population}

MSE$/\sigma^4$ at $n = 10$:

| Population ($\kappa$) | $n-1$ | $n$ | $n+1$ | Best |
|---|---|---|---|---|
| Normal (3) | 0.2222 | 0.1900 | 0.1818 | 11.00 |
| Laplace (6) | 0.5222 | 0.4330 | 0.3826 | 13.70 |
| Uniform (1.8) | 0.1022 | 0.0928 | 0.1015 | 9.92 |

> [!QUESTION] Is the best divisor always above $n - 1$?
> Yes, with a finite fourth moment. The unknown kurtosis $\kappa$ sets how far.

Note:
The general optimum is n over n squared minus 2n plus 3 plus kappa times n minus 1, which reduces to one over n plus 1 at kappa equal to 3. Because every population has kappa at least 1, shrinking the unbiased estimator always helps. But the uniform row shows that the normal-theory winner barely beats n minus 1 there. The lesson that some bias helps is robust; the specific winner is not.

### Assumptions and when they fail {#assumptions book=s-assumptions-and-when-they-fail video=assumptions}

- **Finite variance**: otherwise MSE is undefined
- **Normality** for the exact $c^* = 1/(n+1)$
- **Large $n$ and $f(m) > 0$** for the median's $(\pi/2)\sigma^2/n$
- **Moments that exist and invert** for the method of moments
- **Consistency is a limit**: it says nothing about your $n$

> [!QUESTION] What breaks with Cauchy data?
> No finite mean or variance, so MSE is undefined, the sample mean never concentrates, and the method of moments has no equation to solve.

Note:
Five assumptions carried today's results. Finite variance underlies everything. The optimal divisor needs the exact chi-squared distribution, so normality. The median's variance is an asymptotic approximation needing a positive, smooth density at the median. The method of moments needs moments that exist and can be inverted. And a consistent estimator can still be a poor choice at the sample size on the table.

# Summary

What to keep, and where this leads.

Note:
Let's pull the threads together: the ideas, the formulas, a decision guide, and the step to the next chapter.

### Key ideas {#key-ideas video=where-next}

- Bias is aim, variance is scatter, and MSE = variance + bias²
- MSE ranks estimators whether or not they are unbiased
- Under normality the median needs about 57% more data than the mean; heavy tails reverse that
- MSE → 0 gives consistency through Chebyshev
- A little bias can buy a bigger cut in variance: $W/(n+1)$ beats $S^2$ under normality

Note:
These five points are the chapter. If someone remembers only one, make it the decomposition, because every other result today used it. Stress that "unbiased" is a constraint you may or may not want, not a synonym for "good".

### Formulas to remember {#formulas-to-remember}

| Quantity | Formula |
|---|---|
| Decomposition | $\operatorname{MSE} = \operatorname{Var} + \operatorname{Bias}^2$ |
| Relative efficiency | $\operatorname{MSE}(\hat\theta_2)/\operatorname{MSE}(\hat\theta_1)$ |
| Median, large $n$ | variance $1/\big(4nf(m)^2\big)$, which is $(\pi/2)\sigma^2/n$ when normal |
| Unbiased variance | $S^2 = W/(n-1)$ |
| Min-MSE variance, normal | $W/(n+1)$, MSE $2\sigma^4/(n+1)$ |
| Gamma moments | $\hat\beta = \hat\sigma^2/\bar x$, $\hat\alpha = \bar x^2/\hat\sigma^2$ |

Note:
This table is the reference card. Point out that the median's variance formula is general: it gives pi over 2 for the normal and the whole comparison table for other shapes. The gamma estimators use the divide-by-n variance.

### Which estimator when? {#which-estimator}

```mermaid
flowchart TD
  Q{"Goal?"} -->|Centre of symmetric data| T{"Heavy tails or outliers?"}
  T -->|No| M["Sample mean"]
  T -->|Yes or unsure| R["Median or trimmed mean"]
  Q -->|Variance, normal data| V{"Need unbiased?"}
  V -->|Yes| S["S², divide by n − 1"]
  V -->|No, minimise MSE| W["Divide by n + 1"]
  Q -->|Parameters of a model| MM["Method of moments, then check efficiency"]
```

Note:
Here is the practical guide. For a centre, the tails decide; if unsure, a trimmed mean is cheap insurance. For a variance, decide whether you need unbiasedness, for example because estimates will be averaged later, or the smallest error. For model parameters, the method of moments is a quick start, but check whether it is wasting information, as it did for the uniform endpoint.

### What's next {#whats-next book=s-stepping-up video=where-next}

- Next chapter: comparing guesses is not producing one
- Likelihood generates an estimator for almost any model
- Postgraduate tier: general losses, risk functions that cross, and an estimator that beats $\bar X$ everywhere in three or more dimensions

Note:
Close by pointing forward. Today we judged estimators. Next chapter, likelihood produces them, and for the uniform endpoint it produces the maximum directly. For those continuing to the postgraduate tier, squared error becomes one loss among many, and even the sample mean turns out to be beatable everywhere in three or more dimensions.
