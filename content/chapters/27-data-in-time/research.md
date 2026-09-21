---
tier: research
minutes: 20
sources:
  - "Howard, Ramdas, McAuliffe, and Sekhon (2021), Time-uniform, nonparametric, nonasymptotic confidence sequences"
  - "Ramdas and Wang (2025), Hypothesis testing with e-values"
  - "Barber, Candès, Ramdas, and Tibshirani (2023), Conformal prediction beyond exchangeability"
  - "Dalal, Blöbaum, Kasiviswanathan, and Ramdas (2024), Anytime-valid inference for double/debiased machine learning of causal parameters"
questions:
  - q: "State the identity behind an e-value, and say why e-values, unlike p-values, can be multiplied across sequential experiments without inflating the false-positive rate."
    a: "An e-value is a nonnegative statistic whose expectation under the null is at most 1. Markov's inequality then bounds the chance it exceeds any threshold $1/\\alpha$ by $\\alpha$, giving a valid test at any fixed level. Because the product of e-values from independent, or suitably dependent, experiments is itself an e-value, you can multiply the evidence as it arrives and still have a valid test at every stopping time, whereas multiplying p-values has no such guarantee and requires a separate combination rule."
  - q: "Why does conformal prediction's marginal coverage guarantee not survive automatically when the calibration and test data come from a time series rather than an exchangeable sample?"
    a: "The guarantee follows from the rank of a new conformity score being uniformly distributed among the calibration scores, which holds when all the scores are exchangeable. A time series is dependent by construction and can also drift, so neither the joint distribution's permutation invariance nor its stability over time can be assumed, and the rank argument breaks. Barber, Candès, Ramdas, and Tibshirani's framework bounds the resulting coverage gap in terms of how far the true joint law sits from the nearest exchangeable one, rather than restoring an exact guarantee for free."
  - q: "In Johari, Li, Murthy, and Weintraub's analysis of interference in platform experiments, why can a naive difference-in-means estimator remain valid under some interference structures but not others?"
    a: "When a treatment's effect on the outcome has a consistent sign across every inventory or exposure state a unit might experience, interference biases the size of the estimate but not its sign, so a difference-in-means test still makes the correct accept-or-reject decision and can even have more power than a debiased alternative. When the effect's sign is inconsistent across states, interference can flip the estimate's sign entirely, and no amount of extra data corrects a decision built on the wrong sign, which is why the paper treats interference as a decision problem rather than only a bias-correction problem."
  - q: "Why is Wald's SPRT not the tool a platform team reaches for when it wants to monitor a metric indefinitely without committing to a fixed alternative $\\theta_1$?"
    a: "The SPRT's optimality theorem assumes a simple alternative named in advance, and its error-rate guarantees are stated for that one comparison; a metric monitored indefinitely against an unspecified range of possible changes has no single $\\theta_1$ to plug in, and stopping the SPRT at a data-dependent time for a different reason than the one it was designed for voids its guarantee. An anytime-valid confidence sequence is built to stay valid at every possible stopping time and against a composite alternative from the start, which is the specific gap the SPRT leaves open."
---

Classical time series theory, stationarity, the spectral and Wold
representations, ergodic theorems, mixing central limit theorems, and the
non-standard asymptotics of a unit-root test, is settled: it describes
exactly what a fixed model, estimated once from a finite record, can and
cannot support. Wald's sequential probability ratio test is a settled,
provably optimal answer to one narrow question: testing a simple hypothesis
against a simple alternative, with both named in advance. What is open is
what to do when the alternative is not named in advance, when the data keep
arriving with no fixed stopping point, and when a downstream guarantee, a
valid prediction interval, a controlled false-alarm rate, has to survive the
data being ordered in time and possibly drifting rather than exchangeable.
That gap runs through statistics and machine learning alike, as of 2026,
because monitoring a deployed model and running an experiment on a live
platform are the same problem restated.

## What is settled

