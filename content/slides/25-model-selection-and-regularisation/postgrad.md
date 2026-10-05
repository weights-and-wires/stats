---
title: Model selection and regularisation, as theorems
subtitle: How do you choose among models without fooling yourself?
notes: |
  The undergraduate tier gave us four recipes: AIC, BIC, ridge, and the lasso. Today we ask what each one is estimating, what conditions its guarantee needs, and why no single rule can serve every goal at once.
---

# Introduction

Four recipes, four targets.

Note:
This section reframes the recipes as estimators with targets, lists the facts we need, and sets out the route.

### What is each recipe estimating? {#four-targets video=four-targets book=s-what-you-already-know}

| Recipe | What it turns out to be |
|---|---|
| AIC | An estimate of predictive risk in Kullback-Leibler terms |
| BIC | An approximation to a log marginal likelihood |
| Ridge | The posterior mean under a Gaussian prior |
| Lasso | Near-oracle prediction, under a condition on the design |

> [!KEY]
> The question: how do you choose among models without fooling yourself, and what does each rule promise when you do?

Note:
At the undergraduate level these were four formulas with intuitions attached. Each one has a precise target and a theorem with conditions. Once you know the targets, the disagreements stop looking like bugs. AIC and BIC disagree because they estimate different things. Ridge is not merely like a Bayesian estimator; it is one. And the lasso's guarantee is only as good as a condition on the design matrix.

### What you already know {#already-know book=s-what-you-already-know}

- $\mathbb{E}[(Y_0 - \hat f(x_0))^2] = \sigma^2 + \operatorname{Bias}^2 + \operatorname{Var}$
- k-fold and leave-one-out CV estimate test error; leave-one-out has a hat-matrix shortcut
- Ridge: RSS plus an $\ell_2$ penalty, closed form; lasso: $\ell_1$, exact zeros
- The MLE is asymptotically normal around the true parameter under regularity
- Fisher information $I(\theta)$ sets the curvature of $\ell$ at its maximum

Note:
Five facts from earlier chapters and tiers. The asymptotic normality of the maximum likelihood estimator and the Fisher information carry both the AIC and the BIC derivations. Keep the bias-variance decomposition in mind for the consistency-efficiency trade-off, which is a statement about worst-case risk.

### The road ahead {#roadmap}

```mermaid
flowchart LR
  A["AIC and BIC: targets"] --> B["Consistency against efficiency"]
  B --> C["Cross-validation as an estimator"]
  C --> D["Ridge and lasso theory"]
  D --> E["Summary"]
```

Note:
First, what AIC and BIC estimate, with the expansions behind each. Second, Yang's theorem that consistency and minimax-rate efficiency cannot coexist, proved in its smallest case. Third, cross-validation as an estimator with its own failure modes. Fourth, ridge as a Bayes estimator, the Hoerl-Kennard theorem, the lasso oracle inequality, and the risk of interpolation. We close with a guide to which rule fits which goal.

# What AIC and BIC estimate

Note:
This section derives each criterion from its target, then shows where each derivation needs a condition that can fail.

## AIC

### Akaike's target {#aic-target video=aic-risk book=s-aic-as-an-estimate-of-predictive-risk}

$k$ free parameters, maximised log-likelihood $\hat\ell = \log f(y \mid \hat\theta)$, fresh $Y_0$ independent of the fitting data:

$$\text{risk} = -2\,\mathbb{E}_{Y_0}\!\left[\log f(Y_0 \mid \hat\theta)\right]$$

- Up to a model-free constant, this is the KL divergence from the truth to $f(\cdot \mid \hat\theta)$
- $\hat\ell$ is evaluated at a $\hat\theta$ chosen on the same data, so it flatters

Note:
Akaike asks how well the fitted density predicts a fresh observation, scored by log-likelihood. The entropy of the true density does not depend on the model, so ranking by this risk is ranking by Kullback-Leibler divergence. The in-sample log-likelihood is the obvious estimate, and it is optimistic for the same reason training error is: the parameter was chosen to fit exactly these data.

### The optimism is about k {#aic-optimism video=optimism book=s-aic-as-an-estimate-of-predictive-risk}

- Taylor-expand around $\theta_0$; use asymptotic normality of $\hat\theta$
- $\hat\ell$ overstates the fresh log-likelihood by about $k$: one unit per parameter

$$\text{AIC} = -2\hat\ell + 2k$$

