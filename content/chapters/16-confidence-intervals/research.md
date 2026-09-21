---
tier: research
minutes: 17
sources:
  - "Ramdas and Wang (2025), Hypothesis testing with e-values"
  - "Barber, Candès, Ramdas, and Tibshirani (2023), Conformal prediction beyond exchangeability"
  - "Neufeld, Perry, and Witten (2026), Inference conditional on selection: a review"
  - "Miller (2024), Adding error bars to evals"
questions:
  - q: "What does a confidence sequence guarantee that a fixed-$n$ confidence interval does not?"
    a: "A fixed-$n$ interval is built for one sample size chosen in advance, and its $1-\\alpha$ coverage guarantee applies only if you look at it once, at that $n$. A confidence sequence is a whole sequence of intervals, one for every $n$, constructed so that the probability the true parameter ever falls outside its interval, at any sample size you might stop at, is at most $\\alpha$. That lets an experimenter monitor the data continuously and stop whenever they like without inflating the error rate, which a fixed-$n$ interval does not permit."
  - q: "What is the essential difference between a confidence interval and a conformal prediction set?"
    a: "A confidence interval targets a fixed, unknown parameter of the population, such as a mean, and states how often the procedure covers that parameter across repeated samples. A conformal prediction set targets a new, individual observation not yet seen, and states how often the set contains that specific future value. Both rely on the general idea of inverting a probability statement, but conformal prediction needs only an exchangeability assumption across observations rather than a parametric model of the population."
  - q: "Why does an interval computed after selecting the best-performing model or variable typically fail to cover at its stated rate?"
    a: "The coverage argument for an ordinary confidence interval assumes the target was named before the data were examined. Once you pick the best of several candidates using the same data that will build the interval, you have conditioned on an event, the winning candidate looking best, that is correlated with the data being unusually favourable to that candidate. The interval then estimates a quantity inflated by that selection, and its nominal coverage no longer applies unless the interval is built to condition on the selection event explicitly."
  - q: "In Miller's (2024) framework for evaluation benchmarks, why does a paired analysis change whether a small score gap between two models is detectable?"
    a: "Treating benchmark questions as a sample gives each model's score a standard error from question-level sampling variability. If both models answer the same fixed set of questions, their scores share that question-difficulty variance, which an unpaired comparison ignores and a paired comparison, working with the per-question differences, removes. Removing the shared variance shrinks the standard error of the gap itself, which can turn a difference that looked like noise under an unpaired test into a detectable one under a paired test."
---

The framework built across the last three tiers — a pivot, inverted, at a
sample size fixed before you looked — is not in question. What is open is
what happens once you relax any one of the assumptions that framework quietly
relies on: that the sample size was chosen in advance, that the target was a
population parameter rather than a value you have not yet observed, and that
the parameter itself was named before the data arrived. All three relaxations
are active research, on both the statistics and the machine learning sides of
the same questions.

## What is settled

Pivotal inversion produces exact or asymptotically exact confidence sets for
a fixed parameter at a fixed sample size, and the correspondence between a
family of level-$\alpha$ tests and a $1-\alpha$ confidence set is a theorem,
not an approximation. Coverage is a property of the procedure across
hypothetical repetitions, not a probability statement about the realised
interval, and no reframing of the arithmetic changes that. None of this
moves. What moves is what you can still promise once the fixed-$n$,
fixed-target, fixed-in-advance assumptions stop holding.

## Open questions

**Confidence sequences that stay valid under optional stopping.** A
fixed-$n$ interval's guarantee is voided the moment an experimenter peeks at
the data and decides whether to continue, which is standard practice in
sequential trials, online experiments, and monitored production systems.
Ramdas and Wang's [Hypothesis testing with e-values](https://arxiv.org/abs/2410.23614)
(2025) surveys the current construction, built from e-processes and a
betting argument, that stays valid at every stopping time simultaneously.
The open part is squeezing these sequences closer to the width of a
fixed-$n$ interval without losing the anytime guarantee, and merging
sequences built from different, dependent data sources.

