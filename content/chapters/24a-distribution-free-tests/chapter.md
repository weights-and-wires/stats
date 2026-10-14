---
title: Distribution-free tests
slug: 24a-distribution-free-tests
part: "Part 6 — Models"
question: "Which tests still work when you can't say what shape your data have?"
summary: Sign, signed-rank, rank-sum, runs, Kolmogorov-Smirnov, Kruskal-Wallis, Friedman, and rank correlation tests, and what they cost.
builds_on: "Ranks gave two tests whose null distribution is the same for every continuous population, and the obvious next question is how far that trick reaches."
leads_to: "A test answers a yes-or-no question about a distribution without naming it, but choosing a model, or estimating a whole curve, without naming a form is a harder problem."
levels: [undergrad]
minutes:
  undergrad: 24
---

A clinic tries a new diet on ten patients and records the drop in blood
pressure for each one. Eight of the ten drops are positive. The numbers are
few, two of them look like outliers, and nobody can say whether the drops
follow a normal curve. A $t$ test needs that curve. Is there a test that
doesn't?

The previous chapter built two such tests. The Wilcoxon rank-sum and
signed-rank tests replace each value by its rank, and ranks have the same
behaviour under the null hypothesis whatever shape the data have. That
chapter stopped at two tests for location. Real questions come in more
shapes than that: is a sequence of results random or does it cluster, does
a sample come from a named distribution, do three or four groups differ, do
two rankings agree? Each of these has a test built on the same idea. You
count signs, count runs, rank the data, or compare a step function with a
curve, and the null distribution of what you counted depends on no unknown
parameter.

Nothing is free. A test that ignores the size of each value uses less of the
data, and on data that really are normal it needs more observations to
reach the same power as the $t$ test. The surprise is how little more it
usually needs. This chapter builds the main distribution-free tests, derives
the exact null distributions you can compute by hand for small samples and
the normal approximations for large ones, and puts a number on what each
test costs against its classical rival.
