---
title: The Bayesian account, through decision theory
subtitle: What changes when the parameter itself has a distribution?
notes: |
  The undergraduate tier built posteriors and reported a mean, a median, or a mode. Today we ask what makes any of those the right choice, whether a Bayes estimator is good by frequentist standards too, and why the sample mean loses to a shrinkage estimator once you estimate three or more means at once.
---

# Introduction

Decision theory: one framework for Bayes rules, admissibility, and shrinkage.

Note:
This section sets the hook, recalls the undergraduate results we'll lean on, and lays out the four content sections.

### Estimating many things at once {#hook}

- You estimate 10 unrelated normal means, one noisy measurement each
- Loss: total squared error across all 10
- The obvious estimator: report each measurement as it stands
- It's unbiased, it's the MLE, and its risk is constant at 10

> [!QUESTION] Can anything beat it everywhere?
> Yes. From three means on, a shrinkage estimator has strictly smaller risk at every $\theta$.

Note:
Start with a claim that sounds wrong. Report ten measurements as they stand: what could be better? The James-Stein result says that pulling all ten toward a common point lowers total risk for every possible truth, even when the quantities are unrelated. By the end of the session the audience should see why this isn't a paradox but a consequence of the Bayesian machinery, read through decision theory. Next, what we already have.

### What you already know {#already-know video=where-it-stops book=s-what-you-already-know}

- A loss $L(\theta, a)$; the risk $R(\theta,\delta) = \mathbb{E}_\theta[L(\theta,\delta(X))]$
- Posterior mean, median, and mode minimise squared, absolute, and 0-1 posterior loss
- $\text{Beta}(a,b)$ has mean $a/(a+b)$; beta-binomial and normal-normal posteriors are exact
- $\delta$ is unbiased if $\mathbb{E}_\theta[\delta(X)] = \theta$ for every $\theta$

Note:
The undergraduate tier gave three loss-summary pairs as separate facts. Today they become one theorem. Risk is the frequentist object, a function of theta; the posterior expected loss is the Bayesian object, a function of x. The bridge between them is the Bayes risk. Next, the roadmap.

### The road ahead {#roadmap}

**What changes when the parameter itself has a distribution?**

```mermaid
flowchart LR
  A["Bayes rules"] --> B["Admissibility"]
  B --> C["The Stein phenomenon"]
  C --> D["Asymptotics and objective priors"]
  D --> E["Summary"]
```

Note:
We define Bayes rules through Bayes risk and see why they minimise posterior loss pointwise. We connect them to admissibility in both directions. We prove the Stein phenomenon and read it as empirical Bayes. Then we turn to large samples, where Bayesian and frequentist intervals agree, and to objective priors, where invariance fails to deliver good risk or good coverage.

# Bayes rules from decision theory

Average the risk over a prior, then minimise.

Note:
This section defines the Bayes risk, shows that minimising it reduces to minimising posterior expected loss at each x, and draws the first consequence: an unbiased estimator is almost never Bayes.

### Bayes risk {#bayes-risk video=bayes-risk book=s-bayes-estimators-and-bayes-risk}

Fix a prior $\pi$ on $\Theta$ and a loss $L$. The **Bayes risk** of $\delta$ is

$$r(\pi,\delta) = \int_\Theta R(\theta,\delta)\,\pi(d\theta) = \mathbb{E}_\pi\big[\mathbb{E}_\theta[L(\theta,\delta(X))]\big]$$

- Risk $R(\theta,\delta)$ is a function; Bayes risk is one number
- One number makes estimators totally ordered
- A **Bayes rule** for $\pi$ minimises $r(\pi,\delta)$

Note:
The risk function is the frequentist report card: one score for every theta, and two estimators usually cross. Averaging against a prior collapses the function to a number, so estimators can be ranked. A frequentist can treat the prior as a weighting device rather than a belief, which matters later for admissibility. Next, how to find the minimiser.

### Minimise pointwise in $x$ {#pointwise book=s-bayes-estimators-and-bayes-risk}

Tonelli (loss nonnegative) swaps the order of integration:

