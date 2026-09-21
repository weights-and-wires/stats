---
tier: research
minutes: 18
sources:
  - "Bartlett, Long, Lugosi, and Tsigler (2020), Benign overfitting in linear regression"
  - "Hastie, Montanari, Rosset, and Tibshirani (2022), Surprises in high-dimensional ridgeless least squares interpolation"
  - "Zhang and Zhang (2014), Confidence intervals for low-dimensional parameters in high-dimensional linear models"
  - "Alain and Bengio (2016), Understanding intermediate layers using linear classifier probes"
  - "Papyan, Han, and Donoho (2020), Prevalence of neural collapse during the terminal phase of deep learning training"
questions:
  - q: "What is benign overfitting, and what property of the design's covariance makes it possible?"
    a: "Benign overfitting is the phenomenon where an interpolating estimator, one that fits every training point exactly including its noise, still generalises well. Bartlett, Long, Lugosi, and Tsigler characterise it for minimum-norm linear regression through an effective-rank condition on the covariance of the predictors: noise is harmless when it can spread across a large number of directions carrying very little signal variance, while a small number of high-variance directions carry the signal cleanly. Overfitting is benign when the covariance spectrum has this shape, and catastrophic when it does not, which is a statement about the geometry of the predictors, not about the sample size alone."
  - q: "Why can't you attach an ordinary confidence interval to a single coefficient of a lasso fit in a high-dimensional linear model?"
    a: "The lasso sets some coefficients to exactly zero and shrinks the rest toward zero, so a coefficient the procedure kept is biased, and one it dropped has no variance to build an interval from at all. Zhang and Zhang's debiased estimator repairs this by adding a correction term built from a relaxed inverse of the design's Gram matrix, producing an estimator that is asymptotically normal around the true coefficient even though the original lasso estimator is not, which is what makes a valid p-value or confidence interval possible again."
  - q: "State the double descent phenomenon and say why it contradicts the intuition the postgraduate tier's Gauss-Markov theory builds."
    a: "As model complexity increases past the point where the model exactly interpolates the training data, test error first rises sharply near that interpolation threshold and then falls again, producing a second, lower error region beyond it. Classical theory, including the bias-variance framing behind Gauss-Markov, predicts error should rise monotonically once a model is complex enough to fit noise, because more free parameters were assumed to buy only variance. Double descent shows that past the threshold, the geometry of which interpolating solution an algorithm selects, not the raw parameter count, controls the outcome, which classical linear-model theory has no mechanism to describe."
  - q: "In what sense is a linear probe attached to a hidden layer of a neural network the same object as the linear model this chapter builds?"
    a: "A linear probe fits an ordinary or logistic regression with the network's frozen hidden-layer activations as the design matrix and some external label as the response, asking whether that label is linearly recoverable from the representation. It is fit by the same least-squares or maximum-likelihood machinery, tested for significance the same way, and subject to the same caveat about correlated predictors distorting individual coefficients. The only difference from the classical setting is where the design matrix comes from: measured covariates here, a learned representation there."
---

The mathematics from the postgraduate tier, projections, Cochran's theorem,
Gauss-Markov, is not in dispute and has not moved in decades. What is active
is what happens once you leave the regime that theory was built for: many
predictors relative to observations, coefficients chosen by a procedure that
makes classical standard errors meaningless, and a growing habit of finding
the linear model, quietly, inside objects nobody built to be regressions.

## What is settled

Ordinary least squares is the best linear unbiased estimator under
Gauss-Markov's conditions, and under normality its coefficients are exactly
normal, its residual sum of squares is exactly chi-square, and the two are
independent by Cochran's theorem, which is what makes the $t$ and $F$ tests
exact rather than approximate. Analysis of variance is regression on
indicator variables, so a one-way ANOVA's F test and a regression's F test on
the same data are the same calculation. None of this is where the open
questions live.

## Open questions

