# Scenes 14 and 15

Frame previews for the six lectures are clean. Full low-quality videos now exist for the current files; see Low-quality video below.

## Files

Edited:

- `lectures/scenes/14-likelihood/undergrad.py`
- `lectures/scenes/15-sufficiency-and-data-reduction/school.py`
- `lectures/scenes/15-sufficiency-and-data-reduction/undergrad.py`
- `lectures/scenes/15-sufficiency-and-data-reduction/postgrad.py`

Not edited. The files on disk match earlier frame previews that reported no layout warnings:

- `lectures/scenes/14-likelihood/school.py` (preview `19d2f308da0f`)
- `lectures/scenes/14-likelihood/postgrad.py` (preview `b5f16c13a557`)

Helpers stay inside those scene files (`voiced` for names the synthesiser misreads, coin discs, and the factor row). The kit was not changed.

## Fixes

- Chapter 15 postgrad, `lehmann-scheffe-proof`: the two captions sat on the same line and overlapped. They are now a separated row above the diagram, and the arrows into φ(T) land at different heights.
- Chapter 15 school, `reorder` and `one-factor-per-toss`: `(1-p)` labels collided after the tosses were sorted, and the closing sentence ran below the safe area. Factors sit on a pitch wide enough for `1-p`, and that sentence is inside the placed group.
- Chapter 15 undergrad, `definition` and `factorisation`: the `1/10` label left the safe area, and the brace captions overlapped. The label is inside the right-hand chart, and the captions are `θ via T only` and `no θ`.
- Chapter 15 undergrad, `worked-conditioning`: highlight boxes around the first toss extended 0.03 past the left safe edge. The boxes are in the group that `place()` fits.
- Chapter 14 undergrad, `information` and `invariance`: curves were built before `place()`, so they did not sit on the axes, and the invariance arrow stopped in the gap. Curves are built after the axes are placed, and the arrow runs from the peak at 0.418 to the peak at 0.647.

## Per scene

Lengths are narration time from the frame preview (the build prints them). Slide counts include the title and the close.

| Scene | Length | Slides | Layout warnings |
|---|---|---|---|
| 14 school | 5.9 min (356 s) | 11 | none on the current file (`19d2f308da0f`) |
| 14 undergrad | 8.2 min (489 s) | 13 | none (`250bb5e4e707`) |
| 14 postgrad | 8.4 min (503 s) | 15 | none on the current file (`b5f16c13a557`) |
| 15 school | 5.5 min (329 s) | 11 | none (`84850f13f344`) |
| 15 undergrad | 7.1 min (424 s) | 13 | none (`4aabfe49c5b7`) |
| 15 postgrad | 9.3 min (560 s) | 15 | none (`e2c9720a4870`) |

`book_section` ids, checked against each tier file:

- 14 school: `s-the-idea`, `s-the-formulas-you-need`, `s-a-worked-example`, `s-common-mistakes`, `s-stepping-up`.
- 14 undergrad: `s-the-likelihood-function`, `s-the-score-and-the-maximum`, `s-three-models-where-the-score-equation-earns-its-keep`, `s-invariance-of-the-maximum-likelihood-estimate`, `s-fisher-information-and-the-spread-of-the-estimate`, `s-assumptions-and-when-they-fail`, `s-a-worked-example`, `s-stepping-up`.
- 14 postgrad: `s-what-you-already-know`, `s-the-score-identity`, `s-consistency-by-a-kullback-leibler-argument`, `s-asymptotic-normality-by-a-taylor-expansion`, `s-where-the-conditions-bite`, `s-stepping-up`.
- 15 school: `s-the-idea`, `s-the-formulas-you-need`, `s-a-worked-example`, `s-common-mistakes`, `s-stepping-up`.
- 15 undergrad: `s-sufficiency-precisely`, `s-the-factorisation-theorem`, `s-minimal-sufficiency`, `s-rao-blackwell-sufficiency-produces-a-better-estimator`, `s-assumptions-and-when-they-fail`, `s-a-worked-example`, `s-stepping-up`.
- 15 postgrad: `s-what-you-already-know`, `s-sufficiency-as-a-sigma-field-statement`, `s-the-factorisation-theorem-proved-in-the-dominated-case`, `s-minimal-sufficiency-by-a-likelihood-ratio-criterion`, `s-completeness-and-the-lehmann-scheff-theorem`, `s-basu-s-theorem`, `s-the-cram-r-rao-lower-bound`, `s-the-likelihood-principle`, `s-where-the-conditions-bite`, `s-stepping-up`.

