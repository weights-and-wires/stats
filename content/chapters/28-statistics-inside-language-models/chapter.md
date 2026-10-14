---
title: Statistics inside language models
slug: 28-statistics-inside-language-models
part: "Part 7 — Statistics at scale"
question: "Where is all of this hiding inside a model that predicts the next token?"
summary: Cross-entropy as likelihood, scaling laws as regression, preference data as Bradley-Terry, and calibration in practice.
builds_on: "Every idea in this book, down to the theory of extremes in the tails, predates the machines now doing most of the estimating."
leads_to: "A model that fits people's data this well raises a question no estimate answers: what do its outputs reveal about any one person in that data?"
minutes:
  school: 12
  undergrad: 18
  postgrad: 22
  research: 22
---

You have talked to a chatbot. It answers one word at a time, and each word
looks like a guess pulled from nowhere in particular. It is not from nowhere.
Chapter 27 closed this book's tour of methods by asking where all of it went,
once machines took over most of the estimating. The answer sits inside the
model that finishes your sentence.

A language model is trained by choosing parameter values that make an
enormous body of real text as probable as possible under the model. That is
the likelihood of chapter 14, run at a scale nobody working through that
chapter's derivation could have pictured. The model answers by drawing a word
from a distribution over its vocabulary, which is chapter 7's random variable
made literal, one token at a time. Its score on a benchmark is a sample mean
over a handful of test questions, and it carries the standard error of
chapter 1 and the sampling distribution of chapter 11 whether the report
mentions them or not. Two people voting on which of two answers they prefer
are producing the paired-comparison data behind a ranking model, and the
confidence a model states about its own answer is a probability that can be
checked for calibration the same way chapter 16 checks whether a stated
confidence level matches what actually happens.

None of this is a metaphor stretched to fit. It is the same mathematics,
applied to data and at a scale nothing earlier in this book anticipated, and
that scale creates genuine problems the tiers ahead will not pretend to have
solved. This chapter goes through a language model's life, from training
through generation through evaluation, naming which chapter's idea is doing
the work at each step, and saying exactly how far that idea reaches before it
runs out.
