---
tier: undergrad
minutes: 19
sources:
  - "Wackerly §9.4–9.5"
questions:
  - q: "State the factorisation theorem and use it to show that the sample sum is sufficient for a Poisson rate."
    a: "A statistic $T(X)$ is sufficient for $\\theta$ if and only if the joint density or mass function factors as $f(x;\\theta) = g(T(x),\\theta)\\,h(x)$, where $h$ does not depend on $\\theta$. For an i.i.d. Poisson($\\lambda$) sample, the joint pmf is $\\prod_i \\lambda^{x_i}e^{-\\lambda}/x_i! = \\big[e^{-n\\lambda}\\lambda^{\\sum x_i}\\big] \\times \\big[1/\\prod_i x_i!\\big]$. The first bracket depends on the data only through $T = \\sum_i X_i$ and on the parameter through $\\lambda$, and the second bracket does not involve $\\lambda$ at all, so the factorisation holds with $g(T,\\lambda) = e^{-n\\lambda}\\lambda^T$ and $h(x) = 1/\\prod_i x_i!$."
  - q: "Why is the sample maximum sufficient for the upper endpoint of a uniform$(0,\\theta)$ population, when the sample mean is not?"
    a: "The joint density is $\\theta^{-n}$ when every $x_i$ lies in $[0,\\theta]$ and zero otherwise, which is $\\theta^{-n}\\mathbf{1}\\{\\max_i x_i \\le \\theta\\} \\times \\mathbf{1}\\{\\min_i x_i \\ge 0\\}$. That is exactly the factorisation with $T = \\max_i X_i$: the first factor depends on the data only through the maximum and carries all the dependence on $\\theta$, and the second does not involve $\\theta$. The sample mean cannot play this role, because the density's dependence on $\\theta$ lives entirely in where the indicator switches off, at the largest observation, and the mean does not tell you how close the largest observation sits to the boundary."
  - q: "Prove Rao-Blackwell's inequality $\\operatorname{Var}(\\varphi(T)) \\le \\operatorname{Var}(W)$, starting from the law of total variance."
    a: "The law of total variance gives $\\operatorname{Var}(W) = \\mathbb{E}[\\operatorname{Var}(W \\mid T)] + \\operatorname{Var}(\\mathbb{E}[W \\mid T])$. The second term is $\\operatorname{Var}(\\varphi(T))$ by definition of $\\varphi(T) = \\mathbb{E}[W \\mid T]$. The first term is an expectation of a variance, which is never negative, so $\\mathbb{E}[\\operatorname{Var}(W\\mid T)] \\ge 0$. Rearranging, $\\operatorname{Var}(W) = \\operatorname{Var}(\\varphi(T)) + \\mathbb{E}[\\operatorname{Var}(W\\mid T)] \\ge \\operatorname{Var}(\\varphi(T))$, with equality only when $\\operatorname{Var}(W\\mid T) = 0$ almost surely, meaning $W$ is already a function of $T$."
  - q: "Is a sufficient statistic unique? If not, what does 'minimal' add?"
    a: "No. The full sample $(X_1,\\ldots,X_n)$ is always sufficient for any parameter, trivially, and so is any one-to-one function of a sufficient statistic. Minimal sufficiency picks out the most reduced version: a minimal sufficient statistic is a function of every other sufficient statistic, so it throws away everything that can be thrown away and no more. Two samples share the same value of a minimal sufficient statistic exactly when they carry the same evidence about $\\theta$."
---

The school tier showed, one probability calculation at a time, that a coin's
count of heads and a count total carry every scrap of evidence their samples
contain about the underlying parameter. It never said why this keeps
happening, or how to check it for a distribution you have not multiplied out
by hand. This tier gives you the definition sufficiency is built on, a
theorem that turns the check into algebra, and a use for the idea beyond
bookkeeping: a sufficient statistic can be plugged into an unbiased estimator
from the previous two chapters to build a better one.

## What you already know

- An estimator $\hat\theta$ is unbiased for $\tau(\theta)$ when
  $\mathbb{E}[\hat\theta] = \tau(\theta)$, and its variance measures how much
  it moves from sample to sample.
- For any random variables $W$ and $T$, the law of total variance gives
  $\operatorname{Var}(W) = \mathbb{E}[\operatorname{Var}(W\mid T)] +
  \operatorname{Var}(\mathbb{E}[W\mid T])$.
