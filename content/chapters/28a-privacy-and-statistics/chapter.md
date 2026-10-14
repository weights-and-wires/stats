---
title: Differential privacy and statistics
slug: 28a-privacy-and-statistics
part: "Part 7 — Statistics at scale"
question: "Can you publish what a dataset says about everyone without revealing anything about anyone in it?"
summary: Differential privacy as a limit on hypothesis tests about one person, and the price it sets on estimation and inference.
builds_on: "A language model trained on people's text estimates its distribution well, and nothing so far has asked what those estimates reveal about the people who wrote it."
leads_to: "Every method in this book answers a question about a population, and privacy is the last reminder that the population is made of people who supplied the data."
levels: [research]
minutes:
  research: 22
---

Every ten years a country counts its people and publishes tables: how many
people live on each block, of what age, in what kind of household. Each
table is an average or a count, and no single table names anyone. Put enough
of them side by side, though, and the arithmetic can be run backwards. A
block with three residents and a published age breakdown leaves little room
for doubt about who is who. The same thing happens when a model trained on
millions of documents repeats one of them word for word.

Earlier chapters treated the data as something you were entitled to use in
full, and asked how to squeeze the most information out of it. Chapter 28
followed that idea into language models, which estimate a distribution from
an enormous body of text written by real people. What none of those chapters
asked is whether an output, such as a table, an estimate, or a trained
model, lets someone learn something about one person that they could not
have learned had that person stayed out of the data.

Differential privacy turns that worry into a definition. A procedure is
private when its output barely changes, in distribution, whether or not any
one person's record is included. That definition has a statistical reading:
nobody looking at the output can run a powerful test of whether you were in
the data. It costs something, because the procedure must add randomness,
and the cost shows up as wider confidence intervals and slower rates of
estimation. This chapter establishes what differential privacy guarantees,
what it costs a statistician in accuracy, and how the same ideas govern the
2020 United States Census and the training of large language models.
