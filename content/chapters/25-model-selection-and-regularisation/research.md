---
tier: research
minutes: 20
sources:
  - "Bartlett, Long, Lugosi, and Tsigler (2020), Benign overfitting in linear regression"
  - "Soudry, Hoffer, Nacson, Gunasekar, and Srebro (2018), The implicit bias of gradient descent on separable data"
  - "Yang (2005), Can the strengths of AIC and BIC be shared?"
  - "Lee, Sun, Sun, and Taylor (2016), Exact post-selection inference, with application to the lasso"
questions:
  - q: "What does it mean for overfitting to be benign rather than catastrophic, and what property of the data makes it so in a linear model?"
    a: "Benign overfitting is when a model that fits every training point exactly, including its noise, still achieves prediction risk close to the best possible risk on new data. For minimum-norm linear interpolation, Bartlett, Long, Lugosi, and Tsigler (2020) show this happens when the covariance of the predictors has a large number of directions with very small variance, so the noise fitted in those directions contributes almost nothing to prediction error, while a comparatively small number of high-variance directions carry the real signal and are estimated well. The property is a condition on the effective rank of the spectrum, not on the raw number of parameters."
  - q: "In separable binary classification, what solution does gradient descent on logistic loss converge to, and why does that happen without an explicit regularisation term?"
    a: "Gradient descent converges in direction to the maximum-margin classifier, the same solution a hard-margin support vector machine would find. Logistic loss never reaches exactly zero for a finite weight vector, so gradient descent keeps pushing the weights to grow, and it grows them fastest in the direction that increases the margin, because that is the direction the loss's gradient favours once the data is correctly classified. No penalty term is added to the objective; the shape of the loss and the dynamics of gradient descent are doing the regularising, which is why the effect is called implicit."
  - q: "Why can no model-selection procedure be both consistent and rate-optimal for prediction, according to Yang (2005)?"
    a: "A penalty that grows fast enough in $n$ to drive the selection probability of every overly complex model to zero, which is what consistency requires, is by that same growth prevented from selecting a genuinely larger model when the extra complexity is buying a real, small reduction in predictive risk, which is what rate-optimality requires. The two goals impose opposite constraints on how the penalty must scale with $n$, so satisfying one asymptotically forecloses the other; the result is not a gap current methods happen to leave open, but a theorem about every consistent selection rule, cross-validation included."
  - q: "Why does testing a lasso-selected coefficient with an ordinary $t$-test give an invalid p-value, and what does exact post-selection inference change?"
    a: "An ordinary $t$-test assumes the coefficient being tested was chosen independently of the data used to test it. A coefficient the lasso selected was kept precisely because the data made it look important, so conditioning on the selection event changes the coefficient's true sampling distribution away from the unconditional one the $t$-test assumes, inflating the apparent significance. Lee, Sun, Sun, and Taylor (2016) derive the exact conditional distribution of a test statistic given the lasso's selection event, which for many designs is a polyhedron in observation space, and show it is a truncated Gaussian, which restores a valid p-value without discarding data to a separate test set."
---

The apparatus from the postgraduate tier, AIC and BIC as estimates of two
different targets, ridge as Bayesian shrinkage, the lasso's oracle
inequality, is settled theory: correct, taught the same way everywhere, and
not where the open problems live. What is unsettled is what happens once the
model is allowed to have more parameters than data points and still fit
every point exactly, a regime classical theory predicts should fail badly
and that, under specific conditions, does not fail at all. That regime is
where statistics and machine learning are doing the same research
under different names, as of 2026.

## What is settled

Expected prediction error decomposes into irreducible error, squared bias,
and variance, and a more flexible model trades bias for variance rather than
reducing both. AIC estimates expected predictive risk and BIC approximates a
Bayesian marginal likelihood, which is why they disagree as $n$ grows rather
than merely using different constants. Ridge regression is the posterior
mean under a Gaussian prior, and the lasso achieves an oracle prediction
rate under a restricted eigenvalue condition on the design. None of this
moves.

## Open questions

