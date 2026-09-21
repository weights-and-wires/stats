---
tier: school
minutes: 14
sources:
  - "12.pdf ch. 7"
  - "Weiss ch. 7"
questions:
  - q: "A quality-control engineer measures the lifetime of light bulbs. Individual lifetimes are strongly skewed: most bulbs fail around the typical time, but a few last much longer. She takes a random sample of 64 bulbs. Can she still treat the sample mean lifetime as approximately normal?"
    a: "Yes. The central limit theorem is a statement about the sample mean, not about individual measurements. Provided the population has a genuine average and a finite typical spread, the mean of 64 independent lifetimes is approximately normal even though single lifetimes are skewed. Sixty-four is a reasonably large sample, so the approximation should be workable, though a more heavily skewed population would need a bigger sample before the bell shape becomes trustworthy."
  - q: "Why do you need a continuity correction when you use the normal curve to approximate a binomial probability?"
    a: "A binomial count only takes whole-number values such as 0, 1, 2, and so on, while the normal curve is smooth and continuous. Treating the count $k$ as covering the interval from $k - 0.5$ to $k + 0.5$ before reading off the normal curve accounts for that mismatch. Skipping the correction systematically under-states probabilities like $P(X \\le k)$, because it ignores the width the whole number $k$ actually occupies on a continuous scale."
  - q: "Weekly study hours across a large university are skewed, with population mean $\\mu = 15$ hours and standard deviation $\\sigma = 6$ hours. You sample 36 students at random. What is the approximate probability that the sample mean exceeds 17 hours?"
    a: "The standard error is $\\sigma/\\sqrt{n} = 6/\\sqrt{36} = 1$ hour, so $\\bar X$ is approximately $N(15, 1)$. The z-score for 17 hours is $(17-15)/1 = 2$, and $P(Z > 2) \\approx 0.0228$. So there is roughly a 2.3% chance that a random sample of 36 students shows an average above 17 hours, even though individual students' study hours are far from bell-shaped."
  - q: "Survey A asks 100 randomly chosen residents about their commute time. Survey B asks 100,000 people who volunteered through a website pop-up. Why doesn't the central limit theorem make Survey B more trustworthy?"
    a: "The central limit theorem describes the shape and spread of the sampling distribution once you already have random sampling: it says the sample mean clusters more tightly around whatever it is estimating as $n$ grows. It says nothing about which value that is. Survey B's huge sample size buys a very narrow band around a number distorted by who chose to click the pop-up, while Survey A's smaller, genuinely random sample gives a wider but honest band around the true commute time."
---

A phone manufacturer tests battery life on a random sample of 100 units
before quoting a number in an advertisement. Battery life across every unit
ever made is not bell-shaped: most batteries cluster near a typical life, a
few fail early, and a few run unusually long. The manufacturer's statistician
still uses the normal curve to build the advertised range. This chapter is
about why that is not a mistake.

## The idea

Two separate facts are doing the work here, and it pays to keep them apart.

**Averages settle down.** If you repeatedly draw larger and larger random
samples from a population and compute the mean each time, those sample means
get closer and closer to the true population mean $\mu$. This is the **law
of large numbers**, and it matches intuition: one battery tells you little,
but the average of 10,000 batteries is almost certainly close to the true
average life. This holds for any population with a genuine, finite average,
whatever its shape.

**Averages take a specific shape.** This is the surprising part. Take random
samples of size $n$ from *any* population with a well-defined average and a
finite typical spread, whether that population is skewed, lumpy, or has two
humps. Compute the sample mean $\bar X$ each time. For large enough $n$, the
distribution of $\bar X$ across all those samples looks like a normal curve,
centred at $\mu$ with a spread that shrinks as $n$ grows. This is the
**central limit theorem**, and it is the reason a bell-shaped tool works on
data that itself is not bell-shaped at all.

The first fact is worth watching happen. Draw observations one at a time and
plot the running mean as it goes, and you see it wander at first and then
settle. The last population in the picker is the exception that proves the
rule: the Cauchy distribution has no finite average for the running mean to
settle towards, and the line never stops jumping however many observations
you add.

```demo
{ "id": "lln-running-mean", "caption": "Watch the running mean settle, then switch the population to Cauchy and watch it refuse to." }
```

### How large is "large enough"

