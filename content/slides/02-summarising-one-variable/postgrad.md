---
title: Summarising one variable
subtitle: Every summary as a functional of the empirical measure
notes: |
  The earlier tiers compared means, medians, and spreads on a concrete
  sample, and collected facts about each one separately. This session puts
  every summary behind one construction, a functional of the empirical
  measure, and replaces "the median resists outliers" with a derivative you
  can compute.
---

# Introduction

From a list of separate facts to one framework.

Note:
Frame the session as unification. The audience already knows the results;
what they lack is the single object that generates them and the single
derivative that explains them.

### Separate facts, no common cause {#hook book=s-what-you-already-know video=empirical-measure}

Earlier courses established, one formula at a time:

- $\bar X$ and the sample median estimate their population versions
- $S^2$ needs the divisor $n - 1$
- The mean has breakdown point $0$; the median has $1/2$
- One reader at 97 pages moved the mean 7 pages and the median 0.5

> [!QUESTION] Why does an analyst need a framework?
> To judge an estimator you've never seen before.

Note:
List the facts as the audience learned them: separate formulas, separate
proofs, separate intuitions. Each is correct, but nothing explains why the
mean is fragile and the median is not. The goal today is one object that
generates every summary and one derivative that predicts robustness. For a
practitioner, that pays off when a vendor or a paper offers an estimator
you haven't seen before.

### What you already know {#known book=s-what-you-already-know}

- $X_1, \dots, X_n$ i.i.d. from $F$; a statistic is a measurable function of the sample
- $\mathbb{E}[S^2] = \sigma^2$ with divisor $n - 1$
- Breakdown points $0$ and $1/2$, stated without a general definition
- $\hat F_n(x) = n^{-1}\sum_i \mathbf{1}\{X_i \le x\}$, with $\mathbb{E}[\hat F_n(x)] = F(x)$
- Chebyshev's inequality bounds tails using only the variance

Note:
Run through these quickly. The empirical distribution function is the seed
of the whole session: it was unbiased at each point, and the next step is to
treat it as a probability measure in its own right. The breakdown point was
used informally; today it gets a precise definition and a theorem capping
it at one half.

### Roadmap {#roadmap}

The session builds in three steps:

1. **The plug-in framework:** the empirical measure, statistical functionals, and Glivenko-Cantelli
2. **Sensitivity:** the influence function, M-estimators, and Huber's loss
3. **Precision and failure:** quantile asymptotics, breakdown, and where the conditions bite

> [!KEY]
> Every summary is $T(\mathbb{P}_n)$. Its robustness is a property of $T$.

Note:
The first section builds the object. The second differentiates it, which
explains robustness locally, and uses that to design estimators between the
mean and the median. The third asks how precise quantiles are, defines
breakdown properly, and maps where each result fails. The key idea is the
thesis of the session; come back to it in the summary.

# The plug-in framework

One measure built from the data, and one rule for turning any population
quantity into a statistic.

Note:
This section defines the empirical measure, recasts every summary as a
functional evaluated at it, and gives the theorem that makes the plug-in
principle trustworthy.

## The empirical measure

### Mass 1/n on each observation {#empirical-measure book=s-the-empirical-measure-and-the-plug-in-principle video=empirical-measure}

$$\mathbb{P}_n = \frac{1}{n}\sum_{i=1}^{n}\delta_{X_i}$$

- A genuine probability measure, built from the data
- For any measurable $A$: $\mathbb{P}_n(A)$ averages $n$ i.i.d. Bernoulli$(P(A))$ indicators
- So $\mathbb{E}[\mathbb{P}_n(A)] = P(A)$ exactly, for every $A$
- $\hat F_n$ is the special case $A = (-\infty, x]$

Note:
Every observation contributes a point mass, and the empirical measure
averages them. It's a probability measure like any other, so anything you
can compute from P you can also compute from it. It's unbiased for P on
every set at once, which is the strongest sense of unbiasedness available.
The empirical distribution function from the undergraduate tier is this
measure evaluated on half-lines.

## Statistical functionals

### Every summary is a functional {#functionals book=s-the-empirical-measure-and-the-plug-in-principle video=plugin}

A **statistical functional** $T$ maps distributions to numbers:

| Summary | $T(F)$ |
|---|---|
| Mean | $\int x\,dF(x)$ |
| Median | $F^{-1}(1/2)$ |
| Variance | $\int (x - T_1(F))^2\,dF(x)$, with $T_1$ the mean |

