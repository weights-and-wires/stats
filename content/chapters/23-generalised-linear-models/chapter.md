---
title: Generalised linear models
slug: 23-generalised-linear-models
part: "Part 6 — Models"
question: "What do you do when the response is a count, or a yes or no?"
summary: Exponential families, link functions, logistic and Poisson regression, and fitting by iteratively reweighted least squares.
builds_on: "The linear model, with one response or several, wants a continuous response with constant variance, and counts and yes-or-no answers are neither."
leads_to: "Every model so far has treated observations as independent, and data that arrive in groups share something unmeasured that ties them together."
minutes:
  school: 12
  undergrad: 20
  postgrad: 25
  research: 18
---

A hospital wants to predict whether a patient will be readmitted within thirty
days: a yes or a no, not a number on a continuous scale. A call centre wants
to predict how many complaints it receives in an hour: a count, never
negative, more spread out on a busy day than a quiet one. The linear model
from the previous chapter has nothing useful to say to either. It assumes the
response can take any real value, and it assumes every observation has the
same variance regardless of what is being predicted. A probability cannot
fall below zero or above one, and a count's spread grows with its own
average. Force a straight line through either kind of data, and it will
happily predict a probability of 1.4 or a negative number of complaints.

The fix keeps almost everything about the linear model and changes one idea.
Instead of setting the response's mean directly equal to a linear combination
of the predictors, a generalised linear model sets a function of the mean
equal to that combination, and it draws the response from whichever
distribution actually describes counts or yes-or-no outcomes. The linear
predictor $\eta = \mathbf{x}^\top\boldsymbol\beta$ survives unchanged. What
changes is the link between $\eta$ and the mean it is allowed to describe.

This chapter builds a generalised linear model from those two pieces: a
response distribution chosen to match the data, and a link function that
keeps the fitted mean inside the range the data can actually take.
