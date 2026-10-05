---
tier: postgrad
minutes: 25
sources:
  - "Marden ch. 16"
  - "Casella & Berger §7.3.3"
questions:
  - q: "Sketch why AIC is an estimate of expected Kullback-Leibler divergence, and say what quantity BIC approximates instead."
    a: "AIC targets $\\mathbb{E}_{Y_0}\\!\\left[-2\\log f(Y_0 \\mid \\hat\\theta)\\right]$, the expected log-likelihood of a fresh observation under the fitted model, which is equivalent up to a model-independent constant to minimising Kullback-Leibler divergence from the truth. A Taylor expansion of the log-likelihood around the true parameter shows that the in-sample log-likelihood $\\hat\\ell$ overestimates this expectation by approximately $k$, the number of parameters, so $-2\\hat\\ell + 2k$ corrects the bias. BIC instead approximates $-2\\log p(y \\mid M)$, the log marginal likelihood of the model with the parameter integrated out, using a Laplace approximation around the maximum likelihood estimate, which produces the $k\\ln n$ penalty as the leading term. The two criteria are approximating different quantities, a predictive risk against a Bayesian model probability, and their disagreement follows from that."
  - q: "State Yang's result on the incompatibility of consistency and minimax-rate optimality in model selection, and explain in one sentence why the result is not a solvable inconsistency."
    a: "Yang (2005) shows that no model-selection procedure, whatever its penalty and whether or not it adapts to the data, can be simultaneously consistent, meaning it selects the true model with probability tending to one whenever the true model is among the candidates, and asymptotically minimax-rate optimal for estimation risk, meaning its worst-case risk matches the best achievable rate; the same paper shows Bayesian model averaging cannot be minimax-rate optimal either. It is not solvable because the two goals make opposite demands on how the penalty must scale with $n$: consistency needs a penalty that grows fast enough to rule out overfit models almost surely, and minimax optimality needs a penalty that stays small enough not to rule out a slightly more complex model that is buying a real, if small, reduction in approximation error."
  - q: "Explain why ridge regression is the posterior mean under a Gaussian prior on the coefficients, and give the relationship between the ridge penalty $\\lambda$ and the prior variance $\\tau^2$."
    a: "Suppose $y \\mid X, \\beta \\sim N(X\\beta, \\sigma^2 I)$ and $\\beta \\sim N(0, \\tau^2 I)$ independently. The log posterior is, up to an additive constant, $-\\frac{1}{2\\sigma^2}\\lVert y - X\\beta \\rVert^2 - \\frac{1}{2\\tau^2}\\lVert\\beta\\rVert^2$, and maximising it is equivalent to minimising $\\lVert y - X\\beta\\rVert^2 + \\frac{\\sigma^2}{\\tau^2}\\lVert\\beta\\rVert^2$, which is exactly the ridge objective with $\\lambda = \\sigma^2/\\tau^2$. The posterior is Gaussian because the model is a conjugate normal-normal pair, so the posterior mean equals the posterior mode, and it equals $\\hat\\beta_{\\text{ridge}}$ at that $\\lambda$."
  - q: "State the restricted eigenvalue condition informally and say what the lasso's oracle inequality delivers under it."
    a: "The restricted eigenvalue condition requires the design matrix to behave like a well-conditioned matrix only on the cone of vectors that are approximately sparse, meaning vectors whose mass outside a small support $S$ is not much larger than their mass on $S$; it does not require good conditioning on arbitrary directions, which would fail whenever $p > n$. Under this condition, the lasso's prediction error satisfies an oracle inequality: $\\frac{1}{n}\\lVert X(\\hat\\beta - \\beta^\\star)\\rVert^2 = O\\!\\left(\\frac{s\\log p}{n}\\right)$ with high probability, where $s$ is the number of nonzero coefficients in $\\beta^\\star$. Up to the $\\log p$ factor, this matches the risk an oracle who already knew the support would achieve by running ordinary least squares on just those $s$ variables."
---

The undergraduate tier treated AIC, BIC, ridge, and the lasso as four
separate recipes, each justified by a formula and an intuition about
shrinkage or penalty. That treatment does not say what AIC and BIC are
actually estimating, why no penalty can serve both goals at once, or under
what condition on the design matrix the lasso recovers the truth rather than
an arbitrary sparse approximation to it. This tier states the theory behind
each recipe as a theorem, with the conditions the theorem needs.

## What you already know

- $\mathbb{E}\left[(Y_0 - \hat f(x_0))^2\right] = \sigma^2 +
  \operatorname{Bias}(\hat f(x_0))^2 + \operatorname{Var}(\hat f(x_0))$.
- $k$-fold and leave-one-out cross-validation estimate test error by
  repeated held-out evaluation, with a closed form for leave-one-out in a
  linear model via the hat matrix.
- Ridge regression minimises RSS plus an $\ell_2$ penalty and has a closed
  form; the lasso uses an $\ell_1$ penalty and sets coefficients to exactly
  zero.