$$r(\pi,\delta) = \int \mathbb{E}\big[L(\theta,\delta(x)) \mid X=x\big]\,m(dx)$$

$$\delta^\pi(x) = \operatorname*{arg\,min}_a\, \mathbb{E}[L(\theta,a) \mid X=x]$$

- Minimise the inner posterior expected loss for $m$-almost every $x$
- Needs a measurable minimiser and $r(\pi,\delta^\pi) < \infty$

Note:
Write the Bayes risk as an average over x of the posterior expected loss. If you minimise the integrand at every x, you minimise the integral. That turns a search over functions into a one-dimensional minimisation for each observed x. The measurability condition is automatic for squared error, where the minimiser is the posterior mean; for general losses it needs a measurable selection theorem. Next, the payoff.

### One theorem, three losses {#three-losses book=s-bayes-estimators-and-bayes-risk}

```mermaid
flowchart LR
  T["δπ(x) = argmin of posterior expected loss"] --> S["Squared error"] --> M["Posterior mean"]
  T --> A["Absolute error"] --> D["Posterior median"]
  T --> Z["0-1 loss, narrow window"] --> O["Posterior mode"]
```

The undergraduate list isn't three facts; it's this theorem specialised three ways.

Note:
This is the unifying moment. Plug squared error into the pointwise minimisation and you get the posterior mean. Absolute error gives the median, zero-one loss in a limit gives the mode, and asymmetric linear loss gives a quantile. Every Bayes estimator the audience knows is this one definition. Next, a consequence that surprises people.

### An unbiased estimator is almost never Bayes {#unbiased-not-bayes book=d-four-lemmas-about-bayes-rules-with-proofs}

Squared error, proper $\pi$, $\mathbb{E}[\theta^2] < \infty$. If $\delta$ is Bayes and unbiased:

$$\mathbb{E}[\theta\,\delta] = \mathbb{E}[\theta^2] \ \text{(unbiased)}, \qquad \mathbb{E}[\theta\,\delta] = \mathbb{E}[\delta^2] \ \text{(Bayes)}$$

So $r(\pi,\delta) = \mathbb{E}[\delta^2] - 2\mathbb{E}[\theta\delta] + \mathbb{E}[\theta^2] = 0$.

> [!QUESTION] Then $\bar X$, with risk $\sigma^2/n > 0$, is never Bayes?
> Not for any proper prior with finite second moment. It's the posterior mean under the improper flat prior: a limit of Bayes rules.

Note:
Condition on theta to use unbiasedness, and on X to use the Bayes property; both give the cross moment. The Bayes risk then collapses to zero, which is impossible in any model with noise. So the Bayesian and unbiasedness criteria are almost incompatible. The sample mean is the canonical casualty: Bayes only in a limit, so its admissibility needs a different argument, which comes in the next section.

# Admissibility

When is an estimator never beaten, and how is that tied to Bayes?

Note:
This section defines admissibility, proves that unique Bayes rules are admissible, states the converse through the complete class theorem, and shows the minimax companion with a worked binomial example.

### Admissibility {#admissibility video=admissibility book=s-admissibility-and-the-uniqueness-argument}

$\delta$ is **admissible** if no $\delta'$ has