- Conditional expectation satisfies the tower property:
  $\mathbb{E}[\mathbb{E}[W \mid T]] = \mathbb{E}[W]$.
- The likelihood of an i.i.d. sample multiplies one factor per observation,
  $L(\theta \mid x) = \prod_i f(x_i;\theta)$.
- A statistic is a function of the sample that does not depend on unknown
  parameters.

## Sufficiency, precisely

A statistic $T = T(X_1,\ldots,X_n)$ is **sufficient** for $\theta$ if the
conditional distribution of $(X_1,\ldots,X_n)$ given $T = t$ does not depend
on $\theta$, for every value of $t$.

That sentence is worth unpacking. Once you know $t$, you could in principle
draw a fresh, fake sample from that conditional distribution without ever
knowing $\theta$, because the distribution you would draw from does not
involve it. The fake sample would follow the same law as the real one, so it
would be exactly as useful for any inference about $\theta$. Everything an
inference could extract from the real sample beyond $t$ is noise that a
random number generator, ignorant of $\theta$, could have supplied.

## The factorisation theorem

Checking that a conditional distribution is free of $\theta$ is awkward to do
from the definition. The **factorisation theorem** turns it into algebra: $T$
is sufficient for $\theta$ if and only if the joint density or mass function
can be written

$$f(x;\theta) = g\big(T(x),\theta\big)\, h(x)$$

for some functions $g$ and $h$, where $h$ does not depend on $\theta$. All
the dependence on $\theta$ has to pass through $T(x)$.

| Model | Sufficient statistic | Why it factors |
|---|---|---|
| Bernoulli$(p)$, $n$ trials | $T = \sum_i X_i$ | $p^{\sum x_i}(1-p)^{n-\sum x_i} \times 1$ |
| Poisson$(\lambda)$ | $T = \sum_i X_i$ | $e^{-n\lambda}\lambda^{\sum x_i} \times \big(\prod_i x_i!\big)^{-1}$ |
| Normal$(\mu,\sigma_0^2)$, $\sigma_0^2$ known | $T = \sum_i X_i$ | the exponent splits into a term in $\sum x_i$ and $\mu$, times a term in $\sum x_i^2$ alone |
| Uniform$(0,\theta)$ | $T = \max_i X_i$ | $\theta^{-n}\mathbf{1}\{\max_i x_i \le \theta\} \times \mathbf{1}\{\min_i x_i \ge 0\}$ |

The uniform row rewards a second look. The density is $1/\theta$ on
$[0,\theta]$ and $0$ elsewhere, so the joint density is $\theta^{-n}$ exactly
when every observation lies in $[0,\theta]$, which happens exactly when
$\max_i x_i \le \theta$ (given all $x_i \ge 0$). The whole dependence on
$\theta$ sits in where that indicator switches off, at the largest
observation, which is why the maximum, and not the mean, is the statistic
that matters here.

## Minimal sufficiency

Sufficient statistics are never unique. The entire sample is always
sufficient for anything, since taking $h(x) = 1$ and $g(T(x),\theta) =
f(x;\theta)$ satisfies the factorisation trivially. A **minimal sufficient**
statistic is the most reduced one available: a function of every other
sufficient statistic, so no further reduction is possible without losing
evidence about $\theta$.

You can often read off minimal sufficiency from the factorisation itself:
whatever $T$ the factorisation forces $g$ to depend on, and no smaller
summary, is the minimal sufficient statistic. For the normal model with both
$\mu$ and $\sigma^2$ unknown, the exponent needs both $\sum_i x_i$ and
$\sum_i x_i^2$ before it can be separated from a $\theta$-free remainder, so
the pair $(\bar X, S^2)$, and not $\bar X$ alone, is minimal sufficient. This
is why the school tier's single-number trick works for a known-variance
normal mean but needs a pair of numbers once the variance joins the unknowns.
The postgrad tier gives the general criterion for reading minimality off a
likelihood ratio rather than guessing from the shape of the exponent.

## Rao-Blackwell: sufficiency produces a better estimator

Sufficiency is not only a description of what a sample keeps. It converts
into a procedure for improving an estimator.

**Theorem (Rao-Blackwell).** Let $W$ be any unbiased estimator of
$\tau(\theta)$, and let $T$ be sufficient for $\theta$. Define
$\varphi(T) = \mathbb{E}[W \mid T]$. Then $\varphi(T)$ is a genuine statistic
(it does not depend on $\theta$, because sufficiency makes the conditional
distribution behind this expectation $\theta$-free), it is unbiased for
$\tau(\theta)$, and