> [!QUESTION] Is AIC's penalty an arbitrary choice?
> No. It is the bias correction for the in-sample likelihood. Stone (1977): minimising AIC is asymptotically equivalent to minimising leave-one-out CV.

Note:
The expansion shows that each free parameter buys about one unit of log-likelihood on the fitting data that does not carry over to fresh data. On the minus-two scale that is 2 per parameter, which is AIC's penalty. Simulation shows the same thing: the gap between in-sample and fresh minus-two log-likelihood grows in a straight line with k. Stone's result ties the penalty route and the resampling route to the same target.

### The penalty is a trace {#aic-trace book=d-aic-s-penalty-is-a-trace-and-it-equals-k-only-when-the-model-is-right}

With $J = -\mathbb{E}_g[\nabla^2 \log f]$ and $K = \mathbb{E}_g[\nabla\log f\,\nabla\log f^\top]$ at $\theta^\ast$, the KL-closest parameter:

$$\mathbb{E}[\hat\ell - T] \to \operatorname{tr}(J^{-1}K)$$

- Correct model: $K = J$, trace $k$, AIC
- Misspecified: use $2\operatorname{tr}(\hat J^{-1}\hat K)$, **Takeuchi's criterion**
- Fit $N(\mu, 1)$ to data with variance $\sigma^2$: trace $= \sigma^2$ exactly, for every $n$

> [!QUESTION] When does this bite?
> Overdispersion. With $\sigma^2 = 3$ the right penalty is three times AIC's, and AIC admits spurious parameters.

Note:
Split the optimism into three pieces around the KL-closest parameter. One has mean zero; the other two each converge to half a quadratic form in the sandwich-normal limit, with mean half the trace of J inverse K. The convergence of means needs uniform integrability. When the model is right, the information identity makes K equal J and the trace is k. When it is wrong, the trace can be anything, and the normal-mean example shows it exactly.

### Small samples: AICc {#aicc book=d-aic-s-penalty-is-a-trace-and-it-equals-k-only-when-the-model-is-right}

```mermaid
xychart-beta
  title "Exact optimism penalty, normal linear model, k = 4"
  x-axis "n" [10, 20, 30, 50, 100, 200]
  y-axis "Penalty" 0 --> 18
  line [16, 10.67, 9.6, 8.89, 8.42, 8.21]
  line [8, 8, 8, 8, 8, 8]
```

Exact bias $2kn/(n - k - 1)$, the **AICc** penalty, against AIC's flat $2k = 8$.

Note:
For the normal linear model containing the truth, the bias has a closed form, because n sigma-hat squared over sigma squared is chi-square and independent of beta hat. The exact penalty is 2kn over n minus k minus 1. At n of 20 with k of 4 it is 10.67 against AIC's 8, and a simulation of 100,000 datasets agrees. The curve falls to 2k as n grows. With small samples, AIC under-penalises.

## BIC

### BIC targets a marginal likelihood {#bic-target video=laplace book=s-bic-as-a-laplace-approximation-to-the-marginal-likelihood}

$$p(y \mid M) = \int f(y \mid \theta)\,\pi(\theta)\,d\theta$$

- Laplace: expand $\log f$ to second order at $\hat\theta$; Hessian about $-nI(\theta_0)$
- Integrate the Gaussian bump; keep terms that grow with $n$

$$-2\log p(y \mid M) \approx -2\hat\ell + k\log n$$

Note:
BIC asks a Bayesian question: how probable are the data under the model, with the parameter averaged over its prior? The integrand concentrates in a bump of width about one over root n around the maximum. Integrating the Gaussian approximation gives a volume factor of n to the minus k over 2, and that is where k log n comes from. It is a volume term, not an optimism correction. It exceeds AIC's 2k once n is above e squared, about 7.4.

### What the expansion drops {#bic-terms book=d-bic-s-expansion-term-by-term-and-a-model-where-it-breaks}

$$\log p(y \mid M) = \ell_n(\hat\theta) + \log\pi(\hat\theta) + \tfrac{k}{2}\log(2\pi) - \tfrac{k}{2}\log n - \tfrac12\log\det\hat J_n + o_p(1)$$

- BIC keeps $\ell_n(\hat\theta)$ and $-\tfrac{k}{2}\log n$; the rest is $O_p(1)$
- Enough for consistency: leading terms separate at rate $n$ or $\log n$

