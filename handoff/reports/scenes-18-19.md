# Scenes 18–19

Author pass on hypothesis tests and optimal tests. No commit, no upload, no pod.

## Files changed

- `lectures/scenes/18-hypothesis-tests/school.py`
- `lectures/scenes/18-hypothesis-tests/undergrad.py`
- `lectures/scenes/18-hypothesis-tests/postgrad.py` (no edit this pass; already in range)
- `lectures/scenes/19-optimal-tests/school.py`
- `lectures/scenes/19-optimal-tests/undergrad.py`
- `lectures/scenes/19-optimal-tests/postgrad.py`

## Main fixes

- **Cues.** Chapter 18 undergrad still waited on “When the null allows” after that sentence had been rewritten to “For a composite null”. Cue fragments in the trimmed blocks of chapters 19 school and 19 postgrad were updated to the new sentences. A static walk of every `wait_until` / `until` fragment now matches exactly one sentence in its narration block, and none of those waits fall after the sentence has already started (the school opening dot plot was 0.2 s late; its run is 2.2 s).
- **Length.** Estimated video time is narration from the TTS cache (0.36 s/word for sentences not yet cached), plus the 0.35 s tail, plus 1 s of fade and header per content slide. Targets are school 4–6 min, undergrad 6–9, postgrad 7–10.

  | Lecture | Slides | Estimate |
  |---|---|---|
  | 18 school | 11 | 5.8 min |
  | 18 undergrad | 14 | 8.5 min |
  | 18 postgrad | 13 | 8.4 min |
  | 19 school | 11 | 5.4 min (was about 6.2, over the cap) |
  | 19 undergrad | 14 | 8.6 min |
  | 19 postgrad | 13 | 8.1 min (was about 8.9) |

- **Layout from the last chapter 18 preview.** The school tag “the method's group: 72.5” sat past the safe right edge; it is shifted in. Undergrad `t-test` no longer stacks 1.645 and 1.833 on the same baseline. Undergrad `duality` no longer places `(0.94, 2.26)` beside \(\bar d = 1.60\); the interval is in the caption. Sample-space axes (18 undergrad) and the Neyman–Pearson difference plot (19 undergrad) use the scene-local `edge_axes` helper so an axis through an interior origin does not cut the plot. The kit is unchanged.

`book_section` ids resolve against each tier’s core headings, and the closing slide is `s-stepping-up`. `python -m py_compile` passes on all six files.

## What each lecture animates

- **18 school.** Exam-score dot plot, null against alternative, Type I / Type II table, the α–β trade-off, one-tailed against two-tailed critical regions, the p-value tail, and the two worked z examples (z = 2.25, p = 0.0122; two classes z = 1.29).
- **18 undergrad.** Rejection region in the plane, derived critical value, power curves, t against normal, pooled / Welch / paired, sample-size table, test–interval duality, null p-values, practical significance, and the paired worked example (mean 1.60, t = 5.49, interval (0.94, 2.26)). The chapter text’s sum of squares 8.34 is an arithmetic slip; the scene uses the computed 7.64 and says so in the module docstring. The conclusion is unchanged.
- **18 postgrad.** Binomial test function, power, randomised size exactly 0.05 (γ = 0.893), unbiasedness, p-values as random variables, and optional stopping.
- **19 school.** Same 5% budget spent one-sided against two-sided, likelihood ratio as the mean moves, power 0.64 against 0.52 at μ = 104, and power curves.
- **19 undergrad.** Neyman–Pearson statement and the inequality proof, generalised likelihood ratio and Wilks, monotone likelihood ratio, no two-sided UMP test, and the factory-line example (cut-off 104.94, power 0.954).
- **19 postgrad.** Randomised Poisson lemma (γ = 0.926), Karlin–Rubin, monotone power, no two-sided UMP test and the uniform exception, UMPU, the LR / Wald / score trio on Binomial(20, 8), boundary Wilks, Cauchy likelihood ratio, and the Hauck–Donner dip.

## Renders

Full `--quality l` videos (no `--frames`) for the current scene files. Local Kokoro via `KOKORO_REMOTE_CONFIG=/no/such/remote-tts.json`. The remote voice config was not edited. 480p, no upload.

| Lecture | Version | Length | Slides | Stillness | Warnings |
|---|---|---|---|---|---|
| 18 school | `d8c89383ab83` | 5.8 min (346.4 s) | 11 | passed | none |
| 18 undergrad | `9779960bdbe8` | 8.5 min (507.8 s) | 14 | passed | none |
| 18 postgrad | `9d5df74fad99` | 8.4 min (501.1 s) | 13 | passed | none |
| 19 school | `abc7191a71f5` | 5.5 min (328.3 s) | 11 | passed | none |
| 19 undergrad | `693d148f46f5` | 8.6 min (516.3 s) | 14 | passed | none |
| 19 postgrad | `0ec1a8211dd8` | 8.3 min (498.4 s) | 13 | passed | none |

The first postgrad render (`52c082ee58f2`, 8.2 min) warned that `β(2) = 0.05` overlapped the x-axis tick `3.0` on `monotone-power`. That label now sits in the null band at λ = 1.45, above the axis. The re-render has an empty warning list. The final frame of that slide shows the label clear of the ticks and of `β(4) = 0.36`.

## Blockers

- None from the low-quality builds. Every lecture is inside its tier band (school 4–6, undergrad 6–9, postgrad 7–10), and every `done.json` has an empty `warnings` list.
- No 1080p video and no upload.

## Review fix

Chapter 19 postgraduate narration said the Wald statistic falls from 18 to 19. For Binomial(20, p) and H₀: p = 1/2, the log-odds Wald statistic is 8.69 at x = 18 and 8.24 at x = 19 (recomputed; both match). The spoken line now says that. The on-slide label already stated 8.69 and 8.24, so it is unchanged. That wording is in the file hashed as `0ec1a8211dd8`, so the 8.3 min video above includes it.
