---
title: Sampling distributions, derived
subtitle: Where the normal, chi-square, t, and F results come from
notes: |
  The school tier stated four results about samples from a normal population and proved none of them. Today we derive all four, see exactly which assumption each step spends, and measure what breaks when an assumption fails. Expect two worked examples from a machine shop and a steel mill.
---

# Introduction

Four exact results, derived for the case they were stated in: a normal population.

Note:
This section sets up a practical problem that needs all four results, recalls the tools we will use, and lays out the route.

### A machine shop question {#machine-shop book=s-a-worked-example}

- A machine cuts parts to a target of $\mu = 100$ mm, with $\sigma = 4$ mm
- A sample of $n = 16$ parts gives $\bar x = 102.1$ mm and $s = 4.6$ mm
- Is the machine off target?
- Has its spread grown beyond $\sigma^2 = 16$?

> [!KEY]
> Each question needs the exact distribution of a statistic: $\bar X$, $T$, or $S^2$.

Note:
Open with this machine, because we answer both questions at the end of the deck. The first question is about the mean, and the honest answer depends on whether we trust the specified sigma or use the sample's own s. The second is about spread. Neither can be answered without knowing how the relevant statistic varies from sample to sample. That is what we derive today.

### Four results to derive {#four-results book=s-what-you-already-know video=four-results}

For $X_1,\dots,X_n$ i.i.d. $N(\mu,\sigma^2)$, the school tier asserted the following:

| Statistic | Distribution |
|---|---|
| $\bar X$ | $N(\mu, \sigma^2/n)$ |
| $(n-1)S^2/\sigma^2$ | $\chi^2_{n-1}$ |
| $(\bar X - \mu)/(S/\sqrt n)$ | $t_{n-1}$ |
| $(S_1^2/\sigma_1^2)/(S_2^2/\sigma_2^2)$ | $F_{n_1-1,\,n_2-1}$ |

Note:
Here are the four claims. Each row is exact, not approximate, and each assumes a normal population. By the end we will have derived every row, and we will know which step uses normality and which uses only independence. Keep this table in view; the summary returns to it with the conditions attached.

### Tools you already have {#tools book=s-what-you-already-know}

- $\mathbb{E}[\bar X] = \mu$ and $\operatorname{Var}(\bar X) = \sigma^2/n$ for any i.i.d. sample
- An MGF that exists near 0 determines the distribution
- Independence: $M_{X+Y}(t) = M_X(t)M_Y(t)$
- Normal MGF: $M_X(t) = \exp(\mu t + \sigma^2 t^2/2)$

> [!QUESTION] Why MGFs and not a convolution integral?
> Independence turns a sum into a product of MGFs, so $n$ convolutions become one multiplication.

Note:
These four facts carry most of the deck. The first holds for any population with finite variance. The MGF facts let us identify a distribution by matching a formula, instead of computing an n-fold convolution. If anyone asks about distributions without an MGF, the answer is that our populations are normal, which always has one.

### The route {#roadmap}

```mermaid
flowchart LR
  A["Normal MGF"] --> B["x̄ is normal"]
  C["x̄ and S² independent"] --> D["(n − 1)S²/σ² is χ² with n − 1 df"]
  B --> E["t = Z / √(V/ν)"]
  D --> E
  D --> F["F = ratio of χ²s"]
  E --> G["Assumptions and failures"]
  F --> G
```

Note:
This is the dependency graph for today. The MGF gives the mean. Independence of x bar and S squared gives the chi-square result. The t-distribution needs both. The F-distribution needs chi-square pieces. Then we stress-test every link and finish with worked examples.

# The sample mean and the sample variance

The mean comes from one MGF calculation. The variance needs an independence fact and a decomposition.

Note:
We start with the easiest result, the exact distribution of the mean, then do the harder work on the variance.

## The exact distribution of the mean

### The MGF argument {#mean-mgf book=s-the-exact-distribution-of-the-sample-mean video=mean-by-mgf}

