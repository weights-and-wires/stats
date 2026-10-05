---
title: Likelihood
subtitle: The score identity, consistency, asymptotic normality, and where they fail
notes: |
  This session proves what the undergraduate tier asserted. Every result
  starts from one identity, that a density integrates to one for every value
  of the parameter, and every failure we study breaks one specific step of the
  proofs. Expect to leave knowing when the standard errors your software prints
  can be trusted.
---

# Introduction

The theorems behind the standard errors software prints.

Note:
We open with why the theory matters in practice, recall what was asserted, and
lay out four results to prove.

### Can you trust the printed standard error? {#hook}

- A Poisson regression on overdispersed counts reports intervals that are too narrow
- A mixed model tests "variance component = 0" against the wrong reference distribution
- A panel model with one intercept per unit returns a variance estimate half the truth

> [!KEY] Each failure breaks one named step of the classical proofs. Knowing the proofs tells you which step, and what replaces it.

Note:
These are three real failure modes from applied work, and all three appear at
the end of this session with numbers attached. The point of proving the
classical theorems is not ceremony. Each condition in them licenses one step,
and when a model violates the condition, that step and only that step needs
repair. Keep these three in mind.

### Where the undergraduate argument stopped {#already-know book=s-what-you-already-know video=where-it-stops}

- $L(\theta \mid x) = \prod_i f(x_i;\theta)$; the score is $\ell'(\theta)$; $\hat\theta$ solves $\ell'(\theta) = 0$
- $I(\theta) = -\mathbb{E}[\partial_\theta^2 \ln f(X;\theta)]$
- $\sqrt n(\hat\theta - \theta) \xrightarrow{d} N(0, 1/I(\theta))$ was **asserted**, conditions unstated
- Tools you bring: the central limit theorem, the law of large numbers, Slutsky's theorem

Note:
The undergraduate tier gave the asymptotic normal law and named the uniform as a
counterexample, but proved nothing. We have exactly the tools needed: the
central limit theorem for the score, the law of large numbers for the
curvature, and Slutsky to combine them. Here is the route.

### Roadmap {#roadmap}

```mermaid
flowchart LR
  A["∫ f(x; θ) dx = 1"] --> B["Score identity"]
  B --> C["Asymptotic normality"]
  A2["KL divergence ≥ 0"] --> D["Consistency"]
  D --> C
  C --> E["Where the conditions bite"]
```

Note:
Two roots feed everything. Differentiating the normalisation identity gives
the score identity. The non-negativity of the Kullback-Leibler divergence gives
consistency. Asymptotic normality uses both: it needs a consistent estimator to
expand around, and the score identity to identify the variance. Then we break
each condition in turn.

# The score identity

Differentiate one identity, twice.

Note:
This section proves that the score has mean zero and variance equal to the
Fisher information, the fact every later proof leans on.

## The proof

### The theorem {#score-theorem book=s-the-score-identity video=score-identity}

**Theorem.** If the support of $f(x;\theta)$ does not depend on $\theta$ and differentiation under the integral is justified, then for one observation

$$\mathbb{E}_\theta[\ell'(\theta;X)] = 0, \qquad \operatorname{Var}_\theta(\ell'(\theta;X)) = I(\theta) = -\mathbb{E}_\theta[\ell''(\theta;X)]$$

Dominated convergence with an integrable envelope is the standard sufficient condition.

Note:
State it carefully. Two hypotheses: a support that does not move with theta,
and permission to swap derivative and integral. The conclusion has two parts:
the score is centred, and its variance equals minus the expected curvature.
That second equality is the information equality, and it is what collapses the
general sandwich variance to one over I later on.

### Step one: the score has mean zero {#score-mean book=s-the-score-identity video=score-proof}

Differentiate $\int f(x;\theta)\,dx = 1$ and move the derivative inside:

$$0 = \int \frac{\partial f}{\partial\theta}\,dx = \int \frac{\partial \ln f}{\partial\theta}\, f\,dx = \mathbb{E}_\theta[\ell'(\theta;X)]$$

The middle step uses $\partial f/\partial\theta = f\,\partial \ln f/\partial\theta$.

Note:
The entire proof is one move. The identity holds for every theta, so its
derivative is zero. Swap derivative and integral, which is where the
hypotheses are spent. Rewrite the derivative of f as f times the derivative of
log f, and the integral becomes an expectation of the score. So the score is
centred at the truth.

### Step two: the information equality {#info-equality book=s-the-score-identity video=score-proof}

Differentiate $\int \ell'\, f\,dx = 0$ again, with the product rule:

$$\mathbb{E}_\theta[\ell''] + \mathbb{E}_\theta[(\ell')^2] = 0 \implies -\mathbb{E}_\theta[\ell''] = \mathbb{E}_\theta[(\ell')^2] = \operatorname{Var}_\theta(\ell')$$

> [!QUESTION] What breaks if the support moves with $\theta$?
> The interchange. Uniform on $[0,\theta]$: the sample score is $-n/\theta$, with mean $-n/\theta$, not 0.

Note:
Differentiate the step-one identity once more. The product rule gives one term
with the second derivative and one with the squared score, and they sum to
zero. Since the score has mean zero, its expected square is its variance. For
the uniform the score is minus n over theta for every sample, so it is
nowhere near centred: the boundary term from the moving support is exactly
what the interchange ignored.

## A numerical check

### The score, simulated {#score-sim book=s-the-score-identity video=score-simulated}

- Exponential, $\lambda = 2$: one observation's score is $1/\lambda - x$, $I(\lambda) = 1/\lambda^2$
- Samples of $n = 20$, total score at the truth, 5000 replications
- Mean of the scores: about 0; variance about 4.95, against $nI = 5$

> [!QUESTION] Why does the total score matter more than one term?
> It is a sum of i.i.d. mean-zero terms with variance $I$, so the central limit theorem applies to it. That is where normality enters.

Note:
A quick numerical check makes the identity concrete. With rate two, the
information per observation is one quarter, so twenty observations carry five.
The simulated scores centre on zero with variance about 4.95. Stress the
structural point: the total score is an i.i.d. sum, which is the hook the
normality proof hangs on. First, though, we need the estimator to converge at
all.

# Consistency

Why the maximiser lands on the truth.

Note:
This section shows the estimator converges in probability to the true value,
using a divergence rather than any derivative.

## The population objective

### The theorem and the first step {#consistency book=s-consistency-by-a-kullback-leibler-argument video=consistency}

**Theorem.** Under identifiability and enough regularity for a uniform law of large numbers, $\hat\theta_n \xrightarrow{p} \theta_0$.

By the law of large numbers, for each fixed $\theta$:

$$\frac1n \ell_n(\theta) \xrightarrow{p} \mathbb{E}_{\theta_0}[\ln f(X;\theta)]$$

Note:
The average log-likelihood is an average of i.i.d. terms for each fixed theta,
so it converges to its expectation under the truth. That limit is a
deterministic function of theta, the population objective. If we can show the
population objective peaks uniquely at the truth, and the convergence is good
enough, the sample maximiser must follow. The next slide shows the objective.

### The limit peaks at the truth {#kl-curve book=s-consistency-by-a-kullback-leibler-argument video=kl-gap}

```mermaid
xychart-beta
  title "Population objective minus its peak, Poisson truth θ₀ = 3"
  x-axis "θ" [1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6]
  y-axis "− KL" -1.4 --> 0
  line [-1.296, -0.579, -0.216, -0.047, 0, -0.038, -0.137, -0.284, -0.468, -0.682, -0.921]
```

The gap at $\theta = 2$ is about 0.216; at $\theta = 4$, about 0.137.

Note:
For a Poisson truth with mean three, the population objective at theta, minus
its value at the truth, is minus a Kullback-Leibler divergence. The curve is
zero at three and negative everywhere else. Read off the two gaps: 0.216 at
two and 0.137 at four. The next slide shows why the curve can never rise above
zero.

### Why: a Kullback-Leibler gap {#kl-gap book=s-consistency-by-a-kullback-leibler-argument video=kl-gap}

$$\mathbb{E}_{\theta_0}[\ln f(X;\theta_0)] - \mathbb{E}_{\theta_0}[\ln f(X;\theta)] = \operatorname{KL}(f_{\theta_0} \,\|\, f_\theta) \ge 0$$

- Equality only when $f_\theta = f_{\theta_0}$
- Identifiability turns that into $\theta = \theta_0$

> [!QUESTION] Why does identifiability matter here specifically?
> Without it, every $\theta$ with $f_\theta = f_{\theta_0}$ maximises the limit, and the estimator has no single point to converge to.

Note:
The difference of the two expected log densities is by definition the
Kullback-Leibler divergence, which Jensen's inequality makes non-negative. It
is zero only when the densities agree. Identifiability is the bridge from
equal densities to equal parameters, so the maximiser of the limit is unique.
One gap remains: convergence of the objective must transfer to its maximiser.

## From pointwise to uniform

### From objective to maximiser {#wald book=d-wald-s-consistency-theorem-proved-in-full}

- Pointwise convergence of $n^{-1}\ell_n$ is not enough; the transfer needs uniformity
- Wald (1949): compact $\Theta$, upper semicontinuity, a local envelope, identifiability
- No derivatives, so it covers the uniform on $[0,\theta]$ too

> [!WARNING] Drop the envelope and consistency can fail: Ferguson (1982) gives a compact, identifiable model whose estimate converges to 1 whatever the truth.

Note:
Pointwise convergence lets the sample maximiser drift off to places where the
convergence is slow. Wald's proof covers the region away from the truth with
finitely many small balls, using compactness, and shows the log-likelihood is
uniformly below its value at the truth there. It needs no derivatives at all.
Ferguson's counterexample shows the envelope condition is doing real work.
With consistency in hand, we can expand.

# Asymptotic normality

A Taylor expansion with the central limit theorem on top.

Note:
This section proves the normal limit and shows what each condition buys.

## The proof in three steps

### The theorem {#normality-theorem book=s-asymptotic-normality-by-a-taylor-expansion video=normality}

**Theorem.** Suppose $\theta_0$ is interior to $\Theta$, $\ell$ is three times differentiable with a third derivative dominated by an integrable function near $\theta_0$, and $0 < I(\theta_0) < \infty$. Then

$$\sqrt n(\hat\theta_n - \theta_0) \xrightarrow{d} N\!\left(0, \frac{1}{I(\theta_0)}\right)$$

Note:
Three conditions, one conclusion. An interior truth, a controlled third
derivative, and finite positive information. The support condition from the
score identity is also in force, since we will use that identity. Keep the
three conditions in view, because the proof spends each one at a specific line.

### Expand the score equation {#taylor book=s-asymptotic-normality-by-a-taylor-expansion video=taylor}

$$0 = \ell_n'(\hat\theta_n) = \ell_n'(\theta_0) + (\hat\theta_n - \theta_0)\ell_n''(\theta_0) + o_p(\hat\theta_n - \theta_0)$$

Rearrange and multiply by $\sqrt n$:

$$\sqrt n(\hat\theta_n - \theta_0) = \frac{n^{-1/2}\ell_n'(\theta_0)}{-n^{-1}\ell_n''(\theta_0)} + o_p(1)$$

Note:
Expand the score around the truth. The estimator makes the left side zero by
definition. Consistency is what lets us expand at all, since the estimator
must be near the truth for a local expansion to mean anything. Rearranging
puts a scaled score on top and an average curvature below. Now handle each
piece.

### Numerator, denominator, Slutsky {#slutsky book=s-asymptotic-normality-by-a-taylor-expansion video=taylor}

- **Numerator:** $n^{-1/2}$ times a sum of i.i.d. mean-zero scores with variance $I(\theta_0)$, so $\xrightarrow{d} N(0, I(\theta_0))$ by the CLT
- **Denominator:** an average of $-\ell''$, so $\xrightarrow{p} I(\theta_0)$ by the LLN and the information equality
- **Slutsky:** the ratio converges to $N(0, I/I^2) = N(0, 1/I)$

> [!TIP] The remainder is controlled by the dominated third derivative: bounded in probability, times a factor that goes to 0.

Note:
The numerator is exactly the total score from the simulation earlier, scaled,
so the central limit theorem gives a normal with variance I. The denominator
is an average, so the law of large numbers sends it to minus the expected
second derivative, which the information equality says is I. Slutsky divides
them. Cramér's version makes the remainder explicit with a Lagrange term.

## Conditions and finite samples

### Each condition earns its place {#conditions book=d-asymptotic-normality-with-the-remainder-controlled video=normality}

| Condition | Step it licenses | Without it |
|---|---|---|
| Interior $\theta_0$ | Expansion in both directions | Boundary limits, not normal |
| Fixed support | Score identity | Score not centred |
| Dominated $\ell'''$ | Discarding the remainder | Remainder may not vanish |
| $0 < I(\theta_0) < \infty$ | Non-degenerate scale | $N(\theta^2, 1)$ at 0: rate $n^{1/4}$ |

Note:
This table is the point of the section. Each condition maps to one line of the
proof. The last row is worth a sentence: in the model normal with mean theta
squared, information is zero at theta equals zero, and the estimator converges
at rate n to the one quarter with a non-normal limit. The conditions are
sufficient, not necessary; the Laplace location model violates them and still
has a normal limit.

### How fast does the limit arrive? {#rate book=s-asymptotic-normality-by-a-taylor-expansion video=normality-simulated}

```mermaid
xychart-beta
  title "Exact SD of √n(λ̂ − λ), exponential, λ = 1"
  x-axis "n" [5, 10, 20, 50, 100, 200]
  y-axis "SD, limit 1" 0.8 --> 1.7
  bar [1.614, 1.242, 1.11, 1.041, 1.02, 1.01]
```

> [!QUESTION] So how large must $n$ be?
> The theorem does not say. Here, at $n = 10$ the true SD is 24% above the limit, with right skew.

Note:
The theorem is silent about finite n. For the exponential rate, the scaled
estimator has an exact standard deviation we can compute from the gamma
distribution of the total. At ten observations it is 1.24, a quarter above the
limit of one, and the distribution leans right. By two hundred the gap is one
percent. How fast the limit arrives depends on the model, so check by
simulation when the sample is small.

# Where the conditions bite

A boundary, an unidentifiable direction, a growing parameter count, and the wrong model.

Note:
Each case here breaks one row of the conditions table, and each has a number
attached.

## Boundaries

### A parameter on the support boundary {#boundary book=s-where-the-conditions-bite video=boundary}

For $\text{Uniform}(0,\theta)$, $\hat\theta = X_{(n)}$ sits at the edge of the support:

$$n(\theta - X_{(n)}) \xrightarrow{d} \text{Exponential}(\text{mean } \theta)$$

- Rate $n$, not $\sqrt n$; the limit is one-sided, not normal
- $\theta = 3$, $n = 50$: simulated $P(n(\theta - X_{(n)}) > 3) \approx 0.365$, limit $e^{-1} \approx 0.368$

Note:
The uniform violates fixed support, so the Taylor expansion has no room to
run. The exact tail is one minus t over n theta, to the power n, which tends to
e to the minus t over theta. Fifty observations already match the limit well.
The failure changes both the rate and the shape, not merely the constant. A
subtler boundary appears in everyday testing.

### A constrained parameter at zero {#chi-bar book=d-a-parameter-on-the-boundary-half-normal-limits-and-a-chi-square-mixture}

$X_i \sim N(\mu, 1)$, $\Theta = [0,\infty)$, truth $\mu_0 = 0$: $\hat\mu = \max(\bar X, 0)$.

- $\sqrt n\,\hat\mu \xrightarrow{d} \max(Z, 0)$: an atom of $\tfrac12$ at 0
- The likelihood ratio statistic tends to $\tfrac12\chi^2_0 + \tfrac12\chi^2_1$
- 5% critical value 2.706, not 3.841. At $n = 25$, the naive test rejects 2.4%

> [!QUESTION] Where does this bite in practice?
> Testing a variance component in a mixed model. The default $\chi^2_1$ reference is conservative and gives away power.

Note:
Here the parameter space has an edge and the truth sits on it. Half the time
the unconstrained mean is negative and the estimate is pinned at zero. The
likelihood ratio statistic then follows a fifty-fifty mixture of a point mass
and a chi-square with one degree of freedom. Using 3.841 roughly halves the size of
the test. Self and Liang worked this out for variance components.

## Identifiability and parameter count

### Two parameters, one distribution {#non-identifiable book=s-where-the-conditions-bite video=non-identifiable}

```mermaid
flowchart LR
  M["(1 − π) N(0,1) + π N(μ,1)"] --> A["π = 0: any μ gives N(0,1)"]
  M --> B["μ = 0: any π gives N(0,1)"]
  A --> C["KL limit has many maximisers"]
  B --> C
  C --> D["Information matrix singular there"]
```

Note:
A two-component normal mixture is the standard unidentifiable model. If the
weight is zero, the shift is invisible; if the shift is zero, the weight is
invisible. Along those lines many parameter values give the same distribution,
so the Kullback-Leibler argument has many maximisers and the score cannot
separate them. The information matrix is singular in that direction.

### Neyman-Scott: a parameter count that grows {#neyman-scott book=s-where-the-conditions-bite video=neyman-scott}

Pairs $(X_{i1}, X_{i2}) \sim N(\mu_i, \sigma^2)$, $i = 1,\dots,n$. Joint maximisation gives $\hat\mu_i = (X_{i1}+X_{i2})/2$ and

$$\hat\sigma^2 = \frac{1}{4n}\sum_{i=1}^n (X_{i1}-X_{i2})^2$$

Since $X_{i1}-X_{i2} \sim N(0, 2\sigma^2)$, $\mathbb{E}[\hat\sigma^2] = \sigma^2/2$ for every $n$.

> [!QUESTION] Why doesn't a bigger sample fix it?
> Each pair brings its own $\mu_i$. Nuisance parameters grow at the sample's rate, so the fraction lost never shrinks.

Note:
This is the sharpest failure. Fitting a mean to each pair absorbs half of the
pair's variability into the fitted mean. The estimator averages to half the
truth, and adding pairs adds parameters at the same rate. Consistency breaks
outright, not only efficiency. The fixed-dimension assumption, implicit in all
our theorems, is what fails.

### Repairing Neyman-Scott {#neyman-scott-repair book=d-neyman-scott-repaired-marginal-and-conditional-likelihood}

- Differences $D_i = X_{i1} - X_{i2} \sim N(0, 2\sigma^2)$, free of every $\mu_i$
- Their likelihood gives $\tilde\sigma^2 = \frac{1}{2n}\sum_i D_i^2 = 2\hat\sigma^2$: unbiased and consistent
- This is restricted maximum likelihood in miniature: divide by $N - p$, not $N$

> [!TIP] Remove incidental parameters before maximising, by a marginal or conditional likelihood.

Note:
The repair is to build a likelihood that does not contain the nuisance
parameters. The within-pair differences do exactly that. Maximising their
likelihood doubles the estimate and fixes it. In a linear model this is the
degrees-of-freedom correction behind restricted maximum likelihood; Neyman and
Scott is the extreme case where the correction factor stays at one half.

## The wrong model

### Misspecification and the sandwich {#misspecification book=s-where-the-conditions-bite video=misspecification}

If the truth $P$ is in no member of the model, $\hat\theta_n \to \theta^\star$, the minimiser of $\operatorname{KL}(P \,\|\, P_\theta)$.

$$\sqrt n(\hat\theta_n - \theta^\star) \xrightarrow{d} N\!\left(0, A^{-1}BA^{-1}\right), \quad A = -\mathbb{E}_P[\ell''], \ B = \operatorname{Var}_P(\ell')$$

> [!QUESTION] Why is $1/(nI(\hat\theta))$ wrong here?
> It assumes $A = B$, the information equality, which holds only when the model is true.

Note:
The estimator still converges, to the member of the family closest to the
truth in Kullback-Leibler divergence. The normality proof goes through
unchanged except at one point: the information equality is never available, so
the numerator variance B and the denominator A stay separate. The result is the
sandwich, bread A inverse, meat B. Let's see what it costs to ignore.

### Overdispersed counts: the price of ignoring it {#sandwich-numbers book=d-the-sandwich-derived-and-a-count-model-that-needs-it}

```mermaid
xychart-beta
  title "Coverage of nominal 95% intervals, Poisson fit, mean 4, variance 12, n = 50"
  x-axis ["Model-based", "Sandwich", "Nominal"]
  y-axis "coverage %" 0 --> 100
  bar [73.7, 93, 95]
```

Model-based SE 0.283; true SE 0.490.

Note:
Fit a Poisson to negative binomial counts with mean four and variance twelve.
The point estimate is fine, because the Poisson score still targets the mean.
But the model-based standard error is the square root of four over fifty,
0.283, while the truth is 0.490. Model-based intervals cover about 74 percent
of the time. The sandwich restores about 93 percent, short of 95 only through
small-sample slack. This is the logic of quasi-likelihood.

# Summary

The theorems, the steps they rest on, and what comes next.

Note:
Four slides: key ideas, the results table, a diagnostic guide, and the thread
forward.

### Key ideas {#key-ideas video=where-next}

- Differentiating $\int f = 1$ gives a score with mean 0 and variance $I(\theta)$
- Consistency: the limit objective peaks at $\theta_0$ because $\operatorname{KL} \ge 0$
- Normality: Taylor-expand the score; CLT on top, LLN below, Slutsky
- Every condition licenses one step; each failure breaks one step

Note:
Restate the arc. One identity gives the score's moments. A divergence gives
consistency. An expansion gives normality. The value of knowing the proofs is
diagnostic: when a model violates a condition, you know which step failed and
which repair to reach for. The next slide puts the results side by side.

### The results side by side {#results-table book=s-stepping-up}

| Result | Key step | Condition spent |
|---|---|---|
| $\mathbb{E}[\ell'] = 0$, $\operatorname{Var}(\ell') = I$ | Differentiate $\int f = 1$ | Fixed support, interchange |
| $\hat\theta_n \xrightarrow{p} \theta_0$ | $\operatorname{KL} \ge 0$, uniform LLN | Identifiability, envelope |
| $\sqrt n(\hat\theta_n - \theta_0) \to N(0, 1/I)$ | Taylor, CLT, Slutsky | Interior, $\ell'''$ bound, $0 < I < \infty$ |
| Misspecified: $N(0, A^{-1}BA^{-1})$ | Same expansion, no $A = B$ | Unique interior $\theta^\star$ |

Note:
This is the reference card. Read across each row: the result, the one move
that proves it, and the conditions it spends. The last row shows the sandwich
is the same theorem with one step removed, which is why it is the safer
default when you doubt the model.

### Diagnosing a misbehaving fit {#diagnose book=s-where-the-conditions-bite}

```mermaid
flowchart TD
  A["Estimate at an edge or SE of 0?"] -->|yes| B["Boundary: use exact or chi-bar limits"]
  A -->|no| C["Parameters grow with n?"]
  C -->|yes| D["Marginal or conditional likelihood"]
  C -->|no| E["Doubt the model family?"]
  E -->|yes| F["Sandwich standard errors"]
  E -->|no| G["Classical 1 / nI is fine"]
```

Note:
Use this as a checklist before trusting printed output. Is the estimate on a
boundary? Then the normal limit is wrong. Does the parameter count grow with
the data? Then remove the nuisance parameters first. Is the family doubtful?
Then use the sandwich. Only when all three are clear does the classical
formula stand on its own.

### What's next {#whats-next book=s-stepping-up}

- Every likelihood here depended on the data through a few statistics
- Next chapter: that observation is sufficiency, with a theory behind it
- Research tier: parameter counts growing with $n$, where classical formulas fail even approximately
- Next-token cross-entropy in language models is a log-likelihood in this chapter's sense

> [!QUESTION] Do those summarising statistics have a name?
> Yes, sufficient statistics. The next chapter defines them and shows how to find them.

Note:
Close by pointing forward. The likelihoods we studied kept depending on data
through a few summaries, and the next chapter, Sufficiency and data reduction,
makes that precise. The research tier takes the Neyman-Scott phenomenon into
high dimensions, and shows that training a language model by cross-entropy is
maximum likelihood. Open the floor for questions.
