---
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
---

Every method covered so far judges an estimator you already have in hand:
whether it is unbiased, whether its variance is small, whether it settles on
the truth as the sample grows. None of that machinery says how to build an
estimator in the first place. Faced with a coin of unknown bias, or a batch of
measurements you have decided to model as normal, you still need a rule that
turns data into a guess.

Likelihood supplies that rule by asking a single question of every candidate
parameter value at once: which one would have made the data you actually
collected look ordinary rather than freakish? A parameter under which your
data was a fluke is a poor guess. A parameter under which your data was the
routine outcome is a good one. Maximum likelihood estimation ranks candidates
by that question and reports the winner.

The idea reads like probability run backwards, because it is. Probability
fixes the parameter and asks how likely various datasets are. Likelihood fixes
the dataset, the one you already hold, and asks how the same expression varies
as the parameter varies. That distinction is worth stating twice, since the
two readings share a formula and differ only in which side you let move.

This chapter builds the likelihood function for a sample, finds where it
peaks, and measures how sharp that peak is. The location of the peak gives the
estimate. The sharpness measures something with its own name — how much
information the data carries about the parameter — and that quantity sets a
limit on how precisely any method could ever pin the parameter down.
