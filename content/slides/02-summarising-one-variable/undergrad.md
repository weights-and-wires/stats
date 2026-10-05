---
title: Summarising one variable
subtitle: Every summary of a sample is an estimate
notes: |
  The school version of this session treated twelve numbers as a fixed list.
  Today the same twelve numbers are a sample, so every summary is an
  estimate of something you can't see. That one change raises three
  questions: what is each summary estimating, how good is it, and what
  breaks it.
---

# Introduction

The same twelve numbers, seen as one draw from a process that could have
produced different ones.

Note:
Set the frame: the arithmetic is familiar, but the question is different.
Each summary is a random quantity, and the session asks how it behaves.

### Same data, different question {#hook book=s-what-you-already-know video=moments-as-estimators}

Reading-challenge pages: **8, 10, 10, 10, 12, 13, 14, 15, 16, 17, 18, 97**

- Last time: describe these 12 values
- This time: they are a **sample** from a larger population
- Draw 12 different students and every summary changes
- So $\bar x = 20$ is one outcome of a random process

> [!QUESTION] Why does this matter at work?
> A dashboard metric from last week's data is a sample. You care about next
> week too.

Note:
The data hasn't changed; the question has. If the club ran the challenge
again with different students, the mean, the variance, and the quartiles
would all come out differently. So each number we compute is an estimate of
a population quantity, and it has its own distribution. The working analogy
is any weekly metric: last week's average order value is a sample, and the
decisions it drives are about the weeks to come.

### What you already know {#known book=s-what-you-already-know}

- $X_1, \dots, X_n$ i.i.d. from a common distribution $F$
- $\mathbb{E}[\bar X] = \mu$ and $\operatorname{Var}(\bar X) = \sigma^2/n$, given finite variance
- $\operatorname{Bias}(\hat\theta) = \mathbb{E}[\hat\theta] - \theta$
- Expectation is linear, with or without dependence
- $\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y)$ for independent $X, Y$

Note:
Run through these quickly, since each one gets used today. The fact that the
variance of the sample mean is sigma squared over n is the engine of the
n minus 1 derivation. Linearity of expectation is what lets the derivation
go through term by term. If anyone is shaky on bias, define it here: the gap
between what an estimator averages to and the truth.

### Roadmap {#roadmap}

The session climbs in four steps:

1. **Estimators:** sample moments, the $n - 1$ divisor, and sample quantiles
2. **Standardising and robustness:** z-scores, Chebyshev, and breakdown points
3. **Shape and assumptions:** skewness, kurtosis, and what each result needs
4. **Summary:** formulas and a decision guide

Note:
The arc goes from the most familiar idea, plugging sample averages in for
population averages, to the least comfortable one: how much corrupted data a
summary can take before it fails. Then shape, and finally the assumptions
that quietly hold everything together. Keep the reading-challenge numbers in
view throughout.

# Summaries as estimators

Every summary in this chapter comes from one idea: replace an average over
the population with an average over the sample.

Note:
This section sets up that plug-in idea, finds the one place where it needs
a correction, the variance, and extends it to quantiles.

## Sample moments

### Population moments and their sample versions {#moments book=s-sample-moments-as-estimators video=moments-as-estimators}

Population: $\mu = \mathbb{E}[X]$, $\sigma^2 = \mathbb{E}[(X-\mu)^2]$,
$\mu_k = \mathbb{E}[(X-\mu)^k]$. Fixed and unknown.

Sample: $\bar X$ for $\mu$, and

$$m_k = \frac{1}{n}\sum_{i=1}^{n} (X_i - \bar X)^k$$

> [!KEY]
> Wherever a population quantity is an average over $F$, use the average
> over the sample instead.

Note:
The population moments are numbers attached to the distribution F, and you
never get to see them. The sample moments are the same recipes applied to
the data. That's the whole idea behind every summary in the chapter. The
sample mean estimates mu this way, and m two, the sample's own second
moment, is the natural first guess for sigma squared. The next slides show
that the natural guess is slightly off.

### From population to estimate {#plug-in-picture book=s-sample-moments-as-estimators}

```mermaid
flowchart LR
  F["Population F with μ, σ²"] -->|draw n values| S["Sample X₁ … Xₙ"]
  S -->|average over sample| E["Estimates x̄, m₂"]
  E -.->|how close?| F
```

