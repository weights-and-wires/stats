---
tier: school
minutes: 14
sources:
  - title: "NCERT Class 11 Mathematics, chapter 13: Statistics"
    url: "https://ncert.nic.in/textbook/pdf/kemh113.pdf"
  - title: "NCERT Class 10 Mathematics, chapter 13: Statistics (grouped mean, median, and mode)"
    url: "https://ncert.nic.in/textbook/pdf/jemh113.pdf"
  - title: "NCERT Class 11, Statistics for Economics, chapter 5: Measures of central tendency"
    url: "https://ncert.nic.in/textbook/pdf/kest105.pdf"
  - title: "OpenIntro Statistics, 4th edition, chapter 2: Summarizing data (free PDF and source)"
    url: "https://github.com/OpenIntroStat/openintro-statistics"
---

## Why these formulas and not others

The core tier gave you the mean, the median, and the variance. It is fair to
ask why these, and not some other recipe. Each one turns out to be the answer
to a precise question.

**The mean is the balance point.** The deviations from the mean always add up
to zero: $\sum_i (x_i - \bar x) = \sum_i x_i - n\bar x = 0$. If you put equal
weights on a ruler at the positions of your data, the ruler balances at
$\bar x$. That is why one heavy weight far out, like the 97-page reader, drags
the balance point a long way.

**The mean is the best single guess when big misses cost a lot.** Suppose you
must pick one number $c$ to stand for the whole list, and each miss costs the
square of its size. The total cost is $\sum_i (x_i - c)^2$. Differentiate with
respect to $c$ and set the result to zero:

$$\frac{d}{dc}\sum_{i=1}^{n}(x_i - c)^2 = -2\sum_{i=1}^{n}(x_i - c) = 0 \quad\Longrightarrow\quad c = \bar x$$

The second derivative is $2n$, which is positive, so this is a minimum. The
mean is the number that makes the total squared miss smallest.

**The median is the best single guess when each miss costs its plain size.**
Instead, let the cost be $\sum_i |x_i - c|$. Picture sliding $c$ a little to the
right. Every data point to the left of $c$ gets a little farther away, and every
point to the right gets a little closer. If more points lie to the right than to
the left, sliding right lowers the total, so you keep going. You stop when as
many points lie on each side, and that is the median. With an even number of
points, every $c$ between the two middle values balances the count, so all of
them give the same smallest cost, and the usual median, their average, is one
of them.

Try it on the list 1, 2, 9. At $c = 2$, the median, the squared cost is
$1 + 0 + 49 = 50$ and the absolute cost is $1 + 0 + 7 = 8$. At $c = 4$, the
mean, the squared cost is $9 + 4 + 25 = 38$ and the absolute cost is
$3 + 2 + 5 = 10$. Each summary wins on its own measure of cost. Squaring punishes
the far-away 9 heavily, so the mean moves towards it. The absolute cost does
not, so the median stays with the crowd.

**Why 1.5 in the outlier rule.** The number is a choice made by the
statistician John Tukey, not a law. With 1.5, the fences for bell-shaped data
land about 2.7 standard deviations from the centre, and fewer than 1 value in
100 gets flagged. Flagging more than that in a real dataset is
a hint that its tails are heavier than a bell shape, or that something went
wrong in collection.

## A second worked example: marks in a frequency table

A class of 50 students took a test out of 50. The teacher reports only the
following frequency table:

| Marks | 0–10 | 10–20 | 20–30 | 30–40 | 40–50 |
|---|---|---|---|---|---|
| Students $f$ | 4 | 8 | 15 | 14 | 9 |

When data comes grouped like this, you treat every value in a class as sitting
at the class midpoint $x$. To keep the arithmetic small, use the step-deviation
method: pick an assumed mean $a = 25$, the middle midpoint, divide by the class
width $h = 10$, and work with $u = (x - a)/h$. The following table sets out the
working:

| Midpoint $x$ | $f$ | $u$ | $fu$ | $fu^2$ |
|---|---|---|---|---|
| 5 | 4 | $-2$ | $-8$ | 16 |
| 15 | 8 | $-1$ | $-8$ | 8 |
| 25 | 15 | 0 | 0 | 0 |
| 35 | 14 | 1 | 14 | 14 |
| 45 | 9 | 2 | 18 | 36 |
| Total | 50 | | 16 | 74 |

