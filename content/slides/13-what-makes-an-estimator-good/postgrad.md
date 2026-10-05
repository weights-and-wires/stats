---
title: What makes an estimator good
subtitle: Loss, risk, and what "best" can mean
notes: |
  The undergraduate tier ranked estimators by mean squared error and treated
  that as the final word. Today we treat it as one choice among many. Once risk
  is a function of the parameter, risk functions cross, and "the best estimator"
  stops being a well-posed question until you say what best means. We will meet
  the standard answers, and the places where each one surprises.
---

# Introduction

Mean squared error is a choice, not a verdict.

Note:
We open by reframing what the audience already knows, then map the chapter.

### Best is not yet a question {#best-not-defined video=one-choice}

- MSE is one way to penalise an error; absolute or asymmetric loss is another
- A different loss can rank the same estimators differently
- Bias and variance are functions of $\theta$, not single numbers
- Risk functions of competing estimators almost always cross

> [!KEY]
> "Which estimator is best?" has no answer until you say what "best" means.

Note:
Start with the claim that mean squared error is not neutral. It encodes a judgement that an error of two is four times as bad as an error of one, and it hides that the score depends on where the truth is. At work, a forecast that overshoots demand and one that undershoots rarely cost the same. Today's framework makes those choices explicit and shows what follows from them.

### What you already know {#already-know book=s-what-you-already-know video=one-choice}

- A model $\{P_\theta : \theta \in \Theta\}$
- $\operatorname{MSE}(\hat\theta) = \operatorname{Var}(\hat\theta) + \operatorname{Bias}(\hat\theta)^2$, both functions of $\theta$
- $\hat\theta_n$ is consistent when $\hat\theta_n \xrightarrow{p} \theta$
- Estimators compared by the ratio of their MSEs

Note:
These are the undergraduate results, restated with one shift of emphasis. The mean squared error is a function of theta. An estimator can have small error at one parameter value and large error at another, and the ratio of two mean squared errors can be above one at some theta and below one at others. That observation drives the rest of the talk.

### Roadmap {#roadmap}

```mermaid
flowchart LR
  A["Loss and risk"] --> B["Two escapes: restrict or summarise"]
  B --> C["Admissibility and James–Stein"]
  C --> D["Minimaxity"]
  D --> E["Asymptotic efficiency and Hodges"]
  E --> F["Summary"]
```

Note:
We define loss and risk and show why risk functions cross. Then the two standard escapes: restrict the class of estimators, or summarise the risk function as one number. Then admissibility, which the sample mean fails in three dimensions, and minimaxity. We finish with asymptotic efficiency and two places where the conditions bite.

# The decision-theoretic frame

Loss, risk, and why risks cross.

Note:
This section replaces the mean squared error with a general risk function and shows the central difficulty: no single estimator wins everywhere.

### Loss functions {#loss book=s-the-decision-theoretic-frame video=loss-and-risk}

$L(\theta, a) \ge 0$ is the cost of reporting $a$ when the truth is $\theta$.

| Loss | $L(\theta, a)$ | Bayes rule it leads to |
|---|---|---|
| Squared error | $(a - \theta)^2$ | posterior mean |
| Absolute error | $\lvert a - \theta\rvert$ | posterior median |
| Asymmetric | charges over- and underestimates differently | a posterior quantile, for linear costs |

Note:
A loss function prices an error. Squared error is the familiar choice, absolute error is another, and asymmetric losses are common in practice, where overestimating and underestimating carry different costs. The last column previews a result we prove shortly: under each loss, the best estimator for a given prior is a different summary of the posterior.

### Risk is a function of θ {#risk book=s-the-decision-theoretic-frame video=loss-and-risk}

$$R(\theta, \hat\theta) = \mathbb{E}_\theta\big[L(\theta, \hat\theta(X))\big]$$

- Under squared error, $R(\theta, \hat\theta) = \operatorname{MSE}(\hat\theta)$
- Comparing estimators means comparing whole functions on $\Theta$

