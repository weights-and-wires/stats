---
title: Optimal tests, made exact
subtitle: Among all tests with the same error rate, which one is the most powerful?
notes: |
  The undergraduate tier proved the Neyman-Pearson lemma in its easy case and stated the rest. Today we make every claim exact, show precisely where exact optimality ends, and derive the three statistics practice relies on after that point.
---

# Introduction

Exact optimality, its limits, and what replaces it.

Note:
This section takes stock of what was proved, what was only stated, and the route through the gaps.

### Where the undergraduate story stopped {#where-it-stops video=where-it-stops book=s-what-you-already-know}

Four gaps remain:

- **Discrete data:** a threshold with size exactly α may not exist
- **One-sided optimality** was stated, not proved
- **Two-sided alternatives** defeat the programme; we need to see why, and how to repair it
- Once no test is best, we need the **likelihood ratio, Wald, and score** statistics and their conditions

Note:
Frame the talk around these four gaps. Each becomes a section. The audience here will be comfortable with measure-theoretic statements, so we state theorems precisely and prove the short ones in full. The longer constructions get a proof idea and a reference to Lehmann and Romano.

### What you already know {#already-know book=s-what-you-already-know}

- Neyman-Pearson for simple $H_0: \theta = \theta_0$ against $H_1: \theta = \theta_1$, by a pointwise argument
- Monotone likelihood ratio: $L(\theta_2 \mid x)/L(\theta_1 \mid x)$ non-decreasing in $T(x)$ for $\theta_2 > \theta_1$
- The generalised ratio $\lambda(x)$ and Wilks' $\chi^2$ limit for $-2\log\lambda(X)$
- The power function $\beta(\theta) = \mathbb{E}_\theta[\phi(X)]$ describes a test completely
- Unbiased, similar, and invariant tests restrict the competition when no test dominates

Note:
Treat a test as a function phi from the sample space to the unit interval, read as the probability of rejecting at x. That convention is what makes randomised tests natural and what makes the generalised lemma work later. The last bullet names the three restrictions we will use; unbiasedness and invariance both appear in the two-sided section.

### The road ahead {#roadmap}

The talk moves from exact results to approximate ones.

```mermaid
flowchart LR
  A["Exact Neyman-Pearson"] --> B["Karlin-Rubin"]
  B --> C["Two-sided: UMPU and invariance"]
  C --> D["Asymptotic trio"]
  D --> E["Where conditions bite"]
```

Note:
First the full Neyman-Pearson lemma with randomisation and uniqueness. Then Karlin-Rubin, proved through a corollary of uniqueness. Then the two-sided problem, why it has no uniformly most powerful test, and two ways to narrow the class. Then the trio of asymptotic statistics. Finally, the regularity conditions and four concrete failures.

# Exact Neyman-Pearson

Note:
This section removes the hidden assumption from the undergraduate proof and states the lemma in full, with existence, sufficiency, and necessity.

### The randomised test {#randomised-np video=randomised-np book=s-exact-optimality-with-randomised-tests}

For discrete data $\Lambda(X)$ jumps, so randomise on the boundary:

$$\phi^*(x) = \begin{cases} 1 & \Lambda(x) > k \\ \gamma & \Lambda(x) = k \\ 0 & \Lambda(x) < k \end{cases}$$

- Choose $k$ and $\gamma \in [0,1]$ so that $\mathbb{E}_{\theta_0}[\phi^*(X)] = \alpha$ exactly
- Randomising moves the size continuously between neighbouring non-randomised tests

Note:
The undergraduate proof assumed a k with size exactly α. For a binomial or Poisson model, the null distribution of the ratio has atoms, and plain thresholds skip over α. Rejecting with probability gamma on the atom at k fills the gap. With that device the lemma holds without qualification.

### A Poisson example: 2 against 4 {#poisson-randomised video=randomised-np book=s-exact-optimality-with-randomised-tests}

One observation; the ratio $2^x e^{-2}$ increases in $x$.