**Step 1. Mean.**

$$\bar x = a + h\cdot\frac{\sum fu}{N} = 25 + 10 \times \frac{16}{50} = 28.2 \text{ marks}$$

**Step 2. Variance and standard deviation.** Shifting every value by $a$ does
not change the spread, and dividing by $h$ divides the variance by $h^2$. The
NCERT books write $\sigma$ for this quantity. This book keeps $\sigma$ for a
population and writes $s$ for the data in hand, as the core tier does, so

$$s^2 = h^2\left[\frac{\sum fu^2}{N} - \left(\frac{\sum fu}{N}\right)^2\right] = 100\left[1.48 - 0.1024\right] = 137.76, \qquad s \approx 11.74 \text{ marks}$$

**Step 3. Median.** Half of 50 is 25. The running totals of students are 4, 12,
27, 41, and 50, so the 25th student falls in the class 20–30. That class starts
at $l = 20$, has $f = 15$ students, and has $cf = 12$ students before it. The
median formula assumes the 15 students are spread evenly across the class:

$$\text{median} = l + \frac{N/2 - cf}{f}\times h = 20 + \frac{25 - 12}{15}\times 10 \approx 28.67 \text{ marks}$$

**Step 4. Mode.** The modal class is 20–30, with $f_1 = 15$. The classes on
either side have $f_0 = 8$ and $f_2 = 14$:

$$\text{mode} = l + \frac{f_1 - f_0}{2f_1 - f_0 - f_2}\times h = 20 + \frac{7}{8}\times 10 = 28.75 \text{ marks}$$

**Step 5. Read the shape.** Mean 28.2, median 28.67, mode 28.75. The mean sits a
little below the other two, the mirror image of the reading-challenge data, so
the marks lean slightly left: a tail of low scorers pulls the mean down. The
gap is small, so the skew is mild. The coefficient of variation,
$s/\bar x \times 100 = 11.74/28.2 \times 100 \approx 41.6\%$, says the
standard deviation is about two-fifths of the mean.

## A third worked example: which batter is more consistent?

A selector compares two batters over their last 10 innings. The runs they
scored are as follows:

- Batter A: 45, 12, 78, 5, 60, 33, 90, 8, 51, 18.
- Batter B: 38, 42, 30, 45, 35, 40, 28, 44, 36, 32.

**Step 1. Centre.** A scored 400 runs, a mean of 40. B scored 370, a mean of 37.
Sorted, A's middle two innings are 33 and 45, a median of 39. B's are 36 and 38,
a median of 37. On average A scores slightly more.

**Step 2. Spread.** For B, the deviations from 37 are 1, 5, $-7$, 8, $-2$, 3,
$-9$, 7, $-1$, and $-5$. Their squares add to 308, so $s^2 = 30.8$ and
$s \approx 5.55$ runs. For A, the squared deviations from 40 add to 8,056,
so $s^2 = 805.6$ and $s \approx 28.38$ runs.

**Step 3. Compare with the coefficient of variation.** A standard deviation is
in runs, so a batter who scores more tends to have a bigger one. Dividing by
the mean removes that effect:

$$\text{CV}_A = \frac{28.38}{40}\times 100 \approx 71\%, \qquad \text{CV}_B = \frac{5.55}{37}\times 100 \approx 15\%$$

**What it means.** A scores a little more on average and is far less
predictable: some huge innings, some failures. B almost always makes 30 to 45.
Which one to pick is a cricket decision, not a statistics one. A side that
needs a steady innings to anchor a chase wants B. A side that needs a chance of
a match-winning 90 might take A. The summaries do not choose for you. They make
the trade-off visible.

## Five confusions, untangled

- **The mean of two means is not the combined mean.** Section A has 30 students
  with mean 62, and section B has 20 with mean 72. The combined mean is
  $(30 \times 62 + 20 \times 72)/50 = 66$, not 67. Weight each mean by its group
  size.
- **The two standard deviation keys on a calculator differ.** Many calculators
  show $\sigma_n$, which divides by $n$ as this tier does, and $\sigma_{n-1}$,
  which divides by $n - 1$. For a list you treat as the whole dataset, use
  $\sigma_n$. The undergraduate tier explains when and why $n - 1$ is the right
  choice. For large $n$ the two differ very little.
