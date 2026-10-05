---
title: Resampling and rank methods
subtitle: What can you still conclude if you refuse to assume a distribution?
notes: |
  Every method so far asked you to name a shape for the data before it gave you an answer. Today we drop that demand. We work with six plants, a handful of measurements, and nothing else, and we still reach honest conclusions.
---

# Introduction

Six plants, no formula to lean on.

Note:
We start with an experiment so small that none of the usual formulas apply. The question for the whole talk is what you can still say with only the numbers you measured.

### A tiny experiment {#six-plants video=six-plants book=s-the-idea}

A researcher tests a fertiliser on six plants.

| Fertilised | Untreated |
|---|---|
| 10 cm | 1 cm |
| 11 cm | 2 cm |
| 12 cm | 3 cm |

- Fertilised mean 11 cm, untreated mean 2 cm: a gap of **9 cm**
- Could a gap that size happen by chance alone?

> [!QUESTION] Does this matter outside a greenhouse?
> Yes. A website that shows two page designs to randomly chosen visitors uses the same logic, with millions of visitors in place of six plants.

Note:
Read the table aloud. Three fertilised plants grew 10, 11, and 12 centimetres, three untreated plants grew 1, 2, and 3. The gap of 9 centimetres looks enormous. But with six plants, a lot can happen by luck. Hold on to the question on the slide: could chance alone produce a gap this big? By the end of this section you will have a precise answer, and it may surprise you.

### What you already know {#already-know book=s-the-idea}

From earlier chapters you can:

- Compare two group means
- Use $\sigma/\sqrt n$ for the spread of a sample mean
- Run a test and read a p-value

Each of those tools assumed a large sample or a known shape, such as the normal curve. Six plants give you neither.

Note:
Remind the room what they already have. The t test, the standard error of a mean, and the p-value all came with conditions: a large sample, or data that follow a named shape. With six plants we cannot check either condition. Today's tools need only the data you collected and the way you collected it. Here is the route.

### The road ahead {#roadmap}

The talk has three steps.

```mermaid
flowchart LR
  A["Shuffle the labels: a test from the data alone"] --> B["Resample the data: a spread for any statistic"]
  B --> C["Summary and which tool when"]
```

Note:
First we build a test by shuffling the group labels, and we meet ranks along the way. Then we build a standard error for a statistic that has no formula, by resampling the data. Last, a summary and a guide for choosing between the tools at work.

# Shuffling the labels

A test built from your six numbers and nothing else.

Note:
This section builds the permutation test. It needs no table and no formula for a distribution, only counting.

## The idea

### If the fertiliser did nothing {#the-trick video=shuffle book=s-the-idea}

- Then each plant grew the same amount whatever its label
- The label "fertilised" landed on three of the six numbers by chance
- So any split of the six numbers into three and three was equally likely
- List every split and compute its gap

> [!QUESTION] Why do the same six numbers tell me anything?
> They show what gaps chance alone produces. If your real gap is rare among them, chance is a poor explanation.

Note:
This is the key move of the chapter, so go slowly. If the fertiliser does nothing, the label is irrelevant to the growth numbers. Shuffling the labels then shows you every result chance could have produced with these exact plants. Fisher used the same idea in the 1920s with a colleague who claimed she could taste whether milk went in before the tea. Next we draw every split.

### All 20 splits {#twenty-splits video=twenty-splits book=s-the-idea}

The gap between group means for each of the 20 splits:

```mermaid
xychart-beta
  title "Randomisation distribution: 20 splits"
  x-axis "Gap between means, cm" ["-9", "-4.3", "-3.7", "-3", "-2.3", "-1.7", "1.7", "2.3", "3", "3.7", "4.3", "9"]
  y-axis "Number of splits" 0 --> 4
  bar [1, 1, 2, 3, 2, 1, 1, 2, 3, 2, 1, 1]
```

This list is the **randomisation distribution**.

Note:
Most splits mix small and large numbers, so most gaps sit between minus 4.3 and plus 4.3. Only one split puts 10, 11, and 12 together: the one you observed, with a gap of 9. Its mirror image, with the small numbers labelled fertilised, gives minus 9. The p-value is the fraction of these 20 bars at least as far from zero as the observed gap. Let us write that down as a formula.

## The test, step by step

### The formulas you need {#formulas video=formulas book=s-the-formulas-you-need}

