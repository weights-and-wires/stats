---
title: Probability as a measure
subtitle: What a number between zero and one attached to an event means
notes: |
  Everyone in this room uses probabilities at work: a forecast, a risk score,
  a churn estimate. Today we pin down what those numbers claim, using nothing
  more than a die, a pack of cards, and three short rules.
---

# Introduction

A forecast, a risk score, a churn rate: what does the number claim?

Note:
We start with a number you meet every week and ask what it claims. Then we
set out the plan for the session.

### A forecast you can't check in one day {#forecast-hook book=d-where-this-is-used-reading-a-weather-forecast}

- The weather app says **30% chance of rain**
- Tomorrow it either rains or it doesn't
- So what did the 30% claim?

> [!QUESTION] If it stays dry, was the app wrong?
> Not on one day. A 30% forecaster is right if it rains on about 30% of the
> days they say 30%. Rain on 13 of 40 such days, say, gives 0.325: well calibrated.

Note:
Open with something everyone has seen. A single day can't prove the forecast
right or wrong, because on one day it either rains or it doesn't. Only a long
record of forecasts can test it, and that idea of a long record comes back
later in the session. Ask the room how they would check a forecaster before you
reveal the answer.

### The question for today {#the-question}

**What does a number between zero and one attached to an event mean?**

- Last chapter: judging a guess means reasoning about data you haven't seen
- That reasoning needs its own arithmetic
- This chapter supplies it: outcomes, events, and three rules

> [!KEY]
> "Probability one half" is a claim you can check once the rules are in place.

Note:
Link back to the previous chapter, where we judged how good a guess was. Every
argument about samples assumes the word random already means something
precise. Today we supply that meaning. Stress that the whole of probability
rests on a short list, and we'll write that list down in the next few minutes.

### Roadmap {#roadmap}

The session climbs in four steps:

```mermaid
flowchart LR
  A["Outcomes and events"] --> B["Three rules"]
  B --> C["Worked examples"]
  C --> D["Summary"]
```

Note:
Here is the plan. First, the vocabulary: experiments, outcomes, sample spaces,
and events. Then the three rules every probability obeys, and the shortcuts
they give us. Then worked examples with two dice and with real data. We finish
with a summary and a look at the next chapter.

# Outcomes and events

The vocabulary that every later chapter uses.

Note:
Before we can attach a number to anything, we need words for what the number
attaches to. That is this section.

### Experiments, outcomes, and the sample space {#sample-space video=experiment book=s-the-idea}

- **Random experiment**: you can't predict the result, but you can list every possible result
- **Outcome**: one possible result
- **Sample space** $S$: the set of all outcomes

```mermaid
flowchart LR
  E["Roll one die"] --> S["S = {1, 2, 3, 4, 5, 6}"]
  S --> A["Event: even = {2, 4, 6}"]
```

Note:
Rolling a die is the standard random experiment. You can't say what it will
show, but you can list all six possibilities before you roll. That list is the
sample space. Stress that the list comes first: the experiment is defined by
what could happen, not by what does happen. The next slide picks out the
collections of outcomes we care about.

### Events are sets of outcomes {#events book=s-the-idea}

- An **event** is any collection of outcomes you care about
- "Even" is the event $\{2, 4, 6\}$
- "Shows a 4" is the event $\{4\}$, with one outcome
- An event happens when the actual outcome is in it

> [!QUESTION] Isn't "even" an outcome?
> No. It's an event holding three outcomes. Probabilities attach to events;
> an outcome is an event with one member.

Note:
This distinction trips people up all the way through the course. An outcome is
a single result; an event is a set of them. When a dashboard reports the
probability of churn, churn is an event made of many individual customer
histories. Next, the simplest way to get a number for an event: counting.

### Equally likely outcomes: count them {#counting video=counting book=s-the-idea}

When every outcome in a finite $S$ is equally likely:

$$P(A) = \frac{\text{number of outcomes in } A}{\text{number of outcomes in } S}$$

- Even on one die: $P(\text{even}) = 3/6 = 0.5$

> [!QUESTION] Rain or no rain: two outcomes, so one half each?
> No. The counting rule needs equally likely outcomes. Rain and no rain
> aren't, so counting gives a wrong answer with no warning.

Note:
Counting is the rule most people learned at school, and it works for dice,
coins, and shuffled cards. Stress the condition: equally likely outcomes. A
biased die or a race between runners of different speeds needs a different
assignment. The rules on the next slides hold either way, which is why they
matter more than the counting formula.

# The three rules

Whatever assigns the numbers, three rules must hold.

Note:
Counting is one way to assign probabilities. This section gives the rules that
every assignment must obey, whether it comes from counting, from data, or from
a model.

### Three rules every probability obeys {#three-rules video=three-rules book=s-the-idea}

1. Every probability is between 0 and 1
2. The whole sample space has probability 1: $P(S) = 1$
3. If $A$ and $B$ share no outcome, $P(A \text{ or } B) = P(A) + P(B)$

> [!QUESTION] Why these three and not others?
> They're true of every fraction from a long record: a fraction sits in
> $[0,1]$, "something happened" is the whole record, and non-overlapping
> counts add.

