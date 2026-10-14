---
title: Counting
slug: 05a-counting
part: "Part 2 — The language of uncertainty"
question: "How many ways can it happen, without listing them all?"
summary: Permutations, combinations, and their relatives, used to turn equally likely outcomes into exact probabilities.
builds_on: "The axioms turn equally likely outcomes into a ratio of two counts, and most sample spaces are far too large to count by listing."
leads_to: "Counting fixes every probability before anything happens, and evidence that arrives part-way through changes which outcomes are still possible."
levels: [school, undergrad]
minutes:
  school: 14
  undergrad: 19
---

A shuffled pack of cards is dealt into a hand of five. What is the chance the
hand holds two aces? The previous chapter gave you the rule for questions like
this: when every outcome is equally likely, a probability is the number of
outcomes in the event divided by the number of outcomes in the sample space.
The rule is exact, and it is also useless until you can do the counting. A
five-card hand has more than two and a half million possible values, and
nobody is going to write them out.

The same wall appears everywhere the counting rule applies. A committee drawn
from a class, a password made from letters and digits, guests seated round a
table, letters slipped into the wrong envelopes, and birthdays shared in a
room are all questions about equally likely outcomes, and every one of them
needs a count that is too large to list. What makes these counts possible is
that the outcomes have structure. A hand is a selection with no order, a
password is a sequence of independent choices, and a seating plan is an
arrangement in which only the neighbours matter. Each structure has a formula,
and the formulas are built from one idea: count a big set by counting the
steps that build each of its members.

This chapter builds those formulas, from the multiplication principle through
permutations and combinations to the tools that handle repeated objects,
overlapping conditions, and very large numbers. It establishes that every
classical probability is a ratio of two counts, and that a careful count,
rather than a list, is how you compute it.
