---
tier: undergrad
minutes: 19
sources:
  - "Wackerly §3.4–3.8"
  - "Wackerly §4.4–4.7"
questions:
  - q: "Derive the Poisson pmf as the limit of the binomial pmf when $n \\to \\infty$ and $p \\to 0$ with $np = \\lambda$ fixed."
    a: "Write $P(X=k) = \\frac{n!}{k!(n-k)!}\\left(\\frac{\\lambda}{n}\\right)^k\\left(1-\\frac{\\lambda}{n}\\right)^{n-k}$. As $n \\to \\infty$, the ratio $n!/[(n-k)!n^k]$ tends to 1, since it is a product of $k$ terms each of the form $(n-i)/n \\to 1$, and $(1-\\lambda/n)^{n-k} \\to e^{-\\lambda}$ by the standard limit definition of the exponential. What remains is $\\frac{\\lambda^k}{k!}e^{-\\lambda}$, the Poisson pmf."
  - q: "Prove that the exponential distribution is memoryless: $P(X > s+t \\mid X > s) = P(X > t)$."
    a: "The survival function of $\\text{Exponential}(\\lambda)$ is $P(X>x) = \\int_x^\\infty \\lambda e^{-\\lambda u}\\,du = e^{-\\lambda x}$. Then $P(X>s+t \\mid X>s) = P(X>s+t)/P(X>s) = e^{-\\lambda(s+t)}/e^{-\\lambda s} = e^{-\\lambda t} = P(X>t)$. The distribution of the remaining wait does not depend on how long you have already waited."
  - q: "Why is the sum of two independent normal random variables normal, and what happens if they are dependent instead?"
    a: "For independent $X \\sim N(\\mu_1,\\sigma_1^2)$ and $Y \\sim N(\\mu_2,\\sigma_2^2)$, the moment generating function of $aX+bY$ is the product $M_X(at)M_Y(bt)$, because independence lets the expectation of the product factor into a product of expectations. That product simplifies to $\\exp\\{(a\\mu_1+b\\mu_2)t + (a^2\\sigma_1^2+b^2\\sigma_2^2)t^2/2\\}$, which is the moment generating function of $N(a\\mu_1+b\\mu_2, a^2\\sigma_1^2+b^2\\sigma_2^2)$, and a moment generating function determines its distribution. If $X$ and $Y$ are dependent, that factoring step fails. The sum is still normal when $X$ and $Y$ are jointly, not just individually, normal, but without joint normality a sum of dependent normals need not be normal."
  - q: "A hypergeometric variable counts successes drawn without replacement from a finite population of $N$ items with $K$ successes. Why does its mean still equal $nK/N$, the binomial's mean with $p=K/N$, even though the draws are not independent?"
    a: "Expectation is linear regardless of dependence, so $\\mathbb{E}[X]$ is the sum of the $n$ individual draws' expectations. By symmetry, each individual draw, considered on its own before you know the others, has the same marginal probability $K/N$ of being a success, so each contributes $K/N$ to the sum, giving $\\mathbb{E}[X] = nK/N$. The dependence between draws changes the variance, which needs the finite population correction, but it never touches the mean, because linearity of expectation makes no assumption about independence."
---

The school tier told you that counting successes in independent trials
produces the binomial formula, that counting rare events over a fixed span
produces the Poisson formula, and that a measurement built from many small
errors takes the normal shape, and it asked you to accept each formula as
given. This tier builds every family from the random experiment that
produces it, so that the formula stops being a thing you memorise and
becomes a thing you can rebuild whenever you forget it.

## What you already know

- $X_1,\dots,X_n$ independent and identically distributed means their joint
  pmf or density factors as a product of $n$ copies of the same marginal.
- Expectation is linear for any random variables, dependent or not:
  $\mathbb{E}[aX+bY] = a\mathbb{E}[X] + b\mathbb{E}[Y]$.
