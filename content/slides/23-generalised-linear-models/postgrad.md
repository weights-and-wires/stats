---
title: Generalised linear models, as one family
subtitle: What do you do when the response is a count, or a yes or no?
notes: |
  The undergraduate session told logistic and Poisson regression as two stories that share a score. Today we prove why they share it, and we attach the conditions the informal story left out.
---

# Introduction

One family, one set of theorems, and the conditions that make them true.

Note:
We open by restating what the undergraduate session left informal, list the tools we assume, and lay out the route from the family to its failures.

### Two stories, one family {#one-family video=one-family book=s-what-you-already-know}

- Logistic and Poisson regression share the score $X^\top(\mathbf{y} - \boldsymbol\mu)$
- Both belong to one **exponential dispersion family**
- Prove the score, concavity, and asymptotics once; every member inherits them
- The unification also exposes a gap: a concave log-likelihood need not have a maximum

> [!KEY]
> Concavity gives uniqueness. Existence is a separate condition on the data.

Note:
The shared score was a coincidence in the undergraduate story. Here it becomes a consequence of one family. The payoff is economy: one proof covers logistic, Poisson, and the Gaussian linear model at once. The cost is honesty about conditions. The most important one, that concavity does not imply existence, is exactly where practitioners run into separation.

### What you already know {#already-know book=s-what-you-already-know}

- A model: random component, $\eta = \mathbf{x}^\top\boldsymbol\beta$, link $g(\mu) = \eta$
- Canonical-link score $U(\boldsymbol\beta) = X^\top(\mathbf{y} - \boldsymbol\mu)$
- $\hat{\boldsymbol\beta}$ solves $U = \mathbf{0}$, computed by iteratively reweighted least squares
- $I(\theta) = -\mathbb{E}[\partial^2\ell/\partial\theta^2]$
- $\hat\theta \xrightarrow{d} N(\theta, I(\theta)^{-1})$ under regularity, as $n \to \infty$

Note:
These are the five facts we build on. The first three come from the undergraduate session. The last two come from the likelihood chapter. Today's theorems sharpen each of them: the score gets a general derivation, the fitting algorithm gets an equivalence proof, and the asymptotic normality gets a proof that needs no separate consistency step.

### The road ahead {#roadmap}

The talk moves from the family to its theorems and then to where they fail.

```mermaid
flowchart LR
  A["Dispersion family"] --> B["Concavity and existence"]
  B --> C["Fisher scoring"]
  C --> D["Wald, score, LR"]
  D --> E["Repairs and their limits"]
  E --> F["Summary"]
```

Note:
First the family and its mean-variance relationship. Then concavity under the canonical link, and the separate question of existence. Then the equivalence of Fisher scoring, Newton's method, and reweighted least squares. Then the three asymptotic tests and their link to the deviance. We finish with the repairs: Firth's penalty for separation, and quasi-likelihood for a wrong variance.

# The exponential dispersion family

Note:
This section defines the family, derives its mean and variance from one identity, lists its members, and shows that a variance function pins a family down.

### The definition {#definition video=dispersion-family book=s-the-exponential-dispersion-family}

$Y$ belongs to an **exponential dispersion family** if

$$f(y \mid \theta, \phi) = \exp\left\{\frac{y\theta - b(\theta)}{a(\phi)} + c(y,\phi)\right\}$$

- $\theta$: the **natural parameter**
- $\phi$: the **dispersion parameter**
- $b$: the cumulant function, which carries the moments

Note:
Write the form on the board and name each piece. The natural parameter multiplies y. The dispersion parameter scales the whole exponent. The function b is where the moments live, as the next slide shows. Every distribution in this chapter, Bernoulli, Poisson, and normal, can be rewritten in this form.

### Mean and variance from $b$ {#moments video=dispersion-family book=s-the-exponential-dispersion-family}

Differentiate $\int f(y \mid \theta, \phi)\,dy = 1$ in $\theta$, once and twice:

$$\mathbb{E}[Y] = b'(\theta), \qquad \operatorname{Var}(Y) = b''(\theta)\,a(\phi)$$

Write $\mu = b'(\theta)$, invert to $\theta(\mu)$, and define $V(\mu) = b''(\theta(\mu))$:

$$\operatorname{Var}(Y) = a(\phi)\,V(\mu)$$

Note:
The first derivative of the normalisation identity gives the mean; the second gives the variance. The cumulant generating function gives a cleaner route, which avoids justifying the swap of derivative and integral. The variance function V is the key object: every generalised linear model inherits its mean-variance relationship from it.

### Three members {#members video=members book=s-the-exponential-dispersion-family}

The following table lists the members used so far.

| Family | $\theta$ | $V(\mu)$ | $a(\phi)$ | Canonical link |
|---|---|---|---|---|
| Bernoulli | $\ln\frac{\mu}{1-\mu}$ | $\mu(1-\mu)$ | 1 | logit |
| Poisson | $\ln\mu$ | $\mu$ | 1 | log |
| Gaussian | $\mu$ | 1 | $\sigma^2$ | identity |

**Canonical link:** $g = (b')^{-1}$, so $\eta = \theta$.

Note:
Read the rows. Bernoulli has variance mu times 1 minus mu; Poisson has variance equal to the mean; the Gaussian has a flat variance function, which is the constant-variance linear model as a special case. The canonical link makes the linear predictor equal to the natural parameter. That single property drives every theorem in the next section.

### Does $V$ pin down the family? {#morris book=d-cumulants-of-the-family-and-the-variance-function-that-pins-it-down}

**Lemma (Morris, 1982).** With $a(\phi)$ fixed, $V$ and the range of means determine a natural exponential family.

- $\theta(\mu) = \int d\mu / V(\mu)$; $V(\mu) = \mu^2$ gives the gamma family
- No dispersion family on the integers has $\operatorname{Var}(Y) = 1.8\,\mu$ for every $\mu$

> [!QUESTION] So what is quasi-Poisson fitting?
> Not a likelihood. It uses two moments only, which is why it needs estimating-function theory.

Note:
The proof is one line: since d mu over d theta equals V of mu, integrating gives theta, and then b, and a Laplace transform determines its measure. The consequence matters in practice. A Poisson-like model with variance 1.8 times the mean lives on the lattice of multiples of 1.8, not on the integers. So quasi-Poisson is not the likelihood of any family, and its theory comes from estimating equations, at the end of the talk.

# Concavity, existence, and fitting

Note:
This section proves concavity under the canonical link, separates existence from uniqueness, and shows why Fisher scoring, Newton's method, and reweighted least squares coincide.

## Concavity

### The theorem {#concavity video=concavity book=s-canonical-links-concavity-and-a-unique-maximum}

Under the canonical link,

$$\ell(\boldsymbol\beta) = \sum_{i=1}^n \frac{y_i\eta_i - b(\eta_i)}{a(\phi)} + c(y_i,\phi), \qquad \eta_i = \mathbf{x}_i^\top\boldsymbol\beta$$

is **concave** in $\boldsymbol\beta$, and **strictly concave** when $X$ has full column rank and every $b''(\eta_i) > 0$.

Note:
State the theorem carefully, including both conditions for strictness. Full column rank rules out redundant predictors. Positive b double prime rules out observations whose variance has collapsed to zero, which happens only at the boundary. The proof is one computation, on the next slide.

### The step that carries the proof {#hessian video=concavity book=s-canonical-links-concavity-and-a-unique-maximum}

$$\frac{\partial^2\ell}{\partial\boldsymbol\beta\,\partial\boldsymbol\beta^\top} = -\frac{X^\top W X}{a(\phi)}, \qquad W = \operatorname{diag}\big(b''(\eta_i)\big)$$

- Each $b''(\eta_i)$ is a variance, so $W \succeq 0$
- So the Hessian is negative semidefinite for any $X$
- Full rank and $b''(\eta_i) > 0$ make it negative definite

> [!QUESTION] Does this hold for the probit link?
> Not by this argument. A non-canonical Hessian picks up a term in $y_i - \mu_i$.

Note:
Differentiate the log-likelihood twice in beta. The y times eta term is linear and vanishes. The b of eta term gives b double prime times x x transpose for each observation. Because b double prime is a variance, the weight matrix is non-negative, and X transpose W X is positive semidefinite. With the minus sign, the Hessian is negative semidefinite. That is concavity.

### A single hill {#profile video=concavity book=s-canonical-links-concavity-and-a-unique-maximum}

Undergraduate example, $x = (-1, 0, 1, 2)$, $y = (0, 1, 0, 1)$: profile log-likelihood in the slope.

```mermaid
xychart-beta
  title "Profile log-likelihood, peak at β₁ = 0.908"
  x-axis "Slope β₁" [-1, -0.5, 0, 0.5, 1, 1.5, 2, 2.5, 3]
  y-axis "Profile log-likelihood" -4.5 --> -2
  line [-4.351, -3.426, -2.773, -2.426, -2.351, -2.474, -2.724, -3.05, -3.425]
```

Note:
Here is the theorem on a concrete example. For each slope we maximise over the intercept and plot the result. The curve is a single smooth hill whose top sits at 0.908, the estimate the undergraduate session reached by hand, with log-likelihood about minus 2.347. Concavity guarantees there is no second hill to get stuck on. It does not guarantee the hill has a top, which is the next subsection.

## Existence

### Uniqueness is not existence {#existence book=d-existence-of-the-estimate-a-proof-for-logistic-and-poisson-regression}

Write $s_i = 2y_i - 1$.

**Theorem (Albert and Anderson, 1984).** With $X$ of full column rank, the logistic estimate exists, and is unique, if and only if no $\mathbf{v} \ne \mathbf{0}$ has $s_i\mathbf{x}_i^\top\mathbf{v} \ge 0$ for every $i$.

- **Complete separation:** strict inequality for every $i$
- **Quasi-complete:** equality for some $i$

Note:
This theorem says exactly when concavity is enough. If a separating direction exists, every term of the log-likelihood is non-decreasing along it, so no point can be a maximiser. If none exists, the log-likelihood falls at least linearly along every ray, its superlevel sets are bounded, and the maximum is attained. The same argument has a Poisson analogue, where a group of all-zero counts plays the role of separation.

### Climbing without a summit {#separation video=separation book=s-separation-and-firth-s-correction}

With $y = (0, 0, 1, 1)$, the point $x = 0.5$ separates the classes. Along $\boldsymbol\beta = c(-1, 2)$:

| $c$ | 0 | 0.5 | 1 | 2 | 5 | 10 |
|---|---|---|---|---|---|---|
| $\ell$ | $-2.773$ | $-1.351$ | $-0.724$ | $-0.259$ | $-0.013$ | $-0.0001$ |

The log-likelihood is concave, rises towards 0, and never attains it.

Note:
Walk along the separating direction. Each step pushes every fitted probability closer to its observed outcome, so the log-likelihood keeps rising towards zero. It is still concave, exactly as the theorem says. But it never reaches its supremum, so no finite maximiser exists. Existence fails even though uniqueness would hold. This is the gap the introduction promised.

## Fitting

### Fisher scoring {#fisher-scoring video=fisher-scoring book=s-fisher-scoring-equals-iteratively-reweighted-least-squares}

Replace the observed information in Newton's method with its expectation:

$$\boldsymbol\beta^{(t+1)} = \boldsymbol\beta^{(t)} + I(\boldsymbol\beta^{(t)})^{-1}U(\boldsymbol\beta^{(t)}), \qquad I = \mathbb{E}\left[-\frac{\partial^2\ell}{\partial\boldsymbol\beta\,\partial\boldsymbol\beta^\top}\right]$$

- Canonical link: the Hessian $-X^\top WX/a(\phi)$ has no $y$ in it
- So it equals its expectation: **Fisher scoring = Newton = IRLS**

Note:
Fisher scoring uses the expected curvature instead of the observed one. Under a canonical link the Hessian depends on beta only through the linear predictors, not on the data, so it already equals its own expectation. Newton's method and Fisher scoring are then the same algorithm, and both are the reweighted least squares of the undergraduate session, with weights built from the variance function.

### Off the canonical link {#non-canonical video=fisher-scoring book=s-fisher-scoring-equals-iteratively-reweighted-least-squares}

- A probit or identity-link Poisson Hessian gains a term in $y_i - \mu_i$
- Its expectation is zero, but it does not vanish observation by observation
- Newton's method and Fisher scoring then take different paths

> [!QUESTION] Which does software use?
> Most packages fit every generalised linear model by Fisher scoring. That choice is a modelling decision worth knowing.

Note:
For a non-canonical link the chain rule leaves an extra derivative, and the second derivative of the log-likelihood carries a residual term. Averaging over y kills it, so Fisher scoring ignores it; Newton's method keeps it. On a probit fit the two algorithms take different steps, though they converge to the same estimate. A practical consequence: standard errors from observed and expected information can differ off the canonical link.

# Asymptotic inference

Note:
This section derives three tests from one limit, connects the likelihood ratio to the deviance, and shows the Wald test misbehaving.

### One limit {#limit book=d-consistency-and-asymptotic-normality-through-convexity}

Under regularity, as information accumulates,

$$\hat{\boldsymbol\beta} \xrightarrow{d} N\big(\boldsymbol\beta, I(\boldsymbol\beta)^{-1}\big)$$

- Under the canonical link, concavity makes consistency free
- Concave random functions converging pointwise converge uniformly on compacts (Hjort and Pollard)
- The same argument gives existence with probability tending to one

Note:
In the likelihood chapter, asymptotic normality needed a separate consistency step. Under the canonical link, concavity removes it. The log-likelihood, recentred and rescaled, converges pointwise to a concave quadratic, and the convexity lemma upgrades that to convergence of the maximisers. As a bonus, the maximiser lies in a bounded set with probability tending to one, which is existence in large samples.

### Three tests from one limit {#three-tests video=three-tests book=s-asymptotic-inference-wald-score-and-likelihood-ratio}

The tests of $H_0: \boldsymbol\beta = \boldsymbol\beta_0$ use the likelihood differently.

| Test | Statistic | Needs |
|---|---|---|
| Wald | $(\hat{\boldsymbol\beta}-\boldsymbol\beta_0)^\top I(\hat{\boldsymbol\beta})(\hat{\boldsymbol\beta}-\boldsymbol\beta_0)$ | Unrestricted fit |
| Score | $U(\boldsymbol\beta_0)^\top I(\boldsymbol\beta_0)^{-1}U(\boldsymbol\beta_0)$ | Only the null |
| Likelihood ratio | $2[\ell(\hat{\boldsymbol\beta}) - \ell(\boldsymbol\beta_0)]$ | Both fits |

All three tend to $\chi^2_p$ under $H_0$.

Note:
Wald measures how far the estimate sits from the null, in units of the curvature at the estimate. Score measures the slope of the log-likelihood at the null, so it needs no fit under the alternative. The likelihood ratio compares the two heights directly. They agree to first order, and they typically agree closely except in small samples or near a boundary such as separation.

### The four points, three answers {#three-numbers video=three-tests book=s-asymptotic-inference-wald-score-and-likelihood-ratio}

Testing slope $= 0$ on $x = (-1, 0, 1, 2)$, $y = (0, 1, 0, 1)$:

- Wald: 0.70
- Score: 0.80
- Likelihood ratio: 0.85

All far below $\chi^2_{1,0.05} = 3.84$: no evidence of a slope.

> [!QUESTION] Four points and they still disagree?
> With $n = 4$ the quadratic approximation is rough. The ordering reflects how each test reads the curvature.

Note:
Here are the three statistics on the running example. They are close, and they tell the same story: four points carry almost no evidence about the slope. The differences come from where each test measures the curvature. With so little data, quote the likelihood ratio, for reasons the next slide but one makes vivid.

### Deviance difference is the likelihood ratio {#deviance-lr video=deviance-lr book=s-asymptotic-inference-wald-score-and-likelihood-ratio}

Each deviance is measured from the same saturated model, so it cancels:

$$D_0 - D_1 = 2\left[\ell(\hat{\boldsymbol\beta}_1) - \ell(\hat{\boldsymbol\beta}_0)\right]$$

- Compare with $\chi^2$ on the difference in parameter counts: **analysis of deviance**
- Needs nesting, maximum likelihood fits, and fixed $p$ as $n$ grows
- Four points: $5.545 - 4.695 = 0.85$

Note:
This identity ties the undergraduate deviance to today's tests. Subtracting two deviances cancels the saturated log-likelihood and leaves twice the gain in log-likelihood, which is the likelihood ratio statistic. For the four points, the intercept-only deviance is 5.545 and the slope model's is 4.695, a drop of 0.85, matching the previous slide.

### The Wald statistic can fall as the effect grows {#wald-falls book=d-the-wald-statistic-can-fall-as-the-effect-grows}

Two groups of 50; group 0 has 25 successes, group 1 has $k$.

```mermaid
xychart-beta
  title "Wald z² versus likelihood ratio"
  x-axis "Successes k in group 1" [30, 40, 44, 47, 48, 49]
  y-axis "Statistic" 0 --> 40
  line [1.01, 9.37, 14.74, 17.42, 16.81, 13.76]
  line [1.01, 10.13, 17.81, 26.58, 30.54, 35.49]
```

> [!WARNING]
> In logistic regression, prefer likelihood ratio tests to Wald.

Note:
The rising line is the likelihood ratio, which grows steadily with the evidence. The other line is the Wald statistic squared: it peaks at 47 and then falls, so 49 successes out of 50 look less significant than 47. The estimate grows like a logarithm while its standard error grows like a power, so their ratio shrinks. This is Hauck and Donner's result, and the reason to report likelihood ratio tests and profile intervals for logistic regression.

# Repairs and their limits

Note:
This section repairs separation with Firth's penalty, relaxes the full distribution to two moments with quasi-likelihood and generalised estimating equations, and ends with the four conditions that do real work.

## Firth's correction

### Penalising towards a summit {#firth video=firth book=s-separation-and-firth-s-correction}

$$U^\star(\boldsymbol\beta) = U(\boldsymbol\beta) + \tfrac12\,\frac{\partial \log\det I(\boldsymbol\beta)}{\partial\boldsymbol\beta}$$

Equivalent to maximising the likelihood times a Jeffreys prior.

```mermaid
xychart-beta
  title "Separated data along β = c(−1, 2)"
  x-axis "Slope 2c" [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6]
  y-axis "Log-likelihood" -3.5 --> 0
  line [-2.77, -1.93, -1.35, -0.97, -0.72, -0.55, -0.42, -0.33, -0.26, -0.2, -0.16, -0.12, -0.1]
  line [-2.66, -1.91, -1.6, -1.57, -1.69, -1.86, -2.04, -2.22, -2.41, -2.59, -2.78, -2.98, -3.18]
```

Note:
Firth adds half the gradient of the log determinant of the information to the score. Along the separating direction, the plain log-likelihood, the upper curve, climbs forever. The penalty falls away faster, so the penalised curve, the lower one, has a peak, at a slope of 1.31. A finite maximiser always exists, at the cost of a small bias towards zero when separation was never a problem.

### Firth in a two-by-two table {#firth-table book=d-firth-s-penalty-in-a-two-by-two-table}

For two groups, $\det I = \prod_j n_j p_j(1-p_j)$, so each group is fitted at

$$\tilde p_j = \frac{y_j + \frac12}{n_j + 1}$$

- That is the Haldane correction: add one half to every cell
- 3 of 10 against 10 of 10: the plain slope is infinite
- Firth: $\tilde\beta_1 = \ln\dfrac{10.5/0.5}{3.5/7.5} = \ln 45 \approx 3.807$

> [!QUESTION] Is Firth only a patch for separation?
> No. It removes the $O(n^{-1})$ bias term, and it gives finite estimates for every binomial dataset with full-rank $X$.

Note:
In the saturated two-group case the penalised log-likelihood separates by group, and each group's estimate adds one half to its successes and its failures. The old Haldane correction falls out as a theorem. On the example, the ordinary slope is infinite by quasi-complete separation, and Firth gives log 45, about 3.8. Kosmidis and Firth prove finiteness in general for binomial models.

## Quasi-likelihood

### Two moments, no distribution {#quasi video=quasi-likelihood book=s-quasi-likelihood-and-generalised-estimating-equations}

Specify only $\mathbb{E}[Y_i] = \mu_i$ and $\operatorname{Var}(Y_i) = \phi V(\mu_i)$. Solve

$$D^\top\operatorname{diag}\{V(\mu_i)\}^{-1}(\mathbf{y}-\boldsymbol\mu) = \mathbf{0}, \qquad D = \frac{\partial\boldsymbol\mu}{\partial\boldsymbol\beta^\top}$$

- Under the canonical link it reduces to $X^\top(\mathbf{y} - \boldsymbol\mu)$
- $\phi$ cancels, so it need not be known; it rescales the standard errors

Note:
Quasi-likelihood keeps the score a full likelihood would have produced and throws away the rest of the distribution. Because the dispersion multiplies every term, it cancels from the estimating equation. The estimates are the same as a Poisson fit; only the standard errors change, by the square root of the estimated dispersion.

### Clusters and the sandwich {#gee book=d-estimating-functions-the-sandwich-and-wedderburn-s-optimality}

**Generalised estimating equations:** a working correlation $V_i$ within each cluster $i$.

$$\sqrt K(\hat{\boldsymbol\beta} - \boldsymbol\beta_0) \xrightarrow{d} N\left(\mathbf{0}, A^{-1}BA^{-1}\right)$$

- Consistent even with the wrong $V_i$, if the mean model is right
- Sandwich: estimate $B$ from residual outer products
- Asymptotics run in $K$ clusters, not total observations

> [!QUESTION] Is the quasi-score optimal?
> Among linear estimating functions, yes, with the right variance: a Gauss-Markov theorem for estimating equations.

Note:
Generalised estimating equations extend quasi-likelihood to clustered data. The estimating function has mean zero whenever the mean model is right, whatever working correlation you plug in, so the estimate stays consistent. The sandwich covariance corrects the standard errors. Warn the audience: with ten clusters of a thousand patients, the sandwich averages ten outer products and underestimates the variance.

## Where the conditions bite

### Four conditions, part one {#conditions-one video=conditions book=s-where-the-conditions-bite}

- **Concavity gives uniqueness, not existence.** A fit that fails under separation reports on the data, not on a bug.
- **Newton equals Fisher scoring only under the canonical link.** For a probit, the algorithm a package picks matters.

Note:
These two conditions come from the fitting section. Treating a separation failure as an implementation bug is the most common misreading of the concavity theorem. And the tidy equivalence of algorithms is a property of the canonical link; off it, the package's default is a decision you should know about.

### Four conditions, part two {#conditions-two video=conditions book=s-where-the-conditions-bite}

- **The chi-square limits need fixed $p$ as $n$ grows.** Let $p$ grow with $n$ and the approximation breaks well before $p$ approaches $n$.
- **Quasi-likelihood needs the mean right.** It buys robustness to the variance, not to the link or omitted predictors.

> [!QUESTION] What does "p grows with n" look like at work?
> Wide models with thousands of features. The research session shows the logistic estimate is biased there.

Note:
These two conditions come from the inference section. The asymptotic regime is fixed dimension and growing sample, and modern wide datasets violate it. Quasi-likelihood and the sandwich fix the variance, but a misspecified mean converges to a pseudo-true value, and the sandwich then gives an honest standard error for the wrong target.

# Summary

Note:
This section collects the key ideas, the results to remember, a decision guide for tests and repairs, and a pointer forward.

### Key ideas {#key-ideas book=s-stepping-up}

- Every model here is one exponential dispersion family with $\operatorname{Var}(Y) = a(\phi)V(\mu)$
- Canonical link: concave log-likelihood, and Newton = Fisher scoring = IRLS
- Wald, score, and likelihood ratio share one $\chi^2$ limit
- The deviance difference is the likelihood ratio
- Concavity gives uniqueness, never existence; Firth restores existence
- Quasi-likelihood and estimating equations need only the mean right

Note:
Read these back as one argument. The family supplies the mean-variance relationship. The canonical link makes the log-likelihood concave and the algorithms coincide. One limit gives three tests, and the deviance difference is one of them. Separation breaks existence, Firth repairs it, and quasi-likelihood relaxes the distribution to two moments.

### Results to remember {#formulas book=s-stepping-up}

| Result | Statement |
|---|---|
| Family | $f = \exp\{(y\theta - b(\theta))/a(\phi) + c(y,\phi)\}$ |
| Moments | $\mathbb{E}Y = b'(\theta)$, $\operatorname{Var}Y = a(\phi)b''(\theta)$ |
| Hessian, canonical | $-X^\top W X / a(\phi)$, $W = \operatorname{diag}(b''(\eta_i))$ |
| Limit | $\hat{\boldsymbol\beta} \xrightarrow{d} N(\boldsymbol\beta, I^{-1})$ |
| Firth score | $U + \tfrac12\,\partial\log\det I/\partial\boldsymbol\beta$ |
| Sandwich | $A^{-1}BA^{-1}$ |

Note:
These six lines carry the whole session. The family and its moments come first. The Hessian gives concavity and the algorithm equivalence. The limit gives the three tests. Firth's score repairs separation, and the sandwich gives valid standard errors when the variance model is wrong.

### Which test, which repair {#which-tool}

Diagnose first, then pick the repair.

```mermaid
flowchart TD
  F["Fitted model"] --> S{"Huge coefficients or no convergence?"}
  S -->|"yes"| FI["Separation: Firth penalty"]
  S -->|"no"| V{"Deviance far above its df?"}
  V -->|"yes"| Q["Quasi-likelihood, or sandwich if clustered"]
  V -->|"no"| T["Likelihood ratio tests and profile intervals"]
```

Note:
This is the workflow to take away. First check for separation, because every downstream number is meaningless without a finite estimate. Then check the dispersion; if the counts are overdispersed or clustered, switch to quasi-likelihood or the sandwich. Then test with likelihood ratios rather than Wald statistics, especially for large coefficients in logistic regression.

### What's next {#whats-next book=s-stepping-up}

- The research session lets $p$ grow with $n$, where the $\chi^2$ limits fail
- It follows the family into machine learning: a softmax layer is multinomial logistic regression
- The next chapter, **resampling and rank methods**: every model so far named a distribution; what if you would rather not?

Note:
Close by pointing up and forward. The research session asks what survives when the number of parameters grows with the sample, and why a network's softmax output, fitted by the same maximum likelihood principle, produces probabilities that are not calibrated. The next chapter drops the named distribution altogether. Thank the audience and take questions.
