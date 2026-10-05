---
title: Many tests at once
subtitle: What breaks when you run twenty tests instead of one?
notes: |
  Every test so far has answered one question at a time. Today we ask what happens to the familiar 5% promise when you run a whole batch of tests in one sitting, and how to repair it.
---

# Introduction

One snack looks like a winner. Is it?

Note:
We open with a story from a school canteen. It looks harmless, and it hides the most common mistake in applied statistics.

### Twenty snacks and one winner {#twenty-snacks video=twenty-snacks book=s-the-idea}

- A canteen sells 20 different snacks
- A teacher tests each one for a link to board-exam marks
- Every test uses the usual 5% significance level
- Extra-spicy chips comes back significant, with p = 0.03

> [!QUESTION] A p-value of 0.03 is below 0.05. Why not print it?
> Because it was one of 20 tries. By the end of this talk, 0.03 no longer clears the bar.

Note:
Tell the story plainly. The teacher did nothing wrong on any single test. Ask the room whether they would put the chips result on the noticeboard. Most will say yes, since 0.03 is below 0.05. Hold that answer. At work this is the dashboard with forty metrics where one of them turned green, or the marketing team that tried twenty ad variants and found a winner.

### What you already know {#already-know video=one-test book=s-the-idea}

From the hypothesis-testing chapter you can already:

- State a null hypothesis, such as "this snack has no link to marks"
- Run a test at level α, usually 0.05
- Read the promise: if the null is true, a false alarm happens 5% of the time

That is one false alarm in every 20 tests of a true null.

> [!KEY]
> The 5% promise is made **per test**, not per search.

Note:
Remind the audience what a single test promises. If there is truly no link, the test still cries wolf one time in twenty, by pure chance. For one test, that is a small risk you accept. The key point is that the promise belongs to one test. Nothing in it says what happens across twenty tests run together. That gap is today's subject.

### The road ahead {#roadmap}

The talk climbs in three steps.

```mermaid
flowchart LR
  A["Why many tests break"] --> B["The Bonferroni fix"]
  B --> C["Beyond the fix"]
  C --> D["Summary"]
```

Note:
Here is the plan. First we put a number on how badly twenty tests break the 5% promise. Then we build the repair, due to Bonferroni, and work the canteen example through it. Then we look at the common mistakes, at a different question scientists ask, and at where this arithmetic decides real announcements. We close with a summary.

# Why many tests break

Twenty honest tests make a dishonest search.

Note:
This section answers one question: if none of the twenty snacks does anything, how likely is it that at least one still looks significant?

### How often does a search find a winner? {#many-searches video=many-searches book=s-the-idea}

- Picture 100 separate canteen searches, each testing 20 snacks
- In every search, no snack has any real link to marks
- Count the searches with at least one "significant" snack
- About 64 of the 100 find a winner

> [!QUESTION] So most searches find something that isn't there?
> Yes. Two searches in three crown a winner by luck alone.

Note:
Make the picture concrete. A hundred teachers in a hundred schools run the same twenty-snack search, and in every school the snacks do nothing. Roughly sixty-four of those teachers still find a winner. The lecture video shows this as a grid of cards lighting up. The next slide shows where the number 64 comes from.

### Why the answer isn't 20 × 5% {#the-arithmetic video=the-arithmetic book=s-the-idea}

Count the opposite event: **no** false alarm at all.

- One test stays quiet with probability 0.95
- Twenty independent tests all stay quiet with probability $0.95^{20} = 0.358$
- At least one false alarm: whatever is left

$$P(\text{at least one false alarm}) = 1 - 0.95^{20} = 1 - 0.358 = 0.642$$

> [!QUESTION] Why not add: 20 × 5% = 100%?
> Adding counts a search where two tests fire twice, and one where three fire three times. So the sum is never too small, and here it is far too big.

Note:
Walk through the complement rule slowly. "At least one" is awkward to count, because it covers one, two, three, and so on. Its opposite, "none", is one multiplication. Independence lets you multiply 0.95 by itself twenty times. Then stress the question in the callout. Adding the chances counts the overlaps more than once, which is why it reaches an impossible 100%. Remember that the sum is too big, because the fix relies on it.

