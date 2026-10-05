---
title: Optimal tests, proved
subtitle: Among all tests with the same error rate, which one is the most powerful?
notes: |
  The school tier showed by example that one test can beat another at the same false-alarm rate. Today we prove which test is best, and follow that proof until it runs out.
---

# Introduction

From "this rule won" to "no rule can win".

Note:
We start with what the previous tier left open: a comparison, not a proof. This section frames the question and lays out the route.

### A comparison is not a proof {#not-a-proof video=not-a-proof book=s-what-you-already-know}

- At α = 0.05, the one-sided fertiliser test caught a real lift 64% of the time; the two-sided test, 52%
- That shows one rule beats another
- It does not show that **no third rule** beats both

> [!KEY]
> Today's question: at a fixed size α, is there a test whose power no competitor can exceed?

Note:
Open with the school result and then undercut it. Beating one rival is evidence, not optimality. A team lead choosing a test for a production monitoring system wants to know there is nothing better on the shelf. The Neyman-Pearson lemma supplies that guarantee for the cleanest version of the problem, and the rest of the talk extends it as far as it reaches.

### What you already know {#already-know book=s-what-you-already-know}

- A test of size α rejects $H_0$ with probability at most α under $H_0$
- The power function $\beta(\theta)$ is the rejection probability at each θ
- The likelihood $L(\theta \mid x)$ is the joint density of the data, read as a function of θ
- $z_\alpha$ satisfies $P(Z > z_\alpha) = \alpha$
- For a normal sample with known σ, $\bar X \sim N(\mu, \sigma^2/n)$ exactly

Note:
These five facts are all we need. Stress the reading of the likelihood: the data are fixed, and θ moves. The power function is the object we are optimising; a test is better if its power function sits higher on the alternative while staying at or below α on the null.

### The road ahead {#roadmap}

The talk climbs from one exact pair of hypotheses to the general tools.

```mermaid
flowchart LR
  A["Neyman-Pearson lemma"] --> B["General likelihood ratio test"]
  B --> C["Monotone ratio and UMP tests"]
  C --> D["Where it breaks"]
  D --> E["Summary"]
```

Note:
First the lemma, with its proof and three worked families. Then the generalised likelihood ratio test and Wilks' theorem, for hypotheses that name ranges. Then monotone likelihood ratios, which turn one-pair optimality into optimality against a whole one-sided range. We finish with the assumptions and the concrete ways they fail.

# The Neyman-Pearson lemma

Note:
This section states the lemma, proves it in a few lines, and then works it in three families, each of which teaches something different.

## The statement

### The narrowest testing problem {#simple-vs-simple video=simple-vs-simple book=s-the-neyman-pearson-lemma}

Simple null against simple alternative: $H_0: \theta = \theta_0$ versus $H_1: \theta = \theta_1$.

The **likelihood ratio test** at threshold $k$ rejects when

$$\Lambda(x) = \frac{L(\theta_1 \mid x)}{L(\theta_0 \mid x)} > k$$

with $k$ chosen so the size is exactly α.

Note:
Each hypothesis names one exact value. The ratio is the school tier's "two stories" idea made precise: how much better does the alternative explain the data you saw than the null does? The threshold is not chosen by taste; it is whatever value makes the false-alarm rate exactly α. Next, the claim.

### The lemma {#lemma video=lemma book=s-the-neyman-pearson-lemma}

**Neyman-Pearson lemma.** Among all tests of size at most α, the likelihood ratio test of size exactly α has the largest power against $\theta_1$.

> [!QUESTION] Does "most powerful" mean best against every alternative?
> No. It means best against this one $\theta_1$. Other alternatives need a further property, which comes later.

Note:
Read the statement carefully. Most powerful has a precise meaning: no other test with the same or smaller false-alarm rate detects $\theta_1$ more often. It says nothing yet about any alternative other than $\theta_1$. Keep that limitation in mind, because the monotone likelihood ratio section is entirely about removing it.

## The proof

### One pointwise inequality {#proof video=proof book=s-the-neyman-pearson-lemma}

Let $\phi^*$ be the likelihood ratio test and $\phi$ any test with $\mathbb{E}_{\theta_0}[\phi] \le \alpha$. For every $x$:

$$(\phi^*(x) - \phi(x))\bigl(L(\theta_1 \mid x) - kL(\theta_0 \mid x)\bigr) \ge 0$$