A weakly stationary process with summable autocovariances admits a spectral
representation and, if purely non-deterministic, a Wold decomposition into a
linear filter of white noise. A stationary ergodic process obeys a law of
large numbers, and a suitably mixing one obeys a central limit theorem with
the long-run variance $\sigma_{LR}^2 = \gamma_0 + 2\sum_k \gamma_k$ as its
asymptotic variance, consistently estimable by a Newey-West-type kernel
estimator. Wald's SPRT is the exact, provably sample-size-optimal test for a
simple null against a simple alternative. None of this is where current work
sits.

## Open questions

**What a confidence guarantee looks like when nobody commits to a stopping
time or an alternative in advance.** Wald's SPRT needs $\theta_0$, $\theta_1$,
$\alpha$, and $\beta$ fixed before the first observation, and a control
chart needs a shift size worth detecting fixed before the limits are drawn.
A system that wants to watch a metric indefinitely, and alarm the moment it
looks different from a baseline of unknown size and direction, cannot commit
to either, and a p-value computed at a data-dependent stopping time is not a
valid p-value.
[Howard, Ramdas, McAuliffe, and Sekhon's time-uniform confidence
sequences](https://arxiv.org/abs/1810.08240) (2021) solve the case of a
bounded or sub-Gaussian mean, and [Ramdas and Wang's monograph on hypothesis
testing with e-values](https://arxiv.org/abs/2410.23614) (2025) unifies the
underlying construction, an e-process built as a betting strategy's wealth,
across tests. The hard part is that the construction has to stay valid
uniformly across every time and every composite alternative at once, a
promise a fixed-horizon test never had to make.

**Whether a distribution-free prediction guarantee survives when the data
are a time series.** Conformal prediction's finite-sample coverage rests on
exchangeability, and a sequence ordered in time is dependent by construction,
with a distribution that can also shift. [Barber, Candès, Ramdas, and
Tibshirani's "Conformal prediction beyond
exchangeability"](https://arxiv.org/abs/2202.13415) (2023) bounds the
resulting coverage gap in terms of a distance between the true joint law and
the nearest exchangeable one, and [Tibshirani, Barber, Candès, and Ramdas's
covariate-shift result](https://arxiv.org/abs/1904.06019) (2019) restores an
exact guarantee when the shift's likelihood ratio is known. Neither result
says what to do when the dependence structure itself, rather than a known
reweighting, is what breaks exchangeability, which is the situation an
ordinary autocorrelated series presents by default.

**How to merge evidence from multiple, dependent, or constrained sources
without losing validity.** An e-value's multiplicative composition rule
works cleanly for independent experiments; merging e-values or confidence
sequences from sources that are dependent, privacy-constrained, or built
from a held-out prediction model is a separate problem with its own rules.
[Csillag's differentially private e-values](https://arxiv.org/abs/2510.18654)
(2025) and the monograph above both treat this as an open construction
problem rather than a solved special case, because a merging rule that is
valid for independent sources can inflate the false-positive rate once the
sources share information.

**Whether a high-probability, rather than an in-expectation, guarantee is
available for detecting a shift.** A changepoint alarm's promise is a
finite-sample, high-probability statement, a bound on how likely it is to
fire early or fire late, not a statement about its behaviour on average.
Classical minimax theory is built almost entirely in expectation. [Ma,
Verchand, and Samworth's high-probability minimax lower
bounds](https://arxiv.org/abs/2406.13447) (2024) build the high-probability
analogue of Le Cam's and Fano's methods for robust mean estimation, sparse
regression, and covariance estimation; extending the same apparatus to a
genuine changepoint or drift-detection guarantee, the object a control chart
was reaching for with a fixed, ad hoc three-sigma rule, remains open.

## How to think about this

The proof technique repeats across every question above: build a
nonnegative process whose expectation stays at or below 1 under the null,
the wealth of a gambler betting against it, and invoke Ville's maximal
inequality for nonnegative supermartingales to bound how large that wealth
can get before the null is true. That single argument is what replaces the
fixed-sample-size calculation everywhere in this area, and it is worth
recognising on sight rather than re-deriving.

A good result here is a time-uniform or shift-uniform bound, not an
average-case one, because an average hides exactly the case, an early stop, a
drifting population, an interfering neighbour, that a practitioner is
tempted to exploit or unable to avoid. Before reaching for a new method, ask
which symmetry the classical guarantee actually used: independence,
exchangeability, or stationarity, then ask what happens when you weaken
exactly that symmetry and hold everything else fixed. A result becomes
publishable rather than merely true when it either constructs a betting
strategy that is growth-rate optimal against a stated alternative, or proves
that no procedure can do better without an assumption you have not made,
because a matching lower bound is what tells a reader the construction was
not left on the table by accident.

## In modern machine learning

**Monitoring a deployed model is a control chart with an unspecified shift.**
A model's error rate, calibration, or output distribution is checked against
its training-time behaviour indefinitely, with no natural stopping point and
no advance commitment to what a meaningful drift looks like, which is the
anytime-valid confidence-sequence problem restated for a live system rather
than a factory line. [Howard, Ramdas, McAuliffe, and Sekhon's confidence
sequences](https://arxiv.org/abs/1810.08240) give the monitoring rule a
false-alarm guarantee that holds no matter how often the dashboard is
checked, which a fixed-window statistical test cannot promise.

**Sequential A/B testing with continuous monitoring extends Wald's problem to
a causal parameter.** A platform experiment wants to watch a treatment
effect estimate built from a debiased, orthogonalised estimator, the object
from the causal-questions chapter, and stop as soon as the evidence is
strong, without inflating the false-positive rate by peeking. [Dalal,
Blöbaum, Kasiviswanathan, and Ramdas's anytime-valid double machine
learning](https://arxiv.org/abs/2408.09598) (2024) combines the two
machineries directly: a Neyman-orthogonal moment condition supplies the
estimator, and a test martingale supplies the anytime-valid guarantee around
it.

**Interference between units turns a monitoring rule into a decision
problem.** A marketplace or social platform violates the unit-level
independence every test in this chapter assumed, because one user's
treatment can change another user's outcome. [Johari, Li, Murthy, and
Weintraub](https://arxiv.org/abs/2410.06580) (2024) show that a naive
difference-in-means estimator, run over time on such a platform, keeps a
correct decision rate under sign-consistent interference and can lose it
entirely under sign-inconsistent interference, which reframes drift
detection and interference as the same family of question: what can a
continuously monitored statistic still promise once the independence behind
it is gone.

## Where to start reading

- Howard, Ramdas, McAuliffe, and Sekhon, [Time-uniform, nonparametric,
  nonasymptotic confidence sequences](https://arxiv.org/abs/1810.08240)
  (2021). The construction that makes "peek whenever you want" testing safe.
- Ramdas and Wang, [Hypothesis testing with
  e-values](https://arxiv.org/abs/2410.23614) (2025). The monograph that
  unifies e-values, e-processes, and betting-based tests into one framework.
- Barber, Candès, Ramdas, and Tibshirani, [Conformal prediction beyond
  exchangeability](https://arxiv.org/abs/2202.13415) (2023). How much
  distribution-free coverage survives when the data are not exchangeable,
  stated as an explicit bound rather than a lost cause.
- Tibshirani, Barber, Candès, and Ramdas, [Conformal prediction under
  covariate shift](https://arxiv.org/abs/1904.06019) (2019). The
  weighted-exchangeability repair when the shift's likelihood ratio is
  known.
- Dalal, Blöbaum, Kasiviswanathan, and Ramdas, [Anytime-valid inference for
  double/debiased machine learning of causal
  parameters](https://arxiv.org/abs/2408.09598) (2024). Sequential
  monitoring applied directly to a causal effect estimate.
- Johari, Li, Murthy, and Weintraub, [When does interference matter?
  Decision-making in platform experiments](https://arxiv.org/abs/2410.06580)
  (2024). What a continuously run platform experiment can still promise once
  units affect each other.
