---
tier: research
minutes: 18
sources:
  - "Chernozhukov, Chetverikov, and Kato (2017), Central limit theorems and bootstrap in high dimensions"
  - "Ross (2011), Fundamentals of Stein's method"
  - "Howard, Ramdas, McAuliffe, and Sekhon (2021), Time-uniform, nonparametric, nonasymptotic confidence sequences"
  - "Nagarajan and Kolter (2019), Uniform convergence may be unable to explain generalization in deep learning"
  - "Miller (2024), Adding error bars to evals"
questions:
  - q: "A benchmark reports the average score across a fixed number of items, and a second benchmark reports averages across ten related metrics at once. Why does the second case need more than the ordinary central limit theorem?"
    a: "The ordinary central limit theorem describes a single average converging to a single normal distribution. Ten metrics computed on the same data give a vector of correlated averages, and a claim like 'the whole vector lands inside this box' is a statement about a hyperrectangle in ten dimensions, not a single interval. Chernozhukov, Chetverikov, and Kato's high-dimensional central limit theorem shows that a Gaussian approximation to such hyperrectangle probabilities stays accurate even when the number of coordinates is much larger than the sample size, provided a bootstrap or plug-in covariance estimate is used to calibrate it, which is what makes a joint confidence statement across many metrics tractable at all."
  - q: "What does Stein's method give you that a moment-generating-function or characteristic-function proof of the central limit theorem does not?"
    a: "The classical proofs establish convergence in the limit but do not, by themselves, hand you a rate or extend cleanly to dependent data. Stein's method works by finding an operator that characterizes the normal distribution and bounding how far a statistic is from satisfying that characterization, which produces an explicit non-asymptotic distance to normality and adapts to sums with local dependence, such as terms sharing a small neighborhood structure, where a product-of-transforms argument has no natural analogue. It is a proof technique organized around rates and dependence from the start, rather than one adapted after the fact to produce them."
  - q: "Why can't a benchmark's per-item accuracy simply borrow the confidence interval from the central limit theorem when the evaluator wants to keep adding test items indefinitely and stop whenever the estimate looks precise enough?"
    a: "A confidence interval built from the central limit theorem is valid for one fixed, pre-chosen sample size; checking it repeatedly and stopping the first time it looks favorable inflates the true error rate, because you are implicitly running many tests and reporting the lucky one. Time-uniform confidence sequences, built from nonnegative supermartingales rather than a fixed-$n$ limit, stay valid at every sample size simultaneously, so an evaluator can look at the running estimate after every new item and stop whenever it wants without paying a hidden multiple-testing cost."
  - q: "Uniform-convergence generalization bounds are built from the same concentration-of-averages idea as the law of large numbers. What did Nagarajan and Kolter show is wrong with applying that idea to deep networks?"
    a: "A uniform-convergence bound controls the gap between training and test performance by bounding how much the worst-case function in a hypothesis class can overfit, using a concentration argument that plays the same role the law of large numbers plays for a single average. Nagarajan and Kolter construct heavily overparameterized networks, trained by gradient descent, whose true generalization gap shrinks as training data grows while every known uniform-convergence bound for that same setting stays flat or grows, so the bound becomes vacuous exactly where the phenomenon needs explaining. The concentration argument this chapter's machinery rests on is not automatically the right tool once the function class is as rich as a deep network's."
---

Nothing in this chapter's core claims is contested: the sample mean of an
i.i.d. sequence with finite mean converges almost surely to that mean, and
with finite variance its rescaled fluctuations converge to a normal
distribution at a known rate. What stays open is what happens once you leave
the setting the classical theorems were built for: many correlated averages
computed at once rather than one, data arriving forever rather than up to a
fixed $n$, and a machine learning theory that has borrowed this chapter's
concentration intuition for a job it was not built to do.

## What is settled

An i.i.d. sample with finite mean satisfies the strong law: $\bar X_n \to
\mu$ almost surely. With finite variance, the central limit theorem gives
$\sqrt n(\bar X_n - \mu)/\sigma \xrightarrow{d} N(0,1)$, the Lindeberg
condition pins down exactly how far this extends to sums of unlike
independent terms, and the Berry-Esseen bound gives the $O(n^{-1/2})$ rate
explicitly, in terms of the population's third moment. The delta method
carries any of this through a smooth transformation, at first or second
order depending on whether the derivative vanishes. None of that machinery
is where a PhD student should expect to find new results.

