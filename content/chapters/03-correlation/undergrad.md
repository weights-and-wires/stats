---
tier: undergrad
minutes: 17
sources:
  - "Wackerly §5.7"
  - "Wackerly §5.8"
  - "Weiss ch. 14"
questions:
  - q: "Derive $\\operatorname{Var}(X+Y) = \\operatorname{Var}(X) + \\operatorname{Var}(Y) + 2\\operatorname{Cov}(X,Y)$ without assuming independence."
    a: "Write $\\operatorname{Var}(X+Y) = \\mathbb{E}[((X-\\mu_X)+(Y-\\mu_Y))^2]$ and expand the square: $\\mathbb{E}[(X-\\mu_X)^2] + \\mathbb{E}[(Y-\\mu_Y)^2] + 2\\mathbb{E}[(X-\\mu_X)(Y-\\mu_Y)]$. The first two terms are $\\operatorname{Var}(X)$ and $\\operatorname{Var}(Y)$ by definition, and the third is $2\\operatorname{Cov}(X,Y)$ by definition. No independence was used; independence is only what makes the covariance term vanish."
  - q: "Show that $X \\sim N(0,1)$ and $Y = X^2$ have zero correlation despite $Y$ being a deterministic function of $X$."
    a: "$\\operatorname{Cov}(X,Y) = \\mathbb{E}[X^3] - \\mathbb{E}[X]\\mathbb{E}[X^2]$. For a standard normal, $\\mathbb{E}[X] = 0$ and $\\mathbb{E}[X^3] = 0$ because the density is symmetric about 0, so every odd moment vanishes. Both terms are 0, so $\\operatorname{Cov}(X,Y) = 0$ and $\\rho = 0$. Yet knowing $X$ tells you $Y$ exactly, because the dependence is entirely through the curve $y = x^2$, which a linear measure cannot see."
  - q: "Why does Fisher's $z$ transformation make confidence intervals for $\\rho$ easier to build than working with $r$ directly?"
    a: "The sampling distribution of $r$ is skewed whenever $\\rho$ is far from 0, and its variance depends on $\\rho$ itself, which you do not know. Fisher's transform $z = \\operatorname{arctanh}(r)$ is, for approximately bivariate normal data, approximately normal with a variance $1/(n-3)$ that does not depend on $\\rho$. A normal distribution with known, $\\rho$-free variance is exactly what you need to build an interval by the usual $\\pm 1.96$ recipe, and transforming the endpoints back with $\\tanh$ recovers an interval for $\\rho$."
  - q: "A test's true score $X$ and an outcome $Y$ have correlation $\\rho_{XY} = 0.6$. You only observe $X' = X + e$ for measurement error $e$ with $\\operatorname{Var}(e) = \\operatorname{Var}(X)$, independent of both $X$ and $Y$. What correlation do you actually measure?"
    a: "Attenuation gives $\\rho_{X'Y} = \\rho_{XY} \\cdot \\sigma_X / \\sqrt{\\sigma_X^2 + \\sigma_e^2}$. With $\\operatorname{Var}(e) = \\operatorname{Var}(X)$, the ratio is $\\sigma_X/\\sqrt{2\\sigma_X^2} = 1/\\sqrt{2}$, so the observed correlation is $0.6/\\sqrt{2} \\approx 0.42$. Doubling the variance of the noise relative to the signal shrank an honest 0.6 correlation down to something that looks like a moderate 0.42, purely from measurement error."
---

The school tier gave you $r$ as a ratio of sums computed from a table and
told you it lands between $-1$ and $1$. Neither claim was shown, and the
table-of-numbers view cannot show them: a fixed list of eight values has
nothing to be proved about beyond the arithmetic you already did. This tier
treats $X$ and $Y$ as random variables with a joint distribution, which
turns correlation into a quantity with properties you can derive rather than
assert.

## What you already know

- Expectation is linear: $\mathbb{E}[aX + bY] = a\mathbb{E}[X] + b\mathbb{E}[Y]$.
- $\operatorname{Var}(X) = \mathbb{E}[(X-\mu_X)^2]$ and
  $\operatorname{Var}(aX+b) = a^2\operatorname{Var}(X)$.
- For independent $X$ and $Y$, $\mathbb{E}[XY] = \mathbb{E}[X]\mathbb{E}[Y]$
  and $\operatorname{Var}(X+Y) = \operatorname{Var}(X) + \operatorname{Var}(Y)$.
- A random sample $X_1,\dots,X_n$ is $n$ independent draws from one
  distribution.