- The dotted arrow is the question of this session
- Bias: is the estimate right on average?

> [!QUESTION] If I only have this one dataset, why think about other samples?
> Because the error in your one estimate is set by how estimates vary across
> samples.

Note:
Draw the loop. The population produces a sample, the sample produces an
estimate, and the dotted arrow asks how close the estimate lands to the
truth. You only ever see one sample, but the reliability of your number is a
property of the whole process. Bias is the first and simplest check: does the
estimator hit the target on average? The variance is where it fails.

## Why the sample variance divides by n − 1

### The natural formula is biased {#biased-variance book=s-why-the-sample-variance-divides-by-n-1 video=why-n-minus-one}

Last session used $s^2 = \frac{1}{n}\sum_i (x_i - \bar x)^2$ to describe
12 fixed values. That's fine as a description.

As an **estimator** of $\sigma^2$, the same formula runs low on average.

- Deviations are measured from $\bar X$, not from $\mu$
- $\bar X$ sits in the middle of this sample by construction
- So the data looks a little less spread out than it is

Note:
Be careful to say that the school formula isn't wrong. As a description of
twelve numbers you hold, dividing by n is correct. The bias appears only
when you use the number to estimate the population's variance. The
intuition: the sample mean is fitted to this sample, so deviations from it
are smaller than deviations from the true mean would be. Next, the algebra
makes that precise.

### Step 1: an identity {#identity book=s-why-the-sample-variance-divides-by-n-1 video=why-n-minus-one}

Write each deviation as $(X_i - \mu) - (\bar X - \mu)$ and expand:

$$\sum_{i=1}^{n}(X_i - \bar X)^2 = \sum_{i=1}^{n}(X_i-\mu)^2 - 2(\bar X - \mu)\sum_{i=1}^{n}(X_i-\mu) + n(\bar X-\mu)^2$$

The middle sum is $n(\bar X - \mu)$, so the cross term is $-2n(\bar X - \mu)^2$:

$$\sum_{i=1}^{n}(X_i - \bar X)^2 = \sum_{i=1}^{n}(X_i-\mu)^2 - n(\bar X-\mu)^2$$

Note:
This is pure algebra, with no probability yet. Add and subtract mu inside
each deviation and expand the square. The middle sum is n times the gap
between the sample mean and the true mean, which turns the cross term into
minus two n times that gap squared. Combine with the last term and the
identity drops out. Stress that the subtracted term is never negative, so
deviations from the sample mean are always the smaller of the two sums.

### Step 2: take expectations {#expectation book=s-why-the-sample-variance-divides-by-n-1 video=why-n-minus-one}

Use $\mathbb{E}[(X_i-\mu)^2] = \sigma^2$ and $\mathbb{E}[(\bar X-\mu)^2] = \operatorname{Var}(\bar X) = \sigma^2/n$:

$$\mathbb{E}\left[\sum_{i=1}^{n}(X_i-\bar X)^2\right] = n\sigma^2 - n\cdot\frac{\sigma^2}{n} = (n-1)\sigma^2$$

Divide by $n - 1$ to cancel the factor:

$$S^2 = \frac{1}{n-1}\sum_{i=1}^{n}(X_i-\bar X)^2, \qquad \mathbb{E}[S^2] = \sigma^2$$

Note:
Linearity of expectation does the work. The first sum has n terms, each
with expectation sigma squared. The subtracted term is n times the variance
of the sample mean, which is sigma squared. So the expected sum of squares
is n minus 1 times sigma squared, not n times. Dividing by n minus 1 cancels
that exactly. Point out where independence entered: only in the variance of
the sample mean.

### Degrees of freedom {#degrees-of-freedom book=s-why-the-sample-variance-divides-by-n-1 video=degrees-of-freedom}

The $n$ deviations satisfy one constraint: $\sum_i (X_i - \bar X) = 0$.

```mermaid
flowchart LR
  A["d₁ free"] --> E["d₅ = −(d₁ + d₂ + d₃ + d₄)"]
  B["d₂ free"] --> E
  C["d₃ free"] --> E
  D["d₄ free"] --> E
```

Only $n - 1$ deviations carry independent information about spread.