> [!QUESTION] Why can't one estimator win at every θ?
> The constant $\hat\theta \equiv c$ has risk $(c-\theta)^2$: zero at $c$. Any estimator with positive variance loses there, yet wins far from $c$.

Note:
The risk function is the expected loss when the data come from P theta. Everything at the undergraduate tier is the squared-error special case. The question box is the key argument. The silly constant estimator is unbeatable at one point, so no estimator can be best at every theta unless it has zero risk everywhere. Next we draw this.

### Risk functions cross {#risks-cross book=s-the-decision-theoretic-frame video=risks-cross}

One observation $X \sim N(\theta, 1)$, squared error. Risks of $X$ (flat at 1), $X/2$ (shallow), and $0$ (steep):

```mermaid
xychart-beta
  title "Risk against θ"
  x-axis "θ" [-2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2]
  y-axis "Risk" 0 --> 4
  line [1, 1, 1, 1, 1, 1, 1, 1, 1]
  line [1.25, 0.8125, 0.5, 0.3125, 0.25, 0.3125, 0.5, 0.8125, 1.25]
  line [4, 2.25, 1, 0.25, 0, 0.25, 1, 2.25, 4]
```

Note:
The observation itself has risk one everywhere. The constant zero has risk theta squared. Halving the observation has a quarter plus a quarter theta squared: better than X near zero, worse beyond theta equal to root 3. No curve lies below the others everywhere. An estimator tuned to do well near one value pays for it elsewhere, and that is the rule, not the exception.

# Two escapes

Restrict the class, or summarise the risk.

Note:
Because no estimator wins everywhere, there are two standard ways forward. We take each in turn, and look at how each can fail.

## Restrict the class

### Restricting the class {#restrict book=s-restricting-the-class-or-summarising-the-risk video=two-escapes}

- **Unbiasedness**: $\mathbb{E}_\theta[\hat\theta] = \theta$ for all $\theta$; rules out the constant estimator
- Within it, seek the **uniformly minimum variance unbiased** estimator
- **Equivariance** for a location parameter:

$$\hat\theta(x_1 + c, \dots, x_n + c) = \hat\theta(x_1, \dots, x_n) + c$$

- The best equivariant rule is the posterior mean under a flat prior (Pitman)

Note:
The first escape shrinks the competition. Unbiasedness throws out the constant estimator and similar degenerate rules, and inside the unbiased class you can look for uniformly smallest variance. Equivariance asks that shifting the data shifts the estimate by the same amount. Pitman's theorem says the best equivariant location rule is the flat-prior posterior mean; for the normal that is the sample mean, for the uniform it is the midrange.

### When unbiasedness backfires {#unbiased-backfires book=d-when-restricting-to-unbiased-estimators-backfires}

- **It may not exist.** For $X \sim \operatorname{Bin}(n, p)$, $\mathbb{E}_p[\delta(X)]$ is a polynomial of degree at most $n$ in $p$, so $1/p$ and $p/(1-p)$ have no unbiased estimator
- **It may be absurd.** For $X \sim \operatorname{Poisson}(\lambda)$, the only unbiased estimator of $e^{-2\lambda}$ is $(-1)^X$
- **It may be inadmissible.** $S^2$ is dominated by $W/(n+1)$ under normality

> [!QUESTION] So why teach unbiasedness at all?
> It's a tool for finding estimators, not a criterion that justifies one.

Note:
Three failures. For the binomial, the class you restricted to can be empty. For the Poisson, the unique unbiased estimator of a probability reports minus one for every odd count, and setting negatives to zero dominates it. And the undergraduate tier showed the unbiased sample variance losing to a biased multiple. Unbiasedness earns its place as a route to good estimators, as the sufficiency chapter will show.

## Summarise the risk

### Average or worst case {#bayes-minimax book=s-restricting-the-class-or-summarising-the-risk video=two-escapes}

$$r(\pi, \hat\theta) = \int_\Theta R(\theta, \hat\theta)\,\pi(d\theta)$$

- **Bayes estimator**: minimises the Bayes risk $r(\pi, \hat\theta)$ for a prior $\pi$
- **Minimax estimator**: minimises $\sup_\theta R(\theta, \hat\theta)$
- Averaging over $\theta$ versus guarding against its worst value

