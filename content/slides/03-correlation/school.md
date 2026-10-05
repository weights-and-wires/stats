---
title: Correlation
subtitle: How do you measure whether two things move together?
notes: |
  Today's question is one you meet at work every week: do two things move together? By the end you'll read a scatter plot at a glance, compute Pearson's r by hand, know when to switch to ranks, and know the ways a single number for "related" can lie to you.
---

# Introduction

Two variables, one question: do they move together?

Note:
We start with a picture rather than a formula. The introduction sets up the question, links it to what you learnt last chapter, and lays out the route for the session.

### A picture before a number {#hook}

- A geography teacher has many years of records: rainfall and crop yield
- Wetter seasons tend to bring bigger harvests, with some years bucking the trend
- At work: advertising spend and sales, training hours and error rates
- A table of numbers hides the pattern; a graph shows it

> [!KEY]
> This chapter gives you the number that goes with that picture.

Note:
Open with the rainfall story from the book, then ask the room for their own pairs. Someone will offer advertising and sales, or hours of overtime and mistakes. Stress that in every case the first instinct is to look at the numbers side by side, and that the pattern only jumps out once you plot it. That picture, and a number to describe it, is what we build today.

### Why one variable at a time is not enough {#what-you-know}

- Last chapter: a mean and a standard deviation summarise one variable
- Summarise study hours, summarise test scores: two separate stories
- Neither summary can see the other variable
- The real question involves both: do students who study longer score higher?

> [!QUESTION] Can't I compare the two averages?
> No. Two averages tell you where each variable sits, not whether a high value of one goes with a high value of the other.

Note:
Link back to chapter two. The audience can already compress a column of numbers into a centre and a spread. Make the point that those summaries are blind to pairing: you could shuffle the scores against the hours and both means and both standard deviations stay the same, yet any relationship is destroyed. That shuffle argument usually lands well with sceptical listeners.

### The road ahead {#roadmap}

```mermaid
flowchart LR
  A["Scatter plot"] --> B["Pearson's r"]
  B --> C["Worked example"]
  C --> D["Spearman's ranks"]
  D --> E["Pitfalls"]
  E --> F["Summary"]
```

Note:
Here is the route. We read the picture first, then turn it into Pearson's r, compute r for eight students by hand, meet a rank-based alternative for awkward data, and finish with the mistakes that trip up even experienced analysts. Each step answers a question the previous step raises.

# Reading a scatter plot

The picture comes first.

Note:
Before any arithmetic, we learn to read the shape of a cloud of points. Most of the judgement you need comes from this picture.

### One dot per pair, three shapes {#one-dot video=three-shapes book=s-the-idea}

One variable on each axis; every student, city, or year becomes one dot.

```mermaid
flowchart LR
  Q["Which way does the cloud tilt?"] --> P["Bottom left to top right: positive"]
  Q --> N["Top left to bottom right: negative"]
  Q --> Z["No visible tilt: no linear correlation"]
```

> [!QUESTION] Which variable goes on which axis?
> For correlation it doesn't matter: swapping them gives the same r.

Note:
Place one dot first: a year with high rainfall and a high yield sits up and to the right. Then let the cloud fill in. Three readings cover almost everything: rising means a positive correlation, falling means a negative one, and a shapeless cloud means no linear correlation. Stress the word linear, because no linear correlation is not the same as no relationship. The axis question matters only next chapter, when you predict one variable from the other.

### Try it: tilt and tightness {#demo-scatter book=s-the-idea}

```demo
{ "id": "correlation-scatter", "caption": "Move the correlation slider and watch how tightly the cloud of points hugs a line, then find a value of r that still hides a curve or an outlier." }
```

Note:
Let the audience drive the slider. Ask them to watch two things separately: the direction of the tilt, and how tightly the points hug a line. The direction gives the sign of r, the tightness gives its size. Finish by finding a setting where r looks modest but the picture shows a curve or an outlier; that sets up the pitfalls section later.

# Pearson's coefficient r