Note:
Here is the name for the correction. Because the sample mean balances the
data, the deviations always sum to zero. With five values, once you know
four deviations, the fifth is forced. So only n minus 1 of the n terms carry
independent information, and dividing by that count is what removes the
bias. This idea of degrees of freedom returns throughout the course, every
time a fitted quantity uses up information.

### The correction on the reading data {#correction-numbers book=s-a-worked-example video=worked-example}

The sum of squared deviations from $\bar x = 20$ is 6576.

$$s^2 = \frac{6576}{12} = 548, \qquad S^2 = \frac{6576}{11} \approx 597.8, \quad S \approx 24.45$$

- The estimate rises by a factor of $12/11 \approx 1.09$
- The factor $n/(n-1)$ tends to 1 as $n$ grows

> [!QUESTION] Does the correction matter in practice?
> For $n = 12$, it's a 9% change. For $n = 10{,}000$, it's 0.01%. It matters
> most where samples are small.

Note:
Put numbers on it. Dividing by 11 instead of 12 raises the variance from 548
to about 597.8 and the standard deviation to about 24.45 pages. That's a 9
percent increase in the variance for this sample. For large samples the
factor n over n minus 1 is so close to 1 that nobody could tell. The
correction earns its keep in small samples, which is exactly where people
are tempted to skip it.

## The empirical distribution function

### The EDF: the sample's own distribution {#edf book=s-the-empirical-distribution-function-and-sample-quantiles video=edf}

$$\hat F_n(x) = \frac{1}{n}\sum_{i=1}^{n} \mathbf{1}\{X_i \le x\}$$

```mermaid
xychart-beta
  title "EDF of the reading data at each observed value"
  x-axis "Pages" [8, 10, 12, 13, 14, 15, 16, 17, 18, 97]
  y-axis "Fraction at or below" 0 --> 1
  bar [0.083, 0.333, 0.417, 0.5, 0.583, 0.667, 0.75, 0.833, 0.917, 1]
```

For fixed $x$, it averages Bernoulli terms with mean $F(x)$.

Note:
The empirical distribution function is the fraction of the sample at or
below x. It's a step function that jumps by one twelfth at each value, and
by three twelfths at 10, which appears three times. For a fixed x it's an
average of independent Bernoulli indicators, so its expectation is F of x,
and the law of large numbers sends it to F of x. Every summary in the
chapter can be read off this one function.

### Sample quantiles invert the EDF {#quantiles book=s-the-empirical-distribution-function-and-sample-quantiles}

- The sample $p$th quantile: the value below which a fraction $p$ of the sorted data falls
- Median: $p = 0.5$; quartiles: $p = 0.25$ and $0.75$
- Last session's quartiles, $Q_1 = 10$ and $Q_3 = 16.5$, are built this way

> [!QUESTION] How precise is a sample quantile?
> It depends on the density of $F$ near the quantile. Little probability
> nearby means a less precise estimate.

Note:
Quantiles read the EDF backwards: pick a fraction and find the value below
which that fraction of the data falls. The median and quartiles from the
school tier are the cases one half, one quarter, and three quarters. How
precisely a sample quantile estimates its population value turns out to
depend on how much probability sits near it, which the postgraduate tier
works out. Next, a practical wrinkle: software doesn't agree on quartiles.

### Why software disagrees on quartiles {#quantile-rules book=d-why-software-reports-different-quartiles}

Packages interpolate between order statistics, using different rules. On
the reading data every rule gives $Q_1 = 10$, but $Q_3$ varies:

| Rule | $Q_3$ | Upper fence |
|---|---|---|
| Halves, as last session | 16.5 | 26.25 |
| Type 7, the NumPy and R default | 16.25 | 25.625 |
| Type 6, Excel `QUARTILE.EXC` | 16.75 | 26.875 |

> [!TIP]
> When a result depends on a fence, report which quantile rule you used.

Note:
Real software interpolates between sorted values, and Hyndman and Fan
counted nine rules in use. For the reading data the 3rd and 4th sorted
values are both 10, so Q1 is 10 under every rule, but Q3 ranges from 16.25
to 16.75. The 97 is an outlier under all of them. A borderline value, such
as a top reader at 26 pages, would be flagged by one rule and not another.
The differences shrink as samples grow.

# Standardising and robustness

How unusual is a value, and how much bad data can a summary survive?

Note:
This section gives two precise tools. Chebyshev's inequality turns a z-score
into a guarantee for any distribution. The breakdown point turns "the mean
moved and the median didn't" into a number.

