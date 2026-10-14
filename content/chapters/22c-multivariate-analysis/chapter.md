---
title: Multivariate analysis
slug: 22c-multivariate-analysis
part: "Part 6 — Models"
question: "How do you test and summarise data when every observation is a list of measurements rather than one number?"
summary: Wishart, Hotelling's T², MANOVA, principal components, factor analysis, discriminant analysis, and canonical correlation for vector data.
builds_on: "A designed experiment compares treatments on one response, and most real experiments record several responses on every unit."
leads_to: "Every model in this chapter assumes a multivariate normal response, and counts and yes-or-no answers are nowhere near normal."
levels: [postgrad, research]
minutes:
  postgrad: 28
  research: 20
---

A materials lab buys steel sheet from two suppliers and measures every sheet
twice: once for thickness and once for tensile strength. The two measurements
move together, because thicker sheet tends to be stronger. Compare the
suppliers on thickness alone and the difference looks like noise. Compare them
on strength alone and it looks like noise again. Yet the two suppliers may
differ sharply, because one sells sheet that is thick but weak, a combination
the other supplier's sheet almost never shows. That difference lives in the
relationship between the two measurements, and no test that looks at one
measurement at a time can see it.

Most data arrive this way. A patient visit records blood pressure,
cholesterol, and weight. A survey records answers to twenty questions. A
language model turns every word into a list of several thousand numbers. The
methods of the earlier chapters handle one response at a time, and running
them once per response wastes the information in how the responses move
together. It also multiplies the chances of a false alarm, the problem that
[Many tests at once](/book/21-many-tests-at-once) addressed from another
direction.

Vector data raise two kinds of question. The first kind is inferential: do two
groups have the same mean vector, or do several groups? The second kind is
descriptive: which few directions in the space of measurements carry most of
the variation, which hidden quantities could explain the correlations, which
combination of measurements best separates two groups, and which combinations
of one set of variables track another set most closely. Both kinds rest on the
same object, the covariance matrix, and on the eigenvalues and eigenvectors
that summarise it. This chapter builds the tests and the summaries for data
in which each observation is a vector, and shows that most of them solve one
eigenvalue problem.
