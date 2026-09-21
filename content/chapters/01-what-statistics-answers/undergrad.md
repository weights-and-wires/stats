---
tier: undergrad
minutes: 14
sources:
  - "Wackerly §1.1–1.6"
  - "Wackerly §2.12"
  - "Weiss ch. 1"
questions:
  - q: "Why does treating the sample as $n$ random variables, rather than as $n$ numbers, change what you are able to prove?"
    a: "A list of numbers has no distribution, so there is nothing to compute about it beyond arithmetic. Once $X_1,\\dots,X_n$ are random variables with a common distribution, any statistic built from them is a function of random variables and therefore a random variable itself. It has a mean, a variance, and a distribution, so you can say how often it lands within a given distance of $\\theta$ before you collect any data."
  - q: "Show that $\\operatorname{Var}(\\bar X) = \\sigma^2/n$ needs independence but not normality."
    a: "Write $\\operatorname{Var}(\\bar X) = n^{-2}\\operatorname{Var}(\\sum X_i)$. For independent variables the variance of a sum is the sum of the variances, giving $n^{-2} \\cdot n\\sigma^2 = \\sigma^2/n$. Nothing in that argument used the shape of the distribution, only that the variance exists and the covariances vanish. Dependence breaks it: positively correlated observations add covariance terms and inflate the variance above $\\sigma^2/n$."
  - q: "A sample of 1,000 is drawn from a population of 10,000 without replacement. Is $\\operatorname{Var}(\\bar X) = \\sigma^2/n$ exact?"
    a: "No. Sampling without replacement makes the draws dependent, and the correct variance carries the finite population correction $(N-n)/(N-1)$, giving $\\operatorname{Var}(\\bar X) = (\\sigma^2/n)\\cdot(N-n)/(N-1)$. With $n/N = 0.1$ the correction multiplies the variance by about 0.9, so the standard error is about 5% smaller than the independent formula says. The correction matters once the sampling fraction rises above roughly 5%."
  - q: "Why is bias not reduced by increasing the sample size, while sampling error is?"
    a: "Sampling error is the standard deviation of $\\hat\\theta$ around its own expectation, and for an average of independent draws that standard deviation is $\\sigma/\\sqrt{n}$, which goes to zero. Bias is the gap between $\\mathbb{E}[\\hat\\theta]$ and $\\theta$, and it is a property of the sampling scheme rather than of $n$. If your frame excludes a group, the expectation of your estimator converges to a target that is the wrong target, and no amount of data moves it."
---

The school tier gave you a rule: draw at random, and your error becomes
predictable. It gave you $\operatorname{SE}(\bar x) = \sigma/\sqrt{n}$ as a
formula to apply. Neither claim was explained, and neither is obvious. This
tier does the work by changing what a sample is.

The change is small to state and large in consequence. Stop thinking of a
sample as $n$ numbers you happen to have. Think of it as $n$ random variables,
whose values you have seen. A list of numbers admits arithmetic and nothing
else. A collection of random variables admits probability, and probability is
what turns a guess into a claim with a known failure rate.

## What you already know

- A random variable is a function from outcomes to real numbers, with a
  distribution attached.
- Expectation is linear: $\mathbb{E}[aX + bY] = a\mathbb{E}[X] + b\mathbb{E}[Y]$,
  with no assumption about dependence.
- For independent $X$ and $Y$, $\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y)$.
- $\operatorname{Var}(aX) = a^2\operatorname{Var}(X)$.
- A distribution can be summarised by its mean $\mu$ and variance $\sigma^2$
  when both exist.

## The sampling model

Write the population as a distribution $F$ rather than as a list. The
quantities you want are functionals of $F$: the mean $\mu = \mathbb{E}[X]$, the
variance $\sigma^2$, a proportion $p = P(X \in A)$, a median. Call the one you
want $\theta$.

A **random sample of size $n$** from $F$ is a collection $X_1,\dots,X_n$ of
independent random variables, each with distribution $F$. The shorthand is
i.i.d., for independent and identically distributed. Identically distributed
says every observation comes from the same population. Independent says no
observation tells you anything about another.

A **statistic** is any function $T(X_1,\dots,X_n)$ that does not depend on
unknown parameters. Because it is a function of random variables, a statistic
is itself a random variable, with its own distribution. That distribution is
called the sampling distribution, and it is the central object of the next
several chapters.

An **estimator** is a statistic you intend as a guess at $\theta$. Write it
$\hat\theta$. The distinction between $\hat\theta$, a random variable, and
$\hat\theta(x_1,\dots,x_n)$, the number you computed from your data, is worth
keeping in your notation: the first is what you reason about, the second is
what you report.

## The two moments of the sample mean

Take $\hat\theta = \bar X = n^{-1}\sum_i X_i$ as an estimator of $\mu$.

For the mean, use only linearity of expectation:

$$\mathbb{E}[\bar X] = \frac{1}{n}\sum_{i=1}^{n}\mathbb{E}[X_i] = \frac{1}{n}\cdot n\mu = \mu$$

An estimator whose expectation equals the parameter is **unbiased**. The sample
mean is unbiased for the population mean, and the argument needed neither
independence nor any distributional shape.

For the variance, independence does the work:

$$\operatorname{Var}(\bar X) = \frac{1}{n^2}\operatorname{Var}\left(\sum_{i=1}^{n} X_i\right) = \frac{1}{n^2}\sum_{i=1}^{n}\operatorname{Var}(X_i) = \frac{n\sigma^2}{n^2} = \frac{\sigma^2}{n}$$