```mermaid
xychart-beta
  title "Poisson(2) bars vs Poisson(4) line"
  x-axis "x" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
  y-axis "P(X = x)" 0 --> 0.3
  bar [0.135, 0.271, 0.271, 0.18, 0.09, 0.036, 0.012, 0.003, 0.001, 0.0, 0.0]
  line [0.018, 0.073, 0.147, 0.195, 0.195, 0.156, 0.104, 0.06, 0.03, 0.013, 0.005]
```

Reject for $x \ge 6$; at $x = 5$ reject with $\gamma = 0.926$.

Note:
Under rate 2, the probability of six or more is 0.0166 and the probability of exactly five is 0.0361. So gamma is 0.05 minus 0.0166, divided by 0.0361, which is 0.926. The size is exactly 5%, and the power against rate 4 is 0.36. Keep this test in mind; its power function appears in the Karlin-Rubin section.

### The lemma in three parts {#np-three-parts book=d-the-neyman-pearson-lemma-all-three-parts}

With densities $p_0, p_1$ with respect to $\mu = P_0 + P_1$, and $\alpha \in (0,1)$:

1. **Existence.** Some $k \ge 0$, $\gamma \in [0,1]$ give $\phi^* = \mathbf 1\{p_1 > kp_0\} + \gamma\,\mathbf 1\{p_1 = kp_0\}$ size α
2. **Sufficiency.** Any test equal to 1 on $\{p_1 > kp_0\}$, 0 on $\{p_1 < kp_0\}$, with size α, is most powerful
3. **Necessity.** A most powerful level-α test equals $\phi^*$ almost everywhere off $\{p_1 = kp_0\}$, and has size α when $k > 0$

Note:
Dominating by the sum of the two measures means densities always exist, with no assumption at all. Existence is the randomisation claim. Sufficiency is the undergraduate proof. Necessity is new, and it is the part that does real work: it says the most powerful test is essentially unique. We use it twice later, for monotone power and for the Cauchy counterexample.

### Proofs in brief {#np-proofs book=d-the-neyman-pearson-lemma-all-three-parts}

- **Existence:** $G(t) = P_0(\Lambda > t)$ is right-continuous and non-increasing; pick $k$ with $G(k) \le \alpha \le G(k^-)$ and $\gamma = (\alpha - G(k))/P_0(\Lambda = k)$
- **Sufficiency and necessity:** integrate $(\phi^* - \psi)(p_1 - kp_0) \ge 0$; a non-negative function with non-positive integral is zero a.e.

> [!QUESTION] Does uniqueness fail anywhere that matters?
> Only on the boundary set $\{\Lambda = k\}$. Any split of rejection probability there with the right total is equally most powerful.

Note:
Existence is a statement about a distribution function: somewhere it steps over α, and gamma interpolates the step. Necessity takes the same integrand as sufficiency. If a competitor is also most powerful, the integral is zero, so the non-negative integrand vanishes almost everywhere. A corollary: a most powerful test has power at least α, with equality only if the two distributions coincide. That corollary drives the next section.

# Karlin-Rubin

Note:
This section turns one-pair optimality into optimality against a whole one-sided range, and proves the size control the undergraduate tier waved through.

### The theorem {#karlin-rubin video=karlin-rubin book=s-karlin-rubin-and-uniformly-most-powerful-one-sided-tests}

**Karlin-Rubin.** If $\{f_\theta\}$ has a monotone likelihood ratio in $T(X)$, the test rejecting $H_0: \theta \le \theta_0$ for $T(X) > c$, with $P_{\theta_0}(T(X) > c) = \alpha$, is UMP at level α against $H_1: \theta > \theta_0$.

- Fix $\theta_1 > \theta_0$; Neyman-Pearson says reject for large $L(\theta_1)/L(\theta_0)$
- Monotone ratio: that is rejecting for large $T$
- The cut-off depends on $\theta_0$ only, so one region wins against every $\theta_1$

Note:
The power argument is the undergraduate one. What remains is the composite null: every θ up to theta nought must have rejection probability at most α. That needs the power function to be non-decreasing, and the uniqueness corollary from the last section proves it on the next slide.

### Monotone power, from the corollary {#monotone-power video=monotone-power book=d-monotone-power-and-karlin-rubin-proved}

