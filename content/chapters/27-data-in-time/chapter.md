---
title: Data in time
slug: 27-data-in-time
part: "Part 7 — Statistics at scale"
question: "What changes when the observations arrive in order?"
summary: Trend, seasonality, autocorrelation, stationarity, control charts, and testing when the data keep arriving.
builds_on: "Nearly everything so far assumed independent observations, and data that arrives in order is dependent by construction."
leads_to: "A price index and a moving average read one series, and they leave open how a statistics office builds the numbers it publishes about a whole economy or population, and where every idea in this book went once machines took over most of the estimating."
minutes:
  school: 14
  undergrad: 19
  postgrad: 23
  research: 20
---

A factory logs the diameter of a bolt every ten minutes. A shop logs its
takings every day for three years. A hospital logs a patient's blood pressure
at every visit. None of these is a single sample drawn once from a population
sitting still; each is a sequence, and the order the values arrived in carries
information that no single measurement does. A run of six days of falling
sales is a different fact from any one day's total, and a diameter that has
crept upward for an hour is a different fact from any one bolt's measurement.

Every chapter before this one treated the $n$ observations in a sample as
exchangeable: draw them, and it does not matter which came first. That
assumption is what made the variance of a mean, a confidence interval, and a
p-value behave the way earlier chapters said they would, and it fails the
moment time enters the design. A value recorded today typically resembles
yesterday's value more than it resembles one from three years back, and a
method built on independence, applied to data like this, reports a precision
it has not earned.

This chapter takes a single sequence, ordered in time, and asks what a trend,
an average, and a warning signal mean once neighbouring observations are
allowed to depend on each other. It sets up dependence as a structure to
model, with its own tools for detecting a shift as the data keep arriving,
rather than a defect to apologise for.