The **plug-in principle**: sample statistic $= T(\mathbb{P}_n)$.

Note:
A functional takes a whole distribution and returns a number. The mean
integrates x, the median inverts F at one half, and the variance integrates
squared deviations from the mean functional. The plug-in principle says:
to get a statistic, evaluate the functional at the empirical measure. That
single rule produces every summary in the chapter.

### The plug-in principle, pictured {#plugin-picture book=s-the-empirical-measure-and-the-plug-in-principle video=plugin}

```mermaid
flowchart LR
  F["True P, unknown"] -->|apply T| TF["T(P): the target"]
  F -->|sample n points| Pn["Empirical ℙₙ"]
  Pn -->|apply the same T| TPn["T(ℙₙ): the statistic"]
  TPn -.->|close when ℙₙ ≈ P| TF
```

$T(\mathbb{P}_n)$ recovers $\bar X$ for the mean and the middle order
statistic for the median.

> [!QUESTION] Is every estimator a plug-in?
> Every summary here is, and so is every estimator later in the course:
> each one is $T(\mathbb{P}_n)$ for some $T$.

Note:
Two routes from the truth. Apply T to the true distribution and you get the
target. Sample, form the empirical measure, and apply the same T, and you
get the statistic. Everything rests on the dotted arrow: if the empirical
measure resembles P, then T of one resembles T of the other, at least for
well-behaved T. The next slide is the theorem behind that resemblance.

## Glivenko-Cantelli

### The fundamental theorem of statistics {#glivenko book=s-the-empirical-measure-and-the-plug-in-principle video=glivenko}

**Glivenko-Cantelli.** For i.i.d. real-valued $X_1, X_2, \dots$ with
distribution $F$:

$$\sup_{x \in \mathbb{R}} |\hat F_n(x) - F(x)| \xrightarrow{\text{a.s.}} 0$$

- Uniform over $x$, not only pointwise
- No moment condition: any distribution function on $\mathbb{R}$
- Proof idea: bracket $F$ with $k$ quantile points, then a union bound with Hoeffding

Note:
This is why the plug-in principle can be trusted. The whole empirical
distribution function converges uniformly to F, almost surely, for every F,
with no moments required. That's why it's called the fundamental theorem of
statistics. The proof in the deeper section brackets the real line with k
quantile points, so uniform convergence reduces to finitely many Bernoulli
averages, each controlled by Hoeffding's inequality.

### How fast? The DKW band {#dkw book=d-glivenko-cantelli-from-scratch-with-a-rate}

Glivenko-Cantelli gives no rate. The DKW inequality does:
$P(D_n > \epsilon) \le 2e^{-2n\epsilon^2}$.

```mermaid
xychart-beta
  title "95% band half-width ε for the whole of F"
  x-axis "Sample size n" [25, 50, 100, 200, 500, 1000]
  y-axis "ε" 0 --> 0.3
  line [0.272, 0.192, 0.136, 0.096, 0.061, 0.043]
```

> [!QUESTION] Can I use this as a confidence band at work?
> Yes. At $n = 100$, $\hat F_n \pm 0.136$ covers all of $F$ with probability
> at least 0.95, whatever $F$ is.

Note:
Set two e to the minus two n epsilon squared equal to 0.05 and solve:
epsilon is the square root of log 40 over 2n. At n equals 100 that's about
0.136, and it shrinks like one over root n. This is a distribution-free
band for the entire distribution function, useful for checking a fitted
model against data without assuming a shape. Glivenko-Cantelli alone
couldn't give this; it guarantees convergence but not speed.

# Sensitivity and robust estimation

Convergence as $n \to \infty$ says nothing about one bad observation at
finite $n$. The influence function does.

Note:
This section differentiates functionals. The influence function explains
why the mean is fragile and the median is not, and it guides the design of
M-estimators between the two.

## The influence function

### Contaminate, then differentiate {#influence-def book=s-the-influence-function video=influence-def}

Mix a point mass at $x$ into $F$: $F_{\epsilon, x} = (1 - \epsilon)F + \epsilon\delta_x$.

$$IF(x; T, F) = \lim_{\epsilon \to 0^+} \frac{T(F_{\epsilon,x}) - T(F)}{\epsilon}$$

- A Gateaux derivative of $T$ at $F$, in the direction $\delta_x - F$
- It measures the effect of an infinitesimal contamination placed at $x$

