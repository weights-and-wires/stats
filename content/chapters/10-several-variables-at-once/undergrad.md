---
tier: undergrad
minutes: 20
sources:
  - "Wackerly §5.2–5.8"
  - "Wackerly §5.11"
  - "Wackerly §6.2–6.4"
  - "Wackerly §6.7"
questions:
  - q: "A joint density is f(x, y) = 2 for 0 < x < y < 1. Without integrating anything, explain why X and Y cannot be independent."
    a: "Independence requires the joint support to be a rectangle, meaning the set of pairs (x, y) with positive density is a product of an interval for x and an interval for y. Here the support is the triangle 0 < x < y < 1: once x is fixed, y is restricted to (x, 1) rather than ranging over a fixed interval that does not depend on x. Because the possible values of Y change with X, the two cannot be independent, regardless of what the formula for f looks like inside that triangle."
  - q: "Show why E[XY] = E[X]E[Y] when X and Y are independent, using the definition of the joint density."
    a: "Under independence, f(x, y) = f_X(x) f_Y(y), so E[XY] = ∬ xy f(x,y) dx dy = ∬ xy f_X(x) f_Y(y) dx dy. Because the integrand splits into a function of x times a function of y, the double integral splits into a product of two single integrals: (∫ x f_X(x) dx)(∫ y f_Y(y) dy) = E[X]E[Y]. The factorisation of the density is exactly what lets the double integral factor into a product."
  - q: "Why does the density of the maximum of n i.i.d. continuous variables involve F(x) raised to the power n − 1, while the cdf involves F(x) to the power n?"
    a: "The cdf of the maximum is P(all n variables are at most x) = F(x)^n, because the maximum is at most x exactly when every one of the n variables is. Differentiating F(x)^n with respect to x, using the chain rule, brings the exponent down as a factor and reduces it by one: the derivative is n F(x)^{n-1} f(x). The extra F(x)^{n-1} accounts for the other n − 1 variables also needing to fall below x, and the single f(x) accounts for the one variable that lands exactly at x."
  - q: "State the law of total expectation and use it to explain why E[Y] can be computed either from the marginal of Y or from averaging E[Y | X] over X."
    a: "The law of total expectation says E[Y] = E[E[Y | X]], where the outer expectation averages the conditional mean E[Y | X = x] over the distribution of X. Both routes describe the same quantity: the marginal density of Y already accounts for every value of X mixed in its correct proportion, and averaging the conditional means over X's distribution performs that same mixing in two steps instead of one. They must agree because they are two ways of computing the same weighted average over the same joint distribution."
  - q: "For jointly distributed X and Y, when does Var(X + Y) reduce to Var(X) + Var(Y)?"
    a: "Var(X + Y) = Var(X) + Var(Y) + 2 Cov(X, Y) in general, so the simplified form holds exactly when Cov(X, Y) = 0. Independence guarantees Cov(X, Y) = 0 and therefore guarantees the simplified form, but zero covariance can happen without independence, so the correct minimal condition to quote is zero covariance, not independence."
---

The school tier handled two variables that each took two values, small enough
to write out as a table. Real pairs of random variables rarely cooperate that
way: one or both are continuous, and a table with infinitely many rows and
columns is not a table any more. This tier rebuilds joint, marginal, and
conditional distributions for that general case, and adds the tool the school
tier had no room for: working out the distribution of a function of several
random variables, such as their sum, their maximum, or their ratio.

## What you already know

- A random variable has a distribution described by a pmf or a density, and a
  cdf $F(x) = P(X \le x)$ that recovers either one.
- Expectation is linear: $\mathbb{E}[aX + bY] = a\mathbb{E}[X] + b\mathbb{E}[Y]$,
  with no assumption about how $X$ and $Y$ are related.
- For independent $X$ and $Y$, $\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y)$.
- Substituting a new variable into a single integral introduces a factor from
  the derivative of the substitution.
- A moment generating function, when it exists, determines a distribution
  uniquely.

## Joint and marginal distributions

For discrete $X$ and $Y$, the **joint pmf** is $p(x, y) = P(X = x, Y = y)$. For
continuous $X$ and $Y$, the **joint density** $f(x, y)$ satisfies

$$P\big((X, Y) \in A\big) = \iint_A f(x, y) \, dx \, dy$$

for any region $A$, and $f$ must be non-negative and integrate to 1 over the
whole plane. Both objects generalise the joint table from the school tier: a
table is a joint pmf on a finite grid.

The **marginal** distribution of $X$ recovers the distribution $X$ would have
on its own, by summing or integrating $Y$ out:

$$p_X(x) = \sum_{y} p(x, y), \qquad f_X(x) = \int_{-\infty}^{\infty} f(x, y) \, dy$$

Take the running example of this tier: $f(x, y) = 2$ for $0 < x < y < 1$, and
zero elsewhere. It integrates to 1, because
$\int_0^1 \int_x^1 2 \, dy \, dx = \int_0^1 2(1 - x) \, dx = 1$. Its marginals
are $f_X(x) = \int_x^1 2 \, dy = 2(1 - x)$ for $0 < x < 1$, and
$f_Y(y) = \int_0^y 2 \, dx = 2y$ for $0 < y < 1$.

## Conditional distributions and conditional expectation

The **conditional density** of $Y$ given $X = x$ rescales a slice of the joint
density so it integrates to 1 on its own:

$$f_{Y \mid X}(y \mid x) = \frac{f(x, y)}{f_X(x)}, \qquad \text{wherever } f_X(x) > 0$$

For the running example, $f_{Y \mid X}(y \mid x) = 2 / [2(1 - x)] = 1/(1 - x)$
for $x < y < 1$, which is a uniform density on $(x, 1)$. Once you know $X = x$,
$Y$ is equally likely to be anywhere above $x$ up to 1.

The **conditional expectation** $\mathbb{E}[Y \mid X = x]$ is the mean of that
conditional distribution. Here it is the midpoint of $(x, 1)$:
$\mathbb{E}[Y \mid X = x] = (1 + x)/2$.

Averaging the conditional mean over the distribution of $X$ recovers the
ordinary mean of $Y$, a fact called the **law of total expectation**:

$$\mathbb{E}[Y] = \mathbb{E}\big[\mathbb{E}[Y \mid X]\big]$$

For the running example, $\mathbb{E}[X] = \int_0^1 x \cdot 2(1-x)\, dx = 2(1/2 - 1/3) = 1/3$,
so $\mathbb{E}[Y] = \mathbb{E}[(1+X)/2] = (1 + 1/3)/2 = 2/3$. Checking directly
against the marginal, $\mathbb{E}[Y] = \int_0^1 y \cdot 2y \, dy = 2/3$, the same
answer reached two different ways. The parallel result for variance is the law
of total variance,
$\operatorname{Var}(Y) = \mathbb{E}[\operatorname{Var}(Y \mid X)] + \operatorname{Var}(\mathbb{E}[Y \mid X])$,
which this chapter states without deriving; Wackerly §5.11 works through it.

## Independence and covariance

$X$ and $Y$ are **independent** when the joint density factors into the
product of the marginals for every $(x, y)$:

$$f(x, y) = f_X(x)\, f_Y(y)$$

This factorisation forces the support of $(X, Y)$ to be a rectangle, meaning a
product of an interval for $x$ and an interval for $y$ that does not shrink or
shift as the other variable changes. The running example fails this
immediately: its support is the triangle $0 < x < y < 1$, so $Y$'s range
depends on $X$, and no algebraic rearrangement of $f(x,y) = 2$ can undo that.
Checking the support first saves you from a wasted integral.

Under independence, the double integral defining $\mathbb{E}[XY]$ splits into a
product, giving $\mathbb{E}[XY] = \mathbb{E}[X]\,\mathbb{E}[Y]$. Subtracting
$\mathbb{E}[X]\mathbb{E}[Y]$ from $\mathbb{E}[XY]$ defines the **covariance**,

$$\operatorname{Cov}(X, Y) = \mathbb{E}[XY] - \mathbb{E}[X]\mathbb{E}[Y]$$

Independence makes $\operatorname{Cov}(X, Y) = 0$. The reverse implication is
false: $X \sim N(0,1)$ and $Y = X^2$ satisfy $\operatorname{Cov}(X,Y) =
\mathbb{E}[X^3] = 0$ by symmetry, yet $Y$ is a deterministic function of $X$
and about as dependent on it as two variables can be. Covariance measures only
the *linear* part of a relationship, and the variance of a sum picks it up:

$$\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\operatorname{Cov}(X, Y)$$

which reduces to the addition rule from the school tier exactly when the
covariance term vanishes.

## Functions of several random variables

A function $Z = g(X, Y)$ of two random variables is itself a random variable,
and three techniques recover its distribution from the joint one.

The **cdf method** works from the definition directly:
$F_Z(z) = P(g(X,Y) \le z)$ is the joint probability of the region
$\{(x,y) : g(x,y) \le z\}$, computed by integrating $f(x,y)$ over that region,
then differentiated in $z$ to get $f_Z(z)$.

