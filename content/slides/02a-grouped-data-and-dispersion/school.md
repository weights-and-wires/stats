---
title: Grouped data and dispersion
subtitle: Centre, spread, and comparison when all you have is a frequency table
notes: |
  Most data you are handed has already been counted into classes. Today we rebuild every summary from the last chapter so that it works on a frequency table, and add the tools for comparing and combining groups.
---

# Introduction

The raw values are gone. The counts remain.

Note:
This section sets up the problem with one table we will use all session, reminds you what the last chapter gave you, and lays out the route.

### A table, not a list {#hook book=s-the-idea}

Section A, 50 students, minutes spent on homework yesterday:

| Minutes | 0–20 | 20–40 | 40–60 | 60–80 | 80–100 |
|---|---|---|---|---|---|
| Students | 5 | 9 | 15 | 13 | 8 |

- Where is the centre?
- How spread out is it?
- Is section B steadier?

Note:
This is how survey results, census tables, and exam reports usually arrive. You know that 15 students spent between 40 and 60 minutes, but not whether they all spent 41 or all spent 59. The questions have not changed since the last chapter: centre, spread, and comparison. What has changed is that every method we know starts by adding or sorting the raw values, and we do not have them.

### What you already know {#already-know}

- Mean, median, and mode of a raw list
- Range, variance, and standard deviation, dividing by $n$
- Quartiles and the interquartile range
- Today: the same summaries **from a frequency table**, plus tools to compare and combine groups

Note:
Everything from the last chapter still holds as a definition. We keep the same meaning for each summary and change only how we compute it. We also keep dividing by the number of values for the variance, as the last chapter did. The new material is the interpolation formulas, three extra measures of spread, the coefficient of variation, and the combined mean and standard deviation.

### The road ahead {#roadmap}

The session moves from centre to spread to comparison.

```mermaid
flowchart LR
  A["Centre from a table"] --> B["Spread from a table"]
  B --> C["Compare and combine"]
  C --> D["Summary"]
```

Note:
First we place the values inside each class, which gives us the mean, median, quartiles, percentiles, and mode. Then we measure spread four ways, using a shortcut that rests on how shifting and rescaling behave. Finally we compare section A with section B and merge them into one class.

# Centre from a table

Note:
This section makes one assumption about what happens inside each class and builds every measure of centre and position on it.

## The assumption

### Put the values somewhere {#midpoint book=s-the-idea}

- **For sums:** every value sits at the class **midpoint**
- 15 students in 40–60 count as fifteen 50s
- **For positions:** values spread evenly across the class
- Results estimate what the raw list would give

> [!QUESTION] Isn't the midpoint a guess?
> Yes. It is close when values fill each class fairly evenly, because errors above and below the midpoint cancel.

Note:
Grouping threw away where each value sits inside its class, so we must put the values somewhere. Two choices cover every formula today. The midpoint handles anything built from sums: the mean, the standard deviation, and the mean deviation. The even spread handles anything built from positions: the median, quartiles, percentiles, and the mode. Be honest with students that both are assumptions. The answers are estimates of the raw-data summaries, not the same numbers.

## The mean

### Three methods, one answer {#mean-three-ways book=s-the-idea}

- **Direct:** $\sum fx / N$
- **Assumed mean:** work with $d = x - A$
- **Step deviation:** work with $u = (x - A)/h$

$$\bar x = A + h \times \frac{\sum fu}{N}$$

> [!KEY]
> The shortcuts change the arithmetic, not the answer.

Note:
The direct method multiplies each midpoint by its frequency and divides by the total. With large midpoints the products get large. The assumed-mean method picks a central midpoint A and works with deviations from it. Step deviation also divides by the class width h, which turns the deviations into small whole numbers like minus two to two. All three give the same mean. The next slide shows why, through two rules that matter on their own.

### Shifting and rescaling {#origin-scale book=s-the-idea}

The two rules behind every shortcut:

| Change | Centres | Spreads | Variance |
|---|---|---|---|
| Subtract $A$ (origin) | move by $A$ | unchanged | unchanged |
| Divide by $h$ (scale) | divided by $h$ | divided by $h$ | divided by $h^2$ |