```mermaid
xychart-beta
  title "Power of the Poisson test of λ ≤ 2"
  x-axis "λ" [0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6]
  y-axis "β(λ)" 0 --> 0.8
  line [0.0, 0.003, 0.018, 0.05, 0.104, 0.177, 0.265, 0.36, 0.455, 0.547, 0.63, 0.703]
```

For $\theta < \theta'$, the test is Neyman-Pearson for that pair at its own size $\beta(\theta)$, so $\beta(\theta') \ge \beta(\theta)$.

Note:
Fix any two parameter values. Monotonicity of the ratio puts the test in Neyman-Pearson form for that pair, at whatever size it has at the smaller value. The corollary says a most powerful test has power at least its size. So power never decreases. The chart shows it for the randomised Poisson test: 0.05 exactly at rate 2, and 0.36 at rate 4.

### The price on the wrong side {#wrong-side book=d-monotone-power-and-karlin-rubin-proved}

Karlin-Rubin also says the test **minimises** $\beta(\theta)$ for every $\theta < \theta_0$, among tests with $\mathbb{E}_{\theta_0}[\psi] = \alpha$.

- Apply the argument to $1 - \phi$, which is Neyman-Pearson at size $1 - \alpha$
- The school tier's power of 0.004 at a mean of 98 kg is this clause

> [!QUESTION] Is the one-sided test merely weak below $\theta_0$, or as weak as possible?
> As weak as possible. Its power below the null is the smallest any size-α test achieves.

Note:
This is the clause that rarely makes it into lecture notes. The one-sided test does not merely lose power on the wrong side; it has the minimum possible rejection probability there. That is the formal content behind "the one-sided test is blind in the direction it gave up", and it sets up the two-sided impossibility.

### Exponential families inherit it {#exponential-families video=exponential-families book=s-karlin-rubin-and-uniformly-most-powerful-one-sided-tests}

For $f_\theta(x) = h(x)\exp\{\eta(\theta)T(x) - A(\theta)\}$ with η increasing:

$$\log\frac{f_{\theta_2}(x)}{f_{\theta_1}(x)} = [\eta(\theta_2) - \eta(\theta_1)]\,T(x) - [A(\theta_2) - A(\theta_1)]$$

- Linear in $T$ with positive slope when $\theta_2 > \theta_1$: a monotone ratio
- Binomial, Poisson, and normal-mean problems get a UMP one-sided test free

Note:
Most textbook problems satisfy the condition automatically. In a one-parameter exponential family the log ratio is linear in the sufficient statistic, and the slope is the difference of natural parameters. If the natural parameter increases in θ, the slope is positive, and Karlin-Rubin applies. That is why the binomial, Poisson, and normal-mean one-sided tests are optimal.

# Two-sided alternatives

Note:
This section shows why no uniformly most powerful two-sided test exists in an exponential family, and two ways to restore an optimum by narrowing the competition.

### No UMP two-sided test {#no-ump-two-sided video=no-ump-two-sided book=s-why-two-sided-alternatives-have-no-uniformly-most-powerful-test}

```mermaid
xychart-beta
  title "Normal mean: upper, lower, and equal-tailed tests"
  x-axis "Standardised shift δ" [-3, -2.5, -2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3]
  y-axis "Power" 0 --> 1
  line [0.0, 0.0, 0.0, 0.001, 0.004, 0.016, 0.05, 0.126, 0.259, 0.442, 0.639, 0.804, 0.912]
  line [0.912, 0.804, 0.639, 0.442, 0.259, 0.126, 0.05, 0.016, 0.004, 0.001, 0.0, 0.0, 0.0]
  line [0.851, 0.705, 0.516, 0.323, 0.17, 0.079, 0.05, 0.079, 0.17, 0.323, 0.516, 0.705, 0.851]
```

Each one-sided test is the envelope on its side and minimal on the other.

Note:
The upper test traces the best achievable power for positive shifts, and by the wrong-side clause the worst for negative ones. The lower test mirrors it. No single test reaches the upper envelope on both sides, so no uniformly most powerful test exists. The argument needs the two one-sided tests to differ. For a uniform sample on zero to θ they coincide, and a two-sided UMP test exists.

### Unbiased tests restore an optimum {#umpu video=umpu book=s-why-two-sided-alternatives-have-no-uniformly-most-powerful-test}

