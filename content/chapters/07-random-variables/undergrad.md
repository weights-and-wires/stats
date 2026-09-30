---
tier: undergrad
minutes: 16
sources:
  - "Wackerly §3.1–3.2, §4.1–4.3"
  - "Weiss ch. 5–6"
questions:
  - q: "Prove that a cumulative distribution function F is non-decreasing, directly from the axioms of probability."
    a: "Take $a \\le b$. The event $\\{X \\le a\\}$ is a subset of the event $\\{X \\le b\\}$, because any outcome with $X \\le a$ also satisfies $X \\le b$. Probability is monotone with respect to set inclusion, so $P(X \\le a) \\le P(X \\le b)$, which is exactly $F(a) \\le F(b)$. Nothing about the shape of the distribution was used, only that a smaller upper bound gives a smaller or equal event."
  - q: "A random variable X is discrete with a jump in its cdf at x = 3. What is p(3) in terms of F, and why does the same idea fail for a continuous random variable?"
    a: "The jump size is $p(3) = F(3) - F(3^-)$, the value of F at 3 minus its limit approaching 3 from the left, because that gap is exactly the probability mass that arrived at the single point 3. For a continuous random variable, F has no jumps: it is continuous everywhere, so $F(3) - F(3^-) = 0$ for every point, which matches the fact that a continuous random variable assigns zero probability to any single value."
  - q: "X is Uniform(0, 1) and Y = X^2. Find the density of Y using the cdf method, and say why you cannot use the shortcut formula f_Y(y) = f_X(g^{-1}(y)) |dg^{-1}/dy| without checking something first."
    a: "For $0 \\le y \\le 1$, $F_Y(y) = P(X^2 \\le y) = P(X \\le \\sqrt{y}) = \\sqrt{y}$, since X is Uniform(0,1) so its cdf is the identity on [0,1]. Differentiating gives $f_Y(y) = \\tfrac{1}{2}y^{-1/2}$ on $(0, 1)$. The shortcut formula needs $g$ to be monotonic on the range of $X$, so that $g^{-1}$ is a genuine function; $g(x) = x^2$ is monotonic on $[0, 1]$ here, which is why the shortcut happens to agree, but it would fail for a $g$ that is not one-to-one, such as $g(x) = x^2$ on $[-1, 1]$, where two values of $x$ map to the same $y$."
  - q: "Why does the probability integral transform F(X) ~ Uniform(0, 1) require F to be continuous and strictly increasing, and what breaks if X is discrete?"
    a: "The proof computes $P(F(X) \\le u) = P(X \\le F^{-1}(u)) = F(F^{-1}(u)) = u$, and this chain needs $F^{-1}$ to exist as an honest inverse, which requires $F$ to be strictly increasing (so it is one-to-one) and continuous (so every $u$ in $(0,1)$ is actually hit). If X is discrete, F is a step function: it skips values on its way up, so most $u$ have no $x$ with $F(x) = u$, and $F(X)$ takes only the handful of values $F$ jumps to, which is nothing like a uniform distribution."
---

The school tier gave you two separate recipes: sum a probability mass
function to get a cumulative distribution function, or take the area under a
density. Neither recipe explained why those are the only two cases, what a
random variable that is part-discrete and part-continuous should do, or how
to find the distribution of a new random variable built out of an old one.
This tier answers all three by working from a single formal object.

## What you already know

- A discrete random variable has a probability mass function $p(x) \ge 0$
  with $\sum_x p(x) = 1$.
- A continuous random variable has a density $f(x) \ge 0$ with
  $\int_{-\infty}^{\infty} f(x)\,dx = 1$, and $P(X = x) = 0$ for every $x$.
- The cumulative distribution function $F(x) = P(X \le x)$ is a running total
  of probability, built from $p$ by summing or from $f$ by integrating.
- The probability of an interval comes from $F$ or from summing or
  integrating over that interval.

## The random variable as a function

A **random variable** is a function $X$ from the outcomes of an experiment to
the real numbers. For two dice, the outcome is a pair of faces, and $X$ maps
each pair to its sum. The randomness lives entirely in which outcome occurs;
once it does, $X$ assigns it a number with no further randomness involved.

This is the object every later definition is a statement about. Rather than
working with $X$ directly, you work with the **distribution** it induces: for
any set $A$ of real numbers, $P(X \in A)$ is the probability of the outcomes
that $X$ sends into $A$. The cumulative distribution function is the special
case $A = (-\infty, x]$.

## Properties of the distribution function

Three properties hold for every cumulative distribution function, and they
hold because of the axioms of probability, not because of any assumption
about $X$.

**Non-decreasing.** If $a \le b$, then $\{X \le a\} \subseteq \{X \le b\}$, so
$F(a) \le F(b)$.

**Right-continuous.** $F(x) = \lim_{h \to 0^+} F(x + h)$. This follows from
continuity of probability: the events $\{X \le x + 1/n\}$ shrink down to
$\{X \le x\}$ as $n \to \infty$, and probability respects that limit.

**Limits at the ends.** $\lim_{x \to -\infty} F(x) = 0$ and
$\lim_{x \to \infty} F(x) = 1$, because the events $\{X \le x\}$ shrink to the
impossible event as $x \to -\infty$ and grow to the certain event as
$x \to \infty$.

These three properties are not only necessary, they are sufficient: any
function with these properties is the cumulative distribution function of
some random variable. That converse is what lets you build a distribution by
writing down a function with the right shape, rather than starting from an
experiment (Wackerly §4.2 constructs the argument in full).

