---
title: Mixed and hierarchical models
slug: 23a-mixed-and-hierarchical-models
part: "Part 6 — Models"
question: "What do you do when observations come in groups that share something you never measured?"
summary: Random effects, variance components, BLUP and shrinkage, REML, boundary tests, and hierarchical Bayes with partial pooling.
builds_on: "Generalised linear models treat observations as independent, and when data arrive in groups, estimating equations only patch the standard errors while the groups themselves go unmodelled."
leads_to: "Mixed models assume every response is eventually observed, and a study that ends before the event happens leaves only a lower bound on when it would have."
levels: [postgrad]
minutes:
  postgrad: 25
---

A chemical plant measures the purity of every batch it produces, four samples
per batch. A school board tests pupils in dozens of schools. A hospital
records a patient's blood pressure at every visit for two years. In each case
the observations come in groups, and the members of a group share something
nobody measured: the raw material that went into the batch, the teaching in
that school, the physiology of that patient. Two samples from the same batch
resemble each other more than two samples from different batches. The linear
model and its generalisations treated every error as independent of every
other, and that assumption is false here in a way that matters. It makes
standard errors too small, and it gives you no way to say how much of the
variation lives between groups rather than within them.

There are two tempting fixes, and both go wrong. You can ignore the groups and
pool everything, which throws away real differences between batches. Or you
can estimate each group on its own, which treats a school with three pupils
as if its average were as trustworthy as one with three hundred. The approach
in this chapter sits between the two. It treats the group effects as draws
from a common distribution, so each group's estimate borrows strength from all
the others, and the amount it borrows depends on how much data that group has
and how different the groups turn out to be.

The same idea appears under several names: random effects, variance
components, multilevel models, and hierarchical Bayes. The chapter shows that
they are one idea seen from different sides. It establishes how to estimate
the variance between groups, how to predict an individual group's effect with
the right amount of shrinkage, and why that shrinkage is the empirical Bayes
estimator from the Bayesian chapter in another form.