A level-α test is **unbiased** if $\beta(\theta) \le \alpha$ on $\Theta_0$ and $\beta(\theta) \ge \alpha$ off it.

- Removes the lopsided one-sided tests from competition
- In a one-parameter exponential family a **UMPU** test exists
- Its power touches α from above at $\theta_0$: $\beta'(\theta_0) = 0$
- Normal mean: symmetric, so UMPU is the equal-tailed $|Z| > z_{\alpha/2}$

> [!QUESTION] Is equal-tailed always the unbiased choice?
> No. For asymmetric problems, such as a variance, the UMPU cut-offs differ from equal tails.

Note:
The repair narrows the class rather than abandoning optimality. An unbiased test never detects a true alternative less often than it falsely flags the null. That rules out the one-sided tests, whose power falls below α on one side. The stationary-point condition is what pins the test down, and the next two slides turn it into cut-offs.

### The generalised Neyman-Pearson lemma {#generalised-np book=d-two-sided-problems-and-the-generalised-lemma}

If $\phi^* = 1$ where $f_{m+1} > \sum_i k_i f_i$, $0$ where $f_{m+1} < \sum_i k_i f_i$, and $\int \phi^* f_i\,d\mu = c_i$ for $i \le m$, then $\phi^*$ maximises $\int \phi f_{m+1}\,d\mu$ under the same constraints.

For an exponential family the two UMPU constraints are

$$\mathbb{E}_{\theta_0}[\phi] = \alpha, \qquad \mathbb{E}_{\theta_0}[\phi\,T] = \alpha\,\mathbb{E}_{\theta_0}[T]$$

Note:
Same pointwise argument, several constraints, and no sign condition on the multipliers because the constraints are equalities. The second constraint is the derivative condition: the derivative of power equals the expectation of phi times T minus its mean. Pick a two-tailed region meeting both constraints. A convex exponential lies above its chord outside the interval and below inside, so the region has Neyman-Pearson form for every alternative at once.

### A case where equal tails are wrong {#variance-umpu book=d-two-sided-problems-and-the-generalised-lemma}

$X_1,\dots,X_{10} \sim N(0, \sigma^2)$, $T = \sum X_i^2/\sigma_0^2 \sim \chi^2_{10}$, α = 0.05. UMPU: $c_1 = 3.516$, $c_2 = 21.729$; equal tails: 3.247, 20.483.

```mermaid
xychart-beta
  title "Power, equal-tailed vs UMPU"
  x-axis "σ² / σ₀²" [0.7, 0.8, 0.9, 0.95, 1, 1.05, 1.1, 1.2, 1.4]
  y-axis "Power" 0.04 --> 0.16
  line [0.0871, 0.0597, 0.0484, 0.0477, 0.05, 0.0551, 0.0628, 0.0853, 0.1529]
  line [0.1109, 0.0747, 0.0558, 0.0514, 0.05, 0.0513, 0.0553, 0.0702, 0.1235]
```

Note:
The identity t times the chi-square-10 density equals 10 times the chi-square-12 density turns the second constraint into a chi-square-12 statement, solved numerically. The equal-tailed curve, the one starting lower at the left, dips below 0.05 slightly under the null: at 0.95 its power is 0.0477. The UMPU curve has its minimum at the null, 0.0514 at 0.95. Same size, different shape, and only one never favours the null when it is false.

### Invariance and the one-sided t test {#invariance book=d-invariance-and-the-t-test}

Normal, both parameters unknown; $H_0: \mu \le 0$ against $\mu > 0$. No UMP test: the best test depends on $\sigma_1$.

- Scaling $x \mapsto cx$ preserves model and hypotheses
- Maximal invariant: $t = \sqrt n\,\bar X/S$, noncentral $t_{n-1}$ with $\delta = \sqrt n\,\mu/\sigma$
- Noncentral $t$ has a monotone ratio in $t$, so Karlin-Rubin gives UMP invariant
- Hunt-Stein: with an amenable group, UMP invariant is also maximin

Note:
Invariance is the second way to narrow the class. Restrict to tests unchanged by rescaling, and every such test is a function of t. The reduced problem has a single parameter, delta, and Karlin-Rubin applies. The same route gives the F test for comparing variances. Invariance is a restriction, not a proof of good behaviour; Hunt-Stein needs amenability, and Stein's example with a non-amenable group shows a non-invariant test can do better.

