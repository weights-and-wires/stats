# The thread

The front matter of every `chapter.md`, written out in full.

Twenty-eight chapters only read as one book if each one inherits the question
the chapter before it left open. That handover cannot be decided chapter by
chapter, so it is decided here, once, and an author copies their chapter's
block verbatim into `content/chapters/NN-slug/chapter.md`.

Change nothing in a block except by changing it here first, and when you change
a `leads_to` you change the next chapter's `builds_on` in the same edit.

## Part 1 — Reading data

```yaml
title: What statistics answers
slug: 01-what-statistics-answers
part: "Part 1 — Reading data"
question: "What can you learn about a whole population from a handful of it?"
summary: Populations, samples, and why a well-drawn handful tells you about a whole you will never see.
builds_on: ""
leads_to: "A sample is only useful once you can compress it into a few numbers, so the next chapter asks which numbers are worth keeping."
minutes:
  school: 10
  undergrad: 14
  postgrad: 18
  research: 14
```

```yaml
title: Summarising one variable
slug: 02-summarising-one-variable
part: "Part 1 — Reading data"
question: "Which few numbers can stand in for a thousand?"
summary: Centre, spread, and shape — what each summary keeps, what it discards, and which ones a single odd value destroys.
builds_on: "You have a sample standing in for a population you cannot see, and the sample is too long to read."
leads_to: "Summarising variables one at a time hides the thing most questions are about, which is how two quantities move together."
minutes:
  school: 12
  undergrad: 16
  postgrad: 18
  research: 14
```

```yaml
title: Correlation
slug: 03-correlation
part: "Part 1 — Reading data"
question: "How do you measure whether two things move together?"
summary: Covariance, the correlation coefficient, and the several ways a single number for "related" lies to you.
builds_on: "Summaries of one variable at a time say nothing about how two quantities move together."
leads_to: "Correlation says how tightly two quantities move together, and it does not hand you a rule for predicting one from the other."
minutes:
  school: 13
  undergrad: 17
  postgrad: 19
  research: 15
```

```yaml
title: Fitting a line
slug: 04-fitting-a-line
part: "Part 1 — Reading data"
question: "Given one measurement, what is your best guess at the other?"
summary: Least squares, residuals, and why a fitted line always pulls its predictions back towards the mean.
builds_on: "Correlation measures the strength of a linear relationship without giving you the line."
leads_to: "A fitted line is a guess, and calling a guess good means saying how it would behave on data you have not seen, which needs a language for uncertainty."
minutes:
  school: 14
  undergrad: 18
  postgrad: 20
  research: 15
```

## Part 2 — The language of uncertainty

```yaml
title: Probability as a measure
slug: 05-probability-as-measure
part: "Part 2 — The language of uncertainty"
question: "What does a number between zero and one attached to an event mean?"
summary: Sample spaces, events, and the three axioms that make everything later in the book provable rather than merely plausible.
builds_on: "Saying how good a guess is means reasoning about data you have not seen, and that needs its own arithmetic."
leads_to: "Most probabilities worth having are not fixed, because they change the moment you learn something."
minutes:
  school: 12
  undergrad: 17
  postgrad: 22
  research: 16
```

```yaml
title: Conditioning and Bayes
slug: 06-conditioning-and-bayes
part: "Part 2 — The language of uncertainty"
question: "How should evidence change what you believe?"
summary: Conditional probability, independence, the law of total probability, and Bayes' rule as the arithmetic of learning.
builds_on: "The axioms hand you probabilities for events, and evidence arrives in pieces that change them."
leads_to: "Events are a clumsy thing to calculate with, and nearly every question is really about a number attached to the outcome."
minutes:
  school: 13
  undergrad: 17
  postgrad: 21
  research: 16
```

```yaml
title: Random variables
slug: 07-random-variables
part: "Part 2 — The language of uncertainty"
question: "How do you turn an uncertain outcome into a number you can calculate with?"
summary: Random variables, mass functions, densities, and the distribution function that describes discrete and continuous cases at once.
builds_on: "Reasoning about events one at a time does not scale, and the questions you ask are about numbers."
leads_to: "Once outcomes are numbers you can ask what they are worth on average, and how far from that average they wander."
minutes:
  school: 12
  undergrad: 16
  postgrad: 21
  research: 15
```

