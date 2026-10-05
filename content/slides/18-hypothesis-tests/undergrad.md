---
title: Hypothesis tests
subtitle: Built from the sampling distribution
notes: |
  The school tier handed you a rule: standardise, compare with a cut-off,
  reject if you clear it. Today we build that rule from its definition, so
  the cut-off, the power, the sample size, and the p-value all become
  consequences rather than facts to memorise. We also drop the assumption
  that you know sigma, which real data never grants.
---

# Introduction

From a recipe to a construction.

Note:
This introduction sets up the question, reminds you of the tools you bring
from earlier chapters, and lays out the route.

### Where the recipe runs out {#recipe-runs-out book=s-what-you-already-know}

- The school rule: reject when $z = (\bar x - \mu_0)/(\sigma/\sqrt n) > 1.645$
- Where does 1.645 come from?
- What if you don't know $\sigma$? You almost never do
- How many observations do you need to catch an effect?

> [!KEY]
> A test is a decision rule with a known error rate. Every number in it follows from that definition.

Note:
Start from the rule the audience half-remembers. Ask three questions they
can't answer from the recipe alone: why 1.645, what happens without sigma,
and how big a study needs to be. These are exactly the questions a manager
asks before approving an experiment. By the end of today each has a derived
answer. The key idea on the slide is the thread: a test is a rule, and its
error rate is something you design.

### What you already know {#already-know book=s-what-you-already-know}

- $\bar X$ has mean $\mu$ and variance $\sigma^2/n$ for an i.i.d. sample
- The central limit theorem makes $\bar X$ approximately normal for large $n$, if $\sigma^2 < \infty$
- Standard error $\sigma/\sqrt n$, estimated by $s/\sqrt n$
- A $(1-\alpha)$ interval: $\bar X \pm t_{n-1,\alpha/2}\, s/\sqrt n$
- $\operatorname{Var}(\bar X_1 - \bar X_2) = \sigma_1^2/n_1 + \sigma_2^2/n_2$ for independent samples

Note:
These five facts are the whole toolkit. The sampling distribution of the mean
gives the null distribution of every statistic today. The confidence interval
returns later as the same object as a test, read from the other side. The
variance of a difference gives the two-sample test. If any of these feels
shaky, the sampling distributions chapter is the place to revisit.

### Roadmap {#roadmap}

The session runs in six parts:

1. **Decision rules and power:** size, level, the power function
2. **The $t$-test:** one sample, two samples, paired
3. **Design and duality:** sample size, confidence intervals
4. **The p-value:** its definition, its distribution, its limits
5. **Assumptions and a worked example**
6. **Summary**

Note:
Here is the route. The first part defines a test and its power. The second
replaces sigma with s and follows the consequences. The third runs power
backwards to plan studies and links tests to intervals. The fourth gives the
p-value a precise definition. We close with what breaks and a worked example
from a physiotherapy clinic.

# Decision rules and power

A test is a partition of the sample space.

Note:
We start by saying exactly what a test is. Once that is precise, size and
power fall out as two readings of one function.

## The rule and its size

### A test is a rejection region {#rejection-region book=s-a-test-as-a-decision-rule video=decision-rule}

- Split the sample space $\mathcal X$ into a **rejection region** $R$ and its complement
- Observe $x$; reject $H_0$ exactly when $x \in R$
- **Size**, simple null: $\alpha = P_{\theta_0}(X \in R)$
- **Size**, composite null: $\sup_{\theta \in \Theta_0} P_\theta(X \in R)$
- **Level:** any upper bound you claim for the size

> [!QUESTION] Why distinguish size from level?
> For a composite null the size can sit below the stated level. The test is then more conservative than it needs to be.

Note:
A test is nothing more than a region in the space of possible datasets. Land
in it and you reject. The size is the probability of landing there when the
null is true. When the null is a single value, that's one number. When the
null is a set, such as mu at most mu nought, take the worst case. The level is
the bound you advertise. For a simple null they usually coincide.

### Deriving the critical value {#critical-value book=s-a-test-as-a-decision-rule video=critical-value}

For $H_0: \mu = \mu_0$ against $H_1: \mu > \mu_0$, with $\sigma$ known:

$$R = \left\{ x : \frac{\bar x - \mu_0}{\sigma/\sqrt n} > z_\alpha \right\}$$

