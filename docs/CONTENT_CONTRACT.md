# Content contract

Every chapter on this site is one directory holding a shared opening and one
Markdown file per tier. Most chapters hold five files: the opening, and the
same idea written four times for four readers. A topic that belongs to some
levels only, such as design of experiments or index numbers, is a dedicated
chapter: it names its levels in `levels` and holds one file for each. This
document is the exact contract those files satisfy. The loader in
`backend/app/curriculum.py` and the validator in `scripts/check_content.py`
both depend on it.

Read it in full before you write a chapter. A chapter that violates the
structural rules fails CI. A chapter that violates the prose rules reads like
it came from somewhere else, which is worse.

## What the site is

One argument, told chapter by chapter, at four altitudes.

A reader arrives knowing some statistics and wanting more. They pick a tier and
read straight through, and what they get is a complete book at their level. Or
they stay on one chapter and climb: the same idea in plain words, then with its
derivation, then as a theorem, then as a live research question. Nothing on the
way up contradicts what came before. Each tier adds scaffolding the tier below
had to leave out, and says so.

That last point is the whole design. A school reader is not given a simplified
lie that the undergraduate tier quietly corrects. They are given a true
statement with its conditions left implicit, and the tier above names the
conditions. Write so that climbing a tier never feels like being told you were
misled.

## Directory layout

A chapter written at all four tiers has the following layout:

```
content/chapters/NN-slug/
  chapter.md      The shared opening. Front matter for the whole chapter.
  school.md       Class 12, Indian schooling.
  undergrad.md    Undergraduate.
  postgrad.md     Postgraduate.
  research.md     PhD and research.
  problems.yaml   Optional. Classwork, homework, and the practice pool.
  deep/           Optional. One "Going deeper" file per tier.
    school.md
    undergrad.md
    postgrad.md
    research.md
```

`NN` is the two-digit order prefix from `docs/CURRICULUM.md`, and `slug`
matches the `slug` field in the front matter. The directory name, and so the
slug, matches `NN-slug` or `NNa-slug`: two digits, an optional lowercase
letter, a hyphen, and lowercase letters, digits, and hyphens. The letter slots
a chapter between two numbered ones without renaming either, because lessons,
reading progress, lecture manifests, and the media bucket all store slugs.
`22a-analysis-of-variance` sorts after `22-the-linear-model` and before
`23-generalised-linear-models`, and `22b-...` would follow `22a-...`. Never
rename a slug once a chapter has shipped.

`chapter.md` and a tier file for each of the chapter's levels are required.
A chapter without `levels` is written at all four, so it needs all four tier
files. A dedicated chapter has exactly the tier files its `levels` names, and
no others. `problems.yaml` and `deep/` are optional, and the validator warns
when they are missing so that a chapter still being written passes CI.

The following table shows what each level of a chapter carries, whether the
chapter is written at all four levels or dedicated to some of them:

| Level | Tier file | Problems | Going deeper | Teacher deck | Lecture |
|---|---|---|---|---|---|
| School | Required | Optional | Optional | Optional | Optional |
| Undergraduate | Required | Classwork and homework | Optional | Optional | Optional |
| Postgraduate | Required | Classwork and homework | Optional | Optional | Optional |
| Research | Required | None | Optional | None | None |

A row applies only when the chapter is written at that level. "Required"
fails the validator when it is missing, and "Optional" warns at most. Once a
chapter has a `problems.yaml`, it must hold undergraduate and postgraduate
classwork and homework for those of its levels; every practice pool is
optional. "None" means the level has no such part: the validator refuses
research problems, and research has no decks or lectures. A teacher
deck lives at `content/slides/<slug>/<tier>.md`, and
[SLIDES.md](SLIDES.md) gives its format. A chapter with no lecture shows no
video and no student slides at that level, and the page says the lecture
isn't ready.

## `chapter.md`

The front matter describes the whole chapter. Every field in the following
example is required, and `levels` is optional.

```yaml
---
title: Sampling distributions
slug: 11-sampling-distributions
part: "Part 3 — Distributions and limits"
question: "If a statistic is computed from random data, what is the statistic's own distribution?"
summary: One sentence, under 140 characters, saying what the chapter delivers.
builds_on: "One sentence: the question the previous chapter left open."
leads_to: "One sentence: the question this chapter hands to the next one."
levels: [school, undergrad, postgrad, research]
minutes:
  school: 12
  undergrad: 18
  postgrad: 22
  research: 16
---
```

