---
title: Confidence intervals
slug: 16-confidence-intervals
part: "Part 4 — Estimation"
question: "How do you report a guess together with how wrong it might be?"
summary: Pivots, inversion, coverage, and the precise and frequently mangled meaning of ninety-five per cent confidence.
builds_on: "A point estimate hides how far the data actually pinned the parameter down."
leads_to: "The awkwardness of a confidence statement comes from holding the parameter fixed and putting all the randomness in how the data were drawn, and there is a coherent alternative."
minutes:
  school: 13
  undergrad: 19
  postgrad: 23
  research: 17
---

A point estimate is a single number, and a single number cannot say how far it
might sit from the truth. The last chapter showed how to compress a sample
into a sufficient statistic without throwing anything away, and the chapters
before that gave you a vocabulary — bias, variance, mean squared error — for
judging one estimator against another. None of that vocabulary tells the
person reading your report how wrong an estimate might be. "The average is
6.2" and "the average is 6.2, and a repeat study would land within half a
point of that nineteen times in twenty" are different claims, and only the
second is honest about what a sample can and cannot pin down.

A confidence interval is that second claim, made precise. It is built from the
same estimator and the same sampling distribution the last several chapters
computed, run through a short piece of algebra that turns "how much the
estimate wobbles from sample to sample" into "a range of values for the
parameter that this particular sample has not ruled out." Once the data are in
hand, the range is not a probability statement about the parameter itself, and
that confusion is the single most common way this idea gets reported wrong.

This chapter builds the recipe that produces such a range for any parameter
you can find the right pivot for, states exactly what the resulting interval
promises before you see the data, and ends at the point where holding the
parameter fixed while treating the interval as the random object starts to
feel like the wrong way round to think about the problem.
