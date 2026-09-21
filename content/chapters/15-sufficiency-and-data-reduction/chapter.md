---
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
---

A likelihood function is built one factor per observation, yet the previous
chapter kept noticing something odd: for a coin-tossing experiment or a count
of arrivals, the likelihood does not need every observation. It needs only
their total. Two samples with completely different individual values, and a
different order, produce the same likelihood function whenever their totals
agree. That is not a coincidence that shows up only in convenient textbook
examples. It raises a question with a real answer for anyone who stores,
transmits, or reports data: if the likelihood only cares about the total,
does the rest of the sample carry any information about the parameter at all?

This chapter answers that question with a definition precise enough to check
and a theorem general enough to apply to any model with a workable
likelihood: sufficiency. A statistic is sufficient for a parameter when the
sample, once you know that statistic, has nothing left to say about the
parameter's value. What sufficiency buys is not only tidiness. An estimator
built from a sufficient statistic can be made at least as good, in a sense
the chapter makes exact, as an estimator built from the whole sample, so a
good rule for using an insufficient one is: don't.

The chapter establishes how to find the small set of numbers a sample can be
compressed into without loss, and what improves once you insist on using it.
