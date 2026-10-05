---
title: Likelihood
subtitle: The likelihood function, its peak, and the sharpness of the peak
notes: |
  This session turns the school-level recipe into a general tool. We define
  the likelihood of a whole sample, find its maximum for three models, see one
  where calculus fails, and measure how much to trust the answer through the
  curvature of the peak. Expect to leave with a standard error, not only an
  estimate.
---

# Introduction

From a recipe to a general method.

Note:
We open with a problem from operations, recall what the school tier gave us, and
set out the route.

### An estimate is not enough {#hook}

An engineer times five gaps between arrivals at a queue: 2.1, 0.7, 3.4, 1.2, 0.9 minutes.

- She wants the arrival rate $\lambda$
- Her manager wants to know how far to trust it
- Next quarter she will fit a model with two unknowns

> [!KEY] Which parameter value makes the data you saw least surprising, and how sharply do the data prefer it?

Note:
Here is the problem we solve by the end of the session. One number for the rate
is half the answer; a manager also wants the plus or minus. And the recipe has
to survive models with more than one unknown, and models where the derivative
trick fails. Keep this queue in mind; it returns as the worked example.

### What you already know {#already-know book=s-what-you-already-know}

- A density $f(x;\theta)$ describes the data for a fixed $\theta$
- Independent sample: the joint density is $\prod_{i=1}^n f(x_i;\theta)$
- A log never moves the location of a maximum
- An estimator is unbiased when $\mathbb{E}[\hat\theta] = \theta$
- School tier: $\hat p = x/n$ and $\hat\lambda = \bar x$, stated without conditions

Note:
These are the tools we need. The product rule for independent samples carries
the whole chapter. The last chapter judged estimators by bias and variance; this
one builds them. The school tier found two tidy formulas but never said what
happens with two parameters, or when the maximum is not where the derivative
vanishes. That is today's work.

### Roadmap {#roadmap}

```mermaid
flowchart LR
  A["Likelihood and score"] --> B["Three models"]
  B --> C["Information and uncertainty"]
  C --> D["When it breaks"]
  D --> E["Summary"]
```

Note:
Four content stops. We define the object and its derivative. We solve three
models, one of which defeats calculus. We measure the sharpness of the peak and
turn it into a standard error. Then we list the assumptions and what goes wrong
without each. Let's define the likelihood.

# Likelihood and score

One formula read two ways, and its derivative.

Note:
This section sets up the vocabulary: likelihood, log-likelihood, score, and the
score equation.

## The likelihood

### One formula, two readings {#two-readings book=s-the-likelihood-function video=two-readings}

```mermaid
flowchart LR
  F["∏ f(xᵢ; θ)"] --> A["θ fixed, data vary: a probability model"]
  F --> B["data fixed, θ varies: the likelihood"]
  A --> C["How likely is each dataset?"]
  B --> D["How well does each θ explain my data?"]
```

Note:
This is the slide to state twice. The same product has two readings. Hold theta
still and it is a probability model, which tells you how likely different
samples are before you collect them. Hold the data still at what you observed
and let theta move, and it becomes the likelihood. Only the second reading ranks
parameter values against data you already have.

### The likelihood function {#likelihood-def book=s-the-likelihood-function video=two-readings}

$$L(\theta \mid x_1,\dots,x_n) = \prod_{i=1}^n f(x_i;\theta)$$

- A function of $\theta$, with the data held fixed
- Not a function of the data
- Not a probability of anything, even though it is built from one

> [!QUESTION] Why insist on which side is fixed?
> Because only the data-fixed reading answers "which $\theta$ fits what I saw?". The other reading answers a question you ask before collecting data.

Note:
Give the formal definition. The three bullets are the three things it is not
allowed to be confused with. In particular, integrating L over theta does not
give one, so it cannot be read as a probability distribution for theta. Next we
take its log and differentiate.

## The score

### Log-likelihood and score {#score-def book=s-the-score-and-the-maximum video=score}

$$\ell(\theta) = \sum_{i=1}^n \ln f(x_i;\theta), \qquad \ell'(\theta) = \frac{\partial}{\partial\theta}\sum_{i=1}^n \ln f(x_i;\theta)$$

