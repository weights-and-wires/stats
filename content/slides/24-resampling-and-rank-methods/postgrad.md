---
title: Resampling and rank methods
subtitle: The bootstrap, randomisation tests, and rank tests, as theorems
notes: |
  The undergraduate session used the plug-in principle, exact permutation levels, and rank tests as working tools. Today each appeal becomes a theorem with a named condition, and each condition comes with the example that breaks it.
---

# Introduction

From reasonable appeals to theorems.

Note:
We open by naming the three claims we will prove, recall the empirical-process facts that carry the proofs, and lay out the route.

### Three claims to prove {#three-claims book=s-what-you-already-know}

The undergraduate session used three facts without proof:

- The bootstrap distribution approximates the sampling distribution
- A permutation p-value has exact level at every $n$
- A rank test costs little against the $t$ test

Today each gets a condition, a proof idea, and a counterexample.

> [!QUESTION] Why do the conditions matter in practice?
> They are often the only tools for evaluating machine learning systems, where no likelihood exists. You need to know when they mislead.

Note:
State the three claims and promise a theorem for each. The audience will use these tools on problems with no likelihood: comparing classifiers, A/B tests on heavy-tailed revenue, confidence intervals for metrics nobody has a formula for. In those settings nobody checks the output against a known answer, so knowing the conditions is the only protection. First, the tools from earlier chapters that carry the proofs.

### What you already know {#already-know video=empirical book=s-what-you-already-know}

- **Glivenko-Cantelli:** $\sup_x |\hat F_n(x) - F(x)| \to 0$ almost surely
- **Donsker:** $\sqrt n(\hat F_n - F)$ converges to a Brownian bridge composed with $F$
- **Delta method:** $\sqrt n(g(\hat\theta) - g(\theta)) \xrightarrow{d} g'(\theta) Z$
- **Exact level:** $P_{H_0}(\text{reject}) = \alpha$ at every finite $n$
- **Pitman ARE:** the limiting ratio of sample sizes for equal local power

Note:
Five facts. Donsker and the delta method combine into the functional delta method, which is the bootstrap's consistency theorem. Exact level is what the randomisation test delivers and what asymptotic tests do not. Pitman efficiency is the yardstick for rank tests. Here is the route through all three.

### The road ahead {#roadmap}

The talk has three parts, each a theorem and its failure.

```mermaid
flowchart LR
  A["Bootstrap consistency: Hadamard differentiability"] --> B["Second-order accuracy: Edgeworth terms"]
  B --> C["Exact tests and rank efficiency"]
  C --> D["Summary"]
```

Note:
First, when the bootstrap is consistent, with a complete proof for the mean and the exact wrong limit for the maximum. Second, why studentised intervals are more accurate than percentile intervals. Third, randomisation tests as exact conditional tests, the Behrens-Fisher failure, and the Hodges-Lehmann bound.

# Bootstrap consistency

Note:
This section states the bootstrap's validity as a theorem about functionals of the empirical measure, proves it completely for the mean, and computes the wrong limit at the maximum.

## The functional view

### The functional delta method {#delta-method video=delta-method book=s-the-bootstrap-as-a-functional-of-the-empirical-measure}

Write $\theta = T(F)$ and $\hat\theta = T(\hat F_n)$. If $T$ is **Hadamard differentiable** at $F$ with derivative $T'_F$:

$$\sqrt n\left(T(\hat F_n) - T(F)\right) \xrightarrow{d} T'_F(\mathbb{G}_F)$$

and, conditionally on the data, in probability:

$$\sqrt n\left(T(\hat F_n^*) - T(\hat F_n)\right) \xrightarrow{d} T'_F(\mathbb{G}_F)$$

Note:
Here G sub F is the Gaussian limit from Donsker's theorem. The first line is the delta method lifted to functionals: the estimator is asymptotically normal. The second line is the bootstrap statement: the resampled estimator, centred at the sample estimate, has the same limit. Differentiability is needed tangentially to a suitable subspace, a technical refinement we will not dwell on. Next, why both lines share a limit.