```yaml
title: Expectation and moments
slug: 08-expectation-and-moments
part: "Part 2 — The language of uncertainty"
question: "What is a random quantity worth on average, and how far does it stray?"
summary: Expectation, variance, moment generating functions, and the inequalities that bound a tail when you know almost nothing else.
builds_on: "A distribution says everything about a random variable, which is more than you can hold in your head at once."
leads_to: "A handful of distributions account for most of what you meet, and moments are how you tell them apart."
minutes:
  school: 13
  undergrad: 18
  postgrad: 22
  research: 16
```

## Part 3 — Distributions and limits

```yaml
title: The standard families
slug: 09-the-standard-families
part: "Part 3 — Distributions and limits"
question: "Which distributions keep appearing, and why those?"
summary: Bernoulli to beta — where each family comes from, what its parameters do, and the relationships that connect them.
builds_on: "You can compute a mean and a variance for any distribution, and only a few distributions keep turning up."
leads_to: "Real questions involve several quantities at once, and every family so far describes one variable on its own."
minutes:
  school: 14
  undergrad: 19
  postgrad: 21
  research: 15
```

```yaml
title: Several variables at once
slug: 10-several-variables-at-once
part: "Part 3 — Distributions and limits"
question: "What happens when the quantities you care about are tangled together?"
summary: Joint, marginal, and conditional distributions, covariance, independence, and how a function of several variables gets its own distribution.
builds_on: "The standard families each describe one quantity, and the questions worth asking involve several."
leads_to: "A statistic computed from a sample is exactly such a function of many random variables, so it has a distribution of its own."
minutes:
  school: 13
  undergrad: 20
  postgrad: 24
  research: 16
```

```yaml
title: Sampling distributions
slug: 11-sampling-distributions
part: "Part 3 — Distributions and limits"
question: "If a statistic is computed from random data, what is the statistic's own distribution?"
summary: The sampling distribution of the mean and the variance, and the chi-square, t, and F distributions they generate.
builds_on: "A statistic is a function of many random variables, so it inherits a distribution from them."
leads_to: "Those exact results all assume a normal population, and the reason they survive when nothing is normal is a theorem about large samples."
minutes:
  school: 13
  undergrad: 19
  postgrad: 23
  research: 16
```

```yaml
title: Large samples
slug: 12-large-samples
part: "Part 3 — Distributions and limits"
question: "Why does nearly everything become normal when the sample is big enough?"
summary: Convergence in probability and in distribution, the laws of large numbers, the central limit theorem, and the delta method.
builds_on: "The exact sampling distributions assume a normal population, and almost no real population is normal."
leads_to: "Knowing how a statistic behaves lets you ask the question estimation is built on, which is which statistic to use as a guess at all."
minutes:
  school: 14
  undergrad: 20
  postgrad: 25
  research: 18
```

## Part 4 — Estimation

```yaml
title: What makes an estimator good
slug: 13-what-makes-an-estimator-good
part: "Part 4 — Estimation"
question: "You have several recipes for guessing a parameter. Which do you use?"
summary: Bias, variance, mean squared error, consistency, and efficiency — the vocabulary for preferring one guess to another.
builds_on: "You know how a statistic behaves in repeated sampling, which is what lets you compare statistics as guesses."
leads_to: "Comparing guesses is not the same as producing one, and a single principle generates a guess for almost any model."
minutes:
  school: 12
  undergrad: 18
  postgrad: 23
  research: 17
```

```yaml
title: Likelihood
slug: 14-likelihood
part: "Part 4 — Estimation"
question: "Which parameter value makes the data you actually saw least surprising?"
summary: The likelihood function, maximum likelihood estimation, the score, Fisher information, and what happens to all three as the sample grows.
builds_on: "You can rank estimators once you have them, and you still need a way to produce one."
leads_to: "The likelihood keeps depending on the data through only a few numbers, and that observation has a name and a theory behind it."
minutes:
  school: 13
  undergrad: 20
  postgrad: 25
  research: 19
```

