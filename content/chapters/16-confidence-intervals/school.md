---
tier: school
minutes: 13
sources:
  - "12.pdf ch. 8"
  - "Weiss ch. 8"
questions:
  - q: "A courier company reports a 95% confidence interval for average delivery time as (36.0, 40.0) minutes. A manager says, \"There is a 95% chance the true average delivery time is between 36.0 and 40.0 minutes.\" Is the manager right?"
    a: "No. Once the interval is calculated, the true average either lies inside it or it does not; there is no probability left to talk about. The 95% describes the method: if you repeated the whole sampling and calculation process many times, about 95% of the intervals you built this way would contain the true average. This particular interval is one outcome of that method, not a 95%-likely guess."
  - q: "Why do you use a t-value instead of a z-value when your sample is small and you do not know the population standard deviation?"
    a: "Replacing the unknown population standard deviation with the sample standard deviation adds extra uncertainty, because the sample standard deviation is itself only an estimate. The t-distribution is shaped like the normal distribution but with heavier tails, which builds that extra uncertainty into the interval. With a small sample the heavier tails matter and the t-value is bigger than the matching z-value; as the sample grows past a few dozen, the t-value gets close enough to the z-value that the difference stops mattering."
  - q: "A survey of 200 voters finds that 120 support a policy. Compute a 95% confidence interval for the true proportion of all voters who support it."
    a: "The sample proportion is $\\hat p = 120/200 = 0.6$. The standard error is $\\sqrt{0.6 \\times 0.4 / 200} = \\sqrt{0.0012} \\approx 0.035$. The interval is $0.6 \\pm 1.96 \\times 0.035 \\approx 0.6 \\pm 0.068$, which runs from about 0.532 to 0.668. You can report this as: between roughly 53% and 67% of all voters support the policy, with 95% confidence in the method that produced this range."
  - q: "You want to shrink the margin of error of a mean estimate from 2 minutes to 1 minute, keeping everything else the same. By what factor must you increase the sample size?"
    a: "By a factor of four. The margin of error is $z_{\\alpha/2}\\sigma/\\sqrt n$, which shrinks with the square root of $n$. Halving the margin of error means you need $\\sqrt n$ to double, so $n$ itself must quadruple."
---

Suppose a courier company wants to know the average time it takes to deliver a
package across the city. Timing every single delivery would take months, so
instead the company times a sample of deliveries and works out an average from
that. The average alone is only half the story. The company also needs to say
how far that average might be from the true average across every delivery it
makes, and a confidence interval is the tool that says so.

## The idea

A **point estimate** is a single number computed from a sample, such as a
sample mean $\bar x$ or a sample proportion $\hat p$. It is your best single
guess at the parameter, but reporting only that number hides something
important: a different sample of the same size would have given a different
number. A point estimate on its own does not say how much to trust it.

A **confidence interval** fixes that. Instead of reporting one number, you
report a range, together with a **confidence level** such as 95%, which
describes how the range was built rather than describing this one range in
particular.

Here is the exact meaning, and it takes care to get right. Imagine repeating
the whole exercise many times: draw a new random sample, compute a new
interval the same way, and check whether it contains the true parameter. A 95%
confidence interval is built by a method that captures the true parameter in
about 95% of those repetitions. Once you have drawn your one sample and built
your one interval, the true parameter either lies inside it or it does not.
There is no percentage left to attach to that single interval.

**The reading that is wrong:** "there is a 95% chance the parameter lies in
this interval." The parameter is not random. It has one fixed value, and your
interval either contains it or misses it. What is random is which interval you
happened to get, because a different sample would have produced a different
range. The 95% belongs to the method, and it transfers to a specific interval
only in the sense that you trust the method that made it.

A wider interval says the data pinned the parameter down loosely. A narrower
interval, at the same confidence level, says the data pinned it down more
tightly, usually because the sample was bigger or less variable.

## The formulas you need

Write $\bar x$ for the sample mean, $n$ for the sample size, and $z_{\alpha/2}$
for the value that cuts off an area of $\alpha/2$ in each tail of the standard
normal curve. For 95% confidence, $\alpha = 0.05$ and $z_{\alpha/2} = 1.96$.

**Interval for a mean, standard deviation known** (or the sample is large
enough that the sample standard deviation $s$ is a good stand-in for it):

$$\bar x \pm z_{\alpha/2}\frac{\sigma}{\sqrt n}$$