## Covariance and the correlation coefficient

The **covariance** of $X$ and $Y$ is

$$\operatorname{Cov}(X,Y) = \mathbb{E}\big[(X-\mu_X)(Y-\mu_Y)\big] = \mathbb{E}[XY] - \mu_X\mu_Y$$

Covariance is positive when $X$ and $Y$ tend to sit on the same side of
their means together, negative when they tend to sit on opposite sides, and
its size depends on the units of both variables: measuring $X$ in
centimetres instead of metres multiplies $\operatorname{Cov}(X,Y)$ by 100.
That dependence on units is a defect if you want a number that describes the
strength of a relationship rather than the scale of a measurement.

The **correlation coefficient** removes it by dividing by both standard
deviations:

$$\rho = \operatorname{Corr}(X,Y) = \frac{\operatorname{Cov}(X,Y)}{\sigma_X \sigma_Y}$$

Rescaling $X$ or $Y$ by a positive constant, or shifting either by any
constant, leaves $\rho$ unchanged, which is exactly the property Pearson's
$r$ needed and the school tier could only assert.

## Why correlation cannot exceed 1 in size

For any two random variables $U$ and $V$ with finite variance and any real
$t$,

$$0 \le \mathbb{E}[(U + tV)^2] = \mathbb{E}[U^2] + 2t\,\mathbb{E}[UV] + t^2\mathbb{E}[V^2]$$

The right side is a quadratic in $t$ that never goes negative, so it cannot
have two distinct real roots, which means its discriminant is at most zero:

$$4\big(\mathbb{E}[UV]\big)^2 - 4\,\mathbb{E}[U^2]\,\mathbb{E}[V^2] \le 0 \quad\Longrightarrow\quad \big(\mathbb{E}[UV]\big)^2 \le \mathbb{E}[U^2]\,\mathbb{E}[V^2]$$

This is the Cauchy-Schwarz inequality. Set $U = X - \mu_X$ and
$V = Y - \mu_Y$: it becomes
$\operatorname{Cov}(X,Y)^2 \le \operatorname{Var}(X)\operatorname{Var}(Y)$,
and dividing through gives $\rho^2 \le 1$, so $-1 \le \rho \le 1$.

## When correlation is exactly $\pm 1$

The quadratic above touches zero, rather than staying strictly positive,
exactly when it has a repeated root $t_0$, which happens exactly when
$U + t_0 V = 0$ with probability 1. Translating back,
$|\rho| = 1$ holds exactly when there is a constant $c \ne 0$ with

$$Y - \mu_Y = c(X - \mu_X) \quad \text{with probability 1}$$

which says $Y$ is an affine function of $X$: $Y = a + cX$ almost surely, with
$c > 0$ when $\rho = 1$ and $c < 0$ when $\rho = -1$. A correlation of exactly
1 in size is not a strong linear relationship. It is a perfectly linear one,
with every point of the joint distribution sitting on a single line.

## Independence, dependence, and what correlation misses

If $X$ and $Y$ are independent, $\mathbb{E}[XY] = \mathbb{E}[X]\mathbb{E}[Y]$,
so $\operatorname{Cov}(X,Y) = 0$ and $\rho = 0$. The converse fails, and the
standard counterexample is worth carrying with you.

Let $X \sim N(0,1)$ and $Y = X^2$. Because the standard normal density is
symmetric about 0, every odd moment is 0, so $\mathbb{E}[X] = 0$ and
$\mathbb{E}[X^3] = 0$. Then

$$\operatorname{Cov}(X,Y) = \mathbb{E}[X \cdot X^2] - \mathbb{E}[X]\mathbb{E}[X^2] = \mathbb{E}[X^3] - 0 = 0$$

so $\rho = 0$, and yet $Y$ is a deterministic function of $X$: the strongest
dependence two variables can have. Correlation measures only the linear
part of a relationship, and the relationship here is entirely curved.

## The sample correlation coefficient and Fisher's $z$

Given a sample $(X_1,Y_1),\dots,(X_n,Y_n)$, the sample correlation
coefficient $r$ replaces every population moment above with its sample
counterpart and estimates $\rho$. Its exact sampling distribution is
awkward: it is skewed whenever $\rho$ is far from 0, and its variance
depends on the unknown $\rho$, both of which make a direct confidence
interval for $\rho$ hard to build from $r$ alone.