Under $H_0$ the statistic is exactly $N(0,1)$, so

$$P_{\mu_0}(X \in R) = P(Z > z_\alpha) = \alpha$$

> [!KEY]
> 1.645 is the value that makes the size equal 0.05, nothing more.

Note:
Here's where 1.645 comes from. Under the null the standardised mean is
exactly standard normal. So the probability of landing in R is the
probability that Z exceeds z alpha, which is alpha by the definition of z
alpha. The critical value isn't a convention handed down; it is solved for.
That same move, choose the region so the size comes out right, builds every
test in this chapter.

## Power

### The power function {#power-function book=s-power-as-a-function-of-the-alternative video=power-function}

$\beta(\mu) = P_\mu(X \in R)$ is the rejection probability at **every** $\mu$. Substituting $\mu = \mu_0 + \delta$:

$$\beta(\mu_0 + \delta) = P\left(Z > z_\alpha - \frac{\delta\sqrt n}{\sigma}\right)$$

- At $\delta = 0$ it equals the size $\alpha$
- At $\delta > 0$, $1 - \beta(\mu_0+\delta)$ is the Type II error rate

Note:
Size is the power function evaluated on the null. Everywhere else it is the
chance of catching that particular alternative. The derivation is one line:
under the alternative, the standardised mean is normal with mean delta root n
over sigma, so subtract that from the cut-off. Notice the notation trap: beta
with an argument is the power function, beta alone is the Type II error rate.
The next slide draws this formula.

### What moves power {#power-curve book=s-power-as-a-function-of-the-alternative video=what-moves-power}

One-sided $z$ test at $\alpha = 0.05$; effect $\delta/\sigma$ on the horizontal axis.

```mermaid
xychart-beta
  title "Power for n = 10, 25, 50"
  x-axis "Effect δ/σ" [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
  y-axis "Power" 0 --> 1
  line [0.05, 0.092, 0.156, 0.243, 0.352, 0.475, 0.600, 0.715, 0.812, 0.885, 0.935]
  line [0.05, 0.126, 0.259, 0.442, 0.639, 0.804, 0.912, 0.968, 0.991, 0.998, 1.000]
  line [0.05, 0.174, 0.409, 0.683, 0.882, 0.971, 0.995, 1.000, 1.000, 1.000, 1.000]
```

Note:
Three curves, for 10, 25, and 50 observations. All start at 0.05 when there's
no effect, because that's the size. Power rises with the effect, rises with n,
and, since the axis is delta over sigma, falls as sigma grows for a fixed
delta. At half a standard deviation, 10 observations give 48 per cent power,
25 give 80 per cent, and 50 give 97 per cent. Read off a curve like this
before you run any experiment.

### Try it: null against alternative {#power-demo book=s-power-as-a-function-of-the-alternative}

```demo
{ "id": "power-and-p", "caption": "Slide the effect size, alpha, and n, and watch the null and alternative curves separate, or fail to." }
```

> [!QUESTION] Why not set α tiny and be safe?
> Smaller $\alpha$ moves the cut-off out, and power drops at every alternative.

Note:
Let the audience drive. Start with a small effect and small n, and the two
curves overlap almost completely: power is low. Increase n and watch them
separate, because the standard error shrinks. Then drop alpha and watch the
cut-off move right, eating into power. The demo makes the trade-off physical:
the only free lunch is more data.

# The t-test

Replace σ with s, and track the consequences.

Note:
Everything so far assumed a known sigma. This section removes that
assumption, which is most of the practical work of the chapter.

## One sample

### Why s changes the distribution {#why-t book=s-the-t-test-one-mean-and-two video=t-test}

- $(\bar X - \mu_0)/(s/\sqrt n)$ has a **random** denominator
- For normal data, under $H_0$ it follows $t_{n-1}$
- One-sample $t$-test region:

$$R = \left\{ x : \frac{\bar x - \mu_0}{s/\sqrt n} > t_{n-1,\alpha} \right\}$$

> [!QUESTION] Why does a random denominator matter?
> An unluckily small $s$ inflates the statistic. Heavier tails absorb that extra risk, so the cut-off moves out: 1.833 at $n = 10$, against 1.645.

