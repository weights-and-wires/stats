---
tier: research
minutes: 16
sources:
  - "Miller (2024), Adding error bars to evals: a statistical approach to language model evaluations"
  - "Bartlett, Long, Lugosi, and Tsigler (2020), Benign overfitting in linear regression"
  - "Hastie, Montanari, Rosset, and Tibshirani (2022), Surprises in high-dimensional ridgeless least squares interpolation"
  - "(2025), A sober look at progress in language model reasoning: pitfalls and paths to reproducibility"
  - "(2026), On the stability of prompt ranking in large language model evaluation"
questions:
  - q: "Why does the classical machinery in this chapter give an exact answer, and what does it mean for a statistic to have no such answer available?"
    a: "The chi-square, t, and F results are exact because the normal distribution's rotational symmetry lets a sum of squares split into independent pieces by Cochran's theorem, and that symmetry is specific to the normal family. Most statistics that matter in practice, a median, a correlation coefficient, an estimator from a nonlinear model, are not built this way, so there is no algebraic identity to exploit. Having no exact answer available means the sampling distribution has to be approximated: through an asymptotic normal limit, a bootstrap resample, or a higher-order correction such as an Edgeworth expansion, each with its own error rate rather than an exact one."
  - q: "In the proportional asymptotic regime where $p/n \\to \\gamma > 0$, why does the classical intuition behind chi-square degrees of freedom stop applying to a sample covariance matrix?"
    a: "The chi-square and Cochran's-theorem results in this chapter treat the number of parameters as fixed while the sample size grows, so a sample covariance matrix's eigenvalues converge to the population's. When $p$ grows proportionally with $n$, that convergence fails: the Marchenko-Pastur law shows the sample eigenvalues spread out around the true ones even as $n \\to \\infty$, so a chi-square-based confidence statement built on the old asymptotics is calibrated to the wrong spread. Exact finite-$(p,n)$ risk formulas, of the kind Hastie and colleagues derive for ridgeless least squares, replace the chi-square degrees-of-freedom count with a function of the ratio $\\gamma$ itself."
  - q: "A leaderboard reports that model A scores 71.2% and model B scores 70.4% on a 400-question benchmark, with no standard error given. What does treating the benchmark as a sample change about how you should read that gap?"
    a: "The 400 questions are a sample from a notional population of questions the benchmark represents, so each score is a sample proportion with a standard error of roughly $\\sqrt{p(1-p)/400} \\approx 2.3$ percentage points, and Miller's clustered-standard-error correction can inflate that further. A 0.8-point gap sits well inside that noise for an unpaired comparison. Because both models answered the same 400 questions, a paired analysis, which removes the shared question-difficulty variance, is the correct one, and it can detect a gap this small that an unpaired test would miss."
  - q: "Why does a benchmark's reported score carry sampling variance from sources beyond the choice of test items?"
    a: "A 2025 reproducibility study found that pass@1 on small reasoning benchmarks such as AIME 2024 varies by 13 to 15 percentage points across random seeds alone, and a separate 2026 study found that which prompt template ranks a model highest can flip under a fixed evaluation budget. Both findings mean the estimator itself, not only the underlying model, carries sampling variance from seed choice and prompt choice, in addition to the variance from which questions were sampled, so a single number with no seed count and no prompt-sensitivity check understates how uncertain the reported score actually is."
---

The framework this chapter set up is not in dispute. The chi-square, t, and F
distributions, and Cochran's theorem behind them, are settled to the point of
being taught identically everywhere and implemented identically in every
statistical package. What is open is what happens once you leave the normal
family the theorem depends on: most statistics of interest have no exact
sampling distribution to write down, and two of the liveliest places that gap
shows up, high-dimensional regression and language model evaluation, barely
resemble the normal-population setting this chapter worked in.

## What is settled