- $\ell'(\theta)$ is the **score**
- A candidate $\hat\theta$ solves the **score equation** $\ell'(\theta) = 0$

Note:
The log turns the product into a sum of one term per observation, which is why
everything downstream is a sum and the law of large numbers and the central
limit theorem will apply later. The derivative of that sum has a name, the
score. Where the log-likelihood peaks in the interior, the score is zero. Let's
see that on real numbers.

### The score crosses zero at the peak {#score-example book=s-the-score-and-the-maximum video=score}

Clinic counts 3, 5, 4, 6, 2, Poisson: $\ell'(\lambda) = 20/\lambda - 5$.

```mermaid
xychart-beta
  title "Score of the Poisson clinic data"
  x-axis "λ" [2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6]
  y-axis "ℓ′(λ)" -2 --> 5
  line [5.0, 3.0, 1.67, 0.71, 0.0, -0.56, -1.0, -1.36, -1.67]
```

Positive while $\ell$ climbs, zero at $\hat\lambda = 4$, negative after.

Note:
These are the clinic counts from the school-level session. The log-likelihood is twenty log
lambda minus five lambda plus a constant, so the score is twenty over lambda
minus five. Where the log-likelihood climbs, the score is positive; past the
peak it is negative; it crosses zero at four, the average count. But a zero of
the score is not automatically a maximum.

### Necessary, not sufficient {#check-max book=d-four-ways-maximum-likelihood-misbehaves-with-numbers}

- After solving $\ell'(\theta) = 0$, confirm $\ell''(\hat\theta) < 0$
- Cauchy location model, data $-3$ and $3$: the score has roots $0$ and $\pm\sqrt 8$
- At $0$, $\ell''(0) = 0.32 > 0$: a local **minimum**
- Newton's method started at the sample mean, 0, stays at the wrong root

> [!QUESTION] Does this happen with real software?
> Yes. Optimisers report a stationary point; checking it is a maximum is your job.

Note:
This is the warning that matters most in practice. With two Cauchy observations
at minus three and three, the score vanishes at zero and at plus or minus root
eight, about 2.83. Zero is a dip between two equal peaks. Start Newton's method
at the sample mean and it never leaves. So always check the second derivative,
or compare against neighbours. Now three models.

# Three models

Normal, exponential, and a uniform where calculus fails.

Note:
Each model teaches one lesson: two parameters at once, a clean one-parameter
solution, and a maximum that the derivative cannot find.

## Normal, both parameters unknown

### The normal log-likelihood {#normal book=s-three-models-where-the-score-equation-earns-its-keep video=normal}

For $X_1,\dots,X_n \sim N(\mu,\sigma^2)$:

$$\ell(\mu,\sigma^2) = -\frac{n}{2}\ln(2\pi) - \frac{n}{2}\ln\sigma^2 - \frac{1}{2\sigma^2}\sum_{i=1}^n (x_i-\mu)^2$$

- Set $\partial\ell/\partial\mu = 0$: $\hat\mu = \bar x$
- Substitute $\bar x$, set $\partial\ell/\partial\sigma^2 = 0$:

$$\hat\sigma^2 = \frac{1}{n}\sum_{i=1}^n (x_i-\bar x)^2$$

Note:
With two unknowns the log-likelihood is a surface and the peak is a point. The
mu derivative only involves the last term, and it vanishes at the sample mean
whatever sigma squared is. Substituting x bar back and differentiating in sigma
squared gives the average squared deviation. Look at the denominator, because
the next slide is about it.

### Dividing by $n$, not $n-1$ {#divides-by-n book=s-three-models-where-the-score-equation-earns-its-keep video=divides-by-n}

```mermaid
xychart-beta
  title "E of σ̂² divided by σ², equal to (n − 1)/n"
  x-axis "n" [2, 3, 5, 10, 20, 50]
  y-axis "ratio" 0 --> 1
  bar [0.5, 0.667, 0.8, 0.9, 0.95, 0.98]
```

