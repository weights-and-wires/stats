---
title: Counts and categories
subtitle: Testing a claim when the data are counts in boxes
notes: |
  Today's data don't sit on a scale. They are counts: how many people
  landed in each box. By the end you will be able to take a table of counts
  and say whether it fits a stated story, using one statistic and one table
  of cutoffs.
---

# Introduction

Some data arrive as counts, not measurements.

Note:
We open with a survey any school or HR team could run, state the question
the chapter answers, and connect it to the tests you met in the last two
chapters.

### The stream survey {#stream-survey video=counts-in-boxes book=s-the-idea}

A school surveys 180 incoming Class 11 students.

- Each student picks one stream: Science, Commerce, or Arts
- Each student is a boy or a girl
- Every student lands in exactly one of six boxes
- The data are six counts, not 180 measurements

> [!KEY]
> Does stream choice look related to gender, or is the pattern ordinary scatter?

Note:
Picture the school's management meeting. Someone notices more boys in
Science and asks whether that means anything. The honest answer depends on
how much scatter you would see in 180 students even if gender had nothing to
do with stream. The same shape of question comes up at work: product
preference by region, defect type by shift, churn by plan. Let's say
exactly what we are asking.

### The question, and where we start {#question}

**How do you test a claim when the data are counts in boxes?**

- You know the logic of a test: null claim, statistic, cutoff
- Earlier tests used a measurement, such as a mean
- Here each observation is a label; the data are counts per label

> [!QUESTION] Can't I compare percentages instead?
> Percentages describe the table. The test needs the raw counts.

Note:
Remind the room of the previous chapters: a null hypothesis, a test
statistic, a cutoff at the 5% level. None of that changes. What changes is
the data. A label has no average, so we need a different way to measure how
far the data sit from the claim. Here is the route.

### Roadmap {#roadmap}

The chapter builds one statistic, then uses it twice.

```mermaid
flowchart LR
  A["Observed vs expected"] --> B["The chi-square statistic"]
  B --> C["Goodness of fit"]
  B --> D["Test of independence"]
  D --> E["Worked example: streams"]
  C --> F["Summary"]
  E --> F
```

Note:
First we measure the gap between what we saw and what a claim predicts,
using a loaded-die example. That gives Pearson's chi-square statistic. The
same statistic then answers two questions: does one variable follow stated
proportions, and are two variables related? We finish the stream survey in
full. Let's start with the die.

# Measuring disagreement

Observed counts, expected counts, and one number for the gap.

Note:
This section builds the statistic on the smallest possible example, a single
die, before we bring back the two-way table.

## Observed against expected

### A suspect die {#suspect-die video=observed-and-expected book=s-the-idea}

Roll a die 60 times. A fair die predicts 10 per face.

```mermaid
xychart-beta
  title "60 rolls: observed bars, expected line"
  x-axis "Face" [1, 2, 3, 4, 5, 6]
  y-axis "Count" 0 --> 16
  bar [6, 13, 11, 7, 15, 8]
  line [10, 10, 10, 10, 10, 10]
```

- **Expected count** $E$: what the claim predicts
- **Observed count** $O$: what you saw

Note:
The line at 10 is the claim: a fair die. The bars are what happened. Some
faces sit above the line and some below, and face 5 looks high with 15. The
question is whether this spread is the ordinary wobble of 60 rolls of a fair
die, or evidence that the die is loaded. We need one number that summarises
all six gaps.

### Square, scale, add {#square-scale-add video=square-scale-add book=d-the-die-from-the-core-carried-to-a-verdict}

$$\chi^2 = \sum \frac{(O - E)^2}{E}$$

| Face | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| $O - E$ | $-4$ | 3 | 1 | $-3$ | 5 | $-2$ |
| $(O-E)^2/E$ | 1.6 | 0.9 | 0.1 | 0.9 | 2.5 | 0.4 |

The six pieces add to $\chi^2 = 6.4$.

> [!QUESTION] Why divide by E?
> A gap of 10 is nothing when you expected 1000 and a lot when you expected 20. Dividing scales each gap by its natural wobble.

