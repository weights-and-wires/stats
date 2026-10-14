---
title: Resampling and rank methods
slug: 24-resampling-and-rank-methods
part: "Part 6 — Models"
question: "What can you still conclude if you refuse to assume a distribution?"
summary: The bootstrap, permutation tests, rank statistics, and the computation that replaced a shelf of distributional tables.
builds_on: "Every model so far asks you to commit to a distributional form before you see whether it holds."
leads_to: "Ranks and resampling free a test from a named distribution, and two questions follow: how far that freedom reaches, and how to choose a model without fooling yourself on the data that fitted it."
minutes:
  school: 12
  undergrad: 19
  postgrad: 24
  research: 18
---

Every method since the sample mean has asked you to name a distribution before
it hands you an answer. The $t$ test wants normality, the generalised linear
model wants an exponential family, and the standard error formulas from
earlier chapters need enough moments to exist before $\sigma^2/n$ means
anything. A sample of nine measurements from a shape you cannot name, or a
statistic such as a trimmed mean or a correlation coefficient with no
textbook formula for its spread, leaves those methods with nothing to work
from.

The generalised linear model widened the menu of distributions on offer, but
a wider menu still asks you to order from it. Sooner or later you meet a
statistic, or a sample, that fits none of the entries, and the question this
chapter asks is what is left to say once naming a distribution is off the
table.

The answer is to use the data you already have as a stand-in for the
population it came from. Shuffle the labels on your sample and you can build
the distribution a test statistic would have if the labels carried no
information. Resample from your sample, with replacement, and you can build
an approximation to the sampling distribution of almost any statistic.
Convert the values to their ranks and you can test for a shift in location
without committing to a shape at all. This chapter builds the permutation
test, the bootstrap, and the rank test, and shows what each buys you and
what it costs.
