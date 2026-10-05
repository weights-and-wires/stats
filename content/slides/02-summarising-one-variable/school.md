---
title: Summarising one variable
subtitle: Which few numbers can stand in for a thousand?
notes: |
  Today's question is one you face every week at work: someone hands you a
  column of numbers and asks how things went. You can't read the column out
  loud, so you pick a few numbers to stand in for it. This session is about
  picking those numbers well, and about the one data point that can make a
  bad choice look reasonable.
---

# Introduction

Twelve students, one odd value, and a question you can't answer by reading
the list aloud.

Note:
Start with a small, concrete list so that every number in the session can be
checked by hand. The same ideas carry over to a spreadsheet with a million
rows.

### How did the class do? {#hook book=s-the-idea video=reading-club}

Pages read by 12 students in a reading-club challenge week:

**8, 10, 10, 10, 12, 13, 14, 15, 16, 17, 18, 97**

- Eleven students read between 8 and 18 pages
- One student read 97 pages, almost a whole novel
- Someone asks: "So how did the class do?"

> [!QUESTION] Isn't this a toy example?
> The shape is common at work: sales per rep, response times, invoice
> amounts.

Note:
Read the list out once, slowly, and let the 97 land. Then point out that this
is the same shape as most business data: most reps sell a modest amount and
one closes a huge deal, most requests are fast and a few time out. Nobody
wants all twelve numbers back as the answer. The rest of the session is about
which one or two numbers to give instead.

### The question for today {#question book=s-the-idea}

**Which few numbers can stand in for the whole list?**

- Last time: a sample can stand in for a population you can't see
- The problem left over: the sample is still too long to read
- Compressing it throws information away on purpose
- The skill is choosing what to keep

> [!KEY]
> Every summary keeps something and discards something. Know which.

Note:
Link back to the previous chapter, which earned the right to trust a sample.
That chapter left a practical problem: a sample of fifty or fifty thousand
values is still a list nobody can hold in their head. Compression always
loses information, so the real question is which information survives.
Stress the key idea: there is no free summary, only informed choices.

### Roadmap {#roadmap}

The session follows four questions about any list of numbers:

1. **Shape:** does the data lean to one side?
2. **Centre:** where does the data sit?
3. **Spread:** how far does it wander from there?
4. **Outliers:** which values deserve a second look?

> [!QUESTION] Why look at shape before computing anything?
> The shape tells you which centre and spread to trust. Compute first and
> you may report a number that describes nobody.

Note:
Walk through the roadmap in order. Shape comes first because it decides
everything after it: the right measure of centre depends on whether the data
leans. Then centre, then spread, then a rule for spotting values that sit too
far out. Each step uses the same twelve numbers, so the audience can watch
one dataset tell its story.

# Shape and centre

First a picture of the data, then three ways to say where it sits.

Note:
This section turns the list into a histogram, then introduces the mean, the
median, and the mode. The highlight is the experiment of removing one value.

## Seeing the shape

### A histogram shows the shape {#histogram book=s-the-idea video=histogram}

Bins of width 10, counting the students in each:

```mermaid
xychart-beta
  title "Pages read in challenge week"
  x-axis "Pages" ["5-15", "15-25", "25-35", "35-45", "45-55", "55-65", "65-75", "75-85", "85-95", "95-105"]
  y-axis "Students" 0 --> 8
  bar [7, 4, 0, 0, 0, 0, 0, 0, 0, 1]
```

A long tail to the right means **right-skewed**. A tail to the left means
left-skewed; balanced means symmetric.

Note:
Point to the tall block at the low end, the long empty stretch, and the
single bar near 100. Seven students fall in the first bin and four in the
second. That empty stretch is the whole story of this dataset. Introduce the
three shape words here, because the next slides keep asking whether the data
is symmetric or skewed.

## Three measures of centre

### The mean: everyone gets a vote {#mean book=s-the-formulas-you-need video=three-centres}

Add every value and divide by how many there are:

$$\bar x = \frac{1}{n}\sum_{i=1}^{n} x_i = \frac{240}{12} = 20 \text{ pages}$$

- Every value counts equally
- That is its strength and its weakness
- One very large value pulls the mean towards it

Note:
The mean is the average everyone already knows. Write the sum, 240, and the
answer, 20 pages. Then ask the room how many students actually read about 20
pages. The answer is nobody: eleven read 18 or fewer, and one read 97. The
mean sits in the empty gap, pulled right by one vote. That observation sets
up the median.

