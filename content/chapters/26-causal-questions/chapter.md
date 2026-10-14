---
title: Causal questions
slug: 26-causal-questions
part: "Part 7 — Statistics at scale"
question: "When does a fitted relationship tell you what would happen if you intervened?"
summary: Potential outcomes, confounding, randomisation, and the assumptions that let observational data answer a question about intervening.
builds_on: "A model that predicts well, even one whose coefficients carry honest intervals, can be useless for deciding what to do."
leads_to: "Causal reasoning assumed your observations were interchangeable, and observations that arrive in order are not."
minutes:
  school: 12
  undergrad: 19
  postgrad: 24
  research: 20
---

A hospital's records show that patients who received a new drug recovered
faster, on average, than patients who did not. A retailer's fitted model
shows that customers who saw a promotional email spent more that month than
customers who did not. Both are real patterns in real data, and neither
answers the question a decision-maker actually has: if you gave the drug to a
patient who did not receive it, or sent the email to a customer who did not
see it, would the outcome change? A model that predicts well answers a
different question — what value tends to accompany this pattern of inputs —
and a pattern can hold for reasons that have nothing to do with what happens
when you intervene. Doctors may have reserved the new drug for patients who
were already recovering well; customers who opted into marketing email may
already have been the store's biggest spenders before any email arrived. The
strength of an association between two things is not, in general, the size of
the effect one would have on the other by changing it.

This chapter sets out the conditions under which a difference computed from
data licenses a claim about what would happen if you acted, and it lays out
the machinery — control groups, random assignment, and their observational
substitutes — that experiments and careful observational studies use to
secure those conditions when the world will not hand them over for free.