Any value holding a colon must be wrapped in double quotes. An unquoted colon
makes YAML read the value as a mapping, and a mapping reaching the client
renders as nothing at all. The validator rejects one.

`question` is the chapter's hook. It appears under the title on every tier, and
it must be a real question a reader would ask, in plain language, ending in a
question mark. Do not write "This chapter covers sampling distributions".

`builds_on` and `leads_to` are the narrative thread. They render above and
below the body on every tier. `builds_on` restates the previous chapter's
`leads_to` from the far side, so read the neighbouring chapters before you
write yours. The thread runs through the whole book in directory order,
dedicated chapters included, so every chapter except the first and the last
needs both lines, whatever its levels.

`levels` lists the tiers the chapter is written at, drawn from `school`,
`undergrad`, `postgrad`, and `research`, in that order, each at most once.
Leave it out, or list all four, for a chapter written at all four. A dedicated chapter lists its
own, such as `[undergrad, postgrad]` for design of experiments, `[school]`
for index numbers, or `[research]` for conformal prediction. `minutes` then
has an entry for exactly those tiers.

The site lists a dedicated chapter only to readers at one of its levels, and
tags it with those levels. A reader at another level who opens it reads it
at the nearest level it has, the level above first. Each level numbers its
own chapters, so "Chapter N of M" and the links to the previous and next
chapter count only the chapters at the level being read. A one-level PDF
edition leaves out the chapters not written at its level.

The body of `chapter.md` is the shared opening: two or three paragraphs, no
headings, 200 to 400 words. It is the only text every reader sees regardless of
tier, so write it for the school reader without making it useless to the
researcher. It states the problem, says why the previous chapter is not enough,
and ends with one sentence naming what the chapter establishes. It carries no
mathematics beyond a symbol or two.

## Tier files

Each tier file the chapter's levels name starts with its own front matter:

```yaml
---
tier: undergrad
minutes: 18
sources:
  - "Wackerly §7.2"
  - "Weiss ch. 7"
questions:
  - q: "Why does dividing by n-1 rather than n make the sample variance unbiased?"
    a: "Two to five sentences. A complete answer, not a hint."
---
```

`tier` is one of `school`, `undergrad`, `postgrad`, `research`, and it matches
the filename. `minutes` matches the value for this tier in `chapter.md`.

`sources` names where the material comes from, so a reader can go to the book.
Use these names: `12.pdf ch. N` for the school text, `Wackerly §N.N`,
`Weiss ch. N`, `Casella & Berger §N.N`, `Marden §N.N`. On the research tier,
`sources` holds paper titles and links instead.

`questions` holds three to five self-check questions. They render as a
collapsible list at the end of the body under a "Check yourself" heading, which
you do not write in the body. A question is answerable from what the tier just
said. The answer is complete: a reader who gets it wrong learns the right
answer from reading `a`, not from being told to re-read the chapter.

### `school.md`

Written for a 12th-standard student. They have calculus and algebra. They do
not have measure theory, real analysis, or the word "asymptotic".

Required sections, in this order:

1. An opening paragraph with no heading. Three to five sentences, everyday
   language, one concrete situation the reader can picture.
2. `## The idea` — the concept explained without machinery. Use a scenario and
   carry it through. This is the longest section.
3. `## The formulas you need` — the small set of formulas, each with every
   symbol defined in words immediately after it. Never more than six formulas.
4. `## A worked example` — real numbers, every arithmetic step shown, an answer
   at the end, and one sentence saying what the answer means.
5. `## Common mistakes` — three to five bullets naming errors a student makes
   in this exact topic.
6. `## Stepping up` — one paragraph, 60 to 120 words, naming precisely what the
   undergraduate tier adds and why the reader might want it. Name the thing
   that was left out.

Body length: 700 to 1200 words, plus mathematics.

### `undergrad.md`

Written for someone taking a first proper course in probability and
mathematical statistics. They have multivariable calculus and can follow a
derivation. They have not seen measure theory.

Required sections, in this order:

1. An opening paragraph with no heading.
2. `## What you already know` — at most five bullets, each a stated fact the
   chapter builds on, not an explanation of it.
3. The substance, in as many `##` sections as the material needs. Derive the
   results the reader will use. A derivation that no later section needs
   belongs in one line with a pointer to the book.