- **Mean equal to median does not prove symmetry.** The list 1, 3, 3, 4, 4 has
  mean 3 and median 3, yet it is lopsided: one value sits 2 below the centre,
  and two sit 1 above. Equal mean and median is a hint of symmetry, not a proof.
  Look at the histogram.
- **Adding a constant moves the centre but not the spread.** If every student
  gets 5 bonus marks, the mean and median rise by 5 and the standard deviation
  and IQR stay the same. If every mark is multiplied by 1.2, to convert a test
  out of 50 into one out of 60, the mean, median, standard deviation, and IQR
  all multiply by 1.2, and the variance multiplies by $1.2^2 = 1.44$.
- **A grouped median is an estimate.** The formula assumes the students in the
  median class are spread evenly across it. The true median of the raw marks
  could be anywhere in that class. Report it with that in mind.

## Try it yourself

Ten students record their daily screen time in hours: 2.5, 3, 3, 3.5, 4, 4, 4.5,
5, 5.5, and 11.

1. Find the mean, the median, and the standard deviation, dividing by $n$.
2. Find $Q_1$, $Q_3$, the IQR, and the outlier fences, using the medians of the
   lower and upper halves.
3. Which values are outliers? Recompute the mean, median, and standard
   deviation without them.
4. Which single number would you report as a typical student's screen time?

Work it through before you read on.

**Answers.**

1. The values add to 46, so $\bar x = 4.6$ hours. The 5th and 6th values are
   both 4, so the median is 4 hours. The squared deviations from 4.6 add to 53.4,
   so $s^2 = 5.34$ and $s \approx 2.31$ hours.
2. The lower half is 2.5, 3, 3, 3.5, 4, so $Q_1 = 3$. The upper half is 4, 4.5,
   5, 5.5, 11, so $Q_3 = 5$. The IQR is 2, and the fences are
   $3 - 1.5 \times 2 = 0$ and $5 + 1.5 \times 2 = 8$.
3. Only 11 lies outside the fences. Without it, the mean is $35/9 \approx 3.89$
   hours, the median is still 4 hours, and the standard deviation falls to about
   0.94 hours.
4. The median, 4 hours. It is the same with or without the 11, and the 11 is
   worth reporting separately, since one student using a screen for 11 hours a
   day is a finding in itself.

## Where this is used: incomes and prices

**Incomes are reported as medians.** Picture a village of ten households. Nine
earn ₹15,000 a month and one earns ₹5,00,000. The mean income is ₹63,500 a
month, which is more than four times what any of the nine earns. The median is
₹15,000, which describes nine households out of ten exactly. Income data is
right-skewed in every country, because a few very high earners stretch the
upper tail, so surveys of household income and wealth usually headline the
median. When someone quotes an average income, ask which average.

**Price indices are weighted means.** A consumer price index tracks how the
cost of living changes. It is a weighted mean of the price changes of many
items, with each item's weight set by its share of a typical household's
spending. In a made-up example with three groups, suppose food takes 50% of the
budget and its prices rise 8%, fuel takes 10% and rises 2%, and everything else
takes 40% and rises 4%. The index rises by
$0.5 \times 8 + 0.1 \times 2 + 0.4 \times 4 = 5.8\%$. An unweighted mean of 8, 2,
and 4 would say 4.7%, and it would describe nobody's budget, because it treats
fuel as a third of spending.

## Further reading

- [NCERT Class 11 Mathematics, chapter 13](https://ncert.nic.in/textbook/pdf/kemh113.pdf).
  Mean deviation, variance, and standard deviation for ungrouped and grouped
  data, including the step-deviation method used in the second worked
  example.
- [NCERT Class 10 Mathematics, chapter 13](https://ncert.nic.in/textbook/pdf/jemh113.pdf).
  The grouped mean, median, and mode formulas used in the second worked
  example, with many practice tables.
- [NCERT Class 11, *Statistics for Economics*, chapter 5](https://ncert.nic.in/textbook/pdf/kest105.pdf).
  Mean, median, and mode with economic examples, plus quartiles and
  percentiles as positional measures.
- [OpenIntro Statistics, chapter 2](https://github.com/OpenIntroStat/openintro-statistics).
  A free textbook chapter on summarising numerical data, with histograms, box
  plots, and robust statistics.