> [!QUESTION] What if the multiplier is negative?
> Centres follow the sign. Spreads use its size: $y = 5 - 3x$ gives $s_y = 3 s_x$.

Note:
Subtracting A from every value is a change of origin. The mean, median, mode, and quartiles all move by A, and every spread stays put, because distances between values do not change. Dividing by h is a change of scale, and it divides centres and spreads alike, and the variance by h squared. So compute with u, then multiply by h and add A back for centres, and multiply by h alone for spreads. The negative multiplier question comes up every year in JEE problems.

### Section A's mean {#mean-worked book=s-a-worked-example}

With $A = 50$ and $h = 20$:

| $x$ | 10 | 30 | 50 | 70 | 90 | Total |
|---|---|---|---|---|---|---|
| $f$ | 5 | 9 | 15 | 13 | 8 | 50 |
| $u$ | $-2$ | $-1$ | 0 | 1 | 2 | |
| $fu$ | $-10$ | $-9$ | 0 | 13 | 16 | 10 |

$$\bar x = 50 + 20 \times \frac{10}{50} = 54 \text{ minutes}$$

Note:
Work this at the board column by column. The midpoints are 10, 30, 50, 70, and 90. With A equal to 50 and h equal to 20, u runs from minus two to two. The products fu sum to 10. Ten over fifty is 0.2, times 20 is 4, plus 50 gives 54 minutes. Ask the room what you get if you forget the h: 50.2, which is the most common slip on this table.

## Positions

### The median by interpolation {#median book=s-the-idea}

```mermaid
flowchart LR
  A["Cumulative frequency: 5, 14, 29, 42, 50"] --> B["N/2 = 25 lies in 40–60"]
  B --> C["Need 25 − 14 = 11 of its 15"]
  C --> D["Go 11/15 of the way across"]
```

$$\text{median} = 40 + \frac{25 - 14}{15} \times 20 \approx 54.67$$

Note:
Add the frequencies down the table to get the cumulative frequency. The median has 25 values below it. Fourteen students lie below 40 and 29 below 60, so the 25th is in the 40 to 60 class. We need 11 of that class's 15 students, and with the 15 spread evenly across 20 minutes that takes us eleven fifteenths of the way across. The answer is about 54.67 minutes.

### One formula, every position {#positions book=s-the-formulas-you-need}

$$\text{value} = l + \frac{t - cf}{f} \times h$$

| Position | $t$ |
|---|---|
| Median | $N/2$ |
| $Q_1$, $Q_3$ | $N/4$, $3N/4$ |
| Decile $D_k$ | $kN/10$ |
| Percentile $P_k$ | $kN/100$ |

> [!WARNING]
> $cf$ is the cumulative frequency of the class **before** the one holding the $t$th value.

Note:
The median formula is one case of a general recipe. Change t and you get quartiles, deciles, and percentiles. Here l is the lower limit of the class holding the t-th value, f is that class's frequency, and h is its width. The warning is the error you will see most in scripts: using 29, the cumulative frequency up to the end of the median class, instead of 14. It puts the median below 40, outside its own class, which is a quick check that something is wrong.

### Quartiles, percentiles, and percentile rank {#quartiles-percentiles book=s-a-worked-example}

- $Q_1 = 20 + (12.5 - 5)/9 \times 20 \approx 36.67$
- $Q_3 = 60 + (37.5 - 29)/13 \times 20 \approx 73.08$
- $P_{90} = 80 + (45 - 42)/8 \times 20 = 87.5$
- Below 60 minutes: 29 of 50, so the **percentile rank** of 60 is 58

> [!QUESTION] Is a percentile the same as a percentile rank?
> They are inverses. A percentile turns a percentage into a value; a percentile rank turns a value into a percentage.

Note:
The first quartile has 12.5 values below it, which lands in 20 to 40. The third quartile has 37.5 below it, in 60 to 80. The 90th percentile needs 45 below it, in the top class. Then reverse the question: 29 students spent under 60 minutes, so 60 minutes has a percentile rank of 58. Fifty-eight percent of the class worked less than that. In other words, 60 minutes is the 58th percentile.

### The mode {#mode book=s-the-idea}

