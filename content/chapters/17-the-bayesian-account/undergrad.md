---
tier: undergrad
minutes: 19
sources:
  - "Wackerly §16.1–16.3"
  - "Weiss ch. 8"
questions:
  - q: "Derive the beta-binomial posterior, and say in words what the two parameters of the posterior beta distribution represent."
    a: "With prior $\\theta \\sim \\text{Beta}(a,b)$ and data $X \\mid \\theta \\sim \\text{Binomial}(n,\\theta)$, the posterior kernel is $\\theta^{x}(1-\\theta)^{n-x} \\cdot \\theta^{a-1}(1-\\theta)^{b-1} = \\theta^{a+x-1}(1-\\theta)^{b+n-x-1}$, which is the kernel of a $\\text{Beta}(a+x, b+n-x)$ density, so that is the posterior. The parameter $a$ acts like a prior count of successes and $b$ like a prior count of failures, and the posterior simply adds the observed successes $x$ to $a$ and the observed failures $n-x$ to $b$, treating prior belief as pseudo-data on the same footing as the real data."
  - q: "In the normal-normal model, what happens to the posterior mean and posterior variance as $n \\to \\infty$, and why?"
    a: "The posterior variance $\\tau_n^2 = 1/(1/\\tau_0^2 + n/\\sigma^2)$ goes to 0, because the data's precision $n/\\sigma^2$ grows without bound while the prior's precision $1/\\tau_0^2$ stays fixed. The posterior mean $\\mu_n$, a precision-weighted average of the prior mean $\\mu_0$ and the sample mean $\\bar x$, converges to $\\bar x$ regardless of $\\mu_0$, because the data's weight in that average grows to swamp the prior's fixed weight. The prior matters only while $n$ is small enough for its precision to compete."
  - q: "Which loss function does the posterior median minimise, and why does that make it a natural choice when the posterior has a heavy tail?"
    a: "The posterior median minimises the posterior expected absolute error, $\\mathbb{E}[\\,|\\theta - c|\\mid x\\,]$. Absolute error grows linearly rather than quadratically with the size of a miss, so a single extreme value in a heavy-tailed posterior barely moves the median, while it can move the mean substantially, since the mean minimises squared error and squared error penalises large deviations far more heavily. Where the posterior is skewed or heavy-tailed, the median stays closer to the bulk of the probability."
  - q: "Why is a flat prior on a variance parameter usually improper, and what condition guarantees the resulting posterior is still proper?"
    a: "A flat prior $\\pi(\\sigma^2) \\propto 1$ on $(0,\\infty)$ does not integrate to a finite number over that whole range, so it is not a probability distribution. The posterior is proper whenever the product of this improper prior and the likelihood integrates to a finite constant over the parameter space, which for the normal-normal and similar models happens once the sample size is large enough that the likelihood itself decays fast enough in the tails. Propriety of the posterior has to be checked for each model and prior combination rather than assumed."
---

The school tier worked with three candidate values for a coin's bias, because
a table is easy to check by hand. Almost no real parameter comes with a short
list of candidates. A coin's bias can be any value in $[0,1]$, a treatment
effect can be any real number, and a rate parameter can be any positive
number. This tier replaces the table with a probability density over the
whole parameter space, which turns the sum in Bayes' theorem into an
integral, and it is the same idea from the school tier carried through
without the shortcut.

## What you already know

- Bayes' theorem for events: $P(A \mid B) = P(B \mid A)P(A) / P(B)$.
- A random sample $X_1,\dots,X_n$ from a distribution indexed by $\theta$ has
  joint density, the likelihood, $L(\theta \mid x) = \prod_{i=1}^n f(x_i \mid \theta)$.
- The beta, gamma, and normal density functions, and their means and
  variances.
- $\operatorname{Var}(aX) = a^2\operatorname{Var}(X)$, and expectation is
  linear.

## Bayes' theorem for a continuous parameter

Treat $\theta$ as a random variable with a **prior density** $\pi(\theta)$.
Given data $x$ with likelihood $L(\theta \mid x)$, Bayes' theorem gives the
**posterior density**:

$$\pi(\theta \mid x) = \frac{L(\theta \mid x)\,\pi(\theta)}{m(x)}, \qquad m(x) = \int_\Theta L(\theta \mid x)\,\pi(\theta)\,d\theta$$

$m(x)$ is the **marginal likelihood**, the normalising constant that makes
$\pi(\theta \mid x)$ integrate to 1 over $\Theta$. It does not depend on
$\theta$, so it is common to write the proportionality that carries all the
information about $\theta$:

$$\pi(\theta \mid x) \propto L(\theta \mid x)\,\pi(\theta)$$