### Why the two limits agree {#same-limit video=same-limit book=s-the-bootstrap-as-a-functional-of-the-empirical-measure}

The same operation builds each level from the one above:

```mermaid
flowchart LR
  F["F"] -->|"sample n"| Fn["F̂ₙ"]
  Fn -->|"resample n"| Fs["F̂ₙ*"]
  Fn --> G1["√n(F̂ₙ − F) → G"]
  Fs --> G2["√n(F̂ₙ* − F̂ₙ) → G"]
  G1 --> L["Apply T′: same limit twice"]
  G2 --> L
```

Note:
The proof carries a single idea. The empirical distribution is built from F by sampling. The resample is built from the empirical distribution by exactly the same operation. So the same empirical process appears twice, and one derivative map applied to both gives the same limit. Consistency of the bootstrap is this diagram commuting. It fails exactly where the derivative fails to exist.

### Where the derivative fails {#no-derivative video=no-derivative book=s-where-the-conditions-bite}

- **The maximum** $F \mapsto \sup\{x : F(x) < 1\}$ is not even continuous in sup norm
- A tiny mass placed far to the right moves it any distance
- **A quantile** where the density is zero has a kink

> [!QUESTION] Are these rare edge cases?
> No. Extremes, boundary estimates, and quantiles at gaps are common at work. Bickel and Freedman (1981) show the maximum converges to the wrong limit, not slowly to the right one.

Note:
The maximum is the canonical counterexample because it has no Hadamard derivative at any distribution with bounded support. Move an arbitrarily small amount of mass far to the right, and the supremum jumps. A quantile at a point of zero density fails for a related reason. Before computing the maximum's wrong limit, we prove consistency completely for the mean, which shows exactly which moment the bootstrap needs.

## A complete proof for the mean

### Mallows distance {#mallows book=d-bootstrap-consistency-for-the-mean-a-complete-proof-in-mallows-distance}

$d_2(F, G) = \inf (\mathbb{E}|U - V|^2)^{1/2}$ over couplings $U \sim F$, $V \sim G$. Three properties:

1. $d_2(G_k, G) \to 0$ iff weak convergence plus convergence of second moments
2. Independent, equal-mean summands: $d_2^2(\sum U_i, \sum V_i) \le \sum d_2^2(U_i, V_i)$
3. $d_2(aU, aV) = |a|\,d_2(U, V)$, and centring never increases $d_2$

> [!QUESTION] Why Mallows and not the sup-norm distance?
> It controls second moments as well as shape, so the variance converges along with the law.

Note:
Bickel and Freedman's proof needs nothing beyond a coupling. Property one is the standard characterisation of Wasserstein-2 convergence. Property two comes from coupling each pair near-optimally and independently across i: the cross terms factor into products of zero means and vanish. Property three is scaling plus the fact that subtracting means removes the squared mean difference. Next, the theorem.

### Theorem: the bootstrap of the mean {#mean-theorem book=d-bootstrap-consistency-for-the-mean-a-complete-proof-in-mallows-distance}

If $\mathbb{E}X^2 < \infty$, then almost surely $\mathcal{L}^*(\sqrt n(\bar X^* - \bar X)) \to N(0, \sigma^2)$. With $U_i = X_i^* - \bar X$ and $V_i = X_i - \mu$:

$$d_2^2\bigl(\sqrt n\,\bar U, \sqrt n\,\bar V\bigr) \le d_2^2(U_1, V_1) \le d_2^2(\hat F_n, F) \to 0$$

The last step: Glivenko-Cantelli for weak convergence, the strong law for $\frac1n\sum X_i^2$, then property 1.

Note:
The first inequality uses properties three and two: scaling by one over root n cancels the n from summing n identical bounds. The second inequality is centring. Then the empirical distribution converges to F in Mallows distance almost surely. The bound is striking: the distance between bootstrap and true laws of the normalised mean never exceeds the distance at a single observation. Averaging only contracts it. Next, where this breaks.

### Where the proof breaks {#infinite-variance book=d-bootstrap-consistency-for-the-mean-a-complete-proof-in-mallows-distance}