### The risk climbs fast {#climb book=d-why-the-chance-of-a-false-alarm-climbs-so-fast}

The chance of at least one false alarm, $1 - 0.95^m$, for $m$ tests of true nulls.

```mermaid
xychart-beta
  title "Chance of at least one false alarm"
  x-axis "Number of tests m" [1, 2, 5, 10, 14, 20, 30, 50, 100]
  y-axis "Probability" 0 --> 1
  line [0.05, 0.098, 0.226, 0.401, 0.512, 0.642, 0.785, 0.923, 0.994]
```

By 14 tests a false alarm is more likely than not.

Note:
Point at the curve. One test gives 5%. Ten tests give 40%. Fourteen tests cross one half, so a false alarm becomes more likely than not. A hundred tests give more than 99%, which is close to certain. Ask the audience how many metrics their weekly dashboard shows. Most dashboards sit well to the right of fourteen.

### How many false alarms to expect {#count book=d-why-the-chance-of-a-false-alarm-climbs-so-fast}

With 20 tests of true nulls, the count of false alarms is binomial, $n = 20$, $p = 0.05$.

```mermaid
xychart-beta
  title "Number of false alarms in 20 tests"
  x-axis "False alarms" [0, 1, 2, 3, 4, 5]
  y-axis "Probability" 0 --> 0.4
  bar [0.358, 0.377, 0.189, 0.060, 0.013, 0.002]
```

> [!QUESTION] One false alarm on average. Why worry?
> Because 26% of searches give two or more.

Note:
This links back to the binomial distribution. The mean is n times p, which is one false alarm. The chance of none is 0.358, so the chance of at least one is the 0.642 from before. These are two descriptions of the same distribution. More than a quarter of the time, a search of twenty true nulls throws up two or more significant results. That is enough for a confident-looking report.

# The Bonferroni fix

Make each test harder to pass.

Note:
We know the problem. This section builds the repair: a stricter bar for every test, chosen so that the whole search keeps its 5% promise.

## The rule

### The formulas you need {#formulas video=formulas book=s-the-formulas-you-need}

Write $\alpha$ for the level of one test and $m$ for the number of tests.

With no fix, for independent tests of true nulls:

$$P(\text{at least one false alarm}) = 1 - (1 - \alpha)^m$$

The Bonferroni fix tests every hypothesis at the stricter level

$$\alpha^* = \frac{\alpha}{m}$$

This keeps the chance of even one false alarm in the whole batch at or below $\alpha$.

Note:
Here are the two formulas for the chapter. The first measures the danger. The second is the repair: divide the level by the number of tests. With twenty snacks, each snack has to clear 0.0025 instead of 0.05. The whole search then has at most a 5% chance of any false alarm. Next we see why this works.

### Why dividing is safe {#why-safe video=the-fix-works book=d-why-dividing-by-the-number-of-tests-is-safe}

For any events, the chance that at least one happens is **at most** the sum of their chances.

$$P(\text{any false alarm}) \le \underbrace{\frac{\alpha}{m} + \dots + \frac{\alpha}{m}}_{m \text{ terms}} = \alpha$$

> [!QUESTION] What if the snack tests used the same students?
> The fix still holds. The sum rule never multiplies, so it never needs independence.

> [!TIP]
> With independent tests, Bonferroni aims at 5% and lands at 4.88%. Very little is given away.

Note:
This is the "sum is too big" fact turned into a guarantee. Each true null fires with chance at most alpha over m. Add m of those and you get alpha. The proof never multiplied probabilities, so it holds even when the tests are linked, for example when the same students answered every snack question. The cost is small: for twenty independent tests, the true risk is 1 minus 0.9975 to the power 20, about 4.88%.

## Worked example

### The canteen, corrected: steps 1 and 2 {#worked-1 video=worked-example book=s-a-worked-example}

Take $m = 20$ snacks and $\alpha = 0.05$.

**Step 1.** Risk with no correction:

$$1 - (0.95)^{20} = 1 - 0.358 = 0.642$$

**Step 2.** The Bonferroni level:

$$\alpha^* = \frac{0.05}{20} = 0.0025$$

Note:
Work the steps aloud. Step one repeats the danger: a 64% chance that some snack looks linked to marks by luck alone. Step two sets the corrected bar. Each snack must reach a p-value below 0.0025, which is one twentieth of the usual bar. Next we hold the chips result up against it.

### The canteen, corrected: steps 3 and 4 {#worked-2 video=worked-example book=s-a-worked-example}

**Step 3.** The chips test gave $p = 0.03$. Compare: $0.03 > 0.0025$, so it is **not** significant under the corrected bar.

**Step 4.** Read the result:

- Alone, 0.03 looks like solid evidence
- The search gave chance 20 tries
- A 3% fluke is unsurprising with 20 tries

> [!WARNING]
> Not significant does not mean "proven to do nothing". It means the evidence is too weak for a search of 20.

Note:
This is the payoff of the opening puzzle. The same p-value, 0.03, passes the old bar and fails the corrected one. The reason is that chance had twenty separate attempts to produce a 3% surprise. Stress the warning. We have not shown the chips are useless. We have shown that this evidence cannot carry a claim once you know how wide the search was.

### A second example: eight activities and sleep {#activities book=d-a-second-example-eight-activities-and-sleep}

Eight after-school activities, tested for a link to sleep. Sorted p-values:

$$0.004,\ 0.011,\ 0.020,\ 0.041,\ 0.13,\ 0.27,\ 0.48,\ 0.77$$

- No correction: four fall below 0.05
- Bonferroni bar: $0.05/8 = 0.00625$
- Only 0.004 survives

> [!QUESTION] Are the other three false, then?
> No. They become leads to test again with fresh students.

Note:
Here is a second example with a list of real-looking p-values. Four look significant at the plain 5% level. With eight tests and nothing real, you would expect only 0.4 false alarms, so four hints that something may be going on. The question is which single results you can trust. Under Bonferroni, one survives. A sensible council reports one finding and three leads. An equivalent way to run the check is to multiply each p-value by 8 and compare with 0.05.

# Beyond the fix

Mistakes, a second question, and real science.

Note:
The arithmetic is done. This section covers how people get it wrong, a different question scientists ask about many tests, and where these numbers decide real announcements.

### Common mistakes {#mistakes video=mistakes book=s-common-mistakes}

- Testing many things, reporting only the one that "worked"
- Trusting a small p-value without asking how many tests ran beside it
- Testing again and again until a low p-value turns up
- Forgetting that the 5% applies per test unless you change it
- Dividing by the wrong $m$: count every test, reported or not

Note:
Read these as habits to catch in your own work and in reports you receive. The first is the canteen story itself. The third is the quiet version: rerunning on the same data until it works, then stopping. The last one matters for Bonferroni. The m you divide by must include every test you ran, including the ones that never reached the slide deck.

### What fraction of discoveries are false? {#fraction-false book=d-a-third-example-what-fraction-of-discoveries-are-false}

A laboratory tests 1000 chemicals at the 5% level. In truth, 900 do nothing and 100 work; a working chemical is detected 80% of the time.

```mermaid
flowchart LR
  A["1000 chemicals"] --> B["900 do nothing"]
  A --> C["100 work"]
  B --> D["45 false alarms"]
  C --> E["80 true finds"]
  D --> F["125 discoveries, 36% false"]
  E --> F
```

Note:
This is a different question from Bonferroni's. Expect 900 times 0.05, which is 45 false alarms, and 100 times 0.8, which is 80 true finds. That gives 125 discoveries, and 45 of those 125 are false, which is 36%. Every test kept its own 5% promise, yet more than a third of the list is wrong. Bonferroni would cut the false alarms to almost none, but it would also find only about 10 of the 100 working chemicals.

### A p-value is not the chance you are wrong {#not-chance-wrong book=d-a-third-example-what-fraction-of-discoveries-are-false}

- A p-value assumes the null is true
- The share of false findings also depends on how many real effects exist
- In the laboratory, 5% per test gave 36% false discoveries

> [!QUESTION] Is there a middle ground between 36% wrong and missing nine in ten?
> Yes. The false discovery rate, met in the next tier, controls the fraction of discoveries that are false.