```yaml
title: Sufficiency and data reduction
slug: 15-sufficiency-and-data-reduction
part: "Part 4 — Estimation"
question: "How much of your data can you throw away and lose nothing?"
summary: Sufficiency, the factorisation theorem, Rao-Blackwell, completeness, and the lower bound every unbiased estimator obeys.
builds_on: "The likelihood of a whole sample often depends on the data through a handful of numbers."
leads_to: "A best single number is still a single number, and a reader is owed some sense of how wrong it might be."
minutes:
  school: 11
  undergrad: 19
  postgrad: 25
  research: 18
```

```yaml
title: Confidence intervals
slug: 16-confidence-intervals
part: "Part 4 — Estimation"
question: "How do you report a guess together with how wrong it might be?"
summary: Pivots, inversion, coverage, and the precise and frequently mangled meaning of ninety-five per cent confidence.
builds_on: "A point estimate hides how far the data actually pinned the parameter down."
leads_to: "The awkwardness of a confidence statement comes from holding the parameter fixed, and there is a coherent alternative."
minutes:
  school: 13
  undergrad: 19
  postgrad: 23
  research: 17
```

```yaml
title: The Bayesian account
slug: 17-the-bayesian-account
part: "Part 4 — Estimation"
question: "What changes when the parameter itself has a distribution?"
summary: Priors, posteriors, conjugacy, credible intervals, and the decision theory that says when shrinking a guess pays.
builds_on: "Confidence is a statement about a procedure rather than about a parameter, which is not the statement most readers want."
leads_to: "Estimation answers how much. A different question asks whether there is anything there at all."
minutes:
  school: 12
  undergrad: 19
  postgrad: 25
  research: 19
```

## Part 5 — Testing

```yaml
title: Hypothesis tests
slug: 18-hypothesis-tests
part: "Part 5 — Testing"
question: "When is a difference big enough to believe?"
summary: Null and alternative hypotheses, the two kinds of error, the p-value, and power, with the misreading that follows each.
builds_on: "Estimating a quantity is not the same as deciding whether it differs from nothing at all."
leads_to: "Any rule that rejects five per cent of the time under the null is a valid test, which leaves open which one to use."
minutes:
  school: 14
  undergrad: 19
  postgrad: 22
  research: 18
```

```yaml
title: Optimal tests
slug: 19-optimal-tests
part: "Part 5 — Testing"
question: "Among all tests with the same error rate, which one is the most powerful?"
summary: The Neyman-Pearson lemma, monotone likelihood ratios, uniformly most powerful tests, and the likelihood ratio, Wald, and score trio.
builds_on: "Many different tests hold the same error rate, and they do not detect the same departures."
leads_to: "The optimality theory assumes a parameter you can slide continuously, and a great deal of real data arrives as counts in categories."
minutes:
  school: 11
  undergrad: 19
  postgrad: 25
  research: 18
```

```yaml
title: Counts and categories
slug: 20-counts-and-categories
part: "Part 5 — Testing"
question: "How do you test a claim when the data are counts in boxes?"
summary: The multinomial model, Pearson's chi-square, goodness of fit, tests of independence, and where the approximation gives out.
builds_on: "The optimality theory assumes a continuous parameter, and much real data arrives as counts in categories."
leads_to: "Every test so far has been one test, and running many at once breaks the guarantee each one gives on its own."
minutes:
  school: 14
  undergrad: 18
  postgrad: 21
  research: 16
```

```yaml
title: Many tests at once
slug: 21-many-tests-at-once
part: "Part 5 — Testing"
question: "What breaks when you run a thousand tests?"
summary: Family-wise error, the false discovery rate, Bonferroni and Benjamini-Hochberg, and what the replication crisis actually was.
builds_on: "Each test controls its own error rate, and nothing so far controls the error rate of a thousand of them together."
leads_to: "Testing one difference at a time is a poor way to describe a relationship, and a model describes the whole thing at once."
minutes:
  school: 12
  undergrad: 18
  postgrad: 22
  research: 20
```

