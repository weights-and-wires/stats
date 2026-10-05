---
title: Hypothesis tests
subtitle: Tests as functions on the sample space
notes: |
  The undergraduate picture of a test, a rejection region cut from a known
  sampling distribution, fails the moment the data are discrete. Today we
  replace the region with a test function, use it to hit exact sizes,
  restrict the class of tests worth considering, treat p-values as random
  variables, and finish where the fixed-alpha guarantee stops describing what
  people do.
---

# Introduction

Where the rejection region breaks, and what replaces it.

Note:
The introduction gives one example where the undergraduate framework fails,
recalls the tools we need, and lays out the route through the session.

### Where the rejection region breaks {#where-it-breaks book=s-what-you-already-know video=where-it-breaks}

$X \sim \text{Binomial}(10, p)$, test $H_0: p = 0.5$ against $p > 0.5$, rejecting for many heads. The achievable sizes are:

| Reject when | Size |
|---|---|
| $X \ge 7$ | $176/1024 \approx 0.172$ |
| $X \ge 8$ | $56/1024 \approx 0.055$ |
| $X \ge 9$ | $11/1024 \approx 0.011$ |

> [!KEY]
> No region of this shape has size 0.05. The target falls between two achievable sizes.

Note:
Ten tosses of a coin, reject for many heads. The achievable sizes come in
jumps: 0.17, then 0.055, then 0.011. A target of 0.05 sits strictly between
two of them, so no nonrandomised region of this upper-tail shape has size
0.05. This isn't a corner case: every discrete problem has it. The
undergraduate framework assumed you can put the boundary anywhere. Today we
build an object that doesn't need that.

### What you already know {#already-know book=s-what-you-already-know}

- A rejection region $R \subseteq \mathcal X$ defines a test
- Size: $P_{\theta_0}(X \in R)$, or $\sup_{\theta \in \Theta_0} P_\theta(X \in R)$ for a composite null
- The power function gives the rejection probability at every $\theta$
- Under a continuous null, the p-value is $\text{Uniform}(0,1)$
- The likelihood $L(\theta \mid x)$: the density or mass of the data as a function of $\theta$

Note:
Five facts we build on. The definitions of size and power carry over almost
unchanged; only the object they are defined on changes. The uniformity of
the p-value under a continuous null is the result we're about to lose in the
discrete case and then partly recover. Likelihood appears when we talk about
Neyman structure and the Fisher-Neyman debate.

### Roadmap {#roadmap}

The session runs in five parts:

1. **Tests as functions:** $\phi$ and its power function
2. **Randomised tests:** exact size in discrete problems
3. **Restricting the class:** unbiased, similar, invariant
4. **p-values as random variables:** validity and super-uniformity
5. **Where the conditions bite:** optional stopping, Bahadur-Savage, Fisher against Neyman

Note:
The first two parts generalise the object. The third asks which tests are
worth searching over, since no single test wins everywhere. The fourth gives
the p-value a formal life. The fifth is the part practitioners care about
most: the places where the fixed-alpha guarantee stops describing the
procedure actually being run.

# Tests as functions

Everything about a test lives in one function.

Note:
This section is short and definitional, and everything later rests on it.

### The test function {#test-function book=s-a-test-as-a-function video=test-function}

A **test** is a function $\phi: \mathcal X \to [0,1]$, where $\phi(x)$ is the probability of rejecting $H_0$ given data $x$.

- **Nonrandomised:** $\phi(x) \in \{0,1\}$, recovering $R = \{x : \phi(x) = 1\}$
- **Randomised:** $0 < \phi(x) < 1$ somewhere; flip an independent coin with that bias

> [!QUESTION] Isn't a coin flip in a scientific decision absurd?
> As a recommendation, yes. As a mathematical device, it completes the space of tests, which makes existence and optimality results work.

Note:
The rejection region becomes a function into the unit interval. Values of
zero and one recover the old picture. Values in between mean: on observing
this x, reject with that probability. Expect pushback on the coin flip. The
honest answer is that randomised tests are a device. They make the set of
tests convex, which is what lets optimality theorems go through. Applied
work replaces the coin with an exact p-value and a conservative decision.