$$R(\theta,\delta') \le R(\theta,\delta) \ \text{for every } \theta, \ \text{ strictly for some } \theta$$

- A minimal requirement: an inadmissible rule can be replaced for free
- $X \sim N(\theta,1)$: $X + \tfrac12$ has risk 1.25 against 1 for $X$, so it's inadmissible
- $X/2$ has risk $\tfrac14 + \tfrac14\theta^2$: better than $X$ near 0, worse far away
- Crossing risks: neither dominates, so admissibility ranks nothing

Note:
Admissibility is a weak criterion on purpose. It throws out only rules that are beaten everywhere, like adding a half to X, which costs a constant 0.25 for nothing. Halving X is a different story: it wins near zero and loses far away, so neither rule dominates. Admissibility is a filter, not a ranking, and the question is which rules survive it. Next, the first answer: Bayes rules.

### Unique Bayes rules are admissible {#uniqueness video=uniqueness book=s-admissibility-and-the-uniqueness-argument}

**Theorem.** If $\delta^\pi$ is the unique Bayes rule for $\pi$, then $\delta^\pi$ is admissible.

1. Suppose $\delta'$ dominates $\delta^\pi$, strictly at $\theta_1$
2. Integrate against $\pi$: $r(\pi,\delta') \le r(\pi,\delta^\pi)$, so $\delta'$ is Bayes
3. Uniqueness: $\delta' = \delta^\pi$ almost surely under every $P_\theta$
4. Then the risks are identical, contradicting strictness at $\theta_1$

Note:
Walk through the four steps. Domination survives integration, so the dominating rule is also Bayes. Uniqueness, in the strong form of equality almost surely under every P theta, forces the two rules to coincide, so they can't differ in risk anywhere. Stress that uniqueness is doing real work: without it, a second Bayes rule could tie on average and win at one theta. An alternative route uses full prior support plus continuous risk functions. Next, the converse.

### The converse: complete class theorems {#complete-class book=d-four-lemmas-about-bayes-rules-with-proofs}

- **Finite $\Theta$:** every admissible rule is Bayes for some prior
- Proof: the risk set is convex; separate it from $\{q : q_i < r_i\}$ by a hyperplane
- The hyperplane's normal vector, scaled, is the prior
- **General $\Theta$ (Wald):** admissible rules are Bayes or limits of Bayes rules

> [!QUESTION] Why should a frequentist care about priors, then?
> Because the good estimators all come from some prior. Searching over priors is searching over admissible rules.

Note:
Randomisation makes the risk set convex. An admissible rule's risk vector sits on its lower boundary, so a separating hyperplane touches it there, and the hyperplane's coefficients are nonnegative weights that you scale into a prior. In infinite spaces the argument survives only in the limit. The message for a frequentist audience: Bayes rules are the toolkit even if you never believe a prior. Next, the minimax companion.

### Minimax by a Bayes argument {#minimax book=d-blyth-s-method-and-why-dimension-two-is-the-edge}

Binomial, $n = 16$: prior $\text{Beta}(2, 2)$ gives $\delta = (X + 2)/20$, with constant risk $1/(4(1+\sqrt n)^2) = 0.01$.

```mermaid
xychart-beta
  title "Risk under squared error, n = 16"
  x-axis "θ" [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]
  y-axis "Risk" 0 --> 0.017
  line [0, 0.0056, 0.01, 0.0131, 0.015, 0.0156, 0.015, 0.0131, 0.01, 0.0056, 0]
  line [0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01]
```

Note:
If a Bayes rule's risk never exceeds its Bayes risk, it's minimax. The prior Beta of root n over 2, root n over 2, here Beta 2, 2, makes the risk constant, so the condition holds. The curved line is X over n, with worst case one sixty-fourth, about 0.0156. The flat line is the minimax rule at 0.01. The price is paid near the edges: X over n wins for theta below 0.2 or above 0.8. Next, Stein.

# The Stein phenomenon

The sample mean is inadmissible in three or more dimensions.

Note:
This section states the James-Stein theorem, plots its risk, proves it from Stein's identity, explains why three is the threshold, and reads the estimator as empirical Bayes.

## The result

### James and Stein, 1961 {#stein video=stein book=s-the-stein-phenomenon}

$X \sim N_p(\theta, I)$: $p$ problems bundled. The MLE $X$ has constant risk $p$.

$$\delta_{JS}(X) = \left(1 - \frac{p-2}{\lVert X\rVert^2}\right)X$$

**Theorem.** For $p \ge 3$, $R(\theta,\delta_{JS}) < p$ for every $\theta \in \mathbb{R}^p$. So $X$ is inadmissible.

- Shrinks every coordinate toward 0 by a common, data-chosen factor

Note:
State the theorem carefully: strict domination, at every theta, under total squared error. The estimator multiplies X by a factor less than one that depends on the length of X. A long X, meaning theta far from the origin, is barely shrunk; a short X is shrunk a lot. Next, how large the gain is.

### How much James-Stein saves, $p = 10$ {#stein-risk video=stein-risk book=d-stein-s-lemma-and-the-james-stein-risk-in-full}

```mermaid
xychart-beta
  title "Risk against λ = ‖θ‖², p = 10"
  x-axis "λ" [0, 1, 2, 5, 10, 20, 30, 50, 100]
  y-axis "Risk" 0 --> 11
  line [10, 10, 10, 10, 10, 10, 10, 10, 10]
  line [2.0, 2.74, 3.37, 4.78, 6.21, 7.59, 8.24, 8.86, 9.4]
```

Flat line: the MLE. Lower curve: James-Stein, risk 2 at the origin, below 10 everywhere.

Note:
The risk depends on theta only through its squared length lambda. At the origin James-Stein has risk 2 in any dimension, an 80 percent saving at p equal to 10. It rises toward 10 as lambda grows but never reaches it. The gain is large when the squared length is comparable to p or smaller, which is exactly when a prior centred at zero is plausible. Next, the objection everyone raises.

### "But the quantities are unrelated" {#stein-objection book=s-the-stein-phenomenon}

- The domination is in **total** risk, summed over coordinates
- Any single coordinate can be estimated worse for some $\theta$
- Pooling estimates one shared shrinkage factor from $\lVert X\rVert^2$
- A small bias in each coordinate buys a larger variance reduction

> [!QUESTION] Should I shrink unrelated estimates in practice?
> Only if total squared error is your real loss. If each estimate is judged alone, the guarantee doesn't apply.

Note:
The paradox dissolves once you say which loss you're minimising. The theorem is about the sum of squared errors. Wheat prices and batting averages bundled together still gain in total, but a particular coordinate can lose. In applied work, shrinkage pays most when the quantities are similar enough that a common centre makes sense, which is the empirical Bayes reading two slides ahead. Next, the proof.

## Why it works

### Stein's identity and the risk formula {#stein-proof video=stein-proof book=s-the-stein-phenomenon}

**Stein's identity:** for weakly differentiable $g$ with $\mathbb{E}\lvert\nabla\cdot g(X)\rvert < \infty$,

$$\mathbb{E}[(X-\theta)^\top g(X)] = \mathbb{E}[\nabla\cdot g(X)]$$

With $g(x) = -c\,x/\lVert x\rVert^2$ and $\nabla\cdot(x/\lVert x\rVert^2) = (p-2)/\lVert x\rVert^2$:

$$\mathbb{E}\lVert X + g(X) - \theta\rVert^2 = p - \big(2c(p-2) - c^2\big)\,\mathbb{E}\big[\lVert X\rVert^{-2}\big]$$

Note:
Stein's identity is one-dimensional integration by parts using the fact that the normal density's derivative is minus z times the density, applied coordinate by coordinate. Expand the risk of X plus g of X; the cross term becomes an expected divergence. The bracket is maximised at c equal to p minus 2, which gives James-Stein, and any c between zero and twice p minus 2 beats X. Next, why three dimensions.

### Why the threshold is exactly $p = 3$ {#why-three book=d-blyth-s-method-and-why-dimension-two-is-the-edge}

- **Sign:** $\nabla\cdot(x/\lVert x\rVert^2) = (p-2)/\lVert x\rVert^2$ helps only when $p > 2$
- **Finiteness:** $\mathbb{E}\lVert X\rVert^{-2} < \infty$ only when $p > 2$
- For $p \le 2$, every $c \ne 0$ gives infinite risk
- Stein (1956): $X$ is admissible for $p \le 2$
- Brown (1971): admissibility ↔ recurrence of a diffusion; Brownian motion is recurrent in 1 and 2 dimensions only

> [!QUESTION] Is three a coincidence of this construction?
> No. Both conditions are the same inequality, and Brown links it to Pólya's random-walk theorem.

Note:
Two separate requirements collapse to p greater than two. The divergence needs the right sign, and the expectation of one over the squared norm needs to be finite, since one over r squared isn't integrable near the origin in one or two dimensions. Brown's theorem gives the deep reason: for the flat prior, the associated diffusion is Brownian motion, recurrent in the plane and transient from three dimensions on. Next, where the estimator comes from.

### James-Stein as empirical Bayes {#empirical-bayes video=empirical-bayes book=s-the-stein-phenomenon}

```mermaid
flowchart LR
  P["Imagine θᵢ ~ N(0, τ²)"] --> B["Bayes rule shrinks Xᵢ by τ²/(τ²+1)"]
  P --> M["Marginally ‖X‖²/(τ²+1) ~ χ²ₚ"]
  M --> U["(p−2)/‖X‖² is unbiased for 1/(τ²+1)"]
  B --> J["Plug in: James-Stein"]
  U --> J
```

The prior is never assumed true; the gain holds at every fixed $\theta$.

Note:
If each theta i came from a normal centred at zero, the Bayes rule would shrink by tau squared over tau squared plus one. You don't know tau, but the marginal distribution of X tells you about it: since the expectation of one over a chi-squared with p degrees of freedom is one over p minus 2, the statistic p minus 2 over the squared norm estimates one over tau squared plus one without bias. Plug it in and you get James-Stein exactly. Next, refinements and uses.

### Refinements, and where empirical Bayes works {#refinements book=d-stein-s-lemma-and-the-james-stein-risk-in-full}

- **Positive part:** $(1 - (p-2)/\lVert X\rVert^2)_+X$ dominates $\delta_{JS}$; at $p=10$, $\lambda=10$, risk 6.10 against 6.20
- Positive part is itself inadmissible: it has a kink, and admissible rules are generalised Bayes, so smooth
- **SURE:** Stein's identity gives an unbiased risk estimate for tuning shrinkage
- **Two-group model:** estimate a null and non-null mixture from thousands of test statistics

Note:
When the squared norm is below p minus 2, James-Stein flips the sign of X, which is plainly silly; truncating at zero fixes that and lowers risk, about 6.1 against 6.2 in simulation. Yet even that is inadmissible, a reminder that admissibility is a demanding criterion. In practice Stein's identity is used to tune shrinkage and thresholding from data, and the empirical Bayes idea underlies the false discovery rate's two-group model. Next, large samples.

# Asymptotics and objective priors

When credible and confidence agree, and when "objective" fails.

Note:
This section states Bernstein-von Mises, shows how fast the normal approximation improves and where it fails, then derives Jeffreys' prior and shows that invariance guarantees neither good risk nor good coverage.

### Bernstein-von Mises {#bvm video=bernstein-von-mises book=s-bernstein-von-mises}

**Theorem (informal).** In a regular parametric model, with a prior density positive and continuous at $\theta_0$:

$$\sqrt n(\theta-\hat\theta_n) \mid X \ \to\ N\big(0, I(\theta_0)^{-1}\big)$$

in total variation, in $P_{\theta_0}$-probability.

- Proof idea: a Laplace approximation; the log-likelihood is quadratic near $\hat\theta_n$
- The prior is locally flat, so it drops out of the limit

> [!QUESTION] So credible and confidence intervals coincide?
> Asymptotically, in regular models, yes: same set, different justifications.

Note:
Regular means smooth, finite-dimensional, identifiable, with the truth in the interior. The log-likelihood near its maximum is a quadratic whose curvature is n times the Fisher information, which is the log of a normal density. The prior, being continuous and positive at the truth, is nearly constant on the shrinking neighbourhood where the posterior lives, so it disappears. This resolves the tension the chapter opened with, but only in this large-sample, regular case. Next, how fast.

### How fast the posterior turns normal {#bvm-rate book=d-bernstein-von-mises-an-outline-and-three-failures-computed}

Uniform prior, binomial data with $x/n = 0.3$: total variation between the beta posterior and its normal approximation.

```mermaid
xychart-beta
  title "Total variation to the normal approximation"
  x-axis "n" [20, 200, 2000]
  y-axis "TV distance" 0 --> 0.06
  bar [0.057, 0.017, 0.005]
```

Each tenfold increase in $n$ cuts the distance by about $\sqrt{10}$: the $n^{-1/2}$ skewness correction.

Note:
This makes the theorem concrete. At twenty observations the approximation is off by almost six percent in total variation; at two thousand, half a percent. The rate is root n, from the skewness term in the Laplace expansion. So in practice, a credible interval and a Wald interval agree to within that error. Next, three ways the theorem fails.

### Three failures of Bernstein-von Mises {#bvm-failures book=d-bernstein-von-mises-an-outline-and-three-failures-computed}

| Failure | Example | What happens |
|---|---|---|
| Truth on the boundary | $\theta \ge 0$, $\theta_0 = 0$ | Randomly truncated normal |
| Support depends on $\theta$ | Uniform$(0,\theta)$ | Rate $n$, exponential limit |
| Misspecified likelihood | Fit $N(\theta,1)$, true variance 4 | 95% interval covers 67.3% |

> [!WARNING]
> Under misspecification the posterior variance is $V^{-1}/n$; the MLE's is the sandwich $V^{-1}WV^{-1}/n$.

Note:
Each row breaks one hypothesis. On the boundary, the truncation point doesn't vanish in the root-n scale. With parameter-dependent support, the likelihood isn't smooth, so local asymptotic normality fails and the rate is n. The third is the one that bites in practice: fit a model with the wrong variance and the credible interval is too narrow by a factor of two forever, covering about 67 percent whatever the sample size. Next, objective priors.

### Jeffreys' prior {#jeffreys video=jeffreys book=s-objective-priors-and-jeffreys-prior}

$$\pi_J(\theta) \propto \sqrt{\det I(\theta)}$$

- **Invariant:** $I_\phi = J^\top I_\theta J$, so $\sqrt{\det I_\phi} = \sqrt{\det I_\theta}\,\lvert\det J\rvert$
- Binomial: $\text{Beta}(1/2, 1/2)$, proper, posterior proper for every $x$
- Poisson: $\theta^{-1/2}$, improper, posterior $\text{Gamma}(s + 1/2,\ n)$
- Normal $(\mu,\sigma)$ jointly: $\pi_J \propto 1/\sigma^2$
- Reference priors extend this to nuisance parameters

Note:
Jeffreys' prior is built so that the choice of parameterisation doesn't matter: the Fisher information transforms with the square of the Jacobian, so its root transforms exactly like a density. Run through the three standard cases. The binomial case sits between the uniform and Haldane priors. Reference priors, from Bernardo and later Berger and Sun, agree with Jeffreys in one dimension and can differ with nuisance parameters. Next, what invariance doesn't buy.

### Joint Jeffreys under-covers in the normal model {#jeffreys-coverage book=d-jeffreys-prior-invariance-proved-and-a-coverage-failure}

Prior $\sigma^{-k}$: $k = 1$ gives exactly the $t_{n-1}$ interval; joint Jeffreys, $k = 2$, gives a shorter $t_n$ interval.

```mermaid
xychart-beta
  title "Coverage of the 95% interval under joint Jeffreys"
  x-axis "n" [3, 5, 10, 30]
  y-axis "Coverage" 0.85 --> 0.96
  bar [0.878, 0.917, 0.936, 0.946]
```

Note:
Integrate sigma out of the posterior and you get a t distribution with n plus k minus 2 degrees of freedom. With one over sigma, it's the familiar t interval with exact coverage. With the joint Jeffreys prior, it's a t with n degrees of freedom and a smaller scale, and coverage drops to 88 percent at n equal to 3. Jeffreys himself recommended one over sigma here, and probability matching explains why. Next, the conditions that bite.

### Where the conditions bite {#conditions video=conditions book=s-where-the-conditions-bite}

- **"Objective" isn't "good risk":** Jeffreys for $N_p(\theta, I)$ is flat, so its Bayes rule is $X$, inadmissible for $p \ge 3$
- **BvM needs regularity:** nonparametric posteriors can be consistent yet give credible sets with wrong coverage
- **Uniqueness is load-bearing:** a non-unique Bayes rule can be inadmissible

> [!QUESTION] Then what does invariance guarantee?
> Only that two analysts using different parameterisations agree. Not coverage, and not risk.

Note:
Three cautions tie the session together. The flat Jeffreys prior on a multivariate normal mean lands exactly on the estimator Stein beat. Consistency of a posterior doesn't imply its credible sets are calibrated once the model is infinite-dimensional. And the admissibility theorem genuinely needs uniqueness. Next, the summary.

# Summary

The framework in one slide, the theorems in one table, and what comes next.

Note:
Four slides: the key ideas, the results to remember, a guide to which criterion answers which question, and the step to the research tier and the next chapter.

### Key ideas {#key-ideas video=where-next}

- A Bayes rule minimises posterior expected loss at each $x$
- Mean, median, mode, quantile: one theorem, four losses
- Unique Bayes ⇒ admissible; admissible ⇒ Bayes or a limit of Bayes
- $X$ is inadmissible for $p \ge 3$; James-Stein is empirical Bayes
- Bernstein-von Mises: credible ≈ confidence in regular large samples
- Invariance guarantees agreement across parameterisations, not coverage or risk

Note:
Read these back as the story. Decision theory gives one definition of a Bayes rule, which yields all the familiar summaries. That definition connects to frequentist admissibility in both directions. The same machinery explains why shrinkage beats the MLE in three or more dimensions. Asymptotically the two schools agree, and objective priors don't settle the disagreements that remain. Next, the results in a table.

### Results to remember {#results}

| Result | Statement | Key condition |
|---|---|---|
| Bayes rule | $\delta^\pi(x) = \operatorname*{arg\,min}_a \mathbb{E}[L(\theta,a)\mid x]$ | Finite Bayes risk |
| Admissibility | Unique Bayes ⇒ admissible | Uniqueness under every $P_\theta$ |
| Complete class | Admissible ⇒ Bayes or limit | Finite $\Theta$, or Wald |
| James-Stein | Risk $p - (p-2)^2\mathbb{E}\lVert X\rVert^{-2}$ | $p \ge 3$ |
| Bernstein-von Mises | Posterior $\to N(\hat\theta_n, I^{-1}/n)$ | Regular model |

Note:
Each row pairs a statement with the condition that does the work. Drill the conditions as much as the statements, because the session's failures all came from dropping one: non-uniqueness, two dimensions, a boundary, a misspecified likelihood. Next, which tool answers which question.

### Which criterion answers which question {#which-tool}

```mermaid
flowchart TD
  Q["What do you need?"] --> A["A rule never beaten everywhere"] --> AB["Unique Bayes rule, or check via Blyth"]
  Q --> M["The best worst case"] --> MB["Bayes rule with constant risk"]
  Q --> S["Many means, total squared error"] --> SB["Shrinkage: James-Stein or empirical Bayes"]
  Q --> I["An interval valid both ways"] --> IB["Regular large sample: BvM"]
```

Note:
Use this as a map from goals to tools. Admissibility comes from Bayes rules or Blyth's limiting argument. Minimax rules come from Bayes rules whose risk is constant. Many simultaneous means call for shrinkage. And an interval with both a Bayesian and a frequentist reading needs a regular model and a large sample. Next, what comes after.

### What's next {#whats-next video=where-next book=s-stepping-up}

- **Research tier:** posteriors without closed form, approximated by simulation that can fail silently
- Misspecified likelihoods replaced by general losses
- In-context learning read as an implicit Bayesian update
- **Next chapter:** estimation answers "how much"; hypothesis tests ask "is anything there at all?"

Note:
This tier took the model, the prior, and the likelihood as given. Research drops each assumption: posteriors computed by Markov chain Monte Carlo, Bayesian updating with a loss instead of a likelihood when the model is wrong, and transformers whose behaviour on a prompt reads like a posterior over tasks. The next chapter changes the question entirely, from how large an effect is to whether there is one. Close by inviting questions.