4. `## Assumptions and when they fail` — state each condition the results need,
   and what goes wrong when it does not hold.
5. `## A worked example` — a full example with numbers, or a short Python block
   that computes the quantity from a small dataset.
6. `## Stepping up` — one paragraph, 60 to 120 words, on what the postgraduate
   tier adds.

Body length: 900 to 1500 words, plus mathematics.

### `postgrad.md`

Written for a graduate student in a mathematical statistics sequence. They know
measure-theoretic probability exists and can read a theorem statement. They
want the general result, its conditions, and why the proof works.

Required sections, in this order:

1. An opening paragraph with no heading.
2. `## What you already know` — at most five bullets.
3. The substance, in as many `##` sections as the material needs. State results
   as theorems in prose: name the conditions, state the conclusion, then give
   the one step that carries the proof. A six-line proof becomes the line that
   explains why it holds plus a pointer to Casella and Berger or Marden.
4. `## Where the conditions bite` — the counterexample or the regularity
   condition that people forget, and what fails without it.
5. `## Stepping up` — one paragraph, 60 to 120 words, on what the research tier
   adds.

Body length: 900 to 1500 words, plus mathematics.

### `research.md`

Written for a PhD student choosing problems. Two readers share this tier: one
wants to do theoretical statistics, one wants to do machine learning research.
Serve both.

Required sections, in this order:

1. An opening paragraph with no heading, naming what is settled and what is not.
2. `## What is settled` — the results from the postgraduate tier that no longer
   move, stated in two or three sentences, so the reader knows the floor.
3. `## Open questions` — three to five genuinely open problems, each with a
   sentence on why it is hard. Cite a paper for each.
4. `## How to think about this` — the mental moves a theoretical statistician
   makes on this topic. What does a good question here look like? What
   technique do the proofs use? What makes a result publishable rather than
   merely true? Be concrete enough to be actionable.
5. `## In modern machine learning` — where this concept appears in current
   machine learning and large language model research, with at least two papers
   linked. Make the bridge explicit: name the classical object and the object
   it became.
6. `## Where to start reading` — four to eight entries, each a paper or book
   with a link and one sentence on what it gives you.

Body length: 800 to 1400 words.

A URL holding a bracket, which several DOIs do, goes inside angle brackets:
`[title](<https://doi.org/10.1016/S0047-259X(03)00096-4>)`. Without them the
link stops at the first closing bracket and points nowhere.

Draw on the files in `docs/research/`. They hold surveyed, linked literature
notes, and they are the first place to look before you search. Every paper you
cite must have a working link. Do not invent a paper, an author, a year, or an
arXiv number. If you cannot verify a paper, leave it out.

## Problems

The school, undergraduate, and postgraduate tiers carry problems for a reader
to work. A dedicated chapter carries problems for the tiers among these that
its `levels` names, and no others. They live in one optional file per chapter,
`content/chapters/NN-slug/problems.yaml`, and render after "Check yourself"
on those tiers. The research tier carries none. Each tier has three kinds of
problem:

- **Classwork**: two to four problems, solved in full as a teacher would at
  the board.
- **Homework**: four to six problems, which the reader attempts before
  opening anything.
- **Practice**: the pool, 18 to 22 problems. A reader sees five at a time
  and can ask for more. A teacher picks which ones a lesson uses.

The problems are modelled on exam and textbook exercises for each tier. They
are written fresh for this site: the numbers, the wording, and the solutions
are this site's own. A problem may test the same idea as a published problem,
and it never copies one.

- School problems follow CBSE and ISC class 12 statistics and probability,
  and JEE-level probability: numbers, tables, word problems, and
  interpretation, with no calculus beyond class 12.
- Undergraduate problems follow IIT JAM (MS), GATE (ST), ISI and CMI
  entrance papers, and Wackerly's exercises.
- Postgraduate problems follow Casella and Berger, Lehmann, ISI MStat PSB,
  and PhD qualifying exams: general results, proofs, and counterexamples.

### Refs are indexes, so append only

A lesson stores each problem it sets as a ref, `tier:kind:index`, such as
`undergrad:homework:2` or `school:practice:14`. The index counts from 0 in
the order the file lists the problems. Reordering, deleting, or inserting a
problem changes which problem every later ref names, in every lesson that
has already been saved. Never reorder, delete, or rewrite a problem once it
has shipped. Add a problem at the end of its list.