**How far does benign overfitting extend beyond linear and kernel models?**
Bartlett, Long, Lugosi, and Tsigler's
[characterisation](https://arxiv.org/abs/1906.11300) (2020) of when a
minimum-norm linear interpolator generalises well is exact for that model
class, stated in terms of the effective rank of the predictor covariance.
Hastie, Montanari, Rosset, and Tibshirani's
[exact risk curves](https://arxiv.org/abs/1903.08560) (2022) for ridgeless
least squares extend the picture across the full range of $p/n$, including
the double-descent peak at the interpolation threshold. Which of these exact
formulas survive once the predictors are no longer Gaussian, and what the
analogous condition looks like for a neural network's feature map rather
than a fixed design matrix, is open.

**What does an optimiser's geometry select among the many solutions that fit
the training data exactly?** Soudry, Hoffer, Nacson, Gunasekar, and Srebro
show that gradient descent on separable data
[converges in direction to the max-margin classifier](https://arxiv.org/abs/1710.10345)
(2018) with no explicit penalty at all, and Gunasekar, Lee, Soudry, and
Srebro generalise the phenomenon by
[characterising implicit bias in terms of optimisation geometry](https://arxiv.org/abs/1802.08246)
(2018): different optimisers implicitly minimise different norms among the
interpolating solutions. Extending this from separable linear classifiers
and simple matrix factorisations to deep, non-separable networks trained
with adaptive optimisers is unfinished, and it matters because it is the
only current explanation for why training finds a specific solution rather
than an arbitrary one.

**How does cross-validation sit inside the consistency-efficiency trade-off
at finite $n$?** Yang's
[impossibility result](https://doi.org/10.1093/biomet/92.4.937) (2005)
covers every consistent selection rule, cross-validation included, so the
conflict itself is settled: a cross-validation scheme whose held-out
fraction grows fast enough to be consistent, as Shao requires, pays the same
unbounded worst-case risk inflation as BIC. Lei's
[stability-based theory of cross-validation](https://arxiv.org/abs/2505.23592)
(2025) and a companion study of the
[relative instability of model comparison with cross-validation](https://arxiv.org/abs/2508.04409)
(2025) locate the same tension in a different mechanism, instability of the
comparison itself rather than a penalty rate. A finite-sample account of how
the split ratio moves a procedure along the trade-off, connecting the two
mechanisms, is not yet written down.

**How much of post-selection inference's machinery survives outside the
lasso's polyhedral selection events?** Lee, Sun, Sun, and Taylor's
[exact conditional approach](https://arxiv.org/abs/1311.6238) (2016) works
because the lasso's selection event is a polyhedron with a tractable
Gaussian conditional distribution on it. Neufeld, Perry, and Witten's
[review of inference conditional on selection](https://arxiv.org/abs/2604.09779)
(2026) organises the field around selection events that are not polyhedra,
such as the winner of a comparison or a regression-tree leaf, and compares
conditioning against sample-splitting and data-thinning alternatives. Which
approach dominates for a given selection event, and whether a general
recipe exists rather than a case-by-case derivation, is open.

## How to think about this

The research move that recurs across this area is to name the exact
condition an asymptotic story is hiding, and to ask whether it is a
condition on the model class or on the specific fitted solution.

Classical bias-variance intuition is a statement about model classes:
richer classes have more variance. Benign overfitting research replaced that
with a statement about *which* interpolating solution a given procedure
finds, because two models with the same number of parameters can behave
completely differently depending on the geometry of the predictor
covariance or the implicit bias of the optimiser that fit them. A good
question in this area names a specific estimator and a specific regime,
often the proportional regime where $p$ and $n$ grow together, and asks for
an exact risk formula rather than a rate, then checks whether that formula
is universal across a class of data-generating distributions.

Lower bounds and impossibility results carry particular weight, because the
field produces new heuristic methods faster than it can rule any out.
Yang's theorem is prized less for what it proves than for what it retires:
it closes off an entire research direction, searching for a single penalty
that beats both AIC and BIC at their own games, by showing the search
cannot succeed. A result of that shape, naming the trade-off precisely
enough that no amount of cleverness escapes it, is what separates a
publishable negative result from a discouraging observation.

Selective inference is a useful model for how a subfield matures. It began
with a single tractable case, the lasso's polyhedral selection event, solved
exactly. Progress since has been a steady widening of which selection
events admit an exact or approximate conditional distribution, and a
parallel line asking when the conditioning-based approach is even worth it
against the simpler alternative of splitting the data and giving up some
power for a much simpler guarantee. A good question here asks which side of
that trade a new selection procedure falls on before attempting a new
derivation.

## In modern machine learning

**Scaling laws are an empirical, purely predictive theory of model
selection.** Kaplan and colleagues'
[Scaling laws for neural language models](https://arxiv.org/abs/2001.08361)
(2020) fits smooth power laws relating test loss to model size, dataset
size, and compute, and uses the fitted curves to choose a model size for a
fixed compute budget without any penalty term resembling AIC or BIC. The
classical object, an information criterion that trades a likelihood
improvement against a complexity cost, became an empirically fitted curve
that trades loss against compute, with the same purpose: choosing capacity
before you have paid to train every candidate.

**Weight decay is ridge regression's penalty, applied during optimisation
rather than in closed form.** Loshchilov and Hutter's
[decoupled weight decay regularisation](https://arxiv.org/abs/1711.05101)
(2019) shows that the weight decay term commonly added to neural network
training is not equivalent to an $\ell_2$ penalty once combined with an
adaptive optimiser such as Adam, and proposes decoupling it so that it acts
as the $\ell_2$ shrinkage it was intended to be. The classical ridge penalty
and the deep learning weight decay term are the same idea, and the paper's
contribution is showing they had quietly stopped being the same
computation.

**Early stopping is regularisation with a path, not a single fitted
model.** Ali, Kolter, and Tibshirani's
[continuous-time view of early stopping](https://arxiv.org/abs/1810.10082)
(2019) shows that gradient descent on a least-squares objective traces out a
path through coefficient space that, at each point in time, closely tracks
the ridge regression solution path as $\lambda$ varies, so stopping
gradient descent early is approximately equivalent to choosing a ridge
penalty. Training time becomes a regularisation parameter, chosen the same
way $\lambda$ is chosen, by monitoring held-out error.

**Low-rank adaptation is a constrained parameterisation, the same move
ridge and the lasso make, applied to which parameters a model is even
allowed to fit.** Hu and colleagues'
[LoRA](https://arxiv.org/abs/2106.09685) (2021) restricts fine-tuning
updates to a low-rank subspace of a large pretrained model's weight
matrices, which is a hard constraint on the parameter space rather than a
penalty added to a loss. It sits in the same family as ridge and the lasso,
restricting the effective complexity of the fitted model to buy lower
variance and, in this setting, a fraction of the memory cost of updating
every parameter.

## Where to start reading

- Bartlett, Long, Lugosi, and Tsigler,
  [Benign overfitting in linear regression](https://arxiv.org/abs/1906.11300)
  (2020). The effective-rank condition that separates harmless
  interpolation from overfitting that hurts.
- Hastie, Montanari, Rosset, and Tibshirani,
  [Surprises in high-dimensional ridgeless least squares interpolation](https://arxiv.org/abs/1903.08560)
  (2022). Exact risk curves across the double-descent peak.
- Soudry, Hoffer, Nacson, Gunasekar, and Srebro,
  [The implicit bias of gradient descent on separable data](https://arxiv.org/abs/1710.10345)
  (2018). Why an unregularised optimiser finds the max-margin solution
  anyway.
- Yang, [Can the strengths of AIC and BIC be shared?](https://doi.org/10.1093/biomet/92.4.937)
  (2005). The impossibility theorem behind the AIC-BIC disagreement.
- Lee, Sun, Sun, and Taylor,
  [Exact post-selection inference, with application to the lasso](https://arxiv.org/abs/1311.6238)
  (2016). The conditional approach that made testing a selected coefficient
  valid.
- Neufeld, Perry, and Witten,
  [Inference conditional on selection: a review](https://arxiv.org/abs/2604.09779)
  (2026). A map of selective inference beyond the lasso's polyhedra.
- Kaplan and colleagues,
  [Scaling laws for neural language models](https://arxiv.org/abs/2001.08361)
  (2020). Model selection by fitted curve instead of by penalty.
- Hu and colleagues, [LoRA](https://arxiv.org/abs/2106.09685) (2021). A
  constrained parameterisation as regularisation, at the scale of a large
  pretrained model.
