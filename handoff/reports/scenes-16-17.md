# Scenes 16–17

Author pass for confidence intervals and the Bayesian account. Chapter 16 lengths below are the timeline from `python3 lectures/build.py <slug>/<tier> --frames`, and chapter 16 also has a full `--quality l` video. Chapter 17 now has a full `--quality l` video for each tier; those lengths are the encoded videos. No 1080p video, no upload, no RunPod.

The configured remote voice returned HTTP 404. These previews set `KOKORO_REMOTE_CONFIG` to a missing path so synthesis used Kokoro inside the existing `stats-lectures` image. Cached sentences were reused. The remote config file was not edited.

`kit.axes` draws its axes through the origin when 0 lies inside a range, so a parameter that can be negative gets a y-axis through the middle of the plot. Both postgraduate files define their own `framed_axes` helper and use it for those plots. Nothing in `lectures/kit/` was changed, and no other chapter imports the helper.

## 16-confidence-intervals/school

- Length: 5.8 min. Slides: 12 (title, 10, closing). Layout warnings: none.
- `book_section`: `s-the-idea`, `s-the-formulas-you-need`, `s-a-worked-example`, `s-common-mistakes`, `s-stepping-up`.
- Animated: sample averages jittering around 38 minutes, a 95% interval on a number line, 50 repeated intervals with misses in red, the z critical values on a normal curve, the margin shrinking from ±2 minutes to ±0.5, and z versus t for n = 10.
- Verified: previous frames had no layout warnings. This pass rewrote the clipped caption on the range slide and shortened two narration sentences that had put the lecture at 6.05 min. Fresh `--frames` preview `6dadc7cde549`: 5.8 min, no warnings.
- Numbers in the module docstring (courier n = 49, poll 120/200, t with 9 df).

## 16-confidence-intervals/undergrad

- Length: 8.3 min. Slides: 14. Layout warnings: none.
- `book_section`: `s-pivotal-quantities-the-general-recipe`, `s-the-mean-known-and-unknown-variance`, `s-a-proportion-and-where-it-breaks`, `s-the-variance-an-asymmetric-interval`, `s-confidence-sets-and-tests-are-the-same-statement-inverted`, `s-assumptions-and-when-they-fail`, `s-a-worked-example`, `s-stepping-up`.
- Animated: a pivot standardising a normal curve, 100 repeated intervals, Wald versus Wilson coverage across p, the Wald interval crossing below 0, and the chi-square interval for a variance flipping its cutoffs.
- Verified: full frames from the previous pass had no warnings except that the Wald coverage curve was clipped at 0.5 while the caption said it left the chart. The y-axis now runs from 0 to 1, so the drop to about 0.10 at the edges is on the slide. `--frames --only wald-coverage` preview `3e8292befc0a`: no warnings. Timeline still 8.3 min.

## 16-confidence-intervals/postgrad

- Length: 8.6 min. Slides: 13. Layout warnings: none.
- `book_section`: `s-what-you-already-know`, `s-confidence-sets-as-inverted-acceptance-regions`, `s-optimality-uniformly-most-accurate-sets`, `s-pivots-from-group-structure`, `s-exact-versus-asymptotic-coverage`, `s-credible-sets-are-not-confidence-sets`, `s-fiducial-inference-and-confidence-distributions`, `s-where-the-conditions-bite`, `s-stepping-up`.
- Animated: the acceptance belt read downwards at x = 1.2, false-coverage curves for two lower bounds, a location density sliding while the pivot stays put, exact Wald coverage oscillating from n = 10 to 150, a confidence distribution whose quantile interval moves from 95% to 90%, and Laplace coverage of the chi-square interval settling near 0.785.
- Verified: the earlier preview died mid-lecture. Full `--frames` preview `c93b7e2a819b`: 8.6 min, no warnings. The 90% readout on the confidence-distribution slide sat on the curve; it now sits above the axes. Recheck `--frames --only confidence-distribution` preview `a07a2ef4956a`: no warnings. `framed_axes` is local to this file.

## 17-the-bayesian-account/school

- Length: 5.4 min (325.7 s). Slides: 12. Layout warnings: none. Not edited in this pass.
- `book_section`: `s-the-idea`, `s-the-formulas-you-need`, `s-a-worked-example`, `s-common-mistakes`, `s-stepping-up`.
- Animated: ten coin tosses, prior and posterior bars for θ in {0.3, 0.5, 0.7}, the likelihood of 8 heads, the product table becoming the posterior, and two priors on a θ = 0.7 coin both settling on 0.7 after 100 tosses.
- Verified: preview `d3b3d09a1925` from the previous pass (325 s, no warnings). Frames were read: the worked table matches the tier (likelihoods 0.00145, 0.04395, 0.23347; posterior about 0.4%, 27.2%, 72.3%; mean about 0.64). Full `--quality l` video `996b8bd00f2d`: 5.4 min, 854×480, no layout or stillness warning.

