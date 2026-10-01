---
tier: postgrad
minutes: 21
sources:
  - "Casella & Berger §3.4"
  - "Marden ch. 5"
questions:
  - q: "State the exponential family form and identify the natural parameter, sufficient statistic, and log-partition function for the Poisson distribution."
    a: "The exponential family form is $f(x\\mid\\theta) = h(x)\\exp\\{\\eta(\\theta)T(x) - A(\\eta)\\}$. Writing the Poisson pmf as $\\frac{1}{x!}\\exp\\{x\\log\\lambda - \\lambda\\}$ gives natural parameter $\\eta = \\log\\lambda$, sufficient statistic $T(x)=x$, log-partition function $A(\\eta) = e^\\eta$ (which equals $\\lambda$), and base measure $h(x)=1/x!$."
  - q: "Prove that $A'(\\eta) = \\mathbb{E}[T(X)]$ for a one-parameter exponential family."
    a: "Since $f(x\\mid\\eta)=h(x)\\exp\\{\\eta T(x)-A(\\eta)\\}$ integrates to 1 for every $\\eta$ in the natural parameter space, differentiate both sides with respect to $\\eta$. Assuming the regularity that lets you swap differentiation and integration, the derivative of the left side is $\\int h(x)(T(x)-A'(\\eta))\\exp\\{\\eta T(x)-A(\\eta)\\}\\,dx = \\mathbb{E}[T(X)] - A'(\\eta)$, and the derivative of the constant 1 is 0. Setting these equal gives $A'(\\eta) = \\mathbb{E}[T(X)]$."
  - q: "Why is $N(\\theta,\\theta^2)$ a curved exponential family rather than a full one?"
    a: "The two-parameter normal family has natural parameters $\\eta_1=\\mu/\\sigma^2$ and $\\eta_2=-1/(2\\sigma^2)$, which range independently over an open two-dimensional set when $\\mu$ and $\\sigma^2$ are free. Setting $\\mu=\\theta$ and $\\sigma^2=\\theta^2$ forces $\\eta_1=1/\\theta$ and $\\eta_2=-1/(2\\theta^2)=-\\eta_1^2/2$, so as $\\theta$ varies, $(\\eta_1,\\eta_2)$ traces a one-dimensional curve inside the two-dimensional natural parameter space rather than filling it. A single real parameter can only ever trace a curve, which is the defining feature of a curved exponential family."
  - q: "Why does Uniform($0,\\theta$) fail to be an exponential family, and what is one concrete consequence?"
    a: "The exponential family form requires the support $\\{x : f(x\\mid\\theta) > 0\\}$ to be the same set for every value of $\\theta$, so that the whole $\\theta$-dependence sits inside the exponential term. Uniform($0,\\theta$) has support $[0,\\theta]$, which changes with $\\theta$, so no rearrangement puts it in the required form. One concrete consequence: the maximum likelihood estimator, the sample maximum, converges at rate $n$ rather than the usual $\\sqrt n$, and $n(\\theta-\\hat\\theta)$ converges in distribution to an exponential, not a normal, limit."
---

The undergraduate tier built the binomial, Poisson, normal, gamma, and beta
families from separate arguments: a counting rule, a limit, a memorylessness
proof, a sum of exponentials. Each derivation worked, and none of them
explains why the same two facts, that the mean and variance can always be
read off without a fresh integral, kept turning up. This tier replaces five
separate constructions with one algebraic template, and shows that the
recurring convenience is a structural property of that template, not a
coincidence about these five families.

## What you already know

- A moment generating function $M_X(t)=\mathbb{E}[e^{tX}]$, where it exists
  on an open interval around 0, determines the distribution uniquely.
- $\mathbb{E}[\bar X]=\mu$ and $\operatorname{Var}(\bar X)=\sigma^2/n$ for an
  independent sample with finite second moment.
- Differentiating under an integral sign is valid when the integrand and its
  derivative are dominated by an integrable function on a neighbourhood of
  the point of differentiation.
- The binomial, Poisson, and normal each have a mean and variance stated
  earlier without a common derivation.
- A statistic $T(X)$ is sufficient for $\theta$ when the conditional
  distribution of the data given $T(X)$ does not depend on $\theta$.

## The exponential family

A family of densities or mass functions is a (one-parameter) **exponential
family** when it can be written

$$f(x \mid \theta) = h(x)\exp\{\eta(\theta)T(x) - A(\eta(\theta))\}$$