- For independent $X$ and $Y$, $\operatorname{Var}(X+Y) = \operatorname{Var}(X) + \operatorname{Var}(Y)$.
- A moment generating function $M_X(t) = \mathbb{E}[e^{tX}]$, where it exists
  on an interval around 0, determines the distribution uniquely, and the
  moment generating function of a sum of independent variables is the
  product of their individual moment generating functions.
- The binomial's mean $np$ and variance $np(1-p)$, stated in the school
  tier but not yet derived.

## Bernoulli trials: binomial, geometric, negative binomial

A **Bernoulli trial** is a single random variable $Y$ with $P(Y=1)=p$ and
$P(Y=0)=1-p$. Its moment generating function is
$M_Y(t) = (1-p) + pe^t$, read directly from the definition of expectation
over two outcomes.

**Binomial.** Let $X = \sum_{i=1}^{n} Y_i$ for independent Bernoulli($p$)
trials. Counting the number of ways to choose which $k$ of the $n$ trials
succeed gives the pmf

$$P(X=k) = \binom{n}{k}p^k(1-p)^{n-k}$$

Linearity gives $\mathbb{E}[X] = \sum_i \mathbb{E}[Y_i] = np$ without needing
independence at all. Independence is what the variance needs:
$\operatorname{Var}(X) = \sum_i \operatorname{Var}(Y_i) = np(1-p)$. Because
the $Y_i$ are independent, the moment generating function of the sum is the
product of the $n$ individual ones:

$$M_X(t) = \left[(1-p)+pe^t\right]^n$$

**Geometric.** Let $X$ count the trials up to and including the first
success. The event $X=k$ means the first $k-1$ trials fail and the $k$th
succeeds, and independence turns "and" into multiplication:

$$P(X=k) = (1-p)^{k-1}p, \qquad k = 1, 2, \dots$$

Summing the geometric series gives $\mathbb{E}[X] = 1/p$ and
$\operatorname{Var}(X) = (1-p)/p^2$, and the moment generating function is
$M_X(t) = pe^t/[1-(1-p)e^t]$ for $t < -\log(1-p)$.

**Negative binomial.** Let $X$ count the trials up to and including the
$r$th success. Because the trials after each success are, by independence,
a fresh copy of the same experiment, $X$ is a sum of $r$ independent
geometric($p$) variables, one for the wait between each pair of consecutive
successes. That story alone gives the mean and variance without new work:
$\mathbb{E}[X] = r/p$ and $\operatorname{Var}(X) = r(1-p)/p^2$, and the pmf
counts the ways to place the first $r-1$ successes among the first $k-1$
trials:

$$P(X=k) = \binom{k-1}{r-1}p^r(1-p)^{k-r}, \qquad k = r, r+1, \dots$$

## Sampling without replacement: the hypergeometric

A population of $N$ items contains $K$ successes. Drawing $n$ items without
replacement and letting $X$ count the successes gives the hypergeometric
pmf, found by counting favourable and total ways to draw:

$$P(X=k) = \frac{\binom{K}{k}\binom{N-K}{n-k}}{\binom{N}{n}}$$

The draws are not independent, since removing one item changes the odds for
the next, but each individual draw still has marginal probability $K/N$ of
success by symmetry, so linearity of expectation gives $\mathbb{E}[X]=nK/N$
regardless. The variance does have to account for the dependence, and it
carries the finite population correction from the sampling chapter:

$$\operatorname{Var}(X) = n\frac{K}{N}\left(1-\frac{K}{N}\right)\frac{N-n}{N-1}$$

## A limit of binomials: the Poisson

Let $n \to \infty$ and $p \to 0$ with $np = \lambda$ held fixed. Substituting
$p = \lambda/n$ into the binomial pmf:

$$P(X=k) = \frac{n!}{k!(n-k)!}\left(\frac{\lambda}{n}\right)^k\left(1-\frac{\lambda}{n}\right)^{n-k}$$

The factor $n!/[(n-k)!n^k]$ is a product of $k$ terms of the form
$(n-i)/n$, each tending to 1, and $(1-\lambda/n)^{n-k} \to e^{-\lambda}$ by
the limit that defines the exponential function. What survives is

