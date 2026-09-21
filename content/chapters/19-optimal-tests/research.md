---
tier: research
minutes: 18
sources:
  - "Ingster, Tsybakov, and Verzelen (2010), Detection boundary in sparse regression"
  - "Brennan, Bresler, and Huleihel (2019), Universality of computational lower bounds for submatrix detection"
  - "Ramdas and Wang (2025), Hypothesis testing with e-values"
  - "Carlini et al. (2022), Membership inference attacks from first principles"
questions:
  - q: "In the submatrix detection problem, what does it mean for there to be a gap between the statistical and computational limits, and which one does a polynomial-time algorithm reach?"
    a: "The statistical limit is the smallest signal strength at which any test whatsoever, however expensive to compute, can distinguish the two hypotheses with vanishing error as the problem size grows. The computational limit is the smallest signal strength at which a polynomial-time test can do the same. When these two thresholds differ, the region between them is statistically solvable but believed to require exponential time, and the fastest known polynomial-time algorithms reach only the computational threshold, leaving the gap unclosed except under a hardness assumption such as the planted clique conjecture."
  - q: "How does an e-value replace the Neyman-Pearson likelihood ratio once an experimenter can stop collecting data at a time that depends on the data itself?"
    a: "An e-value is a non-negative statistic whose expectation under the null is at most one, and e-values from successive observations can be multiplied together and still satisfy that bound, which the ordinary likelihood ratio does for a fixed sample size but not automatically across an adaptively chosen stopping time. Ville's inequality then bounds how large the running product can grow before the null is true, so thresholding the product gives a test that stays valid at every stopping time, not only at one fixed in advance. Growth-rate-optimal e-values pick the specific multiplier, for a stated alternative, that makes this running product grow fastest, which is the sequential analogue of the Neyman-Pearson lemma's single best test."
  - q: "Why does a likelihood-ratio-based membership inference attack need to be evaluated at a low false-positive rate rather than by overall accuracy?"
    a: "Membership inference asks whether a specific example was in a model's training set, and the practical harm is a small number of confident, correct guesses about individuals, not a high average accuracy across many uncertain guesses. A per-example calibrated likelihood ratio test can have unremarkable overall accuracy while still identifying a subset of examples with very high confidence and a low false-positive rate, which is the operating point that matters for a privacy claim, and average accuracy hides exactly that subset."
  - q: "The detection boundary literature and the computational lower bound literature both study when a signal can be found in noise. What is the key difference in what each one proves?"
    a: "The detection boundary literature proves what is achievable and what is impossible for any test, computable or not, as a function of the signal's sparsity and strength, drawing the line using information-theoretic arguments alone. The computational lower bound literature instead fixes attention on tests that run in polynomial time and argues, usually by a reduction from a problem such as planted clique that is widely believed to be hard, that no efficient test can reach the statistical boundary. The first result is unconditional; the second is conditional on a computational hardness assumption that hasn't been proved."
---

Optimality here means something precise: given a criterion (most powerful,
uniformly most powerful, unbiased, invariant), a class of tests, and a fixed
sample size, is there a best test, and can you name it. That programme is
closed for the cases this book covers. What stays open is what happens once
any one of those fixed pieces, the class of admissible procedures, the notion
of a fixed sample size, or the assumption that computing the best test is
free, gets relaxed.

## What is settled

The Neyman-Pearson lemma identifies the most powerful test for two exact
hypotheses, and the Karlin-Rubin theorem extends it to a uniformly most
powerful test whenever the family has a monotone likelihood ratio. No
uniformly most powerful test exists for a two-sided alternative in general,
and restricting to unbiased or invariant tests is the standard repair. The
likelihood ratio, Wald, and score statistics share a common chi-square limit
under standard regularity conditions, and that limit fails in a specific,
well-understood way when the null parameter sits on a boundary. None of this
is where the field is spending its effort.

## Open questions

