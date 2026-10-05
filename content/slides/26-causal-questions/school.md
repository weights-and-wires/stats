---
title: Causal questions
subtitle: When does a pattern in your data tell you what would happen if you acted?
notes: |
  Today's question sits under almost every business decision made from data: if we change this, will that change? We will see why a real pattern can give the wrong answer, and what an experiment does to give the right one.
---

# Introduction

A pattern in the data and the effect of acting on it are different things.

Note:
This section sets up the question with examples from work and lays out the route for the session.

### Two real patterns, one wrong question {#hook}

- A hospital: patients on a new drug recovered faster than patients not on it
- A retailer: customers who saw a promotional email spent more that month
- Both patterns are real
- The decision needs something else: **if we gave the drug, or sent the email, would the outcome change?**

> [!KEY]
> How strongly two things move together is not, in general, how much one changes the other.

Note:
Open with the two cases from the chapter introduction, because everyone in the room has seen a dashboard like these. Doctors may have given the drug to patients already recovering well. Customers who opted into email may have been the biggest spenders before any email arrived. Stress that nothing is wrong with the data. The trouble is the question we ask of it.

### Ice cream and drownings {#ice-cream video=moves-together book=s-the-idea}

- Ice cream sales and drowning deaths rise together every summer
- Nobody believes a cone makes you drown
- Hot weather sends more people to buy ice cream **and** more people to swim
- Swimming carries the drowning risk

> [!QUESTION] But the link in the data is real, isn't it?
> Yes. The association is real. It is not a causal link between the two, because a third thing drives both.

Note:
Use the silliest example first, so the logic is easy to see before the stakes rise. The pattern is genuine and would survive any statistical test of association. What it cannot tell you is what happens if you ban ice cream. Keep this picture in mind, because every later example has the same shape.

### What you already know {#already-know}

- The last chapter: a model that predicts well can still be useless for deciding what to do
- A rate is a count divided by a group size
- A combined rate mixes subgroups, and the mix matters
- Today adds the missing piece: **when does a difference in rates mean an effect?**

Note:
Link back to model selection. There we chose the model that predicts best, and prediction asks which value tends to accompany a pattern of inputs. A decision asks what happens when you change an input. Those questions can have different answers, and today is about telling them apart. The only arithmetic we need is rates and weighted averages.

### The road ahead {#roadmap}

The session moves from spotting the trap to fixing it.

```mermaid
flowchart LR
  A["When patterns mislead"] --> B["Why an experiment settles it"]
  B --> C["The kidney-stone reversal"]
  C --> D["Summary"]
```

Note:
First we name the third variable that creates false links. Then we see why a coin flip removes it, along with the practical machinery of real trials. Then we work a famous medical dataset where combining two groups reverses the answer. We finish with a decision guide you can use on Monday.

# When patterns mislead

Note:
This section gives the trap a name, the confounder, and shows it turning up in very different settings.

### The confounder {#confounder video=confounder book=s-the-idea}

A **confounder** affects both the supposed cause and the effect.

```mermaid
flowchart TD
  W["Hot weather"] --> I["Ice cream sales"]
  W --> D["Drowning deaths"]
```

It creates an association even if neither affects the other.

Note:
Point at the picture. There is no arrow between ice cream and drownings, yet the two move together because both hang off temperature. That is the whole definition: a variable that affects both the thing you call the cause and the thing you call the effect. Next, the same shape in settings where the wrong answer costs money or lives.

### The same shape, everywhere {#same-shape book=s-the-idea}

- **Fire trucks:** bigger fires get more trucks and do more damage
- **Drugs:** doctors give the drug to patients already doing better
- **Marketing:** keen customers opt into email and already spend more

> [!QUESTION] Should the fire service send fewer trucks, then?
> No. Fire size drives both. Comparing damage across truck counts compares fire sizes, not truck counts.

Note:
Walk through each line and ask the room to name the confounder before you do. Fire size, how the patient was doing before treatment, and how keen the customer already was. The fire-truck question is a good one to put to the audience. The answer is no: the comparison says nothing about sending fewer trucks to one particular fire. So how do we break the link? We take the choice away from anyone with a reason to choose.

# Why an experiment settles it

Note:
This section explains what random assignment does that careful watching cannot, and the three pieces of machinery that make a real trial fair.

## Random assignment

### Let a coin decide {#coin-flip video=coin-flip book=s-the-idea}

An **experiment** takes the choice away from anyone with a reason to choose.

```mermaid
flowchart LR
  P["Patients"] --> C{"Coin flip"}
  C -->|heads| T["Treatment group"]
  C -->|tails| K["Control group"]
  T --> O["Compare outcomes"]
  K --> O
```

Nobody, not the doctor and not the patient, decides who gets the drug.

Note:
The coin does not know who is frail, who is old, or who is keen. Each patient gets heads or tails, and that alone decides the group. In one illustration, two hundred patients, a third of them frail, split by coin into groups of 101 and 99 with close to the same share of frail patients in each. Next, why that balance is the whole point.

