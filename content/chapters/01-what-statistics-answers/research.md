---
tier: research
minutes: 14
sources:
  - "Meng (2018), Statistical paradises and paradoxes in big data (I)"
  - "Bradley et al. (2021), Unrepresentative big surveys significantly overestimated US vaccine uptake"
  - "Miller (2024), Adding error bars to evals"
questions:
  - q: "State the identity behind the big data paradox and say which of its three factors a larger sample actually improves."
    a: "Meng decomposes the error of a sample mean as the product of a data defect correlation $\\rho_{R,X}$ between the response indicator and the value, a data quantity term $\\sqrt{(N-n)/n}$, and the population standard deviation $\\sigma$. Increasing $n$ shrinks only the middle factor. The defect correlation is a property of the collection mechanism and does not move, so once $\\rho_{R,X}$ is non-zero the error stops falling at a rate set by the bias rather than by $\\sqrt{n}$."
  - q: "Why does the design-based framework have no direct answer for a web-scraped dataset?"
    a: "Design-based inference derives its validity from known inclusion probabilities $\\pi_i$ that you set by randomising. A scraped corpus has inclusion probabilities that are unknown, that depend on the content itself, and that nobody chose. Without $\\pi_i$ you cannot form a Horvitz-Thompson estimator or any unbiased design-based quantity, so any claim about a wider population has to come from a model of the selection mechanism, which is an assumption rather than a design."
  - q: "An evaluation reports that model A scores 71.2% and model B scores 70.4% on a 400-question benchmark. What does the sampling view of that benchmark tell you?"
    a: "The 400 questions are a sample from a notional super-population of questions the benchmark is meant to represent, so each score carries a standard error of roughly $\\sqrt{p(1-p)/400} \\approx 2.3$ percentage points. A 0.8-point gap sits well inside that noise for an unpaired comparison. Because both models answer the same questions, the right analysis is paired, which removes the question-difficulty variance and can make a small gap detectable, so the paired standard error is the number that decides the claim."
  - q: "Why is estimating a distribution shift harder than estimating a parameter under a fixed model?"
    a: "Under a fixed model you have i.i.d. draws from the distribution you want to learn about, so the empirical measure converges to it. Under shift, your data comes from $P$ and your target is a functional of $Q$, and nothing in a sample from $P$ identifies $Q$ without an assumption linking them, such as covariate shift, label shift, or a bounded divergence. The assumption is untestable from $P$-data alone, so the inference rests on a link you cannot check with the data you have."
---

The framework this chapter set up is not in dispute. Populations, samples,
parameters, estimators, and the bias-variance split are settled to the point of
being taught identically everywhere. What is open is the assumption sitting
underneath all of it, that your data is a probability sample from the
population you are asking about. Almost no large modern dataset satisfies that,
and the question of what inference means when it fails is active on both sides
of the statistics and machine learning divide.

## What is settled

An i.i.d. sample from $F$ makes any statistic a random variable with a
computable sampling distribution, and $\bar X$ is unbiased for $\mu$ with
variance $\sigma^2/n$. Mean squared error splits into variance plus squared
bias, and only the variance term is bought down by sample size. Design-based
inference from a known randomisation is valid without any model of the
population. None of this is where the research is.

## Open questions

**Inference from non-probability samples.** Web-scraped corpora, app telemetry,
and opt-in panels have unknown inclusion probabilities that depend on the
content itself. Quasi-randomisation, superpopulation modelling, and doubly
robust weighting all attempt a repair, and none is assumption-free. The open
question is what can be certified about such an estimate without an external
benchmark to calibrate against, and the honest answer so far is: not much.

