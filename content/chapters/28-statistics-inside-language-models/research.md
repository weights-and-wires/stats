---
tier: research
minutes: 22
sources:
  - "Bachmann and Nagarajan (2024), The pitfalls of next-token prediction"
  - "Miller (2024), Adding error bars to evals"
  - "Singh and colleagues (2025), The leaderboard illusion"
  - "Rafailov and colleagues (2023), Direct preference optimization"
  - "Leviathan, Kalman, and Matias (2022), Fast inference from transformers via speculative decoding"
questions:
  - q: "Why is there no known bound connecting a language model's held-out cross-entropy to its quality on long autoregressive rollouts?"
    a: "Cross-entropy is evaluated under teacher forcing, on the true history at every step, so it measures how well the model fits one-step conditional distributions. Rollout quality depends on the model's behaviour under its own generated history, which can drift into regions the training distribution rarely visited, and errors can compound across steps in a way a per-token average never sees. Bachmann and Nagarajan's minimal planning task shows a model can drive teacher-forced loss to nearly zero while still failing to generate a correct sequence, which demonstrates the gap exists without giving a general bound on its size."
  - q: "What is the winner's curse in an LLM leaderboard, and why is a bias correction for it hard to get adopted?"
    a: "When many candidate model variants are privately tested and only the best-scoring one is reported, that score is a biased overestimate of the variant's performance on fresh data, because it was chosen for scoring well among the many that were tried. Correcting for this bias shrinks the reported score toward the population of all variants tried, which is exactly the flattering headline number a leaderboard is built to sell, so operators and developers have an incentive to prefer the uncorrected, inflated number over a technically correct but less impressive one."
  - q: "How does Bradley-Terry's single-scalar assumption break for a real annotator population, and what would a fix report instead of a single leaderboard number?"
    a: "Bradley-Terry assigns one strength parameter per response and assumes every comparison is a noisy read of the same underlying ordering. Real annotator populations can disagree systematically, for reasons of background, task interpretation, or genuinely different preferences, so a single fitted strength averages over a disagreement rather than describing it. A mixed-membership or annotator-random-effects extension would report a distribution of preference strengths across annotator subpopulations, rather than the one number current leaderboards publish."
  - q: "In what specific sense is GRPO's group-mean baseline an off-policy estimator, and why does the original derivation not account for this?"
    a: "REINFORCE's baseline-subtraction argument needs the baseline to be independent of the sample the current gradient step uses. GRPO estimates the baseline as the mean reward within a sampled group and then takes multiple gradient steps against that same group before resampling. After the first step, the policy being updated differs from the one that generated the group, so the group is no longer an on-policy sample for the current parameters, making the baseline-subtracted estimator an importance-weighted, off-policy quantity whose bias the original single-step derivation never has to confront."
  - q: "Why can a benchmark comparing two models on a handful of reasoning questions produce a ranking that would reverse under a different random seed?"
    a: "A model's pass@1 rate on a small item pool is a sample mean with a sampling distribution of its own, and reasoning benchmarks such as AIME or AMC have few enough items that this sampling variance is large relative to the gap between competitive models. Reported swings of 13 to 15 percentage points across seeds alone on these benchmarks mean that a single run's ranking is not a reliable estimate of which model is better on the underlying task distribution, only of which model happened to draw a better outcome on that run."
---

The framework the postgraduate tier used, exponential families, the
Bradley-Terry likelihood, rejection sampling, conformal guarantees,
hypothesis tests, is not in dispute; each is a transplant of a settled
classical result onto a new object, and the transplant's mechanics check out.
What is open is whether the assumptions those results always needed are true
of the object they were transplanted onto, and in most of the cases below,
the honest answer is that nobody has checked, or has checked and found that
they are not.

## What is settled