- The maximum likelihood estimator is asymptotically normal around the true
  parameter under standard regularity conditions.
- Fisher information $I(\theta)$ governs the curvature of the log-likelihood
  at its maximum.

## AIC as an estimate of predictive risk

Fix a model with $k$ free parameters and maximised log-likelihood $\hat\ell =
\log f(y \mid \hat\theta)$. Akaike's target is the expected log-likelihood of
a fresh observation $Y_0$, independent of the fitting data, under the fitted
model:

$$\text{risk} = -2\,\mathbb{E}_{Y_0}\!\left[\log f(Y_0 \mid \hat\theta)\right]$$

which is, up to a constant that does not depend on the model, the
Kullback-Leibler divergence from the true density to $f(\cdot \mid
\hat\theta)$. A Taylor expansion of the log-likelihood around the true
parameter $\theta_0$, combined with the asymptotic normality of $\hat\theta$,
shows that $\mathbb{E}[\hat\ell]$ overstates the expected fresh
log-likelihood by about $k$, so $-2\hat\ell$ understates the risk by about
$2k$: the in-sample likelihood is evaluated at a $\hat\theta$ chosen to fit
the same data, which flatters it by one degree of optimism per free
parameter, in exactly the sense that made training error optimistic in the
tier below. Correcting for that bias gives

$$\text{AIC} = -2\hat\ell + 2k$$

as an approximately unbiased estimate of risk. Stone (1977) showed that
minimising AIC is asymptotically equivalent to minimising leave-one-out
cross-validation error, so the penalty-based and resampling-based approaches
to the same predictive target converge on the same answer.

## BIC as a Laplace approximation to the marginal likelihood

BIC targets a different quantity: the log marginal likelihood of the model
$M$, with the parameter integrated out against a prior $\pi(\theta)$,

$$p(y \mid M) = \int f(y \mid \theta)\,\pi(\theta)\,d\theta$$

A Laplace approximation expands $\log f(y \mid \theta)$ to second order
around $\hat\theta$, using that the Hessian of the log-likelihood at its
maximum is $-nI(\theta_0)$ up to the usual regularity conditions, and
integrates the resulting Gaussian approximation in closed form. Retaining
only the terms that grow with $n$ gives

$$-2\log p(y \mid M) \approx -2\hat\ell + k\log n$$

which is BIC. The penalty $k\log n$ comes from the volume the Laplace
approximation assigns to the parameter space, not from a correction for
optimism, and it exceeds AIC's penalty $2k$ once $n > e^2 \approx 7.4$.

Because AIC and BIC estimate different things, a predictive risk and a
Bayesian model probability, their disagreement as $n$ grows is not a bug in
either. AIC retains a positive asymptotic probability of selecting an
overly complex model, because a small amount of extra complexity keeps
buying a genuine, if vanishing, reduction in predictive risk. BIC is
**consistent**: if the true model is among the candidates, BIC selects it
with probability tending to one, because its heavier penalty eventually
overwhelms any residual improvement in fit from an unnecessary parameter.

## The consistency-efficiency trade-off

No single selection rule delivers both consistency and predictive
optimality. Yang (2005) shows that no model-selection procedure, penalised
or data-driven, can be simultaneously consistent for model identification
and asymptotically minimax-rate optimal for estimation risk, and that
Bayesian model averaging cannot be minimax-rate optimal either. A consistency-seeking penalty like
BIC's must grow fast enough in $n$ to drive the selection probability of
every wrong model to zero, which forces it to occasionally reject a
genuinely useful larger model at finite $n$; a risk-seeking penalty like
AIC's must stay small enough to keep selecting a larger model whenever it
reduces risk, which forces it to select overly complex models with
positive probability even in the limit. The two goals are not reconciled by
finding a better constant. They require different rates.

## Cross-validation as an estimator, and where it strains

Cross-validation estimates the risk of a fitting procedure rather than of a
fixed model, and its reliability rests on the stability of that procedure:
how much the fitted model changes under a small perturbation of the training
set. For a fixed, stable procedure, $k$-fold cross-validation is a
consistent estimator of expected prediction risk. Two specific failure
modes are worth naming.

**Selection bias from reusing folds.** If the same $k$ folds are used both
to choose a tuning parameter, such as $\lambda$ in ridge or the lasso, and to
report the resulting error, the reported number is optimistic in exactly the
way training error is optimistic, because the selection step has already
searched over $\lambda$ for the value that performs best on those folds.
Nested cross-validation, with an outer loop reserved purely for evaluation
and the entire selection procedure repeated inside each outer training fold,
removes this bias at the cost of $k$ times the computation.

**Instability in model comparison.** Even when each model's individual risk
estimate is stable, the *comparison* between two close competitors, or a
selection among many candidates, can be far less stable, because the
comparison is a difference of two noisy quantities and small perturbations
to the training set can flip which model looks better. Lei's stability-based
theory of cross-validation formalises when a cross-validated risk estimate
is trustworthy on its own terms and when a reported gap between two models
is smaller than the procedure's own variability can resolve.

