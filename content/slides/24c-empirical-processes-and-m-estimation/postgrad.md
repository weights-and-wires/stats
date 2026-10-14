---
title: Empirical processes and M-estimation
subtitle: Uniform laws, Donsker, and the sandwich
notes: |
  Every estimator found by optimising compares sample averages across candidate parameters. Today we ask when all those averages settle down at once, and what that buys: consistency, a sandwich variance, and honest inference when the model is wrong.
---

# Introduction

One average at a time is not enough.

Note:
This section sets up the problem, recalls what earlier chapters quoted without proof, and lays out the route from the empirical distribution function to M-estimators and the functional delta method.

### The winner depends on the sample {#hook}

- A fitted parameter maximises a sample criterion $\mathbb{P}_n m_\theta$
- The law of large numbers controls $\mathbb{P}_n m_\theta$ at one fixed $\theta$
- The maximiser is chosen after seeing the data
- You need control at every $\theta$ at once

> [!QUESTION] Isn't the law of large numbers at each $\theta$ enough?
> No. Pointwise convergence lets the maximiser of $M_n$ drift away from the maximiser of $M$. You need a uniform statement.

Note:
Start with the likelihood. For each candidate theta the average log-density converges to its expectation, and the expectation is maximised at the truth. The estimate, though, is whichever theta wins in this sample. The same issue sits under the Kolmogorov–Smirnov statistic, which looks at the worst point of the empirical distribution function, and that point is chosen by the data. Empirical process theory is the tool that controls averages uniformly over a class.

### What you already know {#already-know book=s-what-you-already-know}

- Glivenko–Cantelli and influence functions, from chapter 02
- MLE consistency and normality, and the sandwich, from chapter 14
- The functional delta method behind the bootstrap, from chapter 24
- Strong law, multivariate CLT, Slutsky
- Hoeffding's inequality for bounded averages

Note:
Chapter 02 stated Glivenko–Cantelli and gave the influence functions of the mean and median. Chapter 14 proved MLE consistency under a correct model and mentioned the sandwich. Chapter 24 used the functional delta method to justify the bootstrap. All three were quoted, not proved in general. Today we prove the first, state the general versions, and derive the sandwich for any estimating equation.

### The road ahead {#roadmap}

The talk moves from one curve to whole classes, then to estimators.

```mermaid
flowchart LR
  A["Empirical CDF: GC, DKW, Donsker"] --> B["Classes: VC and brackets"]
  B --> C["M-estimators: consistency"]
  C --> D["Sandwich and misspecification"]
  D --> E["Functional delta method"]
```

Note:
We begin with the empirical distribution function because its proofs are short. Then we replace half-lines by general classes and see that size, measured by VC dimension or brackets, decides everything. Uniform laws give consistency of M-estimators, Donsker classes give asymptotic normality, and the delta method ties it all back to influence functions and the bootstrap.

# The empirical distribution function

Note:
This section proves Glivenko–Cantelli with a finite grid, adds the DKW rate, and identifies the Gaussian limit of the fluctuations.

## Uniform convergence

### Glivenko–Cantelli by a finite grid {#gc-grid book=s-glivenko-cantelli-and-the-dkw-inequality}

- Pick $t_0 < \dots < t_k$ with $F(t_j-) - F(t_{j-1}) \le \varepsilon$
- Monotonicity traps $\hat F_n - F$ between grid values:

$$\hat F_n(t_{j-1}) - F(t_j-) \le \hat F_n(x) - F(x) \le \hat F_n(t_j-) - F(t_{j-1})$$

- Strong law at $2k$ fixed points, then $\varepsilon \downarrow 0$
- No continuity of $F$ needed

> [!KEY]
> Each neighbouring pair of indicators is a bracket. Finitely many brackets give a uniform law.

Note:
Draw the staircase and the smooth curve on the board. Between two grid points both functions are nondecreasing, so the gap at any x is bounded by gaps at the two ends plus the probability between grid points. The quantile grid makes that probability at most epsilon with about one over epsilon points. The strong law handles finitely many points. This bracket idea is the one that generalises to whole classes.

### The DKW inequality {#dkw book=s-glivenko-cantelli-and-the-dkw-inequality}

For every $n$, $\varepsilon$, and $F$, with Massart's constant:

$$P\Big(\sup_x|\hat F_n(x) - F(x)| > \varepsilon\Big) \le 2e^{-2n\varepsilon^2}$$