### Why the coin works {#why-coin book=s-the-idea}

- Over many patients, the coin favours no one
- The groups end up alike on average in **every** respect, seen or unseen
- They differ only in the treatment they received
- Any difference in outcomes has nowhere else to come from

> [!QUESTION] Has skipping randomisation ever misled a real trial?
> Yes. In the 1954 polio trial, the non-randomised control group had 46 cases per 100,000, against 57 for placebo. It understated the vaccine's effect.

Note:
Stress "seen or unseen". You can adjust for the confounders you thought of, but the coin also balances the ones nobody thought of. The polio story makes it concrete: unvaccinated children of refusing families had 36 cases per 100,000, well below the placebo group's 57. Consent was a confounder, and a control group that mixed in refusers came out at 46, understating the vaccine's effect. Only the randomised, placebo-controlled arm gave the honest comparison. If asked about small trials: with 10 per group, a 10-point imbalance on a hidden trait happens about two times in three; with 500 per group, about twice in a thousand.

## The machinery of a fair trial

### Control, placebo, blinding {#three-pieces video=three-pieces book=s-the-idea}

- **Control group:** no treatment, or the standard one, to separate the drug's effect from recovery that happens anyway
- **Placebo:** a fake treatment that looks real, given to the control group
- **Blinding:** patients, and often the doctors recording outcomes, don't know who got what

> [!QUESTION] Is the placebo effect large enough to matter?
> Expecting to get better can make a patient report feeling better. Both groups need that expectation, or the comparison mixes it in.

Note:
Each piece closes a different gap. The control group answers "compared with what?". The placebo gives both groups the same expectation of treatment. Blinding stops a doctor who knows from judging the drug's patients more generously, even without meaning to. In business terms, a holdout group in an email campaign is your control group.

### What an observational study can and can't do {#observational video=observational book=s-the-idea}

An **observational study** watches without assigning anything.

- **Can:** rule things out, suggest what to test, add to a case alongside other studies
- **Can't:** rule out a confounder nobody measured

> [!QUESTION] 50,000 patients who chose their treatment, or 500 randomised?
> The 500. Size shrinks the noise, but it does nothing about who sorted into which group.

Note:
Observational data is often all you have, because an experiment would be impossible or unethical. It is still evidence. The limit is that nothing in the design forces the groups to be alike. Stress the last question, because professionals with big data assume volume fixes bias. A huge observational study measures the wrong number very precisely.

# The kidney-stone reversal

Note:
This section works a famous real dataset where the combined numbers point one way and every subgroup points the other. Three formulas carry all the arithmetic.

### Three formulas {#formulas video=formulas book=s-the-formulas-you-need}

With $n$ people in a group and $x$ of them recovering, the rate is $\hat p = x/n$, and the estimated effect is $\hat p_{\text{treatment}} - \hat p_{\text{control}}$.

The combined rate across two subgroups:

$$\hat p_{\text{combined}} = \frac{n_1 \hat p_1 + n_2 \hat p_2}{n_1 + n_2}$$

> [!KEY]
> A combined rate is a weighted average. Change the weights and the answer can change.

Note:
The first two formulas are familiar. The third is the one to stare at. Each subgroup's rate is weighted by how many people it holds. If two treatments put different numbers of patients into the harder subgroup, their combined rates are averages over different mixes. That is exactly what happens next.

### The kidney-stone data {#kidney-rows video=kidney-rows book=s-a-worked-example}

Treatment A is open surgery, B a less invasive procedure. Success means the stone was gone at follow-up.

| | Treatment A | Treatment B |
|---|---|---|
| Small stones | 81 / 87 | 234 / 270 |
| Large stones | 192 / 263 | 55 / 80 |

$$\hat p_{A,\text{small}} = \tfrac{81}{87} \approx 0.93,\quad \hat p_{A,\text{large}} = \tfrac{192}{263} \approx 0.73$$

$$\hat p_{B,\text{small}} = \tfrac{234}{270} \approx 0.87,\quad \hat p_{B,\text{large}} = \tfrac{55}{80} \approx 0.69$$

Note:
Steps one and two of the worked example. Read the rows aloud. On small stones, A succeeds 93% of the time against 87% for B. On large stones, A succeeds 73% against 69%. Treatment A wins both comparisons. Ask the room to predict the combined result before you show it.

### Combine the rows, and the winner flips {#kidney-reversal video=kidney-reversal book=s-a-worked-example}

Combined: A succeeds $273/350 = 0.78$, B succeeds $289/350 \approx 0.83$.

```mermaid
xychart-beta
  title "Success rate by stone size"
  x-axis ["A small", "B small", "A large", "B large", "A all", "B all"]
  y-axis "Success rate (%)" 0 --> 100
  bar [93, 87, 73, 69, 78, 83]
```

