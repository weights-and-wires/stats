---
title: Organising and presenting data
subtitle: Before you summarise a pile of numbers, how do you see its shape?
notes: |
  Today we take a pile of raw survey answers and turn it into tables and pictures that show its shape at a glance. We will also learn to catch the charts that show a shape the data doesn't have.
---

# Introduction

A raw list hides its own shape.

Note:
This section sets up the problem with one class survey, recalls what the audience already knows, and lays out the route for the session.

### Thirty forms in a pile {#hook book=s-the-idea}

- A class of 30 answers two questions: how do you get to school, and how many minutes does it take?
- The first commute times read 22, 8, 45, 15, 30, 70
- What is a typical commute? Is anyone unusual?
- The list can't tell you until you sort, count, and draw it

> [!KEY]
> Organise first, then present: a table, then the chart that shows its shape honestly.

Note:
Hand the problem to the room. Ask someone to guess a typical commute from the six values shown. Most people pick a number in the twenties, but nobody can say how sure they are, or whether 70 is a typo. Everything today runs on this one survey: the transport answers give us bar and pie charts, and the 30 commute times give us every other chart. Keep the numbers in view.

### What you already know {#already-know}

- A sample is a handful drawn to stand for a whole
- A well-designed sample can be trusted
- Sorting and counting
- Fractions of 360° for angles

> [!QUESTION] Isn't this chapter only about drawing charts?
> Drawing is the easy part. The skill is choosing the chart that matches the data, and reading the scale correctly.

Note:
The previous chapter was about collecting a sample you can trust. This one starts the moment the forms come back. The arithmetic is light: counting, adding, dividing, and fractions of a full turn. What is new is the vocabulary of tables and charts, and the habit of checking how each one was built before believing it.

### The road ahead {#roadmap}

The session moves from a raw list to a picture you can trust.

```mermaid
flowchart LR
  A["Raw list"] --> B["Frequency table"]
  B --> C["Histogram and ogives"]
  C --> D["Box plot"]
  D --> E["Honest or misleading?"]
```

Note:
First we organise: kinds of variable, category charts, the stem-and-leaf plot, and class intervals. Then we draw the shape of numerical data with histograms, frequency polygons, and ogives, including the case of unequal class widths. Last come box plots, outliers, and the tricks that make a chart lie. We finish with a guide for choosing a chart.

# Organising the data

Note:
This section turns the raw survey into tables: one for the categories and one for the numbers.

### What kind of variable? {#variables book=s-the-idea}

The kind of variable decides the chart.

```mermaid
flowchart TD
  V["Variable"] --> C["Categorical: bus, walk"]
  V --> N["Numerical"]
  N --> D["Discrete: number of siblings"]
  N --> K["Continuous: commute time"]
```

Note:
A categorical variable sorts each student into a group. A numerical variable is a number on a scale. Discrete variables take separate values with gaps between them, such as a count. Continuous variables can take any value in a range, such as a time or a height. Ask the room to classify a few: shoe size, blood group, temperature. Categories get bar and pie charts; numbers get histograms and their relatives.

### Bar charts and pie charts {#bar-pie book=s-the-idea}

Walk 6, bicycle 9, bus 12, car 3. Bus gets $\tfrac{12}{30} \times 360° = 144°$.

```mermaid
pie title "How 30 students get to school"
  "Walk" : 6
  "Bicycle" : 9
  "Bus" : 12
  "Car" : 3
```

Note:
A bar chart draws one bar per category with gaps between them, because categories don't sit on a scale. A multiple bar chart puts two groups side by side, and a component bar chart stacks the parts of a total in one bar. A pie chart shows shares of a whole. The angles here are 72, 108, 144, and 36 degrees, which add to 360. Use a pie only when the parts make up one whole.

### Stem-and-leaf: sort and draw at once {#stem-leaf book=s-the-idea}

Tens digit as stem, units digit as leaf.

```text
0 | 5 7 8
1 | 0 2 2 4 5 5 6 8 8
2 | 0 0 1 2 2 4 5 5 6 8
3 | 0 2 5 6
4 | 0 2 5
5 |
6 |
7 | 0        key: 2 | 1 means 21 minutes
```

Note:
Build this live from the 30 commute times. The plot sorts the data and draws its shape in one step, and unlike a histogram it keeps every original value. Turn your head sideways and it becomes a bar chart: most students sit in the teens and twenties, the leaves thin out above 30, and one student sits alone at 70. A back-to-back plot shares the stems between two groups, which makes comparing two classes quick.

### Class intervals {#class-intervals book=s-the-idea}

| Kind | Example | Where does 20 go? |
|---|---|---|
| Exclusive | 10–20, 20–30 | 20–30 |
| Inclusive | 10–19, 20–29 | 20–29 |
| Inclusive, corrected | 9.5–19.5, 19.5–29.5 | 19.5–29.5 |

The class mark is the midpoint: 24.5 for 20–29.

> [!QUESTION] Why correct the inclusive classes?
> A histogram's bars must touch. Inclusive classes leave a gap from 19 to 20.

