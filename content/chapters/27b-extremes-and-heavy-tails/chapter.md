---
title: Extremes and heavy tails
slug: 27b-extremes-and-heavy-tails
part: "Part 7 — Statistics at scale"
question: "How do you estimate the size of a flood bigger than any you have ever recorded?"
summary: The GEV and generalised Pareto laws for maxima and exceedances, return levels, and the Hill estimator for heavy tails.
builds_on: "Index numbers and official statistics summarise the typical level of prices and quantities, and some decisions turn instead on the rare value far from typical."
leads_to: "Extreme-value theory is one more idea that predates the machines now doing most of the estimating, and the last chapter asks where all of it went."
levels: [postgrad]
minutes:
  postgrad: 28
---

An engineer designing a sea wall does not care about the average tide. She
cares about the highest tide the wall will face in the next hundred years,
and her records go back fifty. An insurer pricing cover against storm damage
cares less about the typical claim than about the one claim that could wipe
out a year of premiums. A bank reporting its risk is asked for the loss it
will exceed on one trading day in a hundred. Each question is about the tail
of a distribution, and each asks for a value at or beyond the edge of the
data.

The tools of the earlier chapters answer these questions badly. The central
limit theorem describes the middle of a sampling distribution, and it says
nothing about the largest observation. A model fitted by likelihood to all
the data spends its effort where the data are dense, and a normal model that
fits the bulk of daily returns well can understate the chance of a crash by
orders of magnitude. An empirical estimate from the sample cannot see past
the largest value it contains. To extrapolate into the tail you need a model
for the tail itself, and you need a reason to believe that model before you
have seen the events it describes.

That reason comes from a limit theorem with the same flavour as the central
limit theorem. Whatever the distribution of the individual observations, the
largest of many of them, suitably rescaled, can only settle on one of three
shapes, and the three fit into a single family indexed by one number, $\xi$,
that measures how heavy the tail is. The values above a high threshold obey
a matching law. Heavy tails, where $\xi$ is positive, also explain when a
sample mean stops behaving: the same tail that makes floods hard to predict
can make the variance infinite and the central limit theorem fail. This
chapter establishes the limit laws for maxima and exceedances, the
estimators built on them, and what heavy tails do to the averages the rest
of the book relies on.