Note:
The second escape collapses the risk function into one number. Average it against a prior and minimise: that's a Bayes estimator. Or take the worst case and minimise that: minimax. These are different philosophies. Bayes is willing to average over theta; minimax insists on protection against the least convenient truth. They need not agree, as the next slide shows.

### The two summaries disagree {#average-or-worst book=s-restricting-the-class-or-summarising-the-risk video=average-or-worst}

$X \sim N(\theta, 1)$, prior $\theta \sim N(0, 1)$, squared error:

| Estimator | Bayes risk | Worst-case risk |
|---|---|---|
| $X$ | 1 | 1 |
| $X/2$ | $\tfrac14 + \tfrac14\,\mathbb{E}[\theta^2] = \tfrac12$ | unbounded |

- $X/2 = \mathbb{E}[\theta \mid X]$, the Bayes rule for this prior
- Averaging prefers $X/2$; the worst case prefers $X$

Note:
Use the same two estimators as the crossing chart. Average the risk of X over a standard normal prior: still one. The halved rule's risk averages to a half, and in fact X over 2 is the posterior mean here, so it is the Bayes rule. But its risk grows without bound in theta, while X never exceeds one. Same estimators, opposite verdicts.

### Bayes rules minimise posterior loss {#posterior-loss book=d-bayes-rules-minimise-posterior-loss-and-unbiased-rules-are-bayes-only-with-zero-risk}

Swap the order of integration (Tonelli, since $L \ge 0$):

$$r(\pi, \delta) = \int \rho(\delta(x) \mid x)\,m(dx), \quad \rho(a \mid x) = \int L(\theta, a)\,\pi(d\theta \mid x)$$

- Minimise $\rho(\cdot \mid x)$ separately for each $x$: a search over numbers, not functions
- Under squared error, an unbiased Bayes rule must have zero Bayes risk

> [!QUESTION] Is $\bar X$ Bayes for some prior?
> For no proper prior. It is still minimax, and admissible in one dimension, as a limit of Bayes rules.

Note:
This theorem makes Bayes estimators computable. Write the Bayes risk as prior times model, swap to marginal times posterior, and the minimisation splits by data set. Under squared error the minimiser is the posterior mean. The lemma is striking: an estimator that is both unbiased and Bayes has zero Bayes risk. Since the sample mean has risk sigma squared over n, it is Bayes for no proper prior.

# Admissibility and minimaxity

Weak guarantees, and a strong surprise.

Note:
Two more criteria. Admissibility asks whether anything beats an estimator everywhere. Minimaxity asks for the best worst case. The sample mean is a test case for both, and it fails one of them in a famous way.

## Admissibility

### Domination and admissibility {#admissibility book=s-admissibility-domination-and-a-limit-on-the-sample-mean video=admissibility}

- $\hat\theta$ **dominates** $\hat\theta'$: $R(\theta, \hat\theta) \le R(\theta, \hat\theta')$ for all $\theta$, strictly somewhere
- **Admissible**: nothing dominates it
- Example: $1.2X$ has risk $1.44 + 0.04\theta^2 > 1$, so $X$ dominates it

> [!WARNING]
> Admissible is a weak property. It rules out a uniform improvement; it says nothing about the size of the risk.

Note:
Domination is the only comparison that needs no prior and no worst case: better or equal everywhere, strictly better somewhere. Inflating the observation by 20 percent adds variance and bias, so its risk sits above one at every theta and it is inadmissible. Stress the warning. The constant estimator is admissible, because nothing beats it at its own point, and it is terrible.

### X̄ is admissible in one dimension {#blyth book=d-admissibility-blyth-s-argument-in-one-dimension-stein-s-identity-in-three}

Blyth's argument, prior $N(0, \tau^2)$. If $\delta'$ dominated $X$:

- Gain of $\delta'$ over $X$ in Bayes risk: order $\tau^{-1}$
- Gain of the Bayes rule over $X$: $1/(1 + \tau^2)$, order $\tau^{-2}$
- The Bayes rule must gain more; for large $\tau$ it can't