For a normal i.i.d. sample, $\bar X \sim N(\mu, \sigma^2/n)$ independent of
$(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$, and $t_{n-1}$ and $F_{d_1,d_2}$ follow
from combining independent normal and chi-square pieces. Cochran's theorem
generalizes the decomposition to any sum of squares that splits into
orthogonal projections, which is where every degree-of-freedom count in
classical normal-theory statistics comes from. None of this moves, and none
of it is where the open questions in this chapter's topic sit.

## Open questions

**Exact risk in the proportional asymptotic regime.** The chi-square and $F$
machinery assumes the number of parameters is fixed while $n$ grows. When the
parameter count $p$ grows proportionally with $n$, so that $p/n \to \gamma$,
sample covariance matrices no longer converge to the population covariance,
and classical degrees-of-freedom counting stops describing the spread of an
estimator. Bartlett, Long, Lugosi, and Tsigler,
[Benign overfitting in linear regression](https://www.pnas.org/doi/10.1073/pnas.1907378117)
(2020), and Hastie, Montanari, Rosset, and Tibshirani,
[Surprises in high-dimensional ridgeless least squares interpolation](https://arxiv.org/abs/1903.08560)
(2022), derive exact risk formulas for this regime for specific estimators.
The open question is which of those formulas are universal, meaning they
survive once the population distribution stops being Gaussian, and which
depend on Gaussianity in a way the normal-theory results of this chapter would
lead you to expect.

**Benchmark scores rarely carry a standard error.** A benchmark score is a
sample mean over test items, and it inherits a sampling distribution exactly
as $\bar X$ does in this chapter, yet most leaderboards report one number with
no seed count and no confidence interval. Miller,
[Adding error bars to evals](https://arxiv.org/abs/2411.00640) (2024), shows
that clustering by question can inflate the naive standard error by a factor
of three, which changes which model comparisons are worth trusting. The open
question is how to spend a fixed evaluation budget across more test items,
more random seeds, and more prompt paraphrases so as to minimize the variance
of a model-ranking decision, not only the variance of a single score.

**Seed variance dominates small benchmarks.** A 2025 reproducibility study,
[A sober look at progress in language model reasoning: pitfalls and paths to reproducibility](https://arxiv.org/abs/2504.07086),
found that pass@1 on AIME 2024 and AMC 2023 varies by 13 to 15 percentage
points across random seeds alone, driven by how few test items these
benchmarks hold. That variance is large enough to overturn a reported ranking
between two models, and no standard protocol says how many seeds a
benchmark of a given size needs before a comparison is trustworthy.

**Prompt choice is itself a source of estimator variance.** A 2026 study,
[On the stability of prompt ranking in large language model evaluation](https://arxiv.org/abs/2606.24381),
found that which prompt template ranks a model highest can flip under a fixed
evaluation budget. That result means the evaluation procedure, not only the
model being scored, contributes sampling variance, and nobody has published a
variance decomposition that separates the contribution of item choice, seed
choice, and prompt choice within one evaluation budget.

## How to think about this

The research move on this topic starts with a question this chapter's
machinery cannot answer directly: does an exact, closed-form sampling
distribution exist for the statistic you care about. The chi-square, t, and F
distributions exist because a sum of squares of normal variables decomposes
exactly under Cochran's theorem. The moment a statistic is not built this way,
a median, a ratio of two dependent quantities, an estimator from an iterative
fit, the exact route closes, and the choice becomes which approximation to
trust.

Three approximations cover most of the territory. Invoking the central limit
theorem gives an asymptotic normal distribution with an error that shrinks at
rate $n^{-1/2}$, which the next chapter develops in full. An Edgeworth
expansion refines that normal approximation with correction terms built from
the population's skewness and kurtosis, cutting the error to $O(n^{-1})$ at
the cost of needing those higher moments. A bootstrap resamples the data
itself and treats the resulting empirical distribution of the statistic as a
stand-in for its true sampling distribution, which needs no formula at all but
carries its own conditions: it requires the statistic to depend smoothly
enough on the data that resampling and the true sampling mechanism agree in
the limit.

In the high-dimensional regime, a different move replaces the exact
distribution altogether: a deterministic equivalent, a non-random matrix that
behaves like the resolvent of a sample covariance matrix in expectation, up to
a vanishing error, gives you something to differentiate and integrate in place
of a random quantity with no simple distribution. A publishable result here
either produces an exact formula for a specific estimator's risk as a function
of $\gamma = p/n$ and checks whether it is universal across population
distributions, or proves a matching lower bound showing no estimator can do
better, which retires an entire line of proposed fixes at once.

On the evaluation side, the analogous move is to write down a variance
decomposition, question-level, seed-level, prompt-level, before proposing a
fix, because a correction aimed at the wrong source of variance buys nothing.
A result becomes worth publishing here when it identifies which source
dominates for a benchmark of realistic size, or shows that a cheap change to
the evaluation protocol, a paired comparison instead of an unpaired one,
recovers most of the lost power without a bigger budget.

## In modern machine learning

The sampling distribution question in this chapter reappears directly in how
language models are evaluated and compared.

**A benchmark score is a sample mean, and treating it as one is a recent
development rather than standard practice.** Miller,
[Adding error bars to evals](https://arxiv.org/abs/2411.00640) (2024), treats
each benchmark question as drawn from a super-population of questions the
benchmark is meant to represent, which makes the sampling distribution of a
benchmark score computable in the same way $\bar X$'s is computable in this
chapter, and argues for a paired analysis whenever two models answer the same
question set, since it removes the shared question-difficulty variance an
unpaired comparison throws away.

**The variance a benchmark score carries is larger, and comes from more
sources, than a single confidence interval on the item count would suggest.**
The 2025 reproducibility study,
[A sober look at progress in language model reasoning](https://arxiv.org/abs/2504.07086),
measured seed-to-seed variation directly and found it large enough to
overturn a leaderboard ranking on small benchmarks, and the 2026 study,
[On the stability of prompt ranking in large language model evaluation](https://arxiv.org/abs/2606.24381),
found the same instability from prompt choice. Both are direct measurements of
sampling variance in an estimator, the classical object of this chapter,
applied to an object, a leaderboard score, that most of the field still
reports as if it had none.

**The classical normal-population setting of this chapter is the small-$p$
end of a spectrum that overparameterized models sit at the opposite end of.**
Hastie, Montanari, Rosset, and Tibshirani,
[Surprises in high-dimensional ridgeless least squares interpolation](https://arxiv.org/abs/1903.08560)
(2022), derive the exact asymptotic risk of a minimum-norm least squares fit
as $p/n$ crosses 1, the regime a modern overparameterized model trains in, and
the double-descent risk curve that comes out of it has no analogue in the
fixed-$p$, growing-$n$ world this chapter's exact distributions were built
for.

## Where to start reading

- Miller, [Adding error bars to evals](https://arxiv.org/abs/2411.00640)
  (2024). How to treat a benchmark score as a sample mean, and why the
  standard error is usually bigger than a naive calculation gives.
- [A sober look at progress in language model reasoning: pitfalls and paths to reproducibility](https://arxiv.org/abs/2504.07086)
  (2025). A direct measurement of how much seed variance alone can move a
  small benchmark's reported score.
- [On the stability of prompt ranking in large language model evaluation](https://arxiv.org/abs/2606.24381)
  (2026). Evidence that the evaluation procedure itself, not only the model,
  carries sampling variance.
- Bartlett, Long, Lugosi, and Tsigler,
  [Benign overfitting in linear regression](https://www.pnas.org/doi/10.1073/pnas.1907378117)
  (2020). Which covariance structures let an interpolator fit noise exactly
  and still generalize, in the regime where $p$ and $n$ are comparable.
- Hastie, Montanari, Rosset, and Tibshirani,
  [Surprises in high-dimensional ridgeless least squares interpolation](https://arxiv.org/abs/1903.08560)
  (2022). The exact risk curve, and the double-descent peak, that appears once
  classical fixed-$p$ asymptotics stop applying.