Note:
Walk through the three moves. Square each gap, so a shortfall and an excess
both count as disagreement; without squaring, the gaps always add to zero.
Divide by the expected count, so a gap matters more where little was
expected. Then add across the faces. A big total disagrees with the claim; a
small one agrees. But what counts as big?

### What counts as big {#what-counts-as-big video=what-counts-as-big}

Roll a fair die 60 times, again and again, and record $\chi^2$ each time.

```mermaid
xychart-beta
  title "Chi-square, 5 degrees of freedom"
  x-axis "χ²" [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
  y-axis "Density" 0 --> 0.16
  line [0, 0.138, 0.144, 0.097, 0.055, 0.028, 0.014, 0.006, 0.003, 0.001, 0.001]
```

- The totals follow a **chi-square distribution** with a long right tail
- Degrees of freedom: faces minus one, $6 - 1 = 5$
- Only 5% of fair dice score above **11.07**

Note:
This is the reference shape. If the die is fair, the statistic lands below
about 9 nine times in ten, and only 5% of the time beyond 11.07. That cutoff
comes from a chi-square table, the same way you read a z cutoff of 1.96.
Why five degrees of freedom and not six? Once five face counts are known,
the sixth is forced, because the counts add to 60. Now the verdict.

### The verdict on the die {#die-verdict book=d-the-die-from-the-core-carried-to-a-verdict}

- Statistic: $\chi^2 = 6.4$
- Cutoff at 5%, 5 degrees of freedom: 11.07
- $6.4 < 11.07$: consistent with a fair die
- $p \approx 0.27$: a fair die looks this uneven about 27 times in 100

> [!QUESTION] So the die is fair?
> No. The test found no evidence against fairness. Sixty rolls is small, and a die with a slight bias would usually pass too.

Note:
Stress the wording. Failing to reject is not proof. The previous chapter
called this power: with only 60 rolls, the test can miss a small bias. If
you need to catch a die that lands on 5 a fifth of the time, you need many
more rolls. Next, we turn this one statistic into two different tests.

# One statistic, two questions

Goodness of fit and the test of independence.

Note:
The arithmetic stays the same. What changes is where the expected counts
come from and how many degrees of freedom you get.

### Goodness of fit {#goodness-of-fit video=two-questions book=s-the-formulas-you-need}

**Question:** does one variable follow stated proportions $p_1, \dots, p_k$?

$$E_i = n p_i$$

$$df = k - 1$$

- $n$: total observations; $k$: number of categories
- The die: $n = 60$, $p_i = 1/6$, so $E_i = 10$ and $df = 5$

> [!QUESTION] Where would I use this at work?
> Any time a claim names proportions: a supplier's stated defect mix, a forecast market share, or a random-assignment check in an A/B test.

Note:
Goodness of fit checks one categorical variable against a stated set of
probabilities. Multiply each probability by the sample size to get the
expected counts, then run the same sum. Degrees of freedom are categories
minus one, because the last count is forced by the total. Now the second
question, which needs two labels per person.

### Test of independence {#independence video=two-questions book=s-the-formulas-you-need}

**Question:** are two labels on the same people related?

$$E_{ij} = \frac{R_i C_j}{n}$$

$$df = (r-1)(c-1)$$

- $R_i$: total of row $i$; $C_j$: total of column $j$; $n$: grand total
- $r$ rows and $c$ columns in the table

> [!QUESTION] Why row total times column total over n?
> Independence means P(row and column) = P(row) × P(column). Estimate those as $R_i/n$ and $C_j/n$, then multiply by $n$.

Note:
If the two labels have nothing to do with each other, the totals alone tell
you what to expect in every cell. The probability of a cell is the row share
times the column share; multiply by the number of people and you get the
expected count. The degrees of freedom count the cells that are free once
the totals are fixed; we will see why on the worked example.

### The rule that keeps it honest {#expected-five book=s-the-idea}

> [!WARNING]
> Every expected count should be at least 5.

- Below 5, the chi-square curve stops matching how $\chi^2$ behaves
- The cutoff, and so the verdict, can't be trusted
- The rule is about **expected** counts, not observed ones
- Fix: more data, or merge sparse categories

> [!QUESTION] What if a die is rolled only 12 times?
> Each expected count is 2. The test is unreliable; roll many more times.