With group sizes $n_1$ and $n_2$ and $n = n_1 + n_2$ values, the number of splits is

$$\binom{n}{n_1} = \frac{n!}{n_1!\,(n-n_1)!}$$

With $T$ the gap between means and $T_{\text{obs}}$ the gap you measured:

$$p = \frac{\text{number of splits with } |T| \ge |T_{\text{obs}}|}{\binom{n}{n_1}}$$

Note:
Two formulas carry the whole test. The first counts the splits: for six plants split three and three, 720 over 6 times 6, which is 20. The second is the p-value: the share of splits whose gap is at least as large as yours, ignoring the sign. The absolute values make it a two-sided test, which asks whether the fertiliser makes any difference. Next, the four steps with our numbers.

### The worked example {#worked-example video=worked-example book=s-a-worked-example}

1. Observed gap: $11 - 2 = 9$ cm
2. Number of splits: $\binom{6}{3} = 20$
3. Splits as extreme: the observed one and its mirror, so 2
4. p-value: $2/20 = 0.10$

A gap this large appears 10% of the time from relabelling alone. That is above the usual 5% threshold.

> [!QUESTION] A 9 cm gap, and still not significant?
> Yes. It is the most extreme split there is, and it still fails 5%. That is a limit of six plants, not of the method.

Note:
Walk through the four steps. Step three is the one to stress: any other split mixes a large number in with the small ones, which pulls the gap towards zero, so only two splits reach 9 in either direction. The p-value is 0.10. Many people in the room will feel the gap must be real. The arithmetic says this experiment cannot rule out chance. The next slide shows why no six-plant experiment ever could.

### The floor on the p-value {#floor video=floor book=s-common-mistakes}

The smallest two-sided p-value depends only on the group sizes.

| Plants per group | Splits | Smallest p-value |
|---|---|---|
| 3 | 20 | $2/20 = 0.10$ |
| 4 | 70 | $2/70 \approx 0.029$ |
| 5 | 252 | $2/252 \approx 0.008$ |

> [!TIP]
> Check that your design can reach 0.05 before you collect any data.

Note:
This table is a planning tool. With three plants per group, the best possible two-sided p-value is 0.10, so the experiment was doomed before it began. Four per group gives a floor of about 0.03, and five per group about 0.008. A permutation test can only report multiples of one over the number of splits. Next we try a study with four per group and meet a choice you must make in advance.

## A second study

### Screens before bed: one side or two? {#screens book=d-a-second-permutation-test-screens-before-bed}

Hours of sleep for eight randomly assigned volunteers:

| No screens | 7.9 | 8.4 | 7.2 | 8.8 |
|---|---|---|---|---|
| **Screens** | 6.5 | 7.4 | 6.9 | 7.0 |

- Gap: $8.075 - 6.95 = 1.125$ hours; 2 of 70 splits reach it
- "Do screens **reduce** sleep?": $p = 2/70 \approx 0.029$
- "Do screens make **any** difference?": $p = 4/70 \approx 0.057$

> [!QUESTION] Can I pick the version after seeing the data?
> No. Choosing the smaller p-value after looking makes the 5% rate false. Fix the direction before you collect data.

Note:
Eight volunteers, four per group, so 70 splits. Only the observed split and the one with 7.4 swapped in for 7.2 give a gap of 1.125 hours or more. If the question was whether screens shorten sleep, the p-value is 2 out of 70, under 5%. If it was whether screens make any difference, the mirror splits count too, giving 4 out of 70, a little over 5%. Neither is wrong. Picking after looking is wrong. Next, a version of this test that ignores how big the numbers are.

### Ranks: count the wins {#ranks book=d-ranks-a-third-tool-that-ignores-how-big-the-numbers-are}

Count the 16 pairs in which a no-screens person slept longer:

- 7.9, 8.4, and 8.8 each beat all 4 screens values
- 7.2 beats 3 of them
- Total: 15 wins out of 16, and only 2 of the 70 splits give 15 or more
- One-sided p-value: $2/70 \approx 0.029$

Type 18.8 for 8.8 by mistake: the mean gap jumps to 3.625 hours, but the count stays 15.

Note:
This count is called the Mann-Whitney statistic, and it uses only the order of the numbers. It gives the same one-sided answer as before, 2 out of 70. The payoff is the last line. A typing error that turns 8.8 into 18.8 triples the gap between means, yet the count of wins does not move at all. One wrong value can change the count by at most four. That is the case for ranks when your data might contain an error or an extreme value. Next we turn to a different problem: a spread for a statistic with no formula.

