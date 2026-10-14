---
title: Large samples
slug: 12-large-samples
part: "Part 3 — Distributions and limits"
question: "Why does nearly everything become normal when the sample is big enough?"
summary: Convergence in probability and in distribution, the laws of large numbers, the central limit theorem, and the delta method.
builds_on: "The exact sampling distributions assume a normal population, and almost no real population is normal."
leads_to: "Knowing how averages of many draws behave lets you trust an answer built by averaging simulated draws, and lets you ask the question estimation is built on, which is which statistic to use as a guess at all."
minutes:
  school: 14
  undergrad: 20
  postgrad: 25
  research: 18
---

The previous chapter gave you exact distributions for the sample mean and the
sample variance, but only when the population itself is normal. The
t-distribution, the chi-square distribution, and the F-distribution all lean
on that one assumption, and it rarely holds. Exam scores pile up before a
ceiling, incomes trail off in a long right tail, and service times cluster
near zero. None of them are normal, and the previous chapter's algebra does
not apply to any of them.

And yet the same tools keep working on data like this. Analysts build
confidence intervals around skewed measurements and get sensible answers, not
because the population secretly became normal but because averaging drives
the *average's* shape toward one, whatever the population looked like.

That claim has two separate parts, and confusing them is the easiest way to
misuse this chapter. One part says a sample average homes in on the true
population value as the sample grows: a statement about a number. The other
says the average's remaining spread settles into a specific bell shape: a
statement about a distribution. This chapter states both precisely, names the
conditions each one needs, and adds the tool that carries a bell shape
through a nonlinear transformation, so that "the mean is approximately
normal" becomes "so is almost anything you compute from it."
