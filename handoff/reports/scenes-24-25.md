# Scenes 24–25

Frame review of the six lectures, plus layout fixes where a finished frame overlapped. Lengths are narration time from `--frames` runs. A later pass rechecked the slides that had changed and timed chapter 25 postgrad.

## Chapter 24, resampling and rank methods

### School — 5.7 min, 11 slides

`book_section`: `s-the-idea`, `s-the-formulas-you-need`, `s-a-worked-example`, `s-common-mistakes`, `s-stepping-up`.

Animates the six-plant gap, label shuffles, all 20 splits as a dot plot, the p-value floor as group size grows, and a bootstrap of a plant-height median.

Reviewed the current file at 480p frames (`1da3373574e7-preview`, 5.7 min, 11 slides, warnings empty), including the contact sheet. The wording pass is on these frames. Nothing overlaps or clips.

### Undergrad — 8.6 min, 14 slides

`book_section`: `s-the-permutation-test-stated-in-general`, `s-rank-tests`, `s-the-nonparametric-bootstrap`, `s-where-the-bootstrap-fails`, `s-how-many-resamples`, `s-assumptions-and-when-they-fail`, `s-a-worked-example`, `s-stepping-up`.

Animates relabellings, the exact level staircase, ranks, an outlier that moves one rank, the signed-rank sum, plug-in versus bootstrap, three interval recipes, and the atom in the bootstrap of a maximum.

Reviewed `bcb293338cd0-preview`. The jump label on `maximum` was then moved off the step function. Rechecked that slide at 480p (`e9a9fd15087d-preview`, `--frames --quality l --only maximum`). No layout warning. The label sits in open space with an arrow to the atom at 0, clear of the legend. Full-lecture length on that run is still 8.6 min.

### Postgrad — 8.4 min, 13 slides

`book_section`: `s-what-you-already-know`, `s-the-bootstrap-as-a-functional-of-the-empirical-measure`, `s-second-order-accuracy`, `s-randomisation-tests-as-exact-conditional-tests`, `s-efficiency-of-rank-tests`, `s-where-the-conditions-bite`, `s-stepping-up`.

Animates the empirical distribution, one map applied to the sample and the resample, the bootstrap of the maximum, an Edgeworth correction, coverage versus n, the 20 fertiliser assignments, Pitman sample sizes, the Hodges–Lehmann floor, and a Behrens–Fisher permutation failure.

Reviewed `56d2363019bc-preview` (no warnings). After that, the bar labels on `behrens-fisher` were wrapped, and `nominal 0.05` was moved to the right of the dashed line so it no longer sits on a bar. Verified with `python3 lectures/build.py 24-resampling-and-rank-methods/postgrad --quality l --only behrens-fisher --jobs 1` (480p, 45 s, no layout warning). The frame is readable and unclipped.

## Chapter 25, model selection and regularisation

### School — 5.6 min, 11 slides

`book_section`: `s-the-idea`, `s-the-formulas-you-need`, `s-a-worked-example`, `s-common-mistakes`, `s-stepping-up`.

Animates a line against a curve on twelve students, the same fits on unseen students, a held-out test set, training error against test error by polynomial degree, and R² rising while adjusted R² falls.

`23a58a72936c-preview` warned that `the model you want` overlapped the y-axis title `mean squared error`. A first 480p check of `trade-off` still overlapped `misses the pattern` with `the model you want`. Those three phrases now sit in a row under the axes, and the degree-3 marker stops short of the y-axis title. Re-rendered with `--quality l --only trade-off` (version `f12f506ade9c`, 37 s, warnings empty). The frame is clean.

### Undergrad — 8.0 min, 14 slides

`book_section`: `s-expected-prediction-error-decomposed`, `s-why-training-error-is-optimistic`, `s-estimating-test-error-without-a-separate-population`, `s-penalising-complexity-directly`, `s-ridge-regression`, `s-the-lasso`, `s-assumptions-and-when-they-fail`, `s-a-worked-example`, `s-stepping-up`.

Animates the bias–variance split, the optimism gap, k-fold and leave-one-out, AIC against BIC, ridge and lasso paths, and the disc-versus-diamond geometry.