Independence turns the MGF of the sum into a product:

$$M_{\sum X_i}(t) = \prod_{i=1}^{n} M_{X_i}(t) = \exp\left(n\mu t + \frac{n\sigma^2 t^2}{2}\right)$$

Scaling by $1/n$ rescales the argument:

$$M_{\bar X}(t) = M_{\sum X_i}\!\left(\frac{t}{n}\right) = \exp\left(\mu t + \frac{\sigma^2 t^2}{2n}\right)$$

Note:
Two lines. Multiply n identical normal MGFs to get the MGF of the sum. Then replace t by t over n, because x bar is the sum divided by n. The result is the MGF of a normal with mean mu and variance sigma squared over n. By uniqueness of MGFs, x bar has exactly that distribution. Point out that only two facts entered: independence and the normal MGF form.

### The result, and a picture {#mean-result book=s-the-exact-distribution-of-the-sample-mean video=mean-simulated}

$$\bar X \sim N\left(\mu, \frac{\sigma^2}{n}\right)$$

```mermaid
xychart-beta
  title "N(100, 4²) vs x̄ for n = 16"
  x-axis "mm" [94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106]
  y-axis "density" 0 --> 0.45
  line [0.032, 0.046, 0.060, 0.075, 0.088, 0.097, 0.100, 0.097, 0.088, 0.075, 0.060, 0.046, 0.032]
  line [0.000, 0.000, 0.000, 0.004, 0.054, 0.242, 0.399, 0.242, 0.054, 0.004, 0.000, 0.000, 0.000]
```

> [!QUESTION] Where exactly did normality enter?
> Only in the MGF's form. A non-normal population has a different MGF, and the conclusion stops there.

Note:
For our machine, sigma is four and n is sixteen, so x bar has standard deviation one. The flat curve is a single part; the tall curve is the average of sixteen. The centre and variance would be the same for any population. What normality buys is the exact normal shape, for every n, not only large n.

## Independence and the chi-square

### Why x̄ and S² are independent {#independence book=s-independence-of-the-sample-mean-and-the-sample-variance video=independence}

- The deviation vector $(X_1 - \bar X, \dots, X_n - \bar X)$ lies in $\{v : \sum_i v_i = 0\}$
- That hyperplane is orthogonal to $(1,\dots,1)$, the direction $\bar X$ uses
- For a normal sample, coordinates along orthogonal directions are independent
- $S^2$ is built from the deviations only, so it is independent of $\bar X$

> [!QUESTION] Does this hold for any population?
> No. In general $\operatorname{Cov}(\bar X, S^2) = \mu_3/n$, so any skewed population makes them correlated.

Note:
This is the fact the school tier used silently. The picture: x bar lives along the all-ones direction, and the deviations live in the perpendicular hyperplane. A normal vector has independent coordinates along any orthogonal axes, so the two are independent. The covariance formula, with mu three the third central moment, shows how this fails: for exponential data, samples with a large mean tend to have a large spread. The next slide turns the picture into a proof.

### The Helmert rotation makes it a proof {#helmert book=d-the-helmert-transformation-proves-both-facts-at-once}

Let $Z_i = (X_i - \mu)/\sigma$ and $\mathbf Y = H\mathbf Z$, with $H$ orthogonal and first row $(1,\dots,1)/\sqrt n$.

- The density of $\mathbf Z$ depends only on $\lVert \mathbf z \rVert$, so $Y_1,\dots,Y_n$ are i.i.d. $N(0,1)$
- $Y_1 = \sqrt n(\bar X - \mu)/\sigma$
- Length is preserved, so the rest carry the variance:

$$\sum_{k=2}^n Y_k^2 = \frac{(n-1)S^2}{\sigma^2}$$

Note:
The Helmert matrix is one explicit orthogonal matrix whose first row averages. Because the standard normal density depends only on length, rotating it gives back independent standard normals. The first coordinate is the standardised mean. The remaining n minus one coordinates carry the sum of squared deviations. Two conclusions follow at once: S squared is independent of x bar, and it is a sum of n minus one squared standard normals. Normality was used in exactly one place: the density depends only on length.