### The file

The file has the following shape:

```yaml
undergrad:
  classwork:
    - title: "Maximum likelihood for a geometric success rate"
      problem: |
        A machine is restarted until it boots. Across $n = 8$ days you record
        the number of attempts, $X_i$, each day ...
      answer: "$\hat p = 8/23 \approx 0.348$."
      solution: |
        The pmf is $p(1-p)^{x-1}$ for $x = 1, 2, \dots$, so ...
  homework: [...]
  practice:
    - title: "Probability that a sample mean exceeds a threshold"
      type: nat
      difficulty: 2
      style: jam
      topics: [sampling-distribution, normal]
      problem: |
        ... Give your answer to three decimal places.
      numeric:
        value: 0.0668
        tolerance: 0.0005
      hint: "Standardise the sample mean first."
      answer: "$P(\bar X > 52) \approx 0.067$."
      solution: |
        ... every step ...
    - title: "Which statements about the sample variance hold"
      type: msq
      difficulty: 1
      style: gate
      topics: [sample-variance]
      problem: |
        ...
      choices:
        - "$\mathbb{E}[S^2] = \sigma^2$"
        - "..."
        - "..."
        - "..."
      correct: [A, C]
      answer: "A and C."
      solution: |
        ...
postgrad:
  classwork: [...]
  homework: [...]
  practice: [...]
school:
  classwork: [...]
  homework: [...]
  practice: [...]
```

Every problem has the following fields:

- `title` is sentence case, under 80 characters, and names what the problem
  asks rather than numbering it.
- `problem` states everything the reader needs: the model, the numbers, and
  exactly what to find or prove. A `nat` problem states the rounding it
  wants, such as "to three decimal places".
- `answer` is the final result in one or two sentences, so a reader can check
  their number without reading the working.
- `solution` is the complete working: every step a reader needs to reproduce
  the answer, and a closing sentence on what the result means or where the
  common error lies.

Every practice problem, and every school problem, also has the following
fields. On an older undergraduate or postgraduate classwork or homework
problem they are optional, and once a problem has any of them it needs all
four:

- `type` is how the problem is answered:
  - `mcq`: one correct choice out of four.
  - `msq`: one or more correct choices out of four.
  - `nat`: a number, which the site checks.
  - `short`: a short worked answer.
  - `proof`: a proof or a counterexample.
- `difficulty` is `1` for routine, `2` for standard, or `3` for hard.
- `style` names the exam or book the problem is modelled on: `cbse`, `isc`,
  `jee`, `jam`, `gate`, `isi`, `cmi`, `qual`, `textbook`, or `applied`.
- `topics` holds one to four short kebab-case tags, such as
  `degrees-of-freedom`.

Some fields depend on the type:

- `choices` holds exactly four choices for an `mcq` or `msq` problem. The site
  labels them A to D, so don't write the letters yourself. An older problem
  with no `type` may hold two to five.
- `correct` lists the correct letters of an `mcq` or `msq` problem: exactly
  one for `mcq`, one or more for `msq`. Each letter names one of the choices.
- `numeric` is a `nat` problem's checked value: `value`, and `tolerance`, the
  absolute distance from `value` that still counts as right. A reader's
  answer is right when it lies within `tolerance` of `value`.
- `hint` is optional, and only homework and practice problems carry one. It is
  one sentence that points at the first step.

A `short` or `proof` problem carries none of `choices`, `correct`, or
`numeric`. The site checks an `mcq`, `msq`, or `nat` answer on the page, and
takes a `short` or `proof` answer as text for the reader to compare with the
answer. The hint, the answer, and the solution open one at a time as the
reader keeps answering (see `docs/TEACHING.md`, "The answer ladder"), so a
hint should help without giving the answer away.

### What a practice pool covers

A tier's pool is a spread, not twenty problems on the easiest section. Aim
for the following mix, which the validator warns about when a pool strays far
from it:

- About 30% `mcq` and `msq`, about 25% `nat`, and the rest `short`, `proof`,
  and data interpretation.
- Difficulties spread roughly 30%, 45%, and 25% over 1, 2, and 3.
- At least three different styles.
- Every core section of the tier, not just the first.

### Writing the YAML

Write `problem`, `hint`, and `solution` as YAML block scalars (`|`). Inside a
block scalar, a backslash is a backslash, so KaTeX needs no escaping. A
single-line value holding a colon must be quoted.

