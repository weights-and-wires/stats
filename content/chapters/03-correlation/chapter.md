---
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
---

The previous chapter compressed a thousand exam scores into a mean and a
standard deviation, and a thousand heights into another mean and another
standard deviation. Put the two summaries side by side and you still cannot
answer the question a teacher actually asks: do the students who study longer
score higher? A summary of one variable at a time cannot see the other
variable at all, and most of the questions worth asking involve two
quantities moving, or failing to move, together.

This chapter puts a number on "moving together". A scatter plot of the two
variables shows the pattern before any arithmetic: points climbing from
bottom left to top right, points falling from top left to bottom right, or a
formless cloud with no visible tilt. Karl Pearson's correlation coefficient,
written $r$, turns that picture into a single value between $-1$ and $1$, and
its population counterpart $\rho$ is the same idea stated for a distribution
rather than a dataset.

A number this convenient invites a mistake that shows up in every
newspaper's health section: two quantities that rise and fall together are
assumed to cause one another. Ice-cream sales and drowning deaths rise and
fall together across the months of the year, and neither causes the other.
Both are driven by a third variable this chapter has no way to reach. Working
out $r$ is the mechanical part of this chapter. Working out what $r$ cannot
tell you is the part that keeps mattering, and it sets up the next question:
once you know two variables are related, how do you use one to predict the
other?