- Every step used $\mathbb{E}X^2 < \infty$ through property 1
- Without it, $\frac1n\sum X_i^2$ diverges and $d_2(\hat F_n, F) \not\to 0$
- **Athreya (1987):** for $F$ attracted to a stable law with index $\alpha \in (1, 2)$, the bootstrap law converges to a **random** measure
- Resamples of size $m$ with $m/n \to 0$ restore consistency

> [!QUESTION] Is the failure an artefact of the proof?
> No. Athreya shows it is real: the bootstrap limit depends on the data even as $n \to \infty$.

Note:
This is the value of a complete proof: it shows exactly which assumption is load bearing. With infinite variance the mean still converges to a stable law, but the bootstrap does not track it. Its limit is a random probability measure that depends on the few largest observations. The repair, smaller resamples, reappears for the maximum. Heavy-tailed revenue data in A/B tests is where this can bite at work.

## The maximum's wrong limit

### The atoms of the bootstrap law {#max-atoms book=d-the-uniform-maximum-the-bootstrap-s-limit-computed}

$$P^*\bigl(X^*_{(n)} = X_{(n-j)}\bigr) = \left(1 - \tfrac jn\right)^n - \left(1 - \tfrac{j+1}{n}\right)^n \to e^{-j}(1 - e^{-1})$$

```mermaid
xychart-beta
  title "Limiting mass on the j-th order statistic below the top"
  x-axis "j" [0, 1, 2, 3, 4, 5]
  y-axis "Probability" 0 --> 0.7
  bar [0.632, 0.233, 0.086, 0.031, 0.012, 0.004]
```

Note:
A resample's maximum is at most the j-th from the top exactly when every draw avoids the top j values, which has probability one minus j over n, to the power n. Differencing gives the mass at each order statistic, and the limit is geometric in j. Most of the mass, 63%, sits on the sample maximum itself. Next, what these atoms combine into.

### A random, wrong limit {#random-limit book=d-the-uniform-maximum-the-bootstrap-s-limit-computed}

The top spacings, scaled by $n/\theta$, converge to $\Gamma_j = E_1 + \dots + E_j$. So $\mathcal{L}^*(n(X_{(n)} - X^*_{(n)})/\theta)$ converges to

$$\mathbb{Q} = \sum_{j=0}^\infty e^{-j}(1 - e^{-1})\,\delta_{\Gamma_j}, \qquad \Gamma_0 = 0$$

- Random, through the spacings; atom $0.632$ at zero
- Expected mean $1/(e-1) \approx 0.582$; the true $\text{Exponential}(1)$ mean is 1
- Repairs: $m$-out-of-$n$ with $m/n \to 0$, or **subsampling** (Politis and Romano, 1994)

Note:
The true limit is a standard exponential. The bootstrap limit is a random discrete measure with a large atom at zero, and its mean averages to 0.582 rather than 1. The bootstrap converges to the wrong object. The m out of n bootstrap works because a resample of size m contains the maximum with probability tending to zero. Subsampling, drawing without replacement at size b with b over n tending to zero, works whenever the normalised statistic has any nondegenerate limit at all.

### Dependent data {#dependent-data video=more-conditions book=s-where-the-conditions-bite}

- Resampling single points keeps the marginal and destroys the autocovariance
- The true variance of the mean is then understated
- **Moving-block bootstrap** (Künsch, 1989): resample overlapping blocks of length $\ell$
- Consistent under mixing if $\ell \to \infty$, $\ell/n \to 0$

> [!QUESTION] How do I choose the block length?
> The variance estimate's mean squared error is minimised with $\ell$ of order $n^{1/3}$.

Note:
Independence across the resample assumes independence in the sample. A time series violates it, and resampling single points typically understates the variance of the mean. Blocks keep the short-range dependence inside each block. The block length trades bias, from too-short blocks that cut the dependence, against variance, from too few blocks. The chapter on data in time develops this. Next we leave consistency and ask how accurate bootstrap intervals are.

# Second-order accuracy