> [!QUESTION] So is the maximum likelihood estimate wrong?
> No. It maximises the probability of the data, not unbiasedness. $S^2$ optimises a different property.

Note:
The estimate is biased downward by the factor n minus one over n. At n equals
five with true variance four, it averages 3.2, four fifths of the truth. The
bias fades as n grows, as the bars show. This is not an error: maximum
likelihood never promised unbiasedness. Both estimators are defensible; each is
optimal for a different goal.

## Exponential

### The rate is one over the mean {#exponential book=s-three-models-where-the-score-equation-earns-its-keep video=exponential}

Density $f(x;\lambda) = \lambda e^{-\lambda x}$ for $x > 0$.

$$\ell(\lambda) = n\ln\lambda - \lambda\sum_{i=1}^n x_i, \qquad \ell'(\lambda) = \frac{n}{\lambda} - \sum_{i=1}^n x_i$$

Setting $\ell'(\lambda) = 0$ gives $\hat\lambda = n/\sum_i x_i = 1/\bar x$.

> [!TIP] $\ell''(\lambda) = -n/\lambda^2 < 0$ everywhere, so this root is the global maximum.

Note:
A clean one-parameter case. The log-likelihood has a log term and a linear
term, the score is n over lambda minus the total, and the root is one over the
sample mean. The second derivative is negative for every lambda, so there is no
doubt about it being a maximum. We will reuse that second derivative for the
standard error.

## Uniform, where calculus fails

### The likelihood of a uniform sample {#uniform book=s-three-models-where-the-score-equation-earns-its-keep video=uniform}

```mermaid
xychart-beta
  title "L(θ) for n = 5, largest observation 3.8, values × 1000"
  x-axis "θ" [3.0, 3.4, 3.6, 3.79, 3.8, 4.0, 4.4, 4.8, 5.2, 5.6, 6.0]
  y-axis "L(θ) × 1000" 0 --> 1.4
  line [0, 0, 0, 0, 1.262, 0.977, 0.606, 0.392, 0.263, 0.182, 0.129]
```

$L(\theta) = \theta^{-n}$ for $\theta \ge x_{(n)}$, zero below. Maximum: $\hat\theta = x_{(n)}$.

Note:
Density one over theta on zero to theta. If theta is smaller than any
observation, that observation was impossible, so the likelihood is zero. Above
the largest observation, it is theta to the minus n, which only decreases. The
peak sits at the jump, at the largest observation. The chart uses an
illustrative sample of five with maximum 3.8.

### Why the derivative misses it {#uniform-why book=s-three-models-where-the-score-equation-earns-its-keep video=uniform}

- $\theta^{-n}$ is strictly decreasing, so $\ell'(\theta) = -n/\theta$ never equals zero
- The support $[0,\theta]$ moves with $\theta$
- The maximum is at the edge of where $L$ is defined, not at a flat point

> [!QUESTION] How do I find a maximum like this?
> Inspect where the likelihood is non-zero and which way it slopes there. No derivative needed.

Note:
The score equation finds only interior flat points, and this likelihood has
none. The root cause is that the support depends on theta, which also breaks
the asymptotic theory later. When the parameter sets the range of the data,
think about the boundary before reaching for calculus. One more property
before we measure uncertainty.

## Invariance

### Relabel the axis, keep the peak {#invariance book=s-invariance-of-the-maximum-likelihood-estimate video=invariance}

For any one-to-one $g$, if $\eta = g(\theta)$ then $\hat\eta = g(\hat\theta)$.

- Reparameterising relabels the horizontal axis; the curve's heights do not change
- Normal model: $\hat\sigma = \sqrt{\hat\sigma^2}$, no separate derivation
- Likewise $\hat\theta^2$ estimates $\theta^2$ when $\theta > 0$

> [!QUESTION] Is this true of unbiased estimators too?
> No. $S^2$ is unbiased for $\sigma^2$, but $S$ is biased for $\sigma$. Invariance is a property of maxima, not of averages.

Note:
The likelihood at a parameter point does not care what you call that point. Relabel
the axis from sigma squared to sigma and the peak moves to the square root of
the old peak. This saves work: any one-to-one function of a maximum likelihood
estimate is the maximum likelihood estimate of that function. Unbiasedness has
no such property, since a square root of an unbiased estimate is biased by
Jensen's inequality.

