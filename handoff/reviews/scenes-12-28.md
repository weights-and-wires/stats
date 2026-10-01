# Scene review, chapters 12–28

**Update, 2026-10-01.** The Wald narration blocker is fixed (8.69 to 8.24). Full low-quality videos now exist for chapters 12–28. Chapter 20 school was re-rendered at 348.5 seconds (hash `011ce0daf72b`) with no warnings. The original findings are left in place below.

Verdict: **REVISE**. Chapters 12–28 are **not ready to commit** onto `course-v3`.

Reviewer pass only. Scene files, reports, `PROGRESS.md`, and `HANDOFF.md` were not edited. Nothing was rendered, committed, pushed, uploaded, or started on RunPod. `wip-scenes` was not checked out. Existing `lectures/.build` results were compared to the current content hash from `lectures/build.py` (`version_of`, quality `l` and `h`).

`BRIEF_SCENES.md` does not name a severity scale or an output path. Severities follow `BRIEF_REVIEW_PROBLEMS.md`:

- **BLOCKER**: a false statement, or a cue or `book_section` that would fail the build.
- **MAJOR**: the current file has no clean full-frame check, so overlap, clipping, and length are unverified; or the low-quality video the authoring checklist requires has not been run.
- **MINOR**: a stale hash that does not change the pictures, or a seed that is documented but not `kit.rng`.

Checked on all 51 files, with no failures: the file parses, it defines `Lecture`, slide ids are unique and hyphenated, every `book_section` resolves in that tier's core or deep headings, every string `wait_until` / `until` / `until_end` matches exactly one sentence, looped cue lists do the same, `say=` sentence counts match, and `self.play` sits inside `narrate`. Slide counts are inside the authoring bands (school 9–12, undergrad and postgrad 11–15). Headline numbers that were recomputed (Berry–Esseen ρ, exponential tail probabilities, Kolmogorov distances, Hodges scaled MSE, James–Stein risk at norm 2, Wald coverage for p = 0.1, randomised binomial and Poisson sizes, paired sum of squares, Cauchy likelihood-ratio peak, Hauck–Donner Wald values, stream-table X² and G², rainfall method of moments) match the module docstrings.

Contact sheets opened for the current hash of 15 postgrad, 22 postgrad, and 28 postgrad. Those three look finished: formulas readable, plots inside the frame, closing cards present. The other 48 lectures were not inspected frame by frame.

## Findings

1. **BLOCKER** — `lectures/scenes/19-optimal-tests/postgrad.py:638`  
   Narration (and therefore the caption) says "Wald falls from 18 to 19". The statistic does not. For Binomial(20, p) and H₀: p = 1/2, the log-odds Wald statistic is 8.69 at x = 18 and 8.24 at x = 19. The on-slide sentence at line 622 already says that. Change the spoken line to the same fact: Wald falls from 8.69 to 8.24 as the count goes from 18 to 19.

2. **MAJOR** — chapters 18 and 19, all six files  
   No preview and no video match the current hash. The author report gives word-count estimates, not build durations, and says the layout edits (school tag, t critical values, duality caption, `edge_axes`) have not been seen on a frame. Run `python3 lectures/build.py <slug>/<tier> --frames` for each of the six, then a full `--quality l` video. Do not commit these until that pass prints a length inside the tier band and an empty warning list.

3. **MAJOR** — current hash has no full-frame result  
   - `20-counts-and-categories/school.py` (hash `d6b7713970ca`). The last full preview, `9dd0c0546d09`, is 375 s (6.3 min), over the school cap of 6 minutes, and the report says that timing is the older, longer script.  
   - `20-counts-and-categories/undergrad.py` (`b4608f94a59b`).  
   - `21-many-tests-at-once/school.py` (`518ed6c87115`).  
   - `21-many-tests-at-once/undergrad.py` (`09b73106628d`).  
   The reports say those previews predate at least one edit. Rebuild frames for the current files before commit.

4. **MAJOR** — only a single slide of the current file was frame-checked  
   The matching `result.json` is an `--only` run: other sections have zero duration.  
   - `20-counts-and-categories/postgrad.py`: `score-test` only (`6538d3589a11`, 46.6 s). The previous full preview (`af1d2cc44304`) warned.  
   - `24-resampling-and-rank-methods/postgrad.py`: `behrens-fisher` only (`1fba7539a099`, 37.6 s).  
   - `25-model-selection-and-regularisation/school.py`: `trade-off` only (`f12f506ade9c`, 33.1 s). The previous full preview (`23a58a72936c`) warned that labels overlapped the axis title.  
   Re-run frames for the whole lecture.

