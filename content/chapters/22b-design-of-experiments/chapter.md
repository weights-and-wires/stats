---
title: Design of experiments
slug: 22b-design-of-experiments
part: "Part 6 — Models"
question: "If you get to choose which plots, patients, or users receive which treatment, how should you choose?"
summary: Randomisation, replication, and blocking; block, Latin square, and factorial designs; fractions, confounding, and optimal design.
builds_on: "Analysis of variance splits the variation in data you already have, and how you collect those data decides how cleanly it can split them."
leads_to: "Every design so far measured one continuous response on each unit, and many studies record several correlated responses at once, or a response that is a count or a yes-or-no answer."
levels: [undergrad, postgrad, research]
minutes:
  undergrad: 24
  postgrad: 28
  research: 18
---

Four fertilisers, three fields, one season. One field is on a slope, one
sits by the river, and one had potatoes last year. If fertiliser A happens to
land on the best soil, its plots out-yield the rest, and no analysis of
variance computed afterwards can tell the fertiliser's effect from the
field's. The previous chapter took the data as given and asked how to split
their variation into parts. This chapter goes one step earlier. It asks how
you collect the data so that the split answers your question, and so that it
answers it with as few plots, patients, or users as possible.

R. A. Fisher worked on this problem at the Rothamsted agricultural station
in the 1920s, and his answer has three parts. Assign treatments at random, so
no hidden feature of the units can line up with a treatment. Repeat each
treatment on several units, so you can measure how much results vary by
chance. Group similar units into blocks and compare treatments within each
block, so known differences between fields drop out of the comparison. The
same three ideas run every clinical trial, every industrial process study,
and every A/B test that a technology company launches, though the units
there are patients, batches, or users rather than plots of wheat.

Design also asks how many factors you can study at once. Changing one thing
at a time is slow, and it misses the case where two changes help only
together. A factorial experiment changes several factors in one run and
measures each effect and each interaction from the same data. When the full
set of combinations is too large, a carefully chosen fraction of it still
estimates the effects that matter. By the end, you can choose a design for a
question, write down the model it implies, and know which effects it can and
can't separate.
