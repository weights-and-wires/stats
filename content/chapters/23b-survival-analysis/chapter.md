---
title: Survival analysis
slug: 23b-survival-analysis
part: "Part 6 — Models"
question: "How do you estimate how long things last when most of them haven't failed yet?"
summary: Hazards, censoring, Kaplan–Meier and Nelson–Aalen, the log-rank test, and the Cox model fitted by partial likelihood.
builds_on: "Mixed models assume every response is eventually observed, and a study that ends before the event happens records only a lower bound on its time."
leads_to: "A censored lifetime still carries information through the likelihood, and censoring is only one of many ways a value can go missing."
levels: [postgrad]
minutes:
  postgrad: 28
---

A cancer trial enrols patients over three years and stops on a fixed date.
When the analysis begins, some patients have died, some are alive, and a few
moved away and stopped attending clinic. For every patient still alive, you
know only that their survival time is longer than the time they have been
followed. A machine-reliability study, a study of how long customers keep a
subscription, and a study of how long an unemployed worker takes to find a
job all share the same shape: the quantity of interest is a waiting time, and
for many units the wait has not ended when you stop watching.

The methods of the earlier chapters handle this badly. Drop the patients who
are still alive, and you throw away the longest survivors, so every estimate
of lifetime is biased downward. Treat their follow-up time as if it were a
death time, and you make the same error less visibly. Ordinary regression on
time has no slot for "more than eight months". What the data carry is partial
information, and it needs a likelihood that says exactly how much.

The natural language for waiting times is the hazard: the rate at which
events happen among those still at risk. Writing a model in terms of the
hazard turns partial observations into clean likelihood contributions, gives
a nonparametric estimate of the survival curve that uses every subject, and
leads to a regression model whose unknown baseline drops out of the fitting
altogether. This chapter builds survival analysis from the hazard: the
censored likelihood, the Kaplan–Meier and Nelson–Aalen estimators, the
log-rank test, and the Cox proportional hazards model fitted by partial
likelihood.
