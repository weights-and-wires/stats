---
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
---

A pollster asks 500 voters which of four candidates they prefer. A geneticist
crosses two pea plants and sorts a thousand offspring into four phenotype
classes. A hospital records, for each patient, which of two treatments they
received and whether they recovered, four counts in a two-by-two table. None
of these numbers sits on a continuous scale the way a height or a
blood-pressure reading does. Each is a count of how many observations landed
in one box out of several, and the natural questions are different from the
ones the last few chapters asked: does this pattern of counts match what a
stated theory predicted, and does sorting people one way say anything about
how they sort along another?

The previous chapter found the most powerful test for a parameter that slides
along a line, built on a likelihood that changes smoothly as that parameter
moves. A table of counts breaks that picture. There is no single parameter
behind four candidate totals; there is a whole vector of probabilities, one
per box, tied together only by the requirement that they sum to one. The
likelihood still exists and the tools built on it still apply, but the tidy
geometry of a scalar parameter is gone, and a working statistician needs
machinery built for a table rather than a line.

This chapter builds that machinery. It sets up the multinomial distribution
as the model for counts sorted into categories, arrives at Pearson's
chi-square statistic as a way to measure how far an observed table sits from
an expected one, and shows that the same statistic answers two different
questions: whether one categorical variable follows a stated distribution,
and whether two categorical variables are related. It ends with the number,
degrees of freedom, that tells the statistic how surprised it is entitled to
be.
