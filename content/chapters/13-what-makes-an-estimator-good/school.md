---
tier: school
minutes: 12
sources:
  - "12.pdf ch. 8"
  - "Weiss ch. 8"
questions:
  - q: "Priya's sample mean and Rohan's sample median are both unbiased estimators of the population's centre for a symmetric population. Does that mean either one is fine to use?"
    a: "No. Unbiasedness only says that if you repeated the survey many times, the average of all those estimates would land on the true centre. It says nothing about how far a single estimate typically strays. Two unbiased recipes can still differ a great deal in how much they scatter from sample to sample, and the one that scatters less is the more precise choice for a single survey."
  - q: "An analyst always reports \"30 minutes\" as the average commute time, no matter what the survey says. What is wrong with this estimator, even though it never changes from sample to sample?"
    a: "It has no scatter at all, but that is not the same as being good. Unless the true average commute time happens to be exactly 30 minutes, this estimator is wrong by the same fixed amount every single time, and no amount of extra data corrects it. A perfectly steady guess aimed at the wrong number is still a bad guess."
  - q: "Why does the sample mean usually beat the sample median for estimating the centre of ordinary data, but not when a few commuters report absurdly long journeys?"
    a: "For most well-behaved populations, the sample mean bounces around less from sample to sample than the sample median does, so it is the more precise of the two. A few extreme values pull the mean a long way because every value enters the average with equal weight, while the median barely moves because it only looks at where the middle value falls. Once extreme values are common, the median's steadiness against them can outweigh the mean's usual edge in precision."
  - q: "A wildlife survey assumes the time between sightings of a rare bird follows an exponential distribution with rate $\\lambda$. Ten gaps between sightings, in hours, sum to 40 hours. Use the method of moments to estimate $\\lambda$."
    a: "The population mean of an exponential distribution is $1/\\lambda$, so the method of moments sets the sample mean equal to $1/\\lambda$ and solves for $\\hat\\lambda$. The sample mean is $\\bar x = 40/10 = 4$ hours, so $\\hat\\lambda = 1/\\bar x = 1/4 = 0.25$ sightings per hour."
---

Suppose your class is asked to estimate the average daily commute time for
everyone in your school. Priya surveys forty students and reports their
average. Rohan surveys the same forty students and reports the middle value,
once their answers are lined up from shortest to longest. Both numbers are
honest attempts at the same target, computed from the same data, and they do
not agree. This chapter is about which number deserves more trust, and why
"trust" is something you can measure rather than argue about.

## The idea

Two words matter here: **estimator** and **estimate**. An estimator is the
recipe — "average the sample", "take the middle value" — and the estimate is
the number that recipe produces from your particular forty students. Follow
the same recipe on a different forty students and you get a different
estimate, which is the whole reason the last two chapters bothered to treat a
statistic as something that varies from sample to sample rather than as one
fixed number.

### Is the recipe aimed at the right target?

Imagine repeating Priya's survey thousands of times, each time with a fresh
batch of forty students, and each time writing down her average. Some of those
averages land above the school's true average commute time, some below,
purely from the luck of who got picked. An estimator is **unbiased** when
those overs and unders cancel out exactly, so that the average of every
repeated estimate equals the parameter you are chasing. For a population where
commute times spread out roughly symmetrically around the middle, both the
sample mean and the sample median turn out to be unbiased for the population's
centre. Neither recipe carries a systematic tilt.

Unbiasedness alone does not settle the argument, and a bad recipe shows why.
Suppose a third analyst always reports "30 minutes", never looking at the
survey at all. That guess never wobbles, so it has no scatter whatsoever, but
unless the true average happens to be exactly 30 minutes, it misses by the
same amount every time, in the same direction. Steadiness is not the same
thing as accuracy.

### How much does the recipe wander?

Unbiasedness says a recipe is centred correctly on average, not that any one
estimate sits close to the truth. The remaining question is how far a typical
estimate strays, which is a question about spread rather than centring. A
recipe whose estimates cluster tightly together from one survey of forty to
the next is **precise**; one whose estimates jump around widely is not.

For most commute-time-like populations, the sample mean happens to bounce
around less than the sample median computed from the same forty students,
which is why the mean is usually the first choice. That is not a law of
nature. If a handful of students commute two or three hours because they live
far away, those extreme values drag the mean a long way from sample to
sample, because every value pulls on the average with equal weight. The median
barely reacts, because it only cares which value sits in the middle. Which
recipe wins depends on the shape of the population you are sampling, and
weighing precision against a recipe's resistance to extreme values is a
trade-off you have to make on purpose, not by habit.