Note:
Stress this, because professionals misread it constantly. A p-value of 0.03 does not mean a 3% chance the finding is false. The p-value is computed as if nothing were going on. How many of your discoveries are false also depends on how many real effects there were to find, which is what the tree diagram brought in. The next tier gives a target that sits between the two extremes.

### Where this decides real announcements {#real-science book=d-where-this-shows-up-in-real-science}

| Field | The rule | Why |
|---|---|---|
| Genetics | $p < 5 \times 10^{-8}$ | Bonferroni: 0.05 over about a million positions |
| Physics | Five sigma, $p \approx 2.9 \times 10^{-7}$ | A search scans many masses |
| Medicine | Name the main outcome before the trial | Fixes $m$ at one |

> [!QUESTION] Is this used outside science?
> Yes. Any A/B test with many variants or metrics faces the same arithmetic.

Note:
These are the places where this chapter's arithmetic decides what gets announced. Geneticists divide 5% by about a million positions along the genome. Physicists call it the look-elsewhere effect: a bump at some mass is much more likely than a bump at one chosen mass. Drug trials name their main outcome in advance, so the number of tests that count is one. In business, an experiment that compares many page designs or tracks many metrics has the same problem.

# Summary

Note:
We close with the ideas to keep, the two formulas, a guide for choosing what to do, and where the next tier and the next chapter go.

### Key ideas {#key-ideas video=where-next}

- A 5% test promises a false alarm rate of 5% **per test**
- Twenty independent tests of true nulls: a 64% chance of some false alarm
- Adding the chances overcounts; the complement rule gives the exact answer
- Bonferroni tests each hypothesis at $\alpha/m$
- The fix holds whether or not the tests are independent
- Count every test you ran, reported or not

Note:
Read these back as the story of the talk. The promise is per test. Twenty tests break it badly. The complement rule measures how badly. Bonferroni repairs it by dividing the bar by the number of tests, and the repair holds even when tests are linked. The last bullet is the habit that makes the repair honest.

### Formulas to remember {#formulas-summary book=s-the-formulas-you-need}

The following two formulas carry the chapter.

| What | Formula | Canteen numbers |
|---|---|---|
| Risk with no fix | $1 - (1-\alpha)^m$ | $1 - 0.95^{20} = 0.642$ |
| Bonferroni level | $\alpha^* = \alpha/m$ | $0.05/20 = 0.0025$ |

> [!TIP]
> Equivalent check: multiply each p-value by $m$ and compare with $\alpha$.

Note:
Two formulas carry the whole chapter. The first measures the danger for independent tests. The second is the fix. The tip gives the version many software packages report: an adjusted p-value, which is the raw p-value times m, capped at 1, compared against the usual 0.05.

### Which tool when {#which-tool}

A short guide for a batch of results on your desk.

```mermaid
flowchart TD
  A["How many tests were run?"] --> B["One, named in advance"]
  A --> C["Several"]
  B --> D["Use the usual α"]
  C --> E["Is one false alarm costly?"]
  E --> F["Yes: Bonferroni, α ÷ m"]
  E --> G["Many real effects expected: false discovery rate, next tier"]
```

Note:
Use this as a checklist. First ask how many tests were run, including the ones not shown. If one test was named in advance, the usual 5% is fine. If there were several and one false claim is expensive, use Bonferroni. If you expect many real effects among many tests, Bonferroni may bury them, and the next tier's false discovery rate is the better target.

### What comes next {#whats-next video=where-next book=s-stepping-up}

- **Next tier:** the family-wise error rate by name, a proof that Bonferroni needs no independence, Holm's sharper procedure, and the false discovery rate
- **Next chapter:** testing one difference at a time is a poor way to describe a relationship; a model describes the whole thing at once

Note:
The undergraduate tier names the property Bonferroni protects, the family-wise error rate, and shows Holm's procedure, which finds more real effects with the same guarantee. It also builds the false discovery rate properly. The next chapter steps back: rather than running many separate tests, it fits one model that describes the whole relationship. Thank the audience and invite questions.
