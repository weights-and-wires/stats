---
title: Confidence intervals as inverted tests
subtitle: Duality, optimality, and what coverage does and does not promise
notes: |
  The undergraduate tier found pivots by trial. Today we replace that search with one theorem connecting confidence sets to hypothesis tests, ask which valid set is best, and then examine what a coverage guarantee does and does not say. Expect proofs that fit on one line and counterexamples that do not.
---

# Introduction

How do you report a guess together with how wrong it might be?

Note:
We open by naming the two questions the pivot method cannot ask, recall the tools you bring, and lay out the route.

### Where the pivot search stops {#where-it-stops book=s-what-you-already-know video=where-it-stops}

- Undergraduate method: standardise, recognise the distribution, invert
- It works, but hides two questions
- **Is there a best interval** among all valid ones?
- **What is a confidence statement** in an arbitrary model?
- One theorem answers both: confidence sets are inverted tests

> [!QUESTION] Why does "best" matter if every valid interval has 95% coverage?
> Because the whole parameter space has coverage 1 and tells you nothing. Validity is necessary, not sufficient.

Note:
Think of a model-validation review where someone asks why you used this interval and not another. Coverage alone can't settle it. We need a second criterion, and we need a definition of confidence that doesn't lean on the normal mean. Both come from the same correspondence with tests.

### What you already know {#already-know book=s-what-you-already-know}

- A model $\mathcal P = \{P_\theta : \theta \in \Theta\}$
- A pivot: distribution under $P_\theta$ free of $\theta$
- $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$, giving an asymmetric interval
- Fisher information $I(\theta)$ bounds how tightly an efficient estimator concentrates
- A sufficient statistic loses nothing, so intervals built on it lose nothing

Note:
Keep the sufficiency chapter in mind; it explains why the good intervals are functions of sufficient statistics, and it returns at the end when we discuss conditioning. The rest you've used since the undergraduate tier.

### Roadmap {#roadmap}

The session moves from construction to optimality to interpretation.

```mermaid
flowchart LR
  A["Inversion theorem"] --> B["Optimality and group structure"]
  B --> C["Exact, asymptotic, credible, fiducial"]
  C --> D["Where the conditions bite"]
  D --> E["Summary"]
```

Note:
First the inversion theorem, which is the definition of confidence in full generality. Then optimality: uniformly most accurate sets, and the group structure that explains why pivots exist. Then the meaning of a guarantee: exact against asymptotic coverage, and how credible and fiducial sets differ. Finally, the conditions behind each result.

# Confidence sets as inverted tests

One theorem replaces the search for pivots.

Note:
This section gives the general construction. Every interval you've seen so far is a special case.

## The inversion theorem

### Acceptance regions {#belt book=s-confidence-sets-as-inverted-acceptance-regions video=belt}

For each $\theta_0$, a level-$\alpha$ test of $H_0: \theta = \theta_0$ has an acceptance region $A(\theta_0) \subseteq \mathcal X$ with

$$P_{\theta_0}\big(X \in A(\theta_0)\big) \ge 1-\alpha$$

Define the set of parameters whose test accepts the observed data:

$$C(x) = \{\theta_0 : x \in A(\theta_0)\}$$

Note:
Fix the model and, for every candidate theta nought, pick any level-alpha test. Its acceptance region lives in the sample space. The confidence set lives in the parameter space and collects every theta nought whose test would accept the data you saw. Next slide: a picture.

### Reading the belt both ways {#belt-picture book=s-confidence-sets-as-inverted-acceptance-regions video=belt}

Normal mean, unit standard error, $A(\theta_0) = \theta_0 \pm 1.96$.

```mermaid
flowchart LR
  A["For each θ₀: accept x in θ₀ ± 1.96"] --> B["Stack regions into a belt"]
  B --> C["Observe x = 1.2"]
  C --> D["Read across: C = −0.76 to 3.16"]
```

Note:
Stack one acceptance region per theta nought and you get a diagonal belt in the plane of data against parameter. Read it vertically and you get tests; read it horizontally at the observed x and you get the confidence set. At x equal to 1.2 the set runs from about minus 0.76 to 3.16.

### The theorem and its one-line proof {#inversion-theorem book=s-confidence-sets-as-inverted-acceptance-regions video=inversion-theorem}

**Theorem.** $P_\theta\big(\theta \in C(X)\big) \ge 1-\alpha$ for every $\theta \in \Theta$.

**Proof.** By definition of $C$, $\theta \in C(X) \iff X \in A(\theta)$. So