What the lectures show:

- 14 school: seven heads in ten flips, the likelihood curve and its log, the score equation, Poisson counts, and the 6-in-40 defect example.
- 14 undergrad: likelihood versus density, the score on the clinic counts, normal, exponential, and uniform models, invariance of the peak, Fisher information sharpening from n = 10 to n = 100, and the waiting-time example.
- 14 postgrad: the score identity and its proof, a simulated score, consistency through Kullback-Leibler divergence, the Taylor argument for asymptotic normality, and the boundary, non-identifiable, Neyman-Scott, and sandwich failures.
- 15 school: reordering ten tosses, the shared product p^6(1-p)^4, and the cafe total.
- 15 undergrad: the conditional definition, a fake sample, factorisations, the uniform maximum, minimal sufficiency, Rao-Blackwell, and the first-toss worked example.
- 15 postgrad: the sigma-field definition, the factorisation proof, minimality, completeness and Lehmann-Scheffé, the uniform comparison (simulated variances 0.0330 and 0.0087 against 0.0333 and 0.0083), Basu, Cramér-Rao, and the binomial versus negative-binomial likelihood (p-values 0.073 and 0.033).

## Verification

- Chapter 15 postgrad numbers were recomputed with numpy and scipy: Binomial(12, 1/2) cdf at 3 is 0.0730, Binomial(11, 1/2) cdf at 2 is 0.0327, binomial coefficients 220 and 55, uniform seed 1551 means and variances as in the module docstring, and the Basu correlation on seed 1552 is 0.02.
- `python3 lectures/build.py <slug>/<tier> --quality l --frames` (480p, final frames only) for 15 school, 15 undergrad, 15 postgrad, and 14 undergrad. Each `result.json` has an empty `warnings` list. The fixed frames were opened: Lehmann-Scheffé captions, the reordered coins, the factorisation braces, the conditioning highlights, the information curves on their axis, and the invariance arrow from 0.418 to 0.647.
- 14 school and 14 postgrad were not rendered again. Their current source hashes are the earlier frame previews above, and those `result.json` files also have empty warning lists.

## Low-quality video

Full `--quality l` videos (no `--frames`) for the current scene files. Local Kokoro via `KOKORO_REMOTE_CONFIG=/no/such/remote-tts.json`. The remote voice config was not edited. No layout, safe-area, or stillness failure, so no scene file was changed in this pass. Each `done.json` has an empty `warnings` list, and every section’s last second is still.

| Scene | Version | Length | Slides | Stillness | Warnings |
|---|---|---|---|---|---|
| 14 school | `6bebc9accad2` | 5.9 min (356.8 s) | 11 | passed | none |
| 14 undergrad | `250bb5e4e707` | 8.2 min (489.1 s) | 13 | passed | none |
| 14 postgrad | `f08b51db49d7` | 8.4 min (503.8 s) | 15 | passed | none |
| 15 school | `84850f13f344` | 5.5 min (329.4 s) | 11 | passed | none |
| 15 undergrad | `4aabfe49c5b7` | 7.1 min (423.7 s) | 13 | passed | none |
| 15 postgrad | `e2c9720a4870` | 9.3 min (560.5 s) | 15 | passed | none |

## Open

- No 1080p render, no upload, no pod. Remote Kokoro still returns HTTP 404; these videos used local Kokoro.