Note:
This section explains why the studentised bootstrap and BCa intervals are more accurate than the percentile interval, using Edgeworth expansions, and checks the rates by simulation.

## The Edgeworth picture

### The expansion {#edgeworth video=edgeworth book=s-second-order-accuracy}

For $Z_n = \sqrt n(\hat\theta - \theta)/\sigma$:

$$P(Z_n \le z) = \Phi(z) + \frac{p_1(z)}{\sqrt n}\phi(z) + \frac{p_2(z)}{n}\phi(z) + O(n^{-3/2})$$

- $p_1$ is an **even** polynomial built from the skewness
- A method that ignores $p_1$ errs at order $n^{-1/2}$ in each tail

> [!QUESTION] Does the expansion hold for any data?
> No. For the mean it needs enough moments and a non-lattice distribution satisfying Cramér's condition.

Note:
The Edgeworth expansion is the central limit theorem with correction terms. The leading correction, of order one over root n, carries the skewness of the statistic. Every interval method can be judged by whether it gets that term right. The evenness of p one matters on the next slide, because it decides what happens when two tails are combined.

### First order against second order {#coverage video=coverage book=s-second-order-accuracy}

| Interval | One-sided coverage error | How |
|---|---|---|
| Percentile | $O(n^{-1/2})$ | Ignores $p_1$ |
| Bootstrap-$t$ | $O(n^{-1})$ | Resamples the pivot $(\hat\theta^* - \hat\theta)/\hat{\operatorname{se}}^*$ |
| BCa | $O(n^{-1})$ | Bias and acceleration corrections |

> [!QUESTION] Then why does the percentile interval look fine two-sided?
> $p_1$ is even, so its errors cancel between equal tails. All three have two-sided error $O(n^{-1})$.

Note:
First-order accuracy means one-sided coverage error of order one over root n. Studentising, or the BCa corrections, cancels the p one term in each tail, leaving order one over n: second-order accuracy. Neither changes how the resampling is done; both change the pivot it is applied to. The cancellation in the question is why the difference hides in two-sided intervals and appears whenever you reject in one direction. Next, the terms for the mean.

### The terms for the mean {#edgeworth-mean book=d-edgeworth-terms-for-the-mean-and-what-the-bootstrap-t-buys}

With skewness $\gamma$, for $S_n = \sqrt n(\bar X - \mu)/\sigma$ and $T_n = \sqrt n(\bar X - \mu)/S$:

$$P(S_n \le z) = \Phi(z) - \frac{\gamma}{6\sqrt n}(z^2 - 1)\phi(z) + O(n^{-1})$$

$$P(T_n \le z) = \Phi(z) + \frac{\gamma}{6\sqrt n}(2z^2 + 1)\phi(z) + O(n^{-1})$$

Note:
For the standardised mean, the third cumulant is gamma over root n. The characteristic function picks up a term in i t cubed, which is the Fourier transform of minus phi triple prime; integrating once and using phi double prime equals z squared minus one times phi gives the first line. The studentised mean has a different correction, because S is correlated with the sample mean when gamma is not zero. These need a non-lattice distribution with Cramér's condition. Next, what the bootstrap does with them.

### What the bootstrap-$t$ estimates {#boot-t-estimates book=d-edgeworth-terms-for-the-mean-and-what-the-bootstrap-t-buys}

$T_n^*$ has the same expansion with $\hat\gamma$ in place of $\gamma$, and $\hat\gamma - \gamma = O_p(n^{-1/2})$, so

$$P^*(T_n^* \le z) - P(T_n \le z) = \frac{\hat\gamma - \gamma}{6\sqrt n}(2z^2+1)\phi(z) + O_p(n^{-1}) = O_p(n^{-1})$$

- The bootstrap **estimates** the skewness term; normal and Student quantiles ignore it
- The percentile method mirrors $\bar X^* - \bar X$, reversing the sign of that term

