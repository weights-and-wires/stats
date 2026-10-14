---
title: Probability as a measure
slug: 05-probability-as-measure
part: "Part 2 — The language of uncertainty"
question: "What does a number between zero and one attached to an event mean?"
summary: Sample spaces, events, and the three axioms that make everything later in the book provable rather than merely plausible.
builds_on: "Saying how good a guess is means reasoning about data you have not seen, and that needs its own arithmetic."
leads_to: "Equally likely outcomes still have to be counted, and most probabilities worth having are not fixed, because they change the moment you learn something."
minutes:
  school: 12
  undergrad: 17
  postgrad: 22
  research: 16
---

A fair coin lands heads about half the time. Everyone agrees on this, and
almost nobody is asked to say what the sentence "probability one half"
actually claims. It is not a statement about the next toss, which will land
heads or will not. It is not a statement about how many heads ten tosses will
show, because seven heads in ten tosses does not make the coin unfair. Every
argument later in this book, about how far a sample mean can drift from the
population mean, about how often a confidence interval covers the truth,
assumes the word "random" already carries a precise meaning, and so far this
book has borrowed that word without supplying one.

Probability supplies it. Before a number between zero and one can attach to an
event, something has to fix which outcomes are possible, which collections of
outcomes count as events worth asking about, and what rules a valid assignment
of numbers to those events must obey. That fixing turns out to be a short,
exact list, and a sentence such as "the coin lands heads with probability one
half" becomes a claim you can check once the list is in place.

This chapter writes down that list: a sample space of outcomes, events built
from it, and three axioms a probability must satisfy. Every later chapter's use
of chance — conditioning on evidence, computing an expectation, running a
hypothesis test — is a consequence of those three axioms and nothing else.