Note:
When you divide by s instead of sigma, you add a second source of noise.
Sometimes s comes out small by luck, and the statistic shoots out into the
tail. The t distribution accounts for this with heavier tails. With 10
observations the one-sided 5 per cent cut-off moves from 1.645 to 1.833. The
region keeps exactly the same shape; only the reference distribution and the
critical value change.

### Heavier tails, converging to normal {#t-tails book=d-where-the-t-distribution-comes-from}

```mermaid
xychart-beta
  title "Standard normal against t with 2 df"
  x-axis "Value" [-4, -3.5, -3, -2.5, -2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4]
  y-axis "Density" 0 --> 0.42
  line [0.000, 0.001, 0.004, 0.018, 0.054, 0.130, 0.242, 0.352, 0.399, 0.352, 0.242, 0.130, 0.054, 0.018, 0.004, 0.001, 0.000]
  line [0.013, 0.019, 0.027, 0.042, 0.068, 0.114, 0.192, 0.296, 0.354, 0.296, 0.192, 0.114, 0.068, 0.042, 0.027, 0.019, 0.013]
```

Two-sided 5% cut-offs: 4.303 ($\nu = 2$), 2.262 ($\nu = 9$), 2.045 ($\nu = 29$), 1.984 ($\nu = 100$).

Note:
The flatter curve is t with 2 degrees of freedom: lower peak, fatter tails.
Its tails decay like a power of t, not like the normal's exponential. The
critical values shrink towards 1.96 as the degrees of freedom grow, because
s settles down to sigma by the law of large numbers. At 9 degrees of freedom
the cut-off is 2.262; keep that number, since the worked example uses it.

## Two samples

### Two independent samples {#two-samples book=s-the-t-test-one-mean-and-two video=two-samples}

With a common unknown variance, pool the two estimates:

$$s_p^2 = \frac{(n_1-1)s_1^2 + (n_2-1)s_2^2}{n_1+n_2-2}$$

$$T = \frac{\bar X_1 - \bar X_2}{s_p\sqrt{1/n_1 + 1/n_2}} \sim t_{n_1+n_2-2}$$

> [!WARNING]
> Pooling is sound only when the variances match. Otherwise use **Welch's test**: unpooled standard error $\sqrt{s_1^2/n_1 + s_2^2/n_2}$ and fractional degrees of freedom.

Note:
For two independent groups with the same variance, pool the information.
Each sample contributes its variance, weighted by its degrees of freedom.
The statistic follows t with n1 plus n2 minus 2 degrees of freedom. When the
variances differ, Welch's test keeps them separate and approximates the
degrees of freedom. Many analysts default to Welch because it costs little
when the variances are equal.

### Paired data {#paired book=s-the-t-test-one-mean-and-two}

Same subjects, before and after: work with $D_i = X_i - Y_i$.

$$T = \frac{\bar D}{s_D/\sqrt n} \sim t_{n-1}$$

- A one-sample test of $H_0: \mu_D = 0$
- Pairing removes between-subject variability from the standard error
- So a paired design detects a smaller effect at the same $n$

> [!QUESTION] Can I run an unpaired test on paired data?
> You can, but you throw away the pairing and lose power. Treating pairs as independent also misstates the standard error.

Note:
When the same people are measured twice, the natural unit is the difference.
That turns a two-sample problem into a one-sample test on the differences.
The gain is big: people differ a lot from each other, and pairing cancels
those differences, leaving only the change within each person. That's why
before-and-after designs, and matched designs in general, are so efficient.

### Which t-test? {#which-t book=s-the-t-test-one-mean-and-two}

```mermaid
flowchart TD
  A["How many groups?"] --> B["One: one-sample t, df n − 1"]
  A --> C["Two"]
  C --> D["Same subjects twice?"]
  D -->|yes| E["Paired t on differences"]
  D -->|no| F["Equal variances?"]
  F -->|yes| G["Pooled t, df n₁ + n₂ − 2"]
  F -->|no or unsure| H["Welch t"]
```

Note:
This is the decision tree to keep. One group against a reference value: one
sample t. Two groups measured on the same subjects: paired t on the
differences. Two independent groups: pooled if the variances can be assumed
equal, Welch otherwise. In practice "unsure" is the common case, and Welch is
the safe default there. The next section turns to planning a study.

# Design and duality

Run power backwards, and see a test inside every interval.

Note:
Two results in this section. The first answers "how many observations do I
need?". The second shows that confidence intervals and tests are one
calculation.