**How much of conformal prediction's coverage survives a broken
exchangeability assumption.** Conformal prediction sets carry a finite-sample
coverage guarantee under exchangeability alone, but production data drifts,
arrives in time order, or comes from a model that was refit along the way,
all of which break exchangeability. Barber, Candès, Ramdas, and Tibshirani's
[Conformal prediction beyond exchangeability](https://arxiv.org/abs/2202.13415)
(2023) bounds the resulting coverage gap in terms of a distance between the
true joint law and the nearest exchangeable one, but the bound is generally
loose, and recovering conditional coverage, correct coverage given a
particular query rather than only on average, remains substantially open.

**Confidence statements after the target was chosen by looking at the data.**
Selecting a variable, a subgroup, or the best of several candidates and then
reporting an interval for it breaks the assumption that the target was named
in advance. Neufeld, Perry, and Witten's
[Inference conditional on selection: a review](https://arxiv.org/abs/2604.09779)
(2026) organises the field's competing repairs, conditioning on the selection
event, data splitting, and data thinning, around shared running examples, and
the open question is which repair keeps the most power for a given selection
rule without discarding so much information that the resulting interval
becomes too wide to be useful.

**Calibrating a prediction set for open-ended generation, where there is no
fixed answer to cover.** Classical prediction intervals target a
single-valued future observation. A language model's output is a whole
string, so "coverage" has to mean something like "the set of candidate
answers contains at least one admissible one." Quach and colleagues'
[Conformal language modeling](https://arxiv.org/abs/2306.10193) (2023)
proposes exactly this calibration, and how to define admissibility and
sharpen the resulting sets without generating an impractical number of
candidates is still being worked out.

## How to think about this

The research move on confidence statements is almost always to ask which
piece of the classical picture, the fixed sample size, the fixed target, the
parametric model, is load-bearing for a specific application, and then to
build the smallest relaxation that restores a valid guarantee.

Start from the guarantee you actually need, not the one the classical theory
happens to supply. A monitored experiment needs validity at every stopping
time, not only at one planned $n$; a deployed model needs a statement about
the next query, not about a population mean nobody will ever report. Naming
the guarantee first is what tells you whether you need a confidence
sequence, a conformal set, or an ordinary interval, and conflating them is
the most common way an applied use of this chapter goes wrong.

Look for the symmetry or the martingale property that makes the wider
guarantee free. Confidence sequences work because a nonnegative process with
expectation at most 1 under the null cannot grow large without the null
failing, by Ville's inequality; conformal prediction works because
exchangeable data makes a new point's rank among the others uniformly
distributed. Neither guarantee needs an asymptotic argument, and the proofs
in this area are correspondingly short once the right symmetry is found,
which is also why a genuinely new symmetry argument, rather than a tighter
constant on an old one, is what makes a paper here land.

A result becomes publishable in this area when it either extends a coverage
guarantee to a setting the exchangeability or fixed-$n$ assumption previously
ruled out, or proves a matching impossibility: that no procedure can achieve
a stated coverage under a stated relaxation. Both kinds of result are prized
because the applied demand for "valid intervals under conditions that break
the classical theory" is large and the assumptions doing the work are easy to
state precisely, which makes a clean counterexample or a clean extension
equally legible to reviewers.

## In modern machine learning

The classical object here is the interval built by inverting a pivot around
a population parameter. In machine learning, the object it became is a
calibrated set built by inverting the rank of a conformity score, or a
standard error attached to a benchmark score treated as a sample mean.

**A benchmark score is a sample mean, and it needs a standard error.**
Miller's [Adding error bars to evals](https://arxiv.org/abs/2411.00640)
(2024) treats each question in an evaluation set as drawn from a
super-population of possible questions, derives a standard error for the
resulting score that accounts for question-level clustering, and shows that
the clustered standard error can run up to three times larger than a naive
calculation that ignores it. Reporting one model's accuracy on a fixed
question set without this is the direct machine learning analogue of
reporting a poll result with no margin of error.

**Conformal methods now calibrate whether a generated claim is trustworthy,
not only whether a number falls in a range.** Mohri and Hashimoto's
[Language models with conformal factuality guarantees](https://arxiv.org/abs/2402.10978)
(2024) progressively removes specific but unsupported details from a
generated answer until the remaining claim meets a user-chosen factuality
guarantee, which is a confidence procedure applied to the content of the
answer rather than to a single scalar. Rubashevskii, Piatrashyn, Nakov, and
Panov's
[Adaptive conformal prediction for improving factuality of generations by large language models](https://arxiv.org/abs/2604.13991)
(2026) extends the calibration to be conditional on the question type, aiming
at coverage that holds within categories of question rather than only on
average across all of them.

## Where to start reading

- Ramdas and Wang, [Hypothesis testing with e-values](https://arxiv.org/abs/2410.23614)
  (2025). The monograph that unifies e-values, confidence sequences, and the
  betting argument behind anytime-valid inference.
- Barber, Candès, Ramdas, and Tibshirani,
  [Conformal prediction beyond exchangeability](https://arxiv.org/abs/2202.13415)
  (2023). How far a conformal guarantee stretches once the data stop being
  exchangeable, and by how much the coverage can slip.
- Lei, G'Sell, Rinaldo, Tibshirani, and Wasserman,
  [Distribution-free predictive inference for regression](https://arxiv.org/abs/1604.04173)
  (2018). The standard reference for split and full conformal prediction, and
  the cleanest place to see the confidence-interval-versus-prediction-interval
  distinction stated precisely.
- Neufeld, Perry, and Witten,
  [Inference conditional on selection: a review](https://arxiv.org/abs/2604.09779)
  (2026). A map of the field's competing repairs for inference after the data
  chose the target.
- Miller, [Adding error bars to evals](https://arxiv.org/abs/2411.00640)
  (2024). How to treat a benchmark score as a sample mean with a standard
  error, and why the paired comparison is usually the right one.
- Mohri and Hashimoto,
  [Language models with conformal factuality guarantees](https://arxiv.org/abs/2402.10978)
  (2024). A worked example of turning a coverage guarantee into a guarantee
  about the truthfulness of generated text.
- Quach, Fisch, Schuster, Yala, Sohn, Jaakkola, and Barzilay,
  [Conformal language modeling](https://arxiv.org/abs/2306.10193) (2023). What
  a prediction set looks like when the object being predicted is an
  open-ended piece of text.
