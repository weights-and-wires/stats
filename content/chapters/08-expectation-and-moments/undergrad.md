---
tier: undergrad
minutes: 18
sources:
  - "Wackerly §3.3, §3.9, §3.11"
  - "Wackerly §4.9–4.10"
questions:
  - q: "Why is E|X| < ∞ the condition for E[X] to exist, rather than just requiring the defining sum or integral to converge at all?"
    a: "A sum or integral over both positive and negative terms can converge to different values, or fail to converge at all, depending on the order the terms are added, unless it converges absolutely. Requiring E|X| < ∞ rules that ambiguity out: it forces both the positive-part integral and the negative-part integral to be finite on their own, so their difference, which is E[X], is a single well-defined number rather than one that depends on how you group the terms."
  - q: "Derive Chebyshev's inequality from Markov's inequality."
    a: "Markov's inequality states that for a non-negative random variable Y and a > 0, P(Y ≥ a) ≤ E[Y]/a. Apply it to Y = (X − μ)², a non-negative random variable, with threshold a = k²σ². This gives P((X − μ)² ≥ k²σ²) ≤ E[(X − μ)²]/(k²σ²) = σ²/(k²σ²) = 1/k². Since (X − μ)² ≥ k²σ² is exactly the event |X − μ| ≥ kσ, this is Chebyshev's inequality, P(|X − μ| ≥ kσ) ≤ 1/k²."
  - q: "Show that the moment generating function of a sum of two independent random variables is the product of their individual moment generating functions, and use it to argue that the sum of two independent Poisson variables is itself Poisson."
    a: "By definition M_{X+Y}(t) = E[e^{t(X+Y)}] = E[e^{tX}e^{tY}]. Independence lets the expectation of the product split into a product of expectations, giving M_{X+Y}(t) = E[e^{tX}]E[e^{tY}] = M_X(t)M_Y(t). For X ~ Poisson(λ₁) and Y ~ Poisson(λ₂) independent, M_X(t)M_Y(t) = exp(λ₁(e^t − 1))exp(λ₂(e^t − 1)) = exp((λ₁+λ₂)(e^t − 1)), which is exactly the moment generating function of a Poisson(λ₁+λ₂) variable. Because a moment generating function determines its distribution uniquely, X + Y is Poisson(λ₁+λ₂)."
  - q: "The Cauchy density is symmetric about zero. Why does the Cauchy distribution still have no mean?"
    a: "Symmetry alone is not enough; existence of the mean requires the absolute integral ∫|x| f(x) dx to be finite. For the Cauchy density f(x) = 1/(π(1+x²)), the integrand |x|/(π(1+x²)) behaves like 1/(π|x|) for large |x|, and ∫1/|x| dx diverges. The positive and negative halves of the integral each diverge to infinity, and treating them as cancelling to give zero relies on adding the two sides in a particular order, which is exactly the ambiguity the E|X| < ∞ condition exists to prevent."
  - q: "A convex cost function g is applied to a forecasting error X with E[X] = 0. What does Jensen's inequality say about the average cost, and what does that mean practically?"
    a: "Jensen's inequality gives E[g(X)] ≥ g(E[X]) = g(0) whenever g is convex and the relevant expectations exist. Practically, this means that even though the forecasting error averages out to zero, the average cost incurred is at least as large as the cost of a hypothetical error that is always exactly zero, and typically strictly larger. Any variability in an error that feeds into a convex cost is expensive on average, regardless of whether the error itself is unbiased."
---

The school tier handled a random variable with a short list of outcomes, and
every sum in it was finite. Most of the random variables worth studying,
waiting times, measurement errors, stock returns, take values across a whole
interval of the real line, and a finite sum cannot describe that. This tier
rebuilds expectation so it covers both cases from one starting point, then
extracts the tools that make expectation something you can compute with
rather than merely define.

## What you already know

