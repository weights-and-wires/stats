---
tier: research
minutes: 18
sources:
  - "Howard, Ramdas, McAuliffe, and Sekhon (2021), Time-uniform, nonparametric, nonasymptotic confidence sequences"
  - "Wasserstein, Schirm, and Lazar (2019), Moving to a World Beyond 'p < 0.05'"
  - "Kirchenbauer, Geiping, Wen, Katz, Miers, and Goldstein (2023), A watermark for large language models"
  - "Carlini, Chien, Nasr, Song, Terzis, and Tramèr (2022), Membership inference attacks from first principles"
  - "Miller (2024), Adding error bars to evals"
questions:
  - q: "Why does a fixed-alpha test invalidated by optional stopping not simply become approximately valid, and what does an e-value fix about it?"
    a: "Under the null, a p-value computed from accumulating data crosses any fixed threshold infinitely often as the sample size grows, with probability one, so a rule that stops the first time p drops below 0.05 drives the true Type I error toward one rather than merely inflating it a little. An e-value is a nonnegative statistic with expectation at most one under the null, and a running product or sum of e-values forms a test martingale whose value stays controlled at every stopping time simultaneously, which is what 'anytime-valid' means: the guarantee holds no matter when, or how, you decide to stop looking."
  - q: "What did the 2019 American Statistical Association editorial ask researchers to stop doing, and what does the decade of evidence since then suggest about whether it worked?"
    a: "Wasserstein, Schirm, and Lazar's editorial asked researchers to stop using the phrase 'statistically significant' altogether, arguing that a bright-line threshold on a p-value invites exactly the kind of binary, overconfident reading this chapter has spent its effort dismantling. A decade-long tracking study of published psychology p-values found the share sitting in the fragile range near the conventional 0.05 threshold fell from about 32% to about 26% between the pre-crisis years and 2024, which is a real but partial shift: the practice moved, but a bright-line habit close to the old threshold persists in a meaningful fraction of the literature."
  - q: "How does watermark detection in language models cast itself as a Neyman-Pearson hypothesis test, and what plays the role of the null distribution?"
    a: "A watermarking scheme biases the model's sampling toward a pseudo-random 'green' list of tokens at each generation step. Detection counts how many green-list tokens appear in a candidate text and compares that count to what an unwatermarked text would show: the null distribution is the count you would expect if the text were generated without the green-list bias, typically close to what a fair, uniform token choice would produce. A high green-token count relative to that null, with a correspondingly small p-value, is the evidence that the text came from the watermarked model rather than from an arbitrary source."
  - q: "Why is a benchmark comparison between two models a paired testing problem rather than an unpaired one, and what goes wrong if you treat it as unpaired?"
    a: "Both models answer the same set of questions, so their scores share question-level difficulty: a question that is hard for one model tends to be hard for the other too, which induces a positive correlation between the two accuracy sequences. An unpaired test, such as comparing two independent proportions, ignores that correlation and folds the shared question-difficulty variance into the standard error of the difference, inflating it. A paired test on the per-question differences removes that shared variance, which is why a paired analysis can detect a real gap between two models that an unpaired analysis, run on the identical scores, reports as statistically indistinguishable from noise."
---

The Neyman-Pearson machinery from the postgraduate tier is not in dispute:
the power function, the size-level distinction, and the exact meaning of a
p-value under a fixed sampling plan are settled mathematics, proved once and
taught identically everywhere. What is unsettled is whether that machinery,
built for a single pre-planned test on a fixed sample, is the right tool for
how testing actually happens now: dashboards that get checked continuously,
benchmark leaderboards that quietly run thousands of implicit comparisons,
and a research culture whose main methodological argument for the past
decade has been about whether the word "significant" should be used at all.

## What is settled

A test with rejection region or test function $\phi$ has a power function
$\beta(\theta) = \mathbb{E}_\theta[\phi(X)]$ that fully describes it, size is
$\sup_{\theta \in \Theta_0}\beta(\theta)$, and a p-value computed under a
correctly specified, fixed sampling plan is exactly $\text{Uniform}(0,1)$
under a continuous null and super-uniform under a discrete one. The exact
duality between a level-$\alpha$ test and a $(1-\alpha)$ confidence interval
holds by construction, not by approximation. None of this moves with more
research; what moves is the range of situations people ask it to cover.

## Open questions

