---
title: Many tests at once
subtitle: The Benjamini-Hochberg theorem, empirical Bayes, and inference after selection
notes: |
  The undergraduate tier handed you Benjamini-Hochberg as an algorithm to trust. Today we prove it, find exactly where the proof needs an assumption, read the false discovery rate as a posterior probability, and face the harder multiplicity of testing what the data chose.
---

# Introduction

Prove the guarantee, then push past it.

Note:
This talk has three movements: a proof, a reinterpretation, and a new kind of multiplicity. Each one ends at a condition that can fail, and we say what fails.

### Twenty thousand genes, one list {#hook video=open-questions book=s-what-you-already-know}

- A geneticist screens 20,000 genes and reports a list at $q = 0.10$
- The software ran Benjamini-Hochberg on correlated test statistics
- Her collaborator asks which listed gene is most likely a false lead

> [!QUESTION] Does BH answer any of these questions?
> It bounds the average false share of the list under a dependence condition. It says nothing about any single gene. Both gaps are today's subject.

Note:
Frame the talk with three questions a collaborator would ask. Is the 10% bound still valid when gene expressions are correlated? Under what condition, exactly? And what is the chance that this particular gene is a false discovery? The undergraduate tier could not answer any of them. By the end you will be able to answer all three, and name the fourth question, about genes chosen by a model, that needs different machinery.

### What you already know {#already-know video=open-questions book=s-what-you-already-know}

- BH rejects $H_{(1)}, \dots, H_{(k)}$ for the largest $k$ with $p_{(k)} \le (k/m)q$
- $\text{FDR} = \mathbb{E}[V/\max(R,1)]$ for $V$ false among $R$ rejections
- A true simple null's p-value is $\text{Uniform}(0,1)$
- Boole's inequality gives Bonferroni and Holm under any dependence
- A martingale's conditional expected next value equals its current value

Note:
These are the prerequisites. The BH rule and the definition of FDR come from the undergraduate tier. Uniformity of null p-values is the only distributional fact the main proof uses. Boole's inequality is the contrast: it gave family-wise control for free, and nothing so cheap works for FDR. The martingale fact returns at the very end, in the knockoff proof.

### The road ahead {#roadmap}

The talk climbs in four steps.

```mermaid
flowchart LR
  A["The BH theorem"] --> B["Dependence: PRDS and BY"]
  B --> C["FDR as empirical Bayes"]
  C --> D["Selective inference and knockoffs"]
  D --> E["Summary"]
```

Note:
First we prove the BH theorem with a single leave-one-out device. Then we weaken independence to positive regression dependence, and pay a harmonic-number price for arbitrary dependence. Then we read FDR in the two-groups model and estimate the null proportion. Finally we leave pre-specified families behind for hypotheses chosen by the data: the polyhedral lemma and knockoffs.

# The Benjamini-Hochberg theorem

One lemma carries the proof.

Note:
This section states the theorem, proves it through a leave-one-out lemma, and then asks how much of independence it really used.

## Independence

### The theorem {#bh-theorem video=bh-theorem book=s-the-benjamini-hochberg-theorem}

**Theorem.** Let $p_1, \dots, p_m$ be p-values, $m_0$ of them true nulls, each true one $\text{Uniform}(0,1)$ and independent of the rest. BH at level $q$ gives

$$\text{FDR} = \mathbb{E}\left[\frac{V}{\max(R,1)}\right] \le \frac{m_0}{m}q \le q$$

with equality when every null p-value is exactly uniform.

> [!QUESTION] Why is this harder than Bonferroni?
> $V/R$ is a ratio of dependent random counts. Boole's inequality bounds a union, not a ratio.

Note:
State the theorem carefully. Each true null must be independent of all the other p-values; the alternatives can depend on each other in any way. The bound has the factor m zero over m, which matters later because it is slack that an estimate of the null proportion can recover. The difficulty is the denominator. R depends on every p-value, including the null one in the numerator, so there is no union to bound.

### Step-up procedures and the leave-one-out device {#step-up book=d-the-leave-one-out-lemma-and-the-exact-bh-identity}

Thresholds $t_1 \le \dots \le t_m$; BH has $t_k = qk/m$. With $N(t) = \#\{j : p_j \le t\}$,