# Sampling from your own sample

A standard error for any statistic, without a formula.

Note:
This section introduces the bootstrap. The permutation test answered "could this be chance?". The bootstrap answers "how much would my estimate move if I repeated the study?".

## The bootstrap

### A median has no simple formula {#median-spread video=own-sample book=s-the-idea}

- Five researchers measure the same plant's height
- The mean of five values has a spread formula: $\sigma/\sqrt n$
- The median of five values has no equally simple formula
- The **bootstrap** treats your five numbers as a stand-in for every measurement you could have made

> [!QUESTION] Why not use the mean and its formula?
> Sometimes the median is the number you report, because one wild value cannot drag it. You still need its spread.

Note:
Here is the gap the bootstrap fills. The standard error of a mean comes from algebra about sums. The median is not a sum, so that algebra gives you nothing. The bootstrap's idea is bold: if your sample is all you know about the population, let the sample play the population. The next slide shows the procedure.

### Resampling with replacement {#resample video=own-sample book=s-the-idea}

The procedure, repeated thousands of times:

```mermaid
flowchart LR
  D["Your 5 values"] --> R["Draw 5, putting each back"]
  R --> M["Median of the resample"]
  M --> S["Store it"]
  S --> R
  S --> E["Spread of stored medians = bootstrap SE"]
```

> [!QUESTION] Can one value appear three times?
> Yes. Each draw is put back, so repeats and omissions are expected. That variety creates the spread.

Note:
Each resample has five slots, and each slot gets a value picked at random from the original five, put back before the next pick. So one measurement can turn up three times while another is missing. If you drew without replacement, you would get the same five numbers back in a different order, and the median would never change. Replacement is the whole point. Let us watch it happen.

### Watch the resamples pile up {#demo-resampler video=many-resamples book=s-the-idea}

```demo
{ "id": "bootstrap-resampler", "caption": "Resample a small dataset with replacement and watch the bootstrap distribution of the median build up." }
```

Note:
Draw a few resamples first, one at a time, so the room sees repeats and missing values. Then run a couple of thousand. After a few resamples the picture is rough; after a couple of thousand, the stored medians settle into a stable pattern. The width of that pattern is the bootstrap's estimate of how much the median of five fresh measurements would vary. Next, the formula for that width.

### The bootstrap standard error {#boot-se video=many-resamples book=s-the-formulas-you-need}

With $\hat\theta_1^*,\dots,\hat\theta_B^*$ the statistic on $B$ resamples and $\bar\theta^*$ their average:

$$\operatorname{SE}_{\text{boot}} = \sqrt{\frac{1}{B-1}\sum_{b=1}^{B}\left(\hat\theta_b^* - \bar\theta^*\right)^2}$$

- It is the ordinary standard deviation of the resampled values
- Use thousands of resamples; they cost only computer time

Note:
The formula is the familiar standard deviation, applied to the resampled medians instead of the data. Theta hat star b is the median of resample number b. Stress that more resamples cost computer time and nothing else, so there is no excuse for ten. With very small data you can even list every resample and skip the randomness, which is the next slide.

## A bootstrap by hand

### Three bus waits, every resample {#bus-waits book=d-a-bootstrap-you-can-work-out-exactly}

Waits of 4, 7, and 15 minutes give $3^3 = 27$ equally likely ordered resamples. Their medians:

```mermaid
xychart-beta
  title "Exact bootstrap distribution of the median"
  x-axis "Resample median, minutes" [4, 7, 15]
  y-axis "Probability" 0 --> 0.6
  bar [0.259, 0.481, 0.259]
```

Note:
With three values we can list all 27 resamples, so this is the exact bootstrap answer with no randomness. The median is 4 when at least two draws are 4: three ways to place exactly two 4s times two choices for the other draw, plus the all-4 resample, so 7 out of 27. The same count gives 15. The remaining 13 out of 27 give 7. Next, the standard error from these three bars.

### From the bars to a standard error {#bus-se book=d-a-bootstrap-you-can-work-out-exactly}

$$\text{mean} = \frac{7 \times 4 + 13 \times 7 + 7 \times 15}{27} = \frac{224}{27} \approx 8.30$$

$$\text{variance} = \frac{2324}{27} - 8.30^2 \approx 17.25, \qquad \operatorname{SE} \approx 4.15 \text{ minutes}$$