# The asymptotic trio

Note:
Once composite hypotheses in several dimensions rule out an exact optimum, three statistics built from the log-likelihood supply an approximate one. This section derives them and compares them.

### Three statistics from one log-likelihood {#trio video=trio book=s-the-asymptotic-trio-likelihood-ratio-wald-and-score}

$$\text{LR} = -2\bigl[\ell(\theta_0) - \ell(\hat\theta)\bigr], \quad \text{W} = (\hat\theta - \theta_0)^\top I(\hat\theta)(\hat\theta - \theta_0), \quad \text{S} = \ell'(\theta_0)^\top I(\theta_0)^{-1}\ell'(\theta_0)$$

```mermaid
xychart-beta
  title "Binomial log-likelihood, n = 20, x = 8, relative to peak"
  x-axis "p" [0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7]
  y-axis "ℓ(p) − ℓ(p̂)" -7 --> 0
  line [-6.22, -3.67, -2.09, -1.08, -0.45, -0.11, 0.0, -0.1, -0.4, -0.9, -1.62, -2.58, -3.84]
```

Note:
The peak is at the estimate, 0.4; the null is 0.2. The likelihood ratio is twice the vertical drop from peak to null. Wald is the horizontal distance, squared and scaled by curvature at the estimate. Score is the squared slope at the null, scaled by curvature there. A Taylor expansion about the estimate shows all three are the same quadratic to leading order, so all converge to chi-square with r degrees of freedom.

### Wilks with nuisance parameters {#wilks-nuisance book=d-wilks-theorem-with-nuisance-parameters-proved}

$\theta = (\psi, \eta)$, test $\psi = \psi_0 \in \mathbb{R}^r$. With $\Delta_n = n^{-1/2}\nabla\ell(\theta_0) \xrightarrow{d} N(0, I)$:

$$-2\log\lambda = \Delta_n^\top\bigl(I^{-1} - P\bigr)\Delta_n + o_p(1), \qquad P = \begin{bmatrix} 0 & 0 \\ 0 & I_{\eta\eta}^{-1}\end{bmatrix}$$

- $B = I^{1/2}PI^{1/2}$ is a projection of rank $d - r$, so $\mathrm{Id} - B$ has rank $r$: limit $\chi^2_r$
- Local alternatives give noncentral $\chi^2_r$ with the efficient information for ψ

Note:
The degrees of freedom come from a projection. PIP equals P by direct multiplication, so B is idempotent with trace d minus r. A quadratic form in a standard normal with a rank r projection is chi-square r. Under local alternatives, Le Cam's third lemma shifts the limit to noncentral chi-square. At r equal to 1 and α of 0.05, 80% local power needs noncentrality 7.85.

### Same limit, different answers {#trio-numbers video=trio-numbers book=s-the-asymptotic-trio-likelihood-ratio-wald-and-score}

Binomial, $n = 20$, $x = 8$, $H_0: p = 0.2$; reject above 3.84.

| Statistic | Value | Rejects? |
|---|---|---|
| Likelihood ratio | 4.19 | Yes |
| Wald, probability scale | 3.33 | No |
| Wald, log-odds scale | 4.62 | Yes |
| Score | 5.00 | Yes |

> [!QUESTION] How can one hypothesis give two Wald answers?
> Wald measures distance in the chosen coordinates, and a nonlinear change of coordinates distorts it.

Note:
These agree only in the limit. At n equal to 20, the likelihood ratio rejects and Wald on the probability scale does not. Rewrite p equal to 0.2 as log-odds equal to log of one quarter, the same hypothesis, and Wald becomes 4.62 and rejects. The likelihood ratio depends on θ only through the likelihood, so it is exactly invariant under smooth one-to-one reparameterisation.

### Which one to compute? {#trio-costs book=s-the-asymptotic-trio-likelihood-ratio-wald-and-score}

| Statistic | Needs | Invariant? | Cheap when |
|---|---|---|---|
| Likelihood ratio | Null and full fits | Yes | Both fits are easy |
| Wald | Full fit only | No | The null model is awkward |
| Score | Null fit only | Yes | The alternative is awkward |