- Where $\Lambda > k$: $\phi^* = 1 \ge \phi$, and the second factor is positive
- Where $\Lambda < k$: $\phi^* = 0 \le \phi$, and the second factor is negative

Note:
A test is a function that says, at each data point, whether to reject. The trick is to multiply two factors that always share a sign. Where the ratio exceeds k, the likelihood ratio test rejects and the second factor is positive. Where the ratio is below k, it accepts and the second factor is negative. Either way the product is non-negative. Integration finishes the job.

### Integrate, and the lemma falls out {#proof-integrate video=proof book=s-the-neyman-pearson-lemma}

$$\int \phi^* L(\theta_1)\,dx - \int \phi L(\theta_1)\,dx \;\ge\; k\bigl(\alpha - \mathbb{E}_{\theta_0}[\phi]\bigr) \ge 0$$

The left side is $\text{power}(\phi^*) - \text{power}(\phi)$.

> [!QUESTION] Where did normality enter the proof?
> Nowhere. No assumption about the shape of $L$ was used, only that both tests face the same $\theta_0$ and $\theta_1$.

Note:
Integrate the pointwise inequality over all x. The left side is the power difference. The right side is k times the size difference, and the competitor's size is at most α, so the right side is non-negative. That is the whole proof. Stress its generality: it works for any model, discrete or continuous, as long as k gives size exactly α.

## Three families

### Normal mean: the lemma gives the shape {#normal-family book=d-the-lemma-in-three-families-worked-from-the-likelihood}

For $X_i \sim N(\mu, \sigma^2)$, the squares cancel and the log ratio is linear in $\bar x$:

$$\log\Lambda(x) = \frac{n(\mu_1-\mu_0)}{\sigma^2}\,\bar x - \frac{n(\mu_1^2-\mu_0^2)}{2\sigma^2}$$

- With $\mu_1 > \mu_0$, $\Lambda > k$ is the event $\bar x > c$
- Fix $c$ from $P_{\mu_0}(\bar X > c) = \alpha$; never compute $k$

> [!TIP]
> The lemma gives the region's shape; the null distribution gives its edge.

Note:
This is the pattern you will use every time. Write the ratio, simplify, and see which statistic it increases in. Here the slope is positive when the alternative is above the null, so rejecting for a large ratio is rejecting for a large sample mean. The threshold k is whatever it has to be. You set the cut-off c directly from the null distribution of the sample mean.

### Exponential rate: reject for small values {#exponential-family book=d-the-lemma-in-three-families-worked-from-the-likelihood}

Lifetimes with rate λ; test $\lambda = 1$ against $\lambda = 2$, $n = 10$, $S = \sum X_i$:

$$\Lambda(x) = \frac{2^n e^{-2S}}{e^{-S}} = 2^n e^{-S}$$

- Decreasing in $S$, so reject for **small** total lifetime
- $2\lambda S \sim \chi^2_{2n}$: reject when $2S < 10.85$, that is $S < 5.43$
- Power under $\lambda = 2$: $P(\chi^2_{20} < 21.70) \approx 0.643$

Note:
A reliability engineer would expect this direction. A higher failure rate means shorter lifetimes, so short total lifetime is the evidence. The lemma does not care about intuition; the ratio decreases in S, so the region is S small. The null law of S, a scaled chi-square with 20 degrees of freedom, puts the edge at 5.43. Against rate 2, the test detects about 64% of the time.

### Binomial: the sizes jump {#binomial-family book=d-the-lemma-in-three-families-worked-from-the-likelihood}

Test $p = 0.25$ against $p = 0.7$ from $X \sim \text{Bin}(8, p)$. The ratio $2.8^x\,0.4^{8-x}$ rises with $x$.

```mermaid
xychart-beta
  title "Bin(8, 0.25) vs Bin(8, 0.7)"
  x-axis "x correct" [0, 1, 2, 3, 4, 5, 6, 7, 8]
  y-axis "P(X = x)" 0 --> 0.35
  bar [0.1, 0.267, 0.311, 0.208, 0.087, 0.023, 0.004, 0.0, 0.0]
  line [0.0, 0.001, 0.01, 0.047, 0.136, 0.254, 0.296, 0.198, 0.058]
```

Sizes available: $P_{0.25}(X \ge 5) = 0.0273$, $P_{0.25}(X \ge 4) = 0.1138$.

Note:
The bars are the null, a guessing student; the line is the alternative, a student who knows the material. The region must be X at least c. But the achievable sizes jump from 2.7% to 11.4%, and none of them is 5%. The proof assumed a k with size exactly α, and here no such k exists among plain thresholds.