### A recipe for building an estimator: the method of moments

So far this chapter has judged recipes that already existed. The **method of
moments** builds one when no obvious candidate is at hand. The recipe: find a
fact connecting the population's mean to the parameter you want, then put the
sample mean in place of the population mean and solve for the parameter.

## The formulas you need

Write $x_1, \dots, x_n$ for your $n$ measurements, and $x_{(1)} \le x_{(2)} \le
\dots \le x_{(n)}$ for the same values sorted from smallest to largest.

The **sample mean**, an estimator of the population mean $\mu$:

$$\bar x = \frac{1}{n}\sum_{i=1}^n x_i$$

The **sample median**, an estimator of the population's middle value, read off
the sorted list:

$$\text{median} = \begin{cases} x_{((n+1)/2)} & \text{if } n \text{ is odd} \\[4pt] \dfrac{x_{(n/2)} + x_{(n/2+1)}}{2} & \text{if } n \text{ is even} \end{cases}$$

The **method of moments recipe**: start from a fact of the form "the
population mean equals some expression in $\theta$", written
$\mathbb{E}[X] = g(\theta)$, then solve $\bar x = g(\hat\theta)$ for
$\hat\theta$.

For a population where waiting times between events follow an exponential
distribution, the population mean is $1/\lambda$, so the recipe gives:

$$\hat\lambda = \frac{1}{\bar x}$$

## A worked example

A bus company assumes that the distance between consecutive breakdowns of a
fleet vehicle follows an exponential distribution with rate $\lambda$
breakdowns per thousand kilometres. A mechanic logs the distances, in
thousands of kilometres, between eight consecutive breakdowns: 2.1, 3.4, 1.2,
4.5, 2.8, 1.9, 3.0, 2.1.

**Step 1.** Add the eight values.

$$2.1 + 3.4 + 1.2 + 4.5 + 2.8 + 1.9 + 3.0 + 2.1 = 21.0$$

**Step 2.** Divide by $n = 8$ to get the sample mean.

$$\bar x = \frac{21.0}{8} = 2.625 \text{ thousand km}$$

**Step 3.** Apply the method of moments formula for the exponential
distribution.

$$\hat\lambda = \frac{1}{\bar x} = \frac{1}{2.625} \approx 0.381$$

**Step 4.** Read what the number means. The estimated breakdown rate is about
0.38 breakdowns per thousand kilometres, which is the same information as
saying a breakdown happens roughly every 2.6 thousand kilometres on average.

## Common mistakes

- **Treating "unbiased" as "always accurate".** An unbiased estimator is
  correct on average across many repeated samples. Any single estimate from it
  can still land far from the truth.
- **Preferring the recipe with the smallest scatter without checking what it
  is centred on.** A very steady estimator aimed at the wrong number, such as
  always reporting 30 minutes, is worse than a slightly noisier one aimed at
  the right number.
- **Confusing the estimator with the estimate.** "The sample mean" is a
  recipe that works on any dataset of the right kind. "6.2 hours" is the
  number that recipe produced from one particular sample. Reusing the number
  as if it were the recipe leads to nonsense the moment you get new data.
  Reusing the recipe's name for the number blurs a distinction the rest of
  this book depends on.
- **Assuming the mean is always the right choice of centre.** For populations
  with a few extreme values, such as household incomes or repair costs, the
  median or a trimmed mean often serves the reader better than the ordinary
  mean, even though the mean is the usual default.
- **Applying the method of moments to the wrong fact.** Matching sample
  variance to a formula built for the population mean, or the reverse, gives
  an estimator that solves an equation nobody asked for.

## Stepping up

This tier told you that unbiasedness and precision both matter, without
attaching a number to either. The undergraduate tier writes bias as
$\mathbb{E}[\hat\theta] - \theta$ and variance as a computable quantity, then
combines the two into a single measure, the mean squared error, so that
"Priya's average beats Rohan's median" becomes a calculation rather than an
impression. It goes further and shows, with the algebra worked out, that an
estimator carrying a small amount of bias can have a smaller mean squared
error than a perfectly unbiased rival — turning the trade-off this tier only
named into something you can compute and defend.