- Hoeffding's bound for one point, holding uniformly at no cost
- Band: $\hat F_n \pm \sqrt{\ln(2/\alpha)/(2n)}$
- $\varepsilon = 0.05$, $\alpha = 0.05$: $n \ge \ln 40/0.005 = 737.8$, so **738**

Note:
The striking thing is the constant. Hoeffding for one fixed x gives two e to the minus two n epsilon squared, and Massart showed the supremum over all x obeys the same bound. The band is valid for every distribution, discrete or continuous. Work the sample size on the board: log 40 is 3.689, divided by 0.005 is 737.8, round up to 738.

### How the band narrows {#dkw-chart book=s-glivenko-cantelli-and-the-dkw-inequality}

The 95% DKW half-width falls like $n^{-1/2}$.

```mermaid
xychart-beta
  title "DKW 95% half-width"
  x-axis "n" [100, 250, 500, 738, 1000, 2000, 5000]
  y-axis "half-width" 0 --> 0.14
  line [0.1358, 0.0859, 0.0607, 0.05, 0.0429, 0.0304, 0.0192]
```

Note:
These come from the square root of log 40 over 2n. At 100 observations the band is plus or minus 0.136, wide enough to be nearly useless. At 738 it is 0.05. Halving the width costs four times the data, the usual root-n price. The band is conservative for continuous F, where the Kolmogorov–Smirnov constant 1.358 gives a slightly narrower band.

## The Gaussian limit

### Donsker and the Brownian bridge {#donsker book=s-donsker-s-theorem-and-the-kolmogorov-smirnov-limit}

$\sqrt n(\hat F_n - F) \to \mathbb{B}\circ F$ in $\ell^\infty(\mathbb{R})$, where

$$\operatorname{Cov}(\mathbb{B}(s), \mathbb{B}(t)) = \min(s,t) - st, \qquad \mathbb{B}(0) = \mathbb{B}(1) = 0$$

- Finite-dimensional limits: the multivariate CLT for indicators
- The hard part is tightness, proved with brackets

> [!QUESTION] Why a bridge rather than Brownian motion?
> $\hat F_n$ and $F$ both reach 1 at the right end, so the difference is pinned to 0 at both ends.

Note:
Compute the covariance of two indicators of a uniform variable: the mean of the product is the minimum of s and t, minus the product of the means. That covariance belongs to Brownian motion tied down at time one. The finite-dimensional part is an exercise; tightness, meaning the process doesn't wiggle too much between grid points, is the real content and comes again from bracketing.

### The Kolmogorov–Smirnov limit {#ks-limit book=s-donsker-s-theorem-and-the-kolmogorov-smirnov-limit}

For continuous $F$, by continuous mapping:

$$\sqrt n\sup_x|\hat F_n - F| \xrightarrow{d} \sup_t|\mathbb{B}(t)|, \quad P(\sup_t|\mathbb{B}(t)| > x) = 2\sum_{k\ge1}(-1)^{k-1}e^{-2k^2x^2}$$

- Upper 5% point **1.358**, upper 1% point **1.628**

> [!QUESTION] Why does one table serve every continuous null?
> $F(X_i)$ is uniform, so the statistic has the same law whatever continuous $F$ you test.

Note:
The supremum is a continuous functional on bounded functions, so it passes through the limit. The series converges fast: at x equal 1.358 the first term already gives 0.05. Stress the condition hidden in the word null: F has to be fixed before seeing the data. We return to what happens when it isn't at the end of the talk.

# Uniform laws over classes

Note:
This section replaces half-lines by a general class of functions and states the two size conditions that decide whether a uniform law holds.

### Glivenko–Cantelli and Donsker classes {#classes book=s-uniform-laws-over-classes-of-functions}

Write $\mathbb{P}_n f = n^{-1}\sum_i f(X_i)$, $Pf = \mathbb{E}f(X)$, $\mathbb{G}_n = \sqrt n(\mathbb{P}_n - P)$.

- **Glivenko–Cantelli:** $\sup_{f\in\mathcal F}|\mathbb{P}_n f - Pf| \to 0$ almost surely
- **Donsker:** $\mathbb{G}_n$ converges in $\ell^\infty(\mathcal F)$ to a tight Gaussian process
- Half-lines give back the empirical distribution function