### The median and the mode {#median-mode book=s-the-formulas-you-need video=three-centres}

**Median:** sort the data and take the middle value. With an even count,
average the two middle values.

$$\text{median} = \frac{13 + 14}{2} = 13.5 \text{ pages}$$

**Mode:** the most frequent value. Here 10 appears three times, so the mode
is 10.

> [!QUESTION] When would I use the mode?
> For data that isn't numbers at all, such as favourite subject or product
> category. It's the only one of the three that works there.

Note:
The median only cares about order. The largest value could be 97 or 9,700,
and the median would still be 13.5, because it only needs to know that the
largest value is the largest. The mode is the odd one out: it's most useful
for categories, where a mean or median makes no sense. Mention that mean 20,
median 13.5, and mode 10 falling in that order is the signature of
right-skewed data.

### Remove one student and watch {#drop-the-97 book=s-a-worked-example video=outlier-effect}

Drop the 97. The other 11 values sum to 143.

```mermaid
xychart-beta
  title "Centre with and without the 97"
  x-axis ["Mean, all 12", "Mean, without 97", "Median, all 12", "Median, without 97"]
  y-axis "Pages" 0 --> 22
  bar [20, 13, 13.5, 13]
```

The mean falls 7 pages. The median falls half a page.

Note:
This is the most useful experiment in the chapter. Without the 97, the mean
is 143 over 11, which is 13 pages, a drop of 7. The median becomes the sixth
of the eleven sorted values, which is 13, a drop of half a page. One value out
of twelve moved the mean by a third of its size and barely touched the
median. Ask which of the two numbers you would trust to describe a typical
student.

### Which centre should you report? {#which-centre book=s-the-idea}

```mermaid
flowchart TD
  A["Is the data numbers?"] -->|No| M["Report the mode"]
  A -->|Yes| B["Skewed, or a stray extreme value?"]
  B -->|Yes| D["Report the median"]
  B -->|No| E["Mean and median agree: report the mean"]
```

> [!QUESTION] Is the mean ever the better choice?
> Yes. For symmetric data with no stray values, the two agree, and the mean
> uses every value.

Note:
Turn the experiment into a rule of thumb. Categories get the mode. Numbers
with a skew or a stray extreme value get the median, which is why income
surveys headline the median income. Symmetric data lets the mean and median
agree almost exactly, and the mean is the familiar default there. The point
is that choosing a centre is a judgement about shape, made after looking at
the histogram.

# Spread and outliers

Centre alone hides how consistent the data is.

Note:
Two lists can share a centre and behave completely differently. This section
builds the numbers that measure spread, then uses quartiles to give a precise
rule for what counts as an outlier.

## Range, variance, and standard deviation

### Same average, different story {#same-centre book=s-the-idea video=same-centre}

Two classes both average 60 marks:

- Class A: every score within 5 marks of 60
- Class B: scores from 0 to 100
- Same centre, very different classes

The simplest spread is the **range**:

$$\text{range} = \max(x_i) - \min(x_i) = 97 - 8 = 89$$

> [!WARNING]
> The range uses only two values, so one outlier decides it.

Note:
Ask which class the audience would rather teach, or which supplier they would
rather buy from. The average can't tell them apart, so you need a number for
spread. The range is the obvious first try: largest minus smallest. For the
reading data it's 89 pages, and almost all of that comes from the 97. Easy
to compute and easy to misread.

### Why square the deviations? {#why-square book=s-the-formulas-you-need video=why-square}

Each value's deviation from the mean of 20:

```mermaid
xychart-beta
  title "Deviations from the mean"
  x-axis "Value" [8, 10, 10, 10, 12, 13, 14, 15, 16, 17, 18, 97]
  y-axis "Deviation" -20 --> 80
  bar [-12, -10, -10, -10, -8, -7, -6, -5, -4, -3, -2, 77]
```

The eleven below sum to −77; the 97 is +77. Plain deviations always cancel.

Note:
Here is the reason for the squaring that puzzles every class. The mean is
the balancing point, so the deviations below it and above it cancel exactly.
The eleven negative deviations add to minus 77, and the single positive one
is plus 77. Averaging plain deviations always gives zero, whatever the
spread. Squaring makes every deviation positive, so spread in either
direction adds up instead of cancelling.

### Variance and standard deviation {#variance-sd book=s-the-formulas-you-need}

