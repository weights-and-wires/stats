---
tier: undergrad
minutes: 20
sources:
  - "Wackerly §9.7–9.8"
  - "Weiss ch. 8"
questions:
  - q: "Why does it matter that the likelihood is described as a function of $\\theta$ with the data fixed, rather than a function of the data with $\\theta$ fixed?"
    a: "The same formula, $\\prod_i f(x_i;\\theta)$, supports two different questions depending on which side you hold still. With $\\theta$ fixed, it is the probability model, and it tells you how likely different samples are before you collect data. With the data fixed at what you observed, it becomes the likelihood, a function of the candidate parameter, and only this second reading lets you rank parameter values by how well they explain the data you already have."
  - q: "For a sample from $\\text{Uniform}(0,\\theta)$, why does setting the derivative of the likelihood to zero fail to find the maximum likelihood estimate?"
    a: "The likelihood is $L(\\theta) = \\theta^{-n}$ for $\\theta \\ge x_{(n)}$ and zero otherwise, and $\\theta^{-n}$ is strictly decreasing wherever it is defined, so it has no interior point where its derivative vanishes. The maximum instead sits at the smallest value of $\\theta$ the data allows, which is $\\hat\\theta = x_{(n)}$, the largest observation. Ordinary calculus only locates a maximum where the function is stationary, and here it never is."
  - q: "A sample of size $n = 25$ from an exponential distribution gives observed information $-\\ell''(\\hat\\lambda) = 40$. What is the approximate standard error of $\\hat\\lambda$?"
    a: "The standard error from the observed information is $1/\\sqrt{-\\ell''(\\hat\\lambda)}$, so here it is $1/\\sqrt{40} \\approx 0.158$. This treats the curvature of the log-likelihood at its peak, evaluated at your own data, as a stand-in for the theoretical Fisher information, which is the practical way to report uncertainty since the true $\\lambda$ is unknown."
  - q: "If $\\hat\\theta$ is the maximum likelihood estimate of $\\theta$, why is $\\hat\\theta^2$ automatically the maximum likelihood estimate of $\\theta^2$?"
    a: "Squaring is a one-to-one function on the positive numbers, and the invariance property of maximum likelihood estimation says that for any one-to-one function $g$, the maximum likelihood estimate of $g(\\theta)$ is $g(\\hat\\theta)$. Reparameterising the likelihood by $\\eta = g(\\theta)$ does not change the function's shape, only the label on its horizontal axis, so the peak moves to exactly $g(\\hat\\theta)$ and nowhere else."
  - q: "For a normal sample, the maximum likelihood estimate of $\\sigma^2$ is $(1/n)\\sum_i(x_i - \\bar x)^2$, while the sample variance $S^2$ from earlier chapters divides by $n-1$. Does this mean the maximum likelihood estimate is wrong?"
    a: "No, it means maximum likelihood does not promise unbiasedness as a side effect. The maximum likelihood estimate maximises the probability of the data you saw, and that goal happens to produce an estimator biased downward by a factor of $(n-1)/n$. $S^2$ trades a slightly different construction for exact unbiasedness. Both are defensible estimators, each optimised for a different property, and neither construction is a mistake."
---

The school tier found $\hat p = x/n$ by tabulating candidates or by a short
calculus argument, and asserted that the same procedure gives $\hat\lambda =
\bar x$ for a Poisson mean. Neither result explained what changes when a model
has two unknown parameters instead of one, or a parameter that does not sit at
an interior point where a derivative can vanish. This tier builds the general
object, the likelihood function of an entire sample, and shows what a maximum
of that function is entitled to claim.

## What you already know

- A density $f(x;\theta)$ or mass function $p(x;\theta)$ describes how the
  data $X$ is distributed for a fixed parameter $\theta$.
- For an independent sample $X_1,\dots,X_n$, the joint density factors as a
  product: $f(x_1,\dots,x_n;\theta) = \prod_{i=1}^n f(x_i;\theta)$.
- A monotonic increasing transformation of a function, such as the logarithm,
  does not move the location of its maximum.