Note:
The empirical process is a random function on the class. Glivenko–Cantelli is the uniform law of large numbers, and Donsker is the uniform central limit theorem. The question is which classes qualify, and the answer is that small classes do and rich classes don't. Two ways to measure size follow: a combinatorial one and a bracketing one.

### VC dimension {#vc book=s-uniform-laws-over-classes-of-functions}

- A class **shatters** $n$ points if it picks out all $2^n$ subsets
- VC dimension $V$: the largest $n$ shattered
- Half-lines $V = 1$, intervals $V = 2$, half-planes in $\mathbb{R}^2$ $V = 3$
- Symmetrisation gives $\mathbb{E}\sup_C|\mathbb{P}_n(C) - P(C)|$ of order $\sqrt{V\log n/n}$

> [!QUESTION] Why can't intervals shatter three points?
> For $x_1 < x_2 < x_3$, any interval holding $x_1$ and $x_3$ holds $x_2$.

Note:
Do the three-point argument for intervals and the four-point argument for half-planes if there is time. Symmetrisation replaces the population by a second independent sample, then attaches random signs; the supremum over the class then becomes a supremum over the finitely many patterns the class can produce on the sample, which is where the count of patterns enters.

### Sauer's lemma: polynomial, not exponential {#sauer book=s-uniform-laws-over-classes-of-functions}

Subsets picked out of $n$ points: at most $\sum_{j\le V}\binom nj \le (n+1)^V$.

```mermaid
xychart-beta
  title "Intervals (V = 2) against all subsets"
  x-axis "n" [2, 3, 4, 5, 6, 7, 8]
  y-axis "subsets" 0 --> 260
  bar [4, 8, 16, 32, 64, 128, 256]
  line [4, 7, 11, 16, 22, 29, 37]
```

Note:
The bars are two to the n, all subsets. The line is what intervals pick out, one plus n plus n choose 2, which equals Sauer's bound for V equal 2. At eight points intervals realise 37 patterns out of 256. That gap, polynomial against exponential, is what lets a union bound over patterns cost only a logarithm, which gives the square root of V log n over n rate.

### Bracketing {#bracketing book=s-uniform-laws-over-classes-of-functions}

$N_{[\,]}(\varepsilon, \mathcal F, L_r(P))$: fewest brackets $[l, u]$ of size $\varepsilon$ covering $\mathcal F$.

- Finite for every $\varepsilon$ in $L_1(P)$: Glivenko–Cantelli
- $\int_0^1\sqrt{\log N_{[\,]}(\varepsilon, \mathcal F, L_2(P))}\,d\varepsilon < \infty$: Donsker
- Lipschitz parametric class, $|m_{\theta_1} - m_{\theta_2}| \le \dot m\lVert\theta_1 - \theta_2\rVert$, $P\dot m^2 < \infty$: about $\varepsilon^{-d}$ brackets, so Donsker

Note:
This is the condition statisticians check most. If the criterion is Lipschitz in a d-dimensional parameter with a square-integrable Lipschitz constant, a grid on the bounded parameter set gives brackets, about epsilon to the minus d of them, whose log grows like d log one over epsilon. The entropy integral converges, so the class is Donsker. That covers most smooth parametric M-estimators.

# M-estimation

Note:
This section uses the uniform laws to prove consistency and asymptotic normality of estimators defined by maximising or solving a sample criterion, including under misspecification.

## Consistency

### M- and Z-estimators {#m-z book=s-m-estimators-and-the-argmax-theorem}

| | Sample | Target |
|---|---|---|
| M-estimator | maximise $M_n(\theta) = \mathbb{P}_n m_\theta$ | maximise $M(\theta) = Pm_\theta$ |
| Z-estimator | solve $\mathbb{P}_n\psi_\theta = 0$ | solve $P\psi_\theta = 0$ |

- MLE: $m_\theta = \log p_\theta$, $\psi_\theta = \dot\ell_\theta$
- Median: $m_\theta = -|x - \theta|$, $\psi_\theta = \operatorname{sign}(x - \theta)$

Note:
Everything in this section is one of these two shapes. The table pairs each sample object with its population target. The maximum likelihood estimator, least squares, the median, and Huber's estimator all fit. The target is defined by the population criterion, not by any model being true, which is what makes misspecification fit in naturally later.

### The argmax theorem {#argmax book=s-m-estimators-and-the-argmax-theorem}