> [!QUESTION] Can I read a BIC difference as a posterior probability?
> Not exactly. It recovers a log Bayes factor only up to an $O_p(1)$ error that depends on the prior.

Note:
Here is every term. The prior at the maximum, the two pi, and the curvature determinant are all bounded in probability, so BIC drops them. That is harmless for consistency, because competing models separate at rate n or log n. It is not harmless if you want calibrated posterior model probabilities. With a normal mean and a N of 0, 1 prior, the error vanishes as the sample mean goes to zero, which is why BIC is called the unit-information Bayes factor.

### Where Laplace breaks: singular models {#bic-singular book=d-bic-s-expansion-term-by-term-and-a-model-where-it-breaks}

- The expansion needs $J$ positive definite at the truth
- $Y_i \sim N(ab, 1)$, true $ab = 0$: the truth is both axes, and $J$ is singular
- The exact penalty is $\log n - 2\log\log n + O(1)$, not BIC's $2\log n$
- Mixtures, factor analysis, and neural networks are singular: BIC over-penalises them

> [!TIP]
> Watanabe's theory replaces $k/2$ by the real log canonical threshold, here $\tfrac12$.

Note:
When several parameter values give the same distribution, the set of true parameters is a curve, and the Hessian is singular on it. The smallest example has the product of two parameters as the mean. Integrating directly gives a penalty of log n minus two log log n, roughly half of what BIC charges for two parameters. The widely used model classes with hidden structure are all singular in this sense.

# Consistency against efficiency

Note:
This section shows that AIC and BIC must disagree as n grows, states Yang's theorem that no rule can have both properties, and proves it in the smallest case.

### AIC keeps a fixed error rate; BIC does not {#consistency video=consistency book=s-bic-as-a-laplace-approximation-to-the-marginal-likelihood}

A rival adds one truly zero parameter to the true model.

- Twice the log-likelihood gain is about $\chi^2_1$
- AIC picks the rival when it exceeds 2: probability about $0.157$, for every $n$
- BIC needs it to exceed $\log n$: probability $\to 0$
- BIC is **consistent**; AIC is not

> [!QUESTION] Is AIC's overfitting a defect?
> Not for its goal. A little extra complexity can keep buying a real, vanishing cut in predictive risk.

Note:
Under the smaller true model, twice the gain from one useless parameter is approximately chi-square with one degree of freedom. AIC accepts it whenever that exceeds 2, about 16 percent of the time forever. BIC's threshold grows like log n, so the probability of keeping the useless parameter goes to zero. That is consistency. Whether AIC's behaviour is a flaw depends on what you are trying to do, which is the point of the next slide.

### Yang's theorem {#yang video=trade-off book=s-the-consistency-efficiency-trade-off}

**Yang (2005).** No model-selection procedure, penalised or data-driven, is both consistent and asymptotically minimax-rate optimal for estimation risk. Bayesian model averaging cannot be minimax-rate optimal either.

- Consistency: penalty grows fast enough to rule out every wrong model
- Efficiency: penalty stays small enough to keep a useful larger model

> [!QUESTION] Could a cleverer penalty have both?
> No. The goals need different rates in $n$, not a better constant.

Note:
State the theorem carefully, because people misquote it. It is not about AIC and BIC specifically; it covers every selection rule, including adaptive ones. The two goals pull the penalty in opposite directions as n grows. The next two slides prove the mechanism in the simplest model there is, a normal mean that is either zero or free.

### The smallest case {#smallest-case book=d-the-consistency-efficiency-conflict-in-the-smallest-case}

$X_i \sim N(\mu, 1)$; choose $M_1$ ($\mu$ free) over $M_0$ ($\mu = 0$) when $n\bar X^2 > c_n$. AIC: $c_n = 2$; BIC: $c_n = \log n$. Consistency needs $c_n \to \infty$ and $c_n/n \to 0$. With $\mu = h/\sqrt n$:

$$R_n(h) = \mathbb{E}\left[Z^2\,\mathbf{1}\{\lvert Z + h\rvert > \sqrt{c_n}\}\right] + h^2\,P(\lvert Z + h\rvert \le \sqrt{c_n})$$

$$\sup_\mu n\,\mathbb{E}(\tilde\mu - \mu)^2 \ge \tfrac{c_n}{2}(1 - o(1)) \to \infty$$