# Information and uncertainty

How sharp is the peak, and what that says about error.

Note:
The location of the peak is the estimate. This section turns the shape of the
peak into a standard error.

## Fisher information

### Sharper peaks, surer estimates {#sharpness book=s-fisher-information-and-the-spread-of-the-estimate video=information}

```demo
{ "id": "likelihood-curve", "caption": "Increase the sample size and watch the log-likelihood peak sharpen around the same estimate." }
```

7 heads in 10 and 70 in 100 both peak at 0.7; the larger sample's peak is ten times as sharply curved.

Note:
Use the demo live. Start with a small sample, then increase it and watch the
curve narrow around the same peak. The curvature at the top is the quantity we
want: a sharply curved peak means the data strongly prefer one value, and a
flat one means many values fit almost as well. Next we give that curvature a
formula.

### Fisher information {#fisher book=s-fisher-information-and-the-spread-of-the-estimate video=information}

$$I(\theta) = -\mathbb{E}\left[\frac{\partial^2}{\partial\theta^2}\ln f(X;\theta)\right]$$

- A sample of $n$ carries $nI(\theta)$: the log-likelihood is a sum of $n$ identical terms
- One coin toss: $I(p) = 1/(p(1-p))$, about 4.76 at $p = 0.7$
- Ten tosses carry 47.6; a hundred carry 476

Note:
Fisher information is minus the expected second derivative of one
observation's log density, the average curvature. Because the log-likelihood
adds over observations, information adds too. For a Bernoulli toss the
information is one over p times one minus p, so at 0.7 it is about 4.76 per
toss. Ten times the data, ten times the information. Now, what does it buy?

### The estimate is approximately normal {#asymptotic book=s-fisher-information-and-the-spread-of-the-estimate video=approximately-normal}

Under regularity conditions, for large $n$:

$$\sqrt n(\hat\theta - \theta) \xrightarrow{d} N\!\left(0, \frac{1}{I(\theta)}\right)$$

So $\operatorname{Var}(\hat\theta) \approx 1/(nI(\theta))$.

> [!QUESTION] How large must $n$ be?
> It depends on the model. Exponential, $\lambda = 2$, $n = 50$: the formula gives 0.283; the true spread is 0.295, about 4% more.

Note:
More information, smaller variance, and the shape is normal. The conditions are
stated in the postgraduate tier; we list them at the end of this session. The
approximation is not exact: in the exponential case with fifty observations
the predicted standard deviation is 0.283 and simulation gives 0.295. Both the
bias and that gap shrink like one over n. Why one over the information?

### Why one over the information {#why-one-over-i book=d-why-the-variance-is-one-over-the-total-information}

Expand the score around the truth: $0 = \ell'(\hat\theta) \approx \ell'(\theta) + (\hat\theta - \theta)\ell''(\theta)$, so