$$P(X=k) \to \frac{\lambda^k e^{-\lambda}}{k!}$$

the Poisson pmf. The approximation is good once $n$ is large and $p$ is
small enough that $np$ is moderate. The mean and variance follow the same
limit: the binomial's $np \to \lambda$ and $np(1-p) \to \lambda$, since
$p \to 0$, so both the Poisson's mean and its variance equal $\lambda$. The
moment generating function confirms it directly:

$$M_X(t) = \sum_{k=0}^{\infty} e^{tk}\frac{\lambda^k e^{-\lambda}}{k!} = e^{-\lambda}\sum_{k=0}^{\infty}\frac{(\lambda e^t)^k}{k!} = e^{-\lambda}e^{\lambda e^t} = \exp\{\lambda(e^t-1)\}$$

## Continuous families

**Uniform.** A variable spread evenly over $[a,b]$ has density
$f(x) = 1/(b-a)$. Direct integration gives $\mathbb{E}[X] = (a+b)/2$, and the
same routine algebra behind $\mathbb{E}[X^2] = (a^2+ab+b^2)/3$ gives
$\operatorname{Var}(X) = (b-a)^2/12$.

**Exponential.** With density $f(x) = \lambda e^{-\lambda x}$ for $x \ge 0$,
the exponential has $\mathbb{E}[X]=1/\lambda$ and
$\operatorname{Var}(X)=1/\lambda^2$. Its defining property is memorylessness:
the survival function is $P(X>x) = e^{-\lambda x}$, so

$$P(X>s+t \mid X>s) = \frac{P(X>s+t)}{P(X>s)} = \frac{e^{-\lambda(s+t)}}{e^{-\lambda s}} = e^{-\lambda t} = P(X>t)$$

A component with this distribution is exactly as likely to fail in the next
minute whether it is brand new or has run for a year.

**Gamma as a sum of exponentials.** The moment generating function of a
single Exponential($\lambda$) is $M(t) = \lambda/(\lambda-t)$ for $t<\lambda$,
found by integrating $\int_0^\infty \lambda e^{-\lambda x}e^{tx}\,dx$. For
$\alpha$ independent Exponential($\lambda$) variables, the moment generating
function of their sum is the product:

$$M(t) = \left(\frac{\lambda}{\lambda-t}\right)^\alpha$$

which is the moment generating function of the Gamma($\alpha,\lambda$)
distribution. The sum of $\alpha$ waiting times to independent rare events
is the waiting time to the $\alpha$th one, so $\mathbb{E}[X]=\alpha/\lambda$
and $\operatorname{Var}(X)=\alpha/\lambda^2$ follow immediately from summing
$\alpha$ independent exponentials' moments.

**Beta.** On $(0,1)$, the density $f(x) = x^{\alpha-1}(1-x)^{\beta-1}/B(\alpha,\beta)$
uses the Beta function $B(\alpha,\beta)=\Gamma(\alpha)\Gamma(\beta)/\Gamma(\alpha+\beta)$
purely to make the density integrate to 1. Its mean follows from the ratio
of two Beta functions and the recursion $\Gamma(\alpha+1)=\alpha\Gamma(\alpha)$:

$$\mathbb{E}[X] = \frac{B(\alpha+1,\beta)}{B(\alpha,\beta)} = \frac{\alpha}{\alpha+\beta}$$

and the same recursion, applied one step further, gives
$\operatorname{Var}(X) = \dfrac{\alpha\beta}{(\alpha+\beta)^2(\alpha+\beta+1)}$.

**Normal.** With density
$f(x) = \frac{1}{\sqrt{2\pi}\sigma}\exp\{-(x-\mu)^2/2\sigma^2\}$, the normal
has mean $\mu$ and variance $\sigma^2$ by construction, and moment
generating function $M(t) = \exp\{\mu t + \sigma^2 t^2/2\}$.

## How the families relate

- **Binomial to Poisson.** Derived above: a limit of binomials with
  $np$ held fixed.