Note:
This is the one practical check you must make before trusting the answer.
Professionals often check the observed counts by mistake. An observed zero is
fine if the expected count is large. A rare category with a small expected
count is the problem. If you merge a sparse category with a neighbour,
decide from the expected counts, never the observed ones, and drop one
degree of freedom for each box you lose. With the formulas and the rule in
hand, let's finish
the stream survey.

# Worked example: stream and gender

The school's 180 students, carried to a verdict.

Note:
Four steps: expected counts, cell-by-cell pieces, the total, and the
comparison with a cutoff. Then we look at what the verdict does and does not
say.

### The data {#stream-data book=s-a-worked-example}

The survey sorts 180 students by stream and gender.

| Stream | Boys | Girls | Row total |
|---|---|---|---|
| Science | 40 | 20 | 60 |
| Commerce | 30 | 35 | 65 |
| Arts | 20 | 35 | 55 |
| Column total | 90 | 90 | 180 |

- Null claim: stream and gender are independent
- Test at the 5% level

Note:
Read the table aloud. Science has twice as many boys as girls; Arts leans
the other way; Commerce is close to even. The totals are 90 boys and 90
girls. Our null claim is that stream choice has nothing to do with gender.
Step one is to work out what that claim predicts for each cell.

### Step 1: expected counts {#expected-counts video=expected-counts book=s-a-worked-example}

Use $E_{ij} = R_i C_j / n$ for each cell.

$$E_{\text{Science, Boys}} = \frac{60 \times 90}{180} = 30$$

| Stream | Boys | Girls |
|---|---|---|
| Science | 30 | 30 |
| Commerce | 32.5 | 32.5 |
| Arts | 27.5 | 27.5 |

Every expected count is above 5, so the test is trustworthy.

Note:
Science has 60 students and half of all students are boys, so independence
predicts 30 boys in Science. The same recipe fills every cell. Boys and
girls get the same expected counts here because the survey happened to have
90 of each. Check the rule from the last section: the smallest expected
count is 27.5, comfortably above 5. Now measure the gaps.

### Step 2: six gaps {#cell-by-cell video=cell-by-cell book=s-a-worked-example}

Compute $(O - E)^2 / E$ for each cell.

```mermaid
xychart-beta
  title "Contribution of each cell to χ²"
  x-axis ["Sci B", "Sci G", "Com B", "Com G", "Arts B", "Arts G"]
  y-axis "(O − E)² / E" 0 --> 3.5
  bar [3.33, 3.33, 0.19, 0.19, 2.05, 2.05]
```

Science: $(40-30)^2/30 = 3.33$. Commerce: 0.19. Arts: 2.05.

Note:
Science contributes the most, 3.33 per cell, because 40 boys against 30
expected is a big gap. Arts adds 2.05 per cell. Commerce barely moves the
total. The chart already tells you where the disagreement lives, which is
useful when you explain the result. Now add them up.

### Steps 3 and 4: total and verdict {#verdict video=verdict book=s-a-worked-example}

$$\chi^2 = 3.33 + 3.33 + 0.19 + 0.19 + 2.05 + 2.05 = 11.14$$

$$df = (3-1)(2-1) = 2$$

- Cutoff at 5%, 2 degrees of freedom: 5.99
- $11.14 > 5.99$: too large to blame on chance
- **Verdict:** stream choice and gender look related in this sample

Note:
The table has 3 rows and 2 columns, so 2 degrees of freedom. The 5% cutoff
is 5.99, and our 11.14 is well past it. The pattern is unlikely to be the
ordinary scatter of 180 random students. Before reporting it, a sharp
colleague will ask why the degrees of freedom are 2 and not 6.

### Why only two degrees of freedom {#why-df video=why-r-1-c-1 book=s-the-formulas-you-need}

Fix the totals, then fill the table one cell at a time.

```mermaid
flowchart LR
  A["Choose Science boys: 40"] --> B["Row total forces 20 girls"]
  C["Choose Commerce boys: 30"] --> D["Row total forces 35 girls"]
  B --> E["Boys column forces 20 in Arts"]
  D --> E
  E --> F["Arts row forces 35 girls"]
```