> [!WARNING]
> Count ordered draws. The 10 different-looking sets are not equally likely: {4, 7, 15} arises 6 ways, {4, 4, 4} only once.

Note:
The average of the squared medians is 2324 over 27, about 86.07. Subtract the square of the mean and take the root: about 4.15 minutes. With only three waits, the median could well have been 4 or 15, and the standard error says so. The warning matters: listing the ten distinct-looking sets and treating them as equally likely gives the wrong answer. Before the summary, the mistakes that trip people up.

### Common mistakes {#mistakes video=mistakes book=s-common-mistakes}

- Treating a striking gap as proof: read the p-value
- Ignoring the floor that group size sets on the p-value
- Treating a resample as a fresh experiment: it cannot fix a biased sample
- Resampling without replacement: you get the same values back
- Using too few resamples: use thousands

> [!QUESTION] Does a small p-value prove the screens caused it?
> Only with random assignment. Self-chosen groups may differ in other ways.

Note:
Five mistakes, and the first two come from the permutation test, the last three from the bootstrap. Spend a moment on the third: the bootstrap reuses your data, so if your measurements all came from a quiet time of day, no resampling reveals the rush hour. The question on the slide matters at work. The shuffle is justified because the assignment was random. Random assignment is what turns a difference into evidence of cause.

# Summary

Note:
We close with the ideas to keep, the formulas, a guide for choosing a tool, and what the next chapter picks up.

### Key ideas {#key-ideas video=where-next book=s-stepping-up}

- If labels carry no effect, every split is equally likely
- Shuffling the labels shows what gaps chance alone produces
- The p-value is the share of splits at least as extreme as yours
- Ranks keep only order, so one wrong value barely moves them
- Resampling with replacement gives a spread for any statistic

> [!KEY]
> Use the data you have as a stand-in for the population it came from.

Note:
Five ideas. The permutation test builds a test from your data and the random assignment, with no table. Ranks make it robust to errors and extreme values. The bootstrap builds a standard error for statistics, such as the median, that have no formula. All three swap a distributional assumption for computation.

### Formulas to remember {#formulas-summary book=s-the-formulas-you-need}

$$\binom{n}{n_1} = \frac{n!}{n_1!\,(n-n_1)!}, \qquad p = \frac{\#\{\text{splits with } |T| \ge |T_{\text{obs}}|\}}{\binom{n}{n_1}}$$

$$\operatorname{SE}_{\text{boot}} = \sqrt{\frac{1}{B-1}\sum_{b=1}^{B}\left(\hat\theta_b^* - \bar\theta^*\right)^2}$$

| Design | Splits | Smallest two-sided p |
|---|---|---|
| 3 and 3 | 20 | 0.10 |
| 4 and 4 | 70 | 0.029 |

Note:
Three formulas: count the splits, compute the p-value as a share of them, and compute the bootstrap standard error as the standard deviation of the resampled statistics. Keep the small table in mind when you plan an experiment, because it tells you whether your design can ever reach 5%.

### Which tool when? {#which-tool}

```mermaid
flowchart TD
  Q["What do you need?"] --> A["Is the gap between groups real?"]
  Q --> B["How much would my estimate vary?"]
  A --> C["Values may hold errors or extremes?"]
  C -->|No| P["Permutation test on the means"]
  C -->|Yes| R["Rank test: count the wins"]
  B --> BS["Bootstrap: resample with replacement"]
```

Note:
A decision guide. If the question is whether two groups really differ, shuffle the labels, and switch to ranks when a single bad value could swamp the means. If the question is how precise an estimate is, bootstrap it. In every case, decide the direction of the test and the number of resamples before you look at the results.

### What comes next {#whats-next video=where-next book=s-stepping-up}

- The undergraduate session: why the shuffle's guarantee is exact, the Wilcoxon rank tests, and a case where the bootstrap fails
- Refusing to name a distribution still leaves you choosing a model
- Next chapter: **model selection and regularisation**, and why choosing a model on the same data that fitted it fools you

Note:
The undergraduate session states precisely why the permutation test is trustworthy, adds the Wilcoxon rank tests, and shows a statistic where the bootstrap gives the wrong answer however many resamples you draw. The next chapter picks up a deeper problem. Even without a named distribution, you still choose a model, and choosing it on the same data that fitted it is how you fool yourself.
