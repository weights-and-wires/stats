---
tier: school
minutes: 13
sources:
  - "12.pdf ch. 7"
  - "Weiss ch. 7"
questions:
  - q: "A tea-packing machine fills bags with weights that follow a normal distribution with mean 500 g and standard deviation 5 g. An inspector weighs a random sample of 25 bags and averages them, and does this over and over across many days. What are the mean and standard deviation of all those averages, taken together?"
    a: "The mean of the averages equals 500 g, the same as the mean of a single bag, because averaging does not shift where a distribution sits. The standard deviation of the averages is the standard error, $5/\\sqrt{25} = 1$ g. Repeating the sampling many times and averaging the results traces out this sampling distribution: centred on 500 g, spread of 1 g."
  - q: "Why is the sampling distribution of the sample mean narrower than the distribution of a single observation?"
    a: "A single bag's weight can miss the mean by a large amount in either direction with no contradiction. When you average 25 bags, the bags that happen to read high are likely to be balanced by others that read low, so the extremes cancel more than they reinforce. The result is a standard deviation that shrinks by a factor of $\\sqrt{n}$, which is why the average of 25 bags is a far more stable number than any one bag on its own."
  - q: "A supervisor wants to check whether a machine's output has become more variable than its 5 g specification allows, using the sample variance from 20 bags. Should she reach for the chi-square, t, or F distribution, and why?"
    a: "The chi-square distribution, because the question is about spread rather than about a mean. The quantity $(n-1)S^2/\\sigma^2$, built from the sample variance $S^2$ and the specified $\\sigma^2$, follows a chi-square distribution when the bag weights are normal, and that is the distribution that tells her how unusual her observed $S^2$ would be if the machine were still working to specification."
  - q: "Two inspectors each draw an independent random sample of 25 bags and get averages of 501 g and 498 g. A trainee claims the machine's true mean must be exactly 499.5 g, the average of the two averages. What is wrong with that claim?"
    a: "Both 501 g and 498 g are statistics, each a single draw from the sampling distribution of $\\bar X$, which is centred on the true mean but spreads around it. Averaging two such draws gives another number with its own sampling variability; it is not the true mean read off exactly. The trainee has replaced one estimate with another, more precise one, but has not eliminated the uncertainty, and should still report the combined estimate together with its own standard error."
---

A factory packs tea into bags marked 500 grams. The packing machine is well
calibrated, so the weight of any individual bag follows a bell-shaped, normal
distribution centred on 500 grams. Nobody can weigh every bag that comes off
the line, so a quality inspector weighs a random sample of 25 bags each hour
and works out that batch's average weight. Hour after hour, the average
bounces around a little: 499.8 grams one hour, 500.6 the next. This chapter is
about the pattern hiding inside that bounce.

## The idea

Call the weight of a single bag $X$. Because the machine is well calibrated,
$X$ follows a normal distribution with mean $\mu = 500$ grams and some
standard deviation $\sigma$ that measures how much one bag typically differs
from the next.

Imagine, instead of the one sample the inspector actually draws, drawing every
possible sample of 25 bags the factory could ever produce, and working out the
average weight $\bar X$ for each one. You would end up with a whole population
of averages, one for every possible sample. That population of averages has a
distribution of its own, and it is called the **sampling distribution** of
$\bar X$.

The sampling distribution is not a guess invented to make the arithmetic
tidier. It is a fact about $\bar X$, in the same way that a person's height is
a fact about that person. Two things are true about it whenever the underlying
bag weights are normal.

First, the sampling distribution of $\bar X$ is centred exactly on $\mu$, the
same value the individual bags are centred on. Averaging does not move where
the distribution sits.

Second, the sampling distribution of $\bar X$ is narrower than the
distribution of a single bag, by a factor of $\sqrt{n}$, where $n$ is the
sample size. A single bag reading 508 grams is unremarkable. An average of 25
bags reading 508 grams would be alarming, because averages of 25 wander far
less than single bags do. That narrowing is the whole reason sampling works: a
statistic built from several observations deserves more trust than any one of
the observations it is built from.

```demo
{ "id": "clt-sampler", "caption": "Draw repeated samples from a population and watch the sampling distribution of the mean settle in narrower than the population itself." }
```

The normal shape, and both facts above, hold this cleanly because the
individual bag weights are already normal. Nothing in this chapter tells you
what happens when they are not — that question belongs to the next chapter.

### Two more distributions, for two more jobs

The average is not the only statistic that deserves a distribution of its
own. Sometimes the question is about a sample's *spread*, or about whether two
samples are equally spread out, and the normal distribution alone does not
answer either one. Three further distributions keep turning up in these
questions, and each has a name.