- The chain rule and product rule of differentiation.
- An estimator is unbiased when $\mathbb{E}[\hat\theta] = \theta$.

## The likelihood function

Take the joint density of an independent sample, $\prod_i f(x_i;\theta)$, and
read it two ways. As a function of the data $x_1,\dots,x_n$ with $\theta$
fixed, it is the probability model: it tells you how likely different datasets
are. As a function of $\theta$ with the data fixed at the values you actually
observed, it is the **likelihood function**:

$$L(\theta \mid x_1,\dots,x_n) = \prod_{i=1}^n f(x_i;\theta)$$

That distinction is worth stating twice, because the chapter depends on it:
the likelihood is a function of the parameter, with the data held fixed. It is
not a function of the data, and, despite living inside the same formula as a
probability, it is not itself a probability of anything.

## The score and the maximum

The **log-likelihood** is $\ell(\theta) = \ln L(\theta \mid x) = \sum_{i=1}^n
\ln f(x_i;\theta)$, and its derivative with respect to $\theta$ is the
**score**:

$$\ell'(\theta) = \frac{\partial}{\partial \theta}\sum_{i=1}^n \ln f(x_i;\theta)$$

At an interior maximum of a differentiable function, the derivative vanishes,
so a candidate for the **maximum likelihood estimate** $\hat\theta$ solves the
**score equation** $\ell'(\theta) = 0$. Solving that equation is necessary but
not sufficient: you still confirm $\ell''(\hat\theta) < 0$, or otherwise check
that the candidate is a maximum rather than a minimum, before reporting it.

## Three models where the score equation earns its keep

**Normal, both parameters unknown.** For $X_1,\dots,X_n \sim N(\mu,\sigma^2)$,

$$\ell(\mu,\sigma^2) = -\frac{n}{2}\ln(2\pi) - \frac{n}{2}\ln\sigma^2 - \frac{1}{2\sigma^2}\sum_{i=1}^n (x_i-\mu)^2$$

Differentiating with respect to $\mu$ and setting the result to zero gives
$\hat\mu = \bar x$. Substituting $\bar x$ back in and differentiating with
respect to $\sigma^2$ gives

$$\hat\sigma^2 = \frac{1}{n}\sum_{i=1}^n (x_i-\bar x)^2$$

This divides by $n$, not $n-1$. Unlike the sample variance $S^2$ from earlier
chapters, the maximum likelihood estimate of $\sigma^2$ is biased downward by
a factor of $(n-1)/n$, because maximum likelihood was never built to promise
unbiasedness — it was built to maximise the probability of the data you saw.

**Exponential.** For $X_1,\dots,X_n \sim \text{Exponential}(\lambda)$, with
density $f(x;\lambda) = \lambda e^{-\lambda x}$ for $x > 0$,

$$\ell(\lambda) = n\ln\lambda - \lambda\sum_{i=1}^n x_i, \qquad \ell'(\lambda) = \frac{n}{\lambda} - \sum_{i=1}^n x_i$$

Setting $\ell'(\lambda) = 0$ gives $\hat\lambda = n/\sum_i x_i = 1/\bar x$.

**Uniform on $[0,\theta]$, where calculus fails.** With density $f(x;\theta) =
1/\theta$ for $0 \le x \le \theta$, the support depends on $\theta$, so the
likelihood is $L(\theta) = \theta^{-n}$ for $\theta \ge x_{(n)}$, the largest
observation, and zero otherwise: any smaller $\theta$ would make an observed
value impossible. $\theta^{-n}$ is strictly decreasing wherever it is defined,
so it never has an interior stationary point, and the maximum sits at the
smallest permitted value, $\hat\theta = x_{(n)}$. You find this maximum by
inspecting where the likelihood is defined, not by differentiating it.

## Invariance of the maximum likelihood estimate

For any one-to-one function $g$, if $\eta = g(\theta)$, then the maximum
likelihood estimate of $\eta$ is $\hat\eta = g(\hat\theta)$. Reparameterising
the likelihood by $\eta$ relabels its horizontal axis without changing its
shape, so the peak sits at $g(\hat\theta)$ and nowhere else. For the normal
model above, this means $\hat\sigma = \sqrt{\hat\sigma^2}$ is the maximum
likelihood estimate of the standard deviation, with no separate derivation
needed.