5. **MAJOR** — full low-quality video not done for 42 of 51 lectures  
   A matching `--quality l` video (not `--frames`, not `--only`) exists only for: 12 school, 17 school, 17 undergrad, 22 school, 26 school, 27 school, and all three of chapter 28. Each of those nine has an empty warning list and a length inside its band.  
   Every author report except chapter 28 says the full video is still open, so the build's stillness check and a listen-through have not been done. Reports for 12 school, 17 undergrad, and 22 school are behind the tree: those three videos are on disk now and match the current hash. Chapter 18–19 had no render in that pass at all.

## Minor

6. **MINOR** — `12-large-samples/undergrad.py`  
   The only change from the `wip-scenes` snapshot is the docstring digit 0.207 → 0.206 at n = 25. Recomputed tail probability is 0.206. The slide computes it live. Preview `3a8dd4ae4cc9` (517.6 s, 8.6 min, 14 slides, no warnings) is therefore the same pictures, but it is not the current hash (`a8e0f277df8b`). No full video.

7. **MINOR** — `12-large-samples/postgrad.py`  
   The scene file matches the `wip-scenes` blob, but preview `f7a44f6ce6d0` (484.9 s, 8.1 min, no warnings) is not the current hash (`bd8d02321d4c` at quality `l`, `b7f4a2fd37c7` at quality `h`). The kit is older than that preview, so the mismatch is chapter front matter or an edited-and-restored scene. Re-run frames before treating the title and closing cards as current. No full video.

8. **MINOR** — `kit.rng`  
   `24-resampling-and-rank-methods/undergrad.py:741` and `25-model-selection-and-regularisation/undergrad.py:72` call `np.random.default_rng(0)` and say they are matching the tier's own snippet. The authoring checklist asks for `kit.rng`. The seed is written down. Leave it if the point is to reproduce the tier's code; otherwise switch the generator and recheck any number the slide shows.

## Notes, not scene defects

- Chapter 12 postgrad states Berry–Esseen with ρ = E|X − μ|³ = 12/e − 2 = 2.415, and the bound constant 0.4748. That matches the corrected tier. The scene calls the Lindeberg counterexample flat-topped and does not repeat the tier's "two-humped". At a separation of two component standard deviations the equal mixture is flat, not bimodal. The scene is the accurate one.
- Chapter 18 undergrad shows the paired sum of squares as 7.64, s_D ≈ 0.921, t ≈ 5.49, interval (0.94, 2.26). The tier still prints 8.34, 0.963, and 5.25. The sum of squared deviations of the ten differences is 7.64. The scene is right; the tier is still wrong.
- Chapter 27 school says hour 4's mean, 499.5, is 0.21 below the lower limit 499.71. The tier's step 6 says hours 1–4 sit inside. The scene is right.
- Chapter 22 postgrad states independence of β̂ and RSS from Hy and (I − H)y being jointly normal and uncorrelated. That matches the corrected Cochran wording. The contact sheet shows it.
- Chapter 20 postgrad writes X² ≈ 4n ‖√p̂ − √p₀‖². That is the corrected factor.
- Chapter 24 postgrad defines ARE as lim n₁/n₂ and draws the Wilcoxon sample size as 100/ARE. An ARE of 0.955 then needs more than 100 observations. That direction is right.

## Every lecture

Length is the build duration for a result whose folder name is the current content hash. "Frames" means a full-lecture preview (sections have real durations). "Video" means a `--quality l` video directory. "Partial" means the matching result is an `--only` run.