### The power function says everything {#power-function book=s-a-test-as-a-function video=power-function}

$$\beta(\theta) = \mathbb{E}_\theta[\phi(X)]$$

- **Size:** $\sup_{\theta \in \Theta_0} \beta(\theta)$
- **Level:** any upper bound you claim for the size
- **Power** against $\theta_1 \in \Theta_1$: $\beta(\theta_1)$

> [!KEY]
> Two tests with identical power functions are, for every purpose this framework cares about, the same test.

Note:
Expectation replaces probability, because phi is a probability itself. The
size is the largest value of the power function on the null; the power at an
alternative is its height there. The key idea is a reduction: when we
compare tests we compare power functions, nothing else. That's what makes
the optimality questions of the next chapter well posed.

# Randomised tests and exact size

Filling the gaps in a discrete sample space.

Note:
We return to the binomial example and build a test of size exactly 0.05,
then see what it buys and why the popular compromise fails.

### The binomial null, in steps {#sizes-in-steps book=s-randomised-tests-and-exact-size video=sizes-in-steps}

Under $H_0: p = 0.5$, the mass function of $X \sim \text{Binomial}(10, 0.5)$ is:

```mermaid
xychart-beta
  title "Binomial(10, 0.5)"
  x-axis "Heads" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
  y-axis "Probability" 0 --> 0.26
  bar [0.0010, 0.0098, 0.0439, 0.1172, 0.2051, 0.2461, 0.2051, 0.1172, 0.0439, 0.0098, 0.0010]
```

$P(X \ge 9) = 11/1024$ and $P(X \ge 8) = 56/1024$.

Note:
Here is the null mass function, symmetric about 5. Rejecting on 9 or 10
heads uses the two right-most bars, total 11 over 1024. Adding 8 heads adds
45 over 1024 and overshoots to 56 over 1024. The bar at 8 is the obstacle:
we need part of it, about 89 per cent, and a region can only take all or
none. The next slide takes a fraction of it.

### Randomise at the boundary {#randomise book=s-randomised-tests-and-exact-size video=randomise}

Take the largest $k^\ast$ with $P_{p_0}(X \ge k^\ast) \ge \alpha$. Reject if $X > k^\ast$, never if $X < k^\ast$, and at $X = k^\ast$ reject with probability

$$\gamma = \frac{\alpha - P_{p_0}(X > k^\ast)}{P_{p_0}(X = k^\ast)}$$

Size: $P_{p_0}(X > k^\ast) + \gamma\,P_{p_0}(X = k^\ast) = \alpha$ exactly.

Note:
The construction is general. Find the boundary point where the tail first
reaches alpha. Reject everything strictly beyond it, nothing strictly
inside, and on the boundary reject with the probability that tops the size
up to alpha exactly. The size identity is one line: gamma was chosen to make
it hold. This construction reappears as the Neyman-Pearson test in the next
chapter.

### What randomisation buys {#randomise-numbers book=d-randomisation-worked-through-and-why-mid-p-fails}

For $n = 10$, $\alpha = 0.05$: $k^\ast = 8$ and

$$\gamma = \frac{0.05 - 11/1024}{45/1024} \approx 0.893$$

| Test | Size | Power at $p = 0.7$ |
|---|---|---|
| Randomised at $X = 8$ | 0.050 | 0.358 |
| Reject only when $X \ge 9$ | 0.011 | 0.149 |

> [!QUESTION] Is that power gain real or an artefact?
> Real at this alternative: the conservative test wastes most of its size.

Note:
Plug in the numbers. Gamma is about 0.893, so at exactly 8 heads you reject
89 per cent of the time. The size is 0.05 on the nose. Power at p equal 0.7
more than doubles, from 0.149 to 0.358. The nonrandomised test is valid but
spends only a fifth of its allowed size. This is the same test as rejecting
when the randomised p-value is at most 0.05.

### Why the mid-p compromise fails {#mid-p book=d-randomisation-worked-through-and-why-mid-p-fails}

