---
title: Survey sampling
slug: 16a-survey-sampling
part: "Part 4 — Estimation"
question: "How can a few thousand interviews describe a country of a billion people, and why does how you pick them matter more than how many?"
summary: Sampling from a finite list, with error bars that come from the random draw itself rather than from a model of the data.
builds_on: "A confidence interval puts all the randomness in how the data were drawn, and it assumed independent draws from an endless population where a real survey draws without replacement from a finite list."
leads_to: "Design-based confidence is a statement about the drawing procedure rather than about the population, which is not the statement most readers want."
levels: [undergrad, postgrad]
minutes:
  undergrad: 22
  postgrad: 24
---

India's National Sample Survey interviews about a hundred thousand households
and reports how much the whole country spends on food, fuel, and schooling.
An election pollster phones two thousand voters and names a vote share to
within three points. A factory inspects forty boxes from a lorry of four
hundred and accepts or rejects the lot. In each case there is a definite,
finite list of units, and a definite number you want: a total, an average, or
a share. Nobody believes the households are draws from a bell curve. The only
randomness anywhere in the problem is the randomness you put there when you
chose whom to visit.

The last chapter built confidence intervals from independent draws out of a
population treated as endless. A survey breaks both halves of that picture.
The list is finite, and once a household is chosen it can't be chosen again,
so the draws are not independent. More importantly, a survey designer rarely
draws with equal chances. Villages are grouped by state and sampled within
each one, whole blocks are visited to save travel, and large firms are given a
higher chance of selection than small ones. Each of these choices changes the
estimate you should compute and the error you should attach to it. Get the
choice right and a sample of a thousand does the work of a sample of four
thousand. Get the analysis wrong and a precise-looking number can carry an
error bar half the size it should be.

This chapter treats the sampling design itself as the source of probability.
It shows how to estimate a population total, mean, or proportion from a
finite list, how to attach an honest standard error to it, and how grouping,
clustering, and unequal selection chances each trade cost against precision.