### Randomising the boundary {#binomial-randomised book=d-the-lemma-in-three-families-worked-from-the-likelihood}

Reject outright when $X \ge 5$; at $X = 4$ reject with probability γ:

$$\gamma = \frac{0.05 - 0.0273}{P_{0.25}(X = 4)} = \frac{0.0227}{0.0865} = 0.262$$

- Power: $0.806 + 0.262 \times 0.136 = 0.842$, against $0.806$ at size 0.027
- The gap of 0.036 is the price of discreteness

> [!QUESTION] Would anyone toss a coin to decide a verdict?
> No. In practice you report the conservative test or its $p$-value. The randomised test is the benchmark the lemma calls best.

Note:
Randomisation fills the gap: at the boundary value, flip a biased coin so the total size is exactly 5%. The postgraduate tier makes this rigorous. Be honest with the audience: nobody runs a trial and then tosses a coin. The randomised test matters as a yardstick, telling you how much power discreteness costs you.

# Likelihood ratio tests in general

Note:
Real hypotheses rarely name one value on each side. This section builds the general test and the theorem that calibrates it.

### The generalised likelihood ratio {#glrt video=glrt book=s-the-likelihood-ratio-test-in-general}

Compare the best explanation each side can offer:

$$\lambda(x) = \frac{\sup_{\theta \in \Theta_0} L(\theta \mid x)}{\sup_{\theta \in \Theta} L(\theta \mid x)}, \qquad 0 < \lambda(x) \le 1$$

- Small λ: the best the null can do falls well short of the best overall
- Reject when λ falls below a threshold chosen for size α

Note:
The null now names a set of values, and the full parameter space contains it. Each side gets its best shot: the maximum likelihood over the null, against the maximum over everything. The ratio is at most one, because the whole space includes the null. A ratio near zero means the null cannot explain the data nearly as well as the best parameter value can.

### Normal mean: exactly $Z^2$ {#z-squared video=z-squared book=s-the-likelihood-ratio-test-in-general}

Known σ, $H_0: \mu = \mu_0$ against $\mu \neq \mu_0$. The full maximum is at $\hat\mu = \bar x$:

$$-2\log\lambda(x) = \frac{(\bar x - \mu_0)^2}{\sigma^2/n} = Z^2$$

- $Z$ is exactly standard normal under $H_0$, so $Z^2 \sim \chi^2_1$ exactly, for any $n$
- The generalised test recovers the two-sided $Z$ test

Note:
Substitute the two maxima and the algebra is two lines. Minus twice the log ratio is the squared z statistic. Because Z is exactly normal for any sample size, Z squared is exactly chi-square with one degree of freedom. So the familiar two-sided z test is a likelihood ratio test, which is reassuring: the general machine reproduces the tool you already use.

### The t test is a likelihood ratio test {#t-test-lrt book=d-the-t-test-is-a-likelihood-ratio-test}

Unknown σ: maximise it out under the null and under the full model.

$$\lambda(x) = \left(\frac{\hat\sigma^2(\bar x)}{\hat\sigma^2(\mu_0)}\right)^{n/2} = \left(1+\frac{t^2}{n-1}\right)^{-n/2}$$

- λ decreases in $|t|$, so reject for large $|t|$
- The exact null law is $t_{n-1}$: an exact cut-off, no approximation

> [!TIP]
> A nuisance parameter is handled by maximising it out, separately under each hypothesis.

Note:
Here is the more realistic case, with σ unknown. For each fixed mean, the best variance is the average squared deviation about that mean. Splitting the sum of squares about the null mean turns the ratio into a function of t alone. So the two-sided t test is also a likelihood ratio test. The variance is a nuisance parameter, and this is the general recipe for handling one.

### Wilks' theorem {#wilks video=wilks book=s-the-likelihood-ratio-test-in-general}

Exact null laws are special. Elsewhere, under regularity conditions,

$$-2\log\lambda(X) \xrightarrow{d} \chi^2_r$$

where $r$ is the number of free parameters $\Theta$ has beyond $\Theta_0$.

> [!QUESTION] Why did the $Z^2$ case not need Wilks?
> $\bar X$ is exactly normal for any $n$, so $Z^2$ is exactly $\chi^2_1$. Most models only approach that as $n$ grows.

