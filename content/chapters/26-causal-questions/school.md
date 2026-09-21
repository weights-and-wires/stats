---
tier: school
minutes: 12
sources:
  - "12.pdf ch. 7"
  - "Weiss ch. 1"
questions:
  - q: "A city's records show that fires attended by more fire trucks cause more damage, on average, than fires attended by fewer trucks. Should the fire department send fewer trucks? Explain what is going on."
    a: "No. The number of trucks sent and the amount of damage share a common cause: the size of the fire. A bigger fire gets more trucks dispatched, and a bigger fire also does more damage on its own. Comparing damage across different truck counts is really comparing different fire sizes, so it says nothing about what would happen if you changed the number of trucks sent to one fire. Fire size is the confounder, and it has to be accounted for before the truck count means anything."
  - q: "Why does randomly assigning patients to a treatment group and a control group let you attribute a difference in their average outcomes to the treatment?"
    a: "A coin flip for each patient does not depend on how sick they are, how old they are, or anything else about them, measured or not. Averaged over many patients, that means the treatment group and the control group end up alike on every characteristic except which group the flip put them in. Whatever difference in outcomes shows up afterwards cannot be explained by the groups having started out different, because randomisation is what stopped them starting out different."
  - q: "In the kidney-stone data, treatment A beat treatment B on small stones and beat it again on large stones separately, yet treatment B looked better once the two stone sizes were combined. What caused the reversal?"
    a: "Doctors sent more of the harder cases, the large stones, to treatment A. Treatment A's overall rate is pulled down by having treated a tougher mix of patients, while treatment B mostly treated the easier small-stone cases. Stone size affected both which treatment a patient got and how likely they were to recover, which makes it a confounder. The combined rate is a weighted average across the two stone sizes, and the weights differ between the treatments, which is exactly what lets the direction flip when you combine the groups."
  - q: "One study enrols 50,000 patients who each choose their own treatment. A second study randomly assigns only 500 patients. Which is better evidence for the drug's effect, and why?"
    a: "The randomised study of 500, despite its smaller size. When patients choose their own treatment, sicker or healthier patients can end up sorted unevenly between the groups, and that bias does not shrink no matter how many patients you add. The 50,000-patient study estimates a precise number, but it may not be the number that answers the question. Random assignment removes that sorting, so the 500-patient study is measuring the right quantity, even if it measures it with more noise."
---

Two things can rise and fall together in the data you collect without either
one causing the other. Ice cream sales and drowning deaths both go up in the
summer, but nobody thinks an ice cream cone makes you drown. The truth is
plainer: hot weather sends more people to buy ice cream and more people to
swim, and swimming is what carries the drowning risk. This chapter is about
telling the two situations apart: when a pattern in your data tells you what
would happen if you changed something, and when it only tells you that a
third thing was moving both.

## The idea

Start with three quantities: ice cream sales, drowning deaths, and
temperature. Temperature affects both of the other two. If you only ever look
at ice cream sales and drowning deaths, and ignore temperature, the two look
tightly linked, and the link is real in the data. But it is not a causal link
between them. Temperature is a **confounder**: a variable that affects both
the thing you are calling the cause and the thing you are calling the effect,
and that creates an association between them even if neither affects the
other at all.

The same shape appears with the fire trucks in the first check-yourself
question: fire size confounds truck count and damage. It appears with drugs
and outcomes, too. If doctors give a new drug to patients who are already
doing better, or hold it back from patients who are too frail to tolerate it,
then how a patient was doing before treatment confounds the choice of
treatment and the outcome.

### Why an experiment settles the question

An **experiment** settles it by taking the choice of who gets what away from
anyone with a reason to choose. You assign each patient to the treatment
group or the control group by a coin flip, or an equivalent random device.
Nobody, not the doctor and not the patient, decides who gets the drug.

Random assignment does something no amount of careful observation can. Over
many patients, a coin flip does not favour the sicker patients or the
healthier ones, the older ones or the younger ones, or any characteristic at
all, seen or unseen. The two groups end up alike on average in every respect
except the one thing you controlled: which treatment they received. Any
difference in their outcomes afterwards has nowhere else to come from.

Three pieces of machinery make this work in practice.

A **control group** receives no treatment, or the standard treatment, so you
have something to compare the new treatment against. Without one, you cannot
tell an improvement caused by the drug from an improvement that would have
happened anyway.

A **placebo** is a fake treatment, identical in appearance to the real one,
given to the control group. It exists because expecting to get better can
itself make a patient report feeling better, so both groups need to expect
treatment for the comparison to isolate the drug's own effect.

**Blinding** keeps the patient, and often the doctor recording the outcome,
from knowing who received the real treatment. A doctor who knows can, even
without meaning to, judge the drug's patients more generously.