$$\hat\theta - \theta \approx \frac{\ell'(\theta)}{-\ell''(\theta)}$$

- Numerator: a sum of $n$ mean-zero terms with variance $nI(\theta)$
- Denominator: close to $nI(\theta)$ by the law of large numbers
- Ratio: variance $nI/(nI)^2 = 1/(nI)$

Note:
Here is the idea in three lines. A first-order Taylor step writes the error as
the score divided by minus the second derivative. The score is a sum of
independent mean-zero pieces, so the central limit theorem makes it normal with
variance n I. The denominator settles near n I. Dividing gives variance one
over n I. The postgraduate tier makes every step rigorous.

## In practice

### Observed information and the standard error {#observed-info book=s-fisher-information-and-the-spread-of-the-estimate video=approximately-normal}

$\theta$ is unknown, so use the curvature of your own sample at the peak:

$$\widehat{\operatorname{SE}}(\hat\theta) = \frac{1}{\sqrt{-\ell''(\hat\theta)}}$$

> [!QUESTION] Observed or expected information?
> They can differ. Two Cauchy points at $\pm 3$: observed 1.78, expected 1, so SE 0.75 against 1. Many prefer the observed.

Note:
In practice you cannot evaluate I at the true theta. Either plug in theta hat,
or use the observed information, minus the second derivative of your
log-likelihood at its peak. For the exponential these coincide, because the
second derivative does not depend on the data. For the Cauchy example they do
not, and the observed version reflects how this particular sample is spread.
Let's apply it to the queue.

## Worked example: the queue

### Five waiting times: the estimate {#worked-estimate book=s-a-worked-example video=worked-example}

Data: 2.1, 0.7, 3.4, 1.2, 0.9 minutes, $n = 5$, total 8.3.

```mermaid
xychart-beta
  title "ℓ(λ) = 5 ln λ − 8.3λ"
  x-axis "λ" [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2, 1.4]
  y-axis "ℓ(λ)" -10 --> -7
  line [-9.707, -8.51, -7.901, -7.616, -7.534, -7.593, -7.756, -7.997, -8.3, -9.048, -9.938]
```

$\hat\lambda = 1/\bar x = 5/8.3 \approx 0.602$ arrivals per minute.

Note:
Back to the engineer. The five gaps total 8.3 minutes, so the mean gap is 1.66
and the rate estimate is its reciprocal, about 0.602 per minute. The chart
shows the log-likelihood peaking there. Notice how broad the peak is: five
observations do not pin the rate down tightly. The next slide puts a number on
that.

### Five waiting times: the standard error {#worked-se book=s-a-worked-example video=worked-example}

```python
import numpy as np
x = np.array([2.1, 0.7, 3.4, 1.2, 0.9])
lam_hat = 1 / x.mean()
se = 1 / np.sqrt(len(x) / lam_hat**2)
```

- $\ell''(\lambda) = -n/\lambda^2$, so observed information $= 5/0.602^2 \approx 13.8$
- $\widehat{\operatorname{SE}} = 1/\sqrt{13.8} \approx 0.269$
- Report: about 0.6 per minute, give or take roughly a quarter of that

Note:
The second derivative is minus n over lambda squared. At the estimate that is
about 13.8, and one over its square root is 0.269. So the rate is about 0.6 per
minute with a standard error near 0.27, a wide band, as five observations
deserve. The manager will then ask about the mean waiting time instead.

### From the rate to the mean wait {#delta book=d-why-the-variance-is-one-over-the-total-information}

- Invariance: the mean wait $1/\lambda$ is estimated by $1/\hat\lambda = \bar x = 1.66$ minutes
- Delta method: $\widehat{\operatorname{SE}}(g(\hat\theta)) = |g'(\hat\theta)|\,\widehat{\operatorname{SE}}(\hat\theta)$
- Here: $0.269/0.602^2 \approx 0.742$ minutes, equal to $\bar x/\sqrt n$

> [!QUESTION] Do I need a second fit for a function of the parameter?
> No. Invariance gives the estimate; one Taylor step gives its standard error.

Note:
Invariance hands you the point estimate for free. For its standard error,
multiply by the slope of the transformation at the estimate. Here that gives
0.742 minutes, which matches the standard error of a sample mean of
exponential data computed directly. Two routes, one answer. Now, when does all
this stop working?

# When it breaks

The assumptions behind the results, and what fails without each.

Note:
Every formula so far rests on conditions. This section names them and shows a
failure for each.

### Five assumptions {#assumptions book=s-assumptions-and-when-they-fail video=assumptions}

| Assumption | Broken by |
|---|---|
| True $\theta$ is an interior point | A true value on the edge, such as $p = 0$ |
| Support does not depend on $\theta$ | Uniform on $[0,\theta]$ |
| $0 < I(\theta) < \infty$ | A flat or undefined curvature |
| Identifiable model | Two $\theta$ values, same distribution |
| Fitted family contains the truth | Normal fitted to skewed data |

Note:
Read the table row by row. A true value on the edge of the parameter range
leaves no room for the estimate to scatter on both sides. The uniform example
breaks the second row: its support moves with theta, so its estimate converges
at rate n rather than root n, with no normal limit. Without positive finite information the variance formula has no scale.
Without identifiability the score cannot prefer one value. The last row is the
one most often ignored.

### Failures you will meet {#failures book=d-four-ways-maximum-likelihood-misbehaves-with-numbers}

- **Edge estimate.** 12 successes in 12 trials: $\hat p = 1$, and the SE formula reports 0
- **Same failure in logistic regression** when a covariate separates outcomes perfectly
- **Wrong family.** A normal fit to skewed data converges to the best-fitting normal, not a population quantity

> [!WARNING] A standard error of zero, or an estimate running off to infinity, signals a boundary problem, not certainty.

Note:
These are the cases that show up in real work. Twelve out of twelve gives an
estimate of one and an infinite observed information, so the standard error
reads zero: complete certainty from twelve trials, which is absurd. Logistic
regression with perfect separation is the same failure. And a misspecified
model still returns numbers, but they estimate the best approximation inside
the wrong family.

# Summary

What to keep, which tool to reach for, and what comes next.

Note:
Four slides: key ideas, formulas, a decision guide, and the thread into the
next chapter.

### Key ideas {#key-ideas video=where-next}

- The likelihood is the joint density read as a function of $\theta$, data fixed
- The estimate solves the score equation, and you check it is a maximum
- Normal variance divides by $n$; exponential rate is $1/\bar x$; uniform sits at $x_{(n)}$
- Invariance: $\widehat{g(\theta)} = g(\hat\theta)$
- Curvature at the peak is information; one over its square root is the standard error

Note:
Recap the arc. Fix the data, maximise over theta, check the maximum. The three
models each taught a lesson, the uniform most of all. Invariance saves
derivations. And the shape of the peak, not only its location, carries the
uncertainty. Next, the formulas on one slide.

### Formulas to remember {#formulas book=s-stepping-up}

| Quantity | Formula |
|---|---|
| Likelihood | $L(\theta \mid x) = \prod_i f(x_i;\theta)$ |
| Score equation | $\ell'(\theta) = 0$ |
| Normal | $\hat\mu = \bar x$, $\hat\sigma^2 = \frac1n\sum_i (x_i - \bar x)^2$ |
| Exponential | $\hat\lambda = 1/\bar x$ |
| Fisher information | $I(\theta) = -\mathbb{E}[\partial_\theta^2 \ln f(X;\theta)]$ |
| Standard error | $1/\sqrt{-\ell''(\hat\theta)}$ |

Note:
This is the reference card. The first two rows are the method, the middle two
are results, and the last two are the uncertainty. Point out that the
standard error formula uses the observed curvature, which is what software
reports.

### Which tool when {#which-tool book=d-when-the-score-equation-has-no-closed-form-gamma-rainfall-by-newton-s-method}

```mermaid
flowchart TD
  A["Does the support depend on θ?"] -->|yes| B["Inspect where L is non-zero"]
  A -->|no| C["Can you solve ℓ′ = 0 by algebra?"]
  C -->|yes| D["Solve, then check ℓ″ < 0"]
  C -->|no| E["Newton's method, as for the gamma"]
  D --> F["SE = 1 / √ observed information"]
  E --> F
```

Note:
This is the decision you make at the start of every fit. If the parameter sets
the range of the data, look at the boundary. Otherwise try to solve the score
equation. Most real models, the gamma among them, have no closed form, so you
iterate numerically. Either way, finish with the observed information.

### What's next {#whats-next book=s-stepping-up}

- The exponential likelihood used the data only through $\sum_i x_i$
- The normal used only $\bar x$ and $\sum_i (x_i - \bar x)^2$
- Next chapter: that pattern has a name, sufficiency, and a theory behind it
- Postgraduate tier: proofs of the score identity and asymptotic normality

> [!QUESTION] Why did the normal fit need only two numbers from the data?
> That is the next chapter's question. The answer is sufficiency.

Note:
Close on the pattern. Every likelihood today depended on the data through one
or two summaries, never the full list. The next chapter, Sufficiency and data
reduction, names that and builds a theory around it. The postgraduate tier
proves the results we asserted today. Open the floor for questions.