### Sample size for a required power {#sample-size book=s-sample-size-for-a-required-power video=sample-size}

Set the power at $\mu_0 + \delta$ to $1-\beta$: then $z_\alpha - \delta\sqrt n/\sigma = -z_\beta$, so

$$n = \frac{\sigma^2(z_\alpha + z_\beta)^2}{\delta^2}$$

- One-sided, $\alpha = 0.05$, power 0.8, $\delta = 0.5\sigma$: $n \approx 24.7$, so 25
- Halve the effect to $\delta = 0.25\sigma$: $n \approx 98.9$, so 99

Note:
Take the power formula and demand a specific value at a specific effect.
The equation solves directly for n. The shape matters more than the
numbers: n grows with sigma squared and shrinks with delta squared. Halving
the effect you want to detect quadruples the sample size, from 25 to 99 here.
This is the conversation to have before an A/B test, not after it.

### When σ is estimated {#noncentral book=d-exact-power-and-the-noncentral-t}

- With $s$ in place of $\sigma$, the statistic follows a **noncentral $t$**, noncentrality $\delta\sqrt n/\sigma$
- Two-sided, $\alpha = 0.05$, power 0.8, $d = 0.5$: the normal formula gives 31.4
- At $n = 32$ the exact power is 0.782; the true requirement is **34**

> [!QUESTION] Does the correction matter in practice?
> It is small but always in the same direction: the normal formula undershoots. Published sample-size tables use the noncentral $t$.

Note:
The formula on the previous slide assumed sigma known. When you'll estimate
sigma, the test statistic under the alternative is noncentral t, and power is
a tail probability of that distribution. For a two-sided test at half a
standard deviation, the normal formula says 32, but 32 only reaches 78 per
cent power. You need 34. Iterate once with a t quantile and you're there.

### Tests and intervals are one calculation {#duality book=s-the-duality-with-confidence-intervals video=duality}

The two-sided level-$\alpha$ $t$-test rejects $H_0: \mu = \mu_0$ exactly when

$$\left|\frac{\bar x - \mu_0}{s/\sqrt n}\right| > t_{n-1,\alpha/2}
\iff
\mu_0 \notin \bar x \pm t_{n-1,\alpha/2}\frac{s}{\sqrt n}$$

> [!KEY]
> The $(1-\alpha)$ confidence interval is the set of $\mu_0$ values the test fails to reject.

Note:
Rearrange the rejection condition and it says mu nought is more than a
half-width from the sample mean. That's the statement that mu nought lies
outside the confidence interval. The algebra runs both ways, so the
equivalence is exact. Practical upshot: if a 95 per cent interval for a
difference excludes zero, the two-sided 5 per cent test rejects no
difference, and vice versa.

# The p-value

A precise definition, a distribution, and its limits.

Note:
The p-value is the most reported and most misread number in applied
statistics. This section defines it exactly and then shows how it behaves.

## Definition and distribution

### The p-value, precisely {#p-definition book=s-the-p-value-precisely}

- The smallest level at which you'd reject with the data in hand:

$$p = \inf\{\alpha : x \in R_\alpha\}$$

- For the one-sided $z$ test: $p = P_{\mu_0}(Z \ge z_{\text{obs}})$
- Decision: reject when $p < \alpha$; same answer as the critical-value route

Note:
Picture a nested family of rejection regions, one for each alpha, shrinking
as alpha shrinks. The p-value is the smallest alpha whose region still
contains your data. For the z test that's the tail area beyond your
statistic, the definition from the school tier. This version generalises to
any test with nested regions, which the postgraduate tier relies on.

### Under the null, p is uniform {#p-uniform book=s-the-p-value-precisely video=p-uniform}

If $T$ has continuous null distribution function $F_0$, then $P = 1 - F_0(T)$ and

$$P(P \le u) = P\big(F_0(T) \ge 1-u\big) = u$$

- So $P \sim \text{Uniform}(0,1)$ under $H_0$
- Hence "reject when $p < \alpha$" has size exactly $\alpha$

> [!QUESTION] I ran 20 tests where nothing is going on. How many reject?
> About one at the 5% level, because each p-value is uniform. That is why many tests at once need care.

Note:
Before the data arrive, the p-value is a random variable. The probability
integral transform makes it uniform when the null is true and the null
distribution is continuous. That's the cleanest way to see why the rule
works: the event p below alpha has probability alpha under the null, by
construction. Simulate four thousand null tests and the histogram of
p-values is flat.

