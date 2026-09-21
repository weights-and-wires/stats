---
tier: research
minutes: 18
sources:
  - "Lei, G'Sell, Rinaldo, Tibshirani, and Wasserman (2018), Distribution-free predictive inference for regression"
  - "Tibshirani, Barber, Candès, and Ramdas (2019), Conformal prediction under covariate shift"
  - "Barber, Candès, Ramdas, and Tibshirani (2023), Conformal prediction beyond exchangeability"
  - "Chernozhukov, Chetverikov, and Kato (2013), Gaussian approximations and multiplier bootstrap for maxima of sums of high-dimensional random vectors"
  - "Miller (2024), Adding error bars to evals"
  - "Fisher, Rudin, and Dominici (2019), All models are wrong, but many are useful"
questions:
  - q: "Explain the exchangeability argument behind conformal prediction, and say what it shares with the permutation test argument from the postgraduate tier."
    a: "Conformal prediction treats a calibration set and a new test point as exchangeable, so under that assumption the rank of the test point's nonconformity score among the calibration scores is uniformly distributed over its possible values. A prediction set built from the $(1-\\alpha)$ quantile of the calibration scores then contains the true test label with probability at least $1-\\alpha$, for any finite sample and any model producing the scores. This is the same symmetry argument as the permutation test: both derive an exact finite-sample guarantee entirely from the claim that relabelling, or reordering, does not change the joint distribution, with no appeal to a limit or a model of the score-generating process."
  - q: "What does the multiplier bootstrap of Chernozhukov, Chetverikov, and Kato extend beyond the classical bootstrap, and why does the classical central limit theorem not suffice?"
    a: "The classical bootstrap and its Gaussian approximations rely on central limit theorems for a fixed, low-dimensional statistic as $n \\to \\infty$. Chernozhukov, Chetverikov, and Kato instead approximate the distribution of the maximum of a sum of $p$-dimensional random vectors, where $p$ can grow much faster than $n$, including exponentially. The classical multivariate CLT gives no useful rate once $p$ exceeds $n$, so their result replaces it with a Gaussian approximation whose error bound depends on $\\log p$ rather than $p$, and a multiplier bootstrap procedure to estimate the relevant quantiles without knowing the true covariance structure."
  - q: "A leaderboard reports that the top model of 40 fine-tuned variants beats the runner-up by 2 points on a bootstrapped confidence interval. Why is that comparison misleading, and what does a selection-aware correction change?"
    a: "Reporting only the best of 40 variants is an implicit multiple-comparisons procedure: even if every variant had identical true performance, the maximum of 40 noisy bootstrap estimates would typically be a few points above the average purely from selection, which is the winner's curse. An ordinary bootstrap interval computed after seeing which variant won treats that variant's score as if it had been chosen in advance, understating how much of the gap is an artifact of picking the best of many. A selection-aware correction adjusts the interval to account for the fact that the variant was chosen because it looked best, which widens the interval and shrinks the estimated gap toward zero."
  - q: "Name one respect in which permutation-based variable importance for a machine learning model is a direct descendant of the permutation test covered at the undergraduate tier, and one respect in which it is not a hypothesis test at all."
    a: "It inherits the permutation test's central move: break a suspected relationship by shuffling one variable's values against the outcome, and measure how much a chosen quantity changes as a result, exactly as the fertiliser experiment shuffled group labels. It is not a hypothesis test in the classical sense, because it does not report a p-value against a sharp null of no effect; it reports a magnitude, how much a model's predictive performance degrades when one feature is shuffled, which is an importance score for a fitted model rather than a claim about the population the model was trained on."
---

The classical theory here is closed: the permutation test's exact level, the
bootstrap's consistency under a smooth functional, and the efficiency bound
on rank tests are theorems with complete proofs, not areas of dispute. What
is open is what happens once the single assumption underneath all three,
exchangeability, is stretched to cover settings the classical theory never
had in view: prediction under distribution shift, dimension growing with
sample size, and inference after the data has already been used to pick a
winner.

## What is settled