Note:
Step three. A wins on small stones and wins on large stones, yet B wins overall, 83% against 78%. This is real data, not a trick. Let the surprise land for a moment, then ask the obvious question: how can a treatment win every subgroup and lose the total? The answer is the weights.

### The weights explain it {#kidney-weights book=s-a-worked-example}

- A treated **263** large stones and only **87** small: its average leans towards its weaker large-stone rate
- B treated **270** small stones and only **80** large: its average leans towards its stronger small-stone rate
- Stone size decided who got which treatment **and** who was likely to recover

> [!QUESTION] Which number should I report?
> The rows. Treatment A is better for a patient with either stone size.

Note:
Step four. Doctors sent the harder cases to open surgery, so A's combined rate is scored on a tougher mix of patients. Stone size is the confounder here: it drives both the treatment choice and the chance of success. The combined row compares patient mixes as much as treatments. Can we get one honest overall number instead of two rows?

### One honest overall number {#standardised book=d-using-the-same-weights-for-both-groups}

Score both treatments on the **same** mix: all 700 patients, 357 small and 343 large.

$$\text{standardised rate} = \tfrac{357}{700}\,\hat p_{\text{small}} + \tfrac{343}{700}\,\hat p_{\text{large}}$$

- Treatment A: about 0.83
- Treatment B: about 0.78

> [!QUESTION] Why those weights?
> Any fixed weights used for both treatments are fair. These describe all 700 patients.

Note:
The combined row let each treatment choose its own weights. Standardising forces a common mix, and A comes out ahead by about five points, the same direction as both rows. It answers a policy question: what success rate would each treatment have if given to all 700 patients? The only rule is never to let each group pick its own weights.

### Common mistakes {#mistakes video=mistakes book=s-common-mistakes}

- Reading "moves together" as "one causes the other"
- Trusting an observational study as much as a randomised one
- Combining subgroups without checking whether the direction reverses
- Forgetting the placebo effect
- Assuming a bigger observational study fixes a biased one

Note:
Every mistake on this list appeared earlier in the session, so use the slide as a recap. Ask the room to attach an example to each: ice cream, the 50,000-patient study, the kidney stones, the placebo, and the 50,000 again. The third mistake is the one to build into a habit: before trusting a combined number, break it down by a plausible confounder.

# Summary

Note:
We close with the ideas to keep, the formulas, a decision guide, and where the story goes next.

### Key ideas {#key-ideas video=where-next}

- A **confounder** drives both the supposed cause and the effect
- **Random assignment** makes the groups alike in every respect, seen or unseen
- A **combined rate** is a weighted average, so different weights can reverse a comparison
- A bigger observational study is more precise, not less biased

Note:
These four sentences are the chapter. If someone remembers only one, make it the second, because it explains why randomised trials hold the place they do in medicine and in product testing. The third explains a reversal that catches experienced analysts. Next, the formulas on one slide.

### Formulas to remember {#formulas-recap book=s-the-formulas-you-need}

| Quantity | Formula |
|---|---|
| Rate in a group | $\hat p = x/n$ |
| Estimated effect | $\hat p_{\text{treatment}} - \hat p_{\text{control}}$ |
| Combined rate | $\dfrac{n_1 \hat p_1 + n_2 \hat p_2}{n_1 + n_2}$ |

> [!TIP]
> Before trusting a combined rate, recompute it within each level of a likely confounder.

Note:
Three formulas, all arithmetic. The estimated effect is only an effect when the groups were comparable, which is the whole lesson. The combined-rate formula is the tool for spotting reversals. The tip turns it into a habit for any report that pools groups.

### Which evidence, when {#which-when}

A guide for the next time someone says "the data show X causes Y".

```mermaid
flowchart TD
  Q["Can you assign the treatment at random?"] -->|yes| E["Run an experiment with a control group"]
  Q -->|no| O["Observational study"]
  O --> L["List plausible confounders"]
  L --> S["Compare within their levels"]
  S --> C["Report it as suggestive, not settled"]
```

Note:
If you can randomise, do it: an A/B test or a holdout group answers the causal question directly. If you cannot, the observational route is still useful, but it needs the confounders named, the comparison made within their levels, and honest language at the end. Nothing in the observational route protects you from the confounder you did not list.

### What's next {#whats-next book=s-stepping-up}

- The next tier gives each patient **two potential outcomes**, one with treatment and one without, and only one is ever seen
- That explains why the average effect is the right target, and what randomisation does to reach it
- The next chapter, **Data in time**: causal reasoning assumed interchangeable observations, and observations that arrive in order are not

Note:
We never wrote down "the drug's effect on you" as a number. The undergraduate tier does, and the fact that you only see one of two outcomes turns out to explain everything we argued today. The next chapter changes a different assumption: our patients could be shuffled freely, but daily sales or monthly prices cannot, and order brings its own traps.