$$R = \max\{k : N(t_k) \ge k\}, \qquad \text{reject all } p_j \le t_R$$

- $R$ is coordinatewise nonincreasing in $p$
- $R_i$: the rejection count with $p_i$ replaced by $0$
- $R_i$ depends on $p_{-i}$ alone, and $R_i \ge 1$

Note:
Write BH as a step-up procedure with general thresholds, because the same lemma serves the adaptive procedure later. Two facts matter. Raising any p-value can only lower the count below every threshold, so R is monotone. And R sub i, the count after zeroing p sub i, is a function of the other p-values only. That separation of p sub i from everything else is the whole trick.

### Lemma 1: leave one out {#leave-one-out video=leave-one-out book=d-the-leave-one-out-lemma-and-the-exact-bh-identity}

**Lemma.** $H_i$ is rejected if and only if $p_i \le t_{R_i}$, and on that event $R = R_i$.

- $N \le N^{(i)}$ pointwise, so $R \le R_i$
- $N(t) = N^{(i)}(t)$ for $t \ge p_i$
- If $p_i \le t_{R_i}$: $N(t_{R_i}) \ge R_i$, so $R = R_i$
- If rejected: $p_i \le t_R \le t_{R_i}$

> [!WARNING]
> Build the threshold from $R_i$, not from a count of other p-values below $p_i$. With $(0.06, 0.09)$ at $q = 0.1$, BH rejects both, yet $0.06 > 0.1/2$.

Note:
The lemma turns the global step-up rule into a comparison of one p-value with a threshold built from everyone else. The proof is four lines, all on the slide. Stress the warning, because it is the common wrong version. Counting the other p-values below p sub i gives a sufficient condition for rejection, not a necessary one. In the two-value example, R sub 1 is 2, and 0.06 is below 2 times 0.1 over 2, as the lemma requires.

### The proof in two lines {#fdr-check video=fdr-check book=d-the-leave-one-out-lemma-and-the-exact-bh-identity}

By Lemma 1, on rejection $R = R_i \ge 1$:

$$\frac{V}{\max(R,1)} = \sum_{i \in I_0}\frac{\mathbf{1}\{p_i \le qR_i/m\}}{R_i}$$

Condition on $p_{-i}$; $R_i$ is fixed and $p_i$ is uniform, so each term has mean $\le (qR_i/m)/R_i = q/m$.

$$\text{FDR} \le m_0 \cdot \frac{q}{m}$$

> [!QUESTION] What does the global null give?
> Every rejection is false, so FDR $= P(R \ge 1) = q$ exactly: Simes' test, with its exact size, for free.

Note:
Here I sub 0 is the set of true nulls. The lemma lets us rewrite V over R as a sum over true nulls of an indicator over R sub i. Conditioning on the other p-values freezes R sub i, and uniformity of p sub i gives probability q R sub i over m. The R sub i cancels. Under the global null, the identity becomes Simes' test, whose direct proof by induction is fiddly. A simulation with m equal to 20 and 15 nulls returns 0.075, matching the exact value.

## Dependence

### Positive regression dependence (PRDS) {#prds video=dependence book=s-the-benjamini-hochberg-theorem}

A set $D \subseteq [0,1]^m$ is **increasing** if $x \in D$, $y \ge x$ imply $y \in D$. The vector $p$ is **PRDS on $I_0$** if, for every increasing $D$ and $i \in I_0$,

$$t \mapsto P(p \in D \mid p_i = t) \ \text{is nondecreasing}$$

- Loosely: a small null p-value can't make others more likely to be large
- Holds for one-sided p-values from Gaussians with nonnegative null correlations
- Benjamini and Yekutieli (2001): plain BH still gives $\text{FDR} \le (m_0/m)q$

Note:
PRDS is the realistic replacement for independence. It covers the common case of many one-sided comparisons against a shared control, where test statistics are positively correlated. The procedure does not change at all. What changes is the proof, which can no longer condition the null p-value away from the rest, and has to use monotonicity instead.

### Why PRDS suffices: a telescoping sum {#prds-proof video=dependence book=d-positive-regression-dependence-a-telescoping-proof}

Fix $i \in I_0$. With $t_k = qk/m$ and $P(p_i \le t_k) \le t_k$:

$$\text{FDR}_i \le \frac{q}{m}\sum_{k=1}^m P(R = k \mid p_i \le t_k)$$

- $D_k = \{R \le k\}$ is increasing because $R$ is nonincreasing in $p$
- PRDS gives $P(R = k \mid p_i \le t_k) \le a_k - a_{k-1}$, with $a_k = P(D_k \mid p_i \le t_k)$
- The sum telescopes to $a_m = 1$, so $\text{FDR}_i \le q/m$

Note:
Split the null's contribution by the value of R. The first factor is at most t sub k, which cancels the one over k and leaves q over m. The rest is a sum of conditional probabilities that would be at most one under independence. PRDS supplies the inequality that makes consecutive terms telescope. For k equal to 1, the term below vanishes because p sub i at most q over m forces a rejection.

### Where PRDS fails {#prds-fails video=dependence book=d-positive-regression-dependence-a-telescoping-proof}

- Two-sided p-values $2(1 - \Phi(|Z_j|))$ are not monotone in $Z_j$, so correlated Gaussians fall outside PRDS
- Dobriban (2026): a factor model with FDR above 0.0104 at nominal 0.01
- Lei (2026): for small $q$, some two-sided Gaussian model has FDR of order $q\sqrt{\log(1/q)}$
- So $\text{FDR}/q$ is unbounded as $q \to 0$

> [!QUESTION] Is two-sided testing with correlated statistics unusual?
> No. It is the default in a genome scan, which is why this matters.

Note:
For two decades the working belief was that BH controls FDR for two-sided Gaussian tests anyway. Two 2026 results settle it the other way. Dobriban gave a factor-model counterexample slightly above nominal. Lei showed the inflation ratio is unbounded as q goes to zero, with a matching upper bound for one-common-factor models. Any such counterexample must fall outside PRDS, consistent with the theorem we proved.

### Arbitrary dependence: Benjamini-Yekutieli {#by video=dependence book=d-arbitrary-dependence-where-the-harmonic-number-comes-from}

Under **any** dependence, BH at level $q$ has $\text{FDR} \le (m_0/m)\,q\,H_m$, with $H_m = \sum_{j=1}^m 1/j \approx \ln m + \gamma$.

```mermaid
xychart-beta
  title "The price of arbitrary dependence"
  x-axis "Number of tests m" [2, 10, 100, 1000, 10000, 20000]
  y-axis "Harmonic number Hₘ" 0 --> 11
  bar [1.5, 2.93, 5.19, 7.49, 9.79, 10.48]
```

Running BH at $q/H_m$ restores $\text{FDR} \le q$.

Note:
The proof bounds the expected value of an indicator over a random denominator by writing one over k as a telescoping sum, which removes the denominator's dependence on the null p-value, at the cost of the harmonic number. The chart shows the price. At a thousand tests the threshold shrinks by about 7.5. For our twenty thousand genes, by about 10.5. The next slide shows that this price cannot be avoided in general.

### The bound is attained {#by-tight book=d-arbitrary-dependence-where-the-harmonic-number-comes-from}

Take $m = m_0 = 2$, $p_1$ uniform, $q < 2/3$. Let $p_2 = T(p_1)$, where $T$ swaps $[0, q/2]$ and $[1 - q/2, 1]$ by $x \mapsto 1 - x$.

- $p_2$ is uniform, since $T$ preserves length
- Three disjoint events, each of probability $q/2$, each forcing a rejection
- $\text{FDR} = 3q/2 = qH_2$; a simulation at $q = 0.1$ returns 0.152

> [!KEY]
> The p-values avoid each other where BH's first threshold bites and coincide where the second does.

Note:
This construction shows the harmonic factor is not an artefact of the proof. The events are p one at most q over 2, p two at most q over 2, and both lying between q over 2 and q. They are disjoint, each has probability q over 2, and each leads BH to reject. Since every null is true, FDR is the probability of any rejection, three q over two. Whether a real correlation structure comes close to this worst case is exactly what you cannot know in advance.

# FDR as empirical Bayes

From a frequentist bound to a posterior probability.

Note:
BH controls an average over the list. This section answers the collaborator's question about a single gene, through the two-groups model.