> [!QUESTION] Why infinitesimal, when real contamination isn't?
> It gives a local, computable answer. The breakdown point covers large
> contamination later.

Note:
The construction is a directional derivative. Take the true distribution,
mix in a tiny mass epsilon at a point x, and ask how fast T moves as epsilon
leaves zero. Plot that rate against x and you see how sensitive the
functional is to a single observation at each location. It's local by
design; the breakdown point, later, handles large fractions of bad data.

### The mean: unbounded influence {#if-mean book=s-the-influence-function video=if-mean}

With $T(F) = \int y\,dF(y)$, the contaminated mean is exactly linear in
$\epsilon$:

$$T(F_{\epsilon,x}) = (1-\epsilon)\mu + \epsilon x$$

$$IF(x; \text{mean}, F) = x - \mu$$

- Unbounded in $x$
- A tiny contamination placed far enough out moves the mean arbitrarily far
- The formal content behind breakdown point $0$

Note:
The derivation is one line, because the mean is linear in the distribution.
The influence function is x minus mu, a straight line through the mean with
slope one. As x goes to infinity, so does the influence. That's the precise
version of the 97-page reader dragging the mean: the further out the value,
the harder it pulls, without limit.

### The median: bounded influence {#if-median book=s-the-influence-function video=if-median}

For $F$ with density $f$ continuous and positive at $\theta = F^{-1}(1/2)$:

$$IF(x; \text{median}, F) = \frac{\operatorname{sign}(x - \theta)}{2f(\theta)}$$

- Derivation: differentiate $F_{\epsilon,x}(T(F_{\epsilon,x})) = 1/2$ in $\epsilon$ at $0$
- Bounded by $1/(2f(\theta))$, whatever $x$ is
- Only the side of $\theta$ matters, not the distance

> [!KEY]
> A bounded influence function is the formal content of robustness.

Note:
For the median, differentiate the defining equation implicitly. If x is
above the median, the point mass contributes nothing to the distribution
function at the median, and the chain rule gives one over two f of theta.
Below, the sign flips. The influence is capped: a point immediately past the
median and a point at infinity have the same effect. That's why the median
barely moved when the reader read 97 pages.

### Three influence functions at the normal {#if-picture book=d-influence-functions-derived-and-checked}

```mermaid
xychart-beta
  title "IF at the standard normal: mean, Huber k = 1.345, median"
  x-axis "x" ["-3", "-2.5", "-2", "-1.5", "-1", "-0.5", "0", "0.5", "1", "1.5", "2", "2.5", "3"]
  y-axis "IF" -3 --> 3
  line [-3, -2.5, -2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3]
  line [-1.637, -1.637, -1.637, -1.637, -1.217, -0.609, 0, 0.609, 1.217, 1.637, 1.637, 1.637, 1.637]
  line [-1.253, -1.253, -1.253, -1.253, -1.253, -1.253, 0, 1.253, 1.253, 1.253, 1.253, 1.253, 1.253]
```

Steepest line: mean. Capped at ±1.64: Huber. Step at ±1.25: median.

Note:
Here the three influence functions sit side by side at the standard normal.
The mean's is the diagonal, rising forever. The median's is a step of height
one over two phi of zero, about 1.25, which Hampel showed is the smallest
possible worst-case influence among location M-estimators consistent at the
normal. Huber's sits between: it follows the mean near the centre and caps
at about 1.64 beyond k equals 1.345. The step in the median's line is drawn
through zero only because the chart joins points.

### Influence predicts variance {#if-variance book=d-influence-functions-derived-and-checked}

A von Mises expansion: $T(\mathbb{P}_n) \approx T(F) + n^{-1}\sum_i IF(X_i; T, F)$,
with $\mathbb{E}_F[IF] = 0$. When the remainder is $o_p(n^{-1/2})$:

$$\sqrt{n}\big(T(\mathbb{P}_n) - T(F)\big) \xrightarrow{d} N\big(0, \mathbb{E}_F[IF^2]\big)$$

- Mean: $\mathbb{E}[(X-\mu)^2] = \sigma^2$
- Median: $1/(4f(\theta)^2)$, matching the quantile theorem later

> [!QUESTION] Is the remainder condition automatic?
> No. It has to be proved case by case; the expansion is a heuristic until
> then.