Note:
This is the whole mechanism. The bootstrap-t quantiles are right to order one over n because the resampled pivot carries the sample skewness, and the sample skewness is root-n consistent. The percentile method uses the quantiles of the resampled mean minus the sample mean as if the law of the sample mean minus mu were their mirror image. That flips the skewness term and leaves an error of exact order one over root n. Hall showed the symmetric bootstrap-t interval reaches order n to the minus two. Next, a simulation.

### Checking the rates {#coverage-sim book=d-edgeworth-terms-for-the-mean-and-what-the-bootstrap-t-buys}

One-sided 95% upper bound, exponential data ($\gamma = 2$), 20,000 samples. Top line: bootstrap-$t$. Lower lines, nearly together: Student $t$, then percentile.

```mermaid
xychart-beta
  title "Coverage of a one-sided 95% upper bound"
  x-axis "n" [10, 20, 40, 80]
  y-axis "Coverage" 0.82 --> 0.96
  line [0.919, 0.934, 0.944, 0.947]
  line [0.865, 0.889, 0.911, 0.924]
  line [0.844, 0.881, 0.911, 0.926]
```

> [!QUESTION] Why does Student $t$ track the percentile method?
> Its quantiles carry no skewness information either.

Note:
The percentile shortfall from 0.95 is 0.106, 0.069, 0.039, and 0.025, falling by about 0.6 per doubling, between the 0.71 of a root-n term and the 0.5 of an n term, because the order one over n part is still large here. The bootstrap-t shortfall is 0.031, 0.016, 0.006, and 0.003: three to eight times smaller and falling at least as fast as one over n. At the two largest sizes it is within a few Monte Carlo standard errors of zero. Next we turn to tests.

# Exact tests and efficiency

Note:
This section states randomisation tests as exact conditional tests, computes how they fail under unequal variances and how to repair them, and proves the Hodges-Lehmann bound.

## Randomisation as conditioning

### An exact conditional test {#conditional video=conditional book=s-randomisation-tests-as-exact-conditional-tests}

**Theorem.** Under the sharp null, the responses are exchangeable under the group $G$ of relabellings. Conditional on the unordered multiset of values, every assignment in $G$ is equally likely, and

$$P_{H_0}(p \le \alpha) \le \alpha \qquad \text{for every } n, \text{ exactly}$$

The multiset is sufficient for the null model of pure exchangeability.

Note:
The step carrying the proof is the conditioning. Once you fix which n values were observed at all, the null model says nothing distinguishes one assignment of those values to groups from another. A uniform distribution over a finite set gives exact tail probabilities by counting. That is why the guarantee holds at every sample size. But it is a statement about the sharp null, and the next slide shows what happens under the weaker null of equal means.

### Behrens-Fisher: the limiting size {#behrens-fisher video=behrens-fisher book=d-the-behrens-fisher-failure-computed-and-the-studentised-repair}

Equal means, variances $\sigma_1^2, \sigma_2^2$, $n_1/n \to \rho$, $T = \sqrt n(\bar X - \bar Y)$. By Hoeffding's combinatorial CLT, the size tends to $2[1 - \Phi(z_{\alpha/2}\sqrt r)]$ with

$$r = \frac{v_{\text{perm}}}{v_{\text{true}}} = \frac{\rho\sigma_1^2 + (1-\rho)\sigma_2^2}{(1-\rho)\sigma_1^2 + \rho\sigma_2^2}$$

- $r = 1$ exactly when $\rho = \tfrac12$ or $\sigma_1 = \sigma_2$

Note:
The true variance of T is sigma one squared over rho plus sigma two squared over one minus rho. The permutation distribution pools the two groups, so its variance uses the pooled variance in place of each group's own. The ratio r decides the size. With balanced groups the unstudentised permutation test is asymptotically valid whatever the variances. Otherwise it is not, and the next chart shows how far it drifts.

### Size against group balance {#size-chart book=d-the-behrens-fisher-failure-computed-and-the-studentised-repair}

Limiting size at nominal 0.05, with $\sigma_1^2 = 16$, $\sigma_2^2 = 1$:

```mermaid
xychart-beta
  title "Limiting size of the unstudentised permutation test"
  x-axis "ρ = n₁/n" [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
  y-axis "Size" 0 --> 0.45
  line [0.416, 0.277, 0.175, 0.101, 0.05, 0.019, 0.005, 0.0004, 0.0]
```

At $\rho = 0.2$: $r = 4/13$, size $\approx 0.277$; simulation at $n_1 = 10$, $n_2 = 40$ gave 0.305.

Note:
When the small group has the large variance, the test rejects far too often: 28% in the limit at rho 0.2, and 30.5% in a finite simulation. When the large group has the large variance, at rho 0.8, r is 13 over 4 and the size collapses to about 0.0004, so the test throws away power. Only the balanced design sits at 0.05. Next, the repair.

### The studentised repair {#studentised-repair book=d-the-behrens-fisher-failure-computed-and-the-studentised-repair}

Chung and Romano (2013): permute the Welch statistic

$$\frac{\sqrt n(\bar X - \bar Y)}{\left(S_1^2\, n/n_1 + S_2^2\, n/n_2\right)^{1/2}}$$

- Its permutation law tends to $N(0, 1)$ whatever the variances
- Exact under the sharp null; asymptotically valid under equal means
- Same 4,000 datasets: rejection rate **5.5%**

> [!KEY]
> Permute an asymptotically pivotal statistic: exactness from the permutation, robustness from the studentisation.

Note:
This is a pattern worth remembering at work. The permutation gives exactness when the sharp null holds. Studentising makes the permutation distribution converge to the right limit when only the weak null holds. You get both guarantees for the price of dividing by a standard error. The same idea extends to medians and other parameters. Next, how much rank tests cost.

## Efficiency of rank tests

### Pitman efficacy {#pitman video=pitman book=s-efficiency-of-rank-tests}

Pitman ARE of test 2 against test 1: $\lim n_1/n_2$ for equal power against $\Delta_n = h/\sqrt n$. Below 1, test 2 needs more data.

In the shift model, $U/(n_1 n_2)$ estimates $P(X < Y)$, with derivative $\int f^2$ at $\Delta = 0$ and null variance $\approx (1/n_1 + 1/n_2)/12$:

$$\operatorname{ARE}(W, t) = 12\sigma^2\left(\int f^2\right)^2$$

Note:
The efficacy of a test is the squared ratio of the derivative of its mean to its null standard deviation, per root n. The mean difference has derivative 1 and variance sigma squared times one over n one plus one over n two. The Mann-Whitney fraction has derivative integral of f squared and variance about one twelfth of the same factor. The factor cancels. The result is invariant to location and scale, so it depends only on the shape of f. At the normal it equals 3 over pi.

### The ARE across populations {#are-chart book=d-efficacy-the-normal-theory-constant-and-the-0-864-bound-proved}

$12\sigma^2(\int f^2)^2$, by numerical integration:

```mermaid
xychart-beta
  title "ARE of Wilcoxon relative to t"
  x-axis "Population" ["Parabolic", "Normal", "Uniform", "Logistic", "t5", "Laplace", "t3"]
  y-axis "ARE" 0 --> 2
  bar [0.864, 0.955, 1.0, 1.097, 1.241, 1.5, 1.900]
```

Normal: $3/\pi \approx 0.955$. Logistic: $\pi^2/9 \approx 1.097$.

Note:
Read left to right. The worst case is not the uniform but a parabolic density, at 0.864. The normal, the t test's home ground, costs under 5%. From the logistic onwards the rank test wins, and by the t with three degrees of freedom it needs barely half the data. Along t with nu degrees of freedom as nu falls to 2, the variance blows up while the integral of f squared stays bounded, so there is no upper limit. Next, the proof that 0.864 is the floor.

### Theorem: Hodges and Lehmann, 1956 {#hodges-lehmann video=hodges-lehmann book=d-efficacy-the-normal-theory-constant-and-the-0-864-bound-proved}

For every density with finite variance, $12\sigma^2(\int f^2)^2 \ge 108/125$, with equality only for $g(x) = \tfrac34(1-x^2)$ on $[-1, 1]$ up to location and scale.

