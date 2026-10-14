---
title: The linear model
slug: 22-the-linear-model
part: "Part 6 — Models"
question: "How do you fit and test a relationship with many inputs at once?"
summary: Least squares as a projection, Gauss-Markov, the distribution of the estimates, and analysis of variance as the same F test in disguise.
builds_on: "Testing one comparison at a time, whether in a batch or as the data arrive, throws away structure that one model could use all at once."
leads_to: "One F test says that groups differ but not which ones or how the data should have been collected, and the model wants a continuous, roughly normal response, which plenty of responses are not."
minutes:
  school: 15
  undergrad: 21
  postgrad: 26
  research: 18
---

A farmer wants to know how crop yield responds to fertiliser amount, rainfall,
and which of three seed varieties was planted, all at once. Testing variety
against variety, one pair at a time, the way earlier chapters taught you to
compare two groups, throws away exactly the structure you want to use. A
pairwise comparison looks at one input in isolation. It cannot say how much of
the yield each input accounts for once the others are held fixed, and it
cannot ask whether fertiliser matters differently under different varieties.

The linear model answers all of this with one piece of machinery. Choose a
response $y$, list every input you want to account for, write $y$ as a
weighted sum of those inputs plus leftover noise, and choose the weights that
make the sum fit the data best. A continuous input such as rainfall enters as
itself. A categorical input such as seed variety enters as a set of indicator
variables, one per category, so a comparison of several group means becomes a
comparison of several weights inside the same fitted equation. That single
fact is why analysis of variance, the classical method for comparing several
groups, turns out not to be a separate technique from regression: it is the
same model, fitted to a different kind of input.

This chapter builds the linear model from that idea, fits it by least
squares, and asks the two questions that matter once a fit exists: does each
input earn its place, and does the model as a whole explain more than chance
would produce on its own. It establishes the linear model as the single
framework in which a two-group comparison, a one-way analysis of variance, and
a regression on several predictors are the same test, applied to differently
shaped data.
