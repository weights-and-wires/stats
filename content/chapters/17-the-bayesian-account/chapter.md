---
title: The Bayesian account
slug: 17-the-bayesian-account
part: "Part 4 — Estimation"
question: "What changes when the parameter itself has a distribution?"
summary: Priors, posteriors, conjugacy, credible intervals, and the decision theory that says when shrinking a guess pays.
builds_on: "Confidence is a statement about a procedure rather than about a parameter, which is not the statement most readers want."
leads_to: "Estimation answers how much, once the posterior can be computed, and a different question asks whether there is anything there at all."
minutes:
  school: 12
  undergrad: 19
  postgrad: 25
  research: 19
---

A 95% confidence interval does not say there is a 95% chance the parameter lies
inside it. The parameter is fixed, and an interval either contains it or does
not. What the 95% describes is the procedure: if you repeated the study many
times, 95% of the intervals you built would contain the true value. That
statement is correct, and it is also not the sentence most people want. A
doctor reading a trial result wants to know how likely it is that the true
effect lies in this range, given this data, not what would happen across
studies that were never run.

There is a way to ask that question directly, and it costs something to get
it. Treat the parameter itself as a quantity you have beliefs about before you
see any data, state those beliefs as a probability distribution, and update
them with the data you collect. The update rule is Bayes' theorem, the same
rule that turns a base rate and a test result into a diagnosis. What changes
here is what it is applied to: not an event, but an unknown constant of
nature, given the status of a random variable with its own distribution.

That move buys you the sentence you wanted, a probability statement about the
parameter conditional on the data you actually saw, and it comes at the price
of stating your prior belief before the data can talk you out of it. This
chapter builds the posterior distribution from a prior and a likelihood, works
through the pairs of distributions where the update is exact arithmetic, and
ends with the decision theory that tells you when trading a little bias for
less variance is worth doing.