### The chi-square family {#chi-square book=d-the-chi-square-family-from-a-single-squared-normal video=chi-square}

$\chi^2_k$ is the distribution of a sum of $k$ squared independent standard normals. From $V = Z^2$ and MGFs:

$$f_{\chi^2_k}(v) = \frac{v^{k/2-1}e^{-v/2}}{2^{k/2}\,\Gamma(k/2)}, \qquad v > 0$$

- Mean $k$, variance $2k$
- Each $Z^2$ has mean 1 and variance $3 - 1 = 2$

> [!QUESTION] Is $S^2$ unbiased only for normal data?
> No. $\mathbb{E}[S^2] = \sigma^2$ for any finite-variance population. The formula $\operatorname{Var}(S^2) = 2\sigma^4/(n-1)$ is the normal-only part.

Note:
The density of one squared normal comes from differentiating two Phi of root v minus one; it is a Gamma with shape one half and scale two. Multiplying MGFs gives the Gamma with shape k over two. The mean and variance come from each squared normal contributing one and two. Separate the two consequences for S squared: unbiasedness needs only independence, while the variance formula needs normality. For a general population an excess-kurtosis term appears.

### Splitting the sum of squares {#split-sum book=s-from-a-sum-of-squares-to-the-chi-square-distribution video=split-sum}

$$\sum_{i=1}^{n} (X_i - \mu)^2 = \sum_{i=1}^{n} (X_i - \bar X)^2 + n(\bar X - \mu)^2$$

Divide by $\sigma^2$:

$$\underbrace{\sum_{i=1}^{n} Z_i^2}_{\chi^2_n} = \underbrace{\frac{(n-1)S^2}{\sigma^2}}_{\text{unknown}} + \underbrace{\left(\frac{\bar X - \mu}{\sigma/\sqrt n}\right)^2}_{\chi^2_1}$$

Note:
Here is a second route, without the Helmert matrix. Add and subtract x bar inside each squared deviation; the cross term vanishes because deviations sum to zero. After dividing by sigma squared, the left side is chi-square with n degrees of freedom, and the last term is a single squared standard normal. The middle term is what we want. Because the two right-hand terms are independent, their MGFs multiply, and we can solve for the unknown one.

### Solving for the unknown piece {#lost-degree book=s-from-a-sum-of-squares-to-the-chi-square-distribution video=lost-degree}

$(1-2t)^{-n/2} = M_{\text{unknown}}(t)\,(1-2t)^{-1/2}$ gives $M_{\text{unknown}}(t) = (1-2t)^{-(n-1)/2}$, so

$$\frac{(n-1)S^2}{\sigma^2} \sim \chi^2_{n-1}$$

> [!QUESTION] Where did the missing degree of freedom go?
> To the constraint $\sum_i (X_i - \bar X) = 0$. Using $\bar X$ in place of $\mu$ fixes one direction, the one $\bar X$ itself occupies.

Note:
The chi-square MGF is one minus two t to the power minus k over two. Divide the n version by the one version and you get the n minus one version, which identifies the distribution. The lost degree of freedom has a concrete meaning: the deviations from x bar must sum to zero, so only n minus one of them are free. In the Helmert picture it is the coordinate Y one, which the sample mean uses up.

# The t and F distributions

Divide a normal by an independent chi-square, or one chi-square by another, and two more families appear.

Note:
With the chi-square result in hand, the t and F distributions are short constructions. We also see why t has heavy tails and why t and F are two views of one test.

## The t-distribution

### Definition, and the sample mean {#t-definition book=s-the-t-distribution video=t-definition}

$$T = \frac{Z}{\sqrt{V/\nu}}, \qquad Z \sim N(0,1), \quad V \sim \chi^2_\nu \text{ independent}$$