The **mid-p-value** averages out the coin: $P(T > t) + \tfrac12 P(T = t)$.

- At $X = 8$: mid-$p = 0.0107 + 0.0220 = 0.0327$
- But $P_{0.5}(\text{mid-}p \le 0.0327) = P_{0.5}(X \ge 8) = 0.0547 > 0.0327$
- "Reject when mid-$p \le 0.05$" has size 0.0547

> [!WARNING]
> Mid-p has mean $\tfrac12$ under $H_0$ but is not a valid p-value. It trades the guarantee for less conservatism.

Note:
Applied statisticians dislike coins, so a common compromise replaces the
uniform draw with its average, one half. Under the null its mean is exactly
one half, which looks reassuring. But validity is a statement about the
whole distribution, not the mean. At 8 heads, mid-p is 0.0327, yet the
event "mid-p at most 0.0327" has probability 0.0547. Mid-p can be a sensible
trade; call it a trade.

# Restricting the class

No test wins everywhere, so narrow the search.

Note:
Searching over every test of the right size is usually hopeless. This
section introduces three restrictions and shows how they connect.

### Why restrict at all? {#why-restrict book=s-restricting-the-class-unbiased-similar-and-invariant-tests video=unbiased}

No single test is most powerful against every alternative, so search within a smaller class:

```mermaid
flowchart TD
  A["All level-α tests φ"] --> B["Unbiased: β(θ) ≥ α on Θ₁"]
  A --> D["Invariant: φ(gx) = φ(x)"]
  B --> C["Similar: β(θ) = α on the boundary"]
  C --> E["Neyman structure: E[φ | T] = α"]
```

Note:
The full class of level alpha tests is too big: a test tuned to one
alternative loses at another. So the theory restricts the class and asks for
the best test inside it. The diagram is the map for this section.
Unbiasedness sits inside similarity when power functions are continuous.
Similarity becomes Neyman structure under completeness. Invariance is a
separate route, building in a symmetry.

### Unbiased tests {#unbiased book=s-restricting-the-class-unbiased-similar-and-invariant-tests video=unbiased}

Unbiased: $\beta(\theta) \ge \alpha$ for every $\theta \in \Theta_1$. Normal mean, $H_1: \mu \ne \mu_0$, shift $\lambda = \delta\sqrt n/\sigma$:

```mermaid
xychart-beta
  title "One-sided test against equal-tailed test"
  x-axis "λ" [-3, -2.5, -2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3]
  y-axis "Power" 0 --> 1
  line [0.000, 0.000, 0.000, 0.001, 0.004, 0.016, 0.050, 0.126, 0.259, 0.442, 0.639, 0.804, 0.912]
  line [0.851, 0.705, 0.516, 0.323, 0.170, 0.079, 0.050, 0.079, 0.170, 0.323, 0.516, 0.705, 0.851]
```

Note:
Two tests of the two-sided problem, both with size 0.05. The one-sided test
has higher power on the right, but on the left its power drops below alpha,
towards zero. It is more likely to reject when the null holds than when
these alternatives hold. That's biased. The equal-tailed test never dips
below 0.05, so it is unbiased. Ruling out biased tests removes that
pathology.

### Similar tests and nuisance parameters {#similar book=s-restricting-the-class-unbiased-similar-and-invariant-tests video=similar-invariant}

- **Similar** on the boundary $\omega$ of $\Theta_0$: $\beta(\theta) = \alpha$ for every $\theta \in \omega$, not merely $\le \alpha$
- Matters when $\Theta_0$ carries a **nuisance parameter**
- Route: condition on a statistic sufficient for the nuisance parameter

> [!QUESTION] Why is "size at most α" not enough?
> A test whose size varies with the nuisance parameter meets $\alpha$ only in the worst case and wastes power everywhere else.

Note:
Similarity asks the size to be exactly alpha all along the boundary of the
null. That matters with nuisance parameters, such as an unknown baseline
rate. If the size drifts with the nuisance parameter, the test is calibrated
for the worst case and conservative elsewhere. Conditioning on a sufficient
statistic for the nuisance often removes it from the conditional
distribution, which gives a similar test.

