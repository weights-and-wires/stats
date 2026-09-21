---
title: Hypothesis tests
slug: 18-hypothesis-tests
part: "Part 5 — Testing"
question: "When is a difference big enough to believe?"
summary: Null and alternative hypotheses, the two kinds of error, the p-value, and power, with the misreading that follows each.
builds_on: "Estimating a quantity is not the same as deciding whether it differs from nothing at all."
leads_to: "Any rule that rejects five per cent of the time under the null is a valid test, which leaves open which one to use."
minutes:
  school: 14
  undergrad: 19
  postgrad: 22
  research: 18
---

A drug trial reports an average recovery time of 9.2 days on the new drug
against 10.1 days on placebo. The previous chapters gave you a way to
describe that 0.9-day gap: a confidence interval, an estimate with a margin
of error attached. That answers a different question from the one the trial
was run to settle. Nobody needed a trial to learn that two groups of
different people produce different averages. The trial needs to know
whether 0.9 days is the kind of gap that shows up between two identically
treated groups purely because they are different people, or whether it is
larger than chance alone would plausibly produce.

That is a genuinely different question, and answering it needs a genuinely
different piece of machinery. You start by naming a state of no effect, the
null hypothesis, and ask how surprising your data would be if that state
were the truth. The answer comes back as a single number, the p-value, and a
decision: reject the null, or do not.

The machinery is exact, and it is also the site of the field's most durable
confusion. A small p-value gets read as "the probability the drug does
nothing" or "the probability this result is a fluke," and both readings
answer a question the calculation never asked. A result can be statistically
significant and practically irrelevant, or genuinely important and
statistically invisible because the trial was too small to see it.

This chapter builds the test itself: the two hypotheses, the two ways a
decision can go wrong, and the p-value defined precisely enough that its
common misreadings become visible as errors rather than as harmless
shortcuts.
