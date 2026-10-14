---
title: High-dimensional inference
slug: 25b-high-dimensional-inference
part: "Part 7 — Statistics at scale"
question: "Can you still trust a confidence interval when a model has nearly as many parameters as data points?"
summary: Proportional asymptotics, message passing, the debiased lasso, and orthogonal scores for inference when p is close to n.
builds_on: "Conformal prediction makes a prediction set valid for any fitted model, and it says nothing about the uncertainty in the model's own coefficients."
leads_to: "Debiased and orthogonal estimators give a valid interval for one coefficient among many, and whether that coefficient measures the effect of intervening is a different question."
levels: [research]
minutes:
  research: 24
---

A geneticist measures 800 markers on 4,000 patients and fits a logistic
regression to ask which markers raise the risk of a disease. That is five
patients per marker, more than the rules of thumb in most textbooks ask for,
and the software prints a coefficient, a standard error, and a p-value for
every marker. Those numbers come from the large-sample theory of maximum
likelihood, which assumes the number of parameters stays fixed while the
number of observations grows. Here the two grow together. In that setting
the fitted coefficients come out too large, the standard errors come out
too small, and a test that should reject 5% of the markers with no effect
rejects about twice that many.

The earlier chapters on model selection showed how to fit a model with many
variables and still predict well, by shrinking coefficients or by choosing a
small subset. Prediction was the goal there. Shrinkage biases every
coefficient toward zero, and selection changes the distribution of every
coefficient it keeps, so neither hands you an honest interval for one
coefficient. The chapter on conformal prediction gave valid prediction sets
for any model, but a prediction set is not a statement about a parameter.

The tools in this chapter work in the regime where the number of parameters
is a fixed fraction of the sample size, or larger. They predict exactly how
classical theory fails there, correct an estimator so that its bias vanishes
faster than its noise, and protect an inference against the variables the
analyst chose to look at. This chapter establishes when an interval for one
coefficient stays valid while thousands of other parameters are estimated
from the same data.