### Unbiased implies similar; completeness gives Neyman structure {#neyman-structure book=d-unbiased-implies-similar-and-complete-implies-neyman-structure}

- **Lemma.** If $\phi$ is unbiased and $\beta_\phi$ is continuous, then $\beta_\phi = \alpha$ on $\omega$
- *Proof idea:* points of $\omega$ are limits from $\Theta_0$ ($\beta \le \alpha$) and from $\Theta_1$ ($\beta \ge \alpha$)
- **Theorem.** If $T$ is sufficient and boundedly complete on $\omega$, every similar test satisfies

$$\mathbb{E}[\phi(X) \mid T] = \alpha \quad \text{almost surely}$$

- *Proof idea:* $g(T) = \mathbb{E}[\phi \mid T] - \alpha$ is bounded, has mean zero for every $\theta \in \omega$; completeness forces $g = 0$

Note:
Two short proofs. The lemma squeezes the power function between two
inequalities and lets continuity carry them to the boundary. So the unbiased
tests sit inside the similar ones. The theorem says similarity, under
completeness, means exact size conditionally on T, for every value of T. The
payoff is that the search splits into one problem per value of T, with the
nuisance parameter gone.

### Neyman structure at work: two Poisson rates {#poisson-example book=d-unbiased-implies-similar-and-complete-implies-neyman-structure}

$X \sim \text{Poisson}(\lambda_1)$, $Y \sim \text{Poisson}(\lambda_2)$, test $H_0: \lambda_1 \le \lambda_2$. On the boundary, $S = X + Y$ is sufficient and complete, and $X \mid S = s \sim \text{Binomial}(s, 1/2)$.

With $X = 12$, $Y = 3$:

$$P(X \ge 12 \mid S = 15) = \frac{\binom{15}{12} + \binom{15}{13} + \binom{15}{14} + \binom{15}{15}}{2^{15}} = \frac{576}{32768} \approx 0.0176$$

Note:
Here's the standard instance, two cohorts of equal size with event counts
12 and 3. The common rate is a nuisance parameter. Conditioning on the total
of 15 removes it: given the total, the split is binomial with probability a
half under the boundary. Every similar test is a conditional binomial test.
The p-value is 576 over 32768, about 0.018. Conditioning on the total was
Fisher's instinct; Neyman structure justifies it.

### Invariance: the t-test from a symmetry {#invariance book=d-invariance-the-t-test-as-the-answer-to-a-symmetry}

$X_i \sim N(\mu, \sigma^2)$, $H_0: \mu \le 0$. Rescaling $x \mapsto cx$, $c > 0$, maps $\Theta_0$ and $\Theta_1$ to themselves.

- Invariant: $\phi(gx) = \phi(x)$ for every $g$ in the group
- Maximal invariant: $\bar x / s$, so every invariant test is a function of $T = \sqrt n\,\bar x/s$
- $T$ is noncentral $t$ with parameter $\sqrt n\,\mu/\sigma$, which has monotone likelihood ratio
- Karlin-Rubin: the one-sided $t$-test is **uniformly most powerful invariant**

Note:
Changing units shouldn't change the verdict, so ask for invariance under
rescaling. Every invariant test depends on the data only through x bar over
s. The problem collapses to one parameter, mu over sigma, and the noncentral
t family has monotone likelihood ratio, so the best invariant test rejects
for large T. The t-test isn't a convention; it is the answer to a symmetry.
Hunt-Stein says that, for amenable groups like this one, nothing is lost in
the worst case.

# p-values as random variables

Validity, super-uniformity, and combination.

Note:
We treat the p-value as a statistic with its own distribution, and ask
exactly what property the decision rule needs.

### Definition and validity {#p-random book=s-p-values-as-random-variables video=p-random}

For a statistic $T$ where large values favour $H_1$:

$$p(x) = \sup_{\theta \in \Theta_0} P_\theta\big(T(X) \ge T(x)\big)$$