Note:
Test a variance with known mean and the statistic has no simple exact law. Wilks' theorem is the fallback: for large samples, minus twice the log ratio is approximately chi-square, with degrees of freedom equal to the number of constraints the null imposes. This is the theorem behind most likelihood ratio p-values printed by software.

### Why Wilks holds: a Taylor expansion {#wilks-derivation book=d-wilks-theorem-for-one-parameter-derived}

Expand about the maximum likelihood estimate, where $\ell'(\hat\theta) = 0$:

$$-2\log\lambda = \left[-\frac{\ell''(\tilde\theta)}{n}\right]\cdot\left[\sqrt n(\hat\theta-\theta_0)\right]^2$$

- First factor $\xrightarrow{p} I_1(\theta_0)$, by the law of large numbers
- $\sqrt n(\hat\theta-\theta_0) \xrightarrow{d} N(0, 1/I_1(\theta_0))$
- By Slutsky, the product tends to the square of a standard normal: $\chi^2_1$

Note:
For one parameter the proof is a second-order Taylor expansion. The linear term vanishes at the maximum. What remains is curvature times squared distance. The curvature settles to the Fisher information for one observation, and the scaled distance is asymptotically normal with variance one over that information. Multiply, and you get a squared standard normal. The conditions this needs are exactly the ones that fail later.

### How large is "large $n$"? {#chi-square-quality book=d-how-good-is-the-chi-square-approximation}

Simulated size of a nominal 5% test, using the $\chi^2_1$ cut-off 3.84:

| $n$ | $t$-test LR | Exponential LR | Exponential Wald, mean scale |
|---|---|---|---|
| 5 | 0.098 | 0.054 | 0.131 |
| 10 | 0.072 | 0.052 | 0.097 |
| 30 | 0.056 | 0.050 | 0.066 |
| 100 | 0.051 | 0.050 | 0.054 |

> [!QUESTION] So is $n = 30$ enough?
> Not as a rule. The exponential LR is fine at $n = 5$; the $t$-test LR still runs at 5.6% at $n = 30$. Simulate your own model.

Note:
A simulation answers this better than a theorem, and it shows that "large n" has no universal meaning. The likelihood ratio for the exponential is close to nominal even at n equal to 5, which is typical. The t-test version is still at 5.6% at n equal to 30, because the t distribution has heavier tails than Wilks assumes. The Wald column previews a postgraduate theme: written in the rate scale instead, the same Wald test rejects 4.3% of the time at n equal to 5, against 13.1% here.

# Monotone likelihood ratio and UMP tests

Note:
The lemma handles one alternative at a time. This section finds the property that lets one test win against a whole range of alternatives.

### Monotone likelihood ratio {#mlr video=mlr book=s-monotone-likelihood-ratio-and-uniformly-most-powerful-tests}

A family has a **monotone likelihood ratio** in $T(x)$ if, for every $\theta_1 > \theta_0$, the ratio $L(\theta_1 \mid x)/L(\theta_0 \mid x)$ never decreases in $T(x)$.

```mermaid
xychart-beta
  title "Log ratio, mean 110 vs 100, σ = 15, n = 25"
  x-axis "Sample mean" [96, 98, 100, 102, 104, 106, 108, 110, 112, 114]
  y-axis "log Λ" -10 --> 10
  line [-10.0, -7.78, -5.56, -3.33, -1.11, 1.11, 3.33, 5.56, 7.78, 10.0]
```

Note:
For the normal mean, the log ratio is a straight line in the sample mean with positive slope, so the family has a monotone likelihood ratio in $\bar x$. Every one-parameter exponential family has the same property in its natural sufficient statistic. That covers the binomial, the Poisson, and the normal mean, which is most of what you meet at work.

### From one alternative to all of them {#ump video=ump book=s-monotone-likelihood-ratio-and-uniformly-most-powerful-tests}

```mermaid
flowchart TD
  A["Pick any θ₁ > θ₀"] --> B["Lemma: reject for large Λ"]
  B --> C["Monotone ratio: same as T > c"]
  C --> D["c fixed by size at θ₀ alone"]
  D --> E["Same region for every θ₁: UMP"]
```

The cut-off never depends on which $\theta_1$ you chose.

Note:
Walk the chain. The lemma says reject for a large ratio. Monotonicity turns that into reject for a large T. The cut-off comes from the size requirement at the null value, which never mentions the alternative. So one region is most powerful against every alternative above the null at once. That is what uniformly most powerful means.

