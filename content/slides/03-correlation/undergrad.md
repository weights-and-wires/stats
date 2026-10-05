---
title: Correlation
subtitle: Covariance, the bound on ρ, and what a sample r can tell you
notes: |
  Last time correlation was a ratio of sums from a table. Today we treat X and Y as random variables, which lets us prove the properties we only asserted: why ρ has no units, why it can't exceed 1 in size, what it misses, and how much to trust an r computed from a small sample.
---

# Introduction

From a table of numbers to random variables.

Note:
The introduction frames two questions that a table of numbers cannot answer, recaps the tools we need, and lays out the route.

### Two questions a table can't answer {#hook}

- You found $r \approx 0.987$ from eight students. How much should you trust it?
- Your survey scores correlate 0.42 with performance. Is the true link stronger?
- A fixed list of numbers has nothing to prove beyond its arithmetic
- Treat $X$ and $Y$ as random variables, and correlation gains properties you can derive

> [!KEY]
> Correlation becomes a property of a joint distribution; $r$ is an estimate of it.

Note:
Open with the two practical questions. The first is about precision: eight data points can't pin down a population correlation. The second is about measurement: noisy measures hide strong relationships. Neither question makes sense for a fixed table, because a table has no population behind it. Moving to random variables is what makes both answerable.

### What you already know {#what-you-know video=known book=s-what-you-already-know}

- Linearity: $\mathbb{E}[aX + bY] = a\mathbb{E}[X] + b\mathbb{E}[Y]$
- $\operatorname{Var}(X) = \mathbb{E}[(X-\mu_X)^2]$ and $\operatorname{Var}(aX+b) = a^2\operatorname{Var}(X)$
- Independent $X, Y$: $\mathbb{E}[XY] = \mathbb{E}[X]\mathbb{E}[Y]$
- A random sample: $n$ independent draws from one distribution

Note:
Four facts carry the whole session. Linearity of expectation does most of the algebra. The variance of a linear transformation explains why correlation ignores units. The product rule for independent variables gives us the first link between independence and correlation. And the idea of a random sample is what turns r into a random variable with its own spread.

### The road ahead {#roadmap}

```mermaid
flowchart LR
  A["Covariance"] --> B["Correlation ρ"]
  B --> C["Bound: −1 ≤ ρ ≤ 1"]
  C --> D["What ρ misses"]
  D --> E["Sample r and Fisher's z"]
  E --> F["Assumptions"]
```

Note:
We define covariance, fix its units problem to get rho, prove the bound, then look at what rho misses, including measurement error. The second half turns to data: the sample r is itself random, and Fisher's z transformation turns it into a confidence interval. We finish with the assumptions behind each step.

# Covariance and correlation

Note:
We define covariance, see why its units make it a poor measure of strength, and divide them away to get the correlation coefficient.

### Covariance: the same side of the mean {#covariance video=covariance book=s-covariance-and-the-correlation-coefficient}

$$\operatorname{Cov}(X,Y) = \mathbb{E}\big[(X-\mu_X)(Y-\mu_Y)\big] = \mathbb{E}[XY] - \mu_X\mu_Y$$

- Positive: $X$ and $Y$ tend to sit on the same side of their means
- Negative: they tend to sit on opposite sides
- The second form follows by expanding the product and using linearity

> [!QUESTION] Why keep two forms?
> The first explains the meaning; the second is quicker to compute and to manipulate in proofs.

Note:
This is the population version of the school tier's vote. Each outcome contributes the product of its two deviations, weighted by its probability. Expanding the product gives four terms, and linearity of expectation collapses them to the expectation of XY minus the product of the means. Both forms are worth knowing. Next, the defect that makes covariance a poor measure of strength.

### Covariance has units; correlation does not {#units video=units book=s-covariance-and-the-correlation-coefficient}

Height and weight with $\sigma_H = 0.08$ m, $\sigma_W = 8$ kg, correlation 0.6:

| Quantity | Height in metres | Height in centimetres |
|---|---|---|
| $\sigma_H$ | 0.08 | 8 |
| $\operatorname{Cov}(H, W)$ | 0.384 | 38.4 |
| Correlation | 0.6 | 0.6 |