**What happens to least squares once $p$ is comparable to $n$.** When the
number of predictors grows to be a fixed fraction of the sample size, the
minimum-norm least squares solution can interpolate the training data
exactly, and classical theory has nothing to say about whether that
interpolant generalises. Bartlett, Long, Lugosi, and Tsigler,
[Benign overfitting in linear regression](https://www.pnas.org/doi/10.1073/pnas.1907378117)
(2020), give an exact effective-rank condition on the predictor covariance
that separates benign interpolation from catastrophic overfitting, and Hastie,
Montanari, Rosset, and Tibshirani,
[Surprises in high-dimensional ridgeless least squares interpolation](https://arxiv.org/abs/1903.08560)
(2022), derive the exact asymptotic risk curve as $p/n$ crosses 1, including
the double-descent peak at the interpolation threshold. The open part is how
far the exact formulas survive once the predictors stop being Gaussian.

**Valid inference on a coefficient chosen by a regularised fit.** A lasso
coefficient in a high-dimensional linear model is biased by the penalty that
selected it, so the ordinary standard error formula from this chapter's
postgraduate tier does not apply to it. Zhang and Zhang,
[Confidence intervals for low-dimensional parameters in high-dimensional linear models](https://doi.org/10.1111/rssb.12026)
(2014), construct a debiased estimator that restores asymptotic normality
around the true coefficient. Extending a comparably clean guarantee to
nonlinear and non-convex procedures, where no closed-form correction term is
available, remains open.

**Exact risk of structured regression estimators at proportional
asymptotics.** Green and Romanov's
[work on principal component regression](https://arxiv.org/abs/2405.11676)
(2024) shows that sample principal components can fail to recover a
population's low-dimensional structure once $p/n$ stays bounded away from
zero, and computes PCR's exact prediction risk using multi-resolvent trace
methods from random matrix theory. Which other regularised linear estimators
admit an equally exact risk formula, rather than a rate, is unresolved for
most of the methods practitioners actually use.

**How much of Gauss-Markov survives when part of the model is fit by machine
learning.** The general linear hypothesis this chapter tests assumes every
nuisance quantity in the model is known or estimated at the classical
$\sqrt n$ rate. Ahrens, Chernozhukov, Hansen, Kozbur, Schaffer, and Wiemann,
[An introduction to double/debiased machine learning](https://arxiv.org/abs/2504.08324)
(2025), show that replacing a naive linear moment condition with a
Neyman-orthogonal one lets a flexible, slower-converging machine learning
estimate of a nuisance function sit inside an otherwise linear estimating
equation without destroying $\sqrt n$-consistency for the parameter you
care about. Which estimating equations admit such an orthogonal correction,
and how far the correction can be pushed to higher order, is active research.

## How to think about this

Start by asking which classical assumption the setting under study has
quietly dropped. Gauss-Markov needs $p$ fixed and small next to $n$; the
benign-overfitting literature exists because that assumption fails at scale.
The debiased lasso exists because "the coefficient you are testing was chosen
independently of the data" fails once a penalty does the choosing.
Identifying the dropped assumption tells you which piece of the classical
machinery, projection geometry, Cochran's theorem, or the Gauss-Markov
argument itself, needs to be rebuilt rather than merely cited.

Once you have the dropped assumption, look for an exact formula rather than a
rate. A statement that error is $O(p/n)$ is a starting point; a statement of
the precise constant, as a function of the covariance spectrum or the
signal-to-noise ratio, is what a reviewer in this area treats as the real
result, because an exact formula tells you when a phenomenon appears and when
it does not, while a rate only tells you that something eventually happens.
Proofs in this area lean on random matrix theory, in particular deterministic
equivalents for the resolvent of a sample covariance matrix, because they let
you replace a random quantity with a non-random one you can differentiate.

A result becomes publishable rather than merely true when it identifies a
sharp phase transition, a point in parameter space where behaviour changes
qualitatively, such as the interpolation threshold at $p = n$, or when it
proves a matching lower bound showing no other estimator in some class can do
better. A gap between an achievable upper bound and the best known lower
bound is where the field's attention concentrates.

## In modern machine learning

The linear model is not a toy case machine learning outgrew. It is the
setting where the field's central generalisation puzzle was first solved
exactly, and it is also, unannounced, the last computation many networks
perform.

**Overparameterised generalisation was proved here first.** Every
double-descent and benign-overfitting result cited above is a statement about
linear or kernel regression, because the linear model is the one setting
where the geometry of an interpolating solution can be computed exactly. The
qualitative picture, that harmless overfitting needs noise to spread across
many low-variance directions, is the leading explanation offered for why deep
networks with far more parameters than training examples still generalise.

**A linear probe is this chapter's regression, run on learned features.**
Alain and Bengio,
[Understanding intermediate layers using linear classifier probes](https://arxiv.org/abs/1610.01644)
(2016), fit a separate linear classifier at each layer of a trained network
and use its accuracy to measure how linearly separable that layer's
representation is, showing separability increases with depth. The probe is
fit and tested by exactly the machinery in this chapter: a design matrix of
activations, a least-squares or maximum-likelihood fit, and the same warning
from the undergraduate tier that a probe's coefficients can be misleading
when the underlying features are highly correlated.

**A network's last layer is a linear model, and its geometry is now
understood exactly at convergence.** Papyan, Han, and Donoho,
[Prevalence of neural collapse during the terminal phase of deep learning training](https://arxiv.org/abs/2008.08186)
(2020), show that late in training, a classifier's final-layer feature
vectors for each class collapse to their class mean, and those class means
arrange themselves into a highly symmetric simplex on which the final linear
layer acts as a nearest-class-mean classifier. The final layer's job never
stopped being a linear model; neural collapse describes what shape the data
that model sees ends up taking.

**Scaling laws and LoRA are regression debates in disguise.** A scaling law
is a regression of loss on model size and data size, and the argument over
which power-law functional form fits best is an ordinary model-selection
question dressed in new vocabulary; Pearce and Song,
[Reconciling Kaplan and Chinchilla scaling laws](https://arxiv.org/abs/2406.12907)
(2024), trace a well-known disagreement between two published scaling laws to
a specific choice in how each regression was fit. Hu and colleagues,
[LoRA: low-rank adaptation of large language models](https://arxiv.org/abs/2106.09685)
(2021), constrain a fine-tuning update to a low-rank subspace, a hard rank
constraint in the same family as the shrinkage this chapter's generalised
least squares extends toward.

## Where to start reading

- Bartlett, Long, Lugosi, and Tsigler,
  [Benign overfitting in linear regression](https://www.pnas.org/doi/10.1073/pnas.1907378117)
  (2020). The effective-rank condition that separates harmless interpolation
  from catastrophic overfitting.
- Hastie, Montanari, Rosset, and Tibshirani,
  [Surprises in high-dimensional ridgeless least squares interpolation](https://arxiv.org/abs/1903.08560)
  (2022). The exact risk curve of minimum-norm least squares as $p/n$ crosses
  the interpolation threshold.
- Zhang and Zhang,
  [Confidence intervals for low-dimensional parameters in high-dimensional linear models](https://doi.org/10.1111/rssb.12026)
  (2014). How to recover a valid confidence interval for a coefficient a
  penalty has biased.
- Alain and Bengio,
  [Understanding intermediate layers using linear classifier probes](https://arxiv.org/abs/1610.01644)
  (2016). The paper that turned "fit a linear model on frozen features" into
  a standard interpretability tool.
- Papyan, Han, and Donoho,
  [Prevalence of neural collapse during the terminal phase of deep learning training](https://arxiv.org/abs/2008.08186)
  (2020). What a trained network's last linear layer sees, once training has
  converged.
- Hu and colleagues,
  [LoRA: low-rank adaptation of large language models](https://arxiv.org/abs/2106.09685)
  (2021). A rank constraint on a weight update, motivated the same way a
  statistician motivates shrinkage.
- Pearce and Song,
  [Reconciling Kaplan and Chinchilla scaling laws](https://arxiv.org/abs/2406.12907)
  (2024). A published disagreement between two regressions, traced to how
  each one was fit.