Note:
These three rules are the whole foundation. Stress that they came from
somewhere: take any long record of an experiment and the fraction of times an
event happened obeys all three. A probability is the value those fractions
settle towards, so it has to obey them too. Everything else we use today
follows from these three.

### Disjoint events {#disjoint book=s-the-idea}

- **Disjoint**: the two events share no outcome
- "Shows 1" and "shows 6" are disjoint
- "Even" and "above 3" are not: 4 and 6 sit in both
- Rule 3 only applies to disjoint events

> [!QUESTION] Are disjoint events independent?
> No, the opposite. If one happens, the other can't, so knowing one tells you
> everything about the other. The next chapter defines independence.

Note:
Rule 3 needs a precise word, and disjoint is that word. Check the overlap
before you add. The question about independence comes up in every class,
because both words sound like "unrelated". Disjoint events with positive
probability are strongly dependent. Next we use the rules to get our first
shortcut.

### The complement rule {#complement video=complement book=s-the-formulas-you-need}

The **complement** $A^c$ is everything in $S$ outside $A$.

- $A$ and $A^c$ are disjoint and together fill $S$
- Rules 2 and 3 give $P(A) + P(A^c) = 1$

$$P(A^c) = 1 - P(A)$$

- Not rolling a 6: $1 - 1/6 = 5/6$
- The impossible event $\varnothing$ is the complement of $S$, so $P(\varnothing) = 0$

Note:
This is the first result we derive rather than assume. Walk through it slowly:
two pieces, no overlap, together they make everything. The complement rule is
the workhorse for "at least one" questions, which we'll see in the worked
examples. It holds for a biased die or tomorrow's weather, because no counting
was used.

### Subtract the overlap once {#overlap video=overlap book=s-the-idea}

When $A$ and $B$ can both happen, adding counts the overlap twice:

$$P(A \text{ or } B) = P(A) + P(B) - P(A \text{ and } B)$$

- Even $= \{2,4,6\}$, above 3 $= \{4,5,6\}$, overlap $= \{4,6\}$
- $3/6 + 3/6 - 2/6 = 4/6 = 2/3$
- Check: $\{2,4,5,6\}$ has four outcomes

> [!WARNING]
> A probability above 1 is the alarm that you forgot the overlap.

Note:
Picture the outcomes 4 and 6: they're in both events, so adding the two
probabilities counts them twice. Subtracting the overlap once fixes it. The
formula is bookkeeping, not a new law. A shop where 60% buy a case and 50% buy
a screen guard doesn't have a 110% chance of selling one or the other.

### Which addition rule? {#which-rule book=s-the-formulas-you-need}

Ask one question before you add:

```mermaid
flowchart TD
  Q["Can A and B both happen?"] -->|"No, disjoint"| D["P(A or B) = P(A) + P(B)"]
  Q -->|Yes| G["P(A or B) = P(A) + P(B) − P(A and B)"]
```

Note:
This decision is the one people get wrong under time pressure. The general
rule always works, because for disjoint events the overlap term is zero. So if
in doubt, use the general rule and compute the overlap. Next, how these
numbers connect to the long-run record we started with.

### Relative frequency settles down {#frequency video=frequency book=s-the-idea}

- One roll tells you nothing about $P(4)$
- Over many rolls, the fraction of 4s closes in on $1/6$ and stays close

```demo
{ "id": "dice-and-frequencies", "caption": "Roll the dice many times and watch the relative frequency of each face close in on 1/6." }
```

> [!QUESTION] Three heads in a row: is tails due?
> No. The coin keeps no record. Settling down happens over many tosses, not a
> handful.

Note:
Run the demo live. Start with ten rolls and point out how far the fractions
wander, then roll a thousand. This is the relative frequency meaning of
probability: a description of the long run, not a promise about the next roll.
It is also how the weather office checks its 30% forecasts. Next, we put the
rules to work.

# Worked examples

Two dice first, then probabilities from real data.

Note:
Rules are only convincing once you've used them. We start with two dice, where
we can check every answer by counting, then move to data where counting
doesn't apply.

### Two dice: the sum is 8 {#sum-eight video=two-dice book=s-a-worked-example}

36 equally likely pairs. Five sum to 8: (2,6), (3,5), (4,4), (5,3), (6,2).

$$P(\text{sum} = 8) = 5/36$$

```mermaid
xychart-beta
  title "Sum of two fair dice"
  x-axis "Sum" [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
  y-axis "Probability" 0 --> 0.18
  bar [0.028, 0.056, 0.083, 0.111, 0.139, 0.167, 0.139, 0.111, 0.083, 0.056, 0.028]
```

Note:
Write the first die and the second die as a pair, so there are six times six
pairs, all equally likely. The chart shows why the eleven sums are not equally
likely: a 7 has six pairs and a 2 has one. Read off the bar at 8: five
thirty-sixths, about 0.139. Next, a question where counting directly is
fiddly.

### At least one 6: count the complement {#at-least-one-six video=at-least-one-six book=s-a-worked-example}