Note:
The post-selection estimator is the sample mean if M1 is chosen and zero otherwise. Under mu zero, wrongly picking M1 has probability P of chi-square-one above c n, so consistency needs c n to grow. Under mu nonzero, wrongly picking M0 vanishes if c n over n goes to zero. Now put h at root c n. The second term is at least c n times a probability that tends to one half. So the worst-case scaled risk grows without bound, while the sample mean alone has scaled risk 1.

### Worst-case risk, pictured {#yang-picture book=d-the-consistency-efficiency-conflict-in-the-smallest-case}

```mermaid
xychart-beta
  title "Scaled risk n·E(μ̃ − μ)² against h = √n·μ"
  x-axis "h" [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6]
  y-axis "Scaled risk" 0 --> 6
  line [0.57, 0.77, 1.2, 1.56, 1.64, 1.49, 1.27, 1.11, 1.04, 1.01, 1.0, 1.0, 1.0]
  line [0.03, 0.3, 1.1, 2.36, 3.79, 4.88, 5.13, 4.44, 3.27, 2.18, 1.48, 1.15, 1.04]
```

Lower peak AIC, about 1.65. Higher peak BIC at $n = 10^4$, about 5.2. $\bar X$ alone: 1 everywhere.

> [!QUESTION] Have we seen this before?
> Yes: the Hodges estimator, in model-selection dress.

Note:
Both rules beat the sample mean near zero, because they round small estimates to zero. Both pay for it at moderate h, the values they keep wrongly rounding down. AIC's worst case is bounded at about 1.65 near h of 1.9. BIC's peak is about 2.8 at n of 100 and 5.2 at ten thousand, and it keeps growing. Bounded worst-case risk needs c n bounded; consistency needs it unbounded. That is Yang's conflict.

# Cross-validation as an estimator

Note:
Cross-validation estimates the risk of a procedure, not of a fixed model. This section names the two ways that estimate strains, and one classical result that surprises people.

### Selection bias and instability {#cv-strains video=cv-bias book=s-cross-validation-as-an-estimator-and-where-it-strains}

- For a fixed, stable procedure, k-fold CV is consistent for expected prediction risk
- **Reusing folds** to tune and to report: the report is optimistic
- Fix: **nested CV**, outer loop for evaluation, all selection inside, at $k$ times the cost
- **Comparisons are less stable** than single estimates: a difference of two noisy quantities
- Lei's stability theory: when a reported gap is smaller than the procedure's variability

Note:
Stability is the key word: how much the fitted model changes when the training set is perturbed. Searching over lambda on the same folds you report from is training error one level up. Nested cross-validation removes it. The subtler point is the last one. Each model's error estimate can be stable while the ranking of two close competitors flips from one perturbation to the next. A small cross-validated gap may be noise.

### Leave-one-out is not consistent {#shao video=shao book=s-where-the-conditions-bite}

**Shao (1993).** For a fixed set of nested linear models, leave-one-out selects an overly large model with probability bounded away from zero as $n \to \infty$.

- Training sets of size $n - 1$ are nearly identical to the full sample
- So it behaves like an in-sample criterion
- Consistent selection by CV needs the held-out **fraction** to grow with $n$

> [!QUESTION] Then is leave-one-out a bad choice?
> For identifying a model, yes. For predictive risk, it shares AIC's target.

Note:
This result surprises practitioners who treat leave-one-out as the gold standard. Each training set differs from the full data by one point, so the procedure is barely out of sample. It inherits AIC's behaviour, including a fixed chance of keeping a useless parameter. To select consistently, the validation fraction has to grow as n grows, the cross-validation analogue of BIC's growing penalty.

# Ridge and lasso theory

Note:
This section gives ridge two exact justifications, a Bayesian one and a risk theorem, then proves the lasso's oracle inequality and asks what happens past the interpolation threshold.

## Ridge

### Ridge is a Bayes estimator {#ridge-bayes video=ridge-bayes book=s-ridge-as-a-bayes-estimator}

$y \mid X, \beta \sim N(X\beta, \sigma^2 I)$ and $\beta \sim N(0, \tau^2 I)$. The log posterior, up to a constant:

$$-\frac{1}{2\sigma^2}\lVert y - X\beta\rVert^2 - \frac{1}{2\tau^2}\lVert\beta\rVert^2$$

- Maximising it is ridge with $\lambda = \sigma^2/\tau^2$
- Conjugacy: the posterior is Gaussian, so mean equals mode equals $\hat\beta_{\text{ridge}}$

