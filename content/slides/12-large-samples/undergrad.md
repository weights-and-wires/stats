---
title: Large samples
subtitle: Two kinds of convergence, two theorems, and the tools that carry them
notes: |
  Last time we used the central limit theorem as a rule of thumb. Today we
  prove it, along with the law of large numbers, and then build the two tools
  that make it useful in practice: Slutsky's theorem and the delta method.
---

# Introduction

From rules of thumb to proofs.

Note:
We open with the claims we want to prove, list the tools you already
have, and lay out the route.

### Two claims, unproved {#two-claims video=two-claims book=s-what-you-already-know}

The school tier stated two facts:

- **Averages settle down:** $\bar X$ approaches $\mu$
- **Averages take a bell shape:** $\bar X \approx N(\mu, \sigma^2/n)$

Neither was proved. And "converges" is not yet defined for random variables.

> [!QUESTION] Why bother proving something that works?
> The proofs show exactly which assumptions carry the result. That tells you when it fails at work.

Note:
A working analyst uses both facts every week, usually without knowing
what they assume. Today we make "converges" precise in two different
senses and prove each claim. The payoff is practical: each assumption we
use in a proof is a way the result can fail on real data. Here are the
tools we start from.

### What you already know {#toolkit book=s-what-you-already-know}

- Chebyshev: $P(|Y - \nu| \ge k) \le \tau^2/k^2$
- For an i.i.d. sample: $\mathbb{E}[\bar X] = \mu$, $\operatorname{Var}(\bar X) = \sigma^2/n$
- A moment-generating function near 0 determines a distribution
- Convergence of moment-generating functions gives convergence of distributions
- Variances of independent terms add

Note:
Everything today is built from these five facts. Chebyshev's inequality
proves the law of large numbers in one line. The moment-generating
function facts prove the central limit theorem. Independence appears in
both proofs through the rule that variances add, and through products of
moment-generating functions. Here is the route.

### Roadmap {#roadmap}

The deck climbs from definitions to the tools used every day.

```mermaid
flowchart LR
  A["Two ways to converge"] --> B["Weak law"]
  A --> C["Central limit theorem"]
  C --> D["Slutsky: replace σ by S"]
  D --> E["Delta method"]
  B --> F["When it breaks"]
  E --> F
```

Note:
First we define two kinds of convergence. The weak law uses the first,
and the central limit theorem uses the second. Slutsky's theorem lets us
replace the unknown sigma with the sample standard deviation, and the
delta method carries a normal limit through a smooth function. We finish
with the three ways the story breaks.

# Two ways to converge

Values versus shapes.

Note:
A sequence of random variables can approach a limit in more than one
sense. Which sense you need depends on what you want to claim.

### Convergence in probability {#in-probability video=in-probability book=s-two-ways-to-converge}

$X_n \xrightarrow{p} c$ if for every $\varepsilon > 0$, $P(|X_n - c| > \varepsilon) \to 0$.
Here $X_n$ is the mean of $n$ exponential draws with mean 1, and $\varepsilon = 0.25$.

```mermaid
xychart-beta
  title "P(|x̄ − 1| > 0.25)"
  x-axis "n" [1, 2, 5, 10, 20, 50, 100]
  y-axis "Probability" 0 --> 1
  line [0.814, 0.729, 0.575, 0.425, 0.258, 0.075, 0.013]
```

Note:
Convergence in probability is about values. The whole distribution of X
n piles into an arbitrarily narrow band around c. For one exponential
observation, the chance of landing outside one plus or minus a quarter is
0.81. By a hundred observations it is about 0.013. This is the right
notion for "the sample mean settles down on mu". The second notion is
about shape alone.

### Convergence in distribution {#in-distribution video=in-distribution book=s-two-ways-to-converge}

$X_n \xrightarrow{d} X$ if

$$F_n(x) \to F(x) \quad \text{at every point where } F \text{ is continuous}$$

- A statement about the **shape** of $X_n$'s distribution
- Says nothing about $X_n$ and $X$ being close on any outcome
- The right notion for "takes a bell shape"

Note:
Convergence in distribution only looks at distribution functions. The
exception for jump points matters: a sequence of constants one over n
converges to zero, yet its distribution function at zero is zero for
every n while the limit's is one. Excluding discontinuity points fixes
that. The next slide shows how weak this notion really is.

### Shape without closeness {#counterexample video=in-distribution book=s-two-ways-to-converge}