- "No 6 on either die": $5 \times 5 = 25$ pairs

$$P(\text{at least one } 6) = 1 - \frac{25}{36} = \frac{11}{36}$$

- Check: the last row and last column of the grid hold 11 cells

> [!QUESTION] Why not count the pairs with a 6 directly?
> You can, but (6,6) sits in both "first die 6" and "second die 6", so it's
> easy to double-count. The complement has no overlap to manage.

Note:
"At least one" is the signal to reach for the complement. Counting the
complement is a clean five-by-five block. Point out the double-counting trap:
six pairs with the first die a 6 plus six with the second die a 6 gives 12,
which counts the double six twice. The correct answer is 11.

### A sum of 8, or a double {#eight-or-double video=eight-or-double book=s-a-worked-example}

- $A$ = sum is 8: 5 pairs
- $B$ = both dice match: 6 pairs, (1,1) to (6,6)
- Overlap: only (4,4)

$$P(A \text{ or } B) = \frac{5}{36} + \frac{6}{36} - \frac{1}{36} = \frac{10}{36} = \frac{5}{18}$$

A little more often than one roll in four.

Note:
This is the general addition rule on a real question. The two events overlap
in exactly one pair, the double four, so we subtract it once. Ask the room to
predict the answer before you show it. Five eighteenths is about 0.28. Next,
the case most of you meet at work: probabilities from data, not dice.

### Probabilities from data: blood groups {#blood-groups book=d-a-third-worked-example-probabilities-from-data}

500 donors at a camp: O 180, B 160, A 110, AB 50.

```mermaid
pie title "Blood group of 500 donors"
  "O" : 180
  "B" : 160
  "A" : 110
  "AB" : 50
```

- Can give to group B: $P(O \text{ or } B) = 0.36 + 0.32 = 0.68$
- A or B antigen: $0.32 + 0.42 - 0.10 = 0.64$

Note:
Most real probabilities come from records, and these four outcomes are far
from equally likely. The relative frequencies are 0.36, 0.32, 0.22, and 0.10,
and they add to 1. Groups O and B are disjoint, so they add. The A antigen
appears in A and AB, the B antigen in B and AB, and they overlap in AB. Check
by complement: only group O has neither, and one minus 0.36 is 0.64.

### Common mistakes {#mistakes video=mistakes book=s-common-mistakes}

- Adding overlapping events without subtracting the overlap
- Counting outcomes that aren't equally likely
- Treating a short run as evidence about the rule
- Confusing an event with an outcome
- Assuming disjoint means independent

> [!TIP]
> Before any sum, ask: are these outcomes equally likely, and do these events overlap?

Note:
These five mistakes account for most wrong answers. In 1754 d'Alembert put
the chance of at least one head in two tosses at 2/3, by counting three cases
that aren't equally likely; the answer is 3/4. Seven or more heads in ten fair
tosses happens about one time in six, so it's weak evidence of bias. The tip
is the habit worth keeping.

# Summary

What to take away, and where we go next.

Note:
Let's pull the session together in three slides.

### Key ideas {#key-ideas}

- A sample space lists every outcome; an event is a set of outcomes
- Counting works only when outcomes are equally likely
- Three rules: between 0 and 1, $P(S) = 1$, disjoint events add
- Complement and addition rules follow from the three rules
- Relative frequency settles down over the long run, not the short run

Note:
If you remember one thing, remember that the three rules hold for every
probability, from dice, data, or a model. Counting is a special case. The
complement and addition rules aren't extra laws; they're consequences of the
three rules. And probability describes the long run, which is how forecasts
are checked.

### Formulas to remember {#formulas book=s-the-formulas-you-need}

The following table lists each formula and when it applies:

| Rule | Formula | When |
|---|---|---|
| Counting | $P(A) = \lvert A\rvert / \lvert S\rvert$ | Equally likely outcomes only |
| Bounds | $0 \le P(A) \le 1$, $P(S) = 1$ | Always |
| Complement | $P(A^c) = 1 - P(A)$ | Always |
| Disjoint addition | $P(A \text{ or } B) = P(A) + P(B)$ | No shared outcome |
| General addition | $P(A \text{ or } B) = P(A) + P(B) - P(A \text{ and } B)$ | Always |

Note:
Here is the reference card. Stress the When column more than the formulas.
Counting has a condition, disjoint addition has a condition, and the rest hold
always. The general addition rule covers the disjoint case too, with the
overlap term equal to zero.

### What's next {#whats-next video=where-next book=s-stepping-up}

- Most probabilities worth having change the moment you learn something
- Next chapter: conditioning and Bayes' rule
- It also defines independence properly

> [!QUESTION] How does this get more rigorous?
> The next tier states the rules as axioms for any sample space, finite or
> infinite, and adds counting tools for spaces too big to list.

Note:
Today every probability was fixed. In practice, a probability changes when you
learn something: a test result, a customer's last purchase, the first card
dealt. That is conditioning, and it's the next chapter. It's also where
independence gets its proper definition, which settles the disjoint versus
independent question for good.
