# Curriculum

Twenty-eight chapters, in seven parts. Each chapter is one directory under
`content/chapters/` holding a shared opening and four tier files: `school.md`,
`undergrad.md`, `postgrad.md`, and `research.md`.

The chapters run in one order, and that order is the argument. Each chapter
opens with a question the chapter before it could not answer, and closes by
handing the next chapter a question of its own. A reader who stays on one tier
reads a complete book at that level. A reader who climbs tiers within a chapter
reads the same idea four times, each time with the scaffolding the level below
had to leave out.

## The four tiers

| Tier | Reader | Source text | What it gives |
|---|---|---|---|
| `school` | Class 12, Indian schooling | `12.pdf` | The idea in plain words, the formulas, one worked example with numbers. |
| `undergrad` | Undergraduate | `wackerly.pdf`, `weiss.pdf` | The derivation, the assumptions, and what breaks when they fail. |
| `postgrad` | Postgraduate | `casella-berger.pdf`, `mathstat.pdf` | The theorem, the proof idea, the general framework it sits in. |
| `research` | PhD and beyond | The literature | What is open, how to think about it, and where the concept turns up in modern machine learning. |

## Part 1 — Reading data

You have numbers in front of you and a question about a world you cannot see
all of. This part is what you do before probability arrives.

| # | Slug | Title | The question it answers |
|---|---|---|---|
| 1 | `01-what-statistics-answers` | What statistics answers | What can you learn about a whole population from a handful of it? |
| 2 | `02-summarising-one-variable` | Summarising one variable | Which few numbers can stand in for a thousand? |
| 3 | `03-correlation` | Correlation | How do you measure whether two things move together? |
| 4 | `04-fitting-a-line` | Fitting a line | Given one measurement, what is your best guess at the other? |

## Part 2 — The language of uncertainty

A fitted line is a guess. To say how good a guess, you need arithmetic for
things you do not know, and that arithmetic is probability.

| # | Slug | Title | The question it answers |
|---|---|---|---|
| 5 | `05-probability-as-measure` | Probability as a measure | What does a number between zero and one attached to an event mean? |
| 6 | `06-conditioning-and-bayes` | Conditioning and Bayes | How should evidence change what you believe? |
| 7 | `07-random-variables` | Random variables | How do you turn an uncertain outcome into a number you can calculate with? |
| 8 | `08-expectation-and-moments` | Expectation and moments | What is a random quantity worth on average, and how far does it stray? |

## Part 3 — Distributions and limits

A few shapes describe most of what you meet, and one theorem explains why
almost everything turns normal once the sample is large.

| # | Slug | Title | The question it answers |
|---|---|---|---|
| 9 | `09-the-standard-families` | The standard families | Which distributions keep appearing, and why those? |
| 10 | `10-several-variables-at-once` | Several variables at once | What happens when the quantities you care about are tangled together? |
| 11 | `11-sampling-distributions` | Sampling distributions | If a statistic is computed from random data, what is the statistic's own distribution? |
| 12 | `12-large-samples` | Large samples | Why does nearly everything become normal when the sample is big enough? |

## Part 4 — Estimation

The sampling distribution turns a guess into a quantity with known behaviour.
This part is how you build guesses worth making.

| # | Slug | Title | The question it answers |
|---|---|---|---|
| 13 | `13-what-makes-an-estimator-good` | What makes an estimator good | You have several recipes for guessing a parameter. Which do you use? |
| 14 | `14-likelihood` | Likelihood | Which parameter value makes the data you actually saw least surprising? |
| 15 | `15-sufficiency-and-data-reduction` | Sufficiency and data reduction | How much of your data can you throw away and lose nothing? |
| 16 | `16-confidence-intervals` | Confidence intervals | How do you report a guess together with how wrong it might be? |
| 17 | `17-the-bayesian-account` | The Bayesian account | What changes when the parameter itself has a distribution? |

## Part 5 — Testing

Estimation answers "how much". Testing answers "is there anything there at
all", and it is the part of statistics that goes wrong most often in public.

| # | Slug | Title | The question it answers |
|---|---|---|---|
| 18 | `18-hypothesis-tests` | Hypothesis tests | When is a difference big enough to believe? |
| 19 | `19-optimal-tests` | Optimal tests | Among all tests with the same error rate, which one is the most powerful? |
| 20 | `20-counts-and-categories` | Counts and categories | How do you test a claim when the data are counts in boxes? |
| 21 | `21-many-tests-at-once` | Many tests at once | What breaks when you run a thousand tests? |

## Part 6 — Models

One test compares two groups. A model describes a whole relationship, and
every test so far turns out to be a special case of one.

| # | Slug | Title | The question it answers |
|---|---|---|---|
| 22 | `22-the-linear-model` | The linear model | How do you fit and test a relationship with many inputs at once? |
| 23 | `23-generalised-linear-models` | Generalised linear models | What do you do when the response is a count, or a yes or no? |
| 24 | `24-resampling-and-rank-methods` | Resampling and rank methods | What can you still conclude if you refuse to assume a distribution? |

## Part 7 — Statistics at scale

Everything above assumed you had one model, one question, and data that arrived
all at once. Drop those assumptions and you reach the statistics of the present
day.

| # | Slug | Title | The question it answers |
|---|---|---|---|
| 25 | `25-model-selection-and-regularisation` | Model selection and regularisation | How do you choose among models without fooling yourself? |
| 26 | `26-causal-questions` | Causal questions | When does a fitted relationship tell you what would happen if you intervened? |
| 27 | `27-data-in-time` | Data in time | What changes when the observations arrive in order? |
| 28 | `28-statistics-inside-language-models` | Statistics inside language models | Where is all of this hiding inside a model that predicts the next token? |

## The thread

Every chapter's front matter carries a `builds_on` line and a `leads_to` line.
The reader sees both, at the top and the bottom of every chapter, on every
tier. Those two sentences are what makes twenty-eight chapters one book rather
than twenty-eight articles, so they are checked by `scripts/check_content.py`
and they must join up: chapter `n`'s `leads_to` and chapter `n+1`'s `builds_on`
describe the same handover from the two sides.
