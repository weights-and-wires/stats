---
title: Large samples
subtitle: Modes of convergence, sharp limit theorems, and a rate
notes: |
  The undergraduate proofs were correct, but each one leaned on a
  convenience. Today we find the boundary of what is actually true: four
  modes of convergence, a strong law from a finite mean alone, a central
  limit theorem for unlike terms, and a rate for the normal approximation.
---

# Introduction

From working proofs to the general theory.

Note:
We name the conveniences the earlier proofs used, recall the toolkit,
and lay out the route to the sharp versions of both theorems.

### The conveniences {#conveniences video=conveniences book=s-what-you-already-know}

The undergraduate proofs were correct but not sharp:

- Weak law via Chebyshev: needed a **finite variance**
- Central limit theorem: needed **identical** terms and a **moment-generating function**
- Delta method: needed $g'(\theta) \ne 0$
- No rate: "large enough $n$" was never quantified

> [!QUESTION] If the proofs are correct, why redo them?
> They prove sufficient conditions. At work you need to know which conditions are necessary, so you know when a method truly fails.

Note:
Each convenience made a proof tractable, but none traces the line between
true and false. Real data break them: regression designs are not
identically distributed, heavy tails lack moment-generating functions,
and every analyst wants to know how large n must be. Today removes each
convenience in turn. Here is what we take as given.

### What you already know {#toolkit book=s-what-you-already-know}

- $\bar X_n \xrightarrow{p} \mu$ under finite variance, by Chebyshev
- $\sqrt n(\bar X_n - \mu)/\sigma \xrightarrow{d} N(0,1)$ when the moment-generating function exists
- In probability implies in distribution, not conversely
- Slutsky's theorem and the first-order delta method
- $\varphi_X(t) = \mathbb{E}[e^{itX}]$ exists for **every** distribution

Note:
The last line is the quiet hero of the chapter. A characteristic function
always exists, because the integrand has modulus one. Replacing
moment-generating functions with characteristic functions is what lets
the central limit theorem drop its extra assumption. Here is the route.

### Roadmap {#roadmap}

The deck moves from definitions to sharp theorems to where they fail.

```mermaid
flowchart LR
  A["Modes of convergence"] --> B["Strong law"]
  A --> C["Lindeberg-Feller"]
  C --> D["Continuous mapping and second-order delta"]
  D --> E["Berry-Esseen and stable limits"]
  B --> F["Summary"]
  E --> F
```

Note:
We start by adding two modes of convergence to the two you know. The
strongest one gives a strong law. Then we generalise the central limit
theorem to unlike terms, close two gaps in the delta-method toolkit, and
finish with a rate and with what replaces the normal when variance is
infinite.

# Modes of convergence

Four notions, and which way the arrows run.

Note:
Four notions of convergence are in circulation, and they are not
equivalent. We define them, draw the implications, and break every
reverse arrow with a counterexample.

### Four definitions {#modes video=modes book=s-modes-of-convergence}

- **Almost surely:** $P(\lim_{n\to\infty} X_n = X) = 1$
- **In probability:** $P(|X_n - X| > \varepsilon) \to 0$ for every $\varepsilon > 0$
- **In $L^p$**, $p \ge 1$: $\mathbb{E}|X_n - X|^p \to 0$
- **In distribution:** $F_n(x) \to F(x)$ at every continuity point of $F$

Note:
Almost sure convergence is about paths: for almost every outcome, the
ordinary sequence of numbers converges. Convergence in probability is
about each time separately. L p convergence is about expected error.
Convergence in distribution only sees the distribution functions. The
next slide shows how they relate.

### The implications {#implications video=modes book=s-modes-of-convergence}

The arrows run one way only.

```mermaid
flowchart LR
  AS["Almost surely"] --> P["In probability"]
  LP["In Lᵖ"] -->|Markov| P
  P --> D["In distribution"]
  D -->|"limit is a constant"| P
```

- No other reverse arrow holds in general

Note:
Almost sure convergence implies convergence in probability. L p
convergence implies it too, by Markov's inequality applied to the p-th
power of the gap. Convergence in probability implies convergence in
distribution. The one converse worth naming: convergence in distribution
to a constant promotes to convergence in probability. Now we break the
other arrows.

### In probability, nowhere almost surely {#sweeping video=sweeping book=s-modes-of-convergence}

On $[0,1]$ with Lebesgue measure, let $X_n = \mathbb{1}_{A_n}$ with intervals sweeping across:

$$A_1 = [0,1],\ A_2 = [0,\tfrac12],\ A_3 = [\tfrac12,1],\ A_4 = [0,\tfrac13], \dots$$

- Lengths shrink to 0, so $X_n \xrightarrow{p} 0$
- Every sweep covers each $\omega$ at least once, so $X_n(\omega) = 1$ infinitely often
- $X_n(\omega)$ converges at **no** $\omega$

Note:
The intervals sweep across the unit interval in halves, then thirds,
then quarters. At any fixed time the chance of being in the current
interval is small and shrinking, which is convergence in probability. But
follow one outcome, and every sweep hits it at least once, so the sequence keeps
returning to one forever. Next, the gap between probability and mean.

### In probability, not in mean {#not-l1 video=not-l1 book=s-modes-of-convergence}

Let $X_n = n$ with probability $1/n$, and 0 otherwise.

- $P(|X_n| > \varepsilon) \le 1/n \to 0$, so $X_n \xrightarrow{p} 0$
- $\mathbb{E}|X_n| = n \cdot (1/n) = 1$ for every $n$

> [!QUESTION] Why does this matter in practice?
> A consistent estimator can keep a non-vanishing expected error. Rare, huge mistakes are invisible to convergence in probability.

Note:
A rare value that grows as fast as it gets rarer keeps the mean pinned at
one. This is the pattern behind estimators that are consistent but whose
mean squared error does not shrink: almost always close, occasionally
catastrophically wrong. Convergence in probability alone cannot see that.
With the modes in place, we revisit the law of large numbers.

# Laws of large numbers

A strong law from a finite mean.

Note:
The weak law needed a finite variance because of the proof, not because
of the truth. Here is the sharp statement, a proof under stronger
assumptions, and the converse.

### Kolmogorov's strong law {#strong-law video=strong-law book=s-kolmogorov-s-strong-law-of-large-numbers}

**Theorem.** For i.i.d. $X_1, X_2, \dots$, $\bar X_n \to \mu$ almost surely for some finite $\mu$ if and only if $\mathbb{E}|X_1| < \infty$, and then $\mu = \mathbb{E}[X_1]$.

- Proof: truncate, apply Kolmogorov's maximal inequality, finish with Kronecker's lemma
- Pareto with finite mean, infinite variance: running means still settle

> [!QUESTION] How can a stronger conclusion need a weaker hypothesis?
> Chebyshev was the most elementary tool, not the tightest. The gap was in that proof.

Note:
This is the surprise of the section. The conclusion is almost sure rather
than in probability, and the hypothesis is a finite mean rather than a
finite variance. A Pareto population with mean 2.25 and infinite variance
shows it: each running mean wanders, then settles. The full proof is
technical, so next we prove a version under four moments.

### A four-moment proof {#four-moment book=d-the-strong-law-a-four-moment-proof-and-the-converse}

With $Y_i = X_i - \mu$ and $\mathbb{E}[X_1^4] < \infty$, terms with a lone index vanish:

$$\mathbb E\Bigl[\Bigl(\sum_{i=1}^n Y_i\Bigr)^4\Bigr] = n\,\mathbb E[Y^4] + 3n(n-1)\sigma^4 \le Cn^2$$

- Markov: $P(|\bar Y_n| > \varepsilon) \le C/(n^2\varepsilon^4)$, summable
- First Borel-Cantelli: $|\bar Y_n| > \varepsilon$ only finitely often
- Intersect over $\varepsilon = 1/m$: $\bar Y_n \to 0$ almost surely $\blacksquare$

Note:
Expand the fourth power. Any term with an index appearing exactly once has
expectation zero, leaving n fourth moments and 3n times n minus 1 products
of variances. The bound is order n squared, so Markov's inequality gives
a summable tail, and Borel-Cantelli turns summable into finitely often.
Etemadi's proof reaches the sharp finite-mean condition. Next, why the
finite mean is necessary.

### The converse {#converse book=d-the-strong-law-a-four-moment-proof-and-the-converse}

Suppose $\mathbb{E}|X_1| = \infty$.

- Then $\sum_n P(|X_n| > n) = \infty$
- Second Borel-Cantelli: $|X_n| > n$ infinitely often
- But if $\bar X_n \to c$, then $X_n/n = \bar X_n - \tfrac{n-1}{n}\bar X_{n-1} \to 0$
- Contradiction: the mean cannot converge