## Fisher information and the spread of the estimate

The curvature of the log-likelihood at its peak measures how sharply the data
pins down $\theta$. Define the **Fisher information** for a single observation
as

$$I(\theta) = -\mathbb{E}\left[\frac{\partial^2}{\partial\theta^2}\ln f(X;\theta)\right]$$

and for a sample of size $n$, the total information is $nI(\theta)$, since the
log-likelihood is a sum of $n$ identical terms.

Under conditions the postgraduate tier states precisely, the maximum
likelihood estimator is approximately normal for large $n$:

$$\sqrt n(\hat\theta - \theta) \xrightarrow{d} N\!\left(0, \frac{1}{I(\theta)}\right)$$

```demo
{ "id": "likelihood-curve", "caption": "Plot the log-likelihood for a small sample and watch a sharper peak follow a larger sample or a more informative distribution." }
```

In practice you replace the unknown $\theta$ inside $I(\theta)$ with
$\hat\theta$, or use the **observed information** $-\ell''(\hat\theta)$
computed directly from your sample, and report the standard error

$$\widehat{\operatorname{SE}}(\hat\theta) = \frac{1}{\sqrt{-\ell''(\hat\theta)}}$$

## Assumptions and when they fail

- **The true parameter is an interior point.** The normal approximation
  assumes $\theta$ sits where the score can vanish in both directions. A true
  value on the edge of the parameter space, such as a Bernoulli $p = 0$,
  fails this: the estimate can never fall below the truth, so its sampling
  distribution cannot be normal around it.
- **The support does not depend on $\theta$.** The calculus behind the score
  equation assumes you can differentiate through an integral whose limits do
  not move with $\theta$. The uniform distribution's support $[0,\theta]$
  moves with $\theta$, which is exactly why differentiating missed its
  maximum. It is also why $\hat\theta$ converges at rate $n$ rather than
  $\sqrt n$, with no normal limit.
- **Fisher information is finite and positive.** If $I(\theta) = 0$, the
  asymptotic variance formula has no finite scale, and if it is undefined, the
  normal approximation has nothing to report.
- **The model is identifiable.** Two different parameter values must not give
  the same distribution, or the score equation has no way to prefer one over
  the other.
- **The fitted family contains the true distribution.** Every formula above
  describes convergence to the parameter of the assumed model. Fitting a
  normal likelihood to markedly skewed data still returns a $\hat\theta$, but
  it converges to the parameter of the best-fitting normal, not to a
  population quantity the skewed data alone would justify.

## A worked example

An engineer records five inter-arrival times, in minutes, for a queue believed
to follow an exponential distribution: 2.1, 0.7, 3.4, 1.2, 0.9.

```python
import numpy as np

x = np.array([2.1, 0.7, 3.4, 1.2, 0.9])
n = len(x)
lam_hat = 1 / x.mean()
observed_info = n / lam_hat**2
se = 1 / np.sqrt(observed_info)
```

The estimate is $\hat\lambda = 1/\bar x = 5/8.3 \approx 0.602$ arrivals per
minute. The exponential log-likelihood has $\ell''(\lambda) = -n/\lambda^2$,
so the observed information is $n/\hat\lambda^2 \approx 13.8$, giving a
standard error of $1/\sqrt{13.8} \approx 0.269$. A reasonable summary for the
engineer is that the arrival rate runs at about 0.6 per minute, give or take
roughly a quarter of that.

## Stepping up

This tier asserted the asymptotic normal result and the standard error formula
without proving either, and stated the regularity conditions only by naming
which example breaks them. The postgraduate tier proves both: the score's mean
of zero and variance of $I(\theta)$ follow from differentiating the identity
$\int f = 1$ twice, and asymptotic normality follows from a Taylor expansion
of the score equation around the truth. It also names every regularity
condition precisely and shows what a model earns by satisfying them, and what
a model with a growing number of parameters, or the wrong model entirely,
loses by failing them.