> [!QUESTION] Which do regression packages print?
> The $z$ beside each coefficient is Wald; deviance comparisons are likelihood ratio tests.

Note:
In practice the choice is about cost and invariance. The score test is the cheap option for asking whether extra covariates belong in a regression, since it fits only the smaller model. Wald needs only the unrestricted fit, which is why software prints it everywhere. When the three disagree, prefer the likelihood ratio. Beyond first order, its null mean is r times one plus b over n, and the Bartlett correction removes that term.

# Where the conditions bite

Note:
Wilks' theorem needs an interior null, identifiability, and a smooth log-likelihood with non-singular information. Karlin-Rubin needs a monotone ratio. This section breaks each condition in turn.

### The null on the boundary {#boundary video=boundary book=s-where-the-conditions-bite}

- Normal mean known to be $\ge 0$, tested at 0: half the time $\hat\mu = 0$
- Limit: $\tfrac12\chi^2_0 + \tfrac12\chi^2_1$; the $\chi^2_1$ cut-off gives size 0.025, not 0.05
- Chernoff (1954): with cone-shaped spaces, the limit is a difference of squared distances to cones
- Orthant vertex with diagonal $I$: binomial mixture of $\chi^2_0,\dots,\chi^2_d$

> [!QUESTION] Where does this bite in practice?
> Testing a variance component in a mixed model. The plain $\chi^2_1$ p-value is conservative.

Note:
When theta nought sits on the boundary, the unrestricted estimate is pushed against it a large fraction of the time. The statistic gets an atom at zero. For a single variance component, the limit is close to an equal mixture of a point mass at zero and chi-square one, as Pinheiro and Bates documented. The projection proof is the special case of Chernoff's result in which both cones are linear subspaces.

### No monotone ratio: the Cauchy family {#cauchy video=cauchy-hauck-donner book=d-counterexamples-condition-by-condition}

- Best region against $\theta_1 = 1$: an interval around 1.618; against $\theta_1 = 2$: around 2.414
- Necessity in Neyman-Pearson: a UMP test would equal both a.e., which is impossible
- Fallback: the **locally most powerful** test, maximising $\beta'(\theta_0)$
- It rejects for a large score, $2x/(1+x^2)$, largest at $x = 1$

> [!TIP]
> Uniqueness turns "the best regions differ" into "no best test exists".

Note:
The Cauchy ratio rises to a peak and falls back towards one, so the best region moves with the alternative. The uniqueness clause makes this rigorous. The locally most powerful test is the Neyman-Pearson argument applied to the derivative of power. Even it rejects on a bounded interval around 1 and ignores very large observations, because heavy tails make them plausible under every θ.

### The Hauck-Donner effect {#hauck-donner video=cauchy-hauck-donner book=d-counterexamples-condition-by-condition}

$X \sim \text{Bin}(50, p)$, $H_0: p = 0.5$ on the logit scale; $W = n\hat p(1-\hat p)\,\hat\eta^{\,2}$.

```mermaid
xychart-beta
  title "Wald vs likelihood ratio as x grows"
  x-axis "x" [30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49]
  y-axis "Statistic" 0 --> 60
  line [1.97, 2.82, 3.81, 4.94, 6.18, 7.54, 8.99, 10.52, 12.12, 13.74, 15.37, 16.97, 18.48, 19.84, 20.96, 21.73, 21.95, 21.35, 19.39, 14.84]
  line [2.01, 2.91, 3.97, 5.21, 6.63, 8.23, 10.02, 12.01, 14.21, 16.62, 19.27, 22.18, 25.35, 28.82, 32.62, 36.81, 41.44, 46.62, 52.52, 59.51]
```

Note:
The likelihood ratio climbs steadily. Wald peaks at x equal to 46, at 21.95, and then falls, because the estimated information shrinks faster than the squared distance grows. At x equal to 50 it is undefined. At α of 0.05 no power is lost here, but at a cut-off of 19.5 the rejection set is 43 to 47, and power falls from 0.77 at p of 0.9 to 0.01 at p of 0.99.

### Non-identifiability under the null {#mixture book=d-counterexamples-condition-by-condition}