Recognising a posterior distribution almost always means recognising the
right-hand side as the kernel of a named density and reading off its
parameters, rather than computing the integral $m(x)$ directly.

## Conjugate families

A prior is **conjugate** to a likelihood when the posterior belongs to the
same family as the prior. Conjugacy turns Bayesian updating into arithmetic
on parameters instead of an integral.

**Beta-binomial.** With $\theta \sim \text{Beta}(a,b)$ and
$X \mid \theta \sim \text{Binomial}(n,\theta)$:

$$\pi(\theta \mid x) \propto \theta^x(1-\theta)^{n-x} \cdot \theta^{a-1}(1-\theta)^{b-1} = \theta^{a+x-1}(1-\theta)^{b+n-x-1}$$

which is the kernel of $\text{Beta}(a+x, b+n-x)$. The prior parameters $a$
and $b$ behave like a prior count of successes and failures, added directly to
the observed counts.

**Normal-normal, known variance.** With $\theta \sim N(\mu_0, \tau_0^2)$ and
$\bar X \mid \theta \sim N(\theta, \sigma^2/n)$ for a sample of size $n$ with
known $\sigma^2$:

$$\theta \mid \bar x \sim N(\mu_n, \tau_n^2), \qquad \mu_n = \frac{\mu_0/\tau_0^2 + n\bar x/\sigma^2}{1/\tau_0^2 + n/\sigma^2}, \qquad \frac{1}{\tau_n^2} = \frac{1}{\tau_0^2} + \frac{n}{\sigma^2}$$

The posterior mean $\mu_n$ is a **precision-weighted average** of the prior
mean and the sample mean, where precision is the reciprocal of variance. A
tight prior (small $\tau_0^2$, large prior precision) pulls $\mu_n$ toward
$\mu_0$; a large sample (large $n/\sigma^2$) pulls it toward $\bar x$.

**Gamma-Poisson.** With $\theta \sim \text{Gamma}(a,b)$ and
$X_1,\dots,X_n \mid \theta$ i.i.d. $\text{Poisson}(\theta)$, writing
$s = \sum_i x_i$:

$$\pi(\theta \mid x) \propto \theta^s e^{-n\theta} \cdot \theta^{a-1}e^{-b\theta} = \theta^{a+s-1}e^{-(b+n)\theta}$$

which is the kernel of $\text{Gamma}(a+s, b+n)$.

## Point estimates from the posterior

The posterior is a whole distribution, and reporting a single number means
choosing what that number should minimise.

The posterior mean $\mathbb{E}[\theta \mid x]$ minimises the posterior
expected squared error. For any constant $c$,

$$\mathbb{E}[(\theta - c)^2 \mid x] = \operatorname{Var}(\theta \mid x) + (\mathbb{E}[\theta \mid x] - c)^2$$

which is minimised at $c = \mathbb{E}[\theta \mid x]$, since the variance term
does not depend on $c$.

The posterior median minimises the posterior expected absolute error
$\mathbb{E}[\,|\theta - c|\mid x\,]$, and the posterior mode, the value of
$\theta$ where $\pi(\theta \mid x)$ peaks, minimises the posterior expected
0-1 loss in the limit of an arbitrarily narrow tolerance window around $c$.
For a symmetric, single-peaked posterior, such as the normal-normal case, all
three coincide. For a skewed posterior, such as most beta or gamma
posteriors, they differ, and the choice between them depends on which kind of
error you would rather make.

```demo
{ "id": "bayes-updater", "caption": "Feed binomial data to a beta prior and watch the posterior distribution sharpen and shift with each new observation." }
```

## Credible intervals against confidence intervals

A $(1-\alpha)$ **credible interval** $[L(x), U(x)]$ satisfies

$$P(L(x) \le \theta \le U(x) \mid x) = 1 - \alpha$$

This is a probability statement about $\theta$, conditional on the data you
observed, computed directly from the posterior.

A confidence interval satisfies $P_\theta(L(X) \le \theta \le U(X)) = 1-\alpha$
for every fixed $\theta$, where the probability is over the randomness in $X$
before you collect it. Once you plug in your observed $x$, that interval
either contains the true $\theta$ or it does not, and the $1-\alpha$ describes
the procedure across hypothetical repetitions, not this particular interval.
The two intervals answer different questions and, outside special cases with a
flat prior, they are numerically different too.

## How much the prior matters as $n$ grows

In the normal-normal model, the posterior mean's dependence on the prior
shrinks at a rate you can read directly from the precisions:

$$\mu_n = \underbrace{\frac{1/\tau_0^2}{1/\tau_0^2 + n/\sigma^2}}_{\text{prior weight}} \mu_0 + \underbrace{\frac{n/\sigma^2}{1/\tau_0^2 + n/\sigma^2}}_{\text{data weight}} \bar x$$

