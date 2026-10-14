---
title: Transformations and generating functions
slug: 10a-transformations-and-generating-functions
part: "Part 3 — Distributions and limits"
question: "You know how X and Y are distributed, so how is X + Y, X/Y, or a random number of copies of X distributed?"
summary: Change-of-variable formulas, convolution, and generating functions that turn known distributions into the distributions of their functions.
builds_on: "A function of several random variables has a distribution inherited from the joint one, and the previous chapter only sketched how to find it."
leads_to: "A statistic is a function of many random variables, so these tools can now give it an exact distribution of its own."
levels: [undergrad]
minutes:
  undergrad: 24
---

A shop knows how long each customer takes at the till, and it wants to know how
long a queue of five customers takes. An insurer knows how large a typical
claim is and roughly how many claims arrive in a month, and it wants the
distribution of the month's total payout. A physicist measures two independent
noisy signals and cares about their ratio. In every case the ingredients have
known distributions, and the quantity that matters is built from them: a sum, a
ratio, a square, or a sum with a random number of terms.

The previous chapter established that such a quantity is a random variable with
a distribution of its own, and it named the routes to that distribution in a
paragraph each. Naming a route is not the same as being able to travel it. A
ratio of two normals, a sum of two uniforms, or a total of a random number of
claims each needs a specific technique and a few specific tricks, and the
choice of technique decides whether the calculation takes three lines or three
pages.

This chapter works through those techniques in order of reach. It starts with
one variable and a change of scale, moves to two variables and a change of
coordinates, and then to sums, where adding densities directly gives way to
multiplying generating functions. A generating function packs a whole
distribution into one function, and for sums it turns a hard integral into a
product. The chapter ends with a toolkit that identifies the exact distribution
of most sums, ratios, and squares that a sampling problem produces, which is
precisely what the next chapter needs.
