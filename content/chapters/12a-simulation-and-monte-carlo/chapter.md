---
title: Simulation and Monte Carlo
slug: 12a-simulation-and-monte-carlo
part: "Part 3 — Distributions and limits"
question: "When an integral or a probability is too hard to work out, can you roll the dice a million times instead?"
summary: Generating random draws on a computer, Monte Carlo estimates with a CLT error bar, variance reduction, and checking procedures.
builds_on: "The central limit theorem says an average of many independent draws is close to normal with spread shrinking like one over root n, which is exactly what you need to trust an answer built by averaging random draws."
leads_to: "Every draw in this chapter ignores the one before it, and the next chapter studies sequences where each step depends on the last, which are Markov chains."
levels: [undergrad]
minutes:
  undergrad: 24
---

Some quantities are easy to define and hard to compute. The probability that
a 95% confidence interval really covers the truth when the data are skewed,
the chance that a queue at a bank overflows before closing time, the area
under a curve with no antiderivative: you can write each one down in a line,
and none of them has a tidy formula. A pencil and a table of integrals run out
quickly.

A computer offers another route. If you can describe the random process that
produces the quantity, you can make the computer play that process out
thousands of times and average what happens. The fraction of simulated
intervals that cover the truth estimates the coverage probability. The
average of a function at random points estimates its integral. This is the
Monte Carlo method, named after the casino, and it turns a hard calculation
into a counting exercise.

Two questions decide whether the method is worth anything. The first is how
a deterministic machine produces numbers that behave like random draws from a
uniform distribution, a normal distribution, or any distribution you name.
The second is how far a Monte Carlo answer can be from the truth, and how many
repetitions you need before you can trust it. The previous chapter already
holds the answer to the second question: a Monte Carlo estimate is a sample
mean, so the law of large numbers says it settles on the right value and the
central limit theorem puts an error bar on it. This chapter shows how to
generate draws from a target distribution, how to estimate an expectation
with a stated standard error, how to make that error smaller without more
computing, and how to use simulation to check whether a statistical
procedure does what it claims.