The prior weight is $O(1/n)$ once $n$ is large, so the prior's influence on
the point estimate vanishes, and $\mu_n \to \bar x$ as $n \to \infty$
regardless of $\mu_0$. The posterior variance $\tau_n^2 \to 0$ at rate $1/n$,
matching the frequentist standard error $\sigma^2/n$. For small $n$, the two
weights are comparable, and the prior earns its keep by pulling a noisy
estimate toward a value you had independent reason to trust.

## Improper priors

A prior $\pi(\theta)$ is **improper** when $\int_\Theta \pi(\theta)\,d\theta$
diverges, so it is not itself a probability density. A flat prior
$\pi(\theta) \propto 1$ on all of $\mathbb{R}$, or $\pi(\sigma) \propto 1/\sigma$
on $(0,\infty)$, are common choices meant to express "no strong prior
opinion."

An improper prior can still yield a **proper posterior**, as long as
$m(x) = \int_\Theta L(\theta \mid x)\pi(\theta)\,d\theta$ is finite. In the
normal-normal model with a flat prior, $\pi(\theta) \propto 1$, the posterior
is exactly $N(\bar x, \sigma^2/n)$, a proper distribution equal to the
sampling distribution of the maximum likelihood estimator. That equality is
specific to a flat prior on a location parameter; a flat prior elsewhere in
the model does not generally reproduce a frequentist result this cleanly.

## Assumptions and when they fail

- **Conjugacy is a convenience, not a requirement.** Most real likelihoods
  have no conjugate prior, and the posterior then has no closed form. The
  posterior mean or a credible interval must be approximated numerically,
  typically by Markov chain Monte Carlo, a topic outside this tier.
- **An improper prior needs its posterior checked.** Propriety of the
  posterior is a property of the specific prior-and-likelihood pair, not a
  general feature of "vague" priors. Some improper priors combined with some
  likelihoods give a posterior that fails to integrate to a finite value,
  which is not a valid distribution at all.
- **The observations are still assumed i.i.d. given $\theta$.** The
  factorisation $L(\theta \mid x) = \prod_i f(x_i \mid \theta)$ that makes
  conjugate updating additive relies on conditional independence across
  observations. Dependent data needs a joint likelihood built for that
  dependence.
- **The prior is a real input, and a bad one has real consequences.** With a
  small sample, a prior that badly conflicts with the data can dominate the
  posterior. Reporting how the posterior changes under a few alternative
  priors, a sensitivity check, is standard practice whenever the sample is not
  large enough to make the prior's influence negligible.
- **Credible intervals are conditional on the prior you chose.** Two analysts
  with different priors get different credible intervals from the same data,
  and neither is wrong, because each is answering the question relative to
  their own stated belief. A confidence interval's coverage guarantee, by
  contrast, does not depend on any prior at all.

## A worked example

A call centre wants to estimate $\theta$, the probability a customer rates a
call as satisfactory. Past experience across many call centres suggests
$\theta$ is usually around 0.75, with real variation between centres, which
you encode as a $\text{Beta}(15, 5)$ prior: this has mean
$15/(15+5) = 0.75$ and is fairly concentrated.

You sample $n = 40$ calls and find $x = 34$ satisfactory ratings.

```python
import numpy as np
from scipy import stats

a_prior, b_prior = 15, 5
n, x = 40, 34

a_post = a_prior + x
b_post = b_prior + (n - x)

posterior = stats.beta(a_post, b_post)
print(posterior.mean())            # posterior mean
print(posterior.ppf([0.025, 0.975]))  # 95% credible interval
```

The posterior is $\text{Beta}(15+34, 5+6) = \text{Beta}(49, 11)$, with mean
$49/60 \approx 0.817$ and a 95% credible interval of roughly $(0.72, 0.90)$.
The sample proportion alone was $34/40 = 0.85$, and the posterior mean of
0.817 sits between that and the prior mean of 0.75, pulled toward the data
because $n = 40$ observations carry more information than the prior's
effective sample size of $15+5=20$, but not all the way, because the prior
still counts for something.

## Stepping up

This tier treated $\theta$ as a random variable with a density and Bayes'
theorem as a ratio of two functions of $\theta$, without asking what a
probability density formally is on an uncountable parameter space, or what it
means to choose an estimator by minimising expected loss rather than by
matching a family. The postgraduate tier makes both precise: it defines the
Bayes estimator as the minimiser of posterior expected loss under a general
loss function, connects that minimisation to admissibility through decision
theory, and uses the same machinery to explain the Stein phenomenon, where
the ordinary sample mean turns out to be an inadmissible estimator once you
are estimating three or more means at once.