> [!QUESTION] Where does dimension enter?
> In $\mathbb{R}^p$ a fixed ball's prior mass is order $\tau^{-p}$. This beats $\tau^{-2}$ only at $p = 1$; $p = 2$ needs finer priors.

Note:
Suppose something dominates X. Its risk is continuous, so it beats X by some epsilon on an interval. Under a wide normal prior that interval carries mass of order one over tau, so the Bayes-risk gap is of order one over tau. But the Bayes rule can only improve on X by one over one plus tau squared. Since the Bayes rule is optimal, that is a contradiction for large tau.

### James–Stein: X̄ is dominated in three dimensions {#james-stein book=s-admissibility-domination-and-a-limit-on-the-sample-mean video=james-stein}

$X \sim N_p(\theta, I)$, $\delta_{\mathrm{JS}} = \Big(1 - \dfrac{p-2}{\lVert X\rVert^2}\Big)X$. Stein's identity gives

$$R(\theta, \delta_{\mathrm{JS}}) = p - (p-2)^2\,\mathbb{E}_\theta\!\left[\frac{1}{\lVert X\rVert^2}\right]$$

- The expectation is finite only for $p \ge 3$; then risk $< p$ at every $\theta$
- At $\theta = 0$, risk is exactly 2 in every dimension

Note:
James and Stein showed in 1961 that shrinking towards a common point beats the sample mean everywhere once the dimension is three or more. Stein's identity, the normal integration by parts, turns the risk into this formula with no theta outside the expectation. The integral of one over the squared norm near the origin is finite exactly when p is at least 3. That is where the dimension threshold comes from.

### How much James–Stein gains {#js-risk book=d-admissibility-blyth-s-argument-in-one-dimension-stein-s-identity-in-three}

$p = 10$. Risk of $X$ is 10 everywhere (flat); James–Stein below it:

```mermaid
xychart-beta
  title "Risk against ‖θ‖, p = 10"
  x-axis "‖θ‖" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
  y-axis "Risk" 0 --> 11
  line [10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10]
  line [2.0, 2.74, 4.38, 5.99, 7.17, 7.96, 8.49, 8.84, 9.09, 9.27, 9.40]
```

> [!QUESTION] Is this used in practice?
> Pooling many related estimates towards a common value is the idea behind empirical Bayes. The positive-part rule does better still.

Note:
I computed these risks exactly from the noncentral chi-squared distribution; they agree with a simulation of the same set-up. The gain is huge near the shrinkage point, a risk of 2 instead of 10, and it fades as theta moves away but never vanishes. James–Stein itself is inadmissible: replacing the shrinkage factor by its positive part improves it again. The research tier returns to this.

## Minimaxity

### The least favourable prior route {#least-favourable book=s-minimaxity video=least-favourable}

- Computing $\sup_\theta R$ for every candidate is hard
- Instead, find a prior whose Bayes rule has **constant risk**

**Theorem.** If $\delta_\pi$ is Bayes for $\pi$ and $\sup_\theta R(\theta, \delta_\pi) \le r(\pi, \delta_\pi)$, then $\delta_\pi$ is minimax and $\pi$ is least favourable.

Note:
Searching over estimators for the best worst case is hard. Searching over priors is usually easier. The proof is one chain of inequalities: any rival's worst case is at least its average under pi, which is at least the Bayes risk, which is at least the Bayes rule's worst case. A Bayes rule with flat risk satisfies the hypothesis with equality.

### Worked example: a binomial proportion {#binomial-minimax book=d-minimax-rules-as-bayes-rules-with-constant-risk}

$X \sim \operatorname{Bin}(n, p)$, prior $\operatorname{Beta}(a, a)$, Bayes rule $\delta_a = (X + a)/(n + 2a)$:

$$R(p, \delta_a) = \frac{a^2 + (n - 4a^2)\,p + (4a^2 - n)\,p^2}{(n+2a)^2}$$

- Flat when $a = \sqrt n/2$; risk $1/\big(4(\sqrt n + 1)^2\big)$
- $n = 16$: $a = 2$, minimax risk $1/100 = 0.01$