If $\sup_\theta|M_n - M| \xrightarrow{p} 0$, $\sup_{d(\theta,\theta_0)\ge\varepsilon}M(\theta) < M(\theta_0)$ for every $\varepsilon$, and $M_n(\hat\theta_n) \ge M_n(\theta_0) - o_p(1)$, then $\hat\theta_n \xrightarrow{p} \theta_0$.

$$0 \le M(\theta_0) - M(\hat\theta_n) \le M_n(\theta_0) - M_n(\hat\theta_n) + 2\sup_\theta|M_n - M| \le o_p(1)$$

> [!QUESTION] Why the separation condition?
> Uniform convergence only makes $M(\hat\theta_n)$ nearly maximal. Separation turns a nearly maximal value into a nearby argument.

Note:
Write the chain on the board by adding and subtracting M n at both points. The middle difference is at most o p of one by the definition of the estimator, and the two outer differences are each at most the uniform gap. The separation condition is what converts closeness in criterion value into closeness in parameter, and the next slide shows it is not decoration.

### Uniform convergence is not enough {#no-separation book=s-where-the-conditions-bite}

- $M(\theta) = -\theta^2e^{-\theta^2}$: maximum at 0, but $M(\theta) \to 0$ as $\theta \to \infty$
- Add a tent of height $1/n$ on $[n-1, n+1]$
- $\sup|M_n - M| = 1/n \to 0$
- Every maximiser of $M_n$ lies in $[n-1, n+1]$, so $\hat\theta_n \to \infty$

> [!WARNING]
> Check that the population criterion stays strictly below its maximum away from $\theta_0$, including at infinity.

Note:
The criterion has its peak at zero but creeps back up to the same level far away. A perturbation of size one over n out there wins the comparison. Compactness of the parameter space with a continuous criterion rules this out, and so does concavity, which is why convex losses such as least absolute deviation are easy to handle.

## Asymptotic normality

### The sandwich theorem {#sandwich book=s-asymptotic-normality-and-the-sandwich}

If $P\psi_{\theta_0} = 0$, $\hat\theta_n \xrightarrow{p} \theta_0$, $\{\psi_\theta\}$ near $\theta_0$ is Donsker and $L_2$-continuous, and $A = \partial_\theta P\psi_\theta|_{\theta_0}$ is nonsingular:

$$\sqrt n(\hat\theta_n - \theta_0) = -A^{-1}\mathbb{G}_n\psi_{\theta_0} + o_p(1) \xrightarrow{d} N(0, A^{-1}BA^{-\top})$$

- $B = P\psi_{\theta_0}\psi_{\theta_0}^\top$: noise in the equation
- $A$: how fast the equation moves with $\theta$

Note:
Read the factors. B is the variance of the estimating function at the target, the central limit theorem's contribution. A converts noise in the equation into error in the parameter: a steep equation pins the root down, a flat one doesn't. The linear map minus A inverse is applied on both sides of B, which gives the sandwich shape.

### Why only the population map needs a derivative {#sandwich-proof book=s-asymptotic-normality-and-the-sandwich}

The proof runs through asymptotic equicontinuity.

```mermaid
flowchart TD
  A["Donsker class + consistency"] --> B["Gₙ(ψ at θ̂) − Gₙ(ψ at θ₀) → 0"]
  B --> C["0 ≈ Gₙψ(θ₀) + √n(Pψ(θ̂) − Pψ(θ₀))"]
  C --> D["Pψ(θ̂) − Pψ(θ₀) ≈ A(θ̂ − θ₀)"]
  D --> E["√n(θ̂ − θ₀) ≈ −A⁻¹ Gₙψ(θ₀)"]
```

Note:
The Donsker property says the empirical process barely changes when its argument moves a little, so you can swap psi at theta hat for psi at theta zero. What is left is the population map evaluated at theta hat, and that is where the derivative enters. The sample criterion is never differentiated. That is why the theorem covers the median, whose psi jumps.

### The median and Huber's estimator {#median-huber book=s-asymptotic-normality-and-the-sandwich}

The following table applies the sandwich at $N(0,1)$.

| | $A$ | $B$ | $B/A^2$ |
|---|---|---|---|
| Median, $P\psi_\theta = 1 - 2F(\theta)$ | $-2f(0) = -0.798$ | 1 | $\pi/2 = 1.571$ |
| Huber, $k = 1.345$ | $-0.8214$ | $0.7102$ | $1.053$ |
| Mean | $-1$ | 1 | 1 |