Note:
For larger datasets we group values into class intervals. In exclusive classes the upper limit belongs to the next class. In inclusive classes both limits belong to the class, which leaves gaps on a continuous scale, so move each limit half a unit outwards before drawing. The class mark stands in for every value in the class. Cumulative frequency, the count of values below a point, comes next.

# Drawing the shape

Note:
This section draws numerical data: histograms with equal and unequal widths, the frequency polygon, and the two ogives.

## Histograms

### Area, not height {#area-not-height book=s-the-idea}

- A histogram's bars touch, over class intervals
- The **area** of each bar shows its frequency
- Equal widths: height and area agree
- Unequal widths: height must be the **frequency density**

$$\text{frequency density} = \frac{f}{U - L}$$

> [!QUESTION] Why not use frequency as height every time?
> A class four times as wide collects values from four times the range. Its height must be divided by four to compare fairly.

Note:
This is the single most tested idea in the chapter. With equal class widths nobody notices that area is what matters, because area and height are proportional. Merge classes into one wide class and the difference shows. Here f is the class frequency and U minus L is its width. The next slide shows it on the commute data, where the last class is 40 minutes wide.

### Frequency density for the commute data {#density book=s-a-worked-example}

| Minutes | 0–10 | 10–20 | 20–30 | 30–40 | 40–80 |
|---|---|---|---|---|---|
| Frequency | 3 | 9 | 10 | 4 | 4 |
| Density | 0.3 | 0.9 | 1.0 | 0.4 | 0.1 |

```mermaid
xychart-beta
  title "Frequency density, students per minute"
  x-axis ["0–10", "10–20", "20–30", "30–40", "40–80"]
  y-axis "Density" 0 --> 1.2
  bar [0.3, 0.9, 1.0, 0.4, 0.1]
```

Note:
Step one of the worked example. Divide each frequency by its width. The 30–40 and 40–80 classes both hold 4 students, but the 40–80 bar is a quarter as tall, because those students are spread over four times the width. On a real histogram the last bar is also four times as wide; this chart can only show equal-width bars, so point that out. Drawn with height 4, it would look as crowded as 30–40.

### The frequency polygon {#polygon book=s-the-idea}

- Join the tops of the histogram bars at their class marks
- Close it at the axis half a class beyond each end
- The area under it equals the histogram's area
- Two polygons on one axis compare two groups well

> [!TIP]
> To compare two classes' marks, overlay two frequency polygons rather than two histograms.

Note:
For the waiting-time example in the problems, the points are 15, 25, 35, and 45 minutes, and the polygon closes at 5 and 55, the midpoints of empty classes on either side. Each triangle the polygon cuts off a bar is matched by a triangle it adds next door, so the area stays the same. Overlaid histograms hide each other; overlaid polygons don't.

## Ogives

### Two cumulative curves {#ogives book=s-the-idea}

Less-than counts rise; more-than counts fall. The lines below run to 40 minutes, where 4 students remain.

```mermaid
xychart-beta
  title "Commute ogives, up to 40 minutes"
  x-axis "Minutes" ["0", "10", "20", "30", "40"]
  y-axis "Students" 0 --> 30
  line [0, 3, 12, 22, 26]
  line [30, 27, 18, 8, 4]
```

Note:
The less-than ogive plots the number of students below each upper class boundary: 0, 3, 12, 22, 26, and 30 at 80 minutes. The more-than ogive plots the number at or above each lower boundary: 30, 27, 18, 8, 4, and 0 at 80. Stress the plotting points: boundaries, not class marks. The lines cross between 20 and 30 minutes, at height 15. Ask the room why the height must be 15 before showing the next slide.

### Reading the median off the ogives {#ogive-median book=s-a-worked-example}

The median sits at height $n/2 = 15$. Between 20 and 30, the less-than ogive climbs from 12 to 22:

$$\text{median} \approx 20 + \frac{15 - 12}{10} \times 10 = 23 \text{ minutes}$$

The more-than ogive falls from 18 to 8 and also passes 15 at 23.

> [!QUESTION] The raw data's median is 21.5. Which is right?
> 21.5. The ogive assumes values spread evenly inside each class, so it gives an estimate.

Note:
Step two of the worked example. At the crossing point, the number below equals the number above, so each is half of 30. Read the height to get n, and the horizontal position to get the median. Quartiles come the same way, at heights n over 4 and 3n over 4. The gap between 23 and 21.5 is the cost of grouping: the table forgets where the ten values inside 20–30 sit.

# Box plots and honest graphs

Note:
This section draws the middle half of the data, flags outliers, and then turns to charts that mislead.

### The five-number summary {#five-number book=s-a-worked-example}

From the 30 sorted commute times:

- Minimum 5, maximum 70
- Median: mean of 15th and 16th values, $(21 + 22)/2 = 21.5$
- $Q_1$: the 8th value, 15. $Q_3$: the 23rd value, 30
- $\text{IQR} = 15$, fences at $-7.5$ and $52.5$