A permutation test built on a genuinely exchangeable null has exact,
finite-sample level, with no asymptotic approximation required. The
nonparametric bootstrap is consistent for any functional of the empirical
distribution that is Hadamard differentiable at the population, and
inconsistent at functionals, such as an extreme order statistic, that are
not. Studentising the bootstrap or applying the BCa correction buys a
second order of accuracy over the plain percentile interval, verified
through an Edgeworth expansion. The Wilcoxon rank-sum test's efficiency
relative to the $t$ test is bounded below by 0.864 across every continuous
distribution. None of this is where current work sits.

## Open questions

**Conditional coverage under a failure of exchangeability.** Conformal
prediction's marginal coverage guarantee, that a prediction set contains the
truth with probability at least $1-\alpha$ averaged over draws, needs the
calibration and test data to be exchangeable. Real deployment breaks this
whenever the test distribution shifts, or the model is refit on new data
between calibration and use. Barber, Candès, Ramdas, and Tibshirani,
["Conformal prediction beyond exchangeability"](https://arxiv.org/abs/2202.13415)
(2023), bounds the resulting coverage gap in terms of a distance between the
true joint law and the nearest exchangeable one, but a bound is not a fix,
and recovering coverage conditional on a specific $x$, rather than only on
average, remains largely open.

**Bootstrap validity when the dimension grows with the sample.** The
functional delta method from the postgraduate tier fixes the functional $T$
and lets $n$ grow. Modern problems, such as testing thousands of
coefficients in a regression or bounding the maximum deviation across many
correlated estimates, need the dimension $p$ to grow alongside $n$, where
that argument nowhere applies. Chernozhukov, Chetverikov, and Kato,
["Gaussian approximations and multiplier bootstrap for maxima of sums of
high-dimensional random vectors"](https://arxiv.org/abs/1212.6906) (2013),
gives a Gaussian approximation whose accuracy degrades only with $\log p$,
and the search for the sharpest possible rate, and for which functionals
beyond a maximum admit an analogous result, continues.

**Selection-aware inference after resampling has chosen a winner.**
Reporting a bootstrap interval for the best of many candidates, whether
model checkpoints, prompt variants, or hyperparameter settings, ignores
that the candidate was selected because it looked best. Xu, Zhang, Sun,
Zhou, Cao, and Aggarwal, ["Towards reliable LLM evaluation: correcting the
winner's curse in adaptive benchmarking"](https://arxiv.org/abs/2605.05973)
(2026), proposes a bootstrap-based correction for exactly this setting, and
the general question of how much a resampling-based interval must widen to
stay valid after an arbitrary selection rule is unresolved outside special
cases.

**How much of a benchmark ranking is resampling noise.** Treating a
benchmark's items as a sample, as the first chapter's research tier
introduced, makes the benchmark score's standard error computable, but a
model ranking is a more fragile object than a single score. A 2026 survey,
["On the stability of prompt ranking in large language model evaluation"](https://arxiv.org/abs/2606.24381),
building on work by Alzahrani, Alyahya, and colleagues on prompt
sensitivity, shows that which of several prompt templates ranks highest can
flip under a fixed evaluation budget, and no standard protocol yet reports
a resampling-based confidence measure for a ranking rather than for a
score.

## How to think about this

The recurring move in this area is to isolate the exact symmetry that a
finite-sample guarantee rests on, and ask how much of the guarantee
survives when that symmetry only approximately holds. Exchangeability is
the symmetry behind the permutation test, the plain bootstrap, and
conformal prediction alike; a paper in this area typically starts from a
real setting where the symmetry is violated in a specific, nameable way, a
covariate shift, a refit model, a selection rule, and either recovers an
exact guarantee under a weaker symmetry or proves a sharp bound on how much
coverage is lost.

Distinguish an exact finite-sample result from a first-order asymptotic
one, because a large share of the technical content in this literature is
about moving from one to the other. The percentile bootstrap is first-order
accurate; the studentised bootstrap and BCa are second-order accurate by
matching one more term of an Edgeworth expansion. Conformal prediction is
exact for any $n$, and asking for the analogous second-order refinement, a
prediction set whose conditional coverage error shrinks at a known rate, is
an active question rather than settled.

A result becomes publishable here in one of two ways: it either shows a
classical guarantee survives under a strictly weaker assumption than the
one it was proved under, such as weighted exchangeability replacing plain
exchangeability, or it proves a matching lower bound showing no procedure
can do better without that assumption. Lower bounds carry particular weight
in this area, because empirically motivated fixes for distribution shift
and selection bias arrive constantly, and a lower bound is what retires a
line of attempts rather than merely adding to it.

## In modern machine learning

Exchangeability, the assumption behind every method in this chapter,
reappears as the load-bearing assumption behind the main distribution-free
tool in modern machine learning.

**Conformal prediction is the permutation test's symmetry argument, turned
into a prediction interval.** Lei, G'Sell, Rinaldo, Tibshirani, and
Wasserman, ["Distribution-free predictive inference for
regression"](https://arxiv.org/abs/1604.04173) (2018), builds prediction
sets with guaranteed coverage from any regression method, however wrong,
using nothing beyond exchangeability of the calibration and test data. The
classical object is the exchangeable relabelling that makes a permutation
p-value exact; the object it became is a calibration set whose exchangeable
relationship to a new point makes a prediction interval exact.

**Conformal methods have moved into language generation, where no
likelihood over correct answers exists to begin with.** Quach, Fisch,
Schuster, Yala, Sohn, Jaakkola, and Barzilay, ["Conformal language
modeling"](https://arxiv.org/abs/2306.10193) (2023), calibrates a stopping
rule for sampling candidate generations so that the resulting set contains
an admissible answer with a guaranteed probability, resampling generations
the way a bootstrap resamples data. Mohri and Hashimoto, ["Language models
with conformal factuality
guarantees"](https://arxiv.org/abs/2402.10978) (2024), backs off specific
claims in a generated answer until it meets a calibrated factuality
guarantee, applying the same exchangeability argument to individual
factual claims rather than to a single prediction.

**Benchmark scores get their standard errors from the bootstrap's
descendants.** Miller, ["Adding error bars to evals"](https://arxiv.org/abs/2411.00640)
(2024), treats benchmark questions as a sample and derives clustered
standard errors for a model's score, replacing an unstated assumption of
independence with an explicit resampling-based calculation of how much a
score would move under a different sample of questions.

**Permutation importance is the fertiliser experiment's shuffle, applied to
a fitted model instead of a randomised trial.** Fisher, Rudin, and Dominici,
["All models are wrong, but many are useful"](https://arxiv.org/abs/1801.01489)
(2019), connects permutation-based variable importance to U-statistics and
extends it from a single fitted model to an entire class of well-performing
models, formalising the shuffle-and-measure logic that permutation tests
introduced as a tool for interrogating a model rather than a population.

## Where to start reading

- Lei, G'Sell, Rinaldo, Tibshirani, and Wasserman, ["Distribution-free
  predictive inference for regression"](https://arxiv.org/abs/1604.04173)
  (2018). The standard reference for conformal prediction's finite-sample
  coverage guarantee.
- Tibshirani, Barber, Candès, and Ramdas, ["Conformal prediction under
  covariate shift"](https://arxiv.org/abs/1904.06019) (2019). Weighted
  exchangeability, and how to restore coverage when the training and test
  covariate distributions differ by a known ratio.
- Barber, Candès, Ramdas, and Tibshirani, ["Conformal prediction beyond
  exchangeability"](https://arxiv.org/abs/2202.13415) (2023). How much
  coverage survives, and how to bound what is lost, under arbitrary
  departures from exchangeability.
- Chernozhukov, Chetverikov, and Kato, ["Gaussian approximations and
  multiplier bootstrap for maxima of sums of high-dimensional random
  vectors"](https://arxiv.org/abs/1212.6906) (2013). The bootstrap extended
  to dimensions that can grow far faster than the sample size.
- Miller, ["Adding error bars to evals"](https://arxiv.org/abs/2411.00640)
  (2024). How to treat a benchmark as a sample and report a resampling-based
  standard error for a model's score.
- Quach, Fisch, Schuster, Yala, Sohn, Jaakkola, and Barzilay, ["Conformal
  language modeling"](https://arxiv.org/abs/2306.10193) (2023). Conformal
  calibration applied to which generations a language model should trust.
- Fisher, Rudin, and Dominici, ["All models are wrong, but many are
  useful"](https://arxiv.org/abs/1801.01489) (2019). Permutation importance
  generalised from one model to a whole class of good-enough models.
