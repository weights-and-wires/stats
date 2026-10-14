---
title: Missing data and the EM algorithm
slug: 23c-missing-data-and-em
part: "Part 6 — Models"
question: "What can you still learn from a dataset when some of the values you meant to record never arrived?"
summary: Why data go missing, when you can ignore why, and how EM, multiple imputation, and weighting recover what the gaps hide.
builds_on: "Censoring showed that a partly observed value still carries information, and censoring is only one of many ways a value can go missing."
leads_to: "Every method here leans on a model you named for the complete data, and the next question is what you can still conclude without naming one."
levels: [postgrad]
minutes:
  postgrad: 25
---

A clinic follows patients for a year and records their blood pressure every
three months. Some patients miss a visit because of a train strike. Some move
to another city. Some stop coming because the treatment made them feel worse.
At the end of the year the spreadsheet has gaps, and the question is what to
do with them. Deleting every patient with a gap is the easy answer, and it is
often the wrong one: the patients who stopped coming because they felt worse
are exactly the ones whose missing readings would have changed the
conclusion. Filling each gap with the average of the readings you have is the
second easy answer, and it makes the data look more certain than they are.

The previous chapter met one kind of gap, a survival time that is cut off
when a study ends. There the reason for the gap was known, and it was
unrelated to how long the patient would have lived. Most gaps are messier.
Whether a value is missing can depend on other things you recorded, or on the
value itself, and the right analysis depends on which. The same structure
appears far from the clinic: a survey question people skip, a sensor that
drops readings when it overheats, or a group label in a mixture model that
was never observed at all because it was never observable.

This chapter sorts the reasons values go missing into three kinds, and shows
when the reason can be left out of the analysis. It then builds the
expectation-maximisation algorithm, which finds the maximum likelihood
estimate by alternating between guessing the missing values and refitting
the model. It ends with multiple imputation, weighting by response
probabilities, and what to do when the reason for missingness cannot be
learned from the data. The chapter establishes that a likelihood with hidden
pieces can still be maximised, measured, and checked, provided you are honest
about why the pieces are hidden.
