---
tier: school
minutes: 14
sources:
  - "12.pdf ch. 5–6"
  - "Weiss ch. 5–6"
questions:
  - q: "A factory finds that 4% of the bulbs it makes are defective. In a test batch of 15 bulbs, what is the probability that exactly one is defective?"
    a: "Use the binomial formula with $n = 15$, $p = 0.04$, $k = 1$: $P(X=1) = \\binom{15}{1}(0.04)^1(0.96)^{14} \\approx 15 \\times 0.04 \\times 0.565 \\approx 0.339$. About a 34% chance."
  - q: "A helpline receives complaint calls at an average rate of 3 per hour. Why is the number of calls in an hour modelled as Poisson rather than binomial?"
    a: "Binomial needs a fixed number of trials, each with the same two outcomes, such as 20 bulbs each either defective or not. A call can arrive at any instant during the hour, so there is no fixed number of trials to count. Poisson models a count of events over a continuous span of time or space, given only an average rate, which fits calls and not bulbs."
  - q: "Bulb lifetimes are normally distributed with a mean of 800 hours and a standard deviation of 50 hours. Roughly what percentage of bulbs last between 750 and 850 hours?"
    a: "750 and 850 are each exactly one standard deviation from the mean of 800. The 68-95-99.7 rule says about 68% of a normal distribution falls within one standard deviation of the mean, so about 68% of bulbs last between 750 and 850 hours."
  - q: "Why can you not use the binomial formula for the number of red balls drawn from a bag of 10 balls when you draw 4 without replacement?"
    a: "The binomial formula needs every draw to be independent with the same probability of success. Drawing without replacement changes the makeup of the bag after each draw, so the probability of red on the second draw depends on what came out first. The trials are neither independent nor identical, so the binomial formula does not apply."
---

A company manufactures light bulbs by the million. Three different questions
about this company each need a different kind of distribution. How many
bulbs in today's test batch of 20 will be defective? How many complaint
calls will the helpline receive tomorrow? How long will a given bulb last
before it burns out? All three describe randomness, and none of them
describes the same kind of randomness.

## The idea

Start with the simplest of the three questions: is a single bulb defective,
yes or no? A trial with exactly two outcomes, defective or not, with a fixed
probability $p$ of the outcome you are counting, is called a **Bernoulli
trial**. Testing 20 bulbs is 20 Bernoulli trials, and if the trials are
independent and share the same $p$, the count of defective bulbs among them
is a **binomial** random variable. Independence matters: it holds when each
bulb's fate does not affect any other's, which is reasonable when the bulbs
come from a long, uniform production line.

The complaint calls are a different kind of counting. There is no fixed
number of calls to test one by one, only a rate: calls arrive at random
moments, at an average of, say, 5 a day, and each moment is essentially
independent of the last. A count of events like this, over a fixed span of
time or space, given only an average rate, is a **Poisson** random variable.
The Poisson also turns up as a shortcut for the binomial itself, whenever $n$
is large and $p$ is small: testing 10,000 bulbs at a 0.02% defect rate is,
in practice, indistinguishable from a Poisson count with the same average
number of defects.

The bulb lifetime is different again. It is not a count at all, but a
measurement that can take any value on a continuum. Plotted for thousands of
bulbs, lifetimes pile up into a symmetric bell shape centred on the average
lifetime, thinning out equally in both directions. This is the **normal**
distribution, and it is the standard shape for a measurement built from many
small, independent sources of variation, such as tiny differences in
filament thickness and gas pressure. Its spread is described by a rule
worth memorising: about 68% of a normal distribution's values fall within
one standard deviation of the mean, about 95% within two, and about 99.7%
within three. To compare a normal value against this rule, or against a
printed table, convert it to a **standard score** $Z$ that counts how many
standard deviations it sits from the mean.

```demo
{ "id": "distribution-explorer", "caption": "Move the sliders on the binomial, Poisson, and normal distributions and watch each shape respond to its parameters." }
```

## The formulas you need

Write $n$ for the number of trials, $k$ for the count you want the
probability of, and $p$ for the probability of the outcome you are counting
on a single trial.

The binomial probability of exactly $k$ successes in $n$ trials:

$$P(X=k) = \binom{n}{k}p^k(1-p)^{n-k}, \qquad k = 0, 1, \dots, n$$

The binomial's mean and variance:

$$\mu = np, \qquad \sigma^2 = np(1-p)$$

The Poisson probability of exactly $k$ events, given an average rate
$\lambda$ over the span you are counting:

$$P(X=k) = \frac{e^{-\lambda}\lambda^k}{k!}, \qquad k = 0, 1, 2, \dots$$

The Poisson's mean and variance, which are equal, both $\lambda$:

$$\mu = \lambda, \qquad \sigma^2 = \lambda$$

The standard score, which converts a normal value $x$ with mean $\mu$ and
standard deviation $\sigma$ into the number of standard deviations it sits
from the mean:

$$Z = \frac{x-\mu}{\sigma}$$

## A worked example

**A binomial probability.** The factory's defect rate is 4%. In a test batch
of 15 bulbs, what is the probability that exactly one is defective?

Here $n = 15$, $p = 0.04$, $k = 1$.

$$P(X=1) = \binom{15}{1}(0.04)^1(0.96)^{14} = 15 \times 0.04 \times 0.565 \approx 0.339$$

There is roughly a 34% chance that exactly one bulb in the batch is
defective.

**A normal probability.** Bulb lifetimes are normally distributed with a
mean of 800 hours and a standard deviation of 50 hours. What is the
probability that a given bulb lasts less than 750 hours?

**Step 1.** Standardise 750 hours.

$$Z = \frac{750 - 800}{50} = -1$$

**Step 2.** Read the standard normal table at $Z = -1$, which gives 0.1587.

The probability that a bulb lasts less than 750 hours is about 15.9%. A
bulb failing before 750 hours is not rare, but it is well short of typical.

## Common mistakes

- **Using the binomial formula when trials are not independent.** Drawing
  bulbs for testing without replacement from a small, already-thin batch
  changes the defect rate as you go, and the binomial formula assumes it
  stays fixed.
- **Confusing a count of rare events with a count of fixed trials.**
  Complaint calls have no natural $n$ to plug into the binomial formula.
  Reach for Poisson whenever the question is "how many events in this span"
  rather than "how many successes out of this many tries."
- **Standardising with the wrong sign.** $Z = (x-\mu)/\sigma$, not
  $(\mu-x)/\sigma$. Getting the sign backwards flips which tail of the table
  you should be reading.
- **Assuming any bell-shaped histogram is normal.** Bulb lifetimes cannot go
  below zero, so the normal model is only an approximation near the low
  tail, however well it fits everywhere else. A real distribution's limits
  are worth checking before trusting the model at its edges.
- **Mixing up which family has which spread.** The binomial's variance is
  $np(1-p)$, not $np$, and of these two counts only the Poisson forces mean
  and variance to be equal.

## Stepping up

Every formula in this chapter was handed to you, not built. The
undergraduate tier constructs the binomial from the Bernoulli trials that
make it up, shows exactly why pushing a binomial to its limit produces the
Poisson formula rather than a merely similar one, and proves that a waiting
time with no memory of the past has the shape called exponential. It also
introduces the families this tier had no room for: geometric, negative
binomial, hypergeometric, uniform, exponential, gamma, and beta. Once each
family is built from its own random experiment rather than stated as a
formula, you can tell which one a new problem needs before you have seen it
solved.