Take $X \sim N(0,1)$ and $X_n = -X$ for every $n$.

- Each $X_n$ is exactly $N(0,1)$, so $X_n \xrightarrow{d} X$
- But $|X_n - X| = |2X|$ never shrinks, so no convergence in probability

```mermaid
flowchart LR
  P["In probability"] -->|always| D["In distribution"]
  D -->|"only if the limit is a constant"| P
```

Note:
This is the cleanest counterexample. Minus X has the same distribution as
X, so the distribution functions agree perfectly, yet X n is never close
to X. Convergence in probability is the stronger notion: it implies
convergence in distribution. The reverse holds only when the limit is a
constant. Keep that exception in mind; Slutsky's theorem relies on it.

# The weak law of large numbers

One line, from Chebyshev.

Note:
With convergence in probability defined, the first claim takes one line
to prove. Then we look at what the proof used.

### The proof {#weak-law video=weak-law book=s-the-weak-law-of-large-numbers}

**Claim.** If $X_1, \dots, X_n$ are i.i.d. with mean $\mu$ and finite variance $\sigma^2$, then $\bar X_n \xrightarrow{p} \mu$.

**Proof.** Chebyshev applied to $\bar X_n$, with variance $\sigma^2/n$:

$$P(|\bar X_n - \mu| \ge \varepsilon) \le \frac{\sigma^2}{n\varepsilon^2} \to 0$$

- Independence: variance of the sum is the sum of variances
- Finite variance: makes the bound finite at all

Note:
State the claim, apply Chebyshev to the sample mean, and observe that the
right side goes to zero for any fixed epsilon. That is the definition of
convergence in probability, so the proof is done. Then stress the two
ingredients. Independence gave the variance sigma squared over n.
Finite variance made the bound meaningful. How tight is this bound?

### A crude bound is enough {#crude-bound video=weak-law book=s-the-weak-law-of-large-numbers}

Same exponential example, $\sigma = 1$, $\varepsilon = 0.25$. Bound: $16/n$, capped at 1. First line: bound. Second: exact.

```mermaid
xychart-beta
  title "Chebyshev bound against the exact probability"
  x-axis "n" [1, 2, 5, 10, 20, 50, 100]
  y-axis "Probability" 0 --> 1
  line [1, 1, 1, 1, 0.8, 0.32, 0.16]
  line [0.814, 0.729, 0.575, 0.425, 0.258, 0.075, 0.013]
```

> [!QUESTION] Why use such a loose bound?
> A limit only needs the bound to reach 0, not to be tight.

Note:
At a hundred observations the bound allows 0.16 while the true chance is
about 0.013, more than ten times smaller. That is fine for a limit
theorem: all we need is that the bound goes to zero. For a sample size
calculation at work, though, Chebyshev is far too conservative. The
postgraduate tier shows the conclusion survives even without a finite
variance. Next, the bell shape.

# The central limit theorem

Statement, proof, and why the scaling is root n.

Note:
This is the centrepiece. We state it, prove it with moment-generating
functions, and then explain why root n is the only scaling that works.

## Statement

### The theorem {#clt video=clt book=s-the-central-limit-theorem}

If $X_1, \dots, X_n$ are i.i.d. with mean $\mu$ and $0 < \sigma^2 < \infty$:

$$\frac{\sqrt{n}(\bar X_n - \mu)}{\sigma} \xrightarrow{d} N(0,1)$$

```mermaid
xychart-beta
  title "Standardised mean, exponential: n = 2, n = 30, and φ"
  x-axis "z" [-3, -2.5, -2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3]
  y-axis "Density" 0 --> 0.55
  line [0, 0, 0, 0, 0.461, 0.502, 0.383, 0.255, 0.159, 0.095, 0.055, 0.031, 0.017]
  line [0.001, 0.007, 0.043, 0.137, 0.275, 0.383, 0.398, 0.324, 0.215, 0.120, 0.058, 0.024, 0.009]
  line [0.004, 0.018, 0.054, 0.130, 0.242, 0.352, 0.399, 0.352, 0.242, 0.130, 0.054, 0.018, 0.004]
```

Note:
The three lines are the exact density of the standardised mean for two
exponential observations, for thirty, and the standard normal density.
At two the shape is strongly skewed and cut off on the left. At thirty
it is close to phi, though the peak still leans left. The claim is about
the shape of the standardised mean, not about any one sample. Now the
proof.

## Proof