## Open questions

**How far does the Gaussian approximation reach as dimension grows with
$n$?** Chernozhukov, Chetverikov, and Kato's
[central limit theorem and bootstrap in high dimensions](https://arxiv.org/abs/1412.3661)
(2014) shows that the probability a sum of independent random vectors lands
in a hyperrectangle is well approximated by the corresponding Gaussian
probability even when the dimension is exponentially larger than the sample
size, with no restriction on how the coordinates correlate. What the sharpest
achievable approximation error looks like once the coordinates are only
weakly dependent, rather than drawn independently, stays open, and that is
precisely the regime that arises when the "coordinates" are computed from
overlapping or shared data.

**What proof technique gives a rate under dependence that a
characteristic-function argument cannot reach?** Stein's method, surveyed in
Ross's [Fundamentals of Stein's method](https://arxiv.org/abs/1109.1880)
(2011), replaces the product-of-transforms argument with an operator
characterizing the normal distribution directly, which extends to sums with
local dependence structure, such as a dependency graph or an exchangeable
pair, where no natural factorization exists. Extending sharp Stein's-method
bounds to the graph- and attention-like dependency structures common in
modern models, where the "neighborhood" of one term is large and
overlapping rather than small and local, is an active target.

**What replaces a fixed-$n$ confidence interval when the sample size is not
fixed in advance?** Howard, Ramdas, McAuliffe, and Sekhon's
[time-uniform, nonparametric, nonasymptotic confidence sequences](https://arxiv.org/abs/1810.08240)
(2021) build intervals from nonnegative supermartingales that stay valid at
every sample size simultaneously, rather than at one $n$ chosen in advance.
Getting a confidence sequence whose width shrinks at the same $O(n^{-1/2})$
rate this chapter's Berry-Esseen bound gives for a fixed $n$, without paying
a real cost for the added flexibility of looking whenever you want, remains
only partly resolved outside the sub-Gaussian and bounded cases.

**Does the concentration argument behind a generalization bound apply to an
overparameterized model at all?** Nagarajan and Kolter's
[uniform convergence may be unable to explain generalization in deep
learning](https://arxiv.org/abs/1902.04742) (2019) constructs networks
whose measured generalization gap shrinks with more training data while
every known uniform-convergence bound for the same networks stays flat or
grows, meaning the bound is vacuous in the exact regime it is meant to
explain. Whether some other limiting description, not built from uniform
convergence over the whole hypothesis class, can characterize
generalization in this regime is unsettled.

**How much of a benchmark score's apparent precision survives when the test
items are not an independent sample?** Miller's
[adding error bars to evals](https://arxiv.org/abs/2411.00640) (2024) shows
that treating benchmark items as clustered rather than independent can
inflate the honest standard error several times over the naive calculation.
What the right resampling or dependency-aware correction looks like when
items are generated from shared templates, rather than merely clustered by
topic, is still being worked out.

## How to think about this

Every result in this chapter names a specific thing it needs: a moment, an
independence structure, a fixed sample size, a smooth transformation. The
research move is almost always to hold one of those fixed conditions up to
the light and ask what happens when it is the one that fails in the setting
you actually care about, rather than reaching for the theorem as stated and
hoping the gap does not matter.

A good question in this area names the specific classical proof step that
breaks first. The characteristic-function argument for the central limit
theorem needs a product structure that dependence destroys; asking what
still holds when Stein's method replaces that step, rather than asking
whether "some central limit theorem" holds in the abstract, is the
difference between a question with a checkable answer and one without.

Rates matter more here than existence. A theorem that says a quantity
converges is a start; a theorem that says how fast, and how the rate depends
on a measurable feature of the problem such as skewness, dimension, or a
dependency graph's degree, is what a reviewer wants to see, because it is
the version that tells a practitioner when to trust a finite-sample
approximation and when not to.

Counterexamples are the other half of the job. Nagarajan and Kolter's
contribution is a construction, not a new inequality: a specific network and
training procedure where the standard machinery of the field provably fails
to explain an observed phenomenon. A construction that isolates exactly
which assumption a widely used bound depends on, and shows a real regime
where it is violated, retires overclaiming as effectively as a new theorem
proves a claim.

## In modern machine learning

**A vector of evaluation scores is a high-dimensional mean, not several
one-dimensional ones.** When a model is scored on many benchmarks, or many
subpopulations of one benchmark, at once, and the claim of interest is that
it beats a competitor on the whole vector rather than on any single
coordinate, the right object is a joint confidence region for the vector,
not a separate interval per coordinate corrected after the fact. The
classical object here, the central limit theorem for a single mean, becomes
Chernozhukov, Chetverikov, and Kato's high-dimensional central limit theorem
over hyperrectangles, with the bootstrap standing in for the unknown
covariance structure across metrics.

**A single benchmark score is still a sample mean with a standard error, and
the field mostly reports it without one.** Miller's
[adding error bars to evals](https://arxiv.org/abs/2411.00640) treats a
benchmark's items as a sample from a super-population of possible questions,
which makes the sampling distribution of a score computable in the first
place, and shows that ignoring item clustering understates the honest
standard error. When the number of items is small, as it is for several
widely used reasoning benchmarks, the resulting variance is large enough
that a resampling estimate of the sampling distribution is more trustworthy
than a plug-in normal approximation.

**A generalization bound is a concentration inequality wearing a different
name, and it can fail exactly where you need it.** A classical
uniform-convergence bound plays the same role for an entire hypothesis
class that Chebyshev's inequality plays for one average: it controls how far
an empirical quantity can stray from its expectation. Nagarajan and Kolter's
[uniform convergence may be unable to explain generalization in deep
learning](https://arxiv.org/abs/1902.04742) shows this concentration
argument, applied to the enormous hypothesis classes deep networks define,
produces bounds that grow rather than shrink with more data, in a setting
where the actual generalization gap shrinks. The classical object, an
averaging inequality, survived the trip into deep learning theory; whether
it survived as a *useful* tool in that setting did not.

**A confidence interval built for one fixed sample size does not survive
continuous monitoring, and evaluation pipelines rarely stop at a fixed
size.** An automated evaluation harness that keeps sampling test cases and
reports a running accuracy is implicitly running the fixed-$n$ confidence
interval this chapter builds at every step, and stopping whenever the
number looks favorable inflates the error rate the same way an interim
analysis does in a clinical trial. Howard, Ramdas, McAuliffe, and Sekhon's
[time-uniform confidence sequences](https://arxiv.org/abs/1810.08240) are
built exactly for this setting, replacing the fixed-$n$ guarantee with one
that holds at every sample size along the way.

## Where to start reading

- Chernozhukov, Chetverikov, and Kato,
  [central limit theorems and bootstrap in high dimensions](https://arxiv.org/abs/1412.3661)
  (2014). The theorem behind treating a vector of correlated averages as
  approximately Gaussian, even when its dimension dwarfs the sample size.
- Ross, [fundamentals of Stein's method](https://arxiv.org/abs/1109.1880)
  (2011). A graduate-level introduction to proving normal approximation
  through an operator characterization instead of transforms, with explicit
  rates as the payoff.
- Howard, Ramdas, McAuliffe, and Sekhon,
  [time-uniform, nonparametric, nonasymptotic confidence sequences](https://arxiv.org/abs/1810.08240)
  (2021). What a confidence interval becomes once you refuse to fix the
  sample size in advance.
- Nagarajan and Kolter,
  [uniform convergence may be unable to explain generalization in deep
  learning](https://arxiv.org/abs/1902.04742) (2019). A concrete case where
  this chapter's style of concentration argument, exported to deep learning
  theory, gives a vacuous answer.
- Miller, [adding error bars to evals](https://arxiv.org/abs/2411.00640)
  (2024). How to treat a benchmark score as a sample mean, and what
  clustering among test items does to its honest standard error.
- ["A sober look at progress in language model reasoning: pitfalls and paths
  to reproducibility"](https://arxiv.org/abs/2504.07086) (2025). An
  empirical demonstration of how large sampling variance becomes once a
  benchmark has only a few dozen items, the exact regime where a normal
  approximation is least trustworthy.