> [!QUESTION] Why the 8th and 23rd values?
> Each half holds 15 values, and their middle values are the 8th and the 23rd.

Note:
Step three of the worked example. Quartiles are the medians of the lower and upper halves of the sorted data. With an odd count, leave the middle value out of both halves. The fences sit 1.5 times the IQR, here 22.5 minutes, beyond each quartile. Anything outside a fence is flagged as an outlier: a value to check, not a value to delete.

### The box plot {#box-plot book=s-a-worked-example}

```text
   |------[======|========]-------|              o
   5     15    21.5      30       45             70
```

- Box from $Q_1 = 15$ to $Q_3 = 30$, line at the median
- Whiskers stop at 5 and at 45, the last values inside the fences
- The 70-minute trip is plotted on its own

Note:
Step four. The box holds the middle half of the class, 15 to 30 minutes. The upper whisker stops at 45, not 70, because 70 lies beyond the upper fence of 52.5. The longer right side hints at a slight right skew. Placing box plots side by side is the fastest way to compare groups on centre, spread, and outliers.

### Graphs that mislead {#misleading book=s-the-idea}

- An axis that starts far above zero
- Unequal class widths drawn with frequency as height
- A picture scaled in both directions: double the side, four times the area
- A three-dimensional pie whose front slices look bigger

> [!QUESTION] Is a truncated axis always dishonest?
> Not if it is marked with a clear break and the gap is the point. Without one, readers compare heights.

Note:
Give the truncated-axis example from the check-yourself questions: sales of 96,000 and 98,000 rupees on an axis starting at 95,000 show bars 1,000 and 3,000 high. The second bar looks three times the first, though sales differ by about 2%. The pictogram trick works the same way through area. Ask the room for a misleading chart they have seen in a news report or an annual report.

### Common mistakes {#mistakes book=s-common-mistakes}

- Frequency as height when widths differ
- Less-than ogive plotted at class marks
- Inclusive classes left uncorrected
- A whisker drawn out to an outlier
- A truncated axis read at face value

Note:
Every item on this list appeared earlier in the session, so use the slide as a recap. Ask the room to attach the example to each: the 40–80 class, the ogive plotted at boundaries, 19.5 and 29.5, the whisker stopping at 45, and the 95,000-rupee axis. The first one costs the most marks in exams, and it fools the most readers in print.

# Summary

Note:
We close with the key ideas, the formulas, a guide for choosing a chart, and where the next chapter picks up.

### Key ideas {#key-ideas}

- Organise first: a frequency table, with honest class boundaries
- Categories get bar and pie charts; numbers get histograms and ogives
- In a histogram, area shows frequency
- Ogives cross above the median at height $n/2$
- A box plot shows the middle half and flags outliers

Note:
These five lines are the chapter. If someone remembers only one, make it the third, because it is the one that separates a correct histogram from a misleading one. The fourth gives a quick median from a graph. The fifth leads straight into the next chapter, which computes the centre and spread that a box plot shows.

### Formulas to remember {#formulas-recap book=s-the-formulas-you-need}

| Quantity | Formula |
|---|---|
| Class mark | $(L + U)/2$ |
| Frequency density | $f/(U - L)$ |
| Sector angle | $(f/n) \times 360°$ |
| Median on an ogive | height $n/2$ |
| Outlier fences | $Q_1 - 1.5\,\text{IQR}$, $Q_3 + 1.5\,\text{IQR}$ |

Note:
Five formulas, all arithmetic. L and U are a class's lower and upper limits, f its frequency, and n the total. The quartiles on an ogive sit at heights n over 4 and 3n over 4, by the same logic as the median. The fences need the quartiles from the sorted raw data, or read off the ogive when only the table is available.

### Which chart, when {#which-chart}

A guide for the next dataset you need to draw.

```mermaid
flowchart TD
  Q["What kind of variable?"] -->|categorical| C["Bar chart, or pie for parts of a whole"]
  Q -->|numerical, small n| S["Stem-and-leaf or box plot"]
  Q -->|numerical, grouped| H["Histogram, with density if widths differ"]
  H --> O["Ogive to count values below a point"]
```

Note:
Walk through the branches with the survey. Transport is categorical, so it gets a bar chart, or a pie because the four groups make up the class. Thirty commute times are few enough for a stem-and-leaf plot or a box plot. A larger dataset gets grouped into a histogram, with frequency density whenever class widths differ, and an ogive answers "how many below this value".

### What's next {#whats-next book=s-stepping-up}

- At the undergraduate level, the less-than ogive becomes the **empirical distribution function**
- The histogram becomes a density estimate, and the class width becomes a trade-off
- The next chapter, **Summarising one variable**, asks which few numbers can stand in for the shape you have drawn

Note:
The ogive we drew by joining points becomes a step function that jumps by one over n at each data value, and the quartiles get exact definitions. The class width we chose by eye turns out to trade detail against noise. The next chapter keeps the same goal as today, describing one variable, but compresses the picture into the mean, median, standard deviation, and quartiles.
