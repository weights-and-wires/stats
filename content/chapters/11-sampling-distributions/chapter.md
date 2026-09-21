---
title: Sampling distributions
slug: 11-sampling-distributions
part: "Part 3 — Distributions and limits"
question: "If a statistic is computed from random data, what is the statistic's own distribution?"
summary: The sampling distribution of the mean and the variance, and the chi-square, t, and F distributions they generate.
builds_on: "A statistic is a function of many random variables, so it inherits a distribution from them."
leads_to: "Those exact results all assume a normal population, and the reason they survive when nothing is normal is a theorem about large samples."
minutes:
  school: 13
  undergrad: 19
  postgrad: 23
  research: 16
---

The previous chapter established that a statistic is a function of several random variables, and any function of random variables is itself a random variable with a distribution. That was a claim about existence. It said a statistic has a distribution without saying what the distribution looks like, and a promise without a shape is not much use to anyone deciding how far to trust a number.

This chapter names the shapes. Take a sample from a normal population and ask what the sample mean $\bar X$ looks like, not for the one sample you drew, but across every sample of that size you could have drawn instead. The answer is exact: $\bar X$ has its own normal distribution, centred on the population mean and narrower by a factor that shrinks as the sample grows. Ask the parallel question about the sample variance, and a different, equally exact answer appears, built from a distribution that shows up nowhere outside statistics: the chi-square. Divide one quantity by an estimate built from another, and two further distributions, unfamiliar by name but standard by use, fall out of the same handful of assumptions.

These four distributions are not curiosities collected for their own sake. Every confidence interval and every classical hypothesis test in the chapters ahead rests on knowing where a statistic's sampling distribution puts most of its probability, and this chapter is where that machinery comes from. It sets out what each distribution is, where it comes from, and exactly what has to be true about the population before any of it applies.