**Optimality under computational constraints.** Neyman-Pearson identifies the
best test without asking whether anything can compute it in reasonable time.
For a range of high-dimensional detection problems, the smallest signal any
test can detect, computable or not, sits strictly below the smallest signal a
polynomial-time test is known to detect, and the gap resists closing.
[Universality of computational lower bounds for submatrix detection](https://arxiv.org/abs/1902.06916)
(Brennan, Bresler, and Huleihel, 2019) proves such a gap for a broad class of
submatrix detection problems by reduction from the planted clique problem,
which is widely believed to be hard but not proved to be. The open question is
how far this style of argument extends: which detection problems carry a real
statistical-computational gap, and which only look that way because nobody
has found the efficient test yet.

**Minimax testing and detection boundaries.** Karlin-Rubin answers "which test
is best" for a single alternative sliding in one direction. A separate line of
work asks the coarser question, "can any test succeed at all," over a whole
class of alternatives too broad for one test to dominate every member.
[Detection boundary in sparse regression](https://arxiv.org/abs/1009.1706)
(Ingster, Tsybakov, and Verzelen, 2010) draws the exact line, as a function of
sparsity and signal strength, above which some test succeeds and below which
every test fails no better than guessing. Pinning down this boundary exactly,
rather than up to a constant, remains open for many structured alternatives
beyond sparse regression, including tests over graphs and over functional
data.

**E-values and growth-rate-optimal betting.** The Neyman-Pearson framework
fixes the sample size before the data arrive. Real experimenters watch data
accumulate and decide when to stop, which invalidates a fixed-$n$ test's
size.
[Hypothesis testing with e-values](https://arxiv.org/abs/2410.23614) (Ramdas
and Wang, 2025) develops the e-value as a replacement unit of evidence: a
non-negative statistic with expectation at most one under the null, that
composes by multiplication across sequential observations and stays valid at
every stopping time. Finding the growth-rate-optimal e-value for a given
alternative is the sequential analogue of the Neyman-Pearson lemma, and doing
so under dependence between data sources, rather than independence, is
unresolved in general.

## How to think about this

The first move a theoretical statistician makes on an optimality question is
to name the criterion before asking whether an optimal procedure exists.
"Best" is never free-standing: it means most powerful at a fixed size, fastest
growth rate for a bet, smallest worst-case risk over a class, or optimal
subject to running in polynomial time, and a result that sounds like a gap in
the theory is often a change of criterion in disguise.

When no test dominates every competitor, the standard next move is to narrow
the competition rather than give up on optimality, exactly as unbiasedness
and invariance did for the two-sided problem. In the current open questions,
the class gets narrowed by a computational budget, by insisting on validity
at every stopping time, or by fixing the class of alternatives precisely
enough that a sharp boundary, rather than a single best test, becomes the
object worth proving.

Proofs in this area lean on reduction arguments: a minimax lower bound reduces
detection to a two-point or multi-point testing problem and bounds how well
any test can separate them, using Kullback-Leibler or total-variation
distance; a computational lower bound reduces a detection problem to another
problem, such as planted clique, that the field already believes is hard, so
the new lower bound inherits an old assumption rather than resting on nothing.
A result becomes publishable when it closes a previously open gap between an
achievable rate and a proven impossibility, or when it proves a new
impossibility that rules out an entire family of procedures at once, since a
field with many competing heuristic detectors values a single argument that
retires all of them together.

## In modern machine learning

The likelihood ratio test is the working tool behind several security and
integrity questions in deployed language models, applied without always
using the name.

**Watermark detection is a one-sided test with a named null.**
[A watermark for large language models](https://arxiv.org/abs/2301.10226)
(Kirchenbauer and colleagues, 2023) biases sampling toward a pseudo-random
list of tokens and reduces detection to a one-sided count of how many of
those tokens appear in a candidate text, exactly the Neyman-Pearson shape
from this chapter's worked examples, with the null being ordinary,
unwatermarked text.

**Membership inference is a calibrated likelihood ratio test.**
[Membership inference attacks from first principles](https://arxiv.org/abs/2112.03570)
(Carlini and colleagues, 2022) reframes the question of whether a specific
example was in a model's training set as a likelihood ratio test calibrated
per example by shadow models, and argues that such attacks should be scored
at low false-positive rates rather than by average accuracy, because the
practical harm is a small set of confident, correct guesses rather than a
high overall hit rate.

**Contamination detection runs a paired significance test.**
[PaCoST](https://arxiv.org/abs/2406.18326) (Zhang, Lin, and Wan, 2024) pairs
each benchmark item with a paraphrase and tests whether the confidence gap
between the two is implausibly large under a null of no memorisation, turning
contamination detection into the same paired-comparison logic a two-sample
test uses.

**Out-of-distribution detection is a distribution-free outlier test.**
[Testing for outliers with conformal p-values](https://arxiv.org/abs/2104.08279)
(Bates, Candès, Lei, Romano, and Sesia, 2023) constructs a p-value for
whether a new input looks like it came from the training distribution at all,
with a false discovery rate guarantee that holds without assuming a
parametric model for what "in-distribution" means, which is the testing
question behind an out-of-distribution detector stated in this chapter's
vocabulary.

## Where to start reading

- Ramdas and Wang, [Hypothesis testing with e-values](https://arxiv.org/abs/2410.23614)
  (2025). The modern replacement for a fixed-$n$ Neyman-Pearson test, built to
  survive optional stopping.
- Ingster, Tsybakov, and Verzelen, [Detection boundary in sparse regression](https://arxiv.org/abs/1009.1706)
  (2010). Where detection is possible at all, sharply, for sparse
  high-dimensional signals.
- Brennan, Bresler, and Huleihel, [Universality of computational lower bounds for submatrix detection](https://arxiv.org/abs/1902.06916)
  (2019). A worked statistical-computational gap, and the reduction technique
  behind proving one.
- Carlini and colleagues, [Membership inference attacks from first principles](https://arxiv.org/abs/2112.03570)
  (2022). The likelihood ratio test applied to a model's training data, and
  why the low-false-positive-rate regime is the one that matters.
- Kirchenbauer and colleagues, [A watermark for large language models](https://arxiv.org/abs/2301.10226)
  (2023). A one-sided test built directly into how a model samples text.
- Zhang, Lin, and Wan, [PaCoST](https://arxiv.org/abs/2406.18326) (2024).
  Contamination detection as a paired significance test.
- Bates, Candès, Lei, Romano, and Sesia, [Testing for outliers with conformal p-values](https://arxiv.org/abs/2104.08279)
  (2023). Out-of-distribution detection with a distribution-free false
  discovery rate guarantee.