$$\frac{\bar X - \mu}{S/\sqrt n} = \frac{(\bar X - \mu)/(\sigma/\sqrt n)}{\sqrt{\left[(n-1)S^2/\sigma^2\right]/(n-1)}} \sim t_{n-1}$$

- Numerator: $N(0,1)$. Bracket: $\chi^2_{n-1}$
- Independent because $\bar X$ and $S^2$ are

Note:
The definition is a standard normal divided by the root of an independent chi-square over its degrees of freedom. For the sample mean, multiply top and bottom by sigma over root n and the unknown sigma cancels. The numerator is the standardised mean, the bracket is our chi-square, and they are independent by the earlier result. So the t-statistic follows t with n minus one degrees of freedom. Without the independence result this step fails.

### Why the tails are heavier {#t-tails book=s-the-t-distribution video=t-tails}

```mermaid
xychart-beta
  title "N(0, 1) vs t with 3 df"
  x-axis "value" [-4, -3, -2, -1, 0, 1, 2, 3, 4]
  y-axis "density" 0 --> 0.45
  line [0.000, 0.004, 0.054, 0.242, 0.399, 0.242, 0.054, 0.004, 0.000]
  line [0.009, 0.023, 0.068, 0.207, 0.368, 0.207, 0.068, 0.023, 0.009]
```

- A small random denominator makes $T$ large
- As $\nu \to \infty$, $V/\nu \xrightarrow{p} 1$ by the law of large numbers
- So $t_\nu \to N(0,1)$ in distribution

Note:
The flatter curve with fatter tails is t with three degrees of freedom. The mechanism: T divides a fixed normal by a fluctuating quantity, and when that quantity happens to be small, T becomes large. As the degrees of freedom grow, V over nu is an average of nu independent chi-square-one variables, so it converges to its mean of one. Dividing by something that converges to one sends t to the standard normal.

### Moments of t, and one degree of freedom {#t-moments book=d-moments-of-the-t-distribution-and-why-one-degree-of-freedom-is-cauchy}

Using $\mathbb{E}[1/V] = 1/(\nu - 2)$ for $\nu > 2$:

$$\mathbb E[T] = 0 \ (\nu > 1), \qquad \operatorname{Var}(T) = \frac{\nu}{\nu - 2} \ (\nu > 2)$$

- $\nu = 5$: 1.67. $\nu = 10$: 1.25. $\nu = 30$: about 1.07
- $\nu = 1$: $T = Z/|Z'|$, the standard Cauchy, with no mean

> [!QUESTION] Why is the 2.5% critical value 12.706 for a sample of two?
> One degree of freedom gives a Cauchy distribution, whose tails are so heavy it has no mean.

Note:
Independence splits the second moment into the expectation of Z squared times nu times the expectation of one over V, which is a Gamma integral equal to one over nu minus two. The variance above one measures how much uncertainty the estimate S adds. At one degree of freedom, V is a single squared normal, and T becomes a ratio of independent normals, the Cauchy. That explains the huge critical value people meet in a two-observation t-table.

## The F-distribution

### Definition, and comparing two spreads {#f-definition book=s-the-f-distribution-and-its-link-to-t video=f-distribution}

$$F = \frac{U/d_1}{V/d_2}, \qquad U \sim \chi^2_{d_1}, \quad V \sim \chi^2_{d_2} \text{ independent}$$

For independent normal samples of sizes $n_1$ and $n_2$:

$$\frac{S_1^2/\sigma_1^2}{S_2^2/\sigma_2^2} \sim F_{n_1-1,\,n_2-1}$$

- Each $(n_i-1)S_i^2/\sigma_i^2$ is $\chi^2_{n_i-1}$; the samples are independent

Note:
The F-distribution is a ratio of two independent chi-squares, each divided by its degrees of freedom. Comparing two spreads uses it directly: each scaled sample variance is chi-square, and independence between the two samples gives the ratio. Under equal variances the sigmas cancel, leaving the ratio of sample variances. We use this in the steel-rod example later.

