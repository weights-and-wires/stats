---
title: Conditioning and Bayes
slug: 06-conditioning-and-bayes
part: "Part 2 — The language of uncertainty"
question: "How should evidence change what you believe?"
summary: Conditional probability, independence, the law of total probability, and Bayes' rule as the arithmetic of learning.
builds_on: "The axioms and careful counting hand you probabilities for events, and evidence arrives in pieces that change them."
leads_to: "Events are a clumsy thing to calculate with, and nearly every question is really about a number attached to the outcome."
minutes:
  school: 13
  undergrad: 17
  postgrad: 21
  research: 16
---

A doctor orders a screening test for a rare condition. Before the result comes
back, the doctor can quote a single number: the fraction of people like this
patient who have the condition at all. The test comes back positive. The
number the doctor needs now is a different one, a probability that takes the
result into account, and the two numbers can be startlingly far apart. Getting
from the first to the second is the whole problem this chapter solves.

The previous chapter gave you probability as a fixed quantity attached to a
fixed event, governed by three axioms that never mention time or evidence. That
account cannot represent what the doctor did with the result, because nothing in it
changes when new information arrives. A theory of probability that cannot be
updated is a theory that cannot learn, and learning from evidence is most of
what the rest of this book is for.

This chapter defines what it means to condition a probability on an event,
shows how conditioning interacts with independence, and builds the law of
total probability and Bayes' rule from that one definition. It ends by working
a single calculation precisely enough that a reader can see, in numbers, why a
fairly accurate test on a fairly rare condition gives an answer far weaker than
the word "accurate" suggests, and why that answer is still the correct one.
