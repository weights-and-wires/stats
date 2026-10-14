---
title: Model selection and regularisation
slug: 25-model-selection-and-regularisation
part: "Part 7 — Statistics at scale"
question: "How do you choose among models without fooling yourself?"
summary: Bias against variance, cross-validation, AIC and BIC, ridge and the lasso, and why more parameters stop helping and then help again.
builds_on: "Refusing to assume a distribution does not save you from having to choose a model."
leads_to: "A model that predicts well on average says nothing about how far to trust any one prediction, or about what would happen if you reached in and changed something."
minutes:
  school: 12
  undergrad: 20
  postgrad: 25
  research: 20
---

Give a model enough parameters and it will fit your data exactly, residual by
residual, and it will be nearly useless for anything you have not already
measured. Give it too few and it will miss a pattern that was there to find.
Somewhere between the two sits a model that generalises, and the number of
parameters that gets you there is not a fact about the model. It is a fact
about how much data you have and how much noise sits inside it.

The previous chapter let you test a claim without naming a distribution for
the data. It did not let you avoid choosing a model in the first place: a
resampling test still tests one specific hypothesis against one specific
alternative, and a permutation still needs a statistic computed from some
fitted quantity. Every method in this book has quietly assumed that somebody
already picked the right model. This chapter is about how you make that pick,
and about the traps that make a model look good on the data that built it and
fail on everything else.

The trap has one shape no matter which model is on the table: judging a
model by the same data that fitted it always flatters the model. This
chapter sets out how to measure a model's error on data it has not seen, and
two families of methods, penalising complexity and shrinking coefficients,
that fight the same trap in different ways.