### t squared is F {#t-squared-f book=s-the-f-distribution-and-its-link-to-t}

$$T^2 = \frac{Z^2}{V/\nu} = \frac{Z^2/1}{V/\nu} \sim F_{1,\nu}$$

- $Z^2 \sim \chi^2_1$, independent of $V$
- Every two-sided t-test is an F-test on the squared scale

> [!QUESTION] So do I need separate t and F tables?
> For a two-sided test of one mean, no; $t_{\nu,0.025}^2 = F_{1,\nu,0.05}$. F earns its place with several groups or two variances.

Note:
Square the t-statistic and you get a chi-square-one over an independent chi-square-nu scaled by nu, which is exactly F with one and nu degrees of freedom. So the two families are not separate inventions. A two-sided t-test and the corresponding F-test give the same p-value. The F-distribution becomes indispensable when there are more than two groups, which arrives with analysis of variance later in the course.

# Assumptions, and what breaks

Every result so far used normality, independence, or both. Here is what survives without them.

Note:
This section is the one practitioners need most. We list the assumptions, then measure how badly each test fails when an assumption is wrong.

### The assumptions behind each result {#assumptions book=s-assumptions-and-when-they-fail video=assumptions}

- **Normal population.** Used by the MGF form and by the chi-square definition
- **Independent observations.** Used by the MGF product rule
- **$\bar X$ independent of $S^2$.** True for normal data; fails in general
- **Independent samples for F.** Matched pairs need a paired analysis
- **Finite variance.** Needed for $S^2$ to estimate anything

Note:
Read these as a checklist before using any of the four results. Normality is the big one, and the next slides quantify it. Independence matters as much: correlated observations break the product rule, and none of the derived distributions apply. The independence of x bar and S squared is special to normal data, which is why the t-distribution is a normal-theory result rather than a general recipe for unknown sigma.

### What survives without normality {#what-survives book=d-what-normality-buys-assumption-by-assumption}

| Result | Without normality |
|---|---|
| $\mathbb{E}[\bar X] = \mu$, $\operatorname{Var}(\bar X) = \sigma^2/n$ | Survives |
| $\bar X$ exactly normal | Fails: exponential data give a Gamma |
| $\bar X$ independent of $S^2$ | Fails when $\mu_3 \ne 0$ |
| t-test for a mean | Fairly robust if symmetric; fails if skewed |
| Chi-square test for a variance | Fails, even for large $n$ |

Note:
This is the slide to remember from the assumptions section. The centre and variance of x bar survive everything with independence and finite variance. The exact normal shape does not: for exponential data, x bar is Gamma distributed for every n. The t-test degrades gracefully for symmetric data and badly for skewed data. The variance test does not degrade gracefully at all, as the next slide shows.

### Measured: actual size of nominal 5% tests {#robustness book=d-what-normality-buys-assumption-by-assumption}

```mermaid
xychart-beta
  title "Rejection rate of a true null, in %"
  x-axis ["t, uniform, n=10", "t, exponential, n=10", "χ², normal, n=30", "χ², exponential, n=30"]
  y-axis "percent" 0 --> 30
  bar [5.4, 9.9, 5.1, 28.1]
```

Exponential t-test: about 9.5% in the lower tail and 0.4% in the upper.

> [!QUESTION] Won't a bigger sample fix the variance test?
> No. Its size tends to about 33% for exponential data, because it keeps using the wrong variance.

Note:
These are simulation results for nominal five percent tests. With uniform data the t-test is close to nominal. With exponential data it rejects about ten percent of the time, and lopsidedly, because a low sample mean tends to come with a small S. The chi-square variance test is far worse: with exponential data and thirty observations it rejects a true null over a quarter of the time. More data makes it worse, since the true variance of the statistic involves the kurtosis, which normal theory ignores.

# Worked examples

The machine shop from the introduction, then two steel-rod production lines.

Note:
We finish the content with numbers. First we answer the two machine-shop questions, then compare two production lines with the F and pooled t tools.