**Interval for a mean, standard deviation unknown, sample small.** Replace $z$
with $t_{n-1,\alpha/2}$, the matching value from the t-distribution with
$n - 1$ degrees of freedom, and $\sigma$ with the sample standard deviation
$s$:

$$\bar x \pm t_{n-1,\alpha/2}\frac{s}{\sqrt n}$$

**Interval for a proportion.** Here $\hat p$ is the sample proportion of
"yes" answers:

$$\hat p \pm z_{\alpha/2}\sqrt{\frac{\hat p(1-\hat p)}{n}}$$

**Sample size for a target margin of error $E$.** Rearranging the first
formula for $n$:

$$n = \left(\frac{z_{\alpha/2}\,\sigma}{E}\right)^2$$

## A worked example

The courier company times 49 deliveries. The sample mean is $\bar x = 38$
minutes and the sample standard deviation is $s = 7$ minutes.

**Step 1. Compute the standard error.** With $n = 49$ treated as large enough
to use $s$ in place of $\sigma$:

$$\frac{s}{\sqrt n} = \frac{7}{\sqrt{49}} = \frac{7}{7} = 1 \text{ minute}$$

**Step 2. Build the 95% interval.**

$$38 \pm 1.96 \times 1 = 38 \pm 1.96$$

which runs from 36.04 to 39.96 minutes.

**Step 3. Read what that means.** The company can report: the average
delivery time across all deliveries is estimated at 38 minutes, and the
method used here would capture the true average in about 95% of repeated
samples of this size, giving a range of roughly 36.0 to 40.0 minutes.

**Step 4. Suppose the company wants the margin of error down to half a
minute.** Using the sample size formula with $\sigma \approx 7$:

$$n = \left(\frac{1.96 \times 7}{0.5}\right)^2 = (27.44)^2 \approx 753$$

Cutting the margin of error from 1.96 minutes to 0.5 minutes, a factor of
about four, needs the sample size to grow by a factor of about sixteen.

**Step 5. Suppose the company could only afford to time 10 deliveries**,
still with $s = 7$ and unknown $\sigma$. With $n - 1 = 9$ degrees of freedom,
the t-value for 95% confidence is $t_{9,0.025} = 2.262$, noticeably bigger
than 1.96. The margin of error becomes

$$2.262 \times \frac{7}{\sqrt{10}} \approx 2.262 \times 2.214 \approx 5.0 \text{ minutes}$$

giving an interval of roughly 33.0 to 43.0 minutes: much wider, because ten
deliveries pin the average down far less precisely than forty-nine do.

## Common mistakes

- **Reading "95% confidence" as a 95% chance for this particular interval.**
  Once the numbers are computed, the parameter is either in the interval or it
  is not. The 95% describes how often the method succeeds, not how likely this
  one attempt was to succeed.
- **Reaching for $z$ when the sample is small and the population standard
  deviation is unknown.** The correct interval then uses $t_{n-1,\alpha/2}$,
  which is wider, and the gap between $t$ and $z$ shrinks only as $n$ grows.
- **Treating the sample standard deviation and the standard error as the same
  number.** The standard deviation $s$ describes how spread out individual
  deliveries are. The standard error $s/\sqrt n$ describes how spread out the
  *average* would be across repeated samples, and it is always smaller.
- **Assuming a narrower interval means a better sample.** A narrower interval
  at the same confidence level usually means only a bigger sample or a less
  variable one. It says nothing about whether the sample itself was drawn
  fairly.
- **Forgetting that a confidence interval cannot fix a biased sample.** It
  only accounts for the ordinary luck of the draw. If the company only timed
  deliveries during quiet afternoons, no interval width repairs that.

## Stepping up

This tier handed you four formulas and told you which $z$ or $t$ value to
plug in, without showing where those formulas come from or why a mean needs
one recipe and a variance would need a completely different one. The
undergraduate tier derives every interval here from a single idea called a
pivotal quantity, and that same idea produces an interval for a variance,
too, using the chi-square distribution instead of the normal or t. It also
explains precisely when the proportion formula above breaks down for small
samples, and hands you a repair for it. Seeing the common method behind every
formula is what lets you build an interval for a parameter this chapter never
mentions.

```demo
{ "id": "confidence-coverage", "caption": "Draw many samples, build an interval from each one, and watch how many actually cover the true average." }
```
