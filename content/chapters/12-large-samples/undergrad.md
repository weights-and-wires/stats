---
tier: undergrad
minutes: 20
sources:
  - "Wackerly §7.3–7.5"
  - "Weiss ch. 7"
questions:
  - q: "Give an example of a sequence that converges in distribution but not in probability, and explain why the distinction matters."
    a: "Let $X \\sim N(0,1)$ and set $X_n = -X$ for every $n$. Since $-X$ also has the $N(0,1)$ distribution, $X_n \\xrightarrow{d} X$: the two sequences of cumulative distribution functions are identical. But $X_n$ does not converge to $X$ in probability, because $|X_n - X| = |2X|$ has the same spread for every $n$ and never shrinks toward 0. Convergence in distribution only constrains the shape of the marginal distribution of $X_n$, not how $X_n$ relates to $X$ on the same outcome, which is why a statistic can converge in distribution to a normal curve without converging to any particular random variable."
  - q: "Prove that $\\operatorname{Var}(\\bar X) = \\sigma^2/n$ uses independence, and say what changes if the sample is drawn without replacement from a finite population."
    a: "Write $\\operatorname{Var}(\\bar X) = n^{-2}\\operatorname{Var}(\\sum_i X_i)$. For independent variables the variance of the sum splits into a sum of variances with no covariance terms, giving $n^{-2} \\cdot n\\sigma^2 = \\sigma^2/n$. Sampling without replacement from a population of size $N$ makes the draws negatively dependent, so the covariance terms are not zero, and the exact variance carries the finite population correction: $\\operatorname{Var}(\\bar X) = (\\sigma^2/n)(N-n)/(N-1)$. The correction shrinks the variance below $\\sigma^2/n$, and it is close enough to 1 to ignore once the sampling fraction $n/N$ is under about 5%."
  - q: "Why does the moment-generating-function proof of the central limit theorem require an extra assumption that the theorem's conclusion does not actually need?"
    a: "The proof expands $M_Y(t/\\sqrt n)$, the moment-generating function of the standardized variable, in a Taylor series around 0, which requires $M_Y$ to exist on some open interval containing 0. Many distributions with a finite variance, such as some heavy-tailed but finite-variance distributions, do not have a moment-generating function at all. The central limit theorem still holds for them, proved instead through characteristic functions, which always exist. The moment-generating-function argument is a convenient special case of the proof, not a special case of the theorem."
  - q: "A confidence interval for a proportion $p$ has width proportional to $\\sqrt{p(1-p)/n}$, which depends on the unknown $p$. Explain, using the delta method, why the transformation $g(p) = 2\\arcsin(\\sqrt p)$ removes that dependence."
    a: "The delta method says that if $\\sqrt n(\\hat p - p) \\xrightarrow{d} N(0, p(1-p))$, then $\\sqrt n(g(\\hat p) - g(p)) \\xrightarrow{d} N(0, g'(p)^2 p(1-p))$. Differentiating gives $g'(p) = 1/\\sqrt{p(1-p)}$, so $g'(p)^2 p(1-p) = 1$ for every value of $p$. The asymptotic variance of $g(\\hat p)$ is exactly 1, with no $p$ left in it, which is why this arcsine transformation is called variance-stabilising: it turns a variance that depends on the parameter into one that does not."
---

The school tier gave you a rule: for large $n$, $\bar X$ behaves like a
normal curve centred at $\mu$ with spread $\sigma/\sqrt{n}$. Neither the
"settles down" claim nor the "takes a bell shape" claim was proved, and
neither is obvious once you ask what it would mean for an infinite sequence
of random variables to converge to something. This tier makes "converges"
precise, in two different senses, and proves both claims from tools you
already have.

## What you already know

- Chebyshev's inequality: for a random variable $Y$ with mean $\nu$ and
  variance $\tau^2$, $P(|Y - \nu| \ge k) \le \tau^2/k^2$ for any $k > 0$.
- For an i.i.d. sample, $\mathbb{E}[\bar X] = \mu$ and
  $\operatorname{Var}(\bar X) = \sigma^2/n$.
- A moment-generating function, where it exists on an open interval around
  0, determines a distribution uniquely, and pointwise convergence of
  moment-generating functions implies convergence of the corresponding
  distributions.
- For independent $X$ and $Y$,
  $\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y)$.
- The standard normal distribution function is $\Phi$ and its density is
  $\phi$.

## Two ways to converge

A sequence of random variables can approach a limit in more than one sense,
and the sense you need depends on what you are trying to claim.

$X_n$ **converges in probability** to a constant $c$, written
$X_n \xrightarrow{p} c$, if for every $\varepsilon > 0$,

$$P(|X_n - c| > \varepsilon) \to 0 \quad \text{as } n \to \infty$$

This says the *whole distribution* of $X_n$ eventually piles up in an
arbitrarily narrow band around $c$. It is the right notion for "the sample
mean settles down to $\mu$."