$$P_\theta\big(\theta \in C(X)\big) = P_\theta\big(X \in A(\theta)\big) \ge 1-\alpha \qquad \square$$

**Converse.** Any $1-\alpha$ set $C$ defines a level-$\alpha$ test family by $A(\theta_0) = \{x : \theta_0 \in C(x)\}$.

Note:
The coverage at the true theta is literally the acceptance probability of theta's own test. Nothing more is needed. The converse means building good confidence sets and building good test families are one problem. Casella and Berger, Theorem 9.2.2, has both directions in full.

### Every earlier interval is a test {#intervals-are-tests book=s-confidence-sets-as-inverted-acceptance-regions}

- $t$ interval for $\mu$: the $\mu_0$ the one-sample $t$-test would not reject
- $\chi^2$ interval for $\sigma^2$: the $\sigma_0^2$ a test on $(n-1)S^2/\sigma_0^2$ would not reject
- No pivot needed: any test family gives a set

> [!QUESTION] Does the set have to be an interval?
> No. Inverting can give a union of intervals or all of $\Theta$. Fieller's ratio problem does both.

Note:
The theorem frees you from pivots. Whenever you can test a point null, you can build a confidence set, even when no pivot exists. The price is that the set's shape is whatever the inversion gives; it may not be an interval. Fieller's problem, estimating a ratio of two normal means, produces unions of intervals and even the whole real line.

# Optimality and structure

Which valid set is best, and why pivots exist.

Note:
Validity is cheap: the whole parameter space is valid. This section defines what it means to be best, proves when the best exists, and explains the structure behind the pivots.

## Uniformly most accurate sets

### Coverage is not enough {#accuracy book=s-optimality-uniformly-most-accurate-sets video=accuracy}

$C(X) = \Theta$ has coverage 1 and is useless. Penalise covering **false** values.

$C^\star$ is **uniformly most accurate** at level $1-\alpha$ if for every true $\theta$, every $\theta' \ne \theta$, and every valid $1-\alpha$ set $C$,

$$P_\theta\big(\theta' \in C^\star(X)\big) \le P_\theta\big(\theta' \in C(X)\big)$$

Note:
The criterion is a family of inequalities, one for each pair of true and false values. A uniformly most accurate set wins all of them at once. That's a strong demand, so the next question is when such a set exists at all.

### Two valid bounds, unequal accuracy {#accuracy-picture book=s-optimality-uniformly-most-accurate-sets video=accuracy}

95% lower bounds for a normal mean, true $\theta = 0$: one uses all the data, one half.

```mermaid
xychart-beta
  title "P(cover false θ′); all data lower line, half data upper line"
  x-axis "false value θ′" ["-4", "-3.5", "-3", "-2.5", "-2", "-1.5", "-1", "-0.5", "0"]
  y-axis "probability" 0 --> 1
  line [0.009, 0.032, 0.088, 0.196, 0.361, 0.558, 0.740, 0.874, 0.950]
  line [0.118, 0.203, 0.317, 0.451, 0.591, 0.720, 0.826, 0.902, 0.950]
```

Note:
Both bounds cover the truth exactly 95% of the time; they meet at zero. Away from the truth the full-data bound covers false values far less often: at two below the truth, 36% against 59%. Accuracy is the property that separates them, and coverage alone never could.

### Invert a uniformly most powerful test {#uma-theorem book=s-optimality-uniformly-most-accurate-sets video=uma-theorem}

**Theorem.** If a UMP level-$\alpha$ test of $H_0: \theta = \theta_0$ against a one-sided alternative exists for every $\theta_0$, inverting the family gives a UMA one-sided bound.

**Proof idea.**

- Covering $\theta'$ under $\theta$ $\iff$ accepting $H_0: \theta = \theta'$ under $\theta$
- Minimising that probability $=$ maximising power of the test of $\theta'$ at $\theta$
- UMP does this for every alternative at once

Note:
The same correspondence, read through power. Each false-coverage probability is a Type II error rate of one test. A UMP test minimises all of them simultaneously, so its inversion minimises all false-coverage probabilities simultaneously, which is the definition of uniformly most accurate.

### A worked bound: an exponential rate {#uma-example book=d-length-false-coverage-and-pratt-s-identity}

$X_i$ i.i.d. exponential with rate $\lambda$, $T = \sum X_i$, so $2\lambda T \sim \chi^2_{2n}$. Monotone likelihood ratio gives UMP one-sided tests; inverting,