Note:
The tail-sum formula for the expectation shows the series of
probabilities diverges. The events are independent, so the second
Borel-Cantelli lemma says huge observations keep arriving. Yet if the
mean converged, each later observation divided by n would have to vanish.
That proves the "only if" half. Can the weak law hold without the strong
law?

### Weak without strong {#weak-not-strong book=d-the-strong-law-a-four-moment-proof-and-the-converse}

Symmetric $X$ with $P(|X| > x) = e/(x\log x)$ for $x \ge e$:

- $\mathbb{E}|X| = \infty$, so no almost sure convergence
- $xP(|X| > x) = e/\log x \to 0$: Feller's condition gives $\bar X_n \xrightarrow{p} 0$
- Yet $\limsup_n |\bar X_n| = \infty$ almost surely

> [!KEY]
> Weak law: close at each large time. Strong law: eventually always close.

Note:
This symmetric version of a Durrett exercise separates the two laws. At
each large n the sample mean is near zero with high probability. Yet
along almost every path it makes excursions of unbounded size, because
observations larger than any multiple of n keep arriving. That is the
difference between "at each time" and "eventually always". Next, the
central limit theorem without identical terms.

# The Lindeberg-Feller theorem

Unlike terms, and the condition that no term dominates.

Note:
Regression designs, stratified samples, and record counts all produce
sums of terms that are not identically distributed. The Lindeberg-Feller
theorem handles them.

### Setup and condition {#lindeberg video=lindeberg book=s-the-lindeberg-feller-central-limit-theorem}

For each $n$: independent $X_{n,1}, \dots, X_{n,n}$, mean 0, variances $\sigma_{n,i}^2$, total $s_n^2 = \sum_i \sigma_{n,i}^2$.

**Lindeberg condition.** For every $\varepsilon > 0$:

$$\frac{1}{s_n^2}\sum_{i=1}^{n} \mathbb{E}\Bigl[X_{n,i}^2 \, \mathbb{1}\{|X_{n,i}| > \varepsilon s_n\}\Bigr] \to 0$$

**Theorem.** Then $s_n^{-1}\sum_i X_{n,i} \xrightarrow{d} N(0,1)$.

Note:
The terms may differ from one another and may change with n. The
condition looks at each term's variance carried on the event where that
term is large compared with the whole sum's scale, and asks that this
share vanishes. Under it, the standardised sum is asymptotically normal.
What does the condition rule out?

### What the condition means {#lindeberg-meaning video=lindeberg book=s-the-lindeberg-feller-central-limit-theorem}

- Fails when one term carries a fixed share of $s_n^2$ with a non-normal shape
- i.i.d. case: holds from finite variance alone, by dominated convergence
- Proof by characteristic functions: no moment-generating function needed
- Feller's converse: necessary once $\max_i \sigma_{n,i}^2/s_n^2 \to 0$

> [!QUESTION] Is Lindeberg necessary?
> Only when every term is negligible. A dominant term that is itself normal still gives a normal limit.

Note:
The condition is exactly "no single term determines the shape". In the
classical case every term is a standardised observation, and dominated
convergence gives the condition from a finite variance alone. Feller's
converse says that under asymptotic negligibility, the condition is also
necessary. Next, the cleanest proof of the theorem.

### The replacement proof {#replacement book=d-the-lindeberg-replacement-proof}

Swap each $X_{n,i}$ for a Gaussian with the same variance, one at a time.

```mermaid
flowchart LR
  S["All X: the sum S"] --> H1["Swap term 1"]
  H1 --> H2["Swap term 2"]
  H2 --> H3["..."]
  H3 --> T["All Gaussian: exactly N(0,1)"]
```

