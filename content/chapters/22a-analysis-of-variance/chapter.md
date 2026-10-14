---
title: Analysis of variance
slug: 22a-analysis-of-variance
part: "Part 6 — Models"
question: "Four fertilisers give four different average yields. Which of them really differ, and by how much?"
summary: The sum-of-squares split, the F test and its table, contrasts, multiple comparisons, two-way ANOVA, and checking assumptions.
builds_on: "The linear model showed that comparing several group means is a regression on indicators, but one F test cannot say which groups differ or how two factors combine."
leads_to: "Every test here assumes the plots were assigned well, and how to assign treatments, blocks, and factors so that they are is the subject of experimental design."
levels: [undergrad]
minutes:
  undergrad: 24
---

A farm trial puts four fertilisers on twenty plots, five plots each, and
weighs the harvest. The four averages come out different, as four averages
always do. Some of that spread is the fertilisers, and some is soil, light,
and the hundred small accidents that make one plot unlike its neighbour. The
farmer wants three answers in turn. Does fertiliser matter at all? If it
does, which fertilisers beat which? And does the best fertiliser stay best
when the field is irrigated, or does the answer change with the water?

The previous chapter showed that the first question is a regression on group
indicators, tested with one F statistic. That is where it stopped. One F
test says the four means are not all equal. It does not say which pairs
differ. Running six two-sample tests, one for each pair, inflates the chance
of a false alarm, the problem a whole earlier chapter was about. And a second
factor, such as irrigation, raises a question no one-factor test can ask:
whether the effect of one factor depends on the level of the other.

Analysis of variance answers all three by splitting the total spread of the
data into named pieces, one for each source of variation, and comparing each
piece with the spread you would expect from noise alone. The same split
gives the F test, the confidence intervals for any comparison you care
about, the corrections that keep several comparisons honest at once, and the
interaction test for two factors. It also tells you what to check before you
trust any of it. This chapter establishes the one-way and two-way analysis
of variance as a complete toolkit: a test that the groups differ, intervals
for how they differ, and a guard against finding differences that are not
there.
