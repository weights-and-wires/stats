---
title: Many tests at once
slug: 21-many-tests-at-once
part: "Part 5 — Testing"
question: "What breaks when you run a thousand tests?"
summary: Family-wise error, the false discovery rate, Bonferroni and Benjamini-Hochberg, and what the replication crisis actually was.
builds_on: "Each test controls its own error rate, and nothing so far controls the error rate of a thousand of them together."
leads_to: "Controlling a fixed batch of tests leaves two problems open: tests that keep arriving one after another, and relationships that testing one difference at a time can't describe but a model describes all at once."
minutes:
  school: 12
  undergrad: 18
  postgrad: 22
  research: 20
---

A geneticist scanning twenty thousand genes for a link to a disease is not
running one hypothesis test. She is running twenty thousand of them, and every
one of those tests keeps the same promise a single test makes: reject a true
null incorrectly no more than five times in a hundred. Repeat that promise
twenty thousand times and its meaning changes. Even if not one gene is truly
linked to the disease, the arithmetic of that many independent five-per-cent
tests all but guarantees hundreds of confident-looking false alarms.

The same failure sits behind a familiar joke about testing enough foods
against enough ailments until one pairing crosses the five-per-cent line by
chance alone, with a headline ready to report it. Nothing about that one test
is wrong on its own terms. What breaks is the assumption that a rule built for
a single comparison still means what it says once you run it a thousand times
over.

Every test in the chapters before this one answered a question about one
comparison, and none of them was built to say anything about the other 999
comparisons run alongside it. A genome-wide study, an online experiment
comparing dozens of page designs, a set of clinical subgroup analyses: each
runs a batch of tests in a single sitting, and the five-per-cent figure
attached to any one of them says nothing about the batch as a whole.

This chapter asks what an error rate should mean once the number of tests
grows large, and it gives two different answers for two different worries. One
bounds the chance of even a single false alarm anywhere in the batch. The
other accepts that some false alarms will occur and bounds the fraction of
your reported discoveries that are false. Building both bounds, and knowing
which one a given problem calls for, is what this chapter establishes.