Test $N(0,1)$ against $(1-\pi)N(0,1) + \pi N(\nu,1)$; $H_0: \pi = 0$.

- Under $H_0$, ν has no meaning: the information matrix is singular
- The statistic is a supremum over ν of a squared Gaussian process
- With ν unrestricted it grows like $\log\log n$; no $\chi^2$ limit exists
- Restricting ν to a compact set gives a limit that depends on the set

> [!WARNING]
> "How many components?" is not a Wilks problem. Calibrate it by simulation or a bootstrap.

Note:
This is the most common failure in applied work: testing the number of components in a mixture. With no fixed point to expand about, the Taylor argument has nothing to stand on. Hartigan conjectured the log log n rate, Bickel and Chernoff established it, and Liu and Shao gave a Gumbel-type limit after centring.

# Summary

Note:
We close with the results to keep, a formula sheet, a decision guide, and the handover to the next chapter.

### Key ideas {#key-ideas video=where-next book=s-stepping-up}

- Randomising on the boundary makes Neyman-Pearson exact; the MP test is essentially unique
- Karlin-Rubin: monotone ratio gives a UMP one-sided test with monotone power
- Two-sided: no UMP test; UMPU and invariance restore an optimum in a smaller class
- LR, Wald, and score share a $\chi^2_r$ limit but differ at finite $n$; only Wald is not invariant
- Wilks fails on boundaries and under non-identifiability; Wald also suffers the Hauck-Donner effect

Note:
Five results. Uniqueness is the quiet workhorse: it proves monotone power and kills the Cauchy UMP. Unbiasedness and invariance are the two ways to rescue optimality when the full class has no winner. And the trio is what you compute in practice, with the likelihood ratio as the safest default.

### Formulas to remember {#formulas-summary book=s-stepping-up}

$$\phi^* = \mathbf 1\{\Lambda > k\} + \gamma\,\mathbf 1\{\Lambda = k\}, \qquad \mathbb{E}_{\theta_0}[\phi] = \alpha,\ \ \mathbb{E}_{\theta_0}[\phi T] = \alpha\,\mathbb{E}_{\theta_0}[T]$$

| Statistic | Formula | Limit under $H_0$ |
|---|---|---|
| LR | $-2[\ell(\theta_0) - \ell(\hat\theta)]$ | $\chi^2_r$ |
| Wald | $(\hat\theta - \theta_0)^\top I(\hat\theta)(\hat\theta - \theta_0)$ | $\chi^2_r$ |
| Score | $\ell'(\theta_0)^\top I(\theta_0)^{-1}\ell'(\theta_0)$ | $\chi^2_r$ |

Note:
The randomised Neyman-Pearson test, the two UMPU constraints, and the trio. All three limits are the same chi-square with r degrees of freedom, under the regularity conditions. Their finite-sample behaviour, invariance, and cost differ, which is what the previous section was about.

### Which tool when? {#which-tool}

```mermaid
flowchart TD
  A["Simple vs simple?"] -->|Yes| NP["Randomised NP test"]
  A -->|No| B["One-sided, monotone ratio?"]
  B -->|Yes| KR["Karlin-Rubin UMP"]
  B -->|No| C["Two-sided, exponential family?"]
  C -->|Yes| U["UMPU test"]
  C -->|No| T["LR, Wald, or score"]
  T --> R["Check interior, identifiability, smoothness"]
```

Note:
Walk down the tree. Exact optimum where one exists: Neyman-Pearson, then Karlin-Rubin, then UMPU or invariant tests. Otherwise the trio, with the likelihood ratio as default. And before trusting a chi-square p-value, check the three conditions that the last section broke.

### What comes next {#whats-next video=where-next book=s-stepping-up}

- Every optimal test here compared a parameter with inequalities, or moved it smoothly
- The research tier drops that assumption: computational limits, adversaries, and sequential peeking
- Next chapter: data that arrive as **counts in categories**

Note:
All of today's theory assumed a parameter you can slide continuously. A great deal of real data arrives as counts in categories, and the next chapter picks up there. You will recognise Pearson's chi-square as a score statistic and the G-squared statistic as its likelihood ratio twin.
