---
title: Markov chain Monte Carlo and variational inference
slug: 17a-monte-carlo-and-mcmc
part: "Part 4 — Estimation"
question: "If the posterior has no formula, how do you compute anything from it, and how do you know the answer is right?"
summary: Importance sampling, Metropolis-Hastings, Gibbs, HMC, convergence diagnostics, and variational inference for posteriors with no closed form.
builds_on: "Bayes' theorem gives the posterior as prior times likelihood divided by an integral, and outside the conjugate pairs nobody can do that integral."
leads_to: "Once a posterior can be computed, the estimate is in hand, and the next question is whether the effect it describes is there at all."
levels: [postgrad, research]
minutes:
  postgrad: 26
  research: 18
---

The Bayesian account gave you a clean recipe: multiply the prior by the
likelihood, divide by the total, and read off whatever you want from the
posterior. The recipe hides one step. The total is an integral over every
possible value of the parameter, and for a model with a dozen parameters,
a hierarchical structure, or a likelihood that isn't one of the textbook
families, nobody can do that integral by hand. The conjugate pairs in the
previous chapter are the exceptions where the arithmetic works out. Most
models people fit to real data are not exceptions.

The way around the integral is to stop trying to compute it. If you can
draw random values whose long-run distribution is the posterior, then any
posterior mean, interval, or probability is an average over those draws,
and averages are easy. The difficulty moves from calculus to simulation.
You have to build a random process that settles into the posterior,
using only the prior and likelihood, which you can evaluate, and not the
missing total, which you cannot. A Markov chain does exactly that: a random
walk whose rule for the next step depends only on where it stands, tuned so
that it spends time in each region in proportion to the posterior there.

That buys a general method, and it costs certainty about when to stop. A
chain started in the wrong place takes time to forget where it started,
successive draws are correlated, and nothing in the output announces that
the chain has explored everything it should. A second route trades the
simulation for an optimisation: pick the closest member of a simple family
of distributions and accept a known kind of error in exchange for speed.
This chapter builds both routes, the Markov chain samplers and variational
approximation, and the diagnostics that tell you when to trust each one.