Note:
Under a Beta a a prior the Bayes rule adds a pseudo-successes and a pseudo-failures. Its risk is a quadratic in p, and both coefficients vanish together when a is root n over 2. So that Bayes rule has constant risk and is minimax. At 16 trials, a is 2, and the minimax risk is exactly one hundredth.

### Minimax against the sample proportion {#binomial-chart book=d-minimax-rules-as-bayes-rules-with-constant-risk}

$n = 16$. Risk of $X/n$ (arch) against the minimax rule (flat at 0.01):

```mermaid
xychart-beta
  title "Risk against p, n = 16"
  x-axis "p" [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]
  y-axis "Risk" 0 --> 0.018
  line [0, 0.0056, 0.01, 0.0131, 0.015, 0.0156, 0.015, 0.0131, 0.01, 0.0056, 0]
  line [0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01]
```

> [!QUESTION] Should I always prefer the minimax rule?
> No. It wins only on $0.2 < p < 0.8$, an interval that shrinks like $n^{-1/4}$.

Note:
The sample proportion peaks at one sixty-fourth, about 0.0156, at p equal to a half, so it is not minimax. But it beats the minimax rule whenever p is below 0.2 or above 0.8. As n grows, the region where the minimax rule wins shrinks around a half. It buys a better worst case by doing worse over most of the interval, which is a concrete reason not to use minimaxity as the only criterion.

# Asymptotics and where conditions bite

Efficiency, Hodges, and the limits of consistency.

Note:
We close the content with large-sample optimality, and two warnings about reading limit statements too literally.

## Efficiency and Hodges

### Asymptotic efficiency {#asymptotic-efficiency book=s-asymptotic-efficiency video=asymptotic-efficiency}

- Many estimators are asymptotically normal with variance $c(\theta)/n$
- **Asymptotically efficient**: smallest $c(\theta)$ within a suitable class
- The smallest possible value comes from the Fisher information $I(\theta)$, defined next chapter

> [!QUESTION] Are "efficient" and "consistent" two ends of one scale?
> No. Consistency says where the estimator goes; efficiency says how tightly it gets there, and stating it needs care.

Note:
As n grows, most reasonable estimators look normal with variance shrinking like a constant over n. The constant depends on the model and the estimator, and the best achievable constant comes from Fisher information, which the next chapter defines. But efficiency stated one theta at a time can mislead, and Hodges built the example that shows how.

### Hodges' estimator {#hodges book=s-where-the-conditions-bite video=hodges}

$X_i \sim N(\theta, 1)$:

$$T_n = \bar X\,\mathbf{1}\{|\bar X| \ge n^{-1/4}\}$$

- At $\theta = 0$: $nR(0, T_n) \to 0$, below the bound of 1
- At fixed $\theta \ne 0$: $nR(\theta, T_n) \to 1$
- Along $\theta_n = n^{-1/4}$: $nR \approx \sqrt n/2$; exact 5.5, 50.5, 500.5 at $n = 10^2, 10^4, 10^6$

Note:
Hodges' estimator sets the sample mean to zero whenever it falls inside a window that narrows as n grows. Pointwise, it looks at least as good as the sample mean everywhere and far better at zero. The cost hides near zero but not at it. Along theta equal to n to the minus a quarter, the scaled risk grows like root n over 2, so the cost gets worse with more data.

### Superefficiency is paid for nearby {#hodges-chart book=d-hodges-estimator-in-exact-numbers}

Scaled risk $nR(\theta, T_n)$ at $n = 100$; $\bar X$ scores 1 everywhere:

```mermaid
xychart-beta
  title "Hodges, n = 100"
  x-axis "θ" [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7, 0.8]
  y-axis "n × risk" 0 --> 6
  line [0.02, 0.29, 1.08, 2.36, 3.87, 5.13, 5.58, 5.01, 3.78, 2.52, 1.66, 1.06, 1.0, 1.0]
```

> [!QUESTION] Doesn't this break efficiency theory?
> No. The Hájek–Le Cam local asymptotic minimax bound holds uniformly near $\theta_0$, and Hodges' estimator fails it.