**Fisher's $z$ transformation**, $z = \operatorname{arctanh}(r) = \tfrac{1}{2}\ln\!\left(\tfrac{1+r}{1-r}\right)$,
exists to remove both problems at once. For data reasonably close to
bivariate normal, $z$ is approximately normal with mean close to
$\operatorname{arctanh}(\rho)$ and variance $1/(n-3)$, a variance that no
longer depends on $\rho$. A normal quantity with known variance is exactly
what supports a $\pm 1.96$ style confidence interval, computed on the $z$
scale and mapped back to the $r$ scale with $\tanh$.

## Attenuation from measurement error

Suppose $Y$ is what you want to relate to a true quantity $X$, but you can
only measure $X' = X + e$, where the measurement error $e$ has mean 0,
variance $\sigma_e^2$, and is independent of both $X$ and $Y$. Since $e$ is
independent of $Y$, $\operatorname{Cov}(X', Y) = \operatorname{Cov}(X, Y)$,
and since $e$ is independent of $X$,
$\operatorname{Var}(X') = \sigma_X^2 + \sigma_e^2$. The observed correlation
is therefore

$$\rho_{X'Y} = \frac{\operatorname{Cov}(X,Y)}{\sqrt{(\sigma_X^2 + \sigma_e^2)\,\sigma_Y^2}} = \rho_{XY} \cdot \frac{\sigma_X}{\sqrt{\sigma_X^2 + \sigma_e^2}}$$

The multiplier is always below 1, so measurement error always shrinks the
observed correlation toward zero, never away from it. This shrinkage is
called **attenuation**, and it means a weak observed correlation can still
be consistent with a strong true relationship measured badly.

## Assumptions and when they fail

- **Finite variance.** $\operatorname{Cov}$ and $\rho$ need
  $\mathbb{E}[X^2]$ and $\mathbb{E}[Y^2]$ to exist. For a heavy-tailed
  distribution such as the Cauchy, they do not, and a sample correlation
  computed from such data can swing wildly from one sample to the next
  without settling near anything.
- **Linearity is the only relationship captured.** A correlation near 0
  never rules out a strong non-linear relationship, as the $X$, $X^2$
  example shows. Plot the data before trusting $\rho = 0$ to mean
  unrelated.
- **Fisher's $z$ needs approximate bivariate normality.** For markedly
  non-normal data, or for small $n$, the normal approximation to $z$ is
  poor and the resulting interval can miscover $\rho$ more often than its
  stated confidence level admits.
- **Attenuation assumes independent measurement error.** If the error in
  measuring $X$ correlates with $Y$ or with the true $X$ in a way this
  model excludes, the observed correlation can move in either direction, not
  only toward zero.
- **A sample correlation is itself a random variable.** With small $n$, $r$
  can sit far from $\rho$ even when every calculation is correct, which is
  exactly why the confidence interval in the worked example below is wide.

## A worked example

Reuse the eight students from the school tier's worked example, where
$r \approx 0.987$. With $n = 8$, is that value precise, or could a
population correlation quite far from 0.987 have produced it?

```python
import numpy as np

x = np.array([4, 6, 8, 5, 7, 9, 3, 6])
y = np.array([20, 28, 32, 22, 30, 35, 15, 26])

r = np.corrcoef(x, y)[0, 1]        # 0.987
n = len(x)
z = np.arctanh(r)                  # Fisher's z
se = 1 / np.sqrt(n - 3)            # variance 1/(n-3), independent of rho
lo, hi = np.tanh(z - 1.96 * se), np.tanh(z + 1.96 * se)
print(r, lo, hi)                   # 0.987  0.93  1.00
```

The 95% interval for $\rho$ runs from about 0.93 to nearly 1.00. Even a
correlation this close to 1 carries real uncertainty at $n = 8$: the data
are consistent with a true correlation anywhere in that band, not pinned
down to 0.987. A sample this small buys you the direction and the rough
size of the relationship, and not much more precision than that.

## Stepping up

This tier treated $\rho$ as a ratio of moments and proved its bound with an
algebraic trick, the discriminant of a quadratic. The postgraduate tier
gives that trick a home: covariance is an inner product on the space of
mean-zero, finite-variance random variables, $\rho$ is the cosine of the
angle between $X$ and $Y$ in that space, and Cauchy-Schwarz is the
ordinary geometric fact that a cosine cannot exceed 1 in size. That
geometry also explains why the normal distribution is special, where zero
correlation does upgrade to independence, and it opens the door to measures
of dependence, such as mutual information and distance correlation, built
to catch relationships like $Y = X^2$ that correlation is built to miss.