### What an observational study can and cannot support

An **observational study** watches what happens without assigning anything.
It is what you have when an experiment is impossible or unethical, and it can
still be useful evidence. It can rule things out, suggest what to test, and
build up a case alongside other studies. What it cannot do on its own is rule
out a confounder you have not thought of or cannot measure, because nothing
in the study design forces the groups to be alike in the way random
assignment does.

## The formulas you need

Write $n$ for the number of people in a group and $x$ for how many of them
have the outcome you are counting, such as recovery.

The **rate**, or proportion, in a group:

$$\hat p = \frac{x}{n}$$

The **estimated effect** of a treatment, comparing a treatment group to a
control group:

$$\text{Estimated effect} = \hat p_{\text{treatment}} - \hat p_{\text{control}}$$

The **combined rate** across two subgroups of sizes $n_1$ and $n_2$, with
rates $\hat p_1$ and $\hat p_2$:

$$\hat p_{\text{combined}} = \frac{n_1 \hat p_1 + n_2 \hat p_2}{n_1 + n_2}$$

That last formula is the one behind the reversal in the worked example below.
A combined rate is a weighted average of the subgroup rates, and if the two
treatments send different numbers of patients into the harder subgroup, their
weighted averages can point in a different direction from every subgroup
taken alone.

## A worked example

A well-known study compared two treatments for kidney stones: open surgery
(treatment A) and a less invasive procedure (treatment B). Stones were
classed as small or large, and success meant the stone was gone at follow-up.

| | Treatment A | Treatment B |
|---|---|---|
| Small stones | 81 / 87 succeeded | 234 / 270 succeeded |
| Large stones | 192 / 263 succeeded | 55 / 80 succeeded |
| Combined | 273 / 350 succeeded | 289 / 350 succeeded |

**Step 1.** Compute the success rate for treatment A on each stone size.

$$\hat p_{A,\text{small}} = \frac{81}{87} \approx 0.93, \qquad \hat p_{A,\text{large}} = \frac{192}{263} \approx 0.73$$

**Step 2.** Compute the same for treatment B.

$$\hat p_{B,\text{small}} = \frac{234}{270} \approx 0.87, \qquad \hat p_{B,\text{large}} = \frac{55}{80} \approx 0.69$$

Treatment A wins both comparisons: 93% against 87% on small stones, and 73%
against 69% on large stones.

**Step 3.** Compute the combined rates.

$$\hat p_{A,\text{combined}} = \frac{273}{350} = 0.78, \qquad \hat p_{B,\text{combined}} = \frac{289}{350} = 0.83$$

Combined, treatment B looks better: 83% against 78%.

**Step 4.** Explain the reversal using the weights. Treatment A was given to
263 large-stone patients and only 87 small-stone ones, so its combined rate
is pulled down towards its weaker large-stone number. Treatment B was given
to 270 small-stone patients and only 80 large-stone ones, so its combined
rate is pulled up towards its stronger small-stone number. Stone size decided
who got which treatment, and it also decided who was likely to recover, so it
confounds the comparison. The honest comparison is the two rows, not the
combined row: treatment A is the better treatment for a patient of either
stone size.

## Common mistakes

- **Reading "moves together" as "one causes the other".** Ice cream and
  drownings, fire trucks and fire damage, and the kidney-stone reversal all
  show the same trap: a shared cause can link two things that do not affect
  each other at all.
- **Trusting an observational study as much as a randomised one.** An
  observational study can support a claim, but it cannot rule out an
  unmeasured confounder the way random assignment does.
- **Combining subgroups without checking whether the direction reverses.**
  The kidney-stone table shows real data where the combined comparison gives
  the opposite answer to both subgroup comparisons. Always ask what a table
  looks like broken down by a plausible confounder before trusting the
  combined number.
- **Forgetting the placebo effect.** A patient who believes they are being
  treated can improve for that reason alone, so a fair comparison needs both
  groups to believe they might be receiving the real treatment.
- **Assuming a bigger observational study fixes a biased one.** Size shrinks
  the noise in an estimate. It does nothing about a confounder that decided
  who ended up in which group.

## Stepping up

This tier explained confounding through examples and settled the question of
belief through randomisation, without ever writing down what "the effect of
the drug on you" means as a number for a single patient. The undergraduate
tier does that: it gives each patient two potential outcomes, one for
treatment and one without, and calls their difference the individual
treatment effect. You can never see both outcomes for the same patient, only
one, and that single fact — one patient, one observed outcome, two things you
would need to know the individual effect — turns out to explain precisely
why the average effect is the right question to ask instead, and precisely
what randomisation is doing to let you answer it.