From a picture to one number.

Note:
We turn the picture into one number, see why the formula has the shape it does, and then work it out by hand for eight students.

## The coefficient

### One number for the tilt {#one-number video=one-number book=s-the-idea}

- Karl Pearson's coefficient $r$ always lies between $-1$ and $1$
- $r = 1$: every point on a rising straight line
- $r = -1$: every point on a falling straight line
- $r = 0$: no straight-line trend at all
- Rough guide: $|r|$ above 0.7 strong, below 0.3 weak

> [!QUESTION] Is r = 0.5 good or bad?
> It depends on the subject. What is weak for precise lab measurements can be strong for noisy survey data.

Note:
Give the two ends first, then zero. Real data never sits exactly on a line, so real values of r fall strictly between minus one and one. Present the strength guide as a rule of thumb, not a law, and answer the inevitable "is my 0.5 good?" question: what counts as strong depends on how noisy the subject is. Next, we see where the number comes from.

### Why the formula multiplies deviations {#four-boxes video=why-multiply book=d-why-the-formula-multiplies-deviations}

```mermaid
quadrantChart
  title Lines through the two means cut the plot into four boxes
  x-axis Below mean x --> Above mean x
  y-axis Below mean y --> Above mean y
  quadrant-1 Product positive
  quadrant-2 Product negative
  quadrant-3 Product positive
  quadrant-4 Product negative
```

Each point casts a vote $d_x d_y$; far points cast bigger votes.

Note:
Draw a vertical line through the mean of x and a horizontal line through the mean of y. A point above average on both, or below average on both, has deviations with the same sign, so its product is positive. A point above on one and below on the other gives a negative product. Adding up the products is a vote: same-side points vote for a rising pattern, the others for a falling one. When the votes cancel, there is no tilt.

### The formula {#formula book=s-the-formulas-you-need}

With deviations $d_x = x - \bar x$ and $d_y = y - \bar y$:

$$r = \frac{\sum d_x d_y}{\sqrt{\sum d_x^2 \sum d_y^2}}$$

- Numerator: the vote, which sets the sign
- Denominator: the spread of each variable on its own

> [!QUESTION] Why divide at all?
> The raw sum depends on units and on how many points you have. Measure in centimetres instead of metres and it grows 100 times. Dividing leaves a pure number.

Note:
Every piece is something you compute from a table. The numerator pairs up each observation's two deviations and multiplies them. The denominator measures how spread out each variable is, and it removes the units and the dependence on sample size. That is why r stays between minus one and one. Let's put the formula to work on real numbers.

## A worked example

### Eight students, hours and scores {#worked-data video=worked-table book=s-a-worked-example}

Each cell gives study hours $x$ and test score out of 50, $y$:

| Student | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| $x, y$ | 4, 20 | 6, 28 | 8, 32 | 5, 22 |
| **Student** | **5** | **6** | **7** | **8** |
| $x, y$ | 7, 30 | 9, 35 | 3, 15 | 6, 26 |

**Step 1.** Means: $\bar x = 48/8 = 6$ hours and $\bar y = 208/8 = 26$ marks.

Note:
This is the book's worked example, so the numbers on this slide match the reading. Compute the two means with the room: forty-eight over eight is six hours, and two hundred and eight over eight is twenty-six marks. Before we compute anything else, let's look at the picture and guess the answer.

### Guess r from the picture {#worked-picture book=s-a-worked-example}

```mermaid
quadrantChart
  title Study hours against score, centred on the means
  x-axis Fewer hours --> More hours
  y-axis Lower score --> Higher score
  S1: [0.214, 0.25]
  S2: [0.5, 0.583]
  S3: [0.786, 0.75]
  S4: [0.357, 0.333]
  S5: [0.643, 0.667]
  S6: [0.929, 0.875]
  S7: [0.071, 0.042]
  S8: [0.5, 0.5]
```

Note:
The axes cross at the two means, six hours and twenty-six marks, so the four boxes are the ones from the voting slide. Every student sits in the top-right or bottom-left box, or on a line. Ask the audience to guess r before we compute it. Most will say very high, close to one, and they are right.

