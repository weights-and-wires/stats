---
title: Markov chains and stochastic processes
slug: 12b-markov-chains-and-stochastic-processes
part: "Part 3 — Distributions and limits"
question: "If tomorrow depends only on today, where does the system end up in the long run?"
summary: Markov chains, absorption and long-run behaviour, the Poisson process, and the martingale tools that analyse random sequences.
builds_on: "Averages of independent draws, real or simulated, settle down predictably, but many real systems produce outcomes that depend on the one before."
leads_to: "Once you know how a random sequence behaves in the long run, you can ask which statistic computed from data makes the best guess at a parameter."
levels: [undergrad, postgrad]
minutes:
  undergrad: 26
  postgrad: 30
---

Every limit theorem so far has leaned on independence. The law of large
numbers and the central limit theorem average draws that know nothing about
each other, and the simulations of the previous chapter generate fresh,
independent random numbers on every step. Much of the world does not work
that way. Today's weather depends on yesterday's. A customer's next purchase
depends on the brand they bought last. A gambler's fortune after the next bet
is the present fortune plus or minus the stake. Each of these is a sequence of
random quantities where the next value depends on the present one, and
treating the sequence as independent throws away the structure that makes it
predictable.

The simplest dependence that still allows real analysis is the Markov
property: the future depends on the past only through the present. A system
with this property is described completely by one table of probabilities,
the chance of moving from each state to each other state in one step. From
that table you can answer the questions people ask about such systems. What
is the chance of rain three days from today? Will the gambler go broke before
doubling the stake, and how long will it take? What fraction of the time,
over many years, does a machine spend broken? A close relative, the Poisson
process, models arrivals in continuous time, such as calls to a help desk or
buses at a stop, and it explains why the bus you wait for always seems late.

The same ideas carry into the advanced tools of the later chapters. Markov
chain Monte Carlo builds a chain whose long-run behaviour is a posterior
distribution, and martingales, the mathematics of fair games, give clean
proofs about when a random process stops and where it settles. This chapter
establishes how to compute short-run and long-run probabilities for Markov
chains and the Poisson process, and when the long run settles at all.