### Step 1: expand the moment-generating function {#clt-proof-1 video=clt-proof book=s-the-central-limit-theorem}

Assume $M_Y$ exists near 0, where $Y = (X - \mu)/\sigma$.

- $M_Y(0) = 1$, $M_Y'(0) = \mathbb{E}[Y] = 0$, $M_Y''(0) = \mathbb{E}[Y^2] = 1$

$$M_Y(s) = 1 + \frac{s^2}{2} + o(s^2)$$

- Write $Z_n = \sqrt n(\bar X_n - \mu)/\sigma = n^{-1/2}\sum_{i=1}^n Y_i$

Note:
Standardise each observation so it has mean zero and variance one. Then
the first three derivatives of its moment-generating function at zero
are one, zero, and one, which gives the Taylor expansion on the slide.
The standardised mean is the sum of the Ys divided by root n. The next
step uses independence.

### Step 2: take the limit {#clt-proof-2 video=clt-proof book=s-the-central-limit-theorem}

Independence turns the sum into a product:

$$M_{Z_n}(t) = \left[M_Y\!\left(\frac{t}{\sqrt n}\right)\right]^n = \left[1 + \frac{t^2}{2n} + o\!\left(\frac{1}{n}\right)\right]^n \to e^{t^2/2}$$

- Uses $(1 + a/n + o(1/n))^n \to e^a$
- $e^{t^2/2}$ is the moment-generating function of $N(0,1)$
- So $Z_n \xrightarrow{d} N(0,1)$ $\blacksquare$

Note:
The moment-generating function of a sum of independent variables is the
product of theirs, evaluated at t over root n. Substitute the expansion,
and the familiar compound-interest limit gives e to the t squared over
two. That is the standard normal's moment-generating function, and
convergence of moment-generating functions gives convergence in
distribution. Notice how the root n made the middle term exactly t
squared over 2n. Was that luck?

### Why root n? {#root-n video=root-n book=s-the-central-limit-theorem}

Scale the sum by $n^{-a}$ instead. The log moment-generating function behaves like

$$\frac{t^2}{2}\, n^{1 - 2a}$$

| Scaling | Limit |
|---|---|
| $a < 1/2$ | Blows up: no limit |
| $a = 1/2$ | $t^2/2$: the normal |
| $a > 1/2$ | 0: a point mass |

> [!QUESTION] Why not divide by $n$, as for an average?
> Dividing by $n$ is $a = 1$: the limit is a point mass. That is the law of large numbers, not a shape.

Note:
This is the slide that explains the root n in every standard error.
Scale too little and the spread grows without bound. Scale too much and
everything collapses onto the mean, which is the weak law again. Only a
half keeps the middle term alive and leaves a genuine distribution. Next,
the problem that the theorem needs sigma.

## Replacing sigma

### Slutsky's theorem {#slutsky video=slutsky book=s-slutsky-s-theorem-and-replacing-sigma-by-s}

If $X_n \xrightarrow{d} X$ and $Y_n \xrightarrow{p} c$ for a **constant** $c$:

$$X_n Y_n \xrightarrow{d} cX \qquad \text{and} \qquad X_n + Y_n \xrightarrow{d} X + c$$

- The constant limit is essential
- With a random limit for $Y_n$, nothing ties it to $X_n$ on the same outcome

Note:
Slutsky's theorem combines a sequence converging in distribution with one
converging in probability to a constant. The constant matters. If Y n
converged in distribution to something random, we would know nothing
about how it moves together with X n, and the product could converge to
anything. Here is the application that matters most.

### Plugging in $S$ for $\sigma$ {#slutsky-applied video=slutsky book=s-slutsky-s-theorem-and-replacing-sigma-by-s}

Split the studentised mean into two factors:

$$\frac{\sqrt n(\bar X_n - \mu)}{S_n} = \underbrace{\frac{\sqrt n(\bar X_n - \mu)}{\sigma}}_{\xrightarrow{d}\, N(0,1)} \cdot \underbrace{\frac{\sigma}{S_n}}_{\xrightarrow{p}\, 1} \xrightarrow{d} N(0,1)$$

> [!QUESTION] Does this make the t-table unnecessary?
> In the limit, yes: plugging in $S$ costs nothing. At a fixed $n$ the statistic does change, and Slutsky says nothing about how much.

Note:
The first factor converges to a standard normal by the central limit
theorem. The second converges in probability to one because S n
converges to sigma. Slutsky gives the product the same normal limit. This
is the licence for every large-sample interval and test that plugs in S.
Next, functions of the mean.