Note:
The influence function also predicts precision. Linearise the statistic as
the truth plus an average of influence values, and the central limit theorem
gives asymptotic variance equal to the expected squared influence. For the
mean that's sigma squared, as expected. For the median it's one over four f
squared, which the quantile theorem in the next section confirms. Be honest
about the caveat: the remainder must be shown to be small for each
functional.

## M-estimators

### Mean and median as one family {#m-estimators book=s-m-estimators-and-huber-s-loss video=m-estimators}

$$\hat\theta = \operatorname*{arg\,min}_\theta \sum_{i=1}^{n} \rho(X_i - \theta), \qquad \text{equivalently } \sum_{i=1}^{n} \psi(X_i - \hat\theta) = 0, \; \psi = \rho'$$

| Loss $\rho(u)$ | $\psi(u)$ | Estimator |
|---|---|---|
| $u^2/2$ | $u$ | Mean |
| $\lvert u \rvert$ | $\operatorname{sign}(u)$ | Median |

The shape of $\psi$ is the shape of the influence function.

Note:
An M-estimator minimises a sum of losses, or equivalently solves an
estimating equation in psi, the derivative of the loss. Squared loss gives
psi equal to u and recovers the mean. Absolute loss gives psi equal to the
sign and recovers the median. Point out that psi matches the influence
functions on the previous slides: the influence function of an M-estimator
is psi rescaled. So choosing a loss is choosing an influence function.

### Huber's loss {#huber book=s-m-estimators-and-huber-s-loss video=m-estimators}

$$\rho_k(u) = \begin{cases} u^2/2 & |u| \le k \\ k|u| - k^2/2 & |u| > k \end{cases}$$

$$\psi_k(u) = \max(-k, \min(k, u))$$

- Quadratic near the centre: mean-like
- Linear with capped slope in the tails: median-like
- $\psi_k$ bounded by $k$, so the influence function is bounded for any finite $k$

Note:
Huber's loss joins the two. Within k of the centre it's squared loss, so it
behaves like the mean and uses the size of each deviation. Beyond k it grows
linearly, so psi is clipped at plus or minus k and no single point can pull
harder than k. That's a bounded influence function by construction, for any
finite tuning constant.

### The tuning constant is a dial {#huber-trade-off book=s-m-estimators-and-huber-s-loss}

```mermaid
flowchart LR
  A["k → 0: median-like, robust, less efficient"] --> B["k = 1.345: 95% efficiency at the normal, bounded IF"] --> C["k → ∞: mean, efficient, unbounded IF"]
```

- $k \to \infty$ recovers the mean's efficiency and its unbounded influence
- $k \to 0$ recovers the median's robustness

> [!QUESTION] Can some $k$ get both efficiency and robustness?
> No. It's a dial between two failure modes, not a way around the trade-off.

Note:
The conventional choice, k equals 1.345 in standard deviation units, gives
95 percent efficiency relative to the mean when the data really is normal,
and a worst-case influence of about 1.64. You give up 5 percent efficiency
under the ideal model and buy protection against contamination. In practice,
standardise residuals by a robust scale estimate before applying k, so the
constant means the same thing across datasets.

# Precision and failure

How precisely quantiles are estimated, how much bad data any estimator can
take, and where every result here stops holding.

Note:
Three topics close the content. Quantile asymptotics show that means and
quantiles depend on different features of F. The breakdown point gets its
proper definition and a ceiling. Then the conditions that bite.

## Asymptotics of sample quantiles

### Asymptotic normality of sample quantiles {#quantile-asymp book=s-asymptotic-normality-of-sample-quantiles video=quantile-asymp}

For $F$ differentiable at $\xi_p = F^{-1}(p)$ with $f(\xi_p) > 0$:

$$\sqrt{n}\left(\hat\xi_p - \xi_p\right) \xrightarrow{d} N\left(0, \frac{p(1-p)}{f(\xi_p)^2}\right)$$

- $p(1-p)$: from $\hat F_n(\xi_p)$ as an average of Bernoulli indicators
- $1/f(\xi_p)^2$: converts fluctuation in $\hat F_n$ to fluctuation along the $x$-axis
- Proof idea: the Bahadur representation links the order statistic to $\hat F_n$

Note:
State the theorem and then explain the two factors, because they carry all
the intuition. The binomial variance p times one minus p is how much the
fraction below the true quantile fluctuates. Dividing by f squared converts
that vertical wobble into horizontal error, through the local slope of F. A
steep F, meaning a high density, pins the quantile; a flat F lets it drift.

### A flat density makes quantiles hard {#quantile-variance book=s-asymptotic-normality-of-sample-quantiles}