for some function $h(x) \ge 0$ not depending on $\theta$, some sufficient
statistic $T(x)$, and some function $A$. The quantity $\eta$ is the
**natural parameter**, and reparameterising by $\eta$ rather than $\theta$
gives the **canonical form** $f(x\mid\eta) = h(x)\exp\{\eta T(x) - A(\eta)\}$.
The function $A(\eta)$, called the **log-partition function** or cumulant
function, is fixed entirely by the requirement that the density integrate
to 1: $A(\eta) = \log \int h(x)e^{\eta T(x)}\,dx$.

Four of the undergraduate tier's families fit this template directly.

| Family | $\eta(\theta)$ | $T(x)$ | $A(\eta)$ |
|---|---|---|---|
| Bernoulli($p$) | $\log\dfrac{p}{1-p}$ | $x$ | $\log(1+e^\eta)$ |
| Poisson($\lambda$) | $\log\lambda$ | $x$ | $e^\eta$ |
| Normal($\mu$, fixed $\sigma^2$) | $\mu/\sigma^2$ | $x$ | $\sigma^2\eta^2/2$ |
| Gamma(fixed $\alpha$, rate $\lambda$) | $-\lambda$ | $x$ | $-\alpha\log(-\eta)$ |

The binomial, with $n$ fixed and known, is the Bernoulli family raised to a
power in the same way its pmf is built from $n$ Bernoulli trials, so it
shares the Bernoulli's natural parameter. The Beta($\alpha,\beta$) family is
a two-parameter exponential family with sufficient statistic
$(\log x, \log(1-x))$, one coordinate for each parameter, following the same
template with a vector-valued $\eta$ and $T$.

## Cumulants from the log-partition function

Because $\int h(x)\exp\{\eta T(x)-A(\eta)\}\,dx = 1$ for every $\eta$ in the
natural parameter space, differentiating both sides with respect to $\eta$
and swapping the derivative with the integral, which the regularity of a
full exponential family permits, gives