> [!QUESTION] What does λ mean, then?
> Noise variance over prior variance. A tighter prior belief that coefficients are small means a larger λ.

Note:
Multiply by minus two sigma squared and the log posterior becomes the ridge objective with lambda equal to sigma squared over tau squared. Because the normal prior is conjugate to the normal likelihood, the posterior is normal, so the mode is also the mean. This gives the penalty two justifications at once: reduced variance from the frequentist side, coherent updating from the Bayesian side.

### Some ridge penalty always beats least squares {#hoerl-kennard book=d-some-ridge-penalty-always-beats-least-squares}

**Theorem (Hoerl and Kennard, 1970).** Full column rank, $\operatorname{Var}(\varepsilon) = \sigma^2 I$: some $\lambda > 0$ has $\mathbb{E}\lVert\hat\beta_\lambda - \beta\rVert^2 < \mathbb{E}\lVert\hat\beta_0 - \beta\rVert^2$, for every $\beta$.

With $X = UDV^\top$, $\alpha = V^\top\beta$, the risk is $\sum_j f_j(\lambda)$:

$$f_j(\lambda) = \frac{\lambda^2\alpha_j^2 + \sigma^2 d_j^2}{(d_j^2 + \lambda)^2}$$

Note:
The theorem says shrinkage always helps for some amount of shrinkage, whatever the truth. The proof works one singular direction at a time. Each term of the risk is a ratio in lambda; at lambda zero it equals sigma squared over d j squared, the least-squares risk in that direction. The next slide shows every term falls below that value on a common range of lambda.

### The proof, and its limit {#hoerl-kennard-proof book=d-some-ridge-penalty-always-beats-least-squares}

$f_j(\lambda) < \sigma^2/d_j^2 \iff \lambda(d_j^2\alpha_j^2 - \sigma^2) < 2\sigma^2 d_j^2$

- Holds for all $\lambda > 0$ if $d_j^2\alpha_j^2 \le \sigma^2$
- Otherwise for $\lambda$ up to a bound exceeding $2\sigma^2/\alpha_j^2$
- So every term improves for $0 < \lambda < 2\sigma^2/\max_j\alpha_j^2$ $\square$

> [!QUESTION] So does ridge dominate least squares?
> No. The good range depends on the unknown $\alpha$; a data-chosen $\lambda$ has no guarantee. James-Stein dominates for $p \ge 3$.

Note:
Clear denominators and the inequality becomes linear in lambda. If a direction's signal is weak relative to noise, any lambda helps there. Otherwise there is an upper limit, and it always exceeds two sigma squared over alpha j squared. Taking the smallest such limit across directions gives a common good range, twice the bound Hoerl and Kennard stated. The catch is in the box: you need alpha to know the range. Estimating tau squared from data is empirical Bayes.

## The lasso

### The restricted eigenvalue condition {#re-condition video=restricted-eigenvalue book=s-lasso-theory-the-restricted-eigenvalue-condition-and-the-oracle-inequality}

Least squares needs $X^\top X$ invertible, which fails when $p > n$. The lasso asks for less:

$$\frac{\lVert X\delta\rVert^2}{n\lVert\delta\rVert^2} \ge \kappa > 0$$

- Only for $\delta$ in a cone: $\ell_1$ mass off a support $S$, $\lvert S\rvert = s$, at most a constant times its mass on $S$
- Not for arbitrary $\delta$, so it can hold when $p \gg n$

Note:
The condition asks the design to look well conditioned only along approximately sparse directions. With more columns than rows, X has a null space, so the condition cannot hold for every direction. But the null space can avoid the cone of nearly sparse vectors, and that is all the lasso's analysis needs. Next, what the condition buys.

### The oracle inequality {#oracle video=oracle book=s-lasso-theory-the-restricted-eigenvalue-condition-and-the-oracle-inequality}

**Bickel, Ritov, and Tsybakov (2009).** Under the restricted eigenvalue condition, with $\lambda$ of order $\sigma\sqrt{\log p/n}$, with high probability:

$$\frac{1}{n}\lVert X(\hat\beta_{\text{lasso}} - \beta^\star)\rVert^2 = O\!\left(\frac{s\log p}{n}\right)$$

- An oracle knowing $S$ would run least squares on $s$ variables: rate $s/n$
- The lasso pays only $\log p$ for not knowing which variables matter

> [!QUESTION] Does it say which variables the lasso picks?
> No. It bounds prediction error, not the selected set.

