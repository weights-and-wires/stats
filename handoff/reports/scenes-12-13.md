# Chapters 12 and 13 scenes

Scripts:

- `lectures/scenes/12-large-samples/{school,undergrad,postgrad}.py`
- `lectures/scenes/13-what-makes-an-estimator-good/{school,undergrad,postgrad}.py`

No commit, push, upload, or RunPod use. The previous author had finished 1080p frame previews for chapter 12 (all three tiers) and chapter 13 school, then stopped on a rate limit while chapter 13 undergraduate frames were still compiling. Chapter 13 postgraduate had no preview. This pass finished that undergraduate check and corrected the numbers that did not match the recomputation.

## Files changed

- `lectures/scenes/12-large-samples/undergrad.py` (docstring only)
- `lectures/scenes/13-what-makes-an-estimator-good/school.py`
- `lectures/scenes/13-what-makes-an-estimator-good/undergrad.py`
- `lectures/scenes/13-what-makes-an-estimator-good/postgrad.py`
- `handoff/reports/scenes-12-13.md` (this report)

Chapter 12 school and postgraduate were not edited. The follow-up frame check did not change any scene file: postgraduate had no layout warnings, and the school `32.14` label sits inside the frame. Narration cues in all six files match a single sentence. `book_section` ids resolve against the tier core or deep headings. No banned words in the narration.

## Main fixes

- Chapter 13 undergraduate, consistency table: mean squared error at n = 20 and n = 100 is 0.0975 and 0.0199 (`2(n-1)/n² + 1/n²`). The slide had rounded those to 0.098 and 0.020.
- Chapter 13 undergraduate, MSE trade-off: the legend sat inside the plot, on top of the variance curve. It now sits in the side column with the table. The minimum marker uses the tier colour.
- Chapter 13 undergraduate docstring: `c = 1/9` is `1/(n-1)` and `c = 1/11` is `1/(n+1)`. The old note had written `2/(n-1)` and `2/(n+1)`, which are the mean-squared-error factors, not the constants. The slide still rounds 0.2222, 0.1900, and 0.1818 to 0.222, 0.190, and 0.182, matching the narration.
- Chapter 13 school: the seven commute times sum to 225, so the mean is 225/7 = 32.14. The slide and the narration said 32.1.
- Chapter 13 postgraduate: James–Stein risk at `‖θ‖ = 2` in five dimensions is 3.47, not 3.5. The on-screen line now matches the Poisson-mixture value in the docstring (2.00, 2.52, 3.47, 4.48, 4.86 at norms 0, 1, 2, 4, 8).
- Chapter 12 undergraduate docstring: `P(|X̄ₙ − 1| > 0.25)` at n = 25 is 0.206, not 0.207. The slide computes the probability live and does not hard-code 0.207.

## What was verified

Recomputed with scipy/numpy, and recorded in the module docstrings:

- Chapter 12 school: `SE = 30/√100 = 3`, `Z = 2`, `P(Z > 2) = 0.0228`. Binomial `P(X ≤ 45)` for 100 fair flips is 0.184; continuity correction `Φ((45.5−50)/5) = 0.184`; without it, `Φ(−1) = 0.159`.
- Chapter 12 undergraduate: outside probabilities 0.814, 0.425, 0.206, 0.075, 0.013 at n = 1, 10, 25, 50, 100. Kolmogorov distances for the exponential mean round to 0.159, 0.060, 0.024 at n = 1, 5, 30. Service-rate delta-method SE is 0.0125.
- Chapter 12 postgraduate: exponential third absolute central moment `ρ = 12/e − 2 = 2.415`; Shevtsova factor `0.4748 ρ = 1.146`.
- Chapter 13 school simulations were left as in the docstring (seeds 1301–1303). Median example: sorted fourth value 30; mean 32.14. Bus example: `21.0/8 = 2.625`, `λ̂ = 0.381`.
- Chapter 13 undergraduate: variance ratio 1.564 from `kit.rng(1331)`, shown as 1.56. Divide-by-n simulation (`kit.rng(1332)`) averages 0.996 and 0.797, shown as 1.00 and 0.80 against theory 1 and 0.8. Rainfall: mean 4.233, `σ̂² = 1.456`, `β̂ = 0.344`, `α̂ = 12.31`.
- Chapter 13 postgraduate: Hodges `n × MSE` at 0 is 0.172, 0.0186, 0.00017 (n = 25, 100, 400), with peaks about 3.0, 5.6, 11.4. At n = 100 and θ = 0.25 the exact value is 5.13. Least-favourable binomial risk is 0.01 against a maximum of 0.0156 for `X/n`.

