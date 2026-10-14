# Curriculum

52 chapters, in seven parts. Each chapter is one directory under
`content/chapters/` holding a shared opening and a tier file for each level it
is written at: `school.md`, `undergrad.md`, `postgrad.md`, and `research.md`.

The chapters run in one order, and that order is the argument. Each chapter
opens with a question the chapter before it could not answer, and closes by
handing the next chapter a question of its own. A reader who stays on one tier
reads a complete book at that level. A reader who climbs tiers within a chapter
reads the same idea four times, each time with the scaffolding the level below
had to leave out.

Most chapters are written at all four tiers. A topic that belongs to some
levels only, such as design of experiments at undergraduate and postgraduate
or index numbers at school, is a dedicated chapter: its `chapter.md` lists
its tiers in `levels`, and it holds a tier file for each of those alone. A
dedicated chapter can take a letter after its number, such as
`22a-analysis-of-variance`, to sit between two chapters without renaming
either. A reader on one tier sees the chapters written at that tier, numbered
among themselves. For the exact rules, see
[CONTENT_CONTRACT.md](CONTENT_CONTRACT.md#chaptermd).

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

| # | Slug | Title | Levels | The question it answers |
|---|---|---|---|---|
| 1 | `01-what-statistics-answers` | What statistics answers | All four | What can you learn about a whole population from a handful of it? |
| 1a | `01a-collecting-data` | Collecting data | School | Which people do you ask, and how do you ask them, so that the answers mean something? |
| 1b | `01b-organising-and-presenting-data` | Organising and presenting data | School | Before you summarise a pile of numbers, how do you see its shape? |
| 2 | `02-summarising-one-variable` | Summarising one variable | All four | Which few numbers can stand in for a thousand? |
| 2a | `02a-grouped-data-and-dispersion` | Grouped data and dispersion | School | If your data arrives as a frequency table, how do you still find its centre and spread? |
| 3 | `03-correlation` | Correlation | All four | How do you measure whether two things move together? |
| 4 | `04-fitting-a-line` | Fitting a line | All four | Given one measurement, what is your best guess at the other? |

## Part 2 — The language of uncertainty

A fitted line is a guess. To say how good a guess, you need arithmetic for
things you do not know, and that arithmetic is probability.

| # | Slug | Title | Levels | The question it answers |
|---|---|---|---|---|
| 5 | `05-probability-as-measure` | Probability as a measure | All four | What does a number between zero and one attached to an event mean? |
| 5a | `05a-counting` | Counting | School, Undergrad | How many ways can it happen, without listing them all? |
| 6 | `06-conditioning-and-bayes` | Conditioning and Bayes | All four | How should evidence change what you believe? |
| 7 | `07-random-variables` | Random variables | All four | How do you turn an uncertain outcome into a number you can calculate with? |
| 8 | `08-expectation-and-moments` | Expectation and moments | All four | What is a random quantity worth on average, and how far does it stray? |

## Part 3 — Distributions and limits

A few shapes describe most of what you meet, and one theorem explains why
almost everything turns normal once the sample is large.

| # | Slug | Title | Levels | The question it answers |
|---|---|---|---|---|
| 9 | `09-the-standard-families` | The standard families | All four | Which distributions keep appearing, and why those? |
| 10 | `10-several-variables-at-once` | Several variables at once | All four | What happens when the quantities you care about are tangled together? |
| 10a | `10a-transformations-and-generating-functions` | Transformations and generating functions | Undergrad | You know how X and Y are distributed, so how is X + Y, X/Y, or a random number of copies of X distributed? |
| 11 | `11-sampling-distributions` | Sampling distributions | All four | If a statistic is computed from random data, what is the statistic's own distribution? |
| 12 | `12-large-samples` | Large samples | All four | Why does nearly everything become normal when the sample is big enough? |
| 12a | `12a-simulation-and-monte-carlo` | Simulation and Monte Carlo | Undergrad | When an integral or a probability is too hard to work out, can you roll the dice a million times instead? |
| 12b | `12b-markov-chains-and-stochastic-processes` | Markov chains and stochastic processes | Undergrad, Postgrad | If tomorrow depends only on today, where does the system end up in the long run? |

## Part 4 — Estimation

The sampling distribution turns a guess into a quantity with known behaviour.
This part is how you build guesses worth making.

| # | Slug | Title | Levels | The question it answers |
|---|---|---|---|---|
| 13 | `13-what-makes-an-estimator-good` | What makes an estimator good | All four | You have several recipes for guessing a parameter. Which do you use? |
| 14 | `14-likelihood` | Likelihood | All four | Which parameter value makes the data you actually saw least surprising? |
| 15 | `15-sufficiency-and-data-reduction` | Sufficiency and data reduction | All four | How much of your data can you throw away and lose nothing? |
| 16 | `16-confidence-intervals` | Confidence intervals | All four | How do you report a guess together with how wrong it might be? |
| 16a | `16a-survey-sampling` | Survey sampling | Undergrad, Postgrad | How can a few thousand interviews describe a country of a billion people, and why does how you pick them matter more than how many? |
| 17 | `17-the-bayesian-account` | The Bayesian account | All four | What changes when the parameter itself has a distribution? |
| 17a | `17a-monte-carlo-and-mcmc` | Markov chain Monte Carlo and variational inference | Postgrad, Research | If the posterior has no formula, how do you compute anything from it, and how do you know the answer is right? |

## Part 5 — Testing

Estimation answers "how much". Testing answers "is there anything there at
all", and it is the part of statistics that goes wrong most often in public.

| # | Slug | Title | Levels | The question it answers |
|---|---|---|---|---|
| 18 | `18-hypothesis-tests` | Hypothesis tests | All four | When is a difference big enough to believe? |
| 19 | `19-optimal-tests` | Optimal tests | All four | Among all tests with the same error rate, which one is the most powerful? |
| 20 | `20-counts-and-categories` | Counts and categories | All four | How do you test a claim when the data are counts in boxes? |
| 21 | `21-many-tests-at-once` | Many tests at once | All four | What breaks when you run a thousand tests? |
| 21a | `21a-statistical-quality-control` | Statistical quality control | Undergrad | A machine fills 500 ml bottles. When should the operator stop the line? |
| 21b | `21b-anytime-valid-inference` | Anytime-valid inference and e-values | Research | Can you check your results after every new data point and still trust the answer? |

## Part 6 — Models

One test compares two groups. A model describes a whole relationship, and
every test so far turns out to be a special case of one.

| # | Slug | Title | Levels | The question it answers |
|---|---|---|---|---|
| 22 | `22-the-linear-model` | The linear model | All four | How do you fit and test a relationship with many inputs at once? |
| 22a | `22a-analysis-of-variance` | Analysis of variance | Undergrad | Four fertilisers give four different average yields. Which of them really differ, and by how much? |
| 22b | `22b-design-of-experiments` | Design of experiments | Undergrad, Postgrad, Research | If you get to choose which plots, patients, or users receive which treatment, how should you choose? |
| 22c | `22c-multivariate-analysis` | Multivariate analysis | Postgrad, Research | How do you test and summarise data when every observation is a list of measurements rather than one number? |
| 23 | `23-generalised-linear-models` | Generalised linear models | All four | What do you do when the response is a count, or a yes or no? |
| 23a | `23a-mixed-and-hierarchical-models` | Mixed and hierarchical models | Postgrad | What do you do when observations come in groups that share something you never measured? |
| 23b | `23b-survival-analysis` | Survival analysis | Postgrad | How do you estimate how long things last when most of them haven't failed yet? |
| 23c | `23c-missing-data-and-em` | Missing data and the EM algorithm | Postgrad | What can you still learn from a dataset when some of the values you meant to record never arrived? |
| 24 | `24-resampling-and-rank-methods` | Resampling and rank methods | All four | What can you still conclude if you refuse to assume a distribution? |
| 24a | `24a-distribution-free-tests` | Distribution-free tests | Undergrad | Which tests still work when you can't say what shape your data have? |
| 24b | `24b-nonparametric-curve-estimation` | Nonparametric curve estimation | Postgrad, Research | How do you estimate a whole curve from data without assuming its shape, and how fast can anyone do it? |
| 24c | `24c-empirical-processes-and-m-estimation` | Empirical processes and M-estimation | Postgrad | When does a sample average settle down for every function in a class at once, and what does that buy an estimator found by optimising? |

## Part 7 — Statistics at scale

Everything above assumed you had one model, one question, and data that arrived
all at once. Drop those assumptions and you reach the statistics of the present
day.

| # | Slug | Title | Levels | The question it answers |
|---|---|---|---|---|
| 25 | `25-model-selection-and-regularisation` | Model selection and regularisation | All four | How do you choose among models without fooling yourself? |
| 25a | `25a-conformal-prediction` | Conformal prediction | Research | Can you put an honest error bar on a prediction from a model you know is wrong? |
| 25b | `25b-high-dimensional-inference` | High-dimensional inference | Research | Can you still trust a confidence interval when a model has nearly as many parameters as data points? |
| 26 | `26-causal-questions` | Causal questions | All four | When does a fitted relationship tell you what would happen if you intervened? |
| 27 | `27-data-in-time` | Data in time | All four | What changes when the observations arrive in order? |
| 27a | `27a-index-numbers-and-official-statistics` | Index numbers and official statistics | School, Undergrad | Prices rose 6% this year. Whose shopping basket, compared with which year? |
| 27b | `27b-extremes-and-heavy-tails` | Extremes and heavy tails | Postgrad | How do you estimate the size of a flood bigger than any you have ever recorded? |
| 28 | `28-statistics-inside-language-models` | Statistics inside language models | All four | Where is all of this hiding inside a model that predicts the next token? |
| 28a | `28a-privacy-and-statistics` | Differential privacy and statistics | Research | Can you publish what a dataset says about everyone without revealing anything about anyone in it? |

## The thread

Every chapter's front matter carries a `builds_on` line and a `leads_to` line.
The reader sees both, at the top and the bottom of every chapter, on every
tier. Those two sentences are what makes the chapters one book rather
than a pile of articles, so they are checked by `scripts/check_content.py`
and they must join up: chapter `n`'s `leads_to` and chapter `n+1`'s `builds_on`
describe the same handover from the two sides.