Note:
This is the headline result for high-dimensional regression. The lasso's prediction error is within a log p factor of an oracle that was told the true support. Stress the question in the box: the inequality is about prediction, and it is silent on whether the selected variables are the true ones. That distinction matters when collinearity is strong, which we come to shortly.

### Proof, steps 1 and 2 {#oracle-proof-a book=d-the-lasso-oracle-inequality-line-by-line}

Objective $\frac{1}{2n}\lVert y - X\beta\rVert^2 + \lambda\lVert\beta\rVert_1$, columns with $\lVert X_j\rVert^2 = n$, $\Delta = \hat\beta - \beta^\star$.

**Basic inequality**, since $\hat\beta$ beats $\beta^\star$:

$$\frac{1}{2n}\lVert X\Delta\rVert^2 \le \frac1n\varepsilon^\top X\Delta + \lambda\left(\lVert\beta^\star\rVert_1 - \lVert\hat\beta\rVert_1\right)$$

**Noise**: Hölder plus a union bound over $p$ Gaussians. With $\lambda = 2\sigma\sqrt{2\log(2p/\delta)/n}$, the noise term is at most $\tfrac{\lambda}{2}\lVert\Delta\rVert_1$ with probability $\ge 1 - \delta$.

Note:
This scaling of the objective has lambda equal to the core tier's lambda over 2n. Step 1 compares the objective at the lasso solution with its value at the truth. Step 2 bounds the noise term: Hölder separates it into the largest coordinate of X transpose epsilon over n times the l1 norm of the error. Each coordinate is Gaussian with variance sigma squared over n, and a union bound over p of them gives the log p.

### Proof, steps 3 and 4 {#oracle-proof-b book=d-the-lasso-oracle-inequality-line-by-line}

**Cone**: $\beta^\star_{S^c} = 0$ and the triangle inequality give $\lVert\Delta_{S^c}\rVert_1 \le 3\lVert\Delta_S\rVert_1$.

**Restricted eigenvalue**: with $u = \lVert X\Delta\rVert/\sqrt n$, $u^2/2 \le \tfrac{3\lambda}{2}\sqrt{s/\kappa}\,u$. So with probability at least $1 - \delta$:

$$\frac1n\lVert X(\hat\beta - \beta^\star)\rVert^2 \le \frac{72\,\sigma^2}{\kappa}\cdot\frac{s\log(2p/\delta)}{n}, \qquad \lVert\hat\beta - \beta^\star\rVert_1 \le \frac{12\lambda s}{\kappa}$$

> [!TIP]
> Without the condition, steps 1 and 2 alone give the slow rate $\sigma\lVert\beta^\star\rVert_1\sqrt{\log p/n}$, for any design.

Note:
Step 3 is where sparsity enters: the error must lie in the cone, because the left side of the combined inequality is non-negative. Step 4 applies the restricted eigenvalue bound on that cone and solves a quadratic inequality in u. Every constant is visible: 72 sigma squared over kappa. The tip matters in practice: some guarantee survives on any design, only at a slower rate.

### A design that breaks the condition {#duplicate-column book=d-the-lasso-oracle-inequality-line-by-line}

Duplicate a column: $X_2 = X_1$, $S = \{1\}$, $\beta^\star = (b, 0, \dots, 0)$.

- $\delta = (1, -1, 0, \dots)$ is in the cone and $X\delta = 0$, so $\kappa = 0$
- Every split $(tb, (1-t)b, 0, \dots)$ with $t \in [0, 1]$ ties
- The $\ell_1$ error stays of order $\lvert b\rvert$ for any $n$
- Yet the fitted values match the lasso without the duplicate

> [!QUESTION] So the condition is necessary for the fast rate?
> No. This design breaks it and keeps the fast rate.

Note:
This is the cleanest picture of strong collinearity. The lasso cannot tell two identical columns apart, so which one it picks is arbitrary and the coefficient error never shrinks. Prediction is another matter, because any same-sign split gives the same fitted values and the same penalty. The condition is sufficient, not necessary; Dalalyan, Hebiri, and Lederer show designs with moderate correlations where no lambda gives the fast rate. The general lesson: the theory controls prediction error, not which member of a collinear group gets selected.

### Inference after selection {#post-selection video=post-selection book=s-where-the-conditions-bite}