- $P = p(X)$ is a random variable before the data arrive
- **Valid:** $P_\theta(P \le u) \le u$ for all $u \in [0,1]$, $\theta \in \Theta_0$
- Continuous null: $P$ is exactly $\text{Uniform}(0,1)$

> [!KEY]
> Validity is the only property "reject when $p \le \alpha$" needs.

Note:
The supremum handles composite nulls: take the least favourable null
value. Before the data are in, P is a random variable. The property that
matters is validity, sometimes called super-uniformity: P is stochastically
no smaller than a uniform under every null value. The tail p-value is valid
with no continuity assumption at all, and the proof is a short argument
about a left-continuous decreasing function.

### Super-uniform under a discrete null {#super-uniform book=s-p-values-as-random-variables video=super-uniform}

Bars: $P(P \le u)$ for the one-sided Binomial(10, 0.5) test. Line: the diagonal $u$.

```mermaid
xychart-beta
  title "A staircase on or below the diagonal"
  x-axis "u" [0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16, 0.18, 0.20]
  y-axis "Probability" 0 --> 0.2
  bar [0, 0.0107, 0.0107, 0.0547, 0.0547, 0.0547, 0.0547, 0.0547, 0.0547, 0.1719, 0.1719]
  line [0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16, 0.18, 0.20]
```

Note:
Under the discrete null the p-value takes finitely many values, so its
distribution function is a staircase. Every step sits on or below the
diagonal: that's super-uniformity. At u equal 0.05, the probability is only
0.0107, because the next attainable p-value, 0.0547, is past the line. The
decision rule stays valid. What's lost is exact calibration, which matters
when you combine or compare p-values.

### Combining p-values {#combining book=d-four-lemmas-about-p-values-with-proofs}

