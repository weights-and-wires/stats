---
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
---

A city wants to know the average daily commute time of its residents. One
analyst hands you the sample mean of a survey of commuters. A second hands you
the sample median from the same survey. A third suggests trimming the longest
and shortest commutes before averaging what remains. All three numbers are
honest guesses at the same parameter, computed from the same data, and they
rarely agree. Nothing said so far tells you which one to report.

The previous chapters gave you the tool to compare them: a statistic is a
random variable with a sampling distribution, so it has a typical value and
some scatter around it. That is not yet an answer to "which is better",
because typical value and scatter have not been turned into a single measure
of quality, and nobody has said what a good guess does as the survey grows
from forty commuters to forty thousand.

This chapter supplies that measure. It separates two distinct ways a guess can
miss its target — a systematic pull away from the truth, and an unsystematic
scatter around wherever the guess happens to land — and combines them into one
number that ranks estimators against each other at a given sample size. It
then asks what a good estimator does as the sample grows without bound, and
what "the best possible guess" could mean among an entire class of
competitors. By the end, three candidate estimators of the same parameter stop
being three opinions and become three numbers you can compare.