### Deviations and the three sums {#worked-sums book=s-a-worked-example}

**Step 2.** Each student's vote $d_x d_y$, largest first:

- Student 7: $(-3)(-11) = 33$
- Student 6: $(3)(9) = 27$
- Students 1 and 3: $(-2)(-6) = 12$ and $(2)(6) = 12$
- Students 4 and 5: $(-1)(-4) = 4$ and $(1)(4) = 4$
- Students 2 and 8: $d_x = 0$, so each votes 0

**Step 3.** The sums: $\sum d_x d_y = 92$, $\sum d_x^2 = 28$, $\sum d_y^2 = 310$.

Note:
Work out each student's two deviations from the means, then multiply them. Teach the habit of checking that the deviations of each variable sum to zero; it catches most arithmetic slips. Every vote is zero or positive, which matches the picture, and the two students furthest from the means cast the biggest votes. The three sums the formula needs are ninety-two, twenty-eight, and three hundred and ten.

### Hours and scores: r is about 0.99 {#worked-result video=worked-result book=s-a-worked-example}

**Step 4.** Substitute the three sums:

$$r = \frac{92}{\sqrt{28 \times 310}} = \frac{92}{\sqrt{8680}} = \frac{92}{93.17} \approx 0.99$$

- Hours and score sit almost exactly on a rising straight line
- This holds for these eight students only

> [!QUESTION] So studying more causes higher scores?
> The data can't say. Keener students might study more and also revise better. r measures moving together, not cause.

Note:
Ninety-two over the square root of eight thousand six hundred and eighty, which is ninety-two over ninety-three point one seven, gives r of about zero point nine nine. Stress the interpretation carefully: a near-perfect rising line for this group. Then raise the causation question yourself, because someone will. A correlation from observed data cannot separate cause from a shared driver. That leads to the pitfalls.

# Ranks and pitfalls

Where Pearson's r goes wrong, and what to do about it.

Note:
Pearson's r has blind spots. This section covers a rank-based alternative and the mistakes that matter most in practice.

## When ranks are more honest

### Spearman's rank correlation {#spearman video=ranks book=s-the-idea}

- Pearson's $r$ uses actual values, so one extreme value can dominate
- Spearman: replace each value by its rank, 1 for the smallest
- Compute the same kind of coefficient on the ranks

$$r_s = 1 - \frac{6\sum d^2}{n(n^2-1)}$$

Here $d$ is the difference between one individual's two ranks.

**Example.** Two judges rank eight dancers; $\sum d^2 = 14$, so $r_s = 1 - 84/504 \approx 0.83$.

Note:
Ranking caps the influence of any single point: the most extreme value becomes only the top rank, worth the same as any other rank in the arithmetic. The cost is that you lose the exact sizes of the values. Use ranks when the data are already positions or ratings, or when a few extreme values would drive the answer. In the book's example, two judges ranking eight dancers disagree by a total squared rank difference of fourteen, giving about zero point eight three: close agreement.

## Common mistakes

### Moving together is not causing {#not-cause video=not-cause book=s-common-mistakes}

```mermaid
flowchart TD
  W["Warm weather"] --> I["Ice-cream sales rise"]
  W --> D["Drowning deaths rise"]
  I -.-|"strong r, no cause"| D
```

A third variable can drive both.

Note:
Ice-cream sales and drowning deaths rise and fall together across the months of the year, so their correlation is strongly positive. Nobody eating an ice cream is at greater risk of drowning; warm weather drives both. At work, the same trap appears when two metrics both track the season or the size of a customer. A high r says two variables move together, not that one drives the other.

### r = 0 can hide a strong curve {#hidden-curve video=hidden-curve book=s-common-mistakes}

```mermaid
xychart-beta
  title "y = x(10 − x) has r = 0"
  x-axis "x" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
  y-axis "y" 0 --> 26
  line [0, 9, 16, 21, 24, 25, 24, 21, 16, 9, 0]
```

