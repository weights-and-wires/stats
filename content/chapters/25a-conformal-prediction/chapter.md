---
title: Conformal prediction
slug: 25a-conformal-prediction
part: "Part 7 — Statistics at scale"
question: "Can you put an honest error bar on a prediction from a model you know is wrong?"
summary: Exchangeability, the rank argument, and how conformal methods give any model's predictions finite-sample coverage.
builds_on: "Cross-validation tells you how well a chosen model predicts on average, and says nothing about how far to trust any single prediction it makes."
leads_to: "Conformal prediction never looks inside the model, and asking for valid inference about the model's own coefficients when they outnumber the observations is a harder problem."
levels: [research]
minutes:
  research: 22
---

The previous chapter chose a model by how well it predicts on data it hasn't
seen. That gives you an average error over many predictions. It doesn't tell
you how far off the next prediction might be. A doctor reading a predicted
recovery time, or an engineer reading a predicted load, wants a range around
the number with a stated chance of containing the truth. Classical prediction
intervals give one, but only when the model is right: the errors have to be
normal, the variance constant, the regression line correctly shaped. A
gradient-boosted tree or a neural network satisfies none of that, and nobody
believes it does.

Conformal prediction gets the range another way. Hold back some labelled
data the model never trained on, measure how wrong the model is on each held
back case, and widen every future prediction by a suitable quantile of those
errors. The argument for why this works needs one assumption and no model at
all. If the held back cases and the next case are exchangeable, so that
shuffling their order doesn't change their joint distribution, then the next
case's error is equally likely to fall at any rank among the held back
errors. Counting ranks gives a coverage guarantee that holds exactly, in
finite samples, whatever the model and whatever the distribution of the
data.

That guarantee is narrower than it looks. It holds on average over people,
not for each person. It needs exchangeability, which drifting data, time
series, and feedback loops all break. Much of the research on conformal
methods is about how much of the guarantee survives when you ask for more,
or assume less. This chapter establishes the rank argument, the main
conformal constructions, and the frontier where conditional coverage,
distribution shift, and language model outputs push against it.