Frame previews already on disk from the previous author (1080p stills, no layout warnings). Lengths are inside the tier ranges. Those hashes are stale wherever this pass edited the file.

| Lecture | Previous preview | Length | Slides | Still matches this pass |
|---|---|---|---|---|
| 12 school | `e3a2554fadc5` | 5.8 min | 11 | yes (file untouched) |
| 12 undergrad | `3a8dd4ae4cc9` | 8.6 min | 14 | video unchanged; docstring only |
| 12 postgrad | `f7a44f6ce6d0` | 8.1 min | 13 | yes (file untouched) |
| 13 school | `03f43bc7b1e2` (480p frames) | 5.6 min | 12 | yes |
| 13 postgrad | `dd167100e28f` (480p frames) | 7.3 min | 13 | yes |

This pass rendered one lecture, at 480p frames only:

`python3 lectures/build.py 13-what-makes-an-estimator-good/undergrad --quality l --frames`

`KOKORO_REMOTE_CONFIG=/nonexistent` (the shared remote Kokoro file returns HTTP 404). A first attempt without that variable failed on TTS. A 1080p frames start was stopped before it rendered.

Result: version `2f207f9c097b`, **7.6 min**, **13 slides**, **no layout warnings**. Inspected `mse-curve` (legend clear of the curves; 1/11 and 1/9 sit under the axis; table 0.222, 0.190, 0.182), `consistency` (0.0975 and 0.0199), `assumptions`, and the gamma rainfall frame (4.233, 1.456, 0.344, 12.31).

A later pass frame-checked the two lectures that were still open, again at 480p with `KOKORO_REMOTE_CONFIG=/nonexistent`:

- `python3 lectures/build.py 13-what-makes-an-estimator-good/postgrad --quality l --frames` → version `dd167100e28f`, **7.3 min**, **13 slides**, **no layout warnings**. Inspected the crossing-risk, James–Stein (the 3.47 line), least-favourable, and Hodges frames. Nothing is clipped.
- `python3 lectures/build.py 13-what-makes-an-estimator-good/school --quality l --frames --only mean-and-median` → version `03f43bc7b1e2`, **5.6 min**, **12 slides**, **no layout warnings**. The `mean-and-median` frame shows `225/7 ≈ 32.14` inside the safe area. The school file was not edited again.

No full low-quality video (`--quality l` without `--frames`) was run. No 1080p publish.

## Chapter 12

School, 4–6 min, 11 slides. `book_section`: `s-the-idea`, `s-the-formulas-you-need`, `s-a-worked-example`, `s-common-mistakes`, `s-stepping-up`.

Animated: a skewed battery-life density, running means of an exponential against a Cauchy path, a sampling histogram becoming bell-shaped, exact gamma laws of the mean at n = 1, 2, and 30 against the normal curve, three skewness panels, a continuity-corrected binomial tail, and the shaded `P(X̄ > 48)`.

Undergrad, 6–9 min, 14 slides. `book_section`: `s-what-you-already-know`, `s-two-ways-to-converge`, `s-the-weak-law-of-large-numbers`, `s-the-central-limit-theorem`, `s-slutsky-s-theorem-and-replacing-sigma-by-s`, `s-the-delta-method`, `s-assumptions-and-when-they-fail`, `s-a-worked-example`, `s-stepping-up`.

Animated: the exponential mean piling into a band, a Chebyshev bound against the exact probability, the exponential CLT closing on φ, three MGF scalings (a = 0.3, 1/2, 0.7), a tangent-line picture of the delta method, and Cauchy means that do not tighten.

