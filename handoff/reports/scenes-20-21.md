# Scenes 20–21

Author pass on counts and categories, and on many tests at once. No commit, no upload, no pod. The unstaged deletion of `lectures/scenes-drafts/20-counts-and-categories/school.py` was left as it was.

## Files changed

- `lectures/scenes/20-counts-and-categories/school.py`
- `lectures/scenes/20-counts-and-categories/undergrad.py`
- `lectures/scenes/20-counts-and-categories/postgrad.py`
- `lectures/scenes/21-many-tests-at-once/school.py`

Reviewed and left as they stood: `lectures/scenes/21-many-tests-at-once/undergrad.py` and `postgrad.py`.

## Number corrections

Chapter 20 school was recomputed with scipy. The die arithmetic was already exact: counts 6, 13, 11, 7, 15, 8 against an expected count of 10 give contributions 1.6, 0.9, 0.1, 0.9, 2.5, 0.4, total 6.4, on 5 degrees of freedom. The 5% cutoff is 11.07. `chi2.sf(6.4, 5)` is 0.269, which the narration calls about 27 times in 100. A seed-2001 run of 3000 fair dice puts 26.6% of totals at or above 6.4. The spoken 27 is that chi-square probability.

The stream table was the mismatch. The unrounded Pearson statistic is 11.142. The chapter rounds each cell to two decimals and then adds: 3.33, 3.33, 0.19, 0.19, 2.05, 2.05, which is 11.14. The slide and the narration already said 11.14. The module note had called that same total 11.142. The note now records both, and the slide, the cutoff 5.99, and the spoken figures are formatted from that one rounding. Expected counts stay 30, 30, 32.5, 32.5, 27.5, 27.5.

Chapter 20 undergrad states the same rounded total. The p-value line is now `e` to the minus half of that displayed 11.14, which is 5.57, about 0.0038. The exact tail `chi2.sf(11.142, 2)` is 0.0038 at four decimals, the same as `exp(-11.14/2)`.

Chapter 21 school: the spoken search counts are taken from the same seeded draws the cards draw. Seed 2101 gives 65 of 100 searches with a winner at 0.05, and 104 of 2000 tests below 0.05. The same draws at 0.0025 leave 5 searches. Seed 2124 gives 5 false alarms in 100 single tests. `0.95^20` is 0.358, so the chance of at least one false alarm is 0.642. `1 - (1 - 0.0025)^20` is 0.0488, shown as about 0.049.

## Other fixes

The chapter 20 postgrad slide `score-test` drew its last line after `place()`, so the footer sat below the safe area (y about −4.8 against a floor of −3.6) and the frame preview warned. The footer is now inside the group that `place()` fits. A 480p render of that slide alone finished with no warning, and the line “So X² inherits the score test's local optimality near p₀” is on the frame.

`book_section` ids on all six lectures resolve against the tier’s core headings, including `s-id-k-s-sharper-bound-under-independence` for Šidák. Closing slides use `s-stepping-up`. `python -m py_compile` passes on the edited files.

The kit is unchanged. Chapter 21 undergrad spells Šidák as “sheedock” in a scene-local `say` path, because the frozen pronunciation table has no entry for that name.

## What each lecture animates

- **20 school** (12 sections: title, 10 content slides, closing). Students sort into the six stream-by-gender boxes; die counts grow against the expected line of 10; gaps, then the contribution table, sum to 6.4; 3000 fair-die totals build a histogram under the chi-square density with 5 degrees of freedom; expected counts fill from the margins; cell contributions sum to 11.14 against the cutoff 5.99; two free cells force the other four.
- **20 undergrad** (13 sections). Counts fall into a multinomial; a negative covariance shows up in a scatter of tables; standardised counts land on the plane orthogonal to √p; an estimated Poisson rate costs a degree of freedom; two sampling designs; Fisher’s exact probabilities on the pilot table 4, 1 / 1, 5 (one-sided 31/462 = 0.067); residuals for the school die; the stream table checked at X² = 11.14, p ≈ 0.0038.
- **20 postgrad** (14 sections). Score statistic derived term by term to X²; score slope against likelihood-ratio height on face five (U²/I = 3, G² = 2.68); the O_p(n^(−1/2)) gap; the simplex; hypergeometric reference sets; the log-linear fit of the stream table (G² = 11.32); a sparse table; Chernoff–Lehmann.
- **21 school** (10 sections). Twenty snacks, one highlighted p-value of 0.03; 100 repeats of one true null (5 red); 100 searches of 20 tests (65 winners, then 5 at the Bonferroni level 0.0025); the curve 1 − 0.95^m.
- **21 undergrad** (14 sections). The family-wise error climbing through one half at 14 tests; Bonferroni from Boole’s inequality; the Šidák ratio; Holm’s rising thresholds; Benjamini–Hochberg against a rising line; a 4000-batch comparison; a forking-paths tree; the eight-feature worked example (Bonferroni keeps 3, Holm 4, Benjamini–Hochberg 6).
- **21 postgrad** (14 sections). The leave-one-out step in the Benjamini–Hochberg proof; a simulated false-discovery rate under independence and under equicorrelation; local false-discovery rate and its tail average; Storey’s estimate of the null share; the polyhedral selection event; a knockoff threshold; an empirical null wider than N(0, 1).

## Length

Targets are school 4–6 minutes, undergrad 6–9, postgrad 7–10. Figures below are the encoded `--quality l` videos for the current scene files.

| Lecture | Version | Sections | Length | Warnings |
|---|---|---|---|---|
| 20 school | `011ce0daf72b` | 12 | 5.8 min (348.5 s) | none |
| 20 undergrad | `b4608f94a59b` | 13 | 7.9 min (472.7 s) | none |
| 20 postgrad | `6538d3589a11` | 14 | 8.4 min (502.1 s) | none |
| 21 school | `518ed6c87115` | 10 | 4.8 min (288.2 s) | none |
| 21 undergrad | `09b73106628d` | 14 | 8.2 min (494.1 s) | none |
| 21 postgrad | `3e687f3fca99` | 14 | 8.7 min (524.3 s) | none |

## Renders

Full `--quality l` videos (no `--frames`) for the current scene files. Local Kokoro via `KOKORO_REMOTE_CONFIG=/no/such/remote-tts.json`. The remote voice config was not edited. 480p, no upload. Every section’s last second passed the stillness check. The earlier `--only score-test` preview is not the lecture video; the postgrad row above is the full lecture, and it includes the footer that `place()` now fits.

## Blockers

- Chapter 20 school is 348.5 s (version `011ce0daf72b`), under the 6-minute school cap. Warnings: none.
- No 1080p video and no upload.