$$\lambda \le \frac{\chi^2_{2n,\alpha}}{2T}$$

- $n = 10$, $T = 25$: $\chi^2_{20,0.05} = 31.41$
- 95% upper bound: $31.41/50 \approx 0.628$ events per unit time

Note:
This is the theorem at work. The family has monotone likelihood ratio in the sufficient statistic, so one-sided UMP tests exist for every lambda nought, and collecting the accepted values gives the bound. By the theorem, no other 95% upper bound covers false rates above the truth less often.

### Two-sided problems and expected length {#two-sided-uma book=d-length-false-coverage-and-pratt-s-identity}

- Two-sided problems rarely have UMP tests
- Fall back to UMP **unbiased** tests and UMA **unbiased** sets
- Pratt's identity: $\mathbb{E}_\theta[\lambda(C)] = \int_{\gamma' \ne \gamma} P(\gamma' \in C)\,d\gamma'$

> [!QUESTION] Why should I care about false-coverage probabilities?
> By Pratt's identity, expected length is their integral. Minimising each one minimises expected length.

Note:
Here lambda of C is Lebesgue measure, the length. The unbiased restriction is the price of two-sidedness; Casella and Berger section 9.3 has the full treatment. Pratt's identity turns the abstract criterion into something practitioners value: shortest expected length among sets with the same coverage.

## Pivots from group structure

### Location families {#groups book=s-pivots-from-group-structure video=groups}

A **location family** $\{f(x-\theta) : \theta \in \mathbb{R}\}$ is invariant under translation.

- If $X \sim f(x-\theta)$, then $Y = X - \theta$ has density $f(y)$ for every $\theta$
- So $\bar X - \mu$ is a pivot in **any** location family
- Normality is not the reason

> [!QUESTION] So pivots aren't a lucky feature of the normal?
> Correct. They exist because the model is invariant under a group acting on the parameter.

Note:
The undergraduate pivots looked like coincidences of the normal distribution. They aren't. Sliding theta slides the whole distribution, so subtracting theta lands on the same distribution every time. That invariance is the structural reason a pivot exists.

### Scale and location-scale families {#scale-groups book=s-pivots-from-group-structure}

Each group suggests its own pivot.

| Family | Group | Natural pivot |
|---|---|---|
| Location | Translations | $\bar X - \mu$ |
| Scale | Positive rescalings | $S^2/\sigma^2$ |
| Location-scale | Both | $(\bar X - \mu)/S$ |

Marden §11.2 develops the equivariance argument in general.

Note:
A scale parameter calls for a ratio rather than a difference, because rescaling the data multiplies both S and sigma by the same factor. The studentised mean is invariant under translating and rescaling together. Keep this in mind for the conditions section: no group, no exact pivot.

# Coverage: exact, asymptotic, and Bayesian

What the guarantee says, and how it differs from a posterior.

Note:
Next we interrogate the guarantee itself: how exact it is, whether it holds uniformly, and how it compares with credible and fiducial statements.

## Exact versus asymptotic

### Two kinds of coverage {#exact-asymptotic book=s-exact-versus-asymptotic-coverage video=exact-asymptotic}

- **Exact:** $P_\theta(\theta \in C(X)) = 1-\alpha$ for every $n$ and every $\theta$
- Example: $t$ and $\chi^2$ intervals, normal population
- **Asymptotic:** equality only as $n \to \infty$
- Example: the Wald proportion interval, via the CLT

> [!QUESTION] Isn't asymptotic coverage the same guarantee, slightly weaker?
> No. They can behave completely differently at finite $n$, as the next slide shows.

Note:
These aren't two sizes of the same promise. Exact coverage is a statement about the sample size you have. Asymptotic coverage is a statement about a limit, and it says nothing about how close you are at any particular n.

### Wald coverage oscillates {#wald-oscillates book=s-exact-versus-asymptotic-coverage video=exact-asymptotic}

Exact coverage of the 95% Wald interval at $p = 0.1$.

```mermaid
xychart-beta
  title "Wald coverage at p = 0.1 against n"
  x-axis "n" ["10", "20", "30", "40", "50", "60", "70", "80", "90", "100", "110", "120", "130", "140", "150"]
  y-axis "coverage" 0.6 --> 1
  line [0.650, 0.876, 0.809, 0.914, 0.879, 0.941, 0.920, 0.900, 0.946, 0.932, 0.919, 0.954, 0.944, 0.935, 0.926]
```

Note:
The curve does not rise smoothly. It jumps because a change in n changes which integer counts fall inside the interval. At n equal to 50 coverage is about 88%, and at 100 only about 93%. This is the pathology documented by Brown, Cai, and DasGupta, and a warning against reading "asymptotically valid" as "valid enough".

### Pointwise is not uniform {#pointwise-uniform book=d-pointwise-and-uniform-coverage}

- **Pointwise:** $\liminf_n P(\gamma \in C_n) \ge 1-\alpha$ for each $P$
- **Uniform:** $\liminf_n \inf_P P(\gamma \in C_n) \ge 1-\alpha$
- Wald: $X = 0$ gives $\{0\}$, so coverage $\le 1-(1-p)^n \to 0$ as $p \to 0$
- At $n = 100$: coverage 0.633 at $p = 0.01$, 0.095 at $p = 0.001$

> [!WARNING]
> Only uniform coverage supports a statement at the $n$ you have.

Note:
Pointwise validity lets the required sample size depend on the unknown parameter, so it never tells you whether your n is enough. The Wald interval's infimum coverage is zero at every n. Clopper-Pearson, by contrast, has coverage at least one minus alpha at every p and n.

## Credible and fiducial sets

### Credible sets are not confidence sets {#credible book=s-credible-sets-are-not-confidence-sets video=credible}

The two statements condition on different things.

| | Confidence set | Credible set |
|---|---|---|
| Needs a prior | No | Yes |
| Random object | The set $C(X)$ | The parameter $\theta$ |
| Statement | $P_\theta(\theta \in C(X)) \ge 1-\alpha$ | $P(\theta \in C \mid X = x) \ge 1-\alpha$ |
| Averages over | Hypothetical datasets | Prior uncertainty about $\theta$ |

Note:
A credible set is a probability about theta given the data you saw. A confidence set is a probability about the set over data you might have seen. They answer different questions, and for a fixed dataset they need not overlap at all.

### Where they coincide {#credible-agree book=s-credible-sets-are-not-confidence-sets video=credible}

Normal mean, flat improper prior on $\mathbb{R}$:

$$\mu \mid \bar x \sim N(\bar x, \sigma^2/n)$$

- Same shape as the sampling distribution of $\bar X$, centred at $\bar x$
- So the 95% credible and confidence intervals are numerically identical
- Change the prior, parameterisation, or model and this disappears

> [!QUESTION] So can I read my $z$ interval as a posterior statement?
> Only under a flat prior on $\mu$, and only for this model. The agreement is a coincidence, not a principle.

Note:
This is the case that tempts people into the wrong reading of confidence. The numbers match, but they answer different questions. The match is fragile; a different prior or a transformed parameter breaks it.

### Fiducial ideas, reworked {#confidence-distribution book=s-fiducial-inference-and-confidence-distributions video=confidence-distribution}

Fisher: invert the pivot into a distribution for $\theta$, with no prior. Normal mean, $\bar x = 1.2$, unit standard error:

```mermaid
xychart-beta
  title "Confidence distribution: Φ(θ − 1.2)"
  x-axis "θ" ["-1", "-0.5", "0", "0.5", "1", "1.5", "2", "2.5", "3", "3.5", "4"]
  y-axis "H(θ)" 0 --> 1
  line [0.014, 0.045, 0.115, 0.242, 0.421, 0.618, 0.788, 0.903, 0.964, 0.989, 0.997]
```

Note:
The 2.5% and 97.5% quantiles of this curve are the 95% confidence limits, and every other pair of quantiles gives the interval at its own level. Fiducial inference failed with several parameters, most famously Behrens-Fisher, because different pivots gave inconsistent answers. It survives as a confidence distribution: an encoding of all intervals at once, not a posterior.

# Where the conditions bite

Three conditions behind the results, and a subtler limit of coverage.

Note:
Each theorem today had conditions. This section shows what happens without them, and ends with a limit of coverage itself.

### The chi-square interval is not robust {#chi-square-bites book=s-where-the-conditions-bite video=chi-square-bites}

- CLT protects $\bar X$'s interval for any finite-variance population
- It does not protect $S^2$'s: $\operatorname{Var}(S^2) \approx (\mu_4 - \sigma^4)/n$
- That equals $2\sigma^4/n$ only with zero excess kurtosis
- Laplace (excess kurtosis 3): limiting coverage $2\Phi(1.96/\sqrt{2.5}) - 1 \approx 0.785$

> [!QUESTION] Doesn't more data fix this?
> No. The error is in the width's scale, so coverage converges to the wrong limit.

Note:
For the Laplace, mu four is six sigma to the fourth, so the true variance of S squared is five sigma to the fourth over n, against the two the interval assumes. The ratio is 2.5, and the limiting coverage is about 78.5%. A heavy-tailed population makes this interval wrong at every sample size.

### UMP tests and group structure are rare {#more-conditions book=s-where-the-conditions-bite video=more-conditions}

- **UMA needs UMP.** Two-sided and multi-parameter problems routinely lack UMP tests
- Theory then restricts to unbiased or equivariant procedures, or gives up a clean optimum
- **Pivots need a group.** A correlation or a tail index is not a location or scale parameter
- No exact pivot; fall back to asymptotics, with no finite-sample guarantee

Note:
Both optimality and exactness rest on structure that most real problems lack. When the structure is missing, you're back to asymptotic intervals, and the previous section showed how far their finite-sample coverage can drift.

### Coverage averages over samples you didn't see {#relevant-subsets book=d-conditioning-on-an-ancillary-relevant-subsets}

Welch: $X_1, X_2$ i.i.d. $U(\theta - \tfrac12, \theta + \tfrac12)$, $C = [X_{(1)}, X_{(2)}]$, coverage $\tfrac12$.

$$P_\theta(\theta \in C \mid R = r) = \min\Big(1,\ \frac{r}{1-r}\Big)$$

- Range $r = 0.6$: $\theta$ is certainly inside, yet the report says 50%

> [!QUESTION] Is this only a toy problem?
> No. Brown (1967) found relevant subsets for the Student $t$ interval at every level and sample size.

Note:
The range R is ancillary, and it tells you which part of the average your sample came from. Conditioning on it gives the honest statement. Buehler called such sets relevant subsets, and freedom from them is roughly the property of being a posterior, which is the bridge to the next chapter.

# Summary

Note:
Four slides: the ideas, a comparison of constructions, a decision guide, and the next chapter.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- A confidence set is an inverted test family; coverage is acceptance probability
- Inverting UMP tests gives UMA bounds, which minimise expected length
- Pivots exist because the model is invariant under a group
- Asymptotic coverage is a limit; it can be far off at your $n$
- Credible and confidence sets answer different questions

Note:
The first line is the definition, and the rest follow from it. If someone asks why your interval and not another, you have an answer in terms of power, length, and invariance. If someone reads your interval as a posterior, you can explain exactly when that's legitimate.

### Constructions compared {#constructions}

Each construction trades generality against guarantees.

| Construction | Coverage | Needs |
|---|---|---|
| Exact pivot | Exact | Group structure |
| Inverted UMP test | At least 1 − α, UMA | Monotone likelihood ratio, one-sided |
| Asymptotic (Wald) | Pointwise only | Large $n$, regular model |
| Credible set | Posterior, not frequentist | A prior |
| Confidence distribution | Every level at once | A pivot |

Note:
Read down the coverage column: only the first two give guarantees at your sample size. The asymptotic row is the default in software, which is why its failures matter. The last two rows are where the next chapter picks up.

### Which construction when {#which-construction}

Start from the structure the model offers.

```mermaid
flowchart TD
  A{"Location or scale parameter?"} -->|Yes| P["Exact pivot"]
  A -->|No| B{"One-sided UMP tests exist?"}
  B -->|Yes| U["Invert them: UMA bound"]
  B -->|No| C{"Any test family available?"}
  C -->|Yes| I["Invert it; accept any shape"]
  C -->|No| S["Asymptotic set; check finite-n coverage"]
```

Note:
Prefer exact structure when the model has it. When it doesn't, any valid test family still gives a valid set by the inversion theorem. Only as a last resort fall back to asymptotics, and then compute coverage at your actual n rather than trusting the limit.

### What's next {#whats-next book=s-stepping-up}

- Confidence holds $\theta$ fixed and randomises the set
- Relevant subsets show this can misdescribe the data in hand
- The coherent alternative: give $\theta$ a distribution
- The next chapter develops it as the Bayesian account

> [!QUESTION] Is the Bayesian answer free of these problems?
> It avoids relevant subsets, at the cost of a prior. Its frequentist coverage then needs checking separately.

Note:
The awkwardness of a confidence statement comes from holding the parameter fixed. The next chapter takes the other route. Matching priors, whose credible sets have nearly correct frequentist coverage, show where the two schools meet approximately.