$$\operatorname{Var}(\varphi(T)) \le \operatorname{Var}(W) \quad \text{for every } \theta$$

Unbiasedness carries over by the tower property:
$\mathbb{E}[\varphi(T)] = \mathbb{E}[\mathbb{E}[W\mid T]] = \mathbb{E}[W] =
\tau(\theta)$. The variance inequality is the law of total variance read the
right way round:

$$\operatorname{Var}(W) = \underbrace{\mathbb{E}[\operatorname{Var}(W\mid T)]}_{\ge 0} + \operatorname{Var}(\varphi(T))$$

The first term cannot be negative, so $\operatorname{Var}(W)$ can only exceed
$\operatorname{Var}(\varphi(T))$ or match it. Conditioning an unbiased
estimator on a sufficient statistic never makes it worse, and it strictly
improves it whenever $W$ is not already a function of $T$.

This is the first half of **minimum-variance unbiased estimation**: given any
unbiased starting point, sufficiency hands you a mechanical way to do at
least as well. It does not yet say that the result is the best unbiased
estimator there is, only that it beats what you started with. Settling that
stronger claim needs one more ingredient, completeness, which the postgrad
tier supplies.

## Assumptions and when they fail

- **A density or mass function you can write down.** The factorisation
  theorem as stated here needs a workable $f(x;\theta)$. It still applies
  when the family is continuous, discrete, or mixed, but making that
  precise, so the theorem also covers families with no single common form,
  needs the dominated case the postgrad tier states.
- **Sufficiency is not the same as being a small or convenient statistic.**
  The whole sample is always sufficient. If you want the smallest sufficient
  statistic, ask for minimal sufficiency specifically, not sufficiency alone.
- **Rao-Blackwell needs an unbiased estimator to start from.** If no unbiased
  estimator of $\tau(\theta)$ exists, which happens for some functionals,
  there is nothing here to condition and nothing to improve.
- **Conditioning on $T$ cannot repair bias.** $\mathbb{E}[\varphi(T)] =
  \mathbb{E}[W]$ regardless of whether that quantity equals $\tau(\theta)$.
  Rao-Blackwellizing a biased estimator produces an equally biased one with
  smaller variance and so smaller mean squared error, though still centred
  on the wrong value.
- **The uniform model breaks the usual intuition about "adding up" data.**
  Because the parameter enters through the boundary of the support rather
  than the shape of the density, matching the factorisation to a familiar
  exponential-family pattern fails here, and the indicator functions have to
  be handled directly.

## A worked example

Take a Bernoulli$(p)$ sample of size $n = 5$, and consider the crude
estimator $W = X_1$, which uses only the first observation. It is unbiased,
since $\mathbb{E}[X_1] = p$, but its variance is $\operatorname{Var}(X_1) =
p(1-p)$, the same variance a single observation always has, no matter how
many more observations you collected.

Rao-Blackwellize $W$ against the sufficient statistic $T = \sum_i X_i$.
Conditional on $T = t$ heads among 5 tosses, symmetry does the work: every
position among the 5 tosses is equally likely to be one of the $t$ heads, so

$$P(X_1 = 1 \mid T = t) = \frac{t}{5} \implies \varphi(T) = \mathbb{E}[X_1 \mid T] = \frac{T}{5} = \bar X$$

Rao-Blackwellizing the crude estimator reproduces the sample mean.

Take $p = 0.4$ to see the size of the gain. $\operatorname{Var}(W) =
0.4 \times 0.6 = 0.24$. The sample mean's variance is
$\operatorname{Var}(\bar X) = p(1-p)/n = 0.24/5 = 0.048$. Conditioning on the
sufficient statistic cut the variance by a factor of 5, exactly $n$, without
touching the bias: both estimators still average to $p = 0.4$.

## Stepping up

This tier defined sufficiency through a conditional distribution that "does
not depend on $\theta$" and checked it example by example with the
factorisation theorem, without proving the theorem or saying which
sufficient statistic is smallest in general. It also showed that
Rao-Blackwellizing can only help, never that the result is the single best
unbiased estimator available. The postgraduate tier proves the factorisation
theorem in the dominated case, gives a likelihood-ratio criterion for
minimal sufficiency, and adds completeness: the extra condition that upgrades
"no worse" into "the unique best," alongside the Cramér-Rao bound that says
how good any unbiased estimator could ever be.