**Lemma (Fisher's method).** If $p_1, \dots, p_k$ are independent and valid, then $F = -2\sum_i \log p_i$ satisfies

$$P(F \ge c) \le P(\chi^2_{2k} \ge c) \quad \text{for every } c$$

- *Proof idea:* couple $p_i \ge U_i$ with uniforms; $-2\log U_i \sim \chi^2_2$
- With discrete data the combination is conservative, not exact

> [!QUESTION] What if the p-values are dependent?
> Independence is used twice. Under arbitrary dependence Fisher's method can be badly anti-conservative.

Note:
Validity means each p-value is stochastically larger than a uniform, so we
can couple it above one. Then minus two log p is below a chi-square with 2
degrees of freedom, and the sum is below a chi-square with 2k. With
discrete p-values the inequality is strict, so the combination understates
the evidence. The dependence question matters in practice: correlated tests
on shared data break the lemma. The research tier's e-values combine by
averaging without that cost.

# Where the conditions bite

When the guarantee stops describing the procedure.

Note:
Three places where the fixed-alpha framework fails or splits: optional
stopping, nonparametric uniformity, and what a p-value means.

## Optional stopping

### Peeking until significant {#peeking book=s-where-the-conditions-bite video=peeking}

Share of null paths whose running two-sided $z$ has crossed 1.96 by look $n$, testing after every observation:

```mermaid
xychart-beta
  title "Type I error under peek-until-significant"
  x-axis "Looks" [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000]
  y-axis "Share rejected" 0 --> 0.6
  line [0.050, 0.083, 0.140, 0.192, 0.246, 0.321, 0.373, 0.424, 0.487, 0.531]
```

Note:
The size calculation assumes n fixed in advance and one test. Monitor a
running statistic and stop at the first crossing, and you run a different
procedure. The first two points are exact; the rest come from 200 thousand
simulated null paths. After 10 looks about 19 per cent have crossed, after
100 about 37 per cent, after a thousand
more than half. By the law of the iterated logarithm the path crosses any
fixed threshold infinitely often, so the error rate tends to one.

### Why the framework stops applying {#peeking-why book=s-where-the-conditions-bite}

- Each look is a valid level-$\alpha$ test
- The **procedure**, stop at the first $p < \alpha$, is not
- Under $H_0$, the running p-value crosses any fixed threshold infinitely often with probability one

> [!QUESTION] Is this only an academic worry?
> No. It is the A/B dashboard checked daily. Sequential designs and the research tier's test martingales repair it.

Note:
The point to stress is that the fixed-alpha framework doesn't become
approximate here; it stops describing the procedure. Every individual
computation is correct, and the error rate of the whole is wrong. In
industry this is the daily dashboard check on an experiment. The repairs are
sequential designs that spend alpha deliberately, and the always-valid
methods in the research tier.

## Uniform validity

### Bahadur-Savage: no uniformly valid test of a mean {#bahadur-savage book=d-no-useful-test-of-a-mean-is-uniformly-valid-bahadur-and-savage}

**Theorem.** Over distributions with finite variance, for any test $\phi$ of $H_0: \mathbb{E}_F X = 0$ and any $F$ in $H_1$,

$$\mathbb{E}_F\,\phi \le \sup_{G \in H_0} \mathbb{E}_G\,\phi$$

- *Proof idea:* $G_\varepsilon = (1-\varepsilon)F + \varepsilon\delta_y$ has mean zero and finite variance
- Total variation between $F^n$ and $G_\varepsilon^n$ is at most $n\varepsilon$; let $\varepsilon \to 0$

Note:
The central limit theorem justifies the t-test pointwise: for each fixed
distribution, the size tends to alpha. Bahadur and Savage show it can't be
uniform. Take any alternative and mix in a tiny mass far away, chosen to pull
the mean to zero. The mixture is a null distribution, but a sample of size n
rarely sees the far point. So no test can tell them apart, and power never
exceeds size.

### Bahadur-Savage in numbers {#bahadur-savage-numbers book=d-no-useful-test-of-a-mean-is-uniformly-valid-bahadur-and-savage}

- $F = N(0.5, 1)$, $n = 50$, $\varepsilon = 0.001$, so $y = -499.5$
- $G_\varepsilon$ has mean exactly 0, variance about 251: a null distribution
- $P(\text{no draw at } y) = 0.999^{50} \approx 0.951$
- Simulated two-sided 5% $t$-test rejects **88.9%** of samples from $G_\varepsilon$

> [!QUESTION] So how can any test of a mean be trusted?
> Restrict the class. Bounded support, or a uniform bound on a standardised higher moment, restores uniform validity.

Note:
Concrete numbers make the theorem bite. The contaminated distribution has
mean exactly zero, so it belongs to the null. Ninety-five per cent of samples
of 50 never contain the far point and look like draws from N of 0.5 and 1.
The t-test rejects 89 per cent of the time under this null, close to its 93
per cent power at F. Over all finite-variance distributions, its size is
essentially one.

## Fisher against Neyman

### Two readings of one number {#fisher-np book=s-where-the-conditions-bite video=fisher-np}

The two schools read a p-value differently:

|  | Fisher | Neyman-Pearson |
|---|---|---|
| Object | Evidence from one dataset | A procedure fixed in advance |
| Alternative | Not needed | Stated; choose the most powerful region |
| Guarantee | None beyond calibration | Long-run error rate $\le \alpha$ |
| $p = 0.048$ against $p = 0.0001$ | Very different evidence | Same decision |
| $p = 0.048$ against $p = 0.052$ | Nearly the same evidence | Opposite decisions |

Note:
Fisher's p-value is evidential, read after the data, with no fixed
alternative. Neyman and Pearson built a decision rule fixed before the data,
whose guarantee is about long-run errors. The last two rows are the
disagreement in miniature. Reporting "p equals 0.048, significant" borrows
Fisher's number to answer Neyman's question, which is why the same p-value
draws criticism from both sides.

### What is p = 0.05 worth as evidence? {#sellke-bound book=d-fisher-against-neyman-in-three-calculations}

Model $P$ under $H_1$ as $\text{Beta}(\xi, 1)$, density $\xi p^{\xi-1}$. Minimising the Bayes factor over $\xi$ gives, for $p < 1/e$:

$$B_{01}(p) \ge -e\,p\log p$$

- $p = 0.05$: $B_{01} \ge 0.407$, so $P(H_0 \mid \text{data}) \ge 0.29$ at even prior odds
- $p = 0.005$: $B_{01} \ge 0.072$, so $P(H_0 \mid \text{data}) \ge 0.067$

Note:
This is the Sellke, Bayarri, and Berger calibration. Over this family of
alternatives, a p-value of 0.05 leaves the null with at least 29 per cent
posterior probability at even odds. Stress the scope: it is a minimum over
the beta family and a broader hazard-rate class, not over every decreasing
density. The calculation underpins the 2018 proposal to use 0.005 for claims
of discovery.

### Lindley's paradox {#lindley book=d-fisher-against-neyman-in-three-calculations}

Hold $z = 1.96$ ($p = 0.05$) fixed; $\theta \sim N(0,1)$ under $H_1$, even prior odds.

```mermaid
xychart-beta
  title "Posterior probability of H₀ at p = 0.05"
  x-axis "n" ["10", "100", "1,000", "100,000"]
  y-axis "P(H₀ given data)" 0 --> 1
  bar [0.37, 0.60, 0.82, 0.98]
```

$$B_{01} = \sqrt{1+n}\,\exp\left(-\tfrac{z^2}{2}\cdot\tfrac{n}{1+n}\right)$$

Note:
The same p-value, at growing sample sizes. The Bayes factor for the null
rises from 0.58 at n equal 10 to 46 at a hundred thousand, so the posterior
probability of the null climbs from 37 to 98 per cent. A fixed alpha across
sample sizes is the source. The Neyman-Pearson repair is to let alpha fall
with n. The Fisherian repair is to never read p without n beside it.

# Summary

The framework in one page, and where it leads.

Note:
Three slides to close: key ideas, a comparison table, and the next question.

### Key ideas {#key-ideas video=where-next}

- A test is $\phi: \mathcal X \to [0,1]$; its power function describes everything
- Randomising at one boundary point hits an exact size in discrete problems
- Unbiased, similar, and invariant restrictions narrow the search; Neyman structure removes nuisance parameters
- Valid p-values are super-uniform; that is all the decision rule needs
- Optional stopping breaks the fixed-$\alpha$ guarantee; no test of a mean is uniformly valid

Note:
Five ideas. The first is the object, the second the reason for its
generality. The third is how to find good tests, which the next chapter
completes. The fourth is the minimal property of a p-value. The fifth is
where the guarantees stop, the material most worth repeating to colleagues
who run experiments.

### Formulas and properties to remember {#formulas book=s-p-values-as-random-variables}

The core definitions, in one table:

| Concept | Statement |
|---|---|
| Power function | $\beta(\theta) = \mathbb{E}_\theta[\phi(X)]$ |
| Boundary randomisation | $\gamma = \{\alpha - P(X > k^\ast)\}/P(X = k^\ast)$ |
| Unbiased | $\beta(\theta) \ge \alpha$ on $\Theta_1$ |
| Similar | $\beta(\theta) = \alpha$ on $\omega$ |
| Valid p-value | $P_\theta(P \le u) \le u$ on $\Theta_0$ |
| Invariant | $\phi(gx) = \phi(x)$ |

Note:
Six definitions carry the session. Read them as a ladder: the power function
defines everything, randomisation makes exact size reachable, and the three
restrictions narrow the search. Validity is the one property a p-value must
have. Each line is short enough to reproduce from memory, and the next
chapter uses all of them.

### What's next {#whats-next book=s-stepping-up}

- Next chapter: among all level-$\alpha$ tests, **which is most powerful?** Neyman-Pearson and Karlin-Rubin
- Research tier: e-values and test martingales, valid under optional stopping
- The "statistical significance" debate, and testing in machine learning: watermark and membership detection

Note:
Any rule that rejects 5 per cent of the time under the null is valid, which
leaves open which one to use. The Neyman-Pearson lemma answers that, and the
randomised test we built today is its form in discrete problems. Beyond
that, the research tier repairs optional stopping with e-values. Questions?