Only 2 cells were free: $(3-1)(2-1) = 2$.

Note:
Every expected count comes from the totals, so treat the totals as fixed.
Choose the Science boys freely; the row total forces the girls. Do the same
for Commerce. Now the Boys column total forces the Arts boys, and the Arts
row forces the Arts girls. Two free choices, two degrees of freedom. Next,
what the verdict can and cannot support.

### Common mistakes {#mistakes video=mistakes book=s-common-mistakes}

- Using percentages instead of counts
- Skipping the check that every expected count is at least 5
- Reading "related" as "one causes the other"
- Using $rc$ cells, or forgetting the minus one, for degrees of freedom
- Reading the verdict as saying which group has the higher rate

> [!QUESTION] So does gender cause stream choice?
> The test can't say. It shows an association; read who leans where off the table.

Note:
Spend time on the third and fifth points, because they are the ones that
reach a board slide. A significant chi-square says the pattern differs from
independence. It does not say why, and it does not say who is higher; for
that you go back to the table and see that boys lean towards Science. That
completes the method. Let's summarise.

# Summary

What to keep from this chapter.

Note:
Four slides: the key ideas, the formulas, a decision guide, and where the
next chapter goes.

### Key ideas {#key-ideas}

- Categorical data are counts in boxes
- Compare observed counts with the counts a claim predicts
- $\chi^2$ adds squared gaps, each scaled by its expected count
- Big $\chi^2$ means the data disagree with the claim
- Compare it with a chi-square cutoff at the right degrees of freedom
- Check that every expected count is at least 5

> [!KEY]
> One statistic answers both "does it fit?" and "are they related?"

Note:
If the room remembers one thing, it is the shape of the method: expected
counts from the claim, the observed-minus-expected sum, and a cutoff from
the chi-square table. Everything else is bookkeeping about where the
expected counts and the degrees of freedom come from. Here are the formulas
side by side.

### Formulas to remember {#formulas book=s-the-formulas-you-need}

Both tests use $\chi^2 = \sum (O-E)^2/E$.

| | Goodness of fit | Independence |
|---|---|---|
| Data | One label per person | Two labels per person |
| Expected count | $E_i = np_i$ | $E_{ij} = R_iC_j/n$ |
| Degrees of freedom | $k - 1$ | $(r-1)(c-1)$ |
| Example | Die: 6.4 on 5 df | Streams: 11.14 on 2 df |
| 5% cutoff | 11.07 | 5.99 |

Note:
This table is the whole chapter on one page. The statistic never changes.
The two columns differ only in where the expected counts come from and how
you count degrees of freedom. Keep the two examples as anchors: the die
passed, the stream table did not. Now a guide for choosing the test.

### Which test when {#which-test}

Start from the question you are asking.

```mermaid
flowchart TD
  A["Counts in categories"] --> B{"How many labels per person?"}
  B -->|One| C["Goodness of fit, df = k − 1"]
  B -->|Two| D["Test of independence, df = (r − 1)(c − 1)"]
  C --> E{"Every expected count ≥ 5?"}
  D --> E
  E -->|Yes| F["Compare χ² with the cutoff"]
  E -->|No| G["More data, or merge categories"]
```

Note:
Count the labels on each person. One label checked against stated
proportions is goodness of fit. Two labels on the same people is a test of
independence. Either way, check the expected counts before you trust the
cutoff. The undergraduate tier adds a tool for small tables. One last slide:
where we go next.

### What's next {#whats-next video=where-next book=s-stepping-up}

- Why a chi-square curve? The undergraduate tier derives it
- **Next chapter:** every test so far has been one test
- Running many tests at once breaks the 5% guarantee each one gives alone
- The next chapter shows how to keep that guarantee

> [!QUESTION] Does running many chi-square tests cause a problem?
> Yes. Test 20 unrelated pairs at 5% and you expect one false alarm. That is the next chapter's subject.

Note:
We took the chi-square cutoff on trust today; the undergraduate tier shows
why it is right. The next chapter tackles a problem every analyst meets:
slice a survey twenty ways, test each slice, and something will look
significant by chance. Thank the room and take questions.