> [!QUESTION] Where does Huber's 95% efficiency come from?
> $1/1.053 = 0.950$. The constant 1.345 is chosen to make it so.

Note:
For the median, the sample criterion jumps at every data point, but the population map one minus two F is smooth, with derivative minus two f. At the standard normal, two times 0.399 is 0.798, and B equals one because the sign squared is one. For Huber, A is minus the probability that the absolute value of Z is at most k, and B is the truncated second moment. The mean is the benchmark.

## Misspecification

### The Kullback–Leibler projection {#kl-projection book=s-misspecified-maximum-likelihood}

- Data from $P$ outside the model: $M(\theta) = P\log p_\theta$
- Maximising it minimises $\operatorname{KL}(P\,\|\,P_\theta)$
- Argmax theorem: $\hat\theta_n \to \theta^\star$, the KL projection
- Sandwich with $A = P\ddot\ell_{\theta^\star}$, $B = P\dot\ell_{\theta^\star}\dot\ell_{\theta^\star}^\top$
- Correct model: $A = -B = -I$, sandwich is $I^{-1}$; otherwise not

Note:
Nothing in the last two theorems assumed the model was true. The target is whatever maximises the expected log-density, which is the member of the model closest to the truth in Kullback–Leibler divergence. The information equality is the only thing that fails, so the model's own variance formula is wrong while the sandwich stays right.

### An exponential fit to Gamma data {#exp-example book=s-misspecified-maximum-likelihood}

Data with mean $\mu$, variance $\sigma^2$; $\hat\lambda = 1/\bar X \to 1/\mu$.

$$\text{model: } \frac{1}{\mu^2}, \qquad \text{sandwich: } \frac{\sigma^2}{\mu^4}, \qquad \text{ratio } \frac{\sigma^2}{\mu^2}$$

- Gamma, shape $1/2$, rate 1: $\lambda^\star = 2$, model 4, sandwich 8
- Model 95% interval covers $2\Phi(1.96/\sqrt2) - 1 = 0.834$
- Simulation, $n = 400$: model 0.839, sandwich 0.948

> [!QUESTION] Is the model interval always too short?
> No. The ratio is the squared coefficient of variation, so data less dispersed than exponential make it too long.

Note:
Derive A and B on the board: psi is one over lambda minus x, A is minus mu squared, B is sigma squared. For this Gamma, mean and variance are both one half, so the sandwich is 0.5 over 0.0625, which is 8, against the model's 4. The standard error is too small by root two, and coverage drops to 83%. The simulation confirms both numbers.

# The functional delta method

Note:
This section turns influence functions into asymptotic variances and connects M-estimation back to the bootstrap.

### Hadamard differentiability {#hadamard book=s-the-functional-delta-method-and-influence-functions}

$T$ is Hadamard differentiable at $F$ if, for every $h_t \to h$ as $t \downarrow 0$,

$$\frac{T(F + th_t) - T(F)}{t} \to T'_F(h), \qquad \sqrt n\big(T(\hat F_n) - T(F)\big) \xrightarrow{d} T'_F(\mathbb{B}\circ F)$$

- Uniformity in $h_t$ lets $\sqrt n(\hat F_n - F)$ stand in for $h$
- Proof: Donsker plus a chain rule

Note:
The ordinary delta method needs a derivative at a point in Euclidean space. Here the argument is a whole distribution function. Hadamard differentiability asks for the difference quotient to converge uniformly along converging directions, which is exactly what you need because the direction root n times F hat minus F is random and only converges in distribution.

### From influence function to variance {#if-variance book=s-the-functional-delta-method-and-influence-functions}

If $T'_F(h) = \int\mathrm{IF}\,dh$, then $T(\hat F_n) - T(F) = n^{-1}\sum_i\mathrm{IF}(X_i) + o_p(n^{-1/2})$.

- Asymptotic variance $\mathbb{E}\,\mathrm{IF}(X)^2$
- Z-estimator: $\mathrm{IF} = -A^{-1}\psi_{\theta_0}$, the sandwich again
- Quantile: $h \mapsto -h(\xi_p)/f(\xi_p)$, variance $p(1-p)/f(\xi_p)^2$

> [!QUESTION] Why does this justify the bootstrap?
> The same derivative applies conditionally on the data, so the bootstrap and the sampling distribution share the limit $T'_F(\mathbb{B}\circ F)$.