**Quantifying the data defect correlation.** Meng's decomposition in
[Statistical paradises and paradoxes in big data (I)](https://doi.org/10.1214/18-AOAS1161SF)
(2018) shows that error factorises into a data defect correlation
$\rho_{R,X}$, a data quantity term, and the population standard deviation. The
decomposition is exact and the defect correlation is not estimable from the
biased sample itself. Bounding or estimating it from partial external
information is open.

**Distribution shift without a link assumption.** Covariate shift and label
shift each identify the target by declaring which part of the joint
distribution is stable. Both assumptions are untestable from source data alone.
What can be said under a bounded-divergence assumption, and how to choose the
divergence, remains unsettled.

**Finite-population inference at scale.** De Finetti's representation requires
an infinite exchangeable sequence. For a finite one the approximation error is
of order $n/N$ when the variables take finitely many values, and of order
$n^2/N$ in general, a rate that cannot be improved. When $n$ and $N$ are both enormous and the sampling fraction is
not negligible, which happens for administrative data, the right asymptotic
regime is a live question.

**What a super-population of benchmark questions is.** Treating an evaluation
set as a sample makes the standard error computable, and nobody can say what
distribution it is a sample from. The construct is useful and its referent is
undefined.

## How to think about this

The research move on this topic is almost always the same: find the assumption
that is doing the load-bearing work, and ask what survives without it.

Start from the estimand rather than the estimator. Write down the functional of
which distribution you want, before naming a procedure. Half the confusion in
applied work comes from an estimator whose probability limit is a quantity
nobody would have chosen as a target.

Then look for a decomposition that separates what data buys from what it does
not. Meng's is the model: an exact identity, with one factor you control by
spending money on sample size and one factor you control only by changing the
collection mechanism. A decomposition like that turns a vague warning into an
arithmetic claim, and it is what made "the more data, the surer we fool
ourselves" into a quantitative statement rather than a slogan.

Look for the cheapest external anchor. A non-probability sample becomes
analysable the moment you can tie it to something with known provenance: a
small probability sample, an administrative total, a benchmark. Much of the
practical literature is about extracting the most from the smallest anchor, and
a result of the form "this much external information suffices" is publishable
when the pure-internal case is hopeless.

A result becomes publishable rather than merely true when it either identifies
something previously thought unidentifiable under a weaker assumption, or
proves that no procedure can do better. Lower bounds are prized here because
the field is crowded with methods, and a statement that no method can succeed
without assumption $A$ retires a whole line of attempts.

## In modern machine learning

Every idea in this chapter reappears in machine learning under different words,
usually without the vocabulary that would make the problem tractable.

**A training corpus is a sample with an undocumented design.** The population a
language model is meant to serve is not the population its training data was
drawn from, and the selection mechanism is a pipeline of crawl filters,
deduplication, and quality classifiers.
[Documenting large webtext corpora](https://arxiv.org/abs/2104.08758) (Dodge and
colleagues, 2021) audits one such pipeline and finds that the filters remove
content associated with particular dialects and groups, which is coverage bias
in the survey sense.
[Datasheets for datasets](https://arxiv.org/abs/1803.09010) (Gebru and
colleagues, 2018) proposes the documentation standard, and it is a sampling
frame description under another name.

**Benchmark scores are estimates with standard errors, and the field mostly
reports them without.**
[Adding error bars to evals](https://arxiv.org/abs/2411.00640) (Miller, 2024)
treats the questions in an evaluation as a sample from a super-population of
questions, which makes the sampling distribution of a benchmark score
computable and a difference between two models testable. The paired analysis
matters: two models answering the same questions share question-difficulty
variance, and an unpaired test throws away the correlation that makes a small
difference detectable.

**The big data paradox has been demonstrated at scale on a question with a
ground truth.**
[Unrepresentative big surveys significantly overestimated US vaccine uptake](https://doi.org/10.1038/s41586-021-04198-4)
(Bradley and colleagues, 2021) shows two surveys, one with roughly 250,000
responses a week, overstating vaccination by 14 to 17 percentage points against
a known administrative benchmark. The confidence intervals were tiny and the
estimates were wrong. If you want a single study to hand someone who believes
scale substitutes for design, it is this one.

**Contamination is a sampling-frame failure with a testing solution.** A
benchmark item that appeared in training breaks the assumption that the
evaluation sample is independent of the fitting procedure.
[PaCoST](https://arxiv.org/abs/2406.18326) (Zhang, Lin, and Wan, 2024) turns
the detection into a paired significance test between an item and a paraphrase
of it, which is the sampling question of this chapter restated as a hypothesis
test.

## Where to start reading

- Meng, [Statistical paradises and paradoxes in big data (I)](https://doi.org/10.1214/18-AOAS1161SF)
  (2018). The decomposition that quantifies why a 1% biased sample can carry
  the information of a random sample of 400.
- Bradley and colleagues, [Unrepresentative big surveys significantly overestimated US vaccine uptake](https://doi.org/10.1038/s41586-021-04198-4)
  (2021). The paradox demonstrated against a ground truth, at scale.
- Miller, [Adding error bars to evals](https://arxiv.org/abs/2411.00640)
  (2024). How to treat a benchmark as a sample, and what to report.
- Gebru and colleagues, [Datasheets for datasets](https://arxiv.org/abs/1803.09010)
  (2018). The documentation standard that a sampling frame description became.
- Dodge and colleagues, [Documenting large webtext corpora](https://arxiv.org/abs/2104.08758)
  (2021). What a real corpus filter does to coverage.
- Zhang, Lin, and Wan, [PaCoST](https://arxiv.org/abs/2406.18326) (2024).
  Contamination detection as a paired test, and a model for turning a sampling
  worry into a testable claim.
