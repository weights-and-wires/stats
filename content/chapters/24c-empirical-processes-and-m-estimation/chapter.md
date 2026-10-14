---
title: Empirical processes and M-estimation
slug: 24c-empirical-processes-and-m-estimation
part: "Part 6 — Models"
question: "When does a sample average settle down for every function in a class at once, and what does that buy an estimator found by optimising?"
summary: Uniform laws for the empirical distribution, Donsker's theorem, and the consistency and sandwich variance of M-estimators.
builds_on: "A kernel estimate is one average of functions indexed by a bandwidth, and every estimator defined by optimising a sample criterion needs such averages controlled uniformly over a whole class of functions."
leads_to: "M-estimation stays honest when the model is wrong, but it assumes the model and the criterion were fixed before the data arrived, and choosing them from the same data is the problem it leaves."
levels: [postgrad]
minutes:
  postgrad: 28
---

Suppose you fit a model by maximising something: a likelihood, a least
squares criterion, a robust loss. For each candidate parameter the criterion
is an average over the sample, and the law of large numbers says that average
settles near its expectation. The estimate, though, is the candidate that
wins the comparison, and the winner depends on the sample. One average
settling down at one fixed parameter tells you nothing about the winner. You
need every average, at every candidate, to settle down at the same time.

The same gap sits under the empirical distribution function. For each fixed
point $x$, the fraction of the sample at or below $x$ converges to $F(x)$.
That is an infinite family of separate statements, and a test such as
Kolmogorov–Smirnov looks at the worst point, which is chosen after the data
arrive. Earlier chapters quoted the answer, that the whole curve converges at
once and that its fluctuations have a Gaussian limit, and used it to justify
quantiles, influence functions, and the bootstrap. They never said why it
holds, or for which classes of functions it can fail.

Empirical process theory is the study of a sample average viewed as a random
function of what is being averaged. It turns the question into one about the
size of a class: a class small enough, measured by how many sets it can
separate or how many brackets cover it, obeys a uniform law, and a class too
rich does not. This chapter proves the uniform laws for the empirical
distribution function, states their general versions, and uses them to show
that an estimator found by optimising converges to the right target and is
approximately normal with a sandwich variance, even when the model is wrong.