```mermaid
xychart-beta
  title "Section A: students per class"
  x-axis "Minutes" ["0–20", "20–40", "40–60", "60–80", "80–100"]
  y-axis "Students" 0 --> 16
  bar [5, 9, 15, 13, 8]
```

$$\text{mode} = 40 + \frac{15 - 9}{30 - 9 - 13} \times 20 = 55$$

Note:
The tallest bar is the modal class, 40 to 60. The formula places the mode inside it, pulled toward the heavier neighbour. Here the class after it, with 13, outweighs the class before it, with 9, so the mode sits above the midpoint of 50, at 55. When the modal class is the first class, take the missing neighbour's frequency as zero. Mean 54, median 54.67, and mode 55 nearly agree, so this distribution is close to symmetric.

# Spread from a table

Note:
This section measures how far the values wander from the centre, four ways, and then uses spread to compare and combine groups.

## Four measures

### Range and quartile deviation {#range-qd book=s-the-idea}

- **Range:** top class's upper limit minus bottom class's lower limit: $100 - 0 = 100$
- **Quartile deviation:** half the interquartile range

$$\text{QD} = \frac{Q_3 - Q_1}{2} \approx 18.21, \qquad \frac{Q_3 - Q_1}{Q_3 + Q_1} \approx 0.33$$

> [!TIP]
> The coefficient has no units, so it compares spreads on different scales.

Note:
The range from a table is crude: it uses only the class limits at the two ends, so it cannot tell whether anyone actually spent close to 100 minutes. The quartile deviation is half the distance between the quartiles, a typical distance from the median to a quartile. For section A it is about 18.21 minutes. Its coefficient divides the difference of the quartiles by their sum, giving about 0.33, a pure number.

### Mean deviation {#mean-deviation book=s-the-idea}

$$\text{MD}(a) = \frac{\sum f\,|x - a|}{N}, \quad a = \bar x \text{ or the median}$$

- Distances from 54: 44, 24, 4, 16, 36
- Weighted: $220 + 216 + 60 + 208 + 288 = 992$
- $\text{MD}(\bar x) = 992/50 = 19.84$ minutes

> [!QUESTION] Why not average the signed deviations?
> About the mean they always sum to zero. The absolute value stops them cancelling.

Note:
The mean deviation averages how far each value sits from a chosen centre, the mean or the median, without squaring. That makes one far value count in proportion to its distance, unlike the variance. Weight each distance by the class frequency; averaging the five distances unweighted treats a class of 5 like a class of 15. For section A the mean deviation about the mean is 19.84 minutes.

### The standard deviation by shortcut {#sd-shortcut book=s-the-formulas-you-need}

$$s = h\sqrt{\frac{\sum fu^2}{N} - \left(\frac{\sum fu}{N}\right)^2}$$

$$s = 20\sqrt{\frac{74}{50} - \left(\frac{10}{50}\right)^2} = 20\sqrt{1.44} = 24 \text{ minutes}$$

- The $fu^2$ column: 20, 9, 0, 13, 32, total 74

Note:
This is the standard deviation from the last chapter, dividing by N, computed on the small u values and then scaled back by h. No A appears, because a change of origin does not affect spread. The fu squared column is u times fu: 20, 9, 0, 13, and 32. The bracket comes to 1.44, whose square root is exactly 1.2, and times 20 gives 24 minutes. Forgetting to square the sum of fu over N is the other common slip.

## Compare and combine

### The coefficient of variation {#cv book=s-the-idea}

$$\text{CV} = \frac{s}{\bar x} \times 100$$

| Section | $n$ | Mean | SD | CV |
|---|---|---|---|---|
| A | 50 | 54 | 24 | 44.4% |
| B | 30 | 62 | 16 | 25.8% |

> [!QUESTION] Why not compare the standard deviations directly?
> A spread of 24 is large around 54 and small around 240. The CV measures spread relative to the mean.

Note:
The coefficient of variation expresses spread as a percentage of the mean, so it compares groups with different averages or even different units. Smaller CV means more consistent. Section B has the smaller CV, 25.8 percent against 44.4, so B is more consistent. Use it only when every value is positive, such as times, weights, and wages. With a mean near zero the ratio blows up and means nothing.

### Two sections, one class {#combined book=s-a-worked-example}