- Testing a lasso-selected coefficient with ordinary theory is **invalid**
- Selection changes the conditional distribution of the statistic
- **Exact post-selection inference** (Lee, Sun, Sun, and Taylor, 2016): condition on the selection event, a polyhedron, giving a truncated Gaussian null
- **Debiased lasso** (van de Geer and colleagues; Zhang and Zhang, 2014): add a correction, asymptotically normal, valid intervals

Note:
Shrinkage biases selected coefficients towards zero, and a coefficient set to zero has no standard error. Worse, the event that the lasso kept a variable is informative about the data, in the same way a post-hoc significant subgroup looks more significant than it is. Two repairs exist. One conditions on the selection event exactly. The other removes the shrinkage bias with an approximate inverse of the Gram matrix, at the cost of extra structure on the design.

### Past the interpolation threshold {#double-descent book=d-the-exact-risk-of-the-minimum-norm-interpolator}

```mermaid
xychart-beta
  title "Excess risk of the min-norm fit, n = 50, ‖β‖ = σ = 1"
  x-axis "p" [10, 20, 30, 40, 45, 55, 60, 80, 100, 150, 200]
  y-axis "Excess risk" 0 --> 13
  line [0.256, 0.69, 1.579, 4.444, 11.25, 12.591, 5.722, 2.099, 1.52, 1.172, 1.086]
```

Below $n$: $\sigma^2 p/(n - p - 1)$. Above $n$: $\lVert\beta\rVert^2(1 - n/p) + \sigma^2 n/(p - n - 1)$.

Note:
Isotropic Gaussian rows, and the least-squares fit below n or the minimum-norm interpolator above it. Both branches come from the mean of an inverse Wishart matrix. The risk explodes as p approaches n, where the smallest singular value goes to zero, then falls again: double descent, exactly, at finite n. The horizontal axis is not evenly spaced. With isotropy and sigma at least the norm of beta, the second descent never beats predicting zero; the research tier takes up spectra where it does.

# Summary

Note:
We close with the theorems to keep, a guide to which rule serves which goal, and the bridge to the next chapter.

### Key results {#key-results video=where-next book=s-stepping-up}

| Result | Statement |
|---|---|
| AIC | Estimates KL predictive risk; penalty $\operatorname{tr}(J^{-1}K)$, equal to $k$ if the model is right |
| BIC | Laplace approximation to $-2\log p(y \mid M)$; consistent |
| Yang (2005) | No rule is both consistent and minimax-rate optimal |
| Shao (1993) | Leave-one-out is not consistent for nested linear models |
| Ridge | Posterior mean with $\lambda = \sigma^2/\tau^2$; some $\lambda$ beats least squares |
| Lasso | $O(s\log p/n)$ prediction error under restricted eigenvalues |

Note:
Six results, each with its conditions. AIC and BIC estimate different targets, so their disagreement is expected. Yang says the disagreement cannot be engineered away. Shao says leave-one-out sides with AIC. Ridge has an exact Bayesian reading and a risk theorem. The lasso is near-oracle for prediction when the design behaves on sparse directions, and silent about which variables it picks.

### Which rule for which goal {#which-rule}

```mermaid
flowchart TD
  G{"What is the goal?"} --> P["Predict well"]
  G --> I["Identify the true model"]
  G --> H["Many predictors, p > n"]
  P --> P1["AIC, AICc for small n, or k-fold CV"]
  I --> I1["BIC, if the truth is a candidate"]
  H --> H1["Lasso, check design and collinearity"]
  P1 --> R["Report error with nested CV"]
  I1 --> R
  H1 --> R
```

Note:
Decide the goal first. For prediction, AIC and cross-validation target the same risk, and AICc corrects AIC in small samples. For identification, BIC is consistent only if the truth is among the candidates; otherwise it converges to the KL-closest candidate. For high dimensions, the lasso's guarantees need a well-behaved design. Whatever you choose, report error from data the whole selection never touched.

### What's next {#whats-next book=s-stepping-up}

- The research tier: what happens when a model interpolates the training data exactly, and when that is benign
- Post-selection inference in assumption-light forms
- Explicit and implicit regularisation in large models
- Next chapter, **Causal questions**: a model that predicts well still says nothing about what happens if you change something

Note:
This tier treated the model class as fixed and finite-dimensional, with sparsity as an assumption. The research tier asks why heavily overparameterised predictors can interpolate and still generalise. Then the course turns to causal questions. Every theorem today is about prediction under the training distribution. None of them tells you what happens if you intervene, which is the subject of the next chapter.
