---
title: Fitting a line
slug: 04-fitting-a-line
part: "Part 1 — Reading data"
question: "Given one measurement, what is your best guess at the other?"
summary: Least squares, residuals, and why a fitted line always pulls its predictions back towards the mean.
builds_on: "Correlation measures the strength of a linear relationship without giving you the line."
leads_to: "A fitted line is a guess, and calling a guess good means saying how it would behave on data you have not seen, which needs a language for uncertainty."
minutes:
  school: 14
  undergrad: 18
  postgrad: 20
  research: 15
---

A university has last year's entrance score for every incoming student and
wants a running estimate of first-year grades before the results come in. A
clinic has a patient's weight and needs a dose that depends on it. In both
cases you have one number and want a defensible guess at another, before the
second number exists. Correlation told you whether two quantities move
together and how tightly, but a coefficient does not hand you a number to act
on. Knowing that entrance score and first-year grade are strongly related does
not tell you what grade to expect from a score of 620.

This chapter turns that relationship into a working rule: a straight line
through the data, chosen so its guesses land as close as a line's guesses can
to the values you already observed. "As close as possible" is not a vague
instruction. Least squares defines it precisely, as the line minimising the
total squared gap between what it predicts and what happened, and that
precise criterion has a closed-form answer built from sums correlation
already uses.

The line hands you two things a correlation coefficient cannot: a rule you
can apply to a new measurement, and a residual for every point, the gap
between the prediction and the truth. Residuals are where the next honest
questions start — how good is this line, and where does it stop being good —
and this chapter ends with the least intuitive fact about a fitted line: its
predictions are always pulled back towards the mean, unless the two
quantities move together perfectly.