$$\bar x = \frac{50 \times 54 + 30 \times 62}{80} = 57, \quad d_1 = -3, \ d_2 = 5$$

$$s^2 = \frac{50(576 + 9) + 30(256 + 25)}{80} = 471, \quad s \approx 21.70$$

> [!QUESTION] Why not average the two standard deviations?
> That ignores the gap between the section means. It adds spread of its own.

Note:
The combined mean weights each section's mean by its size, giving 57. The combined variance has two parts for each section: its own variance, and the squared distance from its mean to the combined mean. Section A sits 3 below 57 and section B sits 5 above. The result is 471, so the standard deviation is about 21.70 minutes. Averaging 24 and 16 gives 20, which understates the spread because it ignores the gap between the sections.

### Common mistakes {#mistakes book=s-common-mistakes}

- Using class limits instead of midpoints
- Taking $cf$ of the median class itself
- Forgetting to multiply by $h$
- Comparing consistency by standard deviation alone
- Averaging two standard deviations to combine groups

Note:
Each mistake on this list appeared earlier in the session, so use it as a recap. Ask the class to attach a number to each: the mean dragged down by half a class width, a median below 40, a mean of 50.2, a comparison that ignores the different means, and 20 instead of 21.7. Students who can produce those wrong numbers on purpose understand why they are wrong.

# Summary

Note:
We close with the key ideas, the formulas on one slide, a guide to which measure to report, and where the next chapter goes.

### Key ideas {#key-ideas}

- Grouped summaries rest on one assumption: midpoints for sums, even spread for positions
- One interpolation formula gives the median, quartiles, deciles, and percentiles
- A change of origin moves centres and leaves spreads alone
- The CV compares consistency across different means
- Combined spread includes the gap between group means

Note:
These five sentences are the chapter. The first explains why every answer is an estimate. The second saves memorising four formulas. The third is why the shortcut method works, and it settles a whole family of JEE questions. The last two are the comparisons a teacher, a selector, or a manager actually asks for.

### Formulas to remember {#formulas-recap book=s-the-formulas-you-need}

| Quantity | Formula |
|---|---|
| Mean | $A + h\sum fu/N$ |
| Position | $l + (t - cf)h/f$ |
| Mode | $l + (f_1 - f_0)h/(2f_1 - f_0 - f_2)$ |
| SD | $h\sqrt{\sum fu^2/N - (\sum fu/N)^2}$ |
| CV | $100\,s/\bar x$ |
| Combined variance | $[n_1(s_1^2 + d_1^2) + n_2(s_2^2 + d_2^2)]/(n_1 + n_2)$ |

Note:
Six formulas cover the chapter. The position formula covers the median, quartiles, deciles, and percentiles with different values of t. The quartile deviation and mean deviation are short enough to rebuild from their definitions. Remind students that the variance here divides by N, matching the last chapter.

### Which measure of spread, when {#which-spread}

A guide for choosing what to report.

```mermaid
flowchart TD
  Q["What do you need?"] --> R["A quick rough size"]
  Q --> M["A spread that ignores the tails"]
  Q --> S["Spread for further calculation"]
  Q --> C["A comparison across different means"]
  R --> R1["Range"]
  M --> M1["Quartile deviation"]
  S --> S1["Standard deviation"]
  C --> C1["Coefficient of variation"]
```

Note:
The range is fast but depends on two extremes. The quartile deviation ignores the outer quarters, so it suits skewed tables or open-ended classes. The standard deviation is the one that combines across groups and feeds later chapters. The coefficient of variation is for comparisons. The mean deviation reacts less to one far value than the standard deviation, because it does not square distances.

### What's next {#whats-next book=s-stepping-up}

- Undergraduate courses treat each summary as an estimate and divide the sample variance by $n - 1$
- Grouping adds a small, predictable error to the variance
- The next chapter, **Correlation**: every summary so far describes one variable at a time

Note:
The undergraduate tier of the previous chapter picks up the estimation view, and that is where the n minus 1 comes from. The next chapter asks a different question altogether. Knowing the mean and spread of homework time and the mean and spread of marks tells you nothing about whether the students who work longer score higher. That needs a summary of two variables together.