Average the squared deviations, then take the square root to get back to
pages:

$$s^2 = \frac{1}{n}\sum_{i=1}^{n} (x_i - \bar x)^2 = \frac{6576}{12} = 548$$

$$s = \sqrt{548} \approx 23.4 \text{ pages}$$

> [!QUESTION] Why not average the absolute deviations instead?
> You can; that's the mean deviation. Squares pair naturally with the mean:
> the mean is the single guess that makes the total squared miss smallest.

Note:
Walk through the arithmetic: the squared deviations sum to 6576, divide by
12 to get 548 pages squared, and take the square root to get about 23.4
pages. Stress that the variance is in squared units, which is why you report
the standard deviation. The question about absolute values comes up in
almost every room. The honest answer is that both work, and squares are the
ones that match the mean.

### One value, most of the spread {#one-value-dominates book=s-a-worked-example video=squared-deviations}

The sum of squared deviations is 6576. The 97 alone gives $77^2 = 5929$.

```mermaid
pie title Share of the 6576 squared deviation
  "The 97 alone" : 5929
  "The other eleven" : 647
```

Without the 97, $s \approx 3.1$ pages instead of 23.4.

Note:
Over 90 percent of the total comes from one student. Squaring makes a large
deviation count far more than a small one, so one outlier can own the
variance. Without the 97, the eleven squared deviations from their mean of
13 sum to 108, the variance is about 9.8, and the standard deviation is about
3.1 pages. That's an eightfold change caused by a single data point. The
standard deviation is as fragile as the mean.

## Quartiles and outliers

### Quartiles and the five-number summary {#quartiles book=s-the-idea video=quartiles}

Split the sorted data at the median, then take the median of each half:

- Lower half 8, 10, 10, 10, 12, 13, so $Q_1 = 10$
- Upper half 14, 15, 16, 17, 18, 97, so $Q_3 = 16.5$

| Minimum | $Q_1$ | Median | $Q_3$ | Maximum |
|---|---|---|---|---|
| 8 | 10 | 13.5 | 16.5 | 97 |

$$\text{IQR} = Q_3 - Q_1 = 16.5 - 10 = 6.5$$

Note:
The five-number summary describes the data without a mean or a variance at
all. The interquartile range is the spread of the middle half, after
trimming the most extreme quarter from each end. Because it ignores the
tails, it barely reacts to the 97. Compare it with the range: 89 against 6.5.
One is about the outlier, and the other is about the class.

### The 1.5 IQR rule for outliers {#outlier-rule book=s-the-formulas-you-need video=outlier-rule}

Mark a fence 1.5 IQR beyond each quartile:

$$Q_1 - 1.5 \times \text{IQR} = 10 - 9.75 = 0.25$$

$$Q_3 + 1.5 \times \text{IQR} = 16.5 + 9.75 = 26.25$$

- Anything outside the fences counts as an outlier
- The 97 sits far above 26.25

> [!QUESTION] Why 1.5 and not 2 or 3?
> It's a convention from the statistician John Tukey. For bell-shaped data
> it flags fewer than 1 value in 100.

Note:
Work the fences out loud: 1.5 times 6.5 is 9.75, so the lower fence is 0.25
and the upper fence is 26.25. Nobody in the class is below 0.25, and only the
97 is above 26.25. Be clear that 1.5 is a choice, not a law of nature.
Tukey picked it because it rarely fires on well-behaved data, so a flag
usually means something worth checking.

### An outlier is a flag, not a verdict {#flag-not-verdict book=s-common-mistakes}

```mermaid
flowchart LR
  A["Value outside a fence"] --> B["Check the source"]
  B -->|Recording error| C["Correct it"]
  B -->|Genuine value| D["Keep it and report it separately"]
```

> [!QUESTION] Should I delete outliers before summarising?
> Not by default. The 97-page reader is real and outstanding. Deleting real
> values makes the summary dishonest.

Note:
This is the habit worth taking back to work. The rule tells you where to
look, not what to do. If a value came from a typo or a broken sensor, fix
it. If it's genuine, like a reader who finished a novel or a customer who
placed a huge order, keep it, report a robust summary such as the median,
and mention the outlier on its own. Often the outlier is the most
interesting finding in the data.

## The full picture

### What one value did to each summary {#full-picture book=s-a-worked-example}

The reading data with and without the 97:

| Summary | All 12 | Without 97 |
|---|---|---|
| Mean | 20 | 13 |
| Median | 13.5 | 13 |
| Standard deviation | 23.4 | 3.1 |
| IQR | 6.5 | 6 |

**Report:** median 13.5 pages as typical, and flag the 97-page reader.

Note:
Pull the worked example together in one table. The mean and the standard
deviation both lurch when the 97 leaves, because both use every value's
size. The median and the IQR barely move, because they depend on order and
on the middle of the data. So the honest report is the median, 13.5 pages,
with a sentence about the outstanding reader, rather than an average of 20
that describes nobody.

### Common mistakes {#mistakes book=s-common-mistakes video=mistakes}

- Reporting the mean for skewed data with an outlier
- Confusing the range (89) with the IQR (6.5)
- Reporting variance in squared units instead of the standard deviation
- Treating "outlier" as a synonym for "mistake"

> [!QUESTION] If the mean equals the median, is the data symmetric?
> Not always. The list 1, 3, 3, 4, 4 has both equal to 3, yet it leans.
> Look at the histogram.

Note:
Run through the four mistakes quickly, since each one has already appeared
in the session. Spend a moment on the last question, because it's a trap
even careful analysts fall into. In the list 1, 3, 3, 4, 4, one value sits
2 below the centre and two sit 1 above it. Equal mean and median is a hint
of symmetry, not a proof. The histogram settles it.

# Summary

Shape, centre, spread, and outliers, in four slides.

Note:
Close by collecting what to keep, the formulas, a decision guide, and what
comes next in the course.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- Look at the shape before computing anything
- Mean, median, mode: only the median shrugs off a stray extreme
- Range, standard deviation, IQR: only the IQR ignores the tails
- Squaring lets one far value dominate the variance
- The 1.5 IQR rule flags a value to check, not to delete

> [!KEY]
> Choose summaries that the odd value can't hijack, then report the odd
> value too.

Note:
These five lines are the whole session. If the audience remembers one
thing, it should be the key idea: pick a summary that one value can't drag
around, and then say something about that value instead of hiding it. That
habit alone prevents most misleading dashboards.

### Formulas to remember {#formulas book=s-the-formulas-you-need}

$$\bar x = \frac{1}{n}\sum_{i=1}^{n} x_i, \qquad s^2 = \frac{1}{n}\sum_{i=1}^{n} (x_i - \bar x)^2, \qquad s = \sqrt{s^2}$$

$$\text{IQR} = Q_3 - Q_1, \qquad \text{fences: } Q_1 - 1.5\,\text{IQR}, \;\; Q_3 + 1.5\,\text{IQR}$$

- Median: middle of the sorted data, or the average of the two middle values
- Range: largest minus smallest
- Mode: the most frequent value

> [!TIP]
> Calculators often show two standard deviation keys. This session divides
> by $n$; the next level explains when to divide by $n - 1$.

Note:
Leave this slide up while people copy it. Point out the calculator tip,
because the two keys confuse everyone the first time. The key labelled with
n matches this session, where the list is the whole dataset of interest. The
key labelled with n minus 1 is for when the list is a sample standing in for
a larger population, which the next tier explains.

### Which summary when? {#which-when}

```mermaid
flowchart TD
  A["Draw the histogram"] --> B{"Symmetric, no stray values?"}
  B -->|Yes| C["Mean and standard deviation"]
  B -->|No| D["Median and IQR"]
  D --> E["Flag values beyond the fences"]
```

> [!QUESTION] Can I report both pairs?
> Often you should. A large gap between mean and median is itself a sign of
> skew.

Note:
This is the decision guide to take away. Symmetric data with no stray values
gets the mean and standard deviation. Skewed data, or data with an outlier,
gets the median and the IQR, plus a note about anything beyond the fences.
Reporting both pairs is often the most honest choice, because the gap
between them tells the reader the data leans.

### What comes next {#whats-next book=s-stepping-up}

- These summaries describe **one** variable at a time
- Most questions at work are about **two**: does price move with demand?
- The next chapter, on correlation, measures how two quantities move together
- At the next level: why $s^2$ divides by $n - 1$ for a sample, and how much bad data each summary survives

Note:
End by naming the gap. Everything today described one column at a time, but
the interesting business questions are about relationships: ad spend and
sales, study time and marks. Summarising each variable separately hides
exactly that, which is where the next chapter on correlation picks up.
Mention that the next tier revisits today's formulas as estimates from a
sample.