- $\mathbb{E}[X] = \sum_x x\,p(x)$ for a discrete random variable, and
  $\operatorname{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2$.
- Expectation is linear: $\mathbb{E}[aX + b] = a\mathbb{E}[X] + b$.
- Scaling a random variable by $a$ scales its variance by $a^2$.
- A probability density function $f(x)$ satisfies $f(x) \ge 0$ and
  $\int_{-\infty}^{\infty} f(x)\,dx = 1$.
- Two events are independent when the probability of both equals the
  product of their individual probabilities.

## Expectation for a continuous random variable

If $X$ has density $f(x)$, expectation replaces the sum with an integral:

$$\mathbb{E}[X] = \int_{-\infty}^{\infty} x\, f(x)\, dx$$

The expectation exists precisely when

$$\mathbb{E}|X| = \int_{-\infty}^{\infty} |x|\, f(x)\, dx < \infty$$

This condition is not a technicality to skip past. Without it, the integral
of $x f(x)$ over the positive and negative halves of the line can each
diverge, and the two infinities do not cancel to a well-defined number in any
sense that survives changing the order of integration. Whenever a mean is
quoted below without comment, this condition holds.

### The law of the unconscious statistician

You rarely want $\mathbb{E}[X]$ alone; more often you want the expectation of
some function of $X$, such as $X^2$ for a variance, or a payoff function for
a decision problem. The **law of the unconscious statistician** says you can
compute $\mathbb{E}[g(X)]$ by weighting $g(x)$ with the density of $X$
directly, without first deriving the distribution of $g(X)$:

$$\mathbb{E}[g(X)] = \int_{-\infty}^{\infty} g(x)\, f(x)\, dx$$

with the discrete case replacing the integral by a sum. The name is a joke
about how often this shortcut gets used without anyone stating it, but the
result needs proof, and the proof follows from writing $g(X)$'s own
expectation as an integral over its induced distribution and changing
variables back to $X$.

## Moments and central moments

The **$k$th moment** of $X$ is $\mathbb{E}[X^k]$. The **$k$th central
moment** is $\mathbb{E}[(X - \mu)^k]$, where $\mu = \mathbb{E}[X]$, and it
measures the shape of the distribution around its own mean rather than
around zero.

The second central moment is the variance you already know. The third,
standardised by $\sigma^3$, is **skewness**, and it is zero for a symmetric
distribution and non-zero when one tail is longer than the other. The
fourth, standardised by $\sigma^4$, is **kurtosis**, and it measures how
much probability mass sits in the tails relative to a normal distribution,
for which kurtosis equals 3.

## Moment generating functions

Define the **moment generating function** of $X$ as

$$M_X(t) = \mathbb{E}\!\left[e^{tX}\right]$$

whenever this expectation is finite for $t$ in some open interval around
zero. Two properties make it worth carrying around.

**The derivative property.** Differentiating under the expectation and
setting $t = 0$ recovers moments directly:

$$M_X^{(k)}(0) = \mathbb{E}[X^k]$$

so $M_X'(0) = \mathbb{E}[X]$, $M_X''(0) = \mathbb{E}[X^2]$, and so on. One
function, differentiated repeatedly, hands you the entire sequence of
moments.

**Uniqueness.** If $M_X(t)$ exists on an open interval around zero and
$M_X(t) = M_Y(t)$ on that interval, then $X$ and $Y$ have the same
distribution. A moment generating function, when it exists, pins down the
distribution completely.

**Sums of independent variables.** For independent $X$ and $Y$,

$$M_{X+Y}(t) = \mathbb{E}\!\left[e^{tX}e^{tY}\right] = \mathbb{E}[e^{tX}]\,\mathbb{E}[e^{tY}] = M_X(t)\,M_Y(t)$$

where the middle step uses independence to split the expectation of a
product into a product of expectations. This turns a question about the
distribution of a sum into a question about multiplying two known functions.

Two worked cases. For $X \sim N(\mu, \sigma^2)$,
$M_X(t) = \exp(\mu t + \sigma^2 t^2/2)$; multiplying two such functions for
independent normals and matching the result to the same form shows that a
sum of independent normals is normal, with means and variances adding. For
$X \sim \text{Poisson}(\lambda)$, $M_X(t) = \exp(\lambda(e^t - 1))$, and the
same multiplication argument, worked in the check-yourself questions, shows
that a sum of independent Poissons is Poisson.

## Bounding a tail without knowing the distribution

Sometimes you know a mean, or a mean and a variance, and nothing else. Three
inequalities say what you can still conclude.

**Markov's inequality.** For a non-negative random variable $Y$ and $a > 0$,

$$P(Y \ge a) \le \frac{\mathbb{E}[Y]}{a}$$

The argument is short: $Y \ge a \cdot \mathbf{1}\{Y \ge a\}$ pointwise, since
the indicator is either $0$, making the inequality trivial, or $1$, in which
case it restates $Y \ge a$. Taking expectations of both sides and dividing by
$a$ gives the result.

**Chebyshev's inequality.** Apply Markov's inequality to the non-negative
variable $(X - \mu)^2$ with threshold $k^2\sigma^2$:

$$P(|X - \mu| \ge k\sigma) \le \frac{1}{k^2}$$

However oddly shaped the distribution of $X$ is, at most $1/k^2$ of its
probability sits $k$ or more standard deviations from the mean. The full
derivation is one of the check-yourself questions below.

**Jensen's inequality.** For a convex function $g$ and a random variable $X$
with finite expectation,

$$\mathbb{E}[g(X)] \ge g(\mathbb{E}[X])$$

A convex function lies above every one of its tangent lines, so at
$\mu = \mathbb{E}[X]$, $g(x) \ge g(\mu) + g'(\mu)(x - \mu)$ for every $x$.
Taking the expectation of both sides, the linear term vanishes because
$\mathbb{E}[X - \mu] = 0$, leaving $\mathbb{E}[g(X)] \ge g(\mu)$. The
inequality reverses for concave $g$.

## When the mean does not exist

The Cauchy distribution, with density $f(x) = 1/(\pi(1 + x^2))$, is
symmetric about zero and looks well-behaved. Its mean is not zero; it does
not exist. The integrand $|x|f(x)$ behaves like $1/(\pi|x|)$ for large $|x|$,
and

$$\int_{-\infty}^{\infty} \frac{|x|}{\pi(1+x^2)}\, dx = \infty$$

so the condition $\mathbb{E}|X| < \infty$ fails outright. Every inequality
above that assumes a finite mean or variance is silent on the Cauchy
distribution, and no amount of extra data recovers a mean that the model
never had.

## Assumptions and when they fail

- **$\mathbb{E}|X| < \infty$ for a mean to exist.** The Cauchy distribution
  fails this, and averaging Cauchy observations gives no better an estimate
  of "the mean" for a larger sample, because the sample mean itself has the
  same Cauchy distribution as a single observation.
- **A finite variance for Chebyshev's inequality.** If $\operatorname{Var}(X)$
  is infinite or undefined, the bound $1/k^2$ is vacuous, since it applies
  to a quantity that is not finite in the first place.
- **An interval around zero for the moment generating function to exist.**
  Some distributions with every moment finite still have no moment
  generating function on any open interval around zero, because the tail
  decays too slowly for $\mathbb{E}[e^{tX}]$ to converge at any $t \neq 0$.
- **Independence for the product rule on sums.** $M_{X+Y}(t) = M_X(t)M_Y(t)$
  needs $X$ and $Y$ independent; for dependent variables the cross terms in
  $\mathbb{E}[e^{tX}e^{tY}]$ do not factor, and the moment generating
  function of the sum has to be derived from the joint distribution instead.
- **Convexity on the relevant range for Jensen's inequality.** A function
  that is convex on part of its domain and concave on another gives no
  guaranteed direction for $\mathbb{E}[g(X)]$ relative to $g(\mathbb{E}[X])$
  unless $X$ stays inside the convex region.

## A worked example

A website logs the number of errors per hour over ten hours:
$2, 4, 1, 3, 5, 2, 3, 4, 2, 3$. A Poisson model is a natural first guess for
error counts, and the Poisson distribution has $\mathbb{E}[X] = \lambda$ and
$\operatorname{Var}(X) = \lambda$, the same parameter driving both moments.
Comparing the sample mean and sample variance is a quick check of whether
that assumption is reasonable.

```python
import numpy as np

data = np.array([2, 4, 1, 3, 5, 2, 3, 4, 2, 3])
lambda_hat = data.mean()          # moment estimate of lambda
sample_var = data.var(ddof=1)     # unbiased sample variance

print(lambda_hat, sample_var)     # 2.9, 1.4333 (rounded)
```

The sample mean, 2.9, and the sample variance, about 1.43, are in the same
neighbourhood but not equal. Under a true Poisson model they estimate the
same quantity $\lambda$, so some gap is expected from ten observations alone;
a gap this size is not evidence against the model on its own, though a much
larger one, especially a variance well above the mean, would point towards
overdispersion that a Poisson model cannot capture.

## Stepping up

This tier treated expectation as a sum or an integral, chosen by whether $X$
is discrete or continuous, as though the two were separate definitions that
happen to agree on their conclusions. The postgraduate tier replaces both
with a single Lebesgue integral $\int X\, dP$, from which the discrete sum
and the continuous integral both fall out as special cases. It adds three
convergence theorems that say exactly when a limit of expectations equals the
expectation of a limit, and it shows why the moment generating function is
the wrong general-purpose tool: a characteristic function always exists, and
moments themselves, even when every one of them is finite, do not always pin
down a distribution uniquely.