$$0 = \int h(x)\bigl(T(x)-A'(\eta)\bigr)\exp\{\eta T(x)-A(\eta)\}\,dx = \mathbb{E}[T(X)] - A'(\eta)$$

so $\mathbb{E}[T(X)] = A'(\eta)$. Differentiating the identity
$\mathbb{E}[T(X)] - A'(\eta) = 0$ again with respect to $\eta$, and applying
the same swap to the left-hand side, gives

$$\frac{d}{d\eta}\mathbb{E}[T(X)] = \mathbb{E}[T(X)^2] - A'(\eta)\mathbb{E}[T(X)] = \operatorname{Var}(T(X))$$

which equals $A''(\eta)$. So $A'(\eta) = \mathbb{E}[T(X)]$ and
$A''(\eta) = \operatorname{Var}(T(X))$: every moment you need is a derivative
of one function. Checking the table above confirms it. For the Poisson,
$A(\eta)=e^\eta$ gives $A'(\eta)=A''(\eta)=e^\eta=\lambda$, recovering the
mean and variance in one line each, instead of the two separate sums the
undergraduate tier needed.

## Curved versus full families

A family is **full rank** (or full, for short) when the natural parameter
$\eta$ ranges over an open subset of $\mathbb{R}^k$ with no constraint
between its coordinates, as in the two-parameter normal family with free
$\mu$ and $\sigma^2$. A family is **curved** when a lower-dimensional
parameter forces the natural parameters into a lower-dimensional curve
inside that open set.

$N(\theta,\theta^2)$ is the standard example. The unconstrained normal
family has $\eta_1 = \mu/\sigma^2$ and $\eta_2 = -1/(2\sigma^2)$, free to
range over a two-dimensional set. Fixing $\mu=\theta$ and $\sigma^2=\theta^2$
forces $\eta_1 = 1/\theta$ and $\eta_2 = -1/(2\theta^2) = -\eta_1^2/2$: as
$\theta$ ranges over the reals, $(\eta_1,\eta_2)$ traces a parabola, a
one-dimensional curve, rather than filling the plane. Curvature costs you
the clean cumulant identities above, since $A$ is now a function of $\eta$
restricted to the curve, and the Fisher information along the curve is no
longer equal to $A''(\eta)$ on its own.

## Location-scale families and their group structure

A family $\{f_0((x-\mu)/\sigma)/\sigma : \mu \in \mathbb{R}, \sigma > 0\}$
built from a fixed density $f_0$ is a **location-scale family**. The pairs
$(\mu,\sigma)$ compose under $(\mu_1,\sigma_1)\ast(\mu_2,\sigma_2) =
(\mu_1+\sigma_1\mu_2,\ \sigma_1\sigma_2)$, the affine group acting on the
sample space, with identity $(0,1)$ and inverse $(-\mu/\sigma,\ 1/\sigma)$.
This structure is what makes standardising work: if $X$ has density
$f_0((x-\mu)/\sigma)/\sigma$, then $(X-\mu)/\sigma$ has density exactly
$f_0$, for every $(\mu,\sigma)$, because that transformation is the group's
own inverse element applied to the data.

The normal and uniform families are location-scale families. So is the
Cauchy, which is a location-scale family but not an exponential family. Its
log density, $-\log(\pi\sigma) - \log\bigl(1 + ((x-\mu)/\sigma)^2\bigr)$,
never splits into a parameter part times a data part,
$\eta(\theta)^\top T(x)$, with $T$ of fixed dimension. Equivalently, its
minimal sufficient statistic is the whole set of order statistics, whose
dimension grows with $n$, so the Pitman-Koopman-Darmois theorem rules it
out. Lacking a moment generating function is not the reason: the Pareto
with fixed scale and the lognormal are exponential families with no moment
generating function. Being a location-scale family and being
an exponential family are independent properties, and a family can hold
either, both, or neither.

## Why exponential families make everything else tractable

The Pitman-Koopman-Darmois theorem is the reason exponential families
recur across the rest of the subject: among families whose support does not
depend on $\theta$, the only ones admitting a sufficient statistic whose
dimension stays fixed as the sample size $n$ grows are exponential families.
Outside this class, summarising an arbitrarily large sample without loss
generally needs a statistic that grows with $n$.

That fixed-dimension sufficient statistic is also **complete** for a
full-rank exponential family: no non-trivial function of $T(X)$ has
expectation zero for every $\theta$. Completeness is what lets the
Lehmann-Scheffé theorem turn any unbiased estimator built from $T(X)$
directly into the unique minimum-variance unbiased estimator, with no
separate search required.

**Conjugacy** is closure of the exponential form under Bayes' rule. An
exponential family likelihood based on a sample of size $n$ has the form
$\exp\{\eta \cdot T - nA(\eta)\}$, and choosing a prior of the matching form
$\exp\{\eta \cdot \tau_0 - n_0 A(\eta)\}$ multiplies to give a posterior of
the same family with updated statistics $(\tau_0+T,\ n_0+n)$. Conjugate
priors exist precisely because the exponential form reproduces itself under
multiplication.

**Generalised linear models** link a linear predictor to the natural
parameter through a link function; the choice that sets the linear
predictor equal to $\eta$ itself is the *canonical link*. For a full-rank
exponential family, the log-likelihood is then concave in the regression
coefficients, which is why logistic regression (Bernoulli's canonical link)
and Poisson regression (Poisson's canonical link) are numerically
well-behaved convex optimisation problems rather than the general
non-convex fitting problem a model could otherwise pose.

## Where the conditions bite

**Uniform($0,\theta$) is the standard counterexample to the whole apparatus
above**, because its support depends on $\theta$. The maximum likelihood
estimator is $\hat\theta = X_{(n)}$, the sample maximum, and
$P(\theta - \hat\theta > y/n) = P(\text{every } X_i < \theta - y/n) =
(1-y/(n\theta))^n \to e^{-y/\theta}$, so $n(\theta - \hat\theta)$ converges
in distribution to an exponential, not the normal limit that regular
maximum likelihood theory delivers. The estimator converges at rate $n$
rather than $\sqrt n$: a support that moves with the parameter breaks both
the exponential family form and the standard asymptotic theory built on it.

**The natural parameter space needs an interior point.** A Bernoulli
sequence of all successes or all failures pushes $\hat p$ toward the
boundary $p=0$ or $p=1$, where $\eta \to \mp\infty$; the differentiation
argument above needs $\eta$ in the open natural parameter space, and near
the boundary the Fisher information and the usual asymptotic guarantees
degrade.

**Curvature reduces the information a curved family carries about its
scalar parameter** below what the full family's Fisher information would
suggest, because only the component of the score along the curve's tangent
direction contributes; Casella and Berger work the $N(\theta,\theta^2)$
case through in full.

**Mixtures of exponential family members are, in general, not themselves
exponential families.** The two-component normal mixture from an earlier
chapter has no sufficient statistic of fixed dimension. This is the
Pitman-Koopman-Darmois theorem read in contrapositive: the mixture's support
does not depend on its parameters, and it is not an exponential family, so
no sufficient statistic of fixed dimension exists. Losing the
single-component structure loses the reduction.

## Stepping up

Every family in this tier's table has a log-partition function in closed
form, which is what let the mean and variance drop out by differentiation.
The research tier studies what happens once that assumption fails outright:
heavy-tailed and power-law data that no named family fits cleanly, mixtures
whose true number of components is unknown, distributions defined only by a
simulator you can sample but never evaluate, and energy-based models whose
normalising constant is exactly the $A(\eta)$ this tier differentiated for
free, except here it has no closed form and resists even numerical
computation at the scale the model demands.