### Worked example: a factory line {#worked-example video=worked-example book=s-a-worked-example}

Weight $\mu_0 = 100$ g, known $\sigma = 15$ g, $n = 25$, $\alpha = 0.05$; suspected shift to $\mu_1 = 110$.

$$c = 100 + 1.645 \times \frac{15}{5} = 100 + 4.935 = 104.94$$

$$Z = \frac{104.94 - 110}{3} = -1.687, \qquad \text{power} = P(Z > -1.687) \approx 0.954$$

Note:
Engineers suspect a miscalibration has pushed component weights up. The lemma says reject for large $\bar x$, and the size fixes the cut-off at 104.94 grams. Against a true mean of 110, the test catches the shift about 95% of the time. The payoff of the monotone ratio is on the next slide.

### One rule, optimal against every upward shift {#factory-power book=s-a-worked-example}

```mermaid
xychart-beta
  title "Power of reject when x̄ > 104.94"
  x-axis "True mean, g" [94, 96, 98, 100, 102, 104, 106, 108, 110, 112, 114, 116]
  y-axis "Power" 0 --> 1
  line [0.0, 0.001, 0.01, 0.05, 0.164, 0.378, 0.639, 0.847, 0.954, 0.991, 0.999, 1.0]
```

No recalculation for a different suspected shift: the same rule is UMP for $\mu > 100$.

> [!QUESTION] How is this used at work?
> Set the rule once from α and the null. Read power for any shift off this curve.

Note:
Because the normal family has a monotone likelihood ratio in $\bar x$, the rule "reject when the sample mean exceeds 104.94" is the best possible test against 102, against 110, and against 200. The curve shows its power at each shift. Note the left end too: below 100 it almost never rejects. That foreshadows the two-sided problem.

### No UMP test for a two-sided alternative {#no-two-sided video=no-two-sided book=s-assumptions-and-when-they-fail}

```mermaid
xychart-beta
  title "Best against up vs best against down"
  x-axis "True mean, g" [94, 96, 98, 100, 102, 104, 106]
  y-axis "Power" 0 --> 0.7
  line [0.0, 0.001, 0.01, 0.05, 0.164, 0.378, 0.639]
  line [0.639, 0.378, 0.164, 0.05, 0.01, 0.001, 0.0]
```

At 94: power 0.0001 for the upper test, 0.64 for the lower test.

Note:
Against means above 100 the best region rejects for large $\bar x$; against means below 100 it rejects for small $\bar x$. Each is most powerful on its own side and nearly powerless on the other. No single region does both jobs, so no uniformly most powerful test exists for a two-sided alternative. The same holds for testing a variance two-sided: each one-sided comparison has a monotone ratio, but no region is best in both directions.

# When the story breaks

Note:
Every result so far rests on conditions. This section lists them and shows two concrete failures, worked far enough to see the damage.

### Five conditions behind the results {#assumptions video=assumptions book=s-assumptions-and-when-they-fail}

- The lemma needs **two exact hypotheses**, unless a monotone ratio extends it
- Exact size α needs a **continuous** null law for Λ
- A UMP test needs a **monotone likelihood ratio**
- A **two-sided** alternative generally has no UMP test
- Wilks needs $\theta_0$ **inside** the parameter space, smoothness, and large $n$

Note:
Read these as a checklist before trusting an optimality claim. We have met the first, second, and fourth already. The next slides show the third failing for the Cauchy family and the fifth failing on a boundary. The fifth also fails when the support depends on the parameter: for a uniform sample on zero to θ, the statistic is chi-square with two degrees of freedom, not one.

### No monotone ratio: the Cauchy family {#cauchy book=d-four-counterexamples-to-the-optimality-story}

One Cauchy observation; ratio against $\theta = 0$ for $\theta_1 = 1$ and $\theta_1 = 2$.

```mermaid
xychart-beta
  title "Cauchy likelihood ratio, θ₁ = 1 and θ₁ = 2"
  x-axis "x" [-2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6]
  y-axis "Λ(x)" 0 --> 6
  line [0.5, 0.45, 0.4, 0.38, 0.5, 1.0, 2.0, 2.6, 2.5, 2.23, 2.0, 1.83, 1.7, 1.6, 1.53, 1.47, 1.42]
  line [0.29, 0.25, 0.2, 0.17, 0.2, 0.38, 1.0, 2.6, 5.0, 5.8, 5.0, 4.08, 3.4, 2.93, 2.6, 2.36, 2.18]
```