## Ridge as a Bayes estimator

Suppose $y \mid X, \beta \sim N(X\beta, \sigma^2 I)$ and independently
$\beta \sim N(0, \tau^2 I)$. The posterior is Gaussian by conjugacy, and its
mean, which equals its mode, maximises

$$-\frac{1}{2\sigma^2}\lVert y - X\beta\rVert^2 - \frac{1}{2\tau^2}\lVert\beta\rVert^2$$

Maximising this is equivalent to minimising
$\lVert y - X\beta\rVert^2 + (\sigma^2/\tau^2)\lVert\beta\rVert^2$, the ridge
objective with $\lambda = \sigma^2/\tau^2$. Ridge regression is not merely
analogous to a Bayesian shrinkage estimator; at this $\lambda$, it is exactly
the posterior mean under a specific, named prior, which gives the penalty a
frequentist justification, reduced variance, and a Bayesian one, coherent
belief updating, at once.

## Lasso theory: the restricted eigenvalue condition and the oracle inequality

Ordinary least squares needs $X^\top X$ invertible, which fails whenever
$p > n$. The lasso's guarantees instead need the design to behave well only
on a restricted set of directions. The **restricted eigenvalue condition**
requires

$$\frac{\lVert X\delta\rVert^2}{n\lVert\delta\rVert^2} \ge \kappa > 0$$

for every $\delta$ in a cone of approximately sparse vectors, those whose
$\ell_1$ mass outside a support set $S$ of size $s$ is at most a constant
multiple of their mass on $S$. It does not require this bound for arbitrary
$\delta$, which is what makes it satisfiable even when $p \gg n$.

Under this condition, with $\lambda$ chosen at the order $\sigma\sqrt{\log
p / n}$, Bickel, Ritov, and Tsybakov (2009) show the lasso satisfies the
oracle inequality

$$\frac{1}{n}\lVert X(\hat\beta_{\text{lasso}} - \beta^\star)\rVert^2 = O\!\left(\frac{s\log p}{n}\right)$$

with high probability. An oracle who knew $S$ in advance and ran ordinary
least squares on those $s$ variables alone would achieve rate $s/n$; the
lasso pays only an extra $\log p$ factor for not knowing $S$, which is the
price of searching over which variables matter.

That same shrinkage breaks classical inference: a selected coefficient is
biased toward zero and a coefficient set to exactly zero has no standard
error. The debiased, or desparsified, lasso of van de Geer and colleagues
(2014) and Zhang and Zhang (2014) adds back a correction term built from an
approximate inverse of the Gram matrix, producing an estimator that is
asymptotically normal around the true coefficient and so supports valid
confidence intervals, at the cost of extra structure on the design.

## Where the conditions bite

**BIC's consistency needs the true model in the candidate set.** If every
candidate is misspecified, BIC still selects the candidate closest to the
truth in Kullback-Leibler divergence, but "selects the true model with
probability one" is no longer the right description of what is happening,
because there is no true model among the candidates to converge on.

**Leave-one-out cross-validation is not consistent for choosing between
nested linear models.** Shao (1993) shows that for a fixed number of
candidate models, leave-one-out selects an overly large model with
probability bounded away from zero even as $n \to \infty$, because the
training sets of size $n - 1$ are so similar to each other and to the full
sample that the procedure behaves more like an in-sample criterion than a
genuine out-of-sample test. Consistent model selection by cross-validation
needs the held-out fraction to grow, not shrink, with $n$.

**The restricted eigenvalue condition fails under strong collinearity.**
When two predictors are nearly identical, the design matrix has small
eigenvalues in the direction of their difference, and the lasso can select
either one, or an unstable combination, depending on noise the theory does
not control for. The oracle inequality is silent on which variable within a
collinear group gets selected; it only bounds the prediction error of
whichever selection the procedure makes.

**Testing a coefficient after selecting it, using ordinary theory, is
invalid.** The event "the lasso kept this variable" changes the conditional
distribution of the ordinary least squares statistic you would compute on
the selected variables, in the same way a post-hoc "significant" subgroup
looks more significant than it is. Exact post-selection inference (Lee,
Sun, Sun, and Taylor, 2016) repairs this by deriving the conditional
distribution of a test statistic given the lasso's selection event, which
for many designs is a polyhedron in observation space and yields a
truncated Gaussian null distribution.

## Stepping up

This tier treated the model $\{P_\theta : \theta \in \Theta\}$ under
comparison as fixed and finite-dimensional, with sparsity as a structural
assumption on $\beta^\star$ rather than as a phenomenon to be explained. The
research tier asks what happens when the model class is allowed to
interpolate the training data exactly, as heavily overparameterised
predictors do, and why that interpolation is sometimes benign rather than
catastrophic; it follows post-selection inference into its modern,
assumption-light forms, and it traces AIC, BIC, ridge, and the lasso into the
regularisation choices, explicit and implicit, that train the large models
built on this theory today.