## Z-scores and Chebyshev's inequality

### Standardising and the z-score {#z-score book=s-standardisation-z-scores-and-chebyshev-s-inequality video=z-and-chebyshev}

$Z = (X - \mu)/\sigma$ has mean 0 and variance 1, whatever the shape of $X$.

The sample version counts standard deviations from the centre:

$$z = \frac{97 - 20}{24.45} \approx 3.15$$

- A shape-free way to ask how unusual a value is
- A z-score alone doesn't say the value is impossible

> [!QUESTION] Isn't $|z| > 3$ the standard outlier rule?
> It's a common one, but it assumes a bell shape. Chebyshev gives a bound
> that assumes nothing about shape.

Note:
Standardising puts every variable on the same footing: mean zero, variance
one. The z-score of the 97 is about 3.15, using the corrected S of 24.45. A
lot of teams flag anything beyond three standard deviations. That rule
quietly assumes the data is roughly normal. The next slide gives a statement
that holds for any distribution with finite variance.

### Chebyshev's inequality {#chebyshev book=s-standardisation-z-scores-and-chebyshev-s-inequality video=z-and-chebyshev}

For any random variable with finite variance:

$$P(|X - \mu| \ge k\sigma) \le \frac{1}{k^2}$$

- At $k = 3.15$: at most $1/3.15^2 \approx 10\%$ of any such distribution lies that far out
- Proof: apply Markov's inequality, $P(Y \ge a) \le \mathbb{E}[Y]/a$, to $Y = (X-\mu)^2$
- The bound can't be improved: a three-point law attains it

Note:
Chebyshev needs nothing but a finite variance. At the 97's z-score of 3.15,
no more than about 10 percent of any distribution can sit that far from its
mean. The proof is one line from Markov's inequality applied to the squared
deviation. It's also sharp: a distribution with mass at minus k, zero, and k
hits the bound exactly. So the looseness you'll see on the next slide is the
price of generality, not a weak proof.

### Distribution-free means loose {#chebyshev-loose book=d-chebyshev-s-inequality-proved-and-made-sharp}

```mermaid
xychart-beta
  title "Tail probability beyond k standard deviations"
  x-axis "k" [1.5, 2, 2.5, 3, 3.5, 4]
  y-axis "Probability" 0 --> 0.5
  line [0.444, 0.25, 0.16, 0.111, 0.082, 0.063]
  line [0.134, 0.046, 0.012, 0.003, 0.0005, 0.0001]
```

Upper line: Chebyshev's bound. Lower line: the normal distribution.

> [!QUESTION] So when is Chebyshev useful?
> When you can't defend a shape. It never fails; it's only conservative.

Note:
Compare the two curves. At two standard deviations, Chebyshev allows 25
percent, while a normal distribution puts about 4.6 percent there. At three,
11 percent against 0.3 percent. If you know the data is bell-shaped, use
that knowledge. If you don't, for example with skewed latency data or a new
metric, Chebyshev is the guarantee you can defend. The same argument also
holds for any fixed dataset: no list has more than a quarter of its points
two standard deviations from its mean.

## Breakdown points

### Defining breakdown {#breakdown-def book=s-robustness-breakdown-points video=breakdown-mean}

The **breakdown point** of an estimator: the smallest fraction of the data
an adversary must corrupt, to arbitrary values, to send the estimator
arbitrarily far from its correct value.

- It measures the worst case, not the typical case
- It answers: how much bad data can this summary survive?

> [!QUESTION] Is anyone really an adversary?
> Think of data-entry errors, sensor glitches, or bots. The worst case is a
> safe planning assumption.

Note:
The school tier watched the mean move and the median stay put. The
breakdown point makes that precise. Picture an adversary who can replace
some of your data with any values at all. How large a fraction do they need
to make your summary useless? In practice the adversary is a misplaced
decimal point, a sensor stuck at its maximum, or a bot inflating click
counts.

### The mean breaks at one point {#breakdown-mean book=s-robustness-breakdown-points video=breakdown-mean}

Replace the 97 with a value $M$ and let $M$ grow:

```mermaid
xychart-beta
  title "Mean and median as the largest value grows"
  x-axis "Largest value M" [97, 200, 500, 1000, 5000]
  y-axis "Pages" 0 --> 450
  line [20, 28.6, 53.6, 95.3, 428.6]
  line [13.5, 13.5, 13.5, 13.5, 13.5]
```