Note:
This is where chapter 02's influence function earns its keep: it is the derivative of the estimator, and its second moment is the variance. For a Z-estimator the influence function is minus A inverse psi, so its second moment is the sandwich. For a quantile the derivative evaluates the perturbation at the quantile and divides by the density, and the bridge variance p times one minus p gives the familiar formula.

# Where the conditions bite

Note:
This section collects the failures: a class too rich for any uniform law, estimated parameters in a goodness-of-fit test, and functionals with no linear derivative.

### Too rich, or fitted to the data {#too-rich book=s-where-the-conditions-bite}

- **All finite sets:** take $C$ = the sample; $\mathbb{P}_n(C) = 1$, $P(C) = 0$ for continuous $P$
- Pointwise laws hold for each $C$, yet no uniform law
- **Lilliefors:** testing against $\Phi((x - \bar X)/S)$ changes the limit
- 95% point about 0.9, not 1.358, so a true null is rejected far less than 5%

> [!WARNING]
> The Kolmogorov–Smirnov table assumes $F_0$ was fixed before the data arrived.

Note:
The finite-sets class shatters every finite set, which is the opposite of polynomial growth, and the supremum stays at one forever. The Lilliefors problem is the same theme from the other side: the fitted curve chases the data, so the statistic is smaller than the table expects. Use the corrected table or a parametric bootstrap.

### No linear derivative {#no-derivative book=s-where-the-conditions-bite}

- Quantile with $f(\xi_p) = 0$: $A$ singular, rate slower than $\sqrt n$
- Sample maximum: not Hadamard differentiable, limit not Gaussian
- Bootstrap maximum repeats the sample maximum with probability $1 - (1 - 1/n)^n \to 0.632$

Note:
When the density vanishes at the quantile, the estimating equation is flat at the root and noise in it translates into large error in the parameter, at a slower rate. The maximum fails differently: its derivative doesn't exist, the limit is exponential, and the bootstrap distribution has an atom of mass 0.632 at zero, so it can't mimic a continuous limit.

# Summary

Note:
This section gathers the ideas, the formulas, and a decision guide, and points to what comes next.

### Key ideas {#summary-ideas}

- Uniform laws need small classes: VC dimension or brackets
- Glivenko–Cantelli by a finite grid; DKW gives the rate for every $F$
- Donsker: $\sqrt n(\hat F_n - F) \to \mathbb{B}\circ F$
- Consistency: uniform convergence plus a well-separated maximum
- Normality: a Donsker class plus a derivative of the population map
- Misspecified MLE converges to the KL projection with a sandwich variance

Note:
Six ideas, each one a theorem from the tier. The thread through them is that a sample average viewed as a function behaves like a single average when the class is small enough, and that estimators defined by optimisation inherit that behaviour.

### Formulas to remember {#summary-formulas}

$$P\Big(\sup_x|\hat F_n - F| > \varepsilon\Big) \le 2e^{-2n\varepsilon^2}, \qquad \operatorname{Cov}(\mathbb{B}(s), \mathbb{B}(t)) = \min(s,t) - st$$

$$\sqrt n(\hat\theta_n - \theta_0) \xrightarrow{d} N(0, A^{-1}BA^{-\top}), \qquad \operatorname{Var} = \mathbb{E}\,\mathrm{IF}(X)^2$$

- KS 5% point 1.358; DKW $n = 738$ for $\varepsilon = \alpha = 0.05$

Note:
These four formulas carry most of the chapter's calculations. The DKW bound sizes a sample for a uniform band. The bridge covariance gives every joint limit of the empirical process. The sandwich gives the variance of any Z-estimator, and the influence function form gives the variance of any differentiable functional.

### Which variance to report {#decision-guide}

The following guide picks the variance formula.

```mermaid
flowchart TD
  A["Estimator solves Pₙψ = 0?"] -->|yes| B["Model surely correct?"]
  A -->|"no, T(F̂ₙ)"| E["Use E[IF²] via delta method"]
  B -->|yes| C["Inverse information"]
  B -->|no| D["Sandwich A⁻¹BA⁻ᵀ"]
```

> [!KEY]
> The sandwich is never wrong when its conditions hold; the inverse information is right only when the model is.

Note:
The next chapter, model selection and regularisation, picks up the assumption hidden in all of today's results: the criterion and the model were fixed before seeing the data. Choosing them from the same data needs other tools, such as cross-validation and penalties, and refusing to assume a distribution doesn't remove the need to choose a model.