Cross-entropy training is maximum likelihood estimation for an autoregressive
factorisation, the softmax layer is a categorical exponential family with the
output probabilities as its mean parameters, and preference-based fine-tuning
is maximum likelihood for a Bradley-Terry model, whether or not a separate
reward network is fit explicitly. Speculative decoding's accept-reject rule
produces an output distributed exactly as the target model, and a benchmark
score is a sample statistic with a computable standard error. None of this
moves with further study; what moves is what these facts are used to justify.

## Open questions

**A bound from likelihood to rollout quality.** Training optimises a
one-step, teacher-forced likelihood, and deployment scores multi-step,
self-conditioned generation. [The pitfalls of next-token prediction](https://arxiv.org/abs/2403.06963)
(Bachmann and Nagarajan, 2024) exhibits a minimal task where near-zero
training loss coexists with generation failure. Nobody has a tight,
non-vacuous bound relating held-out cross-entropy to expected rollout
correctness on tasks with compounding errors, and without one, tracking
validation loss as a stand-in for capability has no stated shelf life.

**The winner's curse on public leaderboards.** [The leaderboard illusion](https://arxiv.org/abs/2504.20879)
(Singh and colleagues, 2025) documents that private testing of many variants,
with only the best reported, distorts a leaderboard exactly as multiple
comparisons without correction distorts any selected estimate.
[A flexible defense against the winner's curse](https://arxiv.org/abs/2411.18569)
(Zrnic and Fithian, 2024) gives a general correction, but a correction that
shrinks the headline number is a correction platform operators have no
commercial reason to adopt, so a mechanism that keeps incentives aligned
while stopping score inflation is unsolved.

**Heterogeneous preferences under a single Bradley-Terry scalar.**
[Beyond Bradley-Terry models](https://arxiv.org/abs/2410.02197) (2024)
argues that a single latent strength per response cannot represent
systematically disagreeing annotator populations or cyclic preferences.
Extending Chatbot Arena's estimator to a mixed-membership or
annotator-random-effects model that reports a preference distribution,
rather than one Elo-like number, is a concrete statistics problem current
leaderboards have not adopted a solution for.

**Bias in the group-relative policy-gradient baseline.** [Group-relative REINFORCE is secretly an off-policy algorithm](https://arxiv.org/abs/2509.24203)
(2026) shows that reusing a sampled group across multiple gradient steps
turns GRPO's control-variate baseline into an importance-weighted, off-policy
estimator. A finite-sample bias-variance decomposition for this baseline,
comparable to what is known for classical leave-one-out baselines in Monte
Carlo estimation, would tell practitioners how large a group size, and how
many reused steps, they can afford before the bias dominates.

**A variance budget for evaluation.** [Adding error bars to evals](https://arxiv.org/abs/2411.00640)
(Miller, 2024) shows clustered standard errors on benchmark scores can run
up to three times the naive calculation, and a [2025 reproducibility study](https://arxiv.org/abs/2504.07086)
finds 13 to 15 percentage point swings across seeds alone on small reasoning
benchmarks. Nobody has published a standardised rule for splitting a fixed
evaluation budget between more test items, more seeds, and more prompt
paraphrases to minimise the variance of a model-ranking decision rather than
of a single score.

## How to think about this

Write down the estimand before naming an estimator. A recurring source of
confusion in this literature is a procedure whose probability limit, cross-
entropy loss, an Elo-style rating, a group-mean-baselined policy gradient, is
quietly different from the quantity a paper's abstract claims to improve;
naming the target first exposes the gap.

Look for the place a classical technique has been reused without its
governing condition being checked. Rejection sampling needs the ratio
$p(x)/q(x)$ to be evaluable and the residual well-defined, and speculative
decoding satisfies both by construction, which is why that transplant is
exact. REINFORCE's baseline needs on-policy samples, and GRPO's repeated
reuse of a group violates it, which is why that transplant is only
approximately valid. The productive move is asking, for any borrowed
technique, which classical regularity condition licensed it and whether the
deployment actually has that condition.

Treat an apparent paradox as a decomposition waiting to be found. The
winner's curse, the benchmark-variance problem, and the exposure-bias gap are
all instances of an identity separating what more data or more compute buys
from what it structurally cannot, in the style of a bias-variance
decomposition. A result becomes publishable here when it either turns an
informal worry into such an identity, or proves a matching lower bound
showing no procedure can do better without an assumption the field is not
willing to make.

## In modern machine learning

**Maximum likelihood became the training loss that scaling laws regress.**
[Scaling laws for neural language models](https://arxiv.org/abs/2001.08361)
(Kaplan and colleagues, 2020) and [Training compute-optimal large language models](https://arxiv.org/abs/2203.15556)
(Hoffmann and colleagues, 2022) fit the expected cross-entropy loss as a
power-law regression in parameters and tokens, the same log-log least
squares of chapter 4, on a scale that revised the field's compute-allocation
practice once the two papers' fitted exponents disagreed.

**The sampling distribution became the error bar nobody was reporting.**
[Adding error bars to evals](https://arxiv.org/abs/2411.00640) (Miller, 2024)
treats benchmark questions as a sample from a super-population and derives
the standard error most leaderboards omit, turning a single accuracy number
back into the statistic, with a margin, that chapter 1 always said it was.

**Bradley-Terry became the reward model, and then the policy itself.**
[Direct preference optimization](https://arxiv.org/abs/2305.18290) (Rafailov
and colleagues, 2023) shows the Bradley-Terry maximum-likelihood solution can
be written as a closed-form function of the policy, and [Chatbot Arena](https://arxiv.org/abs/2403.04132)
(Chiang and colleagues, 2024) runs the same pairwise-comparison likelihood at
the scale of a public leaderboard, replacing sequential Elo updates with a
single maximum-likelihood fit over all recorded votes.

**Rejection sampling became a free lunch at inference time.** [Fast inference from transformers via speculative decoding](https://arxiv.org/abs/2211.17192)
(Leviathan, Kalman, and Matias, 2022) proves the accept-reject rule of
chapter 6's conditioning machinery reproduces the target model's distribution
exactly, giving a two- to three-times speedup with no change to what gets
generated.

## Where to start reading

This book gave you the classical objects: likelihood, the sampling
distribution of a statistic, the exponential family, the paired comparison,
the hypothesis test, and the guarantee that holds regardless of the model
underneath it. What it could not give you is which open problem above will
still be open by the time you finish the papers below, because that depends
on work that has not happened yet.

- Kaplan and colleagues, [Scaling laws for neural language models](https://arxiv.org/abs/2001.08361)
  (2020). The regression that started treating loss as a predictable function
  of scale.
- Hoffmann and colleagues, [Training compute-optimal large language models](https://arxiv.org/abs/2203.15556)
  (2022). The refit that showed how much a scaling-law exponent depends on
  fitting procedure.
- Rafailov and colleagues, [Direct preference optimization](https://arxiv.org/abs/2305.18290)
  (2023). The reparameterisation that collapses reward modelling and policy
  fitting into one maximum-likelihood problem.
- Miller, [Adding error bars to evals](https://arxiv.org/abs/2411.00640)
  (2024). How to treat a benchmark as a sample and report what that implies.
- Singh and colleagues, [The leaderboard illusion](https://arxiv.org/abs/2504.20879)
  (2025). The winner's curse, documented at the scale of a real public
  leaderboard.
- Leviathan, Kalman, and Matias, [Fast inference from transformers via speculative decoding](https://arxiv.org/abs/2211.17192)
  (2022). An exact sampling identity used for speed rather than for
  correctness.
- Bachmann and Nagarajan, [The pitfalls of next-token prediction](https://arxiv.org/abs/2403.06963)
  (2024). The clearest constructed case for why a training likelihood does
  not certify a generation.
- Xie, Raghunathan, Liang, and Ma, [An explanation of in-context learning as implicit Bayesian inference](https://arxiv.org/abs/2111.02080)
  (2021). Chapter 17's posterior updating, argued to be what a prompt does to
  a pretrained model.
