---
tier: school
minutes: 14
sources:
  - "NCERT Statistics for Economics XI ch. 3-4"
  - "Weiss ch. 2"
questions:
  - q: "A histogram has classes 0–10 with frequency 12 and 10–40 with frequency 18. Why is it wrong to draw the second bar taller than the first?"
    a: "In a histogram the area of a bar, not its height, shows the frequency. The class 10–40 is three times as wide as 0–10, so its frequency density is $18/30 = 0.6$ per unit, against $12/10 = 1.2$ for the first class. The values in 10–40 are spread more thinly, so its bar must be half as tall as the first one. Drawing heights equal to frequencies would make the wide class look more crowded than it is."
  - q: "Marks are grouped in the inclusive classes 10–19, 20–29, and 30–39. What are the true class limits and the class mark of 20–29?"
    a: "A mark of 19.7 would fall in the gap between 19 and 20, so the classes are made continuous by moving each limit half a unit: 9.5–19.5, 19.5–29.5, and 29.5–39.5. The class mark is the midpoint, $(19.5 + 29.5)/2 = 24.5$, which is the same as $(20 + 29)/2$."
  - q: "The less-than ogive and the more-than ogive of a distribution cross at the point (23, 15). What do the two coordinates tell you?"
    a: "At the crossing point the number of values below 23 equals the number of values above it, so each count is half the total. The height, 15, is $n/2$, which means there are 30 observations. The horizontal coordinate, 23, is the median read off the graph."
  - q: "A bar chart compares two shops' sales of ₹96,000 and ₹98,000, and its vertical axis starts at ₹95,000. Why is the chart misleading?"
    a: "The bars are drawn from 95,000 upwards, so their visible heights are 1,000 and 3,000. The second bar looks three times as tall as the first, but the second shop sold only about 2% more. Starting the axis at zero, or marking the break in the axis clearly, shows the true size of the gap."
---

Your class of 30 students fills in a short survey: how do you get to school,
and how many minutes does the trip take? The forms come back in a pile. The
first few commute times read 22, 8, 45, 15, 30, and 70, in no order at all.
Before you can say anything about a typical commute, you need to sort the
list, count it, and draw it.

## The idea

Start by asking what kind of variable you have. A **categorical** variable
puts each student in a group, such as bus or bicycle. A **numerical**
variable is a number on a scale. It is **discrete** when it can take only
separate values, such as the number of siblings, and **continuous** when it
can take any value in a range, such as a commute time.

### Bar charts and pie charts for categories

The transport answers sort into four groups, and counting them gives the
following frequency table:

| Transport | Walk | Bicycle | Bus | Car |
|---|---|---|---|---|
| Students | 6 | 9 | 12 | 3 |

A **bar chart** draws one bar per category, with gaps between the bars
because the categories have no order on a scale. A **multiple bar chart**
puts bars for two groups side by side, and a **component bar chart** stacks
the parts of a total in one bar. A **pie chart** shows each category's share
of the whole. A sector's angle is its share of 360°, so bus gets
$\tfrac{12}{30} \times 360° = 144°$.

### Frequency distributions for numbers

The 30 sorted commute times are 5, 7, 8, 10, 12, 12, 14, 15, 15, 16, 18,
18, 20, 20, 21, 22, 22, 24, 25, 25, 26, 28, 30, 32, 35, 36, 40, 42, 45, and
70 minutes. A **stem-and-leaf plot** sorts and displays them at once. The
tens digit is the stem, and the units digit is the leaf:

```text
0 | 5 7 8
1 | 0 2 2 4 5 5 6 8 8
2 | 0 0 1 2 2 4 5 5 6 8
3 | 0 2 5 6
4 | 0 2 5
5 |
6 |
7 | 0          key: 2 | 1 means 21 minutes
```

Turned on its side, the plot is a bar chart that keeps every value. A
**back-to-back** plot shares its stems between two groups. A **dotplot**
does the same job on a number line, with one dot stacked above each value.

For larger datasets, group the values into **class intervals**. In **exclusive** classes such as 10–20 and 20–30, the
upper limit belongs to the next class, so a commute of 20 minutes counts in
20–30. In **inclusive** classes such as 10–19 and 20–29, both limits belong
to the class. Inclusive classes leave gaps, so before drawing you move each
limit half a unit outwards to get 9.5–19.5 and 19.5–29.5. The **class
mark** is a class's midpoint, and it stands in for every value in it. The **cumulative frequency** at a point counts the values below it.

### Histograms and frequency polygons

A **histogram** draws touching bars over the class intervals, and the *area*
of each bar shows its frequency. With equal widths, height and area tell the
same story. With unequal widths they don't, so the height must be the
**frequency density**, the frequency per unit of class width. A **frequency
polygon** joins the tops of the bars at their class marks, and it is closed
at the axis half a class beyond each end.

### Ogives

An **ogive** is a cumulative frequency curve. The **less-than ogive** plots
the number of values below each upper class boundary and rises from 0 to
$n$. The **more-than ogive** plots the number of values at or above each
lower boundary and falls from $n$ to 0. The two curves cross at height
$n/2$, directly above the median.