Same data, same picture, covariance 100 times larger.

Note:
Take height and weight. In metres, the covariance is zero point three eight four metre-kilograms. Switch height to centimetres and nothing about the relationship changes, yet the covariance becomes thirty-eight point four. A measure of strength shouldn't depend on the ruler. Dividing by both standard deviations removes the units, and that is the correlation coefficient.

### The correlation coefficient {#rho book=s-covariance-and-the-correlation-coefficient}

$$\rho = \operatorname{Corr}(X,Y) = \frac{\operatorname{Cov}(X,Y)}{\sigma_X \sigma_Y}$$

- Shift either variable by a constant: $\rho$ is unchanged
- Rescale either by a positive constant: $\rho$ is unchanged
- Last session asserted this property for $r$

> [!QUESTION] What if I rescale by a negative constant?
> The covariance changes sign and the standard deviation doesn't, so $\rho$ flips sign and keeps its size.

Note:
Show the invariance quickly: shifting X doesn't change its deviations, and multiplying X by a positive constant c multiplies both the covariance and sigma X by c, which cancels. A negative constant flips the sign, because standard deviations are always positive. Before the bound, one place covariance earns its keep on its own.

### Covariance in the variance of a sum {#var-sum book=s-covariance-and-the-correlation-coefficient}

$$\operatorname{Var}(X+Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\operatorname{Cov}(X,Y)$$

```mermaid
xychart-beta
  title "SD of X + Y when σX = σY = 10"
  x-axis "Correlation" ["−0.5", "0", "0.5"]
  y-axis "SD of the sum" 0 --> 20
  bar [10, 14.1, 17.3]
```

Note:
Expand the square of the sum of the two deviations and take expectations: no independence needed. Independence only makes the covariance term vanish. The chart shows two quantities, each with standard deviation ten. With correlation half, the sum has standard deviation about seventeen point three; uncorrelated, about fourteen point one; with correlation minus a half, ten. This is diversification in a portfolio, or crop choice on a farm, in one formula.

# Why correlation cannot exceed 1

Note:
The school tier stated that r lies between minus one and one. Here is the proof, and it rests on one quadratic that can never go negative.

### A quadratic that never goes negative {#quadratic video=quadratic book=s-why-correlation-cannot-exceed-1-in-size}

For any $U, V$ with finite variance and any real $t$:

$$0 \le \mathbb{E}[(U + tV)^2] = \mathbb{E}[U^2] + 2t\,\mathbb{E}[UV] + t^2\mathbb{E}[V^2]$$

A quadratic in $t$ that never goes negative has at most one real root, so its discriminant is at most 0:

$$\big(\mathbb{E}[UV]\big)^2 \le \mathbb{E}[U^2]\,\mathbb{E}[V^2]$$

Note:
The trick is to pick something that cannot be negative, the expected square of U plus t V, and expand it. As a function of t it is a parabola that stays on or above the axis. A parabola like that can touch the axis at most once, so its discriminant, four times the squared middle coefficient minus four times the product of the outer two, is at most zero. That rearranges to the Cauchy-Schwarz inequality.

### From Cauchy-Schwarz to the bound on ρ {#bound video=bound book=s-why-correlation-cannot-exceed-1-in-size}

- Set $U = X - \mu_X$ and $V = Y - \mu_Y$
- Cauchy-Schwarz becomes $\operatorname{Cov}(X,Y)^2 \le \operatorname{Var}(X)\operatorname{Var}(Y)$
- Divide by both variances: $\rho^2 \le 1$, so $-1 \le \rho \le 1$

> [!QUESTION] Does the sample r obey the same bound?
> Yes. The same argument with sums in place of expectations gives $|r| \le 1$ for any dataset.

Note:
Substitute the centred variables. The middle coefficient becomes the covariance, the outer ones become the variances, and dividing through gives rho squared at most one. Nothing about normality or any particular distribution was used; only finite variance. The same algebra works for the sample, so the school tier's claim about r is proved too. Next: when is the bound reached?

### When the bound is reached {#exactly-one video=exactly-one book=s-when-correlation-is-exactly-pm-1}

```mermaid
xychart-beta
  title "Standardised: 1 + 2ρt + t², for ρ = 0, 0.6, 1"
  x-axis "t" [-2, -1.75, -1.5, -1.25, -1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1]
  y-axis "Value" 0 --> 5
  line [5, 4.06, 3.25, 2.56, 2, 1.56, 1.25, 1.06, 1, 1.06, 1.25, 1.56, 2]
  line [2.6, 1.96, 1.45, 1.06, 0.8, 0.66, 0.65, 0.76, 1, 1.36, 1.85, 2.46, 3.2]
  line [1, 0.56, 0.25, 0.06, 0, 0.06, 0.25, 0.56, 1, 1.56, 2.25, 3.06, 4]
```

At $\rho = 1$ the curve touches 0 at $t_0 = -1$.

Note:
For standardised variables the quadratic is one plus two rho t plus t squared. At rho zero its lowest point sits at one. At zero point six it sinks to zero point six four. At rho equal to one it touches zero, at t equal to minus one. Touching zero means the expected square of U plus t nought V is zero, so U plus t nought V is zero with probability one. That is the next slide.

### A correlation of 1 is a perfect line {#perfect-line book=s-when-correlation-is-exactly-pm-1}

$|\rho| = 1$ exactly when, for some constant $c \ne 0$,

$$Y - \mu_Y = c(X - \mu_X) \quad \text{with probability 1}$$

- $Y = a + cX$ almost surely: an affine function of $X$
- $c > 0$ when $\rho = 1$, $c < 0$ when $\rho = -1$

> [!QUESTION] Is ρ = 0.99 "nearly" a perfect line?
> It is a tight linear trend, but the bound is reached only by an exact line. Strong is not perfect.

Note:
Translate the repeated root back into X and Y: Y minus its mean is a fixed multiple of X minus its mean, with probability one. So a correlation of exactly one in size is not a strong linear relationship; it is a perfectly linear one, every point on a single line. The sign of the constant matches the sign of rho. That closes the bound. Next, what rho cannot see.

# What correlation misses

Note:
Correlation captures one kind of dependence, the linear kind. This section shows what it misses, and how measurement error distorts what it does capture.

## Independence and dependence

### Independence implies zero correlation {#independence book=s-independence-dependence-and-what-correlation-misses}

```mermaid
flowchart LR
  I["X and Y independent"] -->|"always"| Z["ρ = 0"]
  Z -->|"not in general"| I2["X and Y independent"]
```

If $X$ and $Y$ are independent, $\mathbb{E}[XY] = \mathbb{E}[X]\mathbb{E}[Y]$, so $\operatorname{Cov}(X,Y) = 0$.

Note:
One direction is immediate from the product rule for independent variables: the covariance is zero, so rho is zero. The converse fails, and the counterexample on the next slide is worth carrying with you into every meeting where someone says two metrics are uncorrelated, so they're unrelated.

### Zero correlation, total dependence {#x-squared video=x-squared book=s-independence-dependence-and-what-correlation-misses}

Let $X \sim N(0,1)$ and $Y = X^2$. Odd moments of $N(0,1)$ vanish by symmetry:

$$\operatorname{Cov}(X,Y) = \mathbb{E}[X^3] - \mathbb{E}[X]\,\mathbb{E}[X^2] = 0 - 0 = 0$$

- So $\rho = 0$, yet $Y$ is a deterministic function of $X$
- The strongest dependence there is, entirely curved

> [!QUESTION] So is ρ useless for curved relationships?
> It measures the linear part only. Plot the data before reading ρ = 0 as "unrelated".

Note:
Use the second form of the covariance. The expectation of X cubed is zero because a point at x and its mirror at minus x cancel. The mean of X is zero too. So the covariance is zero, and so is rho. Yet knowing X tells you Y exactly. Correlation sees only the linear part of a relationship, and this one has none. Next, a failure of a different kind: noise.

## Attenuation from measurement error

### Measuring X with noise {#attenuation-setup video=attenuation book=s-attenuation-from-measurement-error}

You observe $X' = X + e$, with $\mathbb{E}[e] = 0$, $\operatorname{Var}(e) = \sigma_e^2$, and $e$ independent of $X$ and $Y$.

- $e$ independent of $Y$: $\operatorname{Cov}(X', Y) = \operatorname{Cov}(X, Y)$
- $e$ independent of $X$: $\operatorname{Var}(X') = \sigma_X^2 + \sigma_e^2$
- The numerator stays, the denominator grows

Note:
Think of a test score as a noisy measure of true ability, or a survey answer as a noisy measure of true satisfaction. Independence of the error from Y leaves the covariance unchanged. Independence from X adds the error's variance to X's variance. So the numerator of the correlation stays put while the denominator grows. Here is the result.

### Measurement error shrinks correlation {#attenuation book=s-attenuation-from-measurement-error}

$$\rho_{X'Y} = \rho_{XY} \cdot \frac{\sigma_X}{\sqrt{\sigma_X^2 + \sigma_e^2}}$$

```mermaid
xychart-beta
  title "Observed correlation when the true ρ is 0.6"
  x-axis "Noise ratio σe² / σX²" [0, 0.25, 0.5, 1, 1.5, 2, 3]
  y-axis "Observed ρ" 0 --> 0.7
  line [0.6, 0.537, 0.49, 0.424, 0.379, 0.346, 0.3]
```

Note:
The multiplier is always below one, so measurement error always shrinks the observed correlation towards zero, never away from it. When the error variance equals the variance of X, a true zero point six is seen as about zero point four two. This is attenuation. A weak observed correlation can still be consistent with a strong true relationship measured badly, which answers the survey question from the introduction.

### Can I undo attenuation? {#disattenuation book=d-three-failures-worked-through}

If both measures are noisy, with reliabilities $\lambda_X, \lambda_Y$ (fraction of variance that is signal):

$$\rho_{X'Y'} = \rho_{XY}\sqrt{\lambda_X\lambda_Y}$$

- Reliabilities 0.7 and 0.8, observed 0.42: corrected $0.42/\sqrt{0.56} \approx 0.56$
- Only as good as the reliability estimates

> [!WARNING]
> A corrected value above 1 signals bad inputs, not a discovery.

Note:
Spearman proposed inverting the formula in 1904: divide the observed correlation by the square root of the product of the reliabilities. With reliabilities zero point seven and zero point eight, an observed zero point four two corrects to about zero point five six. The catch is that reliabilities are estimated too. Underestimate them and the corrected value can pass one, which tells you something in the inputs is wrong.

# The sample r and Fisher's z

Note:
So far rho has been a property of a distribution. With data we only have r, and r is itself a random variable. This section measures how much it wobbles and how to build an interval for rho.

### The sample r is a random variable {#r-wobbles video=r-wobbles book=s-the-sample-correlation-coefficient-and-fisher-s-z}

```mermaid
xychart-beta
  title "Simulated density of r, n = 10: ρ = 0 and ρ = 0.8"
  x-axis "r" [-0.95, -0.85, -0.75, -0.65, -0.55, -0.45, -0.35, -0.25, -0.15, -0.05, 0.05, 0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.85, 0.95]
  y-axis "Density" 0 --> 4
  line [0, 0.03, 0.09, 0.22, 0.37, 0.56, 0.74, 0.89, 1.02, 1.07, 1.08, 1.02, 0.9, 0.75, 0.54, 0.37, 0.21, 0.1, 0.02, 0]
  line [0, 0, 0, 0, 0, 0, 0, 0, 0, 0.01, 0.02, 0.03, 0.06, 0.12, 0.26, 0.53, 1.13, 2.26, 3.71, 1.87]
```

Spread and shape both depend on the unknown $\rho$.

Note:
These curves come from two hundred thousand simulated samples of ten pairs from a bivariate normal. At rho zero, r spreads widely and symmetrically, with standard deviation about zero point three three. At rho zero point eight, the spread shrinks to about zero point one five and the shape is skewed, with a long tail to the left. Because both depend on the rho you are trying to estimate, a direct interval is awkward.

### Fisher's z steadies the spread {#fisher-z video=fisher-z book=s-the-sample-correlation-coefficient-and-fisher-s-z}

$$z = \operatorname{arctanh}(r) = \tfrac{1}{2}\ln\!\left(\tfrac{1+r}{1-r}\right)$$

- For data close to bivariate normal, $z$ is approximately normal
- Mean near $\operatorname{arctanh}(\rho)$, variance $1/(n-3)$, free of $\rho$
- Build the interval on the $z$ scale, map the ends back with $\tanh$

> [!QUESTION] Where does the transform come from?
> It is the function whose derivative cancels the $\rho$-dependence of r's variance, the delta method of a later chapter.

Note:
The transform stretches the scale near plus and minus one, where r bunches up, and leaves it nearly unchanged near zero. In the simulation with n equal to ten, the standard deviation of z is close to zero point three eight at both values of rho, matching one over the square root of seven, about zero point three seven eight. A normal quantity with known variance is exactly what the usual plus-or-minus one point nine six recipe needs.

### How precise is r = 0.987 with eight students? {#worked-example video=worked-example book=s-a-worked-example}

Reuse last session's eight students: $r \approx 0.987$, $n = 8$.

1. $z = \operatorname{arctanh}(0.987) \approx 2.53$
2. Standard error $1/\sqrt{8-3} \approx 0.447$
3. 95% interval for $z$: $2.53 \pm 1.96 \times 0.447 = (1.66,\ 3.41)$
4. Map back with $\tanh$: $\rho \in (0.93,\ 0.998)$

Note:
Walk through the four steps. The inverse hyperbolic tangent of zero point nine eight seven is about two point five three. The standard error is one over root five, about zero point four four seven. The interval on the z scale runs from about one point six six to three point four one. Mapping both ends back gives about zero point nine three to zero point nine nine eight. Here is the same thing in code.

### The interval in code {#worked-code book=s-a-worked-example}

```python
import numpy as np
x = np.array([4, 6, 8, 5, 7, 9, 3, 6])
y = np.array([20, 28, 32, 22, 30, 35, 15, 26])
r = np.corrcoef(x, y)[0, 1]                 # 0.987
z, se = np.arctanh(r), 1 / np.sqrt(len(x) - 3)
print(np.tanh(z - 1.96 * se), np.tanh(z + 1.96 * se))  # 0.93 0.998
```

> [!QUESTION] Why is the interval lopsided around 0.987?
> It is symmetric on the z scale. The $\tanh$ map squeezes the upper end against 1.

Note:
The code reproduces the hand calculation in a few lines. Stress the interpretation: even a correlation this close to one carries real uncertainty with eight pairs. The data fix the direction and rough size of the relationship, not its exact value. The asymmetry is a feature: r can't pass one, so the interval can't either.

### Is the correlation significant at all? {#t-test book=d-testing-whether-the-population-correlation-is-zero}

Under bivariate normality and $H_0: \rho = 0$, $T = r\sqrt{n-2}/\sqrt{1-r^2}$ follows $t_{n-2}$.

```mermaid
xychart-beta
  title "Smallest r significant at the 5% level"
  x-axis "n" [5, 8, 10, 20, 30, 50, 100]
  y-axis "Critical r" 0 --> 1
  bar [0.878, 0.707, 0.632, 0.444, 0.361, 0.279, 0.197]
```

Note:
For the eight students, T is about fifteen point three on six degrees of freedom, a p-value around five in a million. The chart inverts the test: with five pairs you need r above zero point eight eight to reach significance; with a hundred, zero point two is enough. Significance and strength are different questions, and small samples throw up large correlations by chance more often than intuition suggests.

# Assumptions and when they fail

Note:
Every result today rested on an assumption. This section lists them and says what happens when each one breaks.

### Moments and linearity {#assumptions-1 video=assumptions book=s-assumptions-and-when-they-fail}

- **Finite variance.** For heavy tails such as the Cauchy, $\rho$ doesn't exist and $r$ never settles
- **Linearity only.** $\rho = 0$ never rules out a strong curve
- **Fisher's z needs near-normal data.** Otherwise, or with small $n$, the interval can undercover

> [!QUESTION] How do I check for heavy tails in practice?
> Plot the data and look for a few points far from the rest; compare $r$ with and without them.

Note:
The first three assumptions. Finite variance is easy to forget: with heavy-tailed data the population correlation doesn't exist, so r has nothing to settle towards. Linearity we saw with X squared. Fisher's z relies on approximate bivariate normality, so treat its interval as approximate with skewed or small samples.

### Noise and sampling {#assumptions-2 book=s-assumptions-and-when-they-fail}

- **Independent measurement error.** If the error correlates with $Y$ or with true $X$, $r$ can move either way
- **$r$ is random.** With small $n$, $r$ can sit far from $\rho$ even with every calculation correct
- **Uncorrelated is not independent.** With $Y = Xe$, a nominal 5% test of $\rho = 0$ rejects about 26% of the time

Note:
The attenuation formula assumed the error was independent of everything else; if not, the bias can go in either direction. Sampling variability is the reason for intervals in the first place. The last point comes from the deep dive: when Y is X times independent noise, rho is zero but the variables are dependent, and the t test of rho equal to zero raises a false alarm about one time in four instead of one in twenty.

# Summary

Note:
Let's gather the results: what to remember, the formulas, a decision guide, and the step to the next chapter.

### Key ideas {#key-ideas}

- Correlation is covariance divided by both standard deviations, so it has no units
- A quadratic that never goes negative gives Cauchy-Schwarz and $|\rho| \le 1$
- $|\rho| = 1$ means an exact line; independence forces $\rho = 0$, not the reverse
- Measurement error always shrinks correlation towards zero
- The sample $r$ is random; Fisher's $z$ turns it into an interval for $\rho$

Note:
Five ideas. The first two are the structure: units removed, bound proved. The third is the logic of independence, which is where most misreadings happen. The last two are what you take to real data: noise biases correlations down, and a small sample gives a wide interval even when r looks impressive.

### Formulas to remember {#formulas}

| Quantity | Formula |
|---|---|
| Covariance | $\mathbb{E}[XY] - \mu_X\mu_Y$ |
| Correlation | $\operatorname{Cov}(X,Y)/(\sigma_X\sigma_Y)$ |
| Variance of a sum | $\sigma_X^2 + \sigma_Y^2 + 2\operatorname{Cov}(X,Y)$ |
| Attenuation | $\rho_{XY}\,\sigma_X/\sqrt{\sigma_X^2+\sigma_e^2}$ |
| Fisher's z | $\operatorname{arctanh}(r)$, variance $1/(n-3)$ |
| Test of $\rho = 0$ | $r\sqrt{n-2}/\sqrt{1-r^2} \sim t_{n-2}$ |

Note:
Six formulas cover the chapter. Covariance and correlation are definitions. The variance of a sum is where covariance does its everyday work. Attenuation tells you which way noise pushes a correlation. And Fisher's z and the t statistic are the two tools for drawing conclusions about rho from r.

### Which tool when {#which-tool}

```mermaid
flowchart TD
  A["Sample correlation r"] --> B{"What do you need?"}
  B -->|"Is there any linear link?"| T["t test of ρ = 0"]
  B -->|"How big is ρ?"| F["Fisher's z interval"]
  B -->|"Noisy measures?"| R["Expect attenuation; correct with reliabilities"]
  A --> P{"Scatter plot curved or heavy-tailed?"}
  P -->|Yes| S["Don't trust ρ alone; describe the shape"]
```

Note:
Here is the decision guide. If you want to know whether any linear relationship exists, use the t test. If you want to know how large the correlation is, report the Fisher interval, which is usually the more useful answer. If the measures are noisy, expect attenuation. And whatever you compute, check the scatter plot for curves and heavy tails first.

### What's next {#whats-next video=where-next book=s-stepping-up}

- Correlation says how tightly two quantities move together
- It doesn't give a rule for predicting one from the other
- Next chapter: fitting a line, where the slope is $r\,s_y/s_x$
- At the next level: $\rho$ as the cosine of an angle between random variables

Note:
Close by naming the gap: knowing hours and scores move together doesn't say how many marks an extra hour buys. The next chapter fits a line, and r reappears in its slope. For those who want the deeper picture, the postgraduate tier shows that the discriminant trick is a geometric fact: covariance is an inner product and rho is a cosine.