**Testing under continuous monitoring without a fixed stopping time.** A
platform that wants to check an experiment's result every hour, and stop the
moment it looks conclusive, needs a guarantee that holds across every
possible stopping rule at once, not one computed for a single planned
sample size.
[Time-uniform, nonparametric, nonasymptotic confidence sequences](https://arxiv.org/abs/1810.08240)
(Howard, Ramdas, McAuliffe, and Sekhon, 2021) builds such a guarantee from
test martingales, and the open engineering work is extending tight,
practically usable versions of these sequences to the messier settings real
platforms run: adaptive treatment allocation, non-stationary traffic, and
metrics far from the sub-Gaussian tails the sharpest bounds assume.

**Whether retiring the phrase "statistically significant" changed research
practice or only its vocabulary.**
[Moving to a World Beyond 'p < 0.05'](https://doi.org/10.1080/00031305.2019.1583913)
(Wasserstein, Schirm, and Lazar, 2019) is an American Statistical
Association editorial stating plainly that it is time to stop using the
phrase. A decade-long tracking study, cited in the questions above, finds a
real but partial shift in published p-values since then. Whether the
remaining fraction near the old threshold reflects genuine borderline
science or a habit that survived the vocabulary change is open, and
answering it needs tracking beyond p-values alone, into whether
pre-registration, effect-size reporting, and replication rates moved with
the language.

**Unifying repeated model-testing problems under one error budget.**
Watermark detection, membership inference, and training-data contamination
detection are each run, in production, many times over a single model's
lifetime, yet each is typically evaluated as an isolated test with its own
false-positive target rather than as one repeated-testing problem. An
e-process-based framework, of the kind built for continuous monitoring
above, could in principle unify the three, but nobody has connected the
sequential-testing machinery to membership inference or contamination
detection specifically, and doing so is open.

**A mechanism for reporting a leaderboard's winner's curse that leaderboard
operators would actually adopt.** When many model variants are tested
privately and only the best-scoring one is reported, that reported score is
a biased estimate of the model's true population performance, inflated by
the same selection that produced it. A correction shrinks the reported gap
between the top models toward zero, which is the headline number a public
leaderboard is built to sell, so a fix that is statistically sound and
commercially adoptable at the same time has not been found.

## How to think about this

The recurring move in this area is to ask what error rate a procedure
actually controls, under what stopping rule, and whether the number being
reported answers an evidential question or a decision-procedure question,
because a large share of applied disputes trace back to conflating the two.
Framing a test as a bet is often the cleanest way to see this: a test
martingale is a betting strategy against the null that a gambler with no
edge could not expect to grow, and asking "could I have profited from
betting against this null, under any stopping rule I chose along the way?"
is a question with the same answer as "is this test still valid under
optional stopping," stated in a form that is often easier to reason about
directly.

A result becomes publishable in this area less often by proving a new test
is more powerful in the classical sense, and more often by proving a
guarantee survives a condition the classical theory assumed away: unknown
dependence between tests, an adaptively chosen stopping time, or a
population under continuous shift. A companion move is the lower bound: a
proof that no procedure can maintain a stated error rate without a specific
assumption retires an entire family of proposed fixes at once, which is why
lower bounds carry disproportionate weight in a subfield already crowded
with competing corrections.

## In modern machine learning

Hypothesis testing shows up wherever a system needs to decide something
about a specific piece of text or a specific model, under a null that
represents the boring, no-effect case.

**Watermark detection is a one-sided count test against an explicit null.**
[A watermark for large language models](https://arxiv.org/abs/2301.10226)
(Kirchenbauer, Geiping, Wen, Katz, Miers, and Goldstein, 2023) biases
generation toward a pseudo-random green-token list and detects the
watermark by testing whether a candidate text contains more green tokens
than an unwatermarked text plausibly would, reporting an explicit p-value
under that null.

**Membership inference is a likelihood-ratio test, calibrated per
example.**
[Membership inference attacks from first principles](https://arxiv.org/abs/2112.03570)
(Carlini, Chien, Nasr, Song, Terzis, and Tramèr, 2022) reframes the question
"was this example in the training set" as a likelihood-ratio test built
from shadow models, and argues that such attacks should be judged by their
power at low false-positive rates, not by average accuracy, which is the
same size-versus-power distinction this chapter built from the ground up.

**Contamination detection turns a memorisation worry into a paired
significance test.**
[PaCoST](https://arxiv.org/abs/2406.18326) (Zhang, Lin, and Wan, 2024)
builds a paraphrase of each benchmark item and tests whether the model's
confidence gap between the original and the paraphrase is implausibly large
under a null of no memorisation, which is the sampling-and-testing question
of an earlier chapter reappearing as a contamination check.

**Benchmark comparisons between models are paired tests, and treating them
as unpaired understates real differences.**
[Adding error bars to evals](https://arxiv.org/abs/2411.00640) (Miller,
2024) argues for a paired analysis when two models answer the same
question set, because the shared question-level difficulty correlates their
scores, and an unpaired test throws that correlation away as noise instead
of removing it from the standard error.

## Where to start reading

- Howard, Ramdas, McAuliffe, and Sekhon,
  [Time-uniform, nonparametric, nonasymptotic confidence sequences](https://arxiv.org/abs/1810.08240)
  (2021). The confidence-sequence machinery behind "valid at every stopping
  time," and the betting-strategy proof technique behind it.
- Wasserstein, Schirm, and Lazar,
  [Moving to a World Beyond 'p < 0.05'](https://doi.org/10.1080/00031305.2019.1583913)
  (2019). The editorial that asked the field to retire the phrase
  "statistically significant."
- Kirchenbauer, Geiping, Wen, Katz, Miers, and Goldstein,
  [A watermark for large language models](https://arxiv.org/abs/2301.10226)
  (2023). Watermark detection worked through as an explicit one-sided test.
- Carlini, Chien, Nasr, Song, Terzis, and Tramèr,
  [Membership inference attacks from first principles](https://arxiv.org/abs/2112.03570)
  (2022). Why membership inference should be evaluated at low false-positive
  rates, not average accuracy.
- Zhang, Lin, and Wan, [PaCoST](https://arxiv.org/abs/2406.18326) (2024).
  Contamination detection as a paired significance test on paraphrased
  benchmark items.
- Miller, [Adding error bars to evals](https://arxiv.org/abs/2411.00640)
  (2024). The case for a paired test when comparing two models on one
  question set.
