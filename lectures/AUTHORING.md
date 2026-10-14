# Writing a lecture

This guide is for anyone writing a lecture scene: one manim video per chapter
per teaching tier (school, undergrad, postgrad). Read it in full before you
write your first scene. The three scenes in
`lectures/scenes/11-sampling-distributions/` are the reference lectures; copy
their structure.

A lecture is a run of slides. Each slide is one manim section with its own
narration. The build turns the video into a web video, one still image per
slide (the slide's final frame), captions, and a manifest that the site reads.
The site uses the slide images as a deck, so **every slide's last frame must
be a finished, readable slide on its own**.

## What a lecture teaches

- Teach the tier file, `content/chapters/NN-slug/<tier>.md`. Take its order,
  its scenario, its worked example, and its numbers. You may add a second
  illustration, a simulation, or a picture the text only describes, but never a
  result the tier doesn't state or a condition it leaves out. The deep file
  (`deep/<tier>.md`) is extra material; draw on it only for visuals.
- Every formula, number, and claim must be correct and must match the chapter.
  Compute every number you show or say (`scipy` is in the image) and record the
  checked values in the scene's module docstring.
- Use the notation in `docs/CONTENT_CONTRACT.md`: $\bar X$ and $S^2$ (dividing
  by $n-1$), $\mu$, $\sigma^2$, $\Phi$ and $\phi$, $t_{n,\alpha}$ for upper-tail
  critical values, $\mathbb{E}$, $\operatorname{Var}$, and so on.
- Animate the idea, don't read a page aloud. A good slide shows something that
  prose can't: a distribution building up from samples, a curve narrowing, a
  derivation where each step appears as the voice reaches it.

Target lengths:

| Tier | Length | Slides |
|---|---|---|
| School | 4 to 6 minutes | 9 to 12 |
| Undergrad | 6 to 9 minutes | 11 to 15 |
| Postgrad | 7 to 10 minutes | 11 to 15 |
| Advanced | 28 to 32 minutes | 40 to 55 |

An `advanced.py` scene is an extra, longer lecture at advanced undergraduate
level: past the undergraduate lecture, short of the postgraduate one. It
follows the undergraduate tier file and may draw on the postgraduate tier and
deep files. Its `book_section` ids may name a `##` heading in any of
`undergrad.md`, `postgrad.md`, or their deep files. It opens with a recap slide
that says what the chapter's undergraduate and postgraduate lectures already
cover, then teaches material neither lecture covers, building from first
principles so a first-time viewer can follow it.

## The shape of a scene

A scene lives at `lectures/scenes/<slug>/<tier>.py` and defines one class named
`Lecture`. The kit reads the slug and tier from the path, and the chapter's
title, question, part, and `leads_to` from `content/chapters/<slug>/chapter.md`.

The following example is a complete two-slide lecture:

```python
"""Chapter 11, school tier. Checked: SE = 5/sqrt(25) = 1; P(Z > 2) = 0.0228."""

from manim import *
from scipy import stats

import kit
from kit import theme as th


class Lecture(kit.Lecture):
    def construct(self):
        self.title_slide()

        self.slide("centre-and-spread", "Same centre, narrower spread",
                   book_section="s-the-formulas-you-need")
        ax = kit.axes([480, 520, 5], [0, 0.42, 0.1], width=7.2, height=3.6,
                      show_y_axis=False, x_numbers=[480, 500, 520])
        pop = kit.density(ax, lambda x: stats.norm.pdf(x, 500, 5), color=self.colors[1])
        means = kit.density(ax, lambda x: stats.norm.pdf(x, 500, 1), color=self.color)
        se = kit.formula(r"\operatorname{SE}(\bar X) = \frac{\sigma}{\sqrt{n}}")
        self.place(VGroup(VGroup(ax, pop, means), se).arrange(RIGHT, buff=0.7))
        with self.narrate(
            "A single bag varies with a standard deviation of 5 grams. "
            "The average of 25 bags varies far less. "
            "Its standard deviation is σ over root n, the standard error."
        ) as t:
            self.play(Create(ax), FadeIn(pop), run_time=1.0)
            t.wait_until("The average of 25")
            self.play(FadeIn(means), run_time=1.0)
            t.wait_until("Its standard deviation")
            self.play(Write(se), run_time=1.2)

        self.closing_slide(
            [r"$\bar X$ is centred on $\mu$.", r"Its spread is $\sigma/\sqrt{n}$."],
            stepping_up="The undergraduate lecture derives both facts.",
            book_section="s-stepping-up",
        )
```

## The kit

Import everything from `kit`. The kit's docstrings are the full reference;
this section is the map.

### Scene methods

| Method | What it does |
|---|---|
| `self.slide(id, title, book_section=None, keep=())` | Starts a slide: finishes the previous one, starts a manim section, fades out the previous slide's mobjects, and draws the header. |
| `self.title_slide(narration=None)` | The opening card: chapter number, part, title, question, and a tier badge. |
| `self.closing_slide(recap, stepping_up=None, narration=None, book_section=None)` | The closing card: what to keep, and the next chapter's title and hook. |
| `with self.narrate(text, say=None) as t:` | Speaks `text` over the animations inside the block, then waits until the voice finishes. |
| `self.place(mob, where="center")` | Scales `mob` down to fit the content area, then centres it. `where` also takes `left`, `right`, `top`, and `top-left`. |
| `self.pause(seconds)` | Holds the frame with no narration. |
| `self.color`, `self.colors` | The tier colour, and four data-series colours starting with it. |

The narration handle `t` has `t.duration`, `t.elapsed`, `t.remaining`, and
the following methods, which take a sentence index or, better, a fragment of
the sentence's text that matches exactly one sentence:

- `t.wait_until("fragment")` holds the frame until that sentence starts.
- `t.until("fragment")` returns the seconds until that sentence starts, for a
  `run_time`.
- `t.until_end("fragment")` returns the seconds until that sentence ends.

We recommend fragments over indices: an index silently shifts when you add a
sentence earlier in the block. A fragment that matches no sentence, or more
than one, stops the render with the list of sentences.

### Building blocks

Every block returns a mobject at the origin. Position it, then animate it.

| Block | Use |
|---|---|
| `kit.label(text, size, color, font, weight)` | One line of Pango text with no maths: labels, legends. |
| `kit.heading(text)` | One serif semibold line. |
| `kit.prose(tex, size, color, width)` | A wrapped serif paragraph with inline `$...$` maths, set by XeLaTeX. `width=None` sets one line. |
| `kit.formula(*parts, size, colors)` | Display maths (`MathTex`). Split the TeX into parts to address pieces later. |
| `kit.math_label(tex)` | Small maths for axis labels and annotations. |
| `kit.bullets(items, size, width)` | A bulleted list; `rows[i]` is one item, ready to reveal in turn. |
| `kit.callout(kind, body, tier, title=None)` | A tinted box: `definition`, `theorem`, `result`, `example`, `warning`, `note`, `assumption`. |
| `kit.Derivation(steps, mode="stack")` | A multi-line derivation aligned on `&`. `d.show(i)` reveals step `i`; `mode="transform"` morphs each line into the next. |
| `kit.table(rows, header, align)` | A booktabs-style table. `tab.cells[r]` is row `r` (the header is row 0). |
| `kit.mark(mob)`, `kit.underline(mob, color)` | A highlighter band or a coloured rule. |
| `kit.pill(text, color)` | A rounded badge. |
| `kit.axes(x_range, y_range, width, height, x_numbers, show_y_axis)` | Axes in the site style. |
| `kit.density(ax, f, x_range, color)` | A density curve with a light fill; `.curve` and `.area`. |
| `kit.tail(ax, curve, a, b, color)` | A shaded area under a curve. |
| `kit.vline(ax, x, y_top)` | A dashed marker. |
| `kit.bars(ax, edges, heights)`, `kit.RunningHistogram` | Histograms, static or growing. |
| `kit.RepeatedSampling(...)` | The sampling animation: samples drawn on a population axis, statistics dropped onto a second axis, then a batch turned into a histogram. |
| `kit.scatter`, `kit.dots_on_axis`, `kit.stacked_dots`, `kit.legend` | Points, dot plots, and legends. |
| `kit.rng(seed)` | A seeded generator. Give every simulation its own seed. |

`kit.theme` (imported as `th`) holds the colours (`th.INK`, `th.INK_3`,
`th.BAD`, `th.MARK`, and the rest), the type scale (`th.SIZE_BODY`,
`th.SIZE_SMALL`, `th.SIZE_LABEL`, `th.SIZE_MATH`), and the frame geometry
(`th.SAFE_LEFT`, `th.CONTENT_TOP`, and so on). Name a role, never a hex value.

## Conventions

### One idea per slide

- A slide makes one point. If its narration needs two paragraphs, it's two
  slides.
- At most about 40 words of on-screen prose, one display formula plus one
  derivation, or one plot plus three short lines. The narration carries the
  explanation; the slide carries what the viewer needs to see.
- Nothing smaller than `th.SIZE_LABEL`. Sentences use `th.SIZE_BODY` or
  `th.SIZE_SMALL`.
- Slide titles are sentence case, fit on one line, and name the point:
  "Same centre, narrower spread", not "Properties".

### Slide ids and book sections

- A slide id is lowercase words joined by hyphens, unique in the lecture:
  `centre-and-spread`. Lessons refer to a slide as `lecture:<id>`, so don't
  rename an id once a lecture is published.
- `book_section` is the id of the reader's `##` section that the slide
  teaches. It's `s-` followed by the heading slugified the way
  `frontend/src/lib/outline.ts` does it: lowercase, drop the characters
  `` ` ``, `*`, `_`, `$`, and `\`, replace each run of other non-alphanumeric
  characters with `-`, and trim hyphens from both ends. For example,
  `## Cochran's theorem` becomes `s-cochran-s-theorem`, and
  `## Densities of $t$ and $F$ by transformation` becomes
  `s-densities-of-t-and-f-by-transformation`.
- Link to a core section (`<tier>.md`) wherever one fits; deep sections
  (`deep/<tier>.md`) are allowed but get renamed more often. The build fails if
  a `book_section` isn't a `##` heading of the tier's core or deep file.
- The title slide has no `book_section`. Give the closing slide
  `s-stepping-up`.

### Narration

- Write narration as plain spoken sentences in British spelling, like the
  book. Each block is split into sentences at `.`, `!`, or `?` followed by a
  space and a capital letter or digit, so `i.i.d. normal` and `0.0228` stay
  whole.
- The narration is also the caption text and the slide's speaker notes, so you
  can write symbols: `x̄`, `σ²`, `μ`, `χ²`, `√n`, `n − 1`. The kit reads them
  aloud through `PRONUNCIATIONS` in `kit/narration.py` ("x bar", "sigma
  squared", "root n", "n minus 1"). Don't write LaTeX in narration.
- If the voice would misread something, pass `say=` with the same number of
  sentences, or add a rule to `PRONUNCIATIONS` if other chapters need it too.
- The voice is Kokoro `af_heart`, an American English voice, at speed 0.94:
  about 160 words a minute. The kit reads decimals digit by digit ("0.0228"
  becomes "zero point zero two two eight"), because the synthesiser alone
  reads "0.604" as "zero, six hundred four". Keep decimals short in
  narration: say the rounded value.
- Write whole numbers under a hundred as digits or words, as reads best, and
  larger round numbers as words ("twenty thousand").
- Write for the ear: short sentences, one number per sentence, and say what a
  result means, not only what it is.
- Speak to the viewer as "you". Avoid the contract's banned words (`simply`,
  `just`, `obviously`, and the rest) in narration too.
- Put every animation on a slide inside a `narrate` block, and sync each one to
  the sentence that talks about it with `t.wait_until("...")`.

### The settled final frame

The kit guarantees the following rules, and the build checks them on the
rendered video:

- `slide()` clears the previous slide at the start of the new section, never
  at the end of the old one.
- Every section ends on a frame held still for at least 1.2 seconds. The kit
  adds the hold if the scene didn't leave one, and strips updaters before it.
- The slide image is that final frame. The build checks that the last second
  of each section doesn't change and that the saved image matches the video.
  A section that is still moving fails the build.

What you must do:

- End each slide on its complete state. Don't fade things out at the end of a
  slide; the next `slide()` does that.
- Don't call `self.next_section()` yourself, and don't play anything before the
  first `slide()` (`title_slide()` is a slide).
- Don't leave anything outside the safe area. A mobject outside it fails the
  render.
- Build fresh mobjects on each slide. A mobject that faded out on the previous
  slide might stay invisible if you add it again; pass it in `keep=` instead.

### Layout traps

- **Group before you place.** A curve, tail, label, or tick built from an axes
  object is drawn at the axes' position at the moment you create it. If you
  then move the axes with `self.place()` or `arrange()`, anything not in the
  same group stays behind. Put every derived mobject in one `VGroup` with its
  axes before placing, or create the derived mobjects after placing.
- `kit.label` and slide titles use Pango, which can't set LaTeX. Use Unicode in
  titles (`"When σ is unknown"`). A `callout` title that contains `$` goes
  through LaTeX automatically.
- `kit.prose` is LaTeX: escape `%` as `\%`, `&` as `\&`, and `#` as `\#` outside
  maths. Use `\textbf{...}` and `\textit{...}` for emphasis.
- `always_redraw` and `ValueTracker` work, and the kit freezes them at the end
  of the slide.

## Build and preview

Every command runs from the repository root. The first run builds the image,
which takes a few minutes; after that, each run starts in seconds. Docker must
be running (`open -a Docker`).

To check layout fast, render only the final frame of each slide:

```bash
python3 lectures/build.py 11-sampling-distributions/school --frames
```

This skips the video, so it takes under a minute once the narration is cached
(the first run synthesises the narration, about a minute per lecture). The
frames land in `lectures/.build/<slug>/<tier>/<version>-preview/`:
`render/frames/*.png` at full resolution, and `contact.png`, all slides on one
sheet. Layout problems appear as warnings instead of errors in this mode.

To watch a few slides as video at low quality, run the following command:

```bash
python3 lectures/build.py 11-sampling-distributions/school --quality l --only factory,every-sample
```

To render the whole lecture at low quality, omit `--only`. To render the final
1080p video without publishing it, omit `--quality` (it defaults to `h`).

To publish, see `lectures/README.md`.

### Inspect the slides

Open `contact.png` first, then each full-resolution frame that looks crowded.
With Claude Code, open them with the Read tool, which displays images. Look for
the following problems:

- Text touching or overlapping other text, a curve, or an arrow.
- Anything cut off at an edge.
- A label far from the thing it labels, or a plot element left behind by
  **Group before you place**.
- A slide that reads as half-built, because an element the narration mentions
  is missing.
- Text scaled down so far by `place()` that it's hard to read. Cut content
  instead.

The build also prints warnings for text that overlaps text from another
mobject. Treat every warning as a problem to fix.

## Self-review checklist

Before you hand a lecture in, confirm each of the following:

- [ ] The lecture teaches the tier file in its order, with its scenario and
      worked example, and says nothing the tier doesn't.
- [ ] Every number on screen and in narration is computed, matches the chapter,
      and is listed in the module docstring.
- [ ] Notation matches `docs/CONTENT_CONTRACT.md`.
- [ ] The length is inside the tier's range. The build prints it.
- [ ] Each slide makes one point, and at least half the slides animate
      something other than text appearing.
- [ ] Every slide id is unique and hyphenated; every `book_section` resolves.
- [ ] Every animation is synced to its sentence with a text fragment.
- [ ] `--frames` shows no warnings, and you've looked at every frame: nothing
      clipped, nothing overlapping, nothing left half-built.
- [ ] You've watched at least the densest two slides at low quality and the
      voice matches what appears.
- [ ] Narration has no LaTeX, no banned words, and British spelling.
- [ ] Every simulation uses `kit.rng` with its own seed.