## The machine shop

### Testing the mean: Z or T? {#machine-mean book=s-a-worked-example video=worked-example}

$\sigma = 4$ treated as known:

$$Z = \frac{102.1 - 100}{4/\sqrt{16}} = 2.1$$

$\sigma$ unknown, estimated by $s = 4.6$:

$$T = \frac{102.1 - 100}{4.6/\sqrt{16}} = \frac{2.1}{1.15} \approx 1.83, \quad \text{against } t_{15}$$

> [!QUESTION] Why do the two answers differ?
> $T$ uses the larger $s$ and the heavier-tailed $t_{15}$. The two-sided p-values are about 0.036 for $Z$ and 0.087 for $T$.

Note:
Same data, two statistics. If we trust the specified sigma of four, the standard error is one and Z is 2.1. If we use the sample's own s of 4.6, the standard error is 1.15 and T is about 1.83, which we compare with t on fifteen degrees of freedom. The t-statistic accounts for the sampling variability of S. Which one is right depends on whether sigma is genuinely known, a judgement the analyst must make before looking at the data.

### Checking the spread {#machine-spread book=s-a-worked-example}

$$\frac{(n-1)s^2}{\sigma^2} = \frac{15 \times 4.6^2}{16} \approx 19.84, \quad \text{against } \chi^2_{15}$$

```mermaid
xychart-beta
  title "Chi-square with 15 df"
  x-axis "value" [0, 2.5, 5, 7.5, 10, 12.5, 15, 17.5, 20, 22.5, 25, 27.5, 30, 32.5, 35, 37.5, 40]
  y-axis "density" 0 --> 0.08
  line [0.0000, 0.0003, 0.0085, 0.0338, 0.0629, 0.0769, 0.0720, 0.0562, 0.0384, 0.0236, 0.0134, 0.0071, 0.0036, 0.0017, 0.0008, 0.0004, 0.0002]
```

Upper-tail probability about 0.18: well inside the usual range.

Note:
To test whether sigma squared is still sixteen, scale the sample variance: fifteen times 4.6 squared over sixteen is about 19.84. On the chart, 19.84 sits on the right shoulder of the chi-square with fifteen degrees of freedom, not in the tail; the upper-tail probability is about 0.18. So the spread looks consistent with the specification. The mean is less clear-cut: with sigma estimated, T gives p about 0.087, but if sigma really is known, Z gives p about 0.036, borderline at the five percent level. Remember, from the robustness slide, that this variance test leans hard on normality.

## Two production lines

### Are the spreads different? {#lines-f book=d-an-extended-example-comparing-two-production-lines}

- Line A: $n_1 = 12$, $\bar x_1 = 50.8$ mm, $s_1 = 1.9$ mm
- Line B: $n_2 = 10$, $\bar x_2 = 49.1$ mm, $s_2 = 2.4$ mm

$$F = \frac{1.9^2}{2.4^2} = \frac{3.61}{5.76} \approx 0.627, \quad \text{against } F_{11,9}$$

- Central 95% of $F_{11,9}$: about 0.279 to 3.912
- Two-sided p-value about 0.46: no reason to doubt equal variances

Note:
Two lines cut steel rods to a nominal fifty millimetres. Rod lengths are taken to be normal and the samples independent. Under equal variances, the ratio of sample variances follows F with eleven and nine degrees of freedom. The observed 0.627 sits comfortably inside the central ninety-five percent, so we proceed as if the variances are equal. Remind the audience that this F-test is as sensitive to non-normality as the chi-square test.

### Comparing the means {#lines-t book=d-an-extended-example-comparing-two-production-lines}

$$s_p^2 = \frac{11(3.61) + 9(5.76)}{20} = 4.5775, \qquad \operatorname{SE} = s_p\sqrt{\tfrac{1}{12} + \tfrac{1}{10}} \approx 0.916$$

