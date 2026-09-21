---
tier: research
minutes: 20
sources:
  - "Wang and Ramdas (2022), False discovery rate control with e-values"
  - "Barber and Candès (2015), Controlling the false discovery rate via knockoffs"
  - "Singh and colleagues (2025), The leaderboard illusion"
  - "Zrnic and Fithian (2024), A flexible defense against the winner's curse"
  - "Open Science Collaboration (2015), Estimating the reproducibility of psychological science"
questions:
  - q: "What does it mean for a statistic to be an e-value, and why does the e-BH procedure control the false discovery rate under any dependence between tests, unlike plain Benjamini-Hochberg?"
    a: "An e-value is a nonnegative statistic whose expectation under the null is at most one, in contrast to a p-value's uniform-under-the-null property. E-values combine safely: averaging or multiplying e-values from correlated or even adversarially dependent sources still yields a valid e-value, because the defining inequality survives averaging by Markov's inequality alone, with no independence or positive-dependence assumption anywhere. The e-BH procedure applies the Benjamini-Hochberg step-up rule to e-values instead of p-values and inherits that robustness directly, while plain BH's guarantee is proved from the joint distribution of p-values under independence or positive regression dependency and can fail once dependence violates those conditions."
  - q: "Why does a public leaderboard that lets developers submit many private variants and disclose only the best one produce a winner's curse, in the technical sense of this chapter?"
    a: "Reporting only the best of many privately tested variants is an implicit selection procedure over an unknown number of hidden comparisons, the same multiplicity the school tier's canteen snacks illustrated at a smaller scale. The reported score is the maximum of many noisy estimates, and the maximum of many noisy estimates is biased upward relative to any single one of the underlying true values, so the winning model's true population performance sits below its leaderboard score, even when no individual test was run dishonestly."
  - q: "The Open Science Collaboration's 2015 project found that 97% of the original studies it attempted to replicate had reported a statistically significant result, but only 36% of the replications did. What does this chapter's machinery say that gap is evidence of?"
    a: "A 97% hit rate among original studies is far higher than any credible base rate of true effects in the underlying research programmes would predict on its own, which is consistent with an uncorrected search across many analytic choices per study, the garden of forking paths, rather than each published result being an honest single test. A 36% replication rate is closer to what an uncorrected multiple-comparisons process, followed by publication bias toward the significant outcome, would be expected to produce."
  - q: "Why can Benjamini-Yekutieli's arbitrary-dependence correction be the wrong tool even when its guarantee is exactly what a problem needs?"
    a: "Benjamini-Yekutieli buys validity under any dependence structure by dividing the effective budget by roughly $\\ln m$, and that correction is a worst-case price paid regardless of how mild the actual dependence turns out to be, so it can discard almost all the power a milder, correctly identified dependence structure would have preserved. An e-value-based procedure pays no fixed tax of that kind and can be more powerful in practice, though it typically costs power relative to plain Benjamini-Hochberg specifically in the cases where BH's own independence or positive-dependence assumption actually held."
---

The machinery of the previous tier is not in dispute. Bonferroni and Holm
control the family-wise error rate under any dependence, Benjamini-Hochberg
controls the false discovery rate under independence or positive regression
dependency, and the knockoff filter does the same for variable selection in
finite samples. What is open is what happens once dependence is neither
independent nor positively structured, once the hypothesis under test was
chosen by the process that will report it, and once the "test" in question is
an entire public leaderboard rather than a single p-value. All three problems
now sit as much inside machine learning evaluation as inside classical
statistics.

## What is settled

Bonferroni and Holm bound the family-wise error rate at $\alpha$ for any $m$
tests under any dependence, by Boole's inequality alone. Benjamini-Hochberg
bounds the false discovery rate at $(m_0/m)q \le q$ under independence, and the
same bound survives under positive regression dependency by Benjamini and
Yekutieli's extension. The knockoff filter bounds the false discovery rate in
variable selection at any finite sample size, for any design matrix, without
needing to know the noise distribution. None of this is where the open
questions sit.

## Open questions