The mean is $(143 + M)/12$; it has breakdown point $0$.

Note:
The rising line is the mean, which equals 143 plus M, over 12. Push M to
5,000 and the mean is about 429 pages; push it to infinity and the mean
follows. One corrupted point out of n is enough, for every sample size, so
no fraction of corruption is safe. The flat line is the median, which stays
at 13.5 the whole time, because M remains the largest value and the middle
of the list doesn't change.

### The median holds until half {#breakdown-median book=s-robustness-breakdown-points video=breakdown-median}

Replace the top $c$ values with 1000:

```mermaid
xychart-beta
  title "Median with c values corrupted to 1000"
  x-axis "Corrupted values c" [0, 1, 2, 3, 4, 5, 6]
  y-axis "Median" 0 --> 550
  line [13.5, 13.5, 13.5, 13.5, 13.5, 13.5, 506.5]
```

With fewer than half corrupted, genuine values bracket the middle. The
median has breakdown point $1/2$.

Note:
Corrupt the largest values one at a time. Up to five of the twelve, the two
middle values are still the genuine 13 and 14, so the median stays at 13.5.
At six, half the data, the seventh sorted value becomes 1000 and the median
jumps to 506.5. A breakdown point of one half is the best any reasonable
location estimator can do, because past that point you can't tell which
half of the data is genuine.

# Shape and assumptions

Third and fourth moments describe shape, and every result so far rests on
conditions worth naming.

Note:
Two short topics. First, skewness and kurtosis, with a warning about the
second. Then the assumptions behind everything in the session.

### Skewness and kurtosis {#skew-kurtosis book=s-skewness-and-kurtosis video=skew-kurtosis}

$$\gamma_1 = \frac{\mathbb{E}[(X-\mu)^3]}{\sigma^3}, \qquad \gamma_2 = \frac{\mathbb{E}[(X-\mu)^4]}{\sigma^4}$$

- Skewness: positive for a right tail, zero for any symmetric law
- Kurtosis: tail weight; the normal has $\gamma_2 = 3$
- Excess kurtosis reports $\gamma_2 - 3$

> [!WARNING]
> Sample kurtosis raises deviations to the fourth power. One extreme value
> dominates it, so it varies wildly between samples.

Note:
Skewness is the standardised third moment: cubing keeps the sign, so a long
right tail makes it positive. Kurtosis is the standardised fourth moment and
measures how heavy the tails are relative to the centre, with the normal as
the benchmark at 3. The sample versions plug in the sample mean and S. Spend
a moment on the warning, because kurtosis is the summary most often
over-interpreted.

### Shape on the reading data {#shape-code book=s-a-worked-example video=worked-example}

```python
x = np.array([8, 10, 10, 10, 12, 13, 14, 15, 16, 17, 18, 97])
print(np.mean(x), np.var(x, ddof=1))  # 20.0, ~597.8
print(stats.skew(x))                   # ~2.93
print(stats.kurtosis(x))               # excess, ~6.77
```

- Both large and positive: mass bunched low, one point far right
- Treat the kurtosis as qualitative: with $n = 12$, one point drives it

> [!QUESTION] Why do other tools give different skewness values?
> Some apply small-sample corrections. SciPy's default is the plain plug-in
> version.

Note:
Run the code or show its output. The skewness is about 2.9 and the excess
kurtosis about 6.8, both confirming the heavy right tail you saw in the
histogram. Don't read anything into the exact kurtosis figure: remove the 97
and it changes completely. If someone checks in Excel or with bias-corrected
options, they'll get different numbers, because those tools adjust for
sample size.

### Assumptions behind the results {#assumptions-1 book=s-assumptions-and-when-they-fail video=assumptions}

- **Finite variance.** Needed for unbiased $S^2$, Chebyshev, and standardising. Cauchy data has none, and these never settle.
- **A common variance.** Otherwise $S^2$ estimates an average of different variances.
- **Uncorrelated observations.** Positive correlation inflates $\operatorname{Var}(\bar X)$ above $\sigma^2/n$.

> [!QUESTION] Where does correlation sneak in at work?
> Repeated measurements on one customer or one machine. The mean looks more
> certain than it is.