| Lecture | Slides | Current length | What exists now |
|---|---|---|---|
| 12 school | 11 | 5.8 min | Video, no warnings |
| 12 undergrad | 14 | not on this hash | Older frames only (finding 6) |
| 12 postgrad | 13 | not on this hash | Older frames only (finding 7) |
| 13 school | 12 | 5.6 min | Frames, no warnings. No video |
| 13 undergrad | 13 | 7.6 min | Frames, no warnings. No video |
| 13 postgrad | 13 | 7.3 min | Frames, no warnings. No video |
| 14 school | 11 | 5.9 min | Frames (quality h), no warnings. No video |
| 14 undergrad | 13 | 8.2 min | Frames, no warnings. No video |
| 14 postgrad | 15 | 8.4 min | Frames (quality h), no warnings. No video |
| 15 school | 11 | 5.5 min | Frames, no warnings. No video |
| 15 undergrad | 13 | 7.1 min | Frames, no warnings. No video |
| 15 postgrad | 15 | 9.3 min | Frames, no warnings. No video. Contact sheet read |
| 16 school | 12 | 5.8 min | Frames (quality h), no warnings. No video |
| 16 undergrad | 14 | 8.3 min | Frames (quality h), no warnings. No video |
| 16 postgrad | 13 | 8.6 min | Frames (quality h), no warnings. No video |
| 17 school | 12 | 5.4 min | Video, no warnings |
| 17 undergrad | 14 | 8.3 min | Video and frames, no warnings |
| 17 postgrad | 13 | 8.0 min | Frames (quality h), no warnings. No video |
| 18 school | 11 | not built | No current frames or video (finding 2) |
| 18 undergrad | 14 | not built | No current frames or video (finding 2) |
| 18 postgrad | 13 | not built | No current frames or video (finding 2) |
| 19 school | 11 | not built | No current frames or video (finding 2) |
| 19 undergrad | 14 | not built | No current frames or video (finding 2) |
| 19 postgrad | 13 | not built | No current frames or video (findings 1 and 2) |
| 20 school | 12 | not on this hash | Older frames were 6.3 min (finding 3) |
| 20 undergrad | 13 | not on this hash | No current frames (finding 3) |
| 20 postgrad | 14 | partial | `score-test` only (finding 4) |
| 21 school | 10 | not on this hash | No current frames (finding 3) |
| 21 undergrad | 14 | not on this hash | No current frames (finding 3) |
| 21 postgrad | 14 | 8.7 min | Frames (quality h), no warnings. No video |
| 22 school | 12 | 4.8 min | Video and frames, no warnings |
| 22 undergrad | 14 | 8.2 min | Frames (quality h), no warnings. No video |
| 22 postgrad | 14 | 9.5 min | Frames (quality h), no warnings. No video. Contact sheet read |
| 23 school | 12 | 5.2 min | Frames (quality h), no warnings. No video |
| 23 undergrad | 15 | 8.6 min | Frames (quality h), no warnings. No video |
| 23 postgrad | 13 | 8.2 min | Frames (quality h), no warnings. No video |
| 24 school | 11 | 5.7 min | Frames, no warnings. No video |
| 24 undergrad | 14 | 8.6 min | Frames, no warnings. No video |
| 24 postgrad | 13 | partial | `behrens-fisher` only (finding 4) |
| 25 school | 11 | partial | `trade-off` only (finding 4) |
| 25 undergrad | 14 | 8.0 min | Frames, no warnings. No video |
| 25 postgrad | 14 | 8.8 min | Frames, no warnings. No video |
| 26 school | 11 | 5.2 min | Video, no warnings |
| 26 undergrad | 14 | 8.7 min | Frames, no warnings. No video |
| 26 postgrad | 13 | 8.2 min | Frames, no warnings. No video |
| 27 school | 11 | 5.0 min | Video, no warnings |
| 27 undergrad | 15 | 8.7 min | Frames, no warnings. No video |
| 27 postgrad | 14 | 9.0 min | Frames, no warnings. No video |
| 28 school | 12 | 5.9 min | Video and frames, no warnings |
| 28 undergrad | 14 | 8.2 min | Video, no warnings |
| 28 postgrad | 14 | 8.9 min | Video, no warnings. Contact sheet read |

Every measured length in that table is inside its tier band. Nothing outside the band was confirmed on a current hash. Chapter 20 school is the one that might still be over 6 minutes; the only measured timing is the old script.

## Totals

- 51 lectures read (chapters 12–28, school, undergrad, postgrad).
- 1 BLOCKER, 4 MAJOR findings (covering 6 + 4 + 3 files, plus the missing video on 42 lectures), 3 MINOR.
- Verdict: **REVISE**. Not ready to commit onto `course-v3`.
