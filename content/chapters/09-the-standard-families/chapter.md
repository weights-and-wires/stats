---
title: The standard families
slug: 09-the-standard-families
part: "Part 3 — Distributions and limits"
question: "Which distributions keep appearing, and why those?"
summary: Bernoulli to beta — where each family comes from, what its parameters do, and the relationships that connect them.
builds_on: "You can compute a mean and a variance for any distribution, and only a few distributions keep turning up."
leads_to: "Real questions involve several quantities at once, and every family so far describes one variable on its own."
minutes:
  school: 14
  undergrad: 19
  postgrad: 21
  research: 15
---

A coin flip, the number of flaws on a sheet of glass, and an adult's height
are three different random variables, and the previous chapter gave you one
set of tools for all three: compute a mean, compute a variance, perhaps a
moment generating function if the distribution has one. None of those tools
tells you which distribution to reach for. Knowing how to find $\mathbb{E}[X]$
once a distribution is in front of you is a different skill from knowing that
counting successes in independent trials always produces one particular
shape, or that a waiting time with no memory produces another.

The gap closes because a working statistician does not need most
distributions. A short list of named families, each tied to one generating
story, covers almost every model built in practice. A sum of independent
yes-or-no outcomes is binomial, not by convention but because that sum is the
definition of a binomial variable. Rare events counted over a fixed stretch
of time or space are Poisson, because a binomial pushed to its limit becomes
exactly that. A measurement built from many small independent errors tends
toward the normal shape, which is why that shape shows up wherever
measurement does.

This chapter names the standard discrete and continuous families, states the
situation each one models and the formula it produces, and gives the
relationships that connect one family to the next.
