---
title: Random variables
slug: 07-random-variables
part: "Part 2 — The language of uncertainty"
question: "How do you turn an uncertain outcome into a number you can calculate with?"
summary: Random variables, mass functions, densities, and the distribution function that describes discrete and continuous cases at once.
builds_on: "Reasoning about events one at a time does not scale, and the questions you ask are about numbers."
leads_to: "Once outcomes are numbers you can ask what they are worth on average, and how far from that average they wander."
minutes:
  school: 12
  undergrad: 16
  postgrad: 21
  research: 15
---

Roll two dice at a board game, and the outcome is not itself a number. It is a
pair of faces turned upward, a five and a three, sitting side by side on the
felt. What matters, for moving a piece or deciding who goes first, is a single
number built from that pair: their sum. The previous chapter gave you the
tools to compute the probability of one event at a time, the event that the
two faces match, the event that their sum exceeds nine, and to update those
probabilities as evidence arrives. That toolkit answers questions about
events. It has no native way to ask what the probability is that the sum is at
most seven, or how that probability is spread across every sum the dice could
show.

The gap is that most quantities worth reasoning about are numbers attached to
an outcome, not the outcome itself, and a number needs a rule before you can
compute anything about it. A random variable is exactly that rule: a function
assigning a real number to every outcome, so "the sum of two dice" stops being
a description and becomes an object with its own probabilities. Once outcomes
are numbers, a question about an event becomes a question about where that
number lands, and the axioms you already have carry over unchanged.

This chapter builds the machinery that describes a random variable in full:
the probability mass function for a variable taking a countable list of
values, the density for one taking any value in an interval, and the
distribution function that describes both at once and lets you compare a
discrete case against a continuous one on the same footing.
