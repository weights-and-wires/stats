---
title: Anytime-valid inference and e-values
slug: 21b-anytime-valid-inference
part: "Part 5 — Testing"
question: "Can you check your results after every new data point and still trust the answer?"
summary: E-values, test martingales, and confidence sequences that stay valid however often you look and whenever you stop.
builds_on: "Controlling the error rate of a batch of tests assumes the batch, and the sample behind each test, were fixed before anyone looked at the data."
leads_to: "An e-process tests one quantity as the data arrive, and a model is needed once that quantity depends on several inputs at once."
levels: [research]
minutes:
  research: 22
---

A company runs an experiment on its website: half the visitors see a new
checkout page and half see the old one. The analyst opens the dashboard every
morning, and on the ninth day the difference finally looks significant, so
the team stops the experiment and ships the new page. Every test in the
earlier chapters assumed you chose the sample size before you saw any data
and looked at the result once. Looking every day and stopping at the first
good-looking result breaks that promise. A fair coin, tested after every
toss, eventually looks biased at the 5% level if you keep tossing long
enough, so a habit of peeking turns a 5% false-alarm rate into a near
certainty.

Sequential analysis, which [Data in time](/book/27-data-in-time) treats
through Wald's sequential probability ratio test, showed that a test can be designed
to be checked repeatedly. That test needs a simple null and a simple
alternative fixed in advance, and modern practice rarely has either. A
machine learning team monitors a deployed model for months, a platform runs
thousands of experiments, and an evaluator scores a language model one prompt
at a time. None of them wants to commit to a sample size, and none of them
can afford to ignore a problem until a planned end date arrives.

The answer that has emerged over the last two decades replaces the p-value
with a different unit of evidence, the e-value. An e-value is a bet against
the null hypothesis: if the null is true, a fair bet cannot be expected to
multiply your money, so a large return is evidence against it. Bets placed
one after another multiply, and a gambler's wealth that grows large is
evidence however often you check it. This chapter establishes that a test
built as a betting game, or a confidence sequence built from such tests, keeps
its error guarantee at every moment you might look and every moment you might
stop.
