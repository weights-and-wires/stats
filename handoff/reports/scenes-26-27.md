# Scenes 26–27

All six lectures are inside their length bands. Frame previews after the layout fixes report no warnings.

## Lengths

| Lecture | Slides | Length | How measured |
|---|---|---|---|
| 26 school | 11 | 5.2 min | `--quality l` video (`d7d1ebab4155`), no layout warnings |
| 26 undergrad | 14 | 8.7 min | `--quality l --frames` (`772b9fd80426`), no layout warnings |
| 26 postgrad | 13 | 8.2 min | `--quality l --frames` (`07ed5403fa33`), no layout warnings |
| 27 school | 11 | **5.0 min** | `--quality l` video (`5273255179d8`), no layout warnings |
| 27 undergrad | 15 | 8.7 min | `--quality l --frames` (`2bf34d523f75`), no layout warnings |
| 27 postgrad | 14 | **9.0 min** | `--quality l --frames` (`cb5a4aa58350`), no layout warnings |

School target is 4–6 minutes. Undergrad is 6–9. Postgrad is 7–10.

## Chapter 27 school

The previous frames preview was 6.8 minutes. The trim keeps every beat in `school.md`: the four components, the 7-day moving average and the fitted line (a ≈ 200, b ≈ 1), the plastic index of 160, Laspeyres 145.3 and Paasche 142.0, chance variation against an assignable cause, and the worked example (grand mean 501.9, mean range 3, limits 504.09 and 499.71, R-chart limit 6.85). Hour 4's mean, 499.5, is still stated as 0.21 below the lower limit. The tier text says hours 1–4 sit inside; the scene keeps the correction.

Low-quality section times, in seconds: title 4.8, three-records 20.9, components 22.7, smoothing 27.3, index-numbers 25.5, laspeyres-paasche 29.5, chance-or-cause 32.0, xbar-limits 47.4, read-charts 35.1, mistakes 28.9, where-next 26.8.

`book_section` ids: `s-the-idea`, `s-the-formulas-you-need`, `s-a-worked-example`, `s-common-mistakes`, `s-stepping-up`.

## Chapter 26 school

The same frames pass had this lecture at 6.3 minutes, and the combined-rate label `289/350 = 0.83` sat on the confounder sentence. The sentence is above the number lines, and each rate label is inside its row, so `place()` reserves the space. The formulas slide no longer crosses the safe area: the number line is shorter, and the updating combined rate sits under the formula.

Low-quality length is 5.2 minutes, 11 slides, no layout warnings. Beats kept: ice cream and drownings, the confounder, the coin-flip balance (101 treated with 35 frail, 99 controls with 33 frail), control / placebo / blinding, the observational-study picture, the weighted-rate formulas, and the kidney-stone reversal (A 0.93 and 0.73 against B 0.87 and 0.69; combined 0.78 against 0.83).

`book_section` ids: `s-the-idea`, `s-the-formulas-you-need`, `s-a-worked-example`, `s-common-mistakes`, `s-stepping-up`.

## Other tiers

Frame previews after the layout edits, all clean:

- 26 undergrad, 8.7 min. `randomised-sim`: the coin-flip caption and the self-selection caption sit on opposite ends of the axis and no longer overlap.
- 26 postgrad, 8.2 min. `do-operator`: `X = x` stays inside the safe area. `late`: compliers, always-takers, and never-takers are a bar plus a legend.
- 27 undergrad, 8.7 min. `assumptions` no longer crosses the bottom edge. `widening` marks the forecast origin as `t = 39`.
- 27 postgrad, 9.0 min. First preview (`d090e2ab0f10`) warned on three things. `herglotz`: the axis label λ sat on the π tick, and the caption ran below the safe area. The π tick stands alone, and the caption is inside the placed group. `unit-root`: −1.95 and −1.645 sat on each other; they now sit on opposite sides of their lines. The rerun (`cb5a4aa58350`) has no layout warnings.

`book_section` ids for all six files resolve to a `##` heading in that tier's core file.

## What the lectures animate

26 school: two series plus a confounder, a diagram that relabels, a coin-flip sort of 200 patients, densities that narrow, a weight that slides a combined rate, and the kidney-stone rates moving from the midpoint to the weighted rate.

26 undergrad: potential outcomes, a randomisation simulation, bias split into effect and selection, propensity and regression adjustment, a collider, blocking, and the bootcamp stratification (naive gap 15.6, stratified effect 6).

26 postgrad: a structural assignment, `do` cutting an arrow, chains / forks / colliders, backdoor and frontdoor (naive gap 0.52, frontdoor 0.28), an instrument, the Wald ratio, difference-in-differences, and a regression-discontinuity jump.

27 school: three series, components building on one axes, a moving average and a fitted line, an index bar chart, Laspeyres against Paasche, a control chart that crosses its limit, and the worked X-bar and R charts.

27 undergrad: a covariance grid, the variance of a mean under AR(1), a correlogram, AR against MA, differencing, spurious random-walk regression, exponential-smoothing weights, and a forecast band that widens toward variance 6.25.

27 postgrad: projection in L², a spectral picture, Wold, ergodicity, long-run variance, a unit-root path, cointegration, and a CUSUM / SPRT picture.

## Renders

Renderer image `stats-lectures` is installed locally. Two low-quality renders ran, both school, with local Kokoro (`KOKORO_REMOTE_CONFIG` pointed at a missing file, so the RunPod voice was not used):

- `python3 lectures/build.py 27-data-in-time/school --quality l --jobs 1` — ok, 5.0 min.
- `python3 lectures/build.py 26-causal-questions/school --quality l --jobs 1` — first attempt failed because a left shift pushed the formulas outside the safe area. The rerun is ok, 5.2 min.

Frame previews (`--quality l --frames`), local Kokoro, one lecture at a time:

- `27-data-in-time/postgrad` — first pass 9.0 min with three layout warnings; rerun 9.0 min, clean.
- `26-causal-questions/undergrad` — 8.7 min, clean.
- `26-causal-questions/postgrad` — 8.2 min, clean.
- `27-data-in-time/undergrad` — 8.7 min, clean.

No 1080p render. Nothing was uploaded.

## Low-quality videos

School videos were already on disk. Their content hashes still match the current scripts, so they were not re-rendered. The other four were rendered with local Kokoro (`KOKORO_REMOTE_CONFIG=/no/such/remote-tts.json`), one at a time. Warnings empty. Stillness check passed.

| Lecture | Version | Length | Slides | Status |
|---|---|---|---|---|
| 26 school | `d7d1ebab4155` | 5.2 min (314.3 s) | 11 | skipped, hash matches |
| 26 undergrad | `772b9fd80426` | 8.7 min (519.1 s) | 14 | rendered |
| 26 postgrad | `07ed5403fa33` | 8.2 min (491.0 s) | 13 | rendered |
| 27 school | `5273255179d8` | 5.0 min (300.9 s) | 11 | skipped, hash matches |
| 27 undergrad | `2bf34d523f75` | 8.7 min (524.6 s) | 15 | rendered |
| 27 postgrad | `cb5a4aa58350` | 9.0 min (541.5 s) | 14 | rendered |

## Still needed

None for these six lectures. High-quality 1080p publish is still for the batch render.