Every number in an answer, a solution, a `numeric` value, and a `correct`
list must be checked by computing it or by simulation. Every claim in a
solution carries the same accuracy burden as the chapter itself.

## Going deeper

Each tier the chapter is written at can have a "Going deeper" file,
`deep/<tier>.md`, and no other tier can. The file holds what
the core tier had no room for: full derivations and proofs, a second and a
third worked example with every step, counterexamples, where the assumptions
break with a concrete case, computational notes, history where it explains
the idea, connections to other chapters, and, at the research tier, proof
techniques and a map of the literature. It appears in the web book after the
core body, under a "Going deeper" heading. The PDF build leaves it out.

The front matter names the tier, an honest reading time, and what you
researched:

```yaml
---
tier: undergrad
minutes: 24
sources:
  - title: "MIT 18.650 Statistics for Applications, lecture 4 notes"
    url: "https://ocw.mit.edu/..."
---
```

`tier` matches the filename, `minutes` is a whole number, and each source
has a `title` and a `url` that loads.

The body follows these rules:

- Three to seven `##` sections. No `##` heading repeats a `##` heading in the
  same tier's core file.
- The last section is `## Further reading`, with three to six annotated
  links: textbook sections, open lecture notes, and papers. Every link must
  load.
- Prose, excluding mathematics, runs to the following lengths. Under the
  minimum fails, and over the maximum warns.

  | Tier | Words |
  |---|---|
  | School | 1200 to 2200 |
  | Undergraduate | 1800 to 3200 |
  | Postgraduate | 2000 to 3500 |
  | Research | 1500 to 3000 |

- Never contradict the core tier. Extend it, in the same notation.
- Keep to the tier's level. School deep content has no calculus beyond class
  12, and undergraduate deep content has no measure theory. Postgraduate
  deep content may use it.
- Link to another chapter as `[chapter title](/book/NN-slug)`. The validator
  checks that the chapter exists.
- A short Python block in a `python` fence is allowed. Demos from the
  registry go in a `demo` fence, as in the core files, at most two per file.

A deep section's id starts `d-`, where a core section's starts `s-`, so the
two files can't give one id twice. Lessons store these ids, so renaming a deep
heading drops it from any lesson that chose it.

## Prose style

Follow the Google developer documentation style guide.

- Address the reader as "you". Active voice. Present tense.
- One idea per sentence. Split any sentence that needs a second comma-spliced
  clause to land.
- Sentence case for every heading.
- Serial commas. Em dashes with no surrounding spaces.
- Code, filenames, and identifiers in code font.
- Do not use `simply`, `just`, `easily`, `obviously`, `note that`, `e.g.`,
  `i.e.`, `etc.`, `of course`, `clearly`.
- Do not use words that rot: `currently`, `now`, `new`, `latest`, `recently`,
  `state of the art`. On the research tier, write "as of 2026" once if you need
  to date a claim.
- Introduce every list, table, and code block with a complete sentence.
- British or American spelling: use British, matching `summarise`,
  `generalised`, `behaviour`. The curriculum slugs use it, so the prose does
  too.

Do not pad. Cutting a derivation is not permission to fill the space with
prose.

## Notation

Every chapter shares these symbols. Use them, and define anything else
you introduce.

| Symbol | Meaning |
|---|---|
| $X, Y, Z$ | Random variables. $\mathbf{X}$ for a random vector. |
| $x, y, z$ | Observed values. |
| $X_1,\dots,X_n$ | A random sample of size $n$. |
| $\theta$ | A parameter. $\Theta$ for the parameter space. |
| $\hat\theta$ | An estimator of $\theta$. |
| $\mu, \sigma^2$ | Population mean and variance. |
| $\bar X, S^2$ | Sample mean and sample variance, with $S^2$ dividing by $n-1$. |
| $F(x), f(x), p(x)$ | Distribution function, density, mass function. |
| $\mathbb{E}[\cdot], \operatorname{Var}(\cdot), \operatorname{Cov}(\cdot,\cdot)$ | Expectation, variance, covariance. |
| $L(\theta \mid x), \ell(\theta \mid x)$ | Likelihood and log-likelihood. |
| $I(\theta)$ | Fisher information. |
| $H_0, H_1$ | Null and alternative hypotheses. |
| $\alpha, \beta$ | Type I error rate, Type II error rate. Power is $1-\beta$. $\beta(\theta)$ with an argument is the power function; $\beta$ alone is the Type II error rate at a named alternative, $\beta = 1-\beta(\theta_1)$. |
| $\Phi, \phi$ | Standard normal distribution function and density. |
| $z_\alpha, t_{n,\alpha}, \chi^2_{k,\alpha}$ | Upper-tail critical values. |
| $\xrightarrow{p}, \xrightarrow{d}$ | Convergence in probability, convergence in distribution. |