Peaks at 1.618 and 2.414: the best region moves, so no UMP test exists.

Note:
The ratio rises to a peak and falls back towards one in both tails. Against theta one equal to 1 it peaks at the golden ratio, 1.618; against 2 it peaks at 2.414. So the most powerful region at a small α is a short interval that moves with the alternative. Heavy tails make a huge observation plausible under every θ, so it is weak evidence for any particular one.

### The null on the boundary {#boundary book=d-four-counterexamples-to-the-optimality-story}

$X_i \sim N(\mu, 1)$ with $\mu \ge 0$; test $H_0: \mu = 0$. Then $\hat\mu = \max(\bar x, 0)$ and

$$-2\log\lambda = \begin{cases} n\bar x^2 & \bar x > 0 \\ 0 & \bar x \le 0 \end{cases}$$

- Half the time the statistic is exactly 0: an equal mixture of a point mass at 0 and $\chi^2_1$
- The $\chi^2_1$ cut-off 3.84 gives size 0.025, not 0.05; the right cut-off is $1.645^2 = 2.71$

> [!QUESTION] Where does this happen in practice?
> Testing whether a variance or a treatment effect that cannot be negative is zero.

Note:
Wilks assumed the estimate can move freely around the true value. Here half the time it is pinned at zero, and the statistic is zero. The naive chi-square cut-off then rejects only 2.5% of the time, so the test is too conservative and loses power. The fix is to use the mixture's own cut-off, 2.71.

# Summary

Note:
We close with the ideas to keep, the formulas, a decision guide, and the handover to the next chapter.

### Key ideas {#key-ideas video=where-next book=s-stepping-up}

- For two exact hypotheses, rejecting for a large likelihood ratio is most powerful at its size
- The generalised ratio compares the best the null can do with the best overall
- Wilks: $-2\log\lambda$ is approximately $\chi^2_r$, under regularity conditions
- A monotone likelihood ratio makes the one-sided test UMP
- Two-sided alternatives have no UMP test

Note:
Five ideas. The lemma gives a proof, not a comparison. The generalised ratio extends the idea to composite hypotheses, and for the normal mean and the t test it is exact. Wilks calibrates the rest, with conditions. Monotone ratios carry optimality across a one-sided range, and stop there.

### Formulas to remember {#formulas-summary book=s-stepping-up}

$$\Lambda(x) = \frac{L(\theta_1 \mid x)}{L(\theta_0 \mid x)}, \qquad \lambda(x) = \frac{\sup_{\Theta_0} L(\theta \mid x)}{\sup_{\Theta} L(\theta \mid x)}$$

| Setting | Statistic | Null law |
|---|---|---|
| Normal mean, known σ | $Z^2$ | $\chi^2_1$ exactly |
| Normal mean, unknown σ | $t$ | $t_{n-1}$ exactly |
| General, regular model | $-2\log\lambda$ | $\chi^2_r$ approximately |

Note:
The simple-versus-simple ratio, the generalised ratio, and three calibrations. Stress the words exactly and approximately in the last column. The first two rows need no large-sample theory; the third does, and the counterexamples showed what happens when its conditions fail.

### Which tool when? {#which-tool}

```mermaid
flowchart TD
  Q["Two exact hypotheses?"] -->|Yes| NP["Neyman-Pearson test"]
  Q -->|No| M["One-sided, monotone ratio?"]
  M -->|Yes| U["UMP one-sided test"]
  M -->|No| G["Generalised LR test"]
  G --> W["Exact law if known, else Wilks"]
```

Note:
A decision guide. With two exact hypotheses, use the lemma directly. With a one-sided composite alternative in a monotone ratio family, the same test is uniformly most powerful. Otherwise, use the generalised likelihood ratio and calibrate it by an exact law when you have one, Wilks when you do not, and check the conditions first.

### What comes next {#whats-next video=where-next book=s-stepping-up}

- The postgraduate tier: randomised tests, Karlin-Rubin, unbiased tests, and the likelihood ratio, Wald, and score trio
- All of today assumed a parameter you can slide continuously
- Next chapter: data that arrive as **counts in categories**, where Pearson's chi-square is the score test and $G^2$ its likelihood ratio twin

Note:
The postgraduate tier makes today's claims exact and derives the three statistics practice relies on. And every optimal test today assumed a continuous parameter. A great deal of real data arrives as counts in categories, and the next chapter picks up there, where the likelihood ratio and score statistics reappear under new names.