*Proof.* Take mean 0, variance $\tfrac15$. Then $\int fg \ge \tfrac34\int f(1 - x^2) = \tfrac35$ and $\int g^2 = \tfrac35$. Cauchy-Schwarz:

$$\int f^2 \ge \frac{(3/5)^2}{3/5} = \frac35, \qquad 12\cdot\frac15\cdot\frac{9}{25} = \frac{108}{125}$$

Note:
The first inequality holds because g is at least three quarters of one minus x squared everywhere, with equality on the interval, and f is non-negative. The second is a direct integral. Equality forces f to vanish outside the interval and to be proportional to g, so f equals g. The proof is short because the extremal density is guessed correctly. Chernoff and Savage add that normal-scores tests have efficiency at least 1 against t for every F. That brings us to the summary.

# Summary

Note:
We close with the theorems to keep, a table of conditions and failures, a decision guide, and the handover to the research session and the next chapter.

### Key ideas {#key-ideas video=where-next book=s-stepping-up}

- Hadamard differentiability of $T$ at $F$ makes the bootstrap consistent; the maximum fails it
- For the mean, finite variance suffices; without it the bootstrap can fail
- Bootstrap-$t$ and BCa are second-order accurate in each tail; percentile is first-order
- Randomisation tests are exact conditional tests under the sharp null
- Wilcoxon against $t$: ARE at least 0.864, unbounded above

Note:
Five theorems, each with its failure. Consistency needs a derivative, and the maximum and infinite variance break it. Accuracy needs the skewness term, which only studentised and BCa intervals estimate. Exactness needs the sharp null, and unequal variances break it unless you studentise. Rank tests cost at most 13.6% and can save without limit.

### Conditions and failures {#formulas-summary book=s-stepping-up}

The following table pairs each guarantee with what breaks it:

| Guarantee | Condition | Counterexample | Repair |
|---|---|---|---|
| Bootstrap consistency | $T$ Hadamard differentiable | Uniform maximum | $m$-out-of-$n$, subsampling |
| Mean bootstrap | $\mathbb{E}X^2 < \infty$ | Stable, $\alpha \in (1,2)$ | $m/n \to 0$ |
| $O(n^{-1})$ one-sided | Studentised pivot or BCa | Percentile interval | Bootstrap-$t$ |
| Exact level | Sharp null | Unequal variances | Permute Welch |
| Independence | i.i.d. data | Time series | Block bootstrap |

Note:
This table is the session on one slide. Each row is a theorem's condition, the standard example that violates it, and the fix. When you use these methods at work, run down the condition column before you trust an output.

### Which tool when? {#which-tool}

```mermaid
flowchart TD
  Q["Goal?"] -->|Test, randomised design| S["Variances may differ?"]
  S -->|No| P["Permutation test, rank test if tails heavy"]
  S -->|Yes| W["Permute a studentised statistic"]
  Q -->|Interval| D["Smooth functional, finite variance, independent?"]
  D -->|Yes| BT["Bootstrap-t or BCa"]
  D -->|"Non-smooth or heavy tails"| SS["Subsampling or m-out-of-n"]
  D -->|Dependent| BB["Block bootstrap"]
```

Note:
A decision guide. For tests under randomisation, permute, studentise when variances may differ, and prefer ranks under heavy tails, since the worst-case cost is small. For intervals, check smoothness, moments, and independence, use bootstrap-t or BCa when they hold, and reach for subsampling or blocks when they do not.

### What comes next {#whats-next video=where-next book=s-stepping-up}

- The research session: conformal prediction under approximate exchangeability, and bootstraps in high dimension
- Every guarantee today still rested on a model you chose
- Next chapter: **model selection and regularisation**, where choosing a model on the data that fitted it is how you fool yourself

Note:
The research session asks what distribution-free guarantees survive when calibration and test data are only approximately exchangeable, the question behind conformal prediction, and what the bootstrap delivers when dimension grows with sample size. The next chapter confronts the choice we never escaped today: the model itself. Choosing it on the same data that fitted it is how you fool yourself, and resampling returns there as cross-validation.