- $T = 1.7/0.916 \approx 1.856$ on 20 degrees of freedom; p about 0.078
- 95% interval for $\mu_1 - \mu_2$: about $-0.21$ to $3.61$ mm
- Welch check: $T \approx 1.815$, about 17.05 df, p about 0.087

> [!QUESTION] Pooled or Welch: which should I report?
> Here they agree. Welch does not assume equal variances, so it is the safer choice when the spreads may differ.

Note:
Pool the variances, weighting each by its degrees of freedom; under normality twenty times the pooled variance over sigma squared is chi-square with twenty degrees of freedom, because degrees of freedom add across independent samples. The t-statistic is about 1.86, and the interval for the difference contains zero, but barely. Its width says the data cannot separate no difference from a difference of over three millimetres. Welch's version agrees closely here, which is reassuring.

# Summary

The four results with their conditions, a guide to choosing, and what the next chapter answers.

Note:
Four closing slides: the key ideas, the constructions to remember, a decision guide, and the bridge to large samples.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- The MGF shows $\bar X \sim N(\mu, \sigma^2/n)$ exactly, for normal data
- A rotation shows $\bar X$ and $S^2$ are independent, and $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$
- $t$ is a normal over an independent root chi-square; $F$ is a ratio of chi-squares
- The lost degree of freedom is the constraint $\sum_i (X_i - \bar X) = 0$
- Normality is spent at every step; the variance tests suffer most without it

Note:
Each bullet is one derivation from today. Stress the last one, because it is the practical message: these are exact normal-theory results, and the t-test for a mean degrades gracefully without normality while the tests for variances do not. The postgraduate tier replaces our argument with Cochran's theorem, which generates all of this from one geometric statement.

### Constructions to remember {#constructions book=s-the-f-distribution-and-its-link-to-t}

| Family | Built from | Mean |
|---|---|---|
| $\chi^2_k$ | $Z_1^2 + \dots + Z_k^2$ | $k$ |
| $t_\nu$ | $Z/\sqrt{V/\nu}$ | 0, for $\nu > 1$ |
| $F_{d_1,d_2}$ | $(U/d_1)/(V/d_2)$ | $d_2/(d_2-2)$, for $d_2 > 2$ |

> [!TIP]
> $T^2 \sim F_{1,\nu}$, so a two-sided t-test and its F-test agree.

Note:
If you remember the constructions, you can rebuild every formula. Chi-square is a sum of squared standard normals. The t is a standard normal over the root of an independent chi-square per degree of freedom. The F is a ratio of independent chi-squares per degree of freedom. All components must be independent, and that is where the normal assumption does its work.

### Which tool when {#which-when}

```mermaid
flowchart TD
  A["What is the question?"] --> M["One mean"]
  A --> V["One variance"]
  A --> W["Two variances"]
  A --> D["Two means"]
  M --> K["σ known: Z"]
  M --> U["σ unknown: t with n − 1 df"]
  V --> C["χ² with n − 1 df"]
  W --> F["F with n₁ − 1, n₂ − 1 df"]
  D --> P["Pooled t or Welch"]
```

Note:
This is the decision guide for the four results. A single mean uses Z or t depending on whether sigma is known. A single variance uses chi-square. Two variances use F. Two means use the pooled t when variances look equal, or Welch otherwise. Every branch carries the normal assumption; the variance branches carry it most heavily.

### What comes next {#whats-next book=s-stepping-up}

- Every exact result today assumed a normal population
- Yet the t-interval works well for many non-normal data sets
- And the variance test does not, however large $n$ gets
- Next chapter, **Large samples**: the theorem that explains both

> [!QUESTION] Is there a version of all this for any population?
> Not an exact one. The next chapter gives large-sample approximations, and later chapters give the bootstrap and rank methods.

Note:
Close on the puzzle the robustness slide raised. Why does the t-test recover for skewed data as n grows, while the variance test never does? The answer is a theorem about large samples, the central limit theorem, together with the delta method, which produces the kurtosis factor we saw. That is the next chapter. Invite questions.