Reviewed `5564127d3abd-preview` (no warnings). Coefficient names on `ridge` and `lasso-path` were then moved into a colour legend beside the plot. Rechecked both slides at 480p (`76f7e6bb7f01-preview`, `--frames --quality l --only ridge,lasso-path`). No layout warnings. The legends are clear of the curves and of the side text. Full-lecture length on that run is still 8.0 min.

### Postgrad — 8.8 min, 14 slides

`book_section`: `s-what-you-already-know`, `s-aic-as-an-estimate-of-predictive-risk`, `s-bic-as-a-laplace-approximation-to-the-marginal-likelihood`, `s-the-consistency-efficiency-trade-off`, `s-cross-validation-as-an-estimator-and-where-it-strains`, `s-ridge-as-a-bayes-estimator`, `s-lasso-theory-the-restricted-eigenvalue-condition-and-the-oracle-inequality`, `s-where-the-conditions-bite`, `s-stepping-up`.

Animates optimism against 2k, a Laplace peak, AIC versus BIC selection rates, nested cross-validation, ridge as a posterior mean, the restricted-eigenvalue cone, an oracle inequality, Shao’s leave-one-out limit, and coverage after selection.

Frame pass at 480p: `86b0852245be-preview`, `--frames --quality l`, 8.8 min (527.6 s), 14 slides, warnings empty. Inside the 7–10 min target. Opened the contact sheet and the crowded frames (`laplace`, `consistency`, `cv-bias`, `restricted-eigenvalue`, `oracle`, `shao`, `post-selection`). Reference labels sit beside the lines, not on the bars. No clip, no text overlap.

## What was verified

- Every `book_section` id on these six files matches a `##` heading in that tier’s core or deep page.
- Scene files parse.
- Numbers stay the ones already recorded in each module docstring. This pass did not change a spoken or printed value.
- Frame images were opened for the crowded slides listed above. The build’s overlap check is what caught the school trade-off warning.

## Renders this pass

Local Docker image `stats-lectures` was already present. Remote TTS was not used (`KOKORO_REMOTE_CONFIG` pointed at a missing file). No 1080p video, no upload, no pod.

| Target | Command | Result |
|---|---|---|
| 25 school `trade-off` | `--quality l --only trade-off` | First run still overlapped. Second run (`f12f506ade9c`) had no warnings. |
| 24 postgrad `behrens-fisher` | `--quality l --only behrens-fisher` | No warnings. |
| 25 postgrad, all slides | `--frames --quality l` | `86b0852245be`, 8.8 min, no warnings. |
| 24 school, all slides | `--frames --quality l` | `1da3373574e7`, 5.7 min, no warnings. |
| 24 undergrad `maximum` | `--frames --quality l --only maximum` | `e9a9fd15087d`, no warnings. Lecture length 8.6 min. |
| 25 undergrad `ridge`, `lasso-path` | `--frames --quality l --only ridge,lasso-path` | `76f7e6bb7f01`, no warnings. Lecture length 8.0 min. |

## Low-quality videos

Full videos, local Kokoro (`KOKORO_REMOTE_CONFIG=/no/such/remote-tts.json`), one lecture at a time. Each version matches the current scene file. Warnings empty. Stillness check passed. No scene file changed for these renders.

| Lecture | Version | Length | Slides | Status |
|---|---|---|---|---|
| 24 school | `1da3373574e7` | 5.7 min (340.5 s) | 11 | rendered |
| 24 undergrad | `e9a9fd15087d` | 8.6 min (517.9 s) | 14 | rendered |
| 24 postgrad | `1fba7539a099` | 8.4 min (505.6 s) | 13 | rendered |
| 25 school | `f12f506ade9c` | 5.6 min (334.9 s) | 11 | rendered |
| 25 undergrad | `76f7e6bb7f01` | 8.0 min (479.1 s) | 14 | rendered |
| 25 postgrad | `86b0852245be` | 8.8 min (527.6 s) | 14 | rendered |

## Still needed

None for these six lectures. High-quality 1080p publish is still for the batch render. The kit did not need a change.
