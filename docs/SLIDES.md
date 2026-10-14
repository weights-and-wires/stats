# Slide decks

Each chapter has one authored slide deck per teaching tier (school, undergrad,
postgrad) that it is written at. A deck is the tier's set of *teacher
slides*: what a teacher presents, with speaker notes. Only a teacher or an
admin can see it.

A chapter whose `levels` front matter leaves out a teaching tier has no deck
for that tier, and `scripts/check_slides.py` refuses one. For more
information about `levels`, see
[CONTENT_CONTRACT.md](CONTENT_CONTRACT.md#chaptermd).

Each tier also has a set of *student slides*, the lecture video's frames, one
per section, with the narration as notes. The site shows the student slides
by default, and they're the only set that students and signed-out visitors
get. A teacher can switch between the two sets in the presenter, in present
mode, in the lesson editor, and in the teaching book. For more information
about who gets which set, see the "Lectures and slides" section of
[TEACHING.md](TEACHING.md#lectures-and-slides).

A deck is separate from the lecture video: the video plays on the chapter
page, and a slide can name the stretch of video that matches it.

A deck lives at `content/slides/<slug>/<tier>.md`. A missing deck for a level
the chapter is written at is a warning. A chapter that has no lecture at a
level, which is usual for a dedicated chapter, has teacher slides from its
deck and no student slides, and its slides can't use `video=`. To check a
deck while you write it, run the following command:

```bash
.venv/bin/python scripts/check_slides.py 09-the-standard-families/undergrad
```

## What a deck is for

The audience is a working professional who asks a lot of questions. A deck
tells one story, from the basics to the advanced ideas, and answers the
questions that audience asks before they ask them.

- **Narrative first.** Every slide follows from the one before it. Start from
  something the audience already knows or a problem they recognise, build the
  idea, then push it to where it breaks or generalises. The speaker notes carry
  the spoken bridge from one slide to the next.
- **One idea per slide.** If a slide needs a second idea, it's two slides. The
  validator enforces hard limits, but aim well under them.
- **Answer the questions.** Use `[!QUESTION]` callouts for the questions a
  sharp audience member asks at that moment: "Why divide by n minus 1?", "Is
  this ever used in practice?", "What if the data aren't normal?"
- **Show, don't list.** Use a Mermaid diagram, a chart, a table, or an
  interactive demo wherever a picture explains faster than words.
- **Concise but informative.** Bullets are short phrases or single sentences.
  Mathematics carries the precision; the bullets carry the meaning.
- **Teach the tier file.** A deck teaches `content/chapters/<slug>/<tier>.md`
  in its order, with its scenario, worked example, and numbers. You can add
  analogies, pictures, and anticipated questions, but not results the tier
  doesn't state. Every number must be correct, so compute it.

The prose style, the banned words, and the notation follow
`docs/CONTENT_CONTRACT.md`.

## The required shape

Every deck has the following structure:

1. A title slide, generated from the front matter.
2. An `# Introduction` section: the question the chapter answers, why it
   matters at work, what the audience already knows, and a roadmap of the
   sections ahead.
3. Two or more content sections, each with clear `##` subsections where the
   section has more than three slides. Basics come first; advanced material
   comes last.
4. A `# Summary` section (the heading starts with `Summary`): the key ideas,
   the formulas to remember, a decision guide or comparison where one fits,
   and what the next chapter picks up.

| Tier | Slides, title and dividers included | `[!QUESTION]` callouts, at least |
|---|---|---|
| School | 16 to 28 | 4 |
| Undergrad | 22 to 38 | 6 |
| Postgrad | 22 to 38 | 6 |

Every deck has at least three diagrams or demos, and at least one slide that
names a `book=` section.

## The syntax

The following example is a complete, short deck:

````markdown
---
title: The standard families
subtitle: Where the named distributions come from
notes: |
  Spoken over the title slide. One or two sentences that open the talk.
---

# Introduction

Optional text for the section's divider slide.

Note:
What you say as the section begins.

### Why a short list is enough {#why-families book=s-what-you-already-know}

- A handful of generating stories cover most real models
- Each family is a story, not a formula to memorise

> [!QUESTION] Do I need to memorise every pmf?
> No. Remember the story; the pmf follows from it in two lines.

Note:
The speaker notes. Say what the slide shows, what to stress, and how it leads
to the next slide.

# Waiting for success

## The geometric distribution

### Trials until the first success {#geometric video=geometric-nb book=s-bernoulli-trials-binomial-geometric-negative-binomial}

$$P(X = k) = (1-p)^{k-1}p, \quad k = 1, 2, \dots$$

```mermaid
flowchart LR
  F1[Fail] --> F2[Fail] --> S[Success]
```

Note:
...

# Summary

### What to remember {#summary}

...
````

The parts work as follows:

- **Front matter.** `title` is required. `subtitle` and `notes` (the title
  slide's speaker notes) are optional, but write the notes.
- **`# Section`.** Starts a section and makes a divider slide titled with the
  section's name. Text under the heading, before the first `##` or `###`,
  becomes the divider's body. A divider must have speaker notes.
- **`## Subsection`.** Labels the slides that follow it. It makes no slide.
- **`### Slide title {attributes}`.** Starts one slide. The attributes are
  optional:
  - `#id` gives the slide a stable id. Without one, the id is the title's
    slug. Ids are lowercase letters, digits, and hyphens, and they're unique
    in a deck. Lessons store slide ids, so don't rename an id once a deck is
    published.
  - `book=` names the `##` section of the tier file the slide teaches, as its
    id: `s-` plus the heading's slug, or `d-` for a section of the deep file.
    Present mode uses it to place the book's sections among the slides.
  - `video=` names a section `id` from `content/lectures/<slug>/<tier>.json`.
    The presenter's **V** key plays that stretch of the lecture.
- **`Note:`** on a line of its own ends the slide's body. Everything after it,
  up to the next heading, is speaker notes. A content slide needs 20 to 220
  words of notes.

Headings inside a slide body aren't allowed; use bold text instead.

## Slide content

A slide body is the site's Markdown, with KaTeX mathematics, GitHub tables,
callouts, Mermaid diagrams, and demos. One slide holds at most the following:

| Limit | Value |
|---|---|
| Words of prose, mathematics and fences excluded | 80, or 50 with a diagram or demo |
| List items | 6 |
| Display formulas (`$$ ... $$`) | 2 |
| Non-blank lines, each fence counted as four | 16 |
| Diagrams or demos | 1 |

### Callouts

A callout is a blockquote that starts with a marker:

| Marker | Label | Use it for |
|---|---|---|
| `> [!QUESTION] The question?` | You might ask | An anticipated question, with its answer on the following lines |
| `> [!KEY]` | Key idea | The one sentence to take away |
| `> [!TIP]` | Tip | A practical shortcut or habit |
| `> [!WARNING]` | Watch out | A common mistake |

### Diagrams

A fenced `mermaid` block draws a diagram. The allowed types are `flowchart`
(or `graph`), `xychart-beta` (bar and line charts), `pie`, `timeline`, and
`quadrantChart`. Mermaid labels can't render KaTeX, so write mathematics in
them with Unicode: μ, σ, λ, ≤, ≥, ≈, ², √, x̄. Quote any label that holds
punctuation, such as `A["P(X ≤ 3)"]`.

The following block draws a bar chart of a pmf:

````markdown
```mermaid
xychart-beta
  title "Geometric(0.3)"
  x-axis "k" [1, 2, 3, 4, 5, 6]
  y-axis "P(X = k)" 0 --> 0.35
  bar [0.3, 0.21, 0.147, 0.103, 0.072, 0.050]
```
````

A fenced `demo` block embeds one of the site's interactive demos, exactly as
in a chapter (see `docs/CONTENT_CONTRACT.md`).