## Recovering the pmf and the density from F

Given $F$, you can read off which kind of random variable you have.

If $X$ is discrete, $F$ is a step function, and the jump at a point $x$ is
exactly the probability mass there:

$$p(x) = F(x) - F(x^-)$$

where $F(x^-)$ is the limit of $F$ approaching $x$ from the left.

If $X$ is continuous and $F$ is differentiable, the density is the
derivative:

$$f(x) = \frac{d}{dx} F(x)$$

by the fundamental theorem of calculus applied to $F(x) = \int_{-\infty}^x
f(t)\,dt$. A continuous random variable is precisely one whose $F$ has no
jumps at all.

## Mixed distributions

Real measurements are not always purely one or the other. Consider daily
rainfall $X$ at a weather station: on a fraction $p_0$ of days it does not
rain at all, so $P(X = 0) = p_0 > 0$, and on the days it does rain, the amount
follows a continuous density $g$ on $(0, \infty)$.

The cumulative distribution function combines both behaviours:

$$F(x) = \begin{cases} 0 & x < 0 \\ p_0 + (1 - p_0) G(x) & x \ge 0 \end{cases}$$

where $G$ is the cumulative distribution function of the continuous part.
$F$ has a jump of size $p_0$ at $x = 0$, accounting for the point mass, and
rises smoothly afterwards, accounting for the continuous part. Neither a
probability mass function alone nor a density alone describes $X$: you need
both a jump and a slope in the same function.

## The probability integral transform

Take a continuous random variable $X$ with a strictly increasing $F$. Define
$U = F(X)$. Then $U$ is Uniform(0, 1):

$$P(U \le u) = P(F(X) \le u) = P(X \le F^{-1}(u)) = F(F^{-1}(u)) = u$$

for $0 \le u \le 1$, which is exactly the cdf of a Uniform(0, 1) random
variable.

Running the argument backwards gives a way to simulate $X$: draw
$U \sim \text{Uniform}(0, 1)$ and set $X = F^{-1}(U)$. This is **inverse
transform sampling**, and it is the basis of most random number generation for
continuous distributions.

## Functions of a random variable: the cdf method

Given $Y = g(X)$ for a known function $g$, the cdf method finds $Y$'s
distribution by working through the cdf directly:

$$F_Y(y) = P(g(X) \le y) = P(X \in g^{-1}((-\infty, y]))$$

You express the event in terms of $X$, compute its probability using $X$'s
known distribution, and differentiate the result if you want $Y$'s density.
When $g$ is monotonic and differentiable, this reduces to a formula:

$$f_Y(y) = f_X(g^{-1}(y)) \left| \frac{d}{dy} g^{-1}(y) \right|$$

This is the change-of-variables formula for a single random variable. It says
precisely how a density reshapes when you stretch or compress its input
through $g$, and it is the idea that scales up, unchanged in spirit, to
transformations built from many variables at once.

## Assumptions and when they fail

- **Monotonicity for the change-of-variables shortcut.** The formula
  $f_Y(y) = f_X(g^{-1}(y))|dg^{-1}/dy|$ needs $g$ to be one-to-one on the
  range of $X$. For a $g$ that is not monotonic, such as $g(x) = x^2$ on
  $[-1, 1]$, you must sum the contributions from every branch of $g^{-1}$
  instead of applying the formula once.
- **Differentiability for recovering a density from F.** Where $F$ has a
  kink or a jump, $F'(x)$ either does not exist or misses the mass at the
  jump. A mixed distribution's density formula only applies away from the
  jump points.
- **Continuity and strict monotonicity for the probability integral
  transform.** If $F$ has flat stretches, $F^{-1}$ needs a generalised
  definition; if $F$ has jumps, $F(X)$ is not exactly Uniform(0, 1), because
  it skips the values $F$ jumps over.
- **Assuming a variable is purely one type.** Censored measurements, rounded
  values, and quantities with a meaningful zero, such as rainfall or waiting
  time until an event that might not happen, are common, and treating them as
  purely continuous drops the point mass entirely.

## A worked example

Inverse transform sampling turns uniform draws into draws from any
distribution whose cdf you can invert. For an exponential distribution with
rate $\lambda$, $F(x) = 1 - e^{-\lambda x}$ for $x \ge 0$, which inverts to
$F^{-1}(u) = -\ln(1 - u)/\lambda$.

```python
import numpy as np

rng = np.random.default_rng(seed=0)
lam = 2.0
u = rng.uniform(size=6)              # six draws from Uniform(0, 1)
x = -np.log(1 - u) / lam             # F^{-1}(u), the inverse cdf

print(np.round(u, 3))
print(np.round(x, 3))
```

Each entry of `x` is a draw from an Exponential($\lambda = 2$) distribution,
built from nothing but a uniform draw and the inverse of the target cdf. No
step in the computation refers to the exponential density directly, which is
the point: the probability integral transform reduces sampling from any
continuous distribution to sampling from Uniform(0, 1).

## Stepping up

This tier patched together a mixed distribution by guessing a formula that
combined a jump with a continuous part, and it never says why "discrete plus
continuous" should be the only two ingredients available. The postgraduate
tier replaces the guess with a theorem: every distribution decomposes into an
atomic part, an absolutely continuous part, and a third part, singular
continuous, that is not a technicality but a genuine third case with its own
standard example. It also gives the single definition, a measurable map and
its induced measure, that makes a probability mass function and a density
into two instances of one object rather than two separate recipes.
