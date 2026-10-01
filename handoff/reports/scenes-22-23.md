# Scenes 22–23

Full low-quality videos exist for all six lectures (`KOKORO_REMOTE_CONFIG=/no/such/remote-tts.json python3 lectures/build.py <slug>/<tier> --quality l`). Each `done.json` matches the current scene hash, warnings are empty, and the stillness check passed. No 1080p publish and no upload.

Numbers below were recomputed with numpy/scipy (ANOVA \(F = 23.25\), \(F_{2,9}\) 5% point 4.256; fertiliser hat matrix \(\operatorname{tr} H = 3\), \(h_{ii} = 0.25\); pilot logistic \(e^{0.5} = 1.649\); IRLS from \(\beta = 0\) lands at \((-0.454, 0.908)\)).

## 22 The linear model

| Tier | Length | Slides | Frame preview |
|---|---|---|---|
| School | 4.8 min | 12 | `b7110490cf3c-preview`, no warnings |
| Undergrad | 8.2 min | 14 | `7199f219708a-preview`, no warnings |
| Postgrad | 9.5 min | 14 | `fe6b297e7f51-preview`, no warnings |

`book_section`: school uses `s-the-idea`, `s-the-formulas-you-need`, `s-a-worked-example`, `s-common-mistakes`, `s-stepping-up`. Undergrad uses `s-what-you-already-know`, `s-the-model-in-matrix-form`, `s-least-squares-and-the-normal-equations`, `s-properties-of-the-estimator`, `s-testing-individual-coefficients-and-groups-of-them`, `s-anova-is-regression-on-indicator-variables`, `s-confidence-intervals-and-prediction-intervals`, `s-diagnostics`, `s-assumptions-and-when-they-fail`, `s-a-worked-example`, `s-stepping-up`. Postgrad uses `s-what-you-already-know`, `s-least-squares-as-projection`, `s-distribution-theory-cochran-s-theorem`, `s-the-general-linear-hypothesis`, `s-rank-deficiency-generalised-inverses-and-estimability`, `s-generalised-least-squares`, `s-gauss-markov-proved-and-its-cost`, `s-where-the-conditions-bite`, `s-stepping-up`.

Animated: fertiliser dot plots and between/within gaps, pairwise-test graphs, three normal curves, the \(F_{2,9}\) density with the observed 23.25, the residual-sum-of-squares bowl, residual-pattern panels and a leverage point, the column-space picture, a \(\chi^2_9\) histogram of simulated RSS, and the general-hypothesis projection.

Fixes: school narration was 6.5 min; it is now 4.8 min. The ANOVA line no longer prints \(31.00/1.33 = 23.25\) (the mean square 1.33 is \(12/9\) rounded; \(F = (62/2)/(12/9) = 23.25\)). Undergrad worked example no longer runs off the right edge, and the unbiased-variance notes no longer sit on the next equation. Postgrad hat-matrix notes are inside the placed group.

## 23 Generalised linear models

| Tier | Length | Slides | Frame preview |
|---|---|---|---|
| School | 5.2 min | 12 | `f15cd4478e53-preview`, no warnings |
| Undergrad | 8.6 min | 15 | `a1897d080365-preview`, no warnings |
| Postgrad | 8.2 min | 13 | `871ad5bad771-preview` (unchanged file; prior preview, no warnings) |

`book_section`: school uses `s-the-idea`, `s-the-formulas-you-need`, `s-a-worked-example`, `s-common-mistakes`, `s-stepping-up`. Undergrad uses `s-the-three-pieces-of-a-generalised-linear-model`, `s-logistic-regression-the-likelihood-and-its-score`, `s-poisson-regression-and-the-offset-for-exposure`, `s-the-canonical-link`, `s-fitting-by-iteratively-reweighted-least-squares`, `s-deviance-overdispersion-and-quasi-likelihood`, `s-assumptions-and-when-they-fail`, `s-a-worked-example`, `s-stepping-up`. Postgrad uses `s-what-you-already-know`, `s-the-exponential-dispersion-family`, `s-canonical-links-concavity-and-a-unique-maximum`, `s-fisher-scoring-equals-iteratively-reweighted-least-squares`, `s-asymptotic-inference-wald-score-and-likelihood-ratio`, `s-separation-and-firth-s-correction`, `s-quasi-likelihood-and-generalised-estimating-equations`, `s-where-the-conditions-bite`, `s-stepping-up`.

Animated: a straight line through pass/fail points crossing 1, odds and log-odds number lines, a point walking the log-odds line into the S-curve, the hour-by-hour odds table, a Poisson mean curve, the IRLS loop, separated data whose slope runs off, and the log-likelihood climbing toward 0 without a maximum.

Fixes: school narration was 6.4 min; it is now 5.2 min. Undergrad canonical-link labels no longer overlap (\(y_i-\mu_i\), \(1\) if canonical, \(\mathbf{x}_i\) sit on one row under the chain rule). Postgrad was already inside 7–10 minutes with a clean frame preview, so it was left as written.

## Kit

No kit change. Notes that were positioned after `place()` were the scene bug; they are grouped before `place()` now.

## Low-quality videos

| Lecture | Version | Length | Slides | Status |
|---|---|---|---|---|
| 22 school | `4c09ff97ed18` | 4.8 min (287.4 s) | 12 | rendered, warnings empty |
| 22 undergrad | `c458887ade00` | 8.2 min (493.3 s) | 14 | rendered, warnings empty |
| 22 postgrad | `73ea1348f729` | 9.5 min (572.5 s) | 14 | rendered, warnings empty |
| 23 school | `b9dfa6946b6f` | 5.2 min (309.8 s) | 12 | rendered, warnings empty |
| 23 undergrad | `780ae45fcccf` | 8.6 min (516.3 s) | 15 | rendered, warnings empty |
| 23 postgrad | `0307eb484d40` | 8.3 min (495.3 s) | 13 | rendered, warnings empty |

## Still open

None for these six lectures. High-quality 1080p publish is still for the batch render.