## 17-the-bayesian-account/undergrad

- Length: 8.3 min (496.8 s). Slides: 14. Layout warnings: none.
- `book_section`: `s-bayes-theorem-for-a-continuous-parameter`, `s-conjugate-families`, `s-point-estimates-from-the-posterior`, `s-credible-intervals-against-confidence-intervals`, `s-how-much-the-prior-matters-as-n-grows`, `s-improper-priors`, `s-assumptions-and-when-they-fail`, `s-a-worked-example`, `s-stepping-up`.
- Animated: beta-binomial, normal-normal, and gamma-Poisson updates; mean, median, and mode on a skewed beta; 12 confidence intervals beside one posterior credible interval; the prior weight falling from 0.80 at n = 1 to 0.04 at n = 100; a flat prior producing a normal posterior.
- Verified: the previous preview stopped after clipping `n = 100` off the prior-weight slide. The readout is now reserved inside the placed group and scaled with it, and the bar uses the frame's width after `place()`. Full `--frames` preview `b5758c085e1f`: 8.3 min, no warnings. The final frame shows `n = 100 : 0.04` inside the safe area, and the call-centre slide shows Beta(49, 11), mean 0.817, credible interval about (0.71, 0.90). Full `--quality l` video `6568d5951357`: 8.3 min, no layout or stillness warning.

## 17-the-bayesian-account/postgrad

- Length: 8.0 min (479.6 s). Slides: 13. Layout warnings: none.
- `book_section`: `s-what-you-already-know`, `s-bayes-estimators-and-bayes-risk`, `s-admissibility-and-the-uniqueness-argument`, `s-the-stein-phenomenon`, `s-bernstein-von-mises`, `s-objective-priors-and-jeffreys-prior`, `s-where-the-conditions-bite`, `s-stepping-up`.
- Animated: risk curves of X, X + 0.5, and X/2; ten coordinates shrinking toward 0 (squared error about 13.0 to 6.0, factor about 0.76); the James-Stein risk curve for p = 10; beta posteriors approaching the normal limit; Jeffreys' Beta(1/2, 1/2) prior.
- Verified: the previous preview failed because `Jeffreys' prior is` matched two sentences, and the Bayes-risk table ran off the bottom of the frame. The cue is now `Jeffreys' prior is proportional`, and the derivation, captions, and table are one placed group. Full `--frames` preview `e7713e8f2dc3`: 8.0 min, no warnings. `framed_axes` is local to this file (admissibility plot). Full `--quality l` video `c876a8a62113`: 8.0 min, no layout or stillness warning.

## Low-quality video (chapter 16 only)

Full `--quality l` videos (no `--frames`) for the current chapter 16 scene files. Local Kokoro via `KOKORO_REMOTE_CONFIG=/no/such/remote-tts.json`. The remote voice config was not edited. No layout, safe-area, or stillness failure, so no scene file was changed in this pass. Each `done.json` has an empty `warnings` list, and every section’s last second is still.

| Lecture | Version | Length | Slides | Stillness | Warnings |
|---|---|---|---|---|---|
| 16 school | `663e47acfdb9` | 5.8 min (348.9 s) | 12 | passed | none |
| 16 undergrad | `c56fd53739ae` | 8.3 min (498.6 s) | 14 | passed | none |
| 16 postgrad | `3684d1e9dc1d` | 8.6 min (517.7 s) | 13 | passed | none |

## Low-quality video (chapter 17)

Full `--quality l` videos (no `--frames`) for the current chapter 17 scene files. Local Kokoro via `KOKORO_REMOTE_CONFIG=/no/such/remote-tts.json`. The remote voice config was not edited. No layout, safe-area, or stillness failure, so no chapter 17 scene file was changed in this pass. Each `done.json` has an empty `warnings` list.

| Lecture | Version | Length | Slides | Stillness | Warnings |
|---|---|---|---|---|---|
| 17 school | `996b8bd00f2d` | 5.4 min (325.7 s) | 12 | passed | none |
| 17 undergrad | `6568d5951357` | 8.3 min (496.8 s) | 14 | passed | none |
| 17 postgrad | `c876a8a62113` | 8.0 min (479.6 s) | 13 | passed | none |

## Still open

- Remote Kokoro is returning 404. A later render that requires new audio will fail until that server answers, or until the render is pointed at local Kokoro the same way these videos were.
- No 1080p video, no upload, no RunPod.