- Each swap costs only a third-order Taylor remainder
- Total cost $\le \varepsilon\lVert f'''\rVert_\infty/6 + \lVert f''\rVert_\infty L_n(\varepsilon) + o(1)$

Note:
Lindeberg's replacement method needs no characteristic functions. For a
smooth test function, the difference between the original sum and an
exactly Gaussian one telescopes into single swaps. First and second
moments match, so each swap costs only a remainder. The remainders sum to
something small exactly when no term is large, which is the Lindeberg
condition. Smoothing then passes to distribution functions.

### When one term dominates {#dominant-term video=dominant-term book=s-where-the-conditions-bite}

$X_{n,1} = \sqrt{n-1}\,R$ with $R = \pm1$; the rest i.i.d., variance 1. The first term holds half of $s_n^2$.

```mermaid
xychart-beta
  title "Limit density of (R + Z)/√2"
  x-axis "x" [-3, -2.5, -2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3]
  y-axis "Density" 0 --> 0.4
  line [0.001, 0.011, 0.053, 0.153, 0.274, 0.336, 0.342, 0.336, 0.274, 0.153, 0.053, 0.011, 0.001]
```

Note:
The first term carries half the total variance for every n, so its shape
never washes out. The standardised sum converges to R plus Z over root
two, a fifty-fifty mixture of two normals. The plot shows its flat top:
the density barely changes between minus a half and plus a half, unlike
a normal peak. Next, the same idea in a regression.

### Least squares slopes {#ls-slope book=d-when-is-a-least-squares-slope-asymptotically-normal}

$Y_i = \beta x_i + u_i$, i.i.d. errors with finite variance. $\hat\beta_n$ is asymptotically normal whenever

$$\max_{i \le n}\frac{x_i^2}{\sum_{j \le n}x_j^2} \to 0$$

- Design $x_i = 2^i$: the last point keeps a share of $3/4$
- With $\pm1$ errors the limit is uniform on $[-\sqrt3, \sqrt3]$
- A nominal 90% interval covers about 0.950; a 95% interval covers always

> [!QUESTION] Does this happen with real designs?
> High-leverage points do it: one extreme $x$ carrying most of the information.

Note:
The standardised slope is a weighted sum of the errors, a triangular
array. Lindeberg holds when no design point carries a fixed share of the
information, the Eicker and Hájek-Šidák condition. With exponentially
growing design points, the last few dominate, and with sign errors the
limit is uniform, not normal. Had the errors been normal, the estimate
would be exactly normal for every design. Next, two tools for the
delta method.

# Continuous mapping and the second-order delta method

Two gaps in the undergraduate toolkit.

Note:
The undergraduate argument used one step without justifying it, and the
delta method failed silently when the derivative vanished. We fix both.

### Continuous mapping {#continuous-mapping video=continuous-mapping book=s-continuous-mapping-and-a-gap-it-closes}

**Theorem.** If $X_n \xrightarrow{d} X$ and $g$ is continuous on a set of probability 1 under $X$'s law, then $g(X_n) \xrightarrow{d} g(X)$. Same for $\xrightarrow{p}$ with $g$ continuous everywhere.

The gap it closes:

- Weak law for $n^{-1}\sum X_i^2$ and for $\bar X_n$ gives $S_n^2 \xrightarrow{p} \sigma^2$
- $g(x) = \sqrt x$ is continuous on $(0, \infty)$, so $S_n \xrightarrow{p} \sigma$

Note:
Slutsky's step for the studentised mean needed S n to converge to sigma,
and the undergraduate tier took it for granted. The weak law, applied
twice, handles the mean of squares and the square of the mean. Continuous
mapping with the square root finishes it. The same theorem drives the
next result.

### When $g'(\theta) = 0$ {#second-order-delta video=second-order-delta book=s-the-delta-method-when-the-derivative-vanishes}

If $g''(\theta) \ne 0$, expand to second order, then square the central limit statement by continuous mapping:

$$n\bigl(g(\hat\theta_n) - g(\theta)\bigr) \xrightarrow{d} \frac{g''(\theta)\sigma^2}{2}\chi^2_1$$

- Normaliser $n$, not $\sqrt n$: the error is $O_p(n^{-1})$
- The limit is skewed, not symmetric

> [!WARNING]
> The first-order formula reports a standard error of 0 here.

Note:
The change in g is a half g double prime times the squared error.
Squaring the normal limit gives sigma squared times a chi-square with one
degree of freedom. So n times the change in g converges to a scaled
chi-square. With g of x equal to x squared, theta zero, and uniform data on minus one
to one, n x bar squared matches that scaled chi-square. Reporting zero standard error claims a
precision nobody has. Next, rates.

# Rates and tails

How fast the normal arrives, and what replaces it.

Note:
The central limit theorem is a limit. This section gives a rate, shows the
rate cannot be improved, and shows what happens beyond finite variance.

### Berry-Esseen {#berry-esseen video=berry-esseen book=s-berry-esseen-a-rate-for-the-central-limit-theorem}

For i.i.d. data with $\rho = \mathbb{E}|X_1-\mu|^3 < \infty$:

$$\sup_{x} \left| P\!\left(\frac{\sqrt n(\bar X_n - \mu)}{\sigma} \le x\right) - \Phi(x) \right| \le \frac{C\rho}{\sigma^3\sqrt n}$$

- $C$ is universal; best known value close to 0.4748 (Shevtsova)
- $\rho/\sigma^3$ measures skewness: the precise form of "skewed needs more"

> [!QUESTION] Can I use it to choose $n$?
> As a worst case, yes. It is conservative: about nine times the true error for exponential data.

Note:
This turns the qualitative theorem into a number. The error in the
normal approximation is of order one over root n, with a constant that
grows with the standardised third absolute moment. That is the exact
content of the rule that skewed populations need larger samples. Let's
see how conservative it is.

### The bound against the truth {#be-exponential video=berry-esseen book=s-berry-esseen-a-rate-for-the-central-limit-theorem}

Exponential data: $\rho = 12/e - 2$, so the bound is about $1.15/\sqrt n$. First line: bound. Second: exact error.

```mermaid
xychart-beta
  title "Kolmogorov distance to Φ, exponential mean"
  x-axis "n" [4, 10, 30, 100, 1000]
  y-axis "Distance" 0 --> 0.6
  line [0.573, 0.363, 0.209, 0.115, 0.036]
  line [0.067, 0.042, 0.024, 0.013, 0.004]
```

Note:
Both curves fall like one over root n, so the ratio between them is
nearly constant, about 8.6. For exponential data the bound overstates the
error by almost a factor of nine. Yet the rate itself is the right one,
as the next slide proves with a coin.

### The rate is sharp {#be-sharp book=d-berry-esseen-the-rate-is-sharp-and-so-nearly-is-the-constant}

Bernoulli$(1/2)$, $n$ even: an atom at 0 of mass $\binom{n}{n/2}2^{-n} \sim \sqrt{2/(\pi n)}$, and $\rho/\sigma^3 = 1$.

| $n$ | Exact sup distance | Bound $0.4748/\sqrt n$ |
|---|---|---|
| 100 | 0.0398 | 0.0475 |
| 1000 | 0.0126 | 0.0150 |

- Within 20% of the truth; best constant lies in $[0.4097, 0.4748]$

Note:
A continuous Phi cannot follow a jump, so the distance is at least half
the atom, of order one over root n. Here the bound is within 20 percent
of the exact supremum. Esseen showed no constant below about 0.4097 can
work for all distributions. So both the rate and, nearly, the constant
are sharp. Next, infinite variance.

### Infinite variance: stable limits {#stable video=stable book=s-where-the-conditions-bite}

Tails like $|x|^{-\alpha}$ with $0 < \alpha < 2$:

- Scaling by $\sqrt n$ gives no normal limit; the spread keeps growing
- Correct scaling $n^{1/\alpha}$; the limit is $\alpha$-stable
- Symmetric stable: $\varphi(t) = e^{-c|t|^\alpha}$, so $\bar X \overset{d}{=} n^{1/\alpha - 1}X$
- Cauchy, $\alpha = 1$: the mean does not move at all

> [!QUESTION] Does this happen with real data?
> Some financial returns and network traffic have power-law tails. A finite-variance model is an assumption, not a default.

Note:
With power-law tails of index below two, dividing the sum by root n
leaves a spread that grows with n. Divide by n to the one over alpha and
it settles on a stable law, with the normal as the case alpha equal to
two. For a symmetric stable law the mean is a rescaled copy of one
observation, and for the Cauchy the rescaling factor is one. Is the
boundary exactly at finite variance?

### Between normal and stable {#domain book=d-between-normal-and-stable-limits}

Symmetric density $|x|^{-3}$ on $|x| \ge 1$: infinite variance, yet $S_n/\sqrt{n\log n} \xrightarrow{d} N(0,1)$.

- The self-normalised $t$-statistic still works: coverage about 95%
- Pareto, $\alpha = 1.5$, mean 3: outside the normal domain

| $n$ | 100 | 1000 | 10,000 |
|---|---|---|---|
| Pareto t-interval coverage | about 70% | 76% | 79% |

Note:
The normal domain of attraction is larger than finite variance: it is
exactly where the truncated second moment varies slowly. For the inverse
cube density, the limit is normal at rate root n log n, and the t-interval
survives because S grows at exactly the matching rate. For Pareto with
shape 1.5 the Student statistic has a non-normal limit, and more data does
not restore 95 percent coverage. One last failure: uniformity.

### Uniformity in the parameter {#uniformity book=d-uniformity-in-the-parameter}

The Wald interval $\hat p \pm 1.96\sqrt{\hat p(1-\hat p)/n}$ is asymptotically 95% at **every** fixed $p$. Exact coverage at $n = 100$:

| $p$ | 0.5 | 0.2 | 0.05 | 0.01 | 0.005 |
|---|---|---|---|---|---|
| Coverage | 0.943 | 0.933 | 0.877 | 0.633 | 0.394 |

- $\inf_p$ coverage is 0 for every $n$
- Berry-Esseen: $\rho/\sigma^3 = (p^2 + (1-p)^2)/\sqrt{p(1-p)} \approx 9.85$ at $p = 0.01$

Note:
Every theorem today was for a fixed distribution. Procedures are used
across families. As p goes to zero with n fixed, p hat is zero with
probability near one, the interval collapses to a point, and it misses.
The Berry-Esseen constant explodes for small p, which shows where
uniformity fails. Uniform guarantees need uniform control of the Lindeberg
quantity. Let's summarise.

# Summary

The theorems, their boundaries, and what comes next.

Note:
Four slides: the key ideas, the theorems in one table, a guide to which
result applies, and the next chapter.

### Key ideas {#key-ideas video=where-next book=s-stepping-up}

- Almost sure ⇒ in probability ⇒ in distribution; $L^p$ ⇒ in probability
- Strong law: $\mathbb{E}|X_1| < \infty$ is sufficient **and** necessary
- Lindeberg-Feller: normal limit for unlike terms if no term dominates
- Continuous mapping and the second-order delta method close two gaps
- Berry-Esseen: error $O(n^{-1/2})$, constant grows with skewness
- Pointwise limits do not give uniform guarantees

Note:
The theme is the boundary of truth. Each earlier convenience has been
replaced with a sharp condition: a finite mean for the strong law,
negligible terms for the normal limit, a third moment for the rate. And
beyond each boundary, a specific different behaviour: no convergence, a
mixture, a stable law, or collapse of coverage. Here are the theorems.

### Theorems to remember {#theorems book=s-berry-esseen-a-rate-for-the-central-limit-theorem}

The following table lists each theorem with its condition and conclusion.

| Theorem | Condition | Conclusion |
|---|---|---|
| Kolmogorov | $\mathbb{E}\lvert X_1\rvert < \infty$ | $\bar X_n \to \mu$ a.s. |
| Lindeberg-Feller | Lindeberg | $s_n^{-1}\sum_i X_{n,i} \xrightarrow{d} N(0,1)$ |
| Berry-Esseen | $\rho < \infty$ | error $\le C\rho/(\sigma^3\sqrt n)$ |
| Second-order delta | $g' = 0$, $g'' \ne 0$ | $n(g(\hat\theta_n) - g(\theta)) \xrightarrow{d} \tfrac12 g''\sigma^2\chi^2_1$ |
| Stable | tails $\lvert x\rvert^{-\alpha}$, $\alpha < 2$ | scale $n^{1/\alpha}$, stable limit |

Note:
Each row pairs a condition with what it buys. Read the conditions as the
questions to ask of your data: is the mean finite, does any term
dominate, how skewed is it, is the derivative zero at the truth, how
heavy are the tails. The next slide turns those questions into a
decision path.

### Which result when {#which-result}

The following guide picks the limit theorem for a sum.

```mermaid
flowchart TD
  A["Finite mean?"] -->|No| X["No law of large numbers"]
  A -->|Yes| B["Normal domain of attraction?"]
  B -->|No| Y["Stable limit, scale n^(1/α)"]
  B -->|Yes| C["Any dominant term?"]
  C -->|Yes| Z["Limit keeps that term's shape"]
  C -->|No| D["Normal limit; Berry-Esseen for the error"]
```

Note:
Walk through it from the top. Without a finite mean, the sample mean
does not converge. With one, ask whether the distribution sits in the
normal domain of attraction; if not, expect a stable limit. Then check
for a dominant term, such as a high-leverage design point. If none,
the normal limit holds and Berry-Esseen bounds the error.

### What's next {#whats-next book=s-stepping-up}

- Next chapter, **What makes an estimator good**: which statistic should you use as a guess at all?
- Consistency is a law of large numbers; asymptotic efficiency is a central limit theorem
- Research tier: growing dimension, anytime-valid inference, uniform bounds over function classes

> [!KEY]
> Know the boundary of a theorem before you lean on it.

Note:
We know how statistics behave, and exactly when that knowledge
holds. The next chapter uses it to choose between statistics: consistency
and asymptotic efficiency are this chapter's theorems applied to
estimators. The research tier pushes to growing dimension, sequential
data, and generalisation bounds. Take questions.