## Part 6 — Models

```yaml
title: The linear model
slug: 22-the-linear-model
part: "Part 6 — Models"
question: "How do you fit and test a relationship with many inputs at once?"
summary: Least squares as a projection, Gauss-Markov, the distribution of the estimates, and analysis of variance as the same F test in disguise.
builds_on: "Comparing groups two at a time throws away structure that one model could use all at once."
leads_to: "The linear model wants a response that is continuous and roughly normal, and plenty of responses are neither."
minutes:
  school: 15
  undergrad: 21
  postgrad: 26
  research: 18
```

```yaml
title: Generalised linear models
slug: 23-generalised-linear-models
part: "Part 6 — Models"
question: "What do you do when the response is a count, or a yes or no?"
summary: Exponential families, link functions, logistic and Poisson regression, and fitting by iteratively reweighted least squares.
builds_on: "The linear model wants a continuous response with constant variance, and counts and yes-or-no answers are neither."
leads_to: "Every model so far has named a distribution, and sometimes you would rather not name one at all."
minutes:
  school: 12
  undergrad: 20
  postgrad: 25
  research: 18
```

```yaml
title: Resampling and rank methods
slug: 24-resampling-and-rank-methods
part: "Part 6 — Models"
question: "What can you still conclude if you refuse to assume a distribution?"
summary: The bootstrap, permutation tests, rank statistics, and the computation that replaced a shelf of distributional tables.
builds_on: "Every model so far asks you to commit to a distributional form before you see whether it holds."
leads_to: "Refusing to name a distribution still leaves you choosing a model, and choosing on the same data that fitted it is how you fool yourself."
minutes:
  school: 12
  undergrad: 19
  postgrad: 24
  research: 18
```

## Part 7 — Statistics at scale

```yaml
title: Model selection and regularisation
slug: 25-model-selection-and-regularisation
part: "Part 7 — Statistics at scale"
question: "How do you choose among models without fooling yourself?"
summary: Bias against variance, cross-validation, AIC and BIC, ridge and the lasso, and why more parameters stop helping and then help again.
builds_on: "Refusing to assume a distribution does not save you from having to choose a model."
leads_to: "A model that predicts well still says nothing about what would happen if you reached in and changed something."
minutes:
  school: 12
  undergrad: 20
  postgrad: 25
  research: 20
```

```yaml
title: Causal questions
slug: 26-causal-questions
part: "Part 7 — Statistics at scale"
question: "When does a fitted relationship tell you what would happen if you intervened?"
summary: Potential outcomes, confounding, randomisation, and the assumptions that let observational data answer a question about intervening.
builds_on: "A model that predicts well can be useless for deciding what to do."
leads_to: "Causal reasoning assumed your observations were interchangeable, and observations that arrive in order are not."
minutes:
  school: 12
  undergrad: 19
  postgrad: 24
  research: 20
```

```yaml
title: Data in time
slug: 27-data-in-time
part: "Part 7 — Statistics at scale"
question: "What changes when the observations arrive in order?"
summary: Trend, seasonality, autocorrelation, stationarity, control charts, and testing when the data keep arriving.
builds_on: "Nearly everything so far assumed independent observations, and data that arrives in order is dependent by construction."
leads_to: "Every idea in this book predates the machines now doing most of the estimating, and the last chapter asks where all of it went."
minutes:
  school: 14
  undergrad: 19
  postgrad: 23
  research: 20
```

```yaml
title: Statistics inside language models
slug: 28-statistics-inside-language-models
part: "Part 7 — Statistics at scale"
question: "Where is all of this hiding inside a model that predicts the next token?"
summary: Cross-entropy as likelihood, scaling laws as regression, preference data as Bradley-Terry, and calibration, evaluation, and uncertainty in practice.
builds_on: "Every idea in this book predates the machines now doing most of the estimating."
leads_to: ""
minutes:
  school: 12
  undergrad: 18
  postgrad: 22
  research: 22
```