Write mathematics in KaTeX: `$inline$` and `$$display$$`. The renderer loads
`remark-math` and `rehype-katex`, so use KaTeX-supported commands only.
`\operatorname`, `\mathbb`, `\mathcal`, `\begin{bmatrix}`, `\begin{aligned}`,
`\top`, `\lVert`, `\xrightarrow`, and `\operatorname*{arg\,max}` all work.
`\label`, `\tag`, and `\require` do not.

## Interactive demos

A tier body places a demo with a fenced block tagged `demo` holding JSON:

````
```demo
{ "id": "clt-sampler", "caption": "Draw samples and watch the mean settle into a normal shape." }
```
````

`caption` is one sentence, required, and it says what the reader should do or
notice. A demo never replaces an explanation: the text around it must stand on
its own for a reader whose browser blocks scripts.

These ids exist. The validator rejects any other id.

| Id | What it does | Natural home |
|---|---|---|
| `dice-and-frequencies` | Rolls dice and watches relative frequency approach probability. | 05 |
| `lln-running-mean` | Plots a running mean against the true mean as $n$ grows. | 12 |
| `clt-sampler` | Samples from a skewed, uniform, or bimodal population and builds the sampling distribution of $\bar X$. | 11, 12 |
| `distribution-explorer` | Shows pmfs and pdfs of the standard families under parameter sliders. | 09 |
| `correlation-scatter` | Generates scatter plots at a chosen correlation, including cases where $r$ misleads. | 03 |
| `least-squares-line` | Lets the reader drag points and watch the fitted line, residuals, and $R^2$ move. | 04, 22 |
| `bayes-updater` | Updates a Beta prior with binomial data. | 06, 17 |
| `power-and-p` | Overlays the null and alternative distributions under sliders for $\alpha$, effect size, and $n$. | 18, 19 |
| `confidence-coverage` | Draws many samples, builds an interval from each, and counts coverage. | 16 |
| `likelihood-curve` | Plots the log-likelihood for a sample, marks the maximum, and shows curvature as information. | 14 |
| `multiple-testing` | Runs many tests at once and compares Bonferroni against Benjamini-Hochberg. | 21 |
| `bootstrap-resampler` | Resamples a small dataset and builds the bootstrap distribution of a statistic. | 24 |
| `bias-variance` | Fits polynomials of increasing degree and plots training against test error. | 25 |

Use at most two demos in one tier file, and none on the research tier unless
the demo is the point.

## Code blocks

Python examples use `numpy` and `scipy.stats` only, and stay under twenty
lines. They illustrate a computation, never a full library implementation. Tag
every block with its language. Code is not executed anywhere on this site, so
it must read correctly rather than run correctly, but write it so it would run.

## Mathematical accuracy

Every result, formula, condition, and claim about a rate must be correct. A
tier that states a result without deriving it carries the same burden as one
that derives it: if it is on the page, it is right.

Simplifying for a lower tier means leaving out conditions, not changing
conclusions. If a result needs finite variance, the school tier may not mention
finite variance, but it must not state the result for a case where it fails.
When you are tempted to write something false-but-simple, write something true
and narrower instead.

The tiers must agree. A formula on `school.md` appears again on `undergrad.md`
as the same formula with its conditions attached. If you find yourself
contradicting the tier below, fix the tier below.

## Validate what you write

```bash
python3 scripts/check_content.py 11-sampling-distributions
```

Omit the slug to check every chapter. The script checks the front matter, the
required sections in order, the word counts, the demo ids, the notation, the
banned words, and that `builds_on` and `leads_to` exist on every chapter. It
checks `levels`, that the tier files match it exactly, and that `minutes`,
`problems.yaml`, and `deep/` name no tier outside it. It checks
`problems.yaml` for the counts and the fields each type needs, and each
`deep/` file for its front matter, sections, length, and further reading. A
tier or kind that isn't written yet is a warning rather than a failure. The
script runs in CI on every push.