### When the null is false, p is still noisy {#p-alternative book=d-how-p-values-behave-when-the-null-is-false-and-when-data-are-discrete}

Share of p-values in each 0.1-wide bin, for a study with power 0.5 at $\alpha = 0.05$:

```mermaid
xychart-beta
  title "p-value distribution, real effect with power 0.5"
  x-axis "p-value bin" ["0-0.1", "0.1-0.2", "0.2-0.3", "0.3-0.4", "0.4-0.5", "0.5-0.6", "0.6-0.7", "0.7-0.8", "0.8-0.9", "0.9-1"]
  y-axis "Share" 0 --> 0.7
  bar [0.642, 0.147, 0.080, 0.049, 0.032, 0.021, 0.014, 0.009, 0.005, 0.002]
```

Median p is exactly 0.05; the middle 80% run from 0.0017 to 0.36.

Note:
Under a real effect the p-values pile up near zero, but they're spread wide.
For a study with 50 per cent power, the median p-value is 0.05, and the
middle 80 per cent of replications span more than two orders of magnitude.
So a replication that "fails" at p equals 0.2 is entirely consistent with
the original finding. A single p-value is a noisy measurement.

## Practical significance

### Significant is not the same as important {#practical book=s-statistical-against-practical-significance video=practical}

A true difference of 0.3 with $\sigma = 10$ per person; $z$ grows like $\sqrt n$:

```mermaid
xychart-beta
  title "z statistic for a fixed 0.3 difference"
  x-axis "n per group" ["100", "1,000", "10,000", "50,000"]
  y-axis "z" 0 --> 5
  bar [0.21, 0.67, 2.12, 4.74]
```

At 50,000 per group, $p \approx 2 \times 10^{-6}$. Report the effect and its interval, not $p$ alone.

Note:
A test asks whether the effect is exactly zero, not whether it matters. Hold
the true effect fixed at a trivial 0.3 and grow the sample. The standard
error shrinks like one over root n, so z climbs, and by 50 thousand per group
the p-value is about two in a million. The effect is as small as ever. The
reverse also holds: a small study can miss an important effect. The
confidence interval shows both the size and the uncertainty.

# Assumptions and a worked example

What the guarantee rests on, then one test from start to finish.

Note:
Every error rate quoted so far is conditional on assumptions. We list them,
see what breaks in numbers, then run a paired t-test end to end.

### The assumptions {#assumptions book=s-assumptions-and-when-they-fail video=assumptions}

- **Independence:** dependent data understate the standard error
- **Normality, or large $n$:** exact $t$ needs normal data; the central limit theorem rescues larger samples
- **Equal variances** for the pooled test; otherwise use Welch
- **A pre-specified alternative and level:** choosing after seeing data breaks the guarantee
- **Randomisation** for a causal reading of a paired design

Note:
Five assumptions. Independence is the one people violate most often, by
treating repeated measurements on the same person as separate observations.
Normality matters less as n grows, but skew and heavy tails slow the
rescue. The pooled test needs equal variances. The size guarantee only holds
for a rule fixed in advance. And a paired test supports a causal claim only
if the treatment order was randomised.

### What breaks, in numbers {#what-breaks book=d-breaking-each-assumption-on-purpose}

Actual Type I error rates of nominal 5% tests, from 200,000 simulated null datasets:

| Violation | Actual rate |
|---|---|
| Pooled $t$, $n_1 = 10, \sigma_1 = 4$ vs $n_2 = 40, \sigma_2 = 1$ | 29.4% (Welch: 5.0%) |
| Exponential data, $n = 10$, one-sample $t$ | 9.9% |
| AR(1), correlation 0.5, $n = 50$ | 25.7% |
| Peek every 10 up to 100, stop at first rejection | 19.4% |

Note:
Each rate comes from 200,000 simulated null datasets, and this is the slide to show a
sceptical colleague. The pooled test with a small noisy group and a large
quiet one rejects nearly 30 per cent of the time, against a promised 5. Mild
autocorrelation quintuples the error rate. Checking a running test every ten
observations nearly quadruples it. Each failure has a standard fix: Welch,
resampling, time-series standard errors, or a sequential design.

### Worked example: the data {#worked-data book=s-a-worked-example video=worked-example}

