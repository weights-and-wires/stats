---
title: Nonparametric curve estimation
slug: 24b-nonparametric-curve-estimation
part: "Part 6 — Models"
question: "How do you estimate a whole curve from data without assuming its shape, and how fast can anyone do it?"
summary: Histograms, kernel density estimates, local regression, and splines, the bandwidth that tunes them, and the rate no method can beat.
builds_on: "A distribution-free test answers a yes-or-no question without naming a form, and estimating a whole density or regression curve without naming one is the harder problem it leaves."
leads_to: "A kernel estimate is an average of functions indexed by a bandwidth, and controlling such averages uniformly over a whole class of functions is what empirical process theory is for."
levels: [postgrad, research]
minutes:
  postgrad: 28
  research: 20
---

A hospital records the age at which 2,000 patients first showed a symptom,
and a doctor wants to see the shape of that distribution. Does it have one
peak or two? Does it fall off sharply after sixty? A normal curve fitted by
its mean and variance can't answer the question, because it has one peak and
symmetric tails by construction. A histogram can, but move its bins half a
width to the left and the second peak may appear or vanish. The same problem
arises in regression. An economist who plots wages against years of
experience wants the curve the data trace, not the straight line or the
quadratic a model would force on them.

Every method this book has used so far estimates a handful of numbers: a
mean, a slope, a rate. Here the unknown is a whole function, and a function
has infinitely many values. You can't learn infinitely many numbers from
finite data unless you assume something, so the assumption becomes
smoothness rather than shape. A smooth curve changes slowly, so its value at
one point is close to its value nearby, and you can estimate it by averaging
the data near that point. That raises one question that runs through the
whole chapter: how near is near? Average over too narrow a window and the
estimate is noisy; average over too wide a window and it blurs real
features away. The width of that window, called the bandwidth, plays the
role that the choice of model played in earlier chapters.

This chapter builds the standard smoothers for densities and regression
curves, shows how to choose their bandwidth from the data, and proves that
the rate at which they learn a smooth curve is the best rate any method can
achieve.