The **change-of-variables formula** handles a one-to-one transformation
$(X, Y) \to (U, V)$ with inverse $x(u,v), y(u,v)$:

$$f_{U,V}(u, v) = f_{X,Y}\big(x(u,v),\, y(u,v)\big) \, |J|$$

where $J = \partial(x,y)/\partial(u,v)$ is the Jacobian determinant of the
inverse transformation. It generalises the single-variable substitution rule
to two dimensions at once.

The **moment generating function method** is the fastest route for a sum of
independent variables: if $X$ and $Y$ are independent, $M_{X+Y}(t) = M_X(t)
M_Y(t)$, and recognising the product as the mgf of a named family identifies
the distribution of the sum without any integration. The sum of two
independent Poisson variables with means $\lambda_1$ and $\lambda_2$ has mgf
$e^{\lambda_1(e^t - 1)} e^{\lambda_2(e^t-1)} = e^{(\lambda_1+\lambda_2)(e^t-1)}$,
which is the mgf of a Poisson with mean $\lambda_1 + \lambda_2$, so that is the
distribution of the sum.

## Order statistics

Given an i.i.d. sample $X_1, \dots, X_n$ from a continuous distribution with
cdf $F$ and density $f$, sort the values to get the **order statistics**
$X_{(1)} \le \dots \le X_{(n)}$. The maximum is at most $x$ exactly when every
$X_i$ is at most $x$, so

$$F_{X_{(n)}}(x) = P(X_{(n)} \le x) = P(X_1 \le x, \dots, X_n \le x) = F(x)^n$$

using independence to turn the joint probability into a product. Differentiate
to get the density: $f_{X_{(n)}}(x) = n F(x)^{n-1} f(x)$. The minimum exceeds
$x$ exactly when every $X_i$ exceeds $x$, giving
$F_{X_{(1)}}(x) = 1 - [1 - F(x)]^n$ and
$f_{X_{(1)}}(x) = n[1 - F(x)]^{n-1} f(x)$.

## Assumptions and when they fail

- **Independence** is what turns the joint cdf of a maximum or minimum into a
  power of $F$; for dependent observations, such as measurements taken close
  together in time, the order statistic densities above no longer apply.
- **A rectangular support** is required for the factorisation test of
  independence to even be checkable in the way described; a triangular or
  otherwise coupled support rules out independence before you compute anything.
- **A one-to-one, differentiable transformation with a non-zero Jacobian** is
  required for the change-of-variables formula. A transformation that is not
  one-to-one, such as $Z = X^2$, needs the region split into pieces where it is
  one-to-one before the formula applies.
- **Existence of the moment generating function** in an interval around 0 is
  needed before the mgf method can be used at all; some distributions, such as
  the Cauchy, have no mgf, and the method offers nothing for them.
- **Only linear dependence is captured by covariance.** A zero covariance
  never licenses an independence claim, as the $X, X^2$ example shows.

## A worked example

Two components in a machine have independent lifetimes $X \sim
\text{Exponential}(\lambda = 1)$ and $Y \sim \text{Exponential}(\lambda = 1)$,
measured in years. The machine fails the moment the first component does, so
its lifetime is $Z = \min(X, Y)$.

```python
import numpy as np
from scipy import stats

n = 200_000
x = stats.expon.rvs(scale=1, size=n)
y = stats.expon.rvs(scale=1, size=n)
z = np.minimum(x, y)

print(z.mean())          # close to 0.5
print(stats.expon.rvs(scale=0.5, size=n).mean())  # the claimed distribution
```

The order statistic formula for the minimum, with $F(x) = 1 - e^{-x}$, gives

$$P(Z \le z) = 1 - [1 - F(z)]^2 = 1 - e^{-2z}$$

which is the cdf of an $\text{Exponential}(\lambda = 2)$ variable, with mean
$1/2$. The simulation above draws 200,000 pairs, takes the minimum of each
pair, and its sample mean lands close to 0.5, matching the exponential with
rate 2 rather than the rate-1 components it was built from. A machine with two
independent, equally reliable parts that fails at the first breakage lasts
half as long, on average, as either part would alone.

## Stepping up

This tier worked with densities as given objects, checked independence by eye
on the support, and derived the mgf and order statistic results without asking
what justifies swapping a sum for an integral or an integral for another
integral in a different order. The postgraduate tier supplies that
justification, states the multivariate normal in a form that survives
covariance matrices too degenerate to have an ordinary density, and proves the
one fact the next chapter needs outright: for a normal sample, the sample mean
and the sample variance are not only uncorrelated but fully independent, a
result with no counterpart outside the normal family.