A clinic measures forward reach (cm) on 10 patients, before and after four weeks of a stretching routine. Differences, after minus before:

$$2.1,\ 1.4,\ 3.0,\ 0.8,\ 1.9,\ 2.4,\ -0.3,\ 1.6,\ 2.0,\ 1.1$$

1. Mean difference: $\bar d = 16.0/10 = 1.60$ cm
2. $\sum (d_i - 1.60)^2 = 7.64$, so $s_D = \sqrt{7.64/9} \approx 0.921$

Note:
The design is paired: same patients, before and after. So we test the
differences directly against zero, two-sided at 5 per cent. Work the
arithmetic aloud. The ten differences sum to 16, so the mean is 1.6
centimetres. The squared deviations sum to 7.64, divide by 9 and take the
root, and the standard deviation of the differences is about 0.921.

### Worked example: the decision {#worked-decision book=s-a-worked-example video=worked-example}

3. Test statistic against $H_0: \mu_D = 0$:

$$t = \frac{1.60}{0.921/\sqrt{10}} = \frac{1.60}{0.291} \approx 5.49$$

4. $t_{9,0.025} = 2.262$, and $5.49 > 2.262$: reject $H_0$, two-sided $p < 0.001$
5. 95% interval for $\mu_D$: $1.60 \pm 2.262 \times 0.291 = (0.94, 2.26)$ cm

> [!QUESTION] So the routine works?
> The gain is far beyond noise. Whether 1.6 cm matters clinically is a separate judgement, and a causal claim needs randomisation.

Note:
The standard error is 0.921 over root 10, about 0.291, so t is about 5.49,
far past 2.262. The p-value is under one in a thousand. By the duality, the
95 per cent interval runs from 0.94 to 2.26 centimetres, and it excludes
zero, matching the rejection. Finish with the two caveats: practical
importance is a clinical call, and without a control group or randomised
order the test can't rule out other causes.

# Summary

What to keep, and where it leads.

Note:
Three slides to close: the ideas, the formulas, and the next question.

### Key ideas {#key-ideas video=where-next}

- A test is a rejection region; its size is $P(\text{reject})$ under $H_0$
- The power function equals $\alpha$ at the null and rises with effect and $n$
- Unknown $\sigma$: use $s$ and a $t$ critical value; paired data: test the differences
- Sample size comes from running power backwards
- A two-sided test and a confidence interval are the same calculation
- Report the effect and its interval, not only $p$

Note:
Six ideas. The first two are the framework: a test is a rule, and its power
function describes it. The middle two are the working tools. The last two
are about honest reporting. If someone remembers one line, the duality is a
good choice, because it connects this chapter to everything about intervals.

### Formulas to remember {#formulas book=s-sample-size-for-a-required-power}

The core formulas, in one table:

| Quantity | Formula |
|---|---|
| Power, one-sided $z$ | $P(Z > z_\alpha - \delta\sqrt n/\sigma)$ |
| Sample size | $\sigma^2(z_\alpha+z_\beta)^2/\delta^2$ |
| One-sample or paired $t$ | $\bar x / (s/\sqrt n)$ against $t_{n-1}$ |
| Pooled two-sample $t$ | $(\bar x_1 - \bar x_2)/(s_p\sqrt{1/n_1+1/n_2})$ |
| p-value under $H_0$ | $\text{Uniform}(0,1)$ |

Note:
The table puts the working formulas on one page. For the one-sample row,
subtract mu nought from x bar when the reference value isn't zero. For the
two-sample case, switch to Welch when the variances can't be assumed equal.
The last row is a fact rather than a formula, and it's the reason the
rejection rule has the size it claims.

### What's next {#whats-next book=s-stepping-up}

- Postgraduate tier: a test as a function $\phi: \mathcal X \to [0,1]$, which can randomise
- Why discrete data need randomisation to hit an exact $\alpha$
- Fisher against Neyman: what a p-value is evidence for
- Next chapter: any rule that rejects 5% of the time under the null is valid. **Which one should you use?**

Note:
We treated tests one problem at a time. The postgraduate tier generalises
the rejection region into a test function and confronts discrete data,
where no region hits 0.05 exactly. The next chapter asks the optimality
question: among all tests with the same size, which has the most power? The
Neyman-Pearson lemma answers it. Questions?