- **Sums of normals.** For independent $X \sim N(\mu_1,\sigma_1^2)$ and
  $Y \sim N(\mu_2,\sigma_2^2)$, the moment generating function of $aX+bY$
  factors as $M_X(at)M_Y(bt)$, which multiplies out to
  $\exp\{(a\mu_1+b\mu_2)t+(a^2\sigma_1^2+b^2\sigma_2^2)t^2/2\}$, the moment
  generating function of $N(a\mu_1+b\mu_2, a^2\sigma_1^2+b^2\sigma_2^2)$.
- **Gamma to chi-square.** The chi-square distribution with $k$ degrees of
  freedom is exactly Gamma($k/2, 1/2$). Proving this needs the distribution
  of a squared standard normal, which the one-variable cdf method of
  [Random variables](/book/07-random-variables) gives, and then the moment
  generating function to add $k$ independent squares. Treat it here as a fact
  to use, with a pointer to Wackerly §4.6 and the Going deeper section of
  this chapter's web edition.
- **Beta to uniform.** Setting $\alpha=\beta=1$ in the Beta density gives
  $f(x) = x^0(1-x)^0/B(1,1) = 1$ on $(0,1)$, which is Uniform$(0,1)$ exactly.
- **Exponential to geometric.** The geometric is the discrete analogue of
  the exponential: both are the only memoryless distributions on their
  respective supports. Rescaling a geometric's trial count into continuous
  time, with $p=\lambda/n$ trials per unit time and $n\to\infty$, reproduces
  the exponential by the same limiting argument used for the Poisson.

## Assumptions and when they fail

- The binomial needs independent trials with a constant success probability.
  Sampling without replacement from a population where $n$ is a
  non-negligible fraction of $N$ breaks both, and the hypergeometric is the
  correct model, though the binomial stays a good approximation once $n/N$
  is small.
- The Poisson limit needs $n$ large and $p$ small with $np$ moderate; when
  neither holds, the binomial itself is the model, not its limit. Poisson
  also assumes events occur independently at a constant rate, which real
  event streams often violate: clustering inflates the variance above
  $\lambda$, a symptom called overdispersion.
- Exponential and gamma need a constant hazard rate. A component that wears
  out or wears in as it ages violates this, and a distribution whose hazard
  changes with age, such as the Weibull, is needed instead.
- The formulas above assume the defining integral or sum converges, which
  holds for these families over the parameter ranges given, but does not
  hold for every distribution the previous chapter's tools can still
  summarise.
- A sum of independent normal variables is normal. Joint normality also
  guarantees a normal sum, but without it a sum of dependent normal
  variables need not be normal, a distinction the next chapter, on several
  variables at once, makes precise.

## A worked example

The following code checks two of this chapter's claims numerically: that the
Poisson pmf approximates the binomial pmf well when $n$ is large and $p$ is
small, and that the exponential distribution is memoryless.

```python
import numpy as np
from scipy import stats

n, p, k = 200, 0.02, 3
binom_exact = stats.binom.pmf(k, n, p)
poisson_approx = stats.poisson.pmf(k, mu=n * p)
print(binom_exact, poisson_approx)  # nearly identical, both near 0.195

lam, s, t = 0.5, 2.0, 1.5
lhs = stats.expon.sf(s + t, scale=1 / lam) / stats.expon.sf(s, scale=1 / lam)
rhs = stats.expon.sf(t, scale=1 / lam)
print(lhs, rhs)  # equal, confirming memorylessness
```

## Stepping up

Every family here arrived by its own separate argument: a counting story for
the binomial, a limit for the Poisson, a memorylessness proof for the
exponential. The postgraduate tier shows that binomial, Poisson, normal,
gamma, and beta are all instances of one algebraic template, the exponential
family, with a natural parameter and a sufficient statistic from which the
mean and variance drop out by differentiating a single function rather than
re-deriving each moment by hand. It also explains why the uniform
distribution introduced here refuses to fit that template, and what that
refusal costs it.