$X_n$ **converges in distribution** to a random variable $X$ with
distribution function $F$, written $X_n \xrightarrow{d} X$, if

$$F_n(x) \to F(x) \quad \text{at every point } x \text{ where } F \text{ is continuous}$$

This is a statement purely about the *shape* $X_n$'s distribution approaches,
and it says nothing about whether $X_n$ and $X$ are close on any particular
outcome. Taking $X \sim N(0,1)$ and $X_n = -X$ for every $n$ shows the gap:
$X_n \xrightarrow{d} X$ because both have the $N(0,1)$ distribution, but
$X_n$ never gets close to $X$, since $|X_n - X| = |2X|$ does not shrink.
Convergence in probability is the stronger statement: it implies convergence
in distribution, but not the reverse, except in the special case where the
limit is a constant, where the two notions coincide.

## The weak law of large numbers

**Claim.** If $X_1, \dots, X_n$ are i.i.d. with mean $\mu$ and finite
variance $\sigma^2$, then $\bar X_n \xrightarrow{p} \mu$.

**Proof.** Apply Chebyshev's inequality directly to $\bar X_n$, which has
mean $\mu$ and variance $\sigma^2/n$:

$$P(|\bar X_n - \mu| \ge \varepsilon) \le \frac{\operatorname{Var}(\bar X_n)}{\varepsilon^2} = \frac{\sigma^2}{n\varepsilon^2}$$

The right-hand side goes to 0 as $n \to \infty$ for any fixed $\varepsilon >
0$, which is exactly the definition of $\bar X_n \xrightarrow{p} \mu$.
$\blacksquare$

The proof needed independence, to make the variance of the sum a sum of
variances, and it needed a finite variance, to make Chebyshev's bound finite
in the first place. Neither requirement is negotiable in this particular
argument, though the postgraduate tier will show the theorem's conclusion
survives a weaker assumption than this proof does.

## The central limit theorem

**Claim.** If $X_1, \dots, X_n$ are i.i.d. with mean $\mu$ and finite
variance $\sigma^2 > 0$, then

$$\frac{\sqrt{n}(\bar X_n - \mu)}{\sigma} \xrightarrow{d} N(0,1)$$

**Proof sketch, assuming the moment-generating function $M_Y$ of
$Y = (X - \mu)/\sigma$ exists on an interval around 0.** By construction
$M_Y(0) = 1$, $M_Y'(0) = \mathbb{E}[Y] = 0$, and $M_Y''(0) = \mathbb{E}[Y^2]
= 1$. A Taylor expansion around 0 gives, for small $s$,

$$M_Y(s) = 1 + \frac{s^2}{2} + o(s^2)$$

Write $Z_n = \sqrt{n}(\bar X_n - \mu)/\sigma = n^{-1/2}\sum_{i=1}^n Y_i$
where $Y_i = (X_i - \mu)/\sigma$. Because the $Y_i$ are independent, the
moment-generating function of the sum is the product of the individual ones,
evaluated at $t/\sqrt n$:

$$M_{Z_n}(t) = \left[M_Y\!\left(\frac{t}{\sqrt n}\right)\right]^n = \left[1 + \frac{t^2}{2n} + o\!\left(\frac{1}{n}\right)\right]^n \to e^{t^2/2}$$

as $n \to \infty$, using $\lim_{n\to\infty}(1 + a/n + o(1/n))^n = e^a$. The
limit $e^{t^2/2}$ is the moment-generating function of $N(0,1)$, so
$Z_n \xrightarrow{d} N(0,1)$. $\blacksquare$

The $\sqrt n$ scaling is not a convenience: it is exactly the rate that
makes the middle term of the expansion, $t^2/(2n)$, survive being raised to
the $n$th power without vanishing or exploding. Any other scaling sends the
limit to a point mass or to infinity.

## Slutsky's theorem, and replacing $\sigma$ by $S$

The central limit theorem as stated needs the population standard deviation
$\sigma$, which you rarely know. **Slutsky's theorem** says that if
$X_n \xrightarrow{d} X$ and $Y_n \xrightarrow{p} c$ for a constant $c$, then

$$X_n Y_n \xrightarrow{d} cX \qquad \text{and} \qquad X_n + Y_n \xrightarrow{d} X + c$$

Take $X_n = \sqrt n(\bar X_n - \mu)/\sigma \xrightarrow{d} N(0,1)$ and
$Y_n = \sigma/S_n$, where $S_n$ is the sample standard deviation. Because
$S_n \xrightarrow{p} \sigma$, $Y_n \xrightarrow{p} 1$, so Slutsky's theorem
gives

$$\frac{\sqrt n(\bar X_n - \mu)}{S_n} = X_n Y_n \xrightarrow{d} N(0,1)$$

This is the fact that licenses every large-sample confidence interval and
test that plugs in $S$ for $\sigma$: the substitution changes nothing in the
limit, even though it visibly changes the statistic for any fixed $n$.

