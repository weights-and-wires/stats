---
title: Expectation and moments
slug: 08-expectation-and-moments
part: "Part 2 — The language of uncertainty"
question: "What is a random quantity worth on average, and how far does it stray?"
summary: Expectation, variance, moment generating functions, and the inequalities that bound a tail when you know almost nothing else.
builds_on: "A distribution says everything about a random variable, which is more than you can hold in your head at once."
leads_to: "A handful of distributions account for most of what you meet, and moments are how you tell them apart."
minutes:
  school: 13
  undergrad: 18
  postgrad: 22
  research: 16
---

A distribution function tells you everything there is to know about a random
variable: every probability it can produce, every shape it can take. That
completeness is also the difficulty. Nobody carries a whole function into a
decision, and most decisions do not need one. An insurer setting a premium
does not need the full distribution of next year's claims on a policy; it
needs a small number of figures that say where the claims are centred and how
far they typically wander from that centre.

Expectation is the first such figure: the average a random variable would
settle on over many repetitions, each outcome weighted by how often it
occurs. Once you have it, a second question follows at once. An average of
what, and by how much does one draw depart from it on a typical day? Squaring
the departure and averaging that gives the variance, and the same operation,
aimed at other functions of the random variable, produces every summary that
follows it: skewness, kurtosis, and eventually a single object, the moment
generating function, that packages the whole list into one expression.

The random variable from the previous chapter already carried these figures,
folded inside its distribution. This chapter pulls them out one at a time,
states the conditions each one needs to exist, and asks what remains sayable
once a distribution declines to hand over a mean at all. It closes with a
family of inequalities that ask for nothing beyond a mean, and sometimes a
variance, and that bound a tail probability from those alone, whatever shape
the rest of the distribution takes.