### Box plots and outliers

The **five-number summary** is the minimum, the lower quartile $Q_1$, the
median, the upper quartile $Q_3$, and the maximum. Find $Q_1$ and $Q_3$ as
the medians of the lower and upper halves of the sorted data, leaving out
the middle value when $n$ is odd. A **box plot** draws a box from $Q_1$ to
$Q_3$ with a line at the median. Whiskers reach out to the most extreme
values inside the **fences** at $1.5 \times \text{IQR}$ beyond each quartile.
A value outside a fence is marked on its own as an outlier.

### Graphs that mislead

A chart misleads when its picture disagrees with its numbers. The common
tricks are an axis that starts far above zero, unequal class widths drawn
with frequency as height, a picture scaled in two directions so its area
grows as the square of the change, and a three-dimensional pie whose front
slices look larger.

## The formulas you need

Write $f$ for a class's frequency, $n$ for the total frequency, and
$L$ and $U$ for a class's lower and upper limits.

The class mark is the midpoint of the class:

$$x = \frac{L + U}{2}$$

The frequency density is the frequency per unit of width:

$$\text{frequency density} = \frac{f}{U - L}$$

A category's sector angle in a pie chart is its share of a full turn:

$$\text{angle} = \frac{f}{n} \times 360°$$

The less-than cumulative frequency at a boundary is the sum of the
frequencies of every class below it. On an ogive, the median sits at height
$n/2$, and $Q_1$ and $Q_3$ sit at heights $n/4$ and $3n/4$.

The interquartile range is $\text{IQR} = Q_3 - Q_1$, and the outlier fences
are:

$$Q_1 - 1.5 \times \text{IQR} \quad \text{and} \quad Q_3 + 1.5 \times \text{IQR}$$

## A worked example

Group the 30 commute times into five classes, with one wide class for the
few long trips.

**Step 1. Frequency density.** Divide each frequency by its class width:

| Minutes | 0–10 | 10–20 | 20–30 | 30–40 | 40–80 |
|---|---|---|---|---|---|
| Frequency | 3 | 9 | 10 | 4 | 4 |
| Width | 10 | 10 | 10 | 10 | 40 |
| Density | 0.3 | 0.9 | 1.0 | 0.4 | 0.1 |
| Less than upper boundary | 3 | 12 | 22 | 26 | 30 |
| At least lower boundary | 30 | 27 | 18 | 8 | 4 |

The 40–80 bar is a quarter as tall as the 30–40 bar, though both hold 4
students, because its students are spread over four times the width.

**Step 2. Median from the ogives.** The median sits at height
$n/2 = 15$. The less-than ogive climbs from 12 at 20 minutes to 22 at 30
minutes, so it reaches 15 at about $20 + \tfrac{3}{10} \times 10 = 23$
minutes. The more-than ogive falls from 18 to 8 over the same class and
also passes 15 at 23, so the curves cross at (23, 15).

**Step 3. Five-number summary from the raw data.** With $n = 30$, the
median is the mean of the 15th and 16th values, $(21 + 22)/2 = 21.5$. The
lower half's median is the 8th value, $Q_1 = 15$. The upper half's median
is the 23rd value, $Q_3 = 30$. So $\text{IQR} = 15$, and the fences are
$15 - 22.5 = -7.5$ and $30 + 22.5 = 52.5$.

**Step 4. Box plot.** The box runs from 15 to 30 with a line at 21.5. The
lower whisker reaches 5. The upper whisker stops at 45, the largest value
inside the fence, and 70 is plotted as an outlier.

**What it means.** The middle half of the class commutes for 15 to 30
minutes, and one 70-minute trip deserves a follow-up question. The ogive's
23 misses the true median of 21.5 because grouping hides where values sit
inside each class.

## Common mistakes

- **Plotting frequency as height when class widths differ.** Height is the
  frequency density, and area is the frequency.
- **Plotting a less-than ogive at class marks.** Cumulative frequencies
  belong at upper class boundaries.
- **Forgetting to correct inclusive classes.** Classes 10–19 and 20–29
  need boundaries of 9.5, 19.5, and 29.5 before you draw them.
- **Drawing a whisker out to an outlier.** A whisker stops at the most
  extreme value inside the fence.
- **Reading a truncated axis at face value.** Check where the vertical axis
  starts before comparing bar heights.

## Stepping up

This chapter is written at the school level only, and it reads a picture by
eye. At the undergraduate level, the less-than ogive becomes the empirical
distribution function, a step function that jumps by $1/n$ at every data
point, and the quartiles become sample quantiles with exact definitions.
[Summarising one variable](/book/02-summarising-one-variable) builds both at
that level. Later, in
[Nonparametric curve estimation](/book/24b-nonparametric-curve-estimation),
the histogram turns out to be an estimate of a density,
and the class width you chose by eye becomes a choice with a cost. Wide
classes hide detail, narrow classes add noise, and statisticians have rules
for balancing the two.
