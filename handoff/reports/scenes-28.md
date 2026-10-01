# Chapter 28 scenes

Scripts: `lectures/scenes/28-statistics-inside-language-models/{school,undergrad,postgrad}.py`.

No commit, push, upload, or RunPod use. Local Docker image `stats-lectures:be7097ac70` was already present. Renders used `KOKORO_REMOTE_CONFIG=/nonexistent` so TTS stayed on the local cache.

## Files changed

- `lectures/scenes/28-statistics-inside-language-models/school.py`
- `handoff/reports/scenes-28.md` (this report)

Undergraduate and postgraduate scripts were already on disk and were not edited. Their low-quality content hashes still match those files.

## Main fix

The school low-quality render failed on slide `score-moves`: the question grids drawn after the first one were built before `place()`, so they kept their unscaled size and the final grid crossed the left safe edge (`x -6.56` against `-6.53`). Those grids now `replace()` the fitted grid. Two number-line tick labels on the school lecture were also raised from `SIZE_LABEL - 2` to `SIZE_LABEL`.

## Renders

All three low-quality videos exist, match the current scripts, and report no layout warnings.

| Tier | Version (`--quality l`) | Length | Slides | Warnings |
|---|---|---|---|---|
| School | `a3a2a27d2328` | 5.9 min (353.7 s) | 12 | none |
| Undergrad | `b92affdc5208` | 8.2 min (491.4 s) | 14 | none |
| Postgrad | `b28d588def31` | 8.9 min (533.6 s) | 14 | none |

School frames were also previewed (`cbf635dcd798`, 1080p stills, no warnings) and the score, worked-example, close-scores, and chain frames were inspected. Undergraduate and postgraduate contact sheets and the denser slides (paired scores, assumptions, calibration, DPO, baseline, speculative proof, watermark, GRPO) were inspected from the low-quality slide images.

High-quality 1080p publish is still for the batch render. These local builds were not uploaded.

## School (4–6 min, 9–12 slides)

`book_section`: `s-the-idea`, `s-the-formulas-you-need`, `s-a-worked-example`, `s-common-mistakes`, `s-stepping-up`.

Animated: next-word bars (including a near-zero “banana”), training nudging “mat” up from a flat start, a sentence as a product of conditionals, six draws from a bag of slips, a 150-question grid whose score drops onto a sampling distribution, and two overlapping score margins (61% vs 63% on 100 questions).

Checked numbers, also in the module docstring: `P(good, morning) = 0.5 × 0.6 = 0.30`; `SE = sqrt(0.6 × 0.4 / 150) = 0.04`; SEs for 61% and 63% on 100 questions are 0.0488 and 0.0483. Six draws use `kit.rng(2804)`; the score cloud uses `kit.rng(2816)`.

## Undergrad (6–9 min, 11–15 slides)

`book_section`: `s-what-you-already-know`, `s-training-as-maximum-likelihood`, `s-reshaping-the-distribution-before-drawing-from-it`, `s-scaling-laws-as-regression`, `s-calibration`, `s-benchmark-scores-as-estimates`, `s-assumptions-and-when-they-fail`, `s-a-worked-example`, `s-stepping-up`.

Animated: the cost curve `−log p`, temperature reshaping a softmax, a top-p cutoff and renormalisation, a log-log scaling fit that bends away past the fitted range, a reliability diagram, and a paired versus unpaired comparison of two models.

Checked: logits `(2, 1, 0.5, 0, −1)` give softmax masses `(0.563, 0.207, 0.126, 0.076, 0.028)` at τ = 1, `(0.829, 0.112, 0.041, 0.015, 0.002)` at 0.5, and `(0.375, 0.227, 0.177, 0.138, 0.084)` at 2. Worked passage: mean loss 0.860 nats, perplexity 2.36. Unpaired SE of the 0.05 gap is 0.0483 (about 1 SE); paired SE is 0.0253 (about 2 SE). Simulations use `kit.rng(2811)` and `kit.rng(2812)`.

Two y-tick labels on the scaling plot use `SIZE_LABEL - 2` so they clear the axis. The layout check did not flag them.

## Postgrad (7–10 min, 11–15 slides)

`book_section`: `s-what-you-already-know`, `s-the-softmax-layer-as-an-exponential-family`, `s-preference-learning-as-bradley-terry`, `s-variance-reduction-in-policy-gradient-estimators`, `s-speculative-decoding-as-an-exact-rejection-sampling-identity`, `s-conformal-prediction-applied-to-generated-outputs`, `s-watermark-detection-as-a-hypothesis-test`, `s-where-the-conditions-bite`, `s-stepping-up`.

Animated: softmax as the mean of the log-partition, a Bradley–Terry curve through σ(1) = 0.731, a baseline collapsing the spread of a policy-gradient estimate, speculative decoding’s accept-and-repair identity (3000 draws land on the target), conformal ranks, a one-sided watermark test, and the GRPO group-mean shrinkage.

Checked: softmax of `(2, 1, 0, −1)` is `(0.644, 0.237, 0.087, 0.032)`. Conformal: `k = ceil(20 × 0.9) = 18`, rank coverage `18/20 = 0.9` (simulation 0.899). Watermark: `z = 4.90`; normal tail `4.8×10⁻⁷`, exact binomial tail `2.2×10⁻⁶`. Pooled preference 0.58 has logit 0.323 against `log 9 = 2.197` inside each annotator group. Simulations use `kit.rng(2821)` through `kit.rng(2824)`.

Greek letters and short names (π, θ, γ, DPO, GRPO, RLHF) go through a scene-local `say=` rewrite. The kit pronunciation table was not changed. Two y-tick labels on the Bradley–Terry plot use `SIZE_LABEL - 2`, same as the undergraduate scaling ticks.

## Re-check

The three low-quality builds were hashed again against the current scripts. School `a3a2a27d2328`, undergrad `b92affdc5208`, and postgrad `b28d588def31` still match, each with `done.json`, `lecture.mp4`, and an empty warnings list. They were not re-rendered.

## Remaining blockers

None for a later 1080p render of these three lectures. The 2px tick labels above are the only checklist exception, and both slides already passed the strict layout check.