```mermaid
xychart-beta
  title "Asymptotic variance p(1−p)/f(ξₚ)² at the standard normal"
  x-axis "p" [0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95]
  y-axis "n × variance" 0 --> 5
  line [4.466, 2.922, 2.041, 1.737, 1.608, 1.571, 1.608, 1.737, 2.041, 2.922, 4.466]
```

The median is easiest ($\pi/2 \approx 1.57$); tail quantiles sit where the
density is thin.

> [!QUESTION] Why do my p95 latency estimates jump around so much?
> The density is thin out there, so $1/f(\xi_p)^2$ is large. Use more data
> for tail quantiles.

Note:
At the standard normal, the median has asymptotic variance pi over two, and
the 5th and 95th percentiles have nearly three times that. Compare the mean,
whose variance is sigma squared over n regardless of where any quantile sits:
means depend on global spread, quantiles on local density. The practical
lesson for anyone monitoring p95 or p99 metrics is that tail quantiles need
far larger samples to stabilise than medians.

### The median needs no moments {#median-no-moments book=d-the-sample-median-from-first-principles}

For the median, $p = 1/2$:

$$\sqrt{n}\,(\hat\xi_n - \xi) \xrightarrow{d} N\!\left(0, \frac{1}{4f(\xi)^2}\right)$$

- Proof: $P(\hat\xi_n \le \xi + t/\sqrt{n})$ is a binomial tail; apply Lindeberg-Feller
- Only differentiability of $F$ at one point is used
- Cauchy: $f(0) = 1/\pi$ gives variance $\pi^2/4$, while $\bar X$ doesn't converge

Note:
The median case has a direct proof. The median is below a threshold exactly
when at least half the observations are, which is a binomial event, and a
triangular-array central limit theorem finishes it. Only the local
behaviour of F at the median matters. That's why the median works for the
Cauchy distribution, where the sample mean never settles: no moments are
needed.

## Breakdown, defined properly

### The finite-sample breakdown point {#breakdown-def book=s-breakdown-point-defined-properly video=breakdown}

Replace $m$ of the $n$ points to form $x'$:

$$\epsilon_n^*(T_n, x) = \frac{1}{n}\min\left\{ m : \sup_{x'} \|T_n(x') - T_n(x)\| = \infty \right\}$$

- Mean: $m = 1$ suffices, so $\epsilon_n^* = 1/n \to 0$
- Median: fewer than half corrupted leaves genuine values on each side, so $\epsilon_n^* \to 1/2$

> [!QUESTION] How does this differ from the influence function?
> Influence is local and infinitesimal; breakdown is global. A 1% trimmed
> mean has bounded influence but breaks at about 1%.

Note:
The definition makes the undergraduate statement precise: the smallest
corrupted fraction that can send the estimator off to infinity. For the
mean, one point is enough. For the median, the adversary needs about half.
Stress that influence and breakdown measure different things. A lightly
trimmed mean has a bounded influence function, yet moving one more point
than it trims breaks it. Locally robust and globally fragile.

### Nothing equivariant beats one half {#breakdown-bound book=d-the-breakdown-bound-proved}

**Theorem.** If $T_n(x + v\mathbf{1}) = T_n(x) + v$ for all real $v$, then
$\epsilon_n^*(T_n, x) \le \lfloor (n+1)/2 \rfloor / n$.

```mermaid
flowchart LR
  Y["Corrupted sample y"] -->|agrees with x on S| A["An m-corruption of x"]
  Y -->|shift by v| Z["y − v·1"]
  Z -->|agrees with x on S′| B["Also an m-corruption of x"]
```

The two estimates differ by $v$, so one moves at least $|v|/2$.

Note:
The proof is a symmetry argument. Build one sample that agrees with the
original on one set of positions, and whose shift agrees with the original
on another, disjoint set. Both are corruptions of the original with about
half the points changed. Equivariance forces their estimates to differ by
v, so one of them moves by at least half of v, and v can be as large as you
like. The median attains the bound.

## Where the conditions bite

### Four places the results fail {#conditions book=s-where-the-conditions-bite video=conditions}

- **$f(\theta) > 0$.** A vanishing density at the median breaks the influence bound and the $\sqrt{n}$ limit
- **Discrete $F$.** A jump at $\xi_p$ breaks quantile asymptotics
- **Huber's $k$ isn't free.** No finite $k$ gets the mean's full efficiency at the normal
- **Glivenko-Cantelli has no rate.** DKW bounds a probability, not the almost sure rate