Note:
At zero the scaled risk is 0.02, far below one. The spike peaks at 5.58 near theta equal to 0.3, which is about 0.9 times n to the minus a quarter, and the peak grows to about 69 at ten thousand and 858 at a million. The repair is to state efficiency uniformly over shrinking neighbourhoods. Le Cam showed that pointwise superefficiency can happen only on a set of Lebesgue measure zero.

## Consistency

### Consistency bounds a limit, not your sample {#consistency-bites book=s-where-the-conditions-bite video=consistency-bites}

- Consistency is defined as $n \to \infty$
- It places no bound on the risk at the $n$ you have
- A consistent estimator can have arbitrarily large risk at every realistic $n$
- The bad behaviour sits on an event whose probability vanishes slowly

> [!QUESTION] What should I report instead?
> The risk, or a bound on it, at your sample size. "Consistent" alone says nothing about the data on the table.

Note:
The second warning is about consistency itself. It is a statement about a destination, not about the route. You can hide arbitrarily bad behaviour on an event whose probability goes to zero, as slowly as you like, without violating the limit. A statistician who says an estimator is consistent and stops has not said whether it works on this sample.

# Summary

What "best" can mean, and what each meaning costs.

Note:
Let's collect the criteria, compare them side by side, give a decision guide, and point to the next chapter.

### Key ideas {#key-ideas video=where-next}

- Risk is expected loss, and it is a function of $\theta$
- Risk functions usually cross, so "best" needs a definition
- Restrict the class (unbiased, equivariant) or summarise the risk (Bayes, minimax)
- Admissibility is weak, and $\bar X$ fails it for a normal mean in $p \ge 3$
- Efficiency must be stated uniformly in $\theta$, or Hodges' estimator appears to beat it

Note:
These five points are the chapter. The recurring pattern worth naming is the limit of Bayes rules: the sample mean is Bayes for no proper prior, yet it earns minimaxity and one-dimensional admissibility as a limit of Bayes rules under wider and wider priors.

### Criteria compared {#criteria-compared}

| Criterion | Guarantees | Can fail by |
|---|---|---|
| Unbiased | correct centring | not existing, or absurdity |
| Equivariant | respects a symmetry | needing one |
| Bayes | best average risk | prior dependence |
| Minimax | best worst case | losing over most of $\Theta$ |
| Admissible | no uniform improvement | high risk anyway |
| Efficient | best large-$n$ variance | holding only pointwise |

Note:
This table is the reference card. Each criterion buys something and costs something. Stress that none of them alone justifies an estimator; in practice you check several. A good estimator is often admissible, nearly minimax, close to Bayes for reasonable priors, and efficient in large samples.

### Which criterion when? {#which-criterion}

```mermaid
flowchart TD
  Q{"Do you have credible prior information?"} -->|Yes| B["Bayes: minimise average risk"]
  Q -->|No| W{"Is the worst case unacceptable?"}
  W -->|Yes| M["Minimax"]
  W -->|No| S{"Does the problem have a symmetry?"}
  S -->|Yes| E["Best equivariant rule"]
  S -->|No| U["Unbiased or efficient, then check admissibility"]
```

Note:
Here is a rough guide, not an algorithm. With a credible prior, average over it. Without one, if a bad worst case is unacceptable, use minimax. If the problem has a natural symmetry, such as location, the best equivariant rule is a strong default. Otherwise start from an unbiased or efficient estimator and ask whether shrinkage would dominate it.

### What's next {#whats-next book=s-stepping-up video=where-next}

- Next chapter: comparing guesses is not producing one; likelihood generates a guess for almost any model
- Fisher information sets the efficiency bound used today
- Research tier: minimax rates over model classes, computation and privacy limits, and bias-variance in overparameterised models

Note:
Close by pointing forward. Today we compared estimators within a fixed model. Next chapter, one principle, likelihood, produces them, and Fisher information turns the efficiency bound into a number. The research tier asks how well any estimator can do over a whole class of models, and what happens when the best estimator is too expensive to compute.