The middle step is where independence enters: the variance of a sum splits into
a sum of variances only when the covariances vanish. Taking the square root
gives the standard error the school tier asserted:

$$\operatorname{SE}(\bar X) = \frac{\sigma}{\sqrt{n}}$$

The $\sqrt{n}$ is not a convention. It is what you get when variances add and
you divide by $n^2$.

## Bias and variance are different failures

Two numbers describe how an estimator misses. The **bias** is
$\operatorname{Bias}(\hat\theta) = \mathbb{E}[\hat\theta] - \theta$, the gap
between where the estimator points on average and the truth. The **variance**
$\operatorname{Var}(\hat\theta)$ is how much it moves from sample to sample.

The mean squared error combines them:

$$\operatorname{MSE}(\hat\theta) = \mathbb{E}[(\hat\theta - \theta)^2] = \operatorname{Var}(\hat\theta) + \operatorname{Bias}(\hat\theta)^2$$

The decomposition follows from adding and subtracting $\mathbb{E}[\hat\theta]$
inside the square and checking that the cross term vanishes.

This identity is why the school tier's warning about bias is not a matter of
taste. As $n$ grows, $\operatorname{Var}(\bar X) = \sigma^2/n \to 0$ while the
bias term does not move at all. A biased sampling scheme converges, rapidly and
confidently, to the wrong answer.

## Where sampling designs come from

A random sample requires a **sampling frame**: an enumerable list of the
population you can draw from. The frame is where most real bias originates,
because the frame and the population rarely coincide. A telephone frame misses
people without telephones. A frame of registered users misses people who left.

Given a frame, several designs give valid probability samples.

| Design | How it draws | Why you would |
|---|---|---|
| Simple random | Every subset of size $n$ equally likely | It is the baseline, and the formulas above hold exactly with replacement |
| Stratified | Split into strata, sample within each | Cuts variance when the strata differ from each other and are homogeneous inside |
| Cluster | Sample whole groups, measure everyone in them | Cuts cost when reaching a unit is expensive; raises variance |
| Systematic | Take every $k$th unit from a list | Cheap and adequate, unless the list has a period matching $k$ |

Stratification repays a sentence of arithmetic. If you split into $H$ strata
with weights $w_h$ and within-stratum variances $\sigma_h^2$, the stratified
estimator has variance $\sum_h w_h^2\sigma_h^2/n_h$. When most of the
population's variance lies *between* strata rather than inside them, that total
is far below $\sigma^2/n$. You bought precision by knowing something about the
population before you sampled.

## Assumptions and when they fail

- **Identically distributed.** The observations must come from one population.
  Pooling two schools with different sport cultures estimates a mixture
  parameter that describes neither school.
- **Independent.** Sampling without replacement from a finite population
  induces negative dependence, and the exact variance carries the finite
  population correction $(N-n)/(N-1)$. Below a 5% sampling fraction the
  correction is under 2.5% and you can drop it. Clustered data, repeated
  measures, and time-ordered data violate independence in the other direction,
  with positive correlation inflating the true variance above $\sigma^2/n$. An
  analysis that ignores this reports a standard error that is too small, which
  is the most common way a real study overstates its evidence.
- **Finite variance.** Everything above assumed $\sigma^2 < \infty$. For a
  Cauchy population it does not exist, and $\bar X$ has the same distribution
  as a single observation no matter how large $n$ is. Averaging buys nothing.
- **The frame equals the population.** Coverage error and non-response are not
  captured by any formula here. They enter as bias, and they are bounded only
  by argument about the mechanism, not by a calculation.
- **Measurement is accurate.** The model treats $X_i$ as the quantity of
  interest. A systematically mis-calibrated instrument shifts $\mathbb{E}[X_i]$
  away from $\mu$, which is bias by another route.

## A worked example

A university has $N = 12{,}000$ students. You want the mean weekly study hours
$\mu$, and a pilot study suggests $\sigma \approx 6$ hours.

**Sample size.** You want $\operatorname{SE}(\bar X) \le 0.5$ hours. Solving
$6/\sqrt{n} \le 0.5$ gives $\sqrt{n} \ge 12$, so $n \ge 144$.

**The correction.** With $n = 144$ out of $N = 12{,}000$, the sampling fraction
is 1.2%, so $(N - n)/(N - 1) = 0.988$. The correction shaves 0.6% off the
standard error, and you drop it.

**Stratification.** Suppose you know the year of study for everyone, and that
final-year students study far more. Split into four strata of 3,000 with
weights $w_h = 0.25$ and within-year standard deviations near 3.5 hours rather
than 6. Allocating $n_h = 36$ to each stratum gives

$$\operatorname{Var}(\bar X_{\text{strat}}) = \sum_{h=1}^{4} \frac{0.25^2 \times 3.5^2}{36} = 4 \times \frac{0.0625 \times 12.25}{36} = 0.085$$

so the standard error is $\sqrt{0.085} = 0.29$ hours, against 0.5 for a simple
random sample of the same size. Knowing the year of study before sampling was
worth roughly a tripling of the sample size.

## Stepping up

This tier took the population as a distribution $F$ and the parameter as a
functional of it, without asking what a distribution is as a mathematical
object or what it means for a model to be a *family* of them. The postgraduate
tier makes both precise. A statistical model becomes a family
$\mathcal{P} = \{P_\theta : \theta \in \Theta\}$ on a measurable space, an
estimator becomes a measurable map into $\Theta$, and questions you cannot
phrase here become askable: whether two parameter values could ever be
distinguished by any amount of data, and what the i.i.d. assumption is really
standing in for.