> [!QUESTION] Does the discrete case matter at work?
> Yes. Ratings, counts, and rounded times have atoms.

Note:
Walk through each failure. A density that vanishes at the median, from a
flat region or a gap between mixture components, breaks both the influence
bound and the normal limit. Atoms break quantile asymptotics outright: for
Bernoulli one half data, the sample median flips between 0 and 1 forever.
Huber's constant can't escape the trade-off: a bounded influence function needs a finite k, and every finite k gives up some efficiency at the normal. And Glivenko-Cantelli
guarantees convergence without saying how fast.

# Summary

The framework in four slides.

Note:
Close by restating the thesis, collecting the formulas, giving a decision
guide, and pointing ahead.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- Every summary is a functional evaluated at the empirical measure, $T(\mathbb{P}_n)$
- Glivenko-Cantelli: $\hat F_n \to F$ uniformly, almost surely, for every $F$
- A bounded influence function is the formal content of local robustness
- M-estimators trade efficiency against robustness through $\psi$
- Quantile precision depends on local density; mean precision on global spread
- No translation-equivariant estimator breaks down later than half

Note:
Six statements carry the session. The plug-in principle builds every
estimator, and Glivenko-Cantelli justifies it. The influence function
explains robustness locally, and M-estimators let you choose it. Quantiles
and means fail in different places because they depend on different
features of F. And the breakdown point has a hard ceiling of one half.

### Formulas and comparison {#formulas book=s-the-influence-function}

$$IF(x; T, F) = \lim_{\epsilon \to 0^+} \frac{T((1-\epsilon)F + \epsilon\delta_x) - T(F)}{\epsilon}, \qquad \sqrt{n}(\hat\xi_p - \xi_p) \xrightarrow{d} N\left(0, \frac{p(1-p)}{f(\xi_p)^2}\right)$$

At the standard normal, the three estimators compare as follows:

| Estimator | $IF(x)$ | Worst-case influence | Efficiency |
|---|---|---|---|
| Mean | $x - \mu$ | Unbounded | 100% |
| Huber, $k = 1.345$ | $\psi_k(x)/(2\Phi(k) - 1)$ | 1.64 | 95% |
| Median | $\operatorname{sign}(x)/(2\phi(0))$ | 1.25 | 64% |

Breakdown: the mean's is $1/n \to 0$; the median's tends to $1/2$, the ceiling.

Note:
Leave this up while people copy it. The two formulas are the definition of
influence and the quantile limit. The table puts the three location
estimators side by side at the standard normal: Huber buys a bounded
influence function for 5 percent of the mean's efficiency, and the median
has the smallest worst-case influence but keeps only about two-thirds of the
efficiency. The last line is the global measure: the mean breaks at one
point, and the median holds until half, the most any equivariant estimator
can manage.

### Which estimator when? {#which-when}

```mermaid
flowchart TD
  A["Estimating a centre"] --> B{"Trust the model, light tails?"}
  B -->|Yes| C["Mean: most efficient"]
  B -->|No| D{"Need the smallest worst-case influence?"}
  D -->|Yes| E["Median"]
  D -->|No| F["Huber M-estimator"]
```

> [!QUESTION] How much do I lose using the median on clean normal data?
> About a third: its asymptotic variance is $\pi/2$ times the mean's. For
> symmetric unimodal data it never loses more than two-thirds.

Note:
The decision guide. Clean, light-tailed data favours the mean. If the
priority is the smallest possible effect from any single bad point, the
median wins: Hampel showed its worst-case influence is the smallest among
location M-estimators consistent at the normal. In between, Huber's
estimator keeps 95 percent of the mean's efficiency with bounded influence. The question quotes the efficiency results from the deeper
section.

### What comes next {#whats-next book=s-stepping-up}

- Every functional today summarises **one** variable
- Next chapter: correlation, and how two quantities move together
- Further on: contamination as a fixed fraction in high dimensions, against an adversary who knows your estimator
- Also: quantile sketches for streams too large to store, and summaries under privacy

Note:
Close with two directions. Within the course, the next chapter moves from
one variable to two, because most real questions are about relationships.
Beyond it, research on robust estimation scales today's question up:
contamination that isn't infinitesimal, data in many dimensions, adversaries
who see your method in advance, and settings where you only get a sketch or
a private summary of the data.