# The delta method

Carrying a normal limit through a smooth function.

Note:
Often the quantity you report is not the mean but a function of it: a
rate, a ratio, a transformed proportion. The delta method gives its
standard error.

### The statement {#delta-method video=delta-method book=s-the-delta-method}

If $\sqrt n(\hat\theta_n - \theta) \xrightarrow{d} N(0, \sigma^2)$ and $g$ is differentiable at $\theta$ with $g'(\theta) \ne 0$:

$$\sqrt n\bigl(g(\hat\theta_n) - g(\theta)\bigr) \xrightarrow{d} N\bigl(0, g'(\theta)^2\sigma^2\bigr)$$

- Near $\theta$, $g$ is almost its tangent line
- A line maps a normal spread to a normal spread, stretched by the slope

Note:
For large n the estimate sits close to theta, where any smooth function
looks like its tangent line. A straight line turns a normal distribution
into another normal distribution, with the spread multiplied by the
absolute slope. So the variance picks up the derivative squared. The next
slide makes that argument exact.

### Why it works, exactly {#delta-proof book=d-the-delta-method-proved-and-extended}

Define the slope of the chord, with $h(\theta) = g'(\theta)$:

$$h(x) = \frac{g(x) - g(\theta)}{x - \theta}, \qquad \sqrt n\bigl(g(\hat\theta_n) - g(\theta)\bigr) = h(\hat\theta_n)\cdot\sqrt n(\hat\theta_n - \theta)$$

- Differentiability means $h$ is continuous at $\theta$
- $\hat\theta_n \xrightarrow{p} \theta$, so $h(\hat\theta_n) \xrightarrow{p} g'(\theta)$
- Slutsky finishes it; no Taylor remainder needed

Note:
This version needs no approximation at all. The identity on the slide is
exact. The chord slope h is continuous at theta because g is
differentiable there, so h of the estimate converges in probability to
the derivative. Slutsky's theorem then multiplies the two limits. If the
derivative is zero, the limit is a point mass, which is correct but
useless. Let's use it on a real problem.

### Worked example: a service rate {#worked-setup video=worked-example book=s-a-worked-example}

A call centre logs $n = 100$ calls: $\bar x = 4$ minutes, $s = 2$ minutes.
Management wants the rate $\theta = 1/\mu$, calls per minute.

- Estimate: $\hat\theta = 1/\bar x = 0.25$
- $g(\mu) = 1/\mu$, so $g'(\mu) = -1/\mu^2$

$$g'(4) = -\frac{1}{16} = -0.0625$$

Note:
Management wants calls handled per minute, but the data are handling
times. The natural estimate is one over the mean, 0.25 calls per minute.
The function is one over mu, whose derivative is minus one over mu
squared. Evaluate it at the sample mean of four to get minus 0.0625. The
next slide turns that into a standard error.

### Worked example: the standard error {#worked-se video=worked-example book=s-a-worked-example}

Substitute $s^2$ for $\sigma^2$:

$$\operatorname{Var}(\hat\theta) \approx (-0.0625)^2 \times \frac{2^2}{100} = 0.00015625$$

$$\operatorname{SE}(\hat\theta) = \sqrt{0.00015625} = 0.0125 \text{ calls per minute}$$

> [!KEY]
> Nobody sampled the rate. Its uncertainty came from the mean's, through the derivative.

Note:
Multiply the variance of the mean, estimated as s squared over n, by the
derivative squared. The variance is 0.00015625, and its square root is
0.0125. So the rate is 0.25, give or take 0.0125 calls per minute.
Slutsky justified plugging in s. The same recipe can also be run
backwards, to choose a transformation.

### Variance-stabilising transformations {#stabilise book=d-variance-stabilising-transformations-three-more}

If $\sqrt n(\hat\theta_n - \theta) \xrightarrow{d} N(0, v(\theta))$, choose $g' = 1/\sqrt{v}$; then $g(\hat\theta_n)$ has asymptotic variance $1/n$.

| Data | $v(\theta)$ | $g(\theta)$ |
|---|---|---|
| Proportion | $p(1-p)$ | $2\arcsin\sqrt p$ |
| Poisson mean | $\lambda$ | $2\sqrt\lambda$ |
| Exponential mean | $\theta^2$ | $\log\theta$ |

> [!QUESTION] Why would I want that?
> An interval's width then no longer depends on the unknown parameter.

Note:
The delta method says the transformed estimate has asymptotic variance g
prime squared times v over n. Choose g so that product is one. For
counts this gives the square root. A quality inspector who sees 3.2
defects per sheet on 50 sheets gets an interval from 2.723 to 3.715 this
way, matching the exact lower limit to three decimals. The same idea
explains why reliability engineers report lifetimes on a log scale.

### The variance of $S^2$ does not recover {#s2-variance book=d-the-delta-method-proved-and-extended}

With $\kappa = \mu_4/\sigma^4 - 3$, the excess kurtosis:

$$\sqrt n\,(S^2 - \sigma^2) \xrightarrow{d} N\bigl(0,\ \sigma^4(\kappa + 2)\bigr)$$

- Normal theory assumes variance $2\sigma^4$: the case $\kappa = 0$
- For $\kappa \ne 0$ the chi-square test for a variance is wrong at **every** $n$

> [!WARNING]
> The mean recovers from non-normality as $n$ grows. The variance does not.

Note:
Apply the central limit theorem to the squared observations, and Slutsky
to discard the correction for the sample mean. The limiting variance
depends on the fourth moment. Normal theory bakes in kurtosis zero, so for
heavy-tailed data the chi-square interval for a variance is wrong however
much data you collect. That is a good bridge to the ways things break.

# When it breaks

Every assumption in the proofs is a way to fail.

Note:
Each proof used finite variance, independence, or a limit with no rate.
Here is what happens when each one fails.

### No finite variance: Cauchy {#cauchy video=cauchy book=s-assumptions-and-when-they-fail}

Standard Cauchy: characteristic function $\mathbb{E}[e^{itX}] = e^{-|t|}$. For the mean of $n$:

$$\left[e^{-|t|/n}\right]^n = e^{-|t|}$$

- $\bar X$ is standard Cauchy for **every** $n$
- Averaging a million values is no better than one
- The law of large numbers needs $\mathbb{E}|X| < \infty$; Cauchy fails it

Note:
The characteristic function of the mean is the single-observation one
evaluated at t over n, raised to the n. For the Cauchy those cancel
exactly. Simulate twenty thousand means of a hundred Cauchy draws and
their quartiles sit at about minus one and plus one, the same as a single
draw. Next, dependence.

### Dependence inflates the variance {#dependence book=d-three-ways-the-large-sample-story-breaks}

An AR(1) series with $\operatorname{Cov}(X_t, X_{t+k}) = \sigma^2\rho^k$:

$$\operatorname{Var}\!\left(\sum_{t=1}^n X_t\right) \approx n\sigma^2\,\frac{1+\rho}{1-\rho}$$

- $\rho = 0.5$: the true variance of $\bar X$ is about $3\sigma^2/n$ (2.96 at $n = 100$)
- A nominal 95% interval using $\sigma/\sqrt n$ covers only $2\Phi(1.96/\sqrt3) - 1 \approx 0.742$

> [!QUESTION] Where does this bite at work?
> Daily metrics, repeated measures on the same customers, sensor readings: any data where neighbours move together.

Note:
The variance of a sum is the sum of all the covariances, not only the
variances. With correlation 0.5 between neighbours, the true variance is
about three times what the independent formula says. A central limit
theorem still holds, but with that inflated variance. An analyst who
ignores it reports 95 percent intervals that cover about 74 percent of
the time. Next, the speed of convergence.

### How fast? Skewness shrinks like $1/\sqrt n$ {#how-fast book=d-how-fast-the-normal-approximation-arrives}

Skewness of $\bar X$ is $\gamma/\sqrt n$. Need $n \ge (\gamma/s_0)^2$ for target $s_0$.

| Population | $\gamma$ | Skewness at $n = 30$ | $n$ for $s_0 = 0.2$ |
|---|---|---|---|
| Exponential | 2 | 0.37 | 100 |
| Lognormal, $\sigma_{\log} = 1$ | 6.18 | 1.13 | about 957 |

- Lognormal t-interval coverage: 0.885 at $n = 30$, 0.92 at 100, 0.94 at 1000

Note:
The theorem says nothing about any particular n. Third central moments
add, which gives the skewness of the mean as gamma over root n. An
exponential needs about a hundred observations to get skewness down to
0.2; a lognormal needs nearly a thousand. A simulation of nominal 95
percent t-intervals for a lognormal mean confirms it, and almost every
miss lies wholly below the true mean. Two more assumptions remain.

### The remaining assumptions {#assumptions video=assumptions book=s-assumptions-and-when-they-fail}

- **Moment-generating function:** the proof needed it; the theorem does not
- **Nonzero derivative:** if $g'(\theta) = 0$, the delta-method limit is degenerate
- **Rare events:** with $np = \lambda$ fixed, the binomial goes to Poisson, not normal

> [!QUESTION] How rare is too rare for the normal approximation?
> At $n = 1000$, $p = 0.002$: exact $P(X \ge 5) = 0.0525$, Poisson 0.0527, normal only 0.038.

Note:
Some distributions with finite variance have no moment-generating
function, and the theorem still holds through characteristic functions:
our proof was a special case. A zero derivative needs a second-order
expansion, handled at the postgraduate tier. And when the expected count
stays small, the binomial looks like a Poisson, skewed, and no continuity
correction repairs that. Let's summarise.

# Summary

What to keep, and where it is used next.

Note:
Four slides: the key ideas, the formulas, a decision guide, and the
chapter that picks up from here.

### Key ideas {#key-ideas video=where-next book=s-stepping-up}

- In probability is about **values**; in distribution only about **shape**
- Chebyshev proves the weak law in one line, given finite variance
- Moment-generating functions prove the central limit theorem
- $\sqrt n$ is the only scaling with a non-trivial limit
- Slutsky lets you plug in $S$; the delta method handles smooth functions
- Every assumption is a failure mode: variance, independence, speed

Note:
The structure of the chapter fits on one slide. Two notions of
convergence, one for each claim. One proof for each claim. Two tools that
make the central limit theorem usable with estimated quantities. And a
list of assumptions, each of which corresponds to a way the method breaks
on real data. Here are the formulas.

### Formulas to remember {#formulas book=s-the-delta-method}

The following table collects the chapter's results.

| Result | Statement |
|---|---|
| Weak law | $P(\lvert\bar X_n - \mu\rvert \ge \varepsilon) \le \sigma^2/(n\varepsilon^2)$ |
| Central limit theorem | $\sqrt n(\bar X_n - \mu)/\sigma \xrightarrow{d} N(0,1)$ |
| Slutsky | $\sqrt n(\bar X_n - \mu)/S_n \xrightarrow{d} N(0,1)$ |
| Delta method | $\sqrt n(g(\hat\theta_n) - g(\theta)) \xrightarrow{d} N(0, g'(\theta)^2\sigma^2)$ |
| AR(1) inflation | $\operatorname{Var}(\bar X) \approx (\sigma^2/n)(1+\rho)/(1-\rho)$ |

Note:
These five lines cover most large-sample calculations you will meet. The
delta method line is the one people forget exists, and it saves a lot of
simulation. The AR(1) line is the one people forget to apply. Next, how
to decide which tool a problem needs.

### Which tool when {#which-tool}

The following guide picks a large-sample tool for a statistic.

```mermaid
flowchart TD
  A["Finite variance?"] -->|No| X["No σ/√n normal limit: stable laws"]
  A -->|Yes| B["Independent observations?"]
  B -->|No| Y["Inflate the variance for dependence"]
  B -->|Yes| C["Is the statistic x̄ itself?"]
  C -->|Yes| D["CLT, with S by Slutsky"]
  C -->|No| E["Delta method, g′ ≠ 0"]
```

Note:
Start with the tail: without a finite variance, the usual normal limit with standard error sigma over root n is gone.
Then check independence, and inflate the variance if neighbours are
correlated. If the statistic is the mean, the central limit theorem with
Slutsky's plug-in does the job. If it is a smooth function of the mean,
use the delta method, checking that the derivative is not zero. Finally,
where this leads.

### What's next {#whats-next book=s-stepping-up}

- Next chapter, **What makes an estimator good**: which statistic should you use as a guess at all?
- Consistency is convergence in probability
- Asymptotic normality of estimators is this chapter's toolkit
- Postgraduate tier: strong law, Lindeberg-Feller, Berry-Esseen rate

> [!KEY]
> Knowing how a statistic behaves lets you choose between statistics.

Note:
We know how a statistic behaves for large samples. The next chapter
uses that to compare estimators: consistency is a law of large numbers,
and the standard errors come from the central limit theorem and the delta
method. The postgraduate tier removes the conveniences in today's proofs
and puts a rate on the approximation. Take questions.