Postgrad, 7–10 min, 13 slides. `book_section`: `s-what-you-already-know`, `s-modes-of-convergence`, `s-kolmogorov-s-strong-law-of-large-numbers`, `s-the-lindeberg-feller-central-limit-theorem`, `s-where-the-conditions-bite`, `s-continuous-mapping-and-a-gap-it-closes`, `s-the-delta-method-when-the-derivative-vanishes`, `s-berry-esseen-a-rate-for-the-central-limit-theorem`, `s-stepping-up`.

Animated: the sweeping-interval counterexample, an L¹ spike, five strong-law paths, a dominant-term histogram that stays non-normal, a second-order delta-method chi-square limit, a log-log Berry–Esseen bound against the exact exponential error, and stable-law scaling.

Berry–Esseen on the slide uses the centred third moment `ρ = E|X − μ|³`, matching the current postgrad text.

## Chapter 13

School, 4–6 min, 12 slides. `book_section`: `s-the-idea`, `s-the-formulas-you-need`, `s-a-worked-example`, `s-common-mistakes`, `s-stepping-up`.

Animated: one survey as dots, repeated surveys building two sampling histograms, a steady-but-wrong spike, long-commute histograms where the mean spreads and the median does not, the median recipe on seven numbers, and an exponential fit to the bus gaps.

Undergrad, 6–9 min, 13 slides. `book_section`: `s-what-you-already-know`, `s-bias-variance-and-mean-squared-error`, `s-relative-efficiency-and-the-mean-versus-the-median`, `s-consistency`, `s-why-s-2-divides-by-n-1`, `s-method-of-moments-in-general`, `s-an-example-where-a-biased-estimator-beats-the-unbiased-one`, `s-assumptions-and-when-they-fail`, `s-a-worked-example`, `s-stepping-up`.

Animated: bias and spread on a sampling density, the MSE expansion, mean-versus-median histograms, `W/n` concentrating on σ², the n versus n−1 bar comparison, and the MSE / variance / squared-bias curves in c.

Postgrad, 7–10 min, 13 slides. `book_section`: `s-what-you-already-know`, `s-the-decision-theoretic-frame`, `s-restricting-the-class-or-summarising-the-risk`, `s-bayes-rules-and-minimax-rules`, `s-admissibility-domination-and-a-limit-on-the-sample-mean`, `s-minimaxity`, `s-asymptotic-efficiency`, `s-where-the-conditions-bite`, `s-stepping-up`.

Animated: crossing risk curves for `X`, `0`, and `X/2`, a Bayes shrinkage, the James–Stein risk sitting under the constant risk 5, a least-favourable beta prior, and Hodges' scaled MSE spiking near zero. The 480p frames show these finished, with the James–Stein callout reading 3.47 at norm 2.

## Low-quality video

Full `--quality l` videos (no `--frames`) for the current scene files. Local Kokoro via `KOKORO_REMOTE_CONFIG=/no/such/remote-tts.json`. The remote voice config was not edited. No layout, safe-area, or stillness failure, so no scene file was changed in this pass. Each `done.json` has an empty `warnings` list, and every section’s last second is still (`moving` and slide drift at most 2 blocks).

| Lecture | Version | Length | Slides | Stillness | Warnings |
|---|---|---|---|---|---|
| 12 school | `e2912b2212c1` | 5.8 min (349.3 s) | 11 | passed | none |
| 12 undergrad | `a8e0f277df8b` | 8.6 min (518.3 s) | 14 | passed | none |
| 12 postgrad | `bd8d02321d4c` | 8.1 min (485.4 s) | 13 | passed | none |
| 13 school | `03f43bc7b1e2` | 5.6 min (336.2 s) | 12 | passed | none |
| 13 undergrad | `2f207f9c097b` | 7.6 min (458.1 s) | 13 | passed | none |
| 13 postgrad | `dd167100e28f` | 7.3 min (439.7 s) | 13 | passed | none |

## Remaining blockers

- Remote Kokoro (`lectures/.cache/remote-tts.json`) returns HTTP 404. These videos used local Kokoro. The kit was not edited.
- 1080p publish is still for the batch render.