**FDR control under dependence without a fixed power tax.** Benjamini-
Yekutieli's correction is valid under arbitrary dependence but pays a
$\ln m$ price regardless of how mild the true dependence is.
[Wang and Ramdas (2022)](https://arxiv.org/abs/2009.02824) replace p-values
with e-values, nonnegative statistics with expectation at most one under the
null, and show the resulting e-BH procedure controls the false discovery rate
under arbitrary, unknown dependence with no correction factor at all.
[Ren and Barber (2023)](https://arxiv.org/abs/2205.15461) observe that the
knockoff filter is itself a form of e-BH, which lets them average out the
randomness of repeated knockoff draws while keeping the same guarantee. Open
is how much power e-values give up relative to Benjamini-Hochberg specifically
in the dependence structures where Benjamini-Hochberg's own guarantee already
holds, and whether a procedure can adapt to unknown dependence strength rather
than assuming the worst case throughout.

**Selective inference at scale, and the cost of conditioning.** The polyhedral
lemma gives exact inference for a lasso coefficient conditional on a fixed
penalty, but conditioning can be expensive: an interval built by conditioning
on a rare selection event can be very wide, and the alternative of splitting
or "thinning" the data avoids conditioning by sacrificing sample size instead.
[Neufeld, Perry, and Witten (2026)](https://arxiv.org/abs/2604.09779) organise
the field around this trade-off, comparing conditioning-based methods against
data-splitting and data-thinning alternatives across three running examples.
Which family dominates, and whether the answer depends on the specific
selection problem rather than admitting a general rule, is unresolved.

**The winner's curse in model and hyperparameter selection.** A leaderboard
that lets developers submit many privately tuned variants and disclose only
the best is running an implicit, uncorrected multiple-comparisons procedure,
so the disclosed score is a biased estimate of that model's population
performance. [Singh and colleagues (2025)](https://arxiv.org/abs/2504.20879)
document this happening on Chatbot Arena: a small number of providers test
many variants privately and disclose only the best, and proprietary models
receive disproportionately more comparison data than open-weight ones.
[Zrnic and Fithian (2024)](https://arxiv.org/abs/2411.18569) give a general
"zoom correction" for the winner's curse among cherry-picked candidates, and
[Xu and colleagues (2026)](https://arxiv.org/abs/2605.05973) show that reusing
benchmark items during model tuning breaks even that correction, because the
observed winning score stops estimating performance on fresh data, and
propose a bootstrap-based selection-aware reporting protocol instead. Nobody
has proposed a correction that both platform operators and model developers
would adopt, because a valid correction shrinks the headline number a
leaderboard sells.

**What reforms actually reduced false discoveries, against what became
ritual.** The
[Open Science Collaboration (2015)](https://doi.org/10.1126/science.aac4716)
found that 97% of the original psychology studies it attempted to replicate
had reported significance, against 36% of the replications, and
[Camerer and colleagues (2018)](https://doi.org/10.1038/s41562-018-0399-z)
found a similar gap replicating social science experiments from *Nature* and
*Science*, with replicated effect sizes averaging about half the original. A
decade of reforms followed: preregistration, effect sizes reported alongside
or instead of a significance verdict, multi-lab replication before a finding
counts as established.
[Bogdan (2025)](https://doi.org/10.1177/25152459251323480) tracks published
p-values in psychology from before the crisis to 2024 and finds the share
sitting in the statistically fragile range near the 0.05 threshold fell from
about 32% to about 26%, with that fragility measure predicting replication
success. Whether the measured shift is attributable to specific reforms, or to
a broader change in what gets submitted and accepted, is open.

## How to think about this

A researcher working on multiplicity starts by asking what a false claim would
cost, and lets that answer, rather than convention, pick the error rate to
control: family-wise, false discovery, or an e-value's safe-combination
property, which is neither. The next move is to ask what is actually known
about the dependence between tests, rather than defaulting to independence or
to the worst case. Benjamini-Yekutieli's $\ln m$ tax and an e-value's power
cost are both prices paid for refusing to assume something about dependence
that might, in a specific application, be knowable and mild.

A result becomes publishable in this area in one of two ways: it extends a
known guarantee to a dependence structure, selection mechanism, or sample-size
regime the existing proof does not cover, or it proves a matching lower bound
showing no procedure can do better, retiring a line of attempted improvements
at once. The winner's-curse literature is a clean example of the first kind of
move, extending a correction built for a small number of prespecified
comparisons to the qualitatively different setting of an unbounded, privately
run search over model variants.

Reading an empirical claim in this area means asking, before anything else,
how many comparisons the reported number survived: inside one paper, across a
series of papers reusing the same dataset, or across a subfield's practice of
trying an idea until it works. That question is this chapter's entire content,
asked of the literature itself rather than of a single dataset.

## In modern machine learning

A leaderboard is a family of hypothesis tests wearing different clothes: "is
model $A$ better than the field" repeated once per submitted variant, with the
family-wise or false-discovery correction this chapter builds nowhere in
sight. [Singh and colleagues (2025)](https://arxiv.org/abs/2504.20879) measure
the resulting distortion directly on Chatbot Arena, and
[Zrnic and Fithian (2024)](https://arxiv.org/abs/2411.18569) and
[Xu and colleagues (2026)](https://arxiv.org/abs/2605.05973) build the
correction the school tier's Bonferroni fix would demand, adapted to a search
whose true size nobody discloses.

Reusing benchmark items while tuning a model is the same problem the
postgraduate tier's selective-inference section raised for a lasso
coefficient, at the scale of an entire evaluation set: the observed score
stops estimating performance on unseen data, because the selection, which
checkpoint to submit, which prompt template to use, happened using the same
items the score is computed on.
[Xu and colleagues (2026)](https://arxiv.org/abs/2605.05973) treat this as
adaptive benchmarking rather than a one-off leak, and answer it with a
resampling procedure rather than a fixed correction factor, because the
number and nature of the adaptive queries a tuning run makes is exactly the
kind of unknown, unbounded multiplicity a fixed Bonferroni-style correction
cannot price in advance.

## Where to start reading

- [Benjamini and Hochberg (1995), Controlling the false discovery rate](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x).
  The paper that defined the false discovery rate and the procedure this
  chapter is built around.
- [Barber and Candès (2015), Controlling the false discovery rate via knockoffs](https://arxiv.org/abs/1404.5609).
  Finite-sample false discovery rate control for variable selection, without
  needing the noise distribution.
- [Wang and Ramdas (2022), False discovery rate control with e-values](https://arxiv.org/abs/2009.02824).
  The statistic that lets false discovery rate control survive arbitrary
  dependence with no correction factor.
- [Neufeld, Perry, and Witten (2026), Inference conditional on selection: a review](https://arxiv.org/abs/2604.09779).
  The state of the trade-off between conditioning and data-splitting, organised
  around three worked examples.
- [Singh and colleagues (2025), The leaderboard illusion](https://arxiv.org/abs/2504.20879).
  The winner's curse measured directly on a public LLM leaderboard.
- [Open Science Collaboration (2015), Estimating the reproducibility of psychological science](https://doi.org/10.1126/science.aac4716).
  The study that made the replication crisis a measured fact rather than a
  suspicion.
- [Bogdan (2025), One decade into the replication crisis](https://doi.org/10.1177/25152459251323480).
  Whether the reforms since 2015 changed the numbers, tracked directly.