## The delta method

Often the quantity of interest is not $\bar X$ itself but a smooth function
of it, such as a rate estimated as $1/\bar X$ or a variance-stabilising
transform of a proportion. The **delta method** carries a central-limit
result through such a function.

**Claim.** If $\sqrt n(\hat\theta_n - \theta) \xrightarrow{d} N(0, \sigma^2)$
and $g$ is differentiable at $\theta$ with $g'(\theta) \ne 0$, then

$$\sqrt n\bigl(g(\hat\theta_n) - g(\theta)\bigr) \xrightarrow{d} N\bigl(0, g'(\theta)^2\sigma^2\bigr)$$

**Why.** A first-order Taylor expansion around $\theta$ gives
$g(\hat\theta_n) - g(\theta) \approx g'(\theta)(\hat\theta_n - \theta)$ for
$\hat\theta_n$ close to $\theta$, which it is for large $n$. Multiplying the
central-limit statement for $\hat\theta_n$ through by the constant
$g'(\theta)$ and invoking Slutsky's theorem to control the error in the
Taylor approximation gives the stated limit.

## Assumptions and when they fail

- **Finite variance.** Both proofs above need $\sigma^2 < \infty$, and so
  does the central limit theorem itself. The weak law's conclusion needs only
  a finite mean, as the postgraduate tier shows. A Cauchy-distributed
  population has neither a finite mean nor a finite variance, and $\bar X_n$ has
  exactly the same distribution as a single observation for every $n$:
  averaging buys nothing. The postgraduate tier explains this through stable
  laws.
- **Independence.** Independence drives both the variance-of-a-sum step in
  the weak law and the product-of-moment-generating-functions step in the
  central limit theorem. Positively correlated data, such as repeated
  measurements on the same subjects, inflates the true variance of $\bar X$
  above $\sigma^2/n$, so a calculation that assumes independence understates
  the spread.
- **Existence of the moment-generating function.** The proof above needs
  $M_Y$ to exist near 0. Some finite-variance distributions lack a
  moment-generating function entirely, and the theorem still holds for
  them, by an argument using characteristic functions instead.
- **How large $n$ needs to be.** This tier's central limit theorem is a
  statement about a limit; it gives no bound on how far $\bar X_n$ is from
  normal at any specific $n$. A heavily skewed population converges more
  slowly than a symmetric one.
- **A nonzero derivative for the delta method.** If $g'(\theta) = 0$, the
  first-order approximation vanishes and the limit above is degenerate; the
  correct limit is then governed by the second derivative instead.

## A worked example

A call centre estimates its mean handling time $\mu$ from $n = 100$ calls,
getting a sample mean $\bar x = 4$ minutes and sample standard deviation
$s = 2$ minutes. Management wants the service *rate*
$\theta = 1/\mu$, calls handled per minute, with its standard error.

The natural estimator is $\hat\theta = 1/\bar x = 0.25$ calls per minute.
Using $g(\mu) = 1/\mu$, so $g'(\mu) = -1/\mu^2$, evaluated at $\bar x = 4$:

$$g'(4) = -\frac{1}{16} = -0.0625$$

The delta method gives $\operatorname{Var}(\hat\theta) \approx
g'(\mu)^2 \cdot \sigma^2/n$, estimated by substituting $s^2$ for $\sigma^2$:

$$\operatorname{Var}(\hat\theta) \approx (-0.0625)^2 \times \frac{2^2}{100} = 0.00390625 \times 0.04 = 0.00015625$$

$$\operatorname{SE}(\hat\theta) = \sqrt{0.00015625} = 0.0125 \text{ calls per minute}$$

The estimated handling rate is $0.25 \pm 0.0125$ calls per minute. This
standard error came entirely from the mean's own sampling variability,
carried through the nonlinear transformation $1/\mu$ by its derivative;
nobody sampled the rate directly.

```python
import numpy as np

n, xbar, s = 100, 4.0, 2.0  # sample size, mean, and sd of handling times
g_prime = -1 / xbar**2      # derivative of g(mu) = 1/mu at mu = xbar
se_theta = np.sqrt(g_prime**2 * s**2 / n)
theta_hat = 1 / xbar
print(theta_hat, se_theta)  # 0.25 0.0125
```

## Stepping up

This tier proved the central limit theorem under the convenience of an
existing moment-generating function, treated every observation as coming
from the same distribution, and stated Slutsky's theorem without proof. The
postgraduate tier removes each convenience in turn: it proves the theorem
using characteristic functions, which always exist; it states the
Lindeberg-Feller version, which drops the identical-distribution requirement
and pins down exactly when a sum of unlike terms is still asymptotically
normal; it gives a quantitative rate of convergence through the
Berry-Esseen bound, replacing this tier's vague "large enough $n$"; and it
handles the case the delta method leaves degenerate, where $g'(\theta) = 0$.
