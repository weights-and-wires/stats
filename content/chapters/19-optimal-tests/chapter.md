---
title: Optimal tests
slug: 19-optimal-tests
part: "Part 5 — Testing"
question: "Among all tests with the same error rate, which one is the most powerful?"
summary: The Neyman-Pearson lemma, monotone likelihood ratios, uniformly most powerful tests, and the likelihood ratio, Wald, and score trio.
builds_on: "Many different tests hold the same error rate, and they do not detect the same departures."
leads_to: "The optimality theory assumes a parameter you can slide continuously, and a great deal of real data arrives as counts in categories."
minutes:
  school: 11
  undergrad: 19
  postgrad: 25
  research: 18
---

Two clinics run the same drug trial and agree on the same rule for false
alarms: reject the hypothesis that the drug does nothing no more than five
times in a hundred when that hypothesis happens to be true. That agreement
settles almost nothing. One clinic flags any shift in blood pressure, up or
down. The other flags only a drop, because the compound under trial is
supposed to lower blood pressure, and a rise would be a strange effect to
chase. At the same false-alarm rate, the second clinic catches a genuine drop
more often than the first does. Two tests can meet every requirement the
previous chapter set and still not be the same test, because the previous
chapter never said which one to prefer.

Fixing a significance level, $\alpha$, controls how often a test raises a
false alarm. It says nothing about how often the test catches a real effect,
which is the test's whole purpose. Two procedures can share the same $\alpha$
and differ enormously in the fraction of true effects they detect — their
power — and nothing established so far explains how to choose between them on
purpose rather than by habit.

This chapter answers that question, and the answer has an unusual shape. For
the narrowest version of the problem, one exact hypothesis set against one
exact rival, a single best test exists, and you can prove it is best rather
than observe that it happens to work. The chapter follows that result as far
as it reaches before it runs out, then hands you the tool that survives past
that point: three related statistics, built from the same likelihood, that
answer nearly the same question in nearly every setting a real hypothesis test
can pose.
