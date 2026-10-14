---
title: Statistical quality control
slug: 21a-statistical-quality-control
part: "Part 5 — Testing"
question: "A machine fills 500 ml bottles. When should the operator stop the line?"
summary: Control charts as repeated tests, run lengths, CUSUM and EWMA, capability indices, and acceptance sampling plans.
builds_on: "A batch of tests needs its error rate controlled as a batch, and a production line runs one more test every few minutes for as long as it runs."
leads_to: "A control chart tests one fixed target on a fixed schedule of looks, which leaves open what happens if you stop whenever the data look interesting, and what to do once the target depends on several inputs."
levels: [undergrad]
minutes:
  undergrad: 24
---

A filling machine puts cola into bottles labelled 500 ml. No two bottles get
exactly the same amount: one holds 499.6 ml, the next 500.9 ml, the next
500.2 ml. That scatter is the machine's normal behaviour, the sum of many small
influences nobody can remove. Some days, though, a nozzle wears or a pressure
valve drifts, and the whole line starts filling low. The operator watching the
numbers has to tell the two situations apart, and both mistakes cost money.
Stop the line for ordinary scatter and you lose an hour of production for
nothing. Keep it running through a real drift and you ship short-filled
bottles that a regulator or a customer will find.

The previous chapter showed what happens when you run many tests at once: a
rule that is honest for one comparison raises false alarms when you repeat it.
A production line is the extreme case. Every few minutes the operator takes
five bottles, measures them, and in effect asks whether the process mean has
moved. Over a shift that is a hundred tests, and over a year it is tens of
thousands. A rule that ignores this repetition stops the line far too often,
and a rule that is too cautious lets a real drift run for hours.

Factories met this problem a century ago, and the tools they built are still
in daily use: a chart with limits drawn on it, rules for reading runs of
points, charts that accumulate small changes, indices that compare a process
with its specification, and sampling plans that decide whether to accept a
whole delivery from a few items. This chapter builds each tool as a
statistical test and measures it the way a test is measured, by how often it
raises a false alarm and how quickly it catches a real change.
