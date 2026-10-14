---
title: Several variables at once
slug: 10-several-variables-at-once
part: "Part 3 — Distributions and limits"
question: "What happens when the quantities you care about are tangled together?"
summary: Joint, marginal, and conditional distributions, covariance, independence, and how a function of several variables gets its own distribution.
builds_on: "The standard families each describe one quantity, and the questions worth asking involve several."
leads_to: "A statistic computed from a sample is exactly such a function of many random variables, so it has a distribution of its own, and finding it takes more than naming the methods."
minutes:
  school: 13
  undergrad: 20
  postgrad: 24
  research: 16
---

A weather station logs the day's rainfall. A nearby farm logs the day's crop
growth. Studied alone, using the tools built so far, each number has a mean, a
spread, and a family of distributions it resembles. Studied alone, neither
number can answer the question that actually matters to the farmer: on a day
with more rain than usual, does the crop grow more, grow less, or does the
extra rain have nothing to do with it? A distribution built for one variable
has nothing to say about how it moves with another, because it was never given
anywhere to put that information.

Real questions come in pairs and larger groups far more often than they come
alone. A patient's blood pressure and cholesterol, a country's inflation and
unemployment, a student's hours of sleep and hours of study, the height and
weight of the same person: each pair is two random variables that are plainly
not strangers to one another. Every distribution built earlier in this book,
from the binomial to the normal, described a single quantity in isolation.
That restriction was necessary while the basic vocabulary was still being
assembled, and it now has to go.

This chapter builds the object that removes it: a joint distribution, which
assigns probability to combinations of outcomes rather than to outcomes one
variable at a time. From it you can recover each variable's own distribution,
ask about one variable once the other is known, and measure with a single
number whether the two move together, apart, or independently. It ends by
establishing that a function of several random variables, such as their sum,
is itself a random variable with a distribution inherited from the joint one —
the fact the rest of this book is built on.