There is no single number, because the answer depends on how far the
population's shape is from symmetric. A rule of thumb used throughout
introductory statistics is $n \ge 30$, and it works well for populations that
are only mildly skewed. A population with a long tail, such as household
income or the size of insurance claims, can need a sample in the hundreds
before the normal curve becomes a good stand-in for the true sampling
distribution. The rule of thumb is a starting point, not a guarantee.

### A discrete cousin: the normal approximation to the binomial

A binomial count, such as the number of heads in $n$ coin flips or the
number of defective items in a batch, is a sum of many small yes/no
outcomes. The central limit theorem applies to sums as much as to
averages, so for large $n$ a binomial count is itself approximately normal.
Because the count only takes whole-number values while the normal curve is
continuous, you apply a **continuity correction**: treat the count $k$ as
covering the range from $k - 0.5$ to $k + 0.5$ before reading the normal
curve.

## The formulas you need

Write $\mu$ and $\sigma$ for the population mean and standard deviation, and
$n$ for the sample size.

The central limit theorem, as an approximation for the sample mean:

$$\bar X \approx N\!\left(\mu, \frac{\sigma^2}{n}\right)$$

Read this as: for large $n$, $\bar X$ behaves like a normal random variable
with mean $\mu$ and variance $\sigma^2/n$, regardless of the population's own
shape.

The z-score that turns a value of $\bar X$ into a standard normal reading,
using $\Phi$ for the standard normal cumulative distribution function:

$$Z = \frac{\bar X - \mu}{\sigma/\sqrt{n}}, \qquad P(\bar X \le x) \approx \Phi\!\left(\frac{x - \mu}{\sigma/\sqrt{n}}\right)$$

The normal approximation to a binomial count $X$ with $n$ trials and success
probability $p$, with the continuity correction built in:

$$P(X \le k) \approx \Phi\!\left(\frac{k + 0.5 - np}{\sqrt{np(1-p)}}\right)$$

Here $np$ is the mean of $X$ and $np(1-p)$ is its variance. This
approximation is workable once $np$ and $n(1-p)$ are both at least about 5.

## A worked example

An online retailer's profit per order is strongly right-skewed: most orders
bring a small profit, and a few bring a large one. The population mean is
$\mu = \$42$ and the population standard deviation is $\sigma = \$30$. A
manager samples $n = 100$ orders at random.

**Step 1.** Find the standard error of the sample mean.

$$\operatorname{SE}(\bar X) = \frac{\sigma}{\sqrt{n}} = \frac{30}{\sqrt{100}} = 3$$

**Step 2.** Treat $\bar X$ as approximately $N(42, 3^2)$, using the central
limit theorem. This is reasonable here because $n = 100$ is comfortably
large.

**Step 3.** Find the probability the sample mean exceeds $\$48$.

$$Z = \frac{48 - 42}{3} = 2, \qquad P(\bar X > 48) \approx P(Z > 2) \approx 0.0228$$

**Step 4.** Read what that means. Even though a single order's profit looks
nothing like a bell curve, there is only about a 2.3% chance that the average
of 100 orders tops $\$48$. The manager can treat "the average profit is close
to $\$42$, and a sample average above $\$48$ would be a genuine surprise" as a
defensible statement, built entirely on averaging, not on the shape of any
individual order.

## Common mistakes

- **Treating $n \ge 30$ as a strict cutoff.** It is a rough guideline. A more
  skewed population needs a larger sample before the normal shape becomes a
  trustworthy stand-in.
- **Assuming the population becomes normal.** The central limit theorem
  describes the sample *mean*. Individual measurements can stay exactly as
  skewed as ever.
- **Skipping the continuity correction.** Approximating a whole-number count
  with a continuous curve without shifting by 0.5 systematically biases the
  probability.
- **Applying the theorem to a population without a finite typical spread.**
  A handful of real-world quantities, such as certain financial returns, are
  so prone to extreme values that no ordinary sample size makes their average
  behave like a bell curve.
- **Using $\sigma$ in the formula when only $s$, the sample standard
  deviation, is available**, without acknowledging that substituting $s$
  makes the whole calculation an approximation, not an exact one.

## Stepping up

This tier stated the central limit theorem as a rule to apply: for large
$n$, $\bar X$ behaves like a normal curve centred at $\mu$ with spread
$\sigma/\sqrt{n}$. It did not say why, what "large" buys you in precise
terms, or what breaks when the population has no finite typical spread. The
undergraduate tier gives "settles down" and "takes a specific shape" two
separate, checkable definitions, proves the law of large numbers from an
inequality you can verify yourself, and derives the central limit theorem's
bell shape from the algebra of moment-generating functions.