### The two-groups model {#two-groups video=two-groups book=s-the-false-discovery-rate-as-an-empirical-bayes-quantity}

Test statistics $z_1, \dots, z_m$ come from a mixture:

$$f(z) = \pi_0 f_0(z) + (1-\pi_0) f_1(z), \qquad \text{fdr}(z) = \frac{\pi_0 f_0(z)}{f(z)}$$

- $\pi_0 = m_0/m$, the proportion of true nulls
- $f_0$: known null density; $f_1$: unknown non-null density
- $\text{fdr}(z)$: posterior probability that an observation at $z$ is null

> [!QUESTION] Isn't this Bayesian, with a prior I have to choose?
> The prior $\pi_0$ and the mixture $f$ are estimated from the thousands of $z_i$ themselves. That is what makes it empirical Bayes.

Note:
The two-groups model treats each hypothesis as null with probability pi zero. The local false discovery rate is Bayes' theorem applied to one observed z. Estimate f nonparametrically from all the z values, estimate pi zero, and you have a posterior probability for every gene. With twenty thousand genes, the data pin down the prior well, so no subjective choice is needed.

### Tail area against local {#tail-average video=tail-average book=s-the-false-discovery-rate-as-an-empirical-bayes-quantity}

With survival functions $S_0$ and $S$, the tail-area quantity BH controls is

$$\text{Fdr}(z_0) = \frac{\pi_0 S_0(z_0)}{S(z_0)} = \mathbb{E}_f\big[\text{fdr}(Z) \mid Z \ge z_0\big]$$

- Proof: $\pi_0 S_0(z_0) = \int_{z_0}^\infty \text{fdr}(z) f(z)\,dz$; divide by $S(z_0)$
- BH reaches a comparable bound without fitting $f$ (Efron, 2007)
- Storey (2003): the positive FDR of $\{Z \ge z_0\}$ is $P(H = 0 \mid Z \ge z_0)$

Note:
The identity is one line: write the null tail mass as an integral of the local fdr against the mixture density, then divide by the mixture's tail. So the tail-area Fdr is the average local fdr over the rejected region. BH and Efron's local quantity are two views of the same mixture: one fits the model and integrates, the other gets a comparable bound from sorted p-values alone.

### The average hides the edge {#fdr-picture book=d-adaptive-procedures-and-the-two-groups-reading}

Take $\pi_0 = 0.9$, $f_0 = N(0,1)$, $f_1 = N(2.5, 1)$.

```mermaid
xychart-beta
  title "Local fdr against tail-area Fdr"
  x-axis "Cut-off z" [1, 1.5, 2, 2.5, 3, 3.5, 4]
  y-axis "Probability null" 0 --> 1
  line [0.944, 0.828, 0.580, 0.283, 0.102, 0.031, 0.009]
  line [0.605, 0.417, 0.228, 0.101, 0.038, 0.013, 0.004]
```

At $z = 2$: $\text{Fdr} = 0.228$, but $\text{fdr} = 0.580$.

Note:
The upper line is the local fdr, the lower line the tail-area Fdr. A list cut at z equal to 2 is about 23% false overall. But a gene sitting right at the cut-off is more likely null than not, at 58%. At a cut-off of 3 the figures are 3.8% and 10.2%. This answers the collaborator: the genes nearest the threshold are the likeliest false leads. When results are acted on one at a time, report the local quantity.

### Storey's estimate of the null proportion {#storey video=storey book=s-the-false-discovery-rate-as-an-empirical-bayes-quantity}

For a tuning constant $\lambda \in (0,1)$, commonly 0.5:

$$\hat\pi_0(\lambda) = \frac{\#\{i : p_i > \lambda\}}{m(1-\lambda)}$$

- Alternatives' p-values concentrate near 0, so most $p_i > \lambda$ are nulls
- Mean at least $\pi_0$: a small conservative bias from alternatives above $\lambda$
- Adaptive BH: reject at $(k/m)(q/\hat\pi_0)$, recovering the slack in $(m_0/m)q$

> [!QUESTION] If 80% of my nulls are true, how much do I gain?
> The bound $(m_0/m)q$ was $0.8q$. Dividing by $\hat\pi_0 \approx 0.8$ spends the unused fifth.

Note:
Null p-values are uniform, so above lambda they spread flat with density m zero. Counting them and rescaling by one minus lambda estimates m zero, slightly high because a few alternatives land above lambda too. Plugging this in, instead of the pessimistic one, is the adaptive procedure. It rejects at least as much as BH whenever the estimate is below one.

### Making adaptive BH exact {#adaptive-exact video=storey book=d-adaptive-procedures-and-the-two-groups-reading}

Storey, Taylor, and Siegmund (2004) make two changes:

$$\hat\pi_0^{+} = \frac{1 + \#\{j : p_j > \lambda\}}{m(1-\lambda)}, \qquad t_k = \min\left\{\lambda,\ \frac{qk}{m\hat\pi_0^{+}}\right\}$$

- On $\{p_i \le \lambda\}$, $\hat\pi_0^{+}$ depends on $p_{-i}$ only, so Lemma 1 applies
- $\mathbb{E}[1/(1+B)] \le 1/(m_0(1-\lambda))$ for $B \sim \text{Bin}(m_0 - 1, 1-\lambda)$
- Result: $\text{FDR} \le q$ under independence

Note:
Without the two changes, a small estimate arising by chance lets the procedure reject too much. Adding one to the count and capping thresholds at lambda make the estimate a function of the other p-values on the only event where H sub i can be rejected. Then the same leave-one-out lemma applies, and a binomial identity finishes the proof. Both changes cost almost nothing when m is large. Watch for the same plus one in knockoffs.

# Selective inference and knockoffs

When the data choose the hypothesis.

Note:
Everything so far corrects error across a family fixed in advance. This section handles hypotheses that the data selected, first by conditioning on the selection, then by a symmetric construction.

## The polyhedral lemma

### Selecting, then testing {#selection video=polyhedral book=s-selective-inference-and-the-polyhedral-lemma}

The lasso at a fixed penalty $\lambda$:

$$\hat\beta(\lambda) = \operatorname*{arg\,min}_\beta\ \tfrac{1}{2}\lVert y - X\beta\rVert_2^2 + \lambda\lVert\beta\rVert_1$$

- The data choose an active set $\hat A$ and signs $\hat s$
- A naive p-value for a selected coefficient ignores that choice
- The same data pick the hypothesis and test it

> [!QUESTION] Why not split the data, select on half, test on the other?
> That works and is valid, but it discards half the information for each step. Conditioning keeps all of it.

Note:
This is the winner's curse in regression. The coefficients the lasso keeps are the ones that looked large in this sample, so a classical test on them is biased towards significance. Splitting the sample is the honest baseline. The polyhedral lemma conditions on the selection event instead, so all the data serve both purposes. The research tier weighs the two approaches.

### The polyhedral lemma {#polyhedral video=polyhedral book=d-the-polyhedral-lemma-and-the-truncated-normal-proved}

Let $y \sim N(\mu, \Sigma)$ and the selection event be $E = \{\Gamma y \le b\}$. For a contrast $\eta$, set $c = \Sigma\eta/(\eta^\top\Sigma\eta)$ and $z = (I - c\eta^\top)y$.

- $z$ is independent of $\eta^\top y$: their cross-covariance is $0$
- $E = \{V^-(z) \le \eta^\top y \le V^+(z),\ V^0(z) \ge 0\}$
- So, given $E$ and $z$, $\eta^\top y$ is $N(\eta^\top\mu, \eta^\top\Sigma\eta)$ truncated to $[V^-, V^+]$

Note:
Decompose y into its component along the contrast and an independent remainder z. Each row of the linear constraint becomes a bound on the contrast that depends only on z: an upper bound when the coefficient is positive, a lower bound when it is negative. Intersecting gives an interval. For the lasso at fixed lambda, the Karush-Kuhn-Tucker conditions supply Gamma and b. The proof needs Sigma known, because z must be computed.

### A truncated normal pivot, with numbers {#pivot-example video=polyhedral book=d-the-polyhedral-lemma-and-the-truncated-normal-proved}

Report the larger of $y = (2.1, 1.7) \sim N(\mu, I_2)$. Then $y_1$ is $N(\mu_1, 1)$ truncated to $[1.7, \infty)$.

$$p = \frac{1 - \Phi(2.1)}{1 - \Phi(1.7)} = \frac{0.0179}{0.0446} = 0.40$$

- Naive one-sided p-value: 0.018
- Selective 95% interval for $\mu_1$: $(-7.21, 3.84)$, against naive $2.1 \pm 1.96$

> [!KEY]
> The winner beat the runner-up by 0.4, so selection tells you little, and the interval is wide for that reason.

Note:
The probability integral transform of the truncated normal is uniform given the selection, so inverting it gives exact p-values and intervals. Here the selection event is y one at least y two, so the truncation point is 1.7. The naive p-value of 0.018 becomes 0.40. A simulation with two million draws confirms the pivot is uniform on the selected draws. This is the cost of conditioning.

### Where exactness stops {#polyhedral-limits video=empirical-null book=s-where-the-conditions-bite}

- The lemma needs $\lambda$ fixed independently of the data
- Cross-validated $\lambda$ uses the data twice
- The selection event is then no longer one polyhedron
- Almost every applied lasso analysis chooses $\lambda$ by cross-validation

> [!QUESTION] So is the polyhedral lemma useless in practice?
> No, but its exact guarantee covers a pre-specified $\lambda$. Extending it is a genuine open gap.

Note:
Be honest about the limitation. The truncated normal is exact for a fixed penalty. Once lambda is chosen by cross-validation, the selection event is a more complicated function of y, and the single-polyhedron calculation no longer describes the true conditional law. The next slide shows a construction that controls FDR in selection without conditioning at all.

## Knockoffs

### The knockoff filter {#knockoffs video=knockoffs book=s-knockoffs}

For each variable $X_j$, build a knockoff $\tilde X_j$:

- Swapping any pairs $(X_j, \tilde X_j)$ leaves the joint law of $(X, \tilde X)$ unchanged
- $\tilde X$ carries no information about $y$ beyond $X$
- Fit on $[X, \tilde X]$; for the lasso, $W_j = |\hat\beta_j| - |\hat\beta_{\tilde\jmath}|$
- A null variable's $W_j$ has a fair-coin sign

$$\tau = \min\left\{t > 0 : \frac{1 + \#\{j : W_j \le -t\}}{\#\{j : W_j \ge t\}} \le q\right\}$$

Note:
Knockoffs are fake variables that mimic the real ones' correlation structure but are known to be unrelated to the response. A real null variable and its knockoff are exchangeable, so which one wins is a coin flip. The count of negative W values estimates how many null variables sit among the positives above a threshold. Selecting the variables with W at least tau controls FDR at q in finite samples, with no asymptotics.

### Why knockoff+ controls FDR {#knockoff-proof video=knockoffs book=d-the-knockoff-guarantee-a-coin-flip-argument}

With $V^\pm(t)$ the null counts with $W_j \ge t$ or $W_j \le -t$:

$$\text{FDP} \le q \cdot \frac{V^{+}(\tau)}{1 + V^{-}(\tau)}$$

- At a fixed $t$, $V^+ \sim \text{Bin}(n_t, 1/2)$ gives $\mathbb{E}[V^+/(1+V^-)] = 1 - 2^{-n_t}$
- Revealing signs by increasing $|W_j|$ makes $V^+/(1+V^-)$ a supermartingale
- $\tau$ is a stopping time; optional stopping gives mean at most 1

> [!QUESTION] What does the "+1" buy?
> Without it, $V^+/V^-$ has no useful mean when $V^-$ can be zero. The same device appeared in Storey's estimate.

Note:
The first inequality is algebra using the definition of tau. The rest shows the ratio has mean at most one, even at the data-dependent tau. At a fixed threshold it is a binomial identity. To handle tau, reveal null signs from the smallest magnitude upward: the ratio is a supermartingale, tau is a stopping time, and optional stopping finishes. Model-X knockoffs need the joint law of X known, for any n and p.

### Where the conditions bite {#conditions-bite video=more-bites book=s-where-the-conditions-bite}

Each guarantee rests on a condition you cannot read off the output.

| Method | Needs | When it fails |
|---|---|---|
| BH | Independence or PRDS | Plain BH's FDR can exceed $q$; use BY |
| Two-groups fdr | $f_0$ correct | Correlation widens the null; use Efron's empirical null |
| Polyhedral lemma | Fixed $\lambda$, known $\Sigma$ | Cross-validated $\lambda$ breaks exactness |
| Knockoffs | Law of $X$ known well enough | Exchangeability fails silently |

Note:
Read the table as the honest fine print. Unmodelled correlation between test statistics inflates their variance, so fitting the theoretical standard normal as the null manufactures discoveries; Efron's empirical null estimates the null from the bulk of the data instead. And a misspecified model for X breaks knockoff exchangeability with no warning in the output. Every one of these is an assumption, not a diagnostic.

# Summary

Note:
We close with the ideas to keep, a map of which guarantee holds under which assumption, a guide for choosing, and what comes next.

### Key ideas {#key-ideas video=where-next}

- Leave-one-out turns step-up into one p-value against a threshold from the rest
- BH's FDR is exactly $(m_0/m)q$ under independence
- PRDS keeps the bound; arbitrary dependence costs a factor $H_m \approx \ln m$
- Local fdr is a posterior; tail-area Fdr averages it over the rejected region
- Storey's $\hat\pi_0$ recovers the slack $m_0/m$
- Selection needs conditioning (polyhedral lemma) or symmetry (knockoffs)

Note:
Read these as the arc of the talk. One lemma proved BH and its adaptive version. Dependence came in three grades: independence, PRDS, and arbitrary, with a harmonic price for the last. The two-groups model turned the frequentist bound into posterior language and showed why results near the threshold deserve suspicion. Selective inference and knockoffs handled hypotheses chosen by the data.

### The framework at a glance {#framework book=s-the-benjamini-hochberg-theorem}

The following table maps each procedure to its guarantee.

| Procedure | Controls | Under | Price |
|---|---|---|---|
| BH | $\text{FDR} \le (m_0/m)q$ | Independence or PRDS | None |
| Benjamini-Yekutieli | $\text{FDR} \le q$ | Any dependence | Threshold $\div H_m$ |
| Adaptive BH (STS) | $\text{FDR} \le q$ | Independence | Tuning $\lambda$ |
| Polyhedral lemma | Exact selective p-values | Gaussian, fixed $\lambda$, known $\Sigma$ | Wide intervals |
| Knockoff+ | $\text{FDR} \le q$, finite sample | Exchangeable knockoffs | Constructing $\tilde X$ |

Note:
This is the reference card. Each row pairs a guarantee with the condition it needs and what it costs. The trade-off runs in one direction: weaker assumptions cost power. Benjamini-Yekutieli asks nothing about dependence and pays a log factor. Knockoffs ask nothing about the response model and pay in the construction of the knockoff matrix.

### Which method when {#which-tool}

A guide for a batch of hypotheses on your desk.

```mermaid
flowchart TD
  A["Was the family fixed before seeing data?"] --> B["Yes"]
  A --> C["No: chosen by a model"]
  B --> D["Is dependence independent or PRDS?"]
  D --> E["Yes: BH, or adaptive BH"]
  D --> F["Unknown: Benjamini-Yekutieli"]
  C --> G["Fixed λ, Gaussian: polyhedral lemma"]
  C --> H["Law of X known: knockoffs"]
```

Note:
Start by asking whether the hypotheses were fixed in advance. If so, you are in classical multiple testing: use BH or its adaptive version when you can vouch for independence or PRDS, and Benjamini-Yekutieli when you cannot. If a model chose them, use selective inference with a fixed penalty, or knockoffs when the covariate distribution is known. When individual results will be acted on, report local fdr as well.

### What comes next {#whats-next video=where-next book=s-stepping-up}

- **Research tier:** e-values that combine across analyses with no correction factor, whether these guarantees changed replication, and the winner's curse on public leaderboards
- **Next chapter:** testing one difference at a time is a poor way to describe a relationship; a model describes the whole thing at once

Note:
The research tier drops the assumption that the model, the dependence, and the selection are given. It replaces BH with e-values where dependence is arbitrary, asks whether decades of these guarantees changed replication rates, and meets the winner's curse at the scale of a leaderboard. The next chapter turns from many tests to one model: the linear model describes a whole relationship at once. Thank the audience and open the floor.