Knowing $x$ tells you $y$ exactly, yet $r = 0$.

Note:
Here y rises and then falls as x increases. Knowing x pins down y exactly, yet r is exactly zero. The left half votes for a rising line, the right half votes for a falling one, and the votes cancel. Pearson's r catches only straight-line patterns. Think of performance against workload: too little and too much both hurt, and r can miss it entirely.

### One outlier can flip the sign {#outlier book=d-try-it-yourself}

- Five pairs: $(1,2), (2,4), (3,5), (4,4), (5,5)$ give $r \approx 0.77$
- Change the last pair to $(5, 0)$: $r \approx -0.32$
- One point out of five turned strong positive into weak negative

> [!QUESTION] What should I put in a report, then?
> The scatter plot and $r$ together, and Spearman's $r_s$ on ranks or ratings.

Note:
This example is from the book's practice set. With five points, moving one of them flips the sign of r. Pearson's r uses the actual values, so a single extreme observation can swing the sums. In a real dataset, that might be a data-entry error or one unusual customer. The cure is cheap: report the plot with the number, and compare with Spearman's coefficient if you suspect an outlier. The statistician Anscombe built four datasets with the same r and very different shapes, a good story if time allows.

# Summary

Note:
Let's pull the session together: the key ideas, the formulas, a decision guide, and what comes next.

### Key ideas {#key-ideas}

- Plot first: the scatter plot shows direction and shape
- Pearson's $r$ runs from $-1$ to $1$ and measures how tightly points hug a straight line
- Spearman's $r_s$ works on ranks, so one extreme value does far less damage
- A strong $r$ is not proof of cause
- $r = 0$ does not mean unrelated: a curve can hide behind it

Note:
Five ideas to keep. If the audience remembers only one, make it the first: plot the data before you compute anything. The last two are the ones that matter most in meetings, where a correlation is often presented as if it proved a cause, or a zero as if it proved independence.

### Formulas to remember {#formulas book=s-the-formulas-you-need}

$$r = \frac{\sum d_x d_y}{\sqrt{\sum d_x^2 \sum d_y^2}}, \qquad d_x = x - \bar x,\ d_y = y - \bar y$$

$$r_s = 1 - \frac{6\sum d^2}{n(n^2-1)}, \qquad d = \text{difference in ranks}$$

- Both lie between $-1$ and $1$, with the same reading at each end
- Check that each deviation column sums to 0

Note:
Two formulas cover this chapter. Pearson's uses deviations from the means; Spearman's uses differences in ranks. Remind the audience of the arithmetic check: deviations always sum to zero, so a non-zero total means a slip somewhere. Next, a guide to choosing between them.

### Which tool when {#which-tool}

```mermaid
flowchart TD
  A["Two paired variables"] --> B["Draw the scatter plot"]
  B --> C{"Ranks, ratings, or extreme values?"}
  C -->|Yes| S["Spearman's rs"]
  C -->|No| D{"Roughly a straight-line pattern?"}
  D -->|Yes| P["Pearson's r"]
  D -->|No| N["Describe the shape; r alone misleads"]
```

Note:
Here is the decision in one picture. Always start with the plot. If the data are ranks or ratings, or a few extreme values dominate, use Spearman. If the pattern is roughly a straight line, Pearson's r is the right summary. If the pattern curves, describe it in words and with the picture, because a single coefficient will mislead.

### What's next {#whats-next video=where-next book=s-stepping-up}

- Correlation says how tightly two quantities move together
- It does not give a rule for predicting one from the other
- Next chapter: fitting a line, which turns a relationship into a prediction
- Further on: why $r$ can't pass 1, and why a second survey gives a different $r$

Note:
Close by naming the gap. Knowing that hours and scores move together doesn't tell a student how many marks an extra hour is worth. The next chapter fits a line to answer that. For those who want more, the undergraduate tier proves the bound on r and shows why r changes from sample to sample even when nothing in the world has changed.