Note:
These conditions carry the whole session quietly. Finite variance fails for
Cauchy-like data, where sample averages never settle down. Different
variances across observations mean S squared averages them. Correlation is
the one that bites most in practice: repeated measures on the same user or
device make the mean look more precise than it is, because sigma squared over
n understates its variance.

### More assumptions {#assumptions-2 book=s-assumptions-and-when-they-fail video=assumptions}

- **A single mode.** For two clusters, one mean and one standard deviation describe neither cluster.
- **A finite fourth moment.** Kurtosis needs $\mathbb{E}[X^4] < \infty$, stronger than finite variance.
- **Enough data for the fourth moment.** Even when it exists, small samples estimate kurtosis badly.

> [!TIP]
> Before trusting any summary, plot a histogram and look for a second hump.

Note:
Bimodal data is common: customer spend split between casual and business
buyers, delivery times split by region. A single mean lands in the valley
between the humps, where nobody sits. Kurtosis needs a finite fourth moment,
a stronger requirement than everything else in the chapter, and even then it
needs a large sample. The histogram is still the cheapest check.

# Summary

What to keep, the formulas, a decision guide, and what comes next.

Note:
Close by consolidating the estimator view of each summary and pointing to
the next chapter.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- A summary of a sample estimates a population quantity
- Plug in sample averages for population averages
- $S^2$ divides by $n - 1$: one degree of freedom goes to $\bar X$
- Chebyshev bounds tails for any finite-variance distribution, loosely
- Breakdown: mean $0$, median $1/2$
- Sample kurtosis is a rough signal, not a precise number

Note:
Six lines for the whole session. The plug-in idea generates every summary.
The variance needs one correction, and the reason is a lost degree of
freedom. Chebyshev is the shape-free guarantee. The breakdown point puts a
number on robustness. And kurtosis deserves suspicion in small samples.

### Formulas to remember {#formulas book=s-why-the-sample-variance-divides-by-n-1}

$$S^2 = \frac{1}{n-1}\sum_{i=1}^{n}(X_i-\bar X)^2, \qquad \hat F_n(x) = \frac{1}{n}\sum_{i=1}^{n} \mathbf{1}\{X_i \le x\}$$

$$P(|X - \mu| \ge k\sigma) \le \frac{1}{k^2}, \qquad \gamma_1 = \frac{\mathbb{E}[(X-\mu)^3]}{\sigma^3}, \qquad \gamma_2 = \frac{\mathbb{E}[(X-\mu)^4]}{\sigma^4}$$

| Estimator | Breakdown point | Values to corrupt, $n = 12$ |
|---|---|---|
| Sample mean | 0 | 1 |
| Sample median | 1/2 | 6 |

Note:
Leave this up for copying. The table is the comparison worth remembering:
one corrupted value breaks the mean, while the median survives until half
the reading data, six of twelve values, is corrupted. Point back to the two
breakdown charts so the numbers have a picture attached.

### Which summary when? {#which-when}

```mermaid
flowchart TD
  A["Plot the data"] --> B{"Outliers or heavy tails?"}
  B -->|No| C["Mean and S"]
  B -->|Yes| D["Median and IQR"]
  C --> E["S divides by n − 1"]
  D --> F["Name the quantile rule"]
```

> [!QUESTION] Is the mean always more precise when data is clean?
> For normal data, yes: the median needs about 100 values to match the
> mean's 64. Heavier tails reverse it.

Note:
The decision guide. Clean, light-tailed data favours the mean and S, with the
n minus 1 divisor. Heavy tails or suspected corruption favour the median and
IQR, and because software disagrees on quartiles, say which rule you used. The question previews the efficiency trade-off from the deeper section
of the chapter: for normal data the median wastes about a third of the
sample, but with heavy tails or a little contamination it wins.

### What comes next {#whats-next book=s-stepping-up}

- Every summary today describes **one** variable
- Most questions at work concern how **two** quantities move together
- Next chapter: correlation
- At the next level: summaries as functionals $T(F)$, and the influence function as an exact measure of sensitivity

Note:
Name the gap. Summarising each column separately hides the relationship
between columns, which is usually the business question: does discounting
move volume, does training time move error rates. That's the next chapter.
For anyone heading to the postgraduate tier, the plug-in idea becomes a
formal object, and the breakdown point gets a local partner, the influence
function.