The **chi-square distribution** describes how the sample variance $S^2$
behaves relative to the population variance $\sigma^2$, once scaled correctly.
Reach for it whenever the question is about spread rather than about a mean:
is this machine's output more variable than the specification allows?

The **t-distribution** looks like a normal distribution with heavier tails,
and it takes over from the normal distribution exactly when $\sigma$ is
unknown and has to be estimated from the same sample, using $S$ in its place.
Because $S$ carries its own uncertainty, the resulting statistic wanders
further than a true normal variable would, and the t-distribution accounts for
that extra wandering.

The **F-distribution** compares two variances to each other, built from the
ratio of two independent chi-square results. Reach for it when the question is
whether two groups, such as two production lines, are equally variable.

## The formulas you need

Write $\mu$ and $\sigma$ for the population mean and standard deviation of a
single observation, and $n$ for the sample size.

The mean of the sampling distribution of $\bar X$, equal to the population
mean:

$$\mathbb{E}[\bar X] = \mu$$

The standard deviation of the sampling distribution of $\bar X$, called the
standard error:

$$\operatorname{SE}(\bar X) = \frac{\sigma}{\sqrt{n}}$$

When the population is normal, $\bar X$ itself is normal, so it can be
standardised exactly as a single observation would be:

$$Z = \frac{\bar X - \mu}{\sigma/\sqrt{n}} \sim N(0,1)$$

When $\sigma$ is unknown and replaced by the sample standard deviation $S$,
the standardised statistic no longer follows a normal distribution. Instead it
follows a t-distribution with $n-1$ degrees of freedom:

$$T = \frac{\bar X - \mu}{S/\sqrt{n}} \sim t_{n-1}$$

The quantity $n - 1$ is called the **degrees of freedom**. It appears because
computing $S$ from the same sample that produced $\bar X$ uses up one piece of
independent information.

## A worked example

A tea-packing machine fills bags with weights that follow a normal
distribution with mean $\mu = 500$ grams and standard deviation $\sigma = 5$
grams. An inspector weighs a random sample of 25 bags and wants the
probability that their average comes out above 502 grams.

**Step 1.** Find the standard error of the sample mean.

$$\operatorname{SE}(\bar X) = \frac{5}{\sqrt{25}} = \frac{5}{5} = 1 \text{ gram}$$

**Step 2.** Standardise 502 grams using the sampling distribution's own mean
and standard deviation.

$$Z = \frac{502 - 500}{1} = 2$$

**Step 3.** Look up the probability that a standard normal variable exceeds 2.
From the standard normal table, $P(Z > 2) \approx 0.0228$.

**Step 4.** Read what that means. Only about 2.3% of all possible samples of
25 bags would average above 502 grams, if the machine is running to
specification. A sample that does average above 502 grams is not impossible,
but it is unusual enough to be worth a second look at the machine.

## Common mistakes

- **Treating one bag's standard deviation as the average's standard
  deviation.** The single-bag standard deviation is $\sigma = 5$ grams; the
  standard deviation of an average of 25 bags is $\sigma/\sqrt{25} = 1$ gram.
  Confusing the two makes an ordinary sample average look far more surprising
  than it is.
- **Assuming $\bar X$ is normal no matter what the individual bags look
  like.** The exact result in this chapter needs the population itself to be
  normal. A skewed population needs a different argument, covered later.
- **Using $Z$ when $\sigma$ is unknown.** With only the sample standard
  deviation $S$ available, the correct statistic is $T$, with a t-distribution,
  not $Z$ with a normal distribution. For small samples, the two give
  noticeably different answers.
- **Believing a bigger sample moves the centre.** A larger sample narrows the
  sampling distribution of $\bar X$ but never shifts where it is centred. More
  data buys precision around $\mu$; it does not change what $\mu$ is.
- **Mixing up $n$ and $n-1$.** The degrees of freedom for the t-distribution
  is $n - 1$, not $n$, and using the wrong one shifts every probability read
  off a table.

## Stepping up

This tier stated that $\bar X$ is normal with mean $\mu$ and standard
deviation $\sigma/\sqrt{n}$, and that the chi-square, t, and F distributions
exist, without showing why any of it holds. The undergraduate tier proves the
normal result using moment generating functions, shows exactly how the
chi-square distribution falls out of the sample variance, and builds the t and
F distributions from normal and chi-square pieces. It also explains a fact
this tier used without comment: that $\bar X$ and $S^2$, computed from the
same sample, turn out to be independent of each other, which is what lets the
t-distribution be built from them at all.
