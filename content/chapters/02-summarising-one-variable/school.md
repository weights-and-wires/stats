---
tier: school
minutes: 12
sources:
  - "12.pdf ch. 1"
  - "Weiss ch. 2-3"
questions:
  - q: "Twelve students' pocket-money data has a mean of ₹20 and a median of ₹13.5. What does the gap between them tell you about the shape of the data?"
    a: "A mean well above the median means the data is right-skewed: a small number of large values are pulling the mean upward while most of the data sits lower down. The median is not fooled by those large values, so it stays close to where most students actually are. The size of the gap is itself a rough signal of how strong the skew is."
  - q: "A dataset has $Q_1 = 10$ and $Q_3 = 16.5$. Find the IQR and the upper fence for outliers."
    a: "The IQR is $Q_3 - Q_1 = 16.5 - 10 = 6.5$. The upper fence is $Q_3 + 1.5 \\times \\text{IQR} = 16.5 + 1.5 \\times 6.5 = 16.5 + 9.75 = 26.25$. Any value above 26.25 counts as an outlier by the 1.5 IQR rule."
  - q: "Why do you square the deviations before averaging them to get the variance, instead of averaging the deviations themselves directly?"
    a: "The deviations from the mean always sum to zero, because the mean is defined as the balancing point of the data: the positive and negative deviations cancel exactly. Averaging them would always give zero, no matter how spread out the data is, so that average carries no information about spread. Squaring makes every deviation positive before you average, so spread in either direction adds up instead of cancelling."
  - q: "A class of 30 students has one absentee who is given a score of 0 while everyone else scores between 60 and 95. Which measure of centre should the teacher report as 'the typical score', and why?"
    a: "The median. The mean would be pulled down by the single 0, giving a number lower than almost every student who actually sat the test, which misrepresents the class. The median only asks which score sits in the middle of the sorted list, so one extreme value at either end cannot move it by more than a negligible amount."
---

Your school's reading club tracked how many pages each of 12 students read
during challenge week. The numbers come back: 8, 10, 10, 10, 12, 13, 14, 15,
16, 17, 18, and 97, because one student read almost an entire novel. Someone
asks, "so how did the class do?" You cannot read out 12 numbers and call
that an answer, so you need one or two that stand in for all twelve.

## The idea

A list of numbers becomes useful once you can say three things about it:
where it is centred, how spread out it is, and whether it leans to one side.

### Seeing the shape: frequency tables and histograms

Before computing anything, look at how the values are distributed. Group the
12 values into bins of width 10 and count how many fall in each:

| Pages read | Frequency |
|---|---|
| 5–15 | 7 |
| 15–25 | 4 |
| 25–95 | 0 |
| 95–105 | 1 |

Drawing a bar for each row gives a **histogram**: a tall block near the low
end, nothing in the middle, and one lonely bar far to the right. Most of the
class clusters narrowly, and one student sits far outside it. A histogram
whose longer stretch trails to the right, like this one, is **right-skewed**;
one trailing left is **left-skewed**; one balanced evenly around its centre
is **symmetric**.

### Three measures of centre

The **mean** is the familiar average: add every value and divide by how many
there are. Every value gets an equal vote, which is its strength and its
weakness — one unusually large or small value pulls it along too.

The **median** is the middle value once the data is sorted: with an odd
number of values it is the middle one, and with an even number it is the
average of the two middle ones. It does not care how large the largest value
is, only that it is the largest, which makes it resistant to a stray extreme
value in a way the mean is not.

The **mode** is the value that occurs most often, the only one of the three
that makes sense for data that is not numbers at all, such as favourite
subjects in a class survey.

Choosing between them is a judgement about shape. Symmetric data with no
stray extreme values makes the mean and median agree almost exactly, so the
mean is a fine default. Data with a skew or a stray extreme value, like the
reading-challenge numbers, makes the median the safer choice.

### Measuring spread: range, variance, and standard deviation

Centre alone hides how consistent the data is: two classes can share an
average score while one clusters within five marks of it and the other
spans zero to a hundred. You need a number for spread.

The **range** is the simplest: largest minus smallest, easy to compute and
easy to misread, since it depends on only two data points.

The **variance** measures the typical squared distance of a value from the
mean. Averaging the plain deviations would always give zero, since they
cancel around the mean by definition; squaring makes every one positive
first, so spread in either direction adds up instead of cancelling. The
**standard deviation** undoes the squaring with a square root, returning to
the original units: pages, not pages squared.

### Quartiles, the interquartile range, and the five-number summary

The median splits sorted data into a lower and an upper half. Splitting each
half again gives the **quartiles**: $Q_1$, the median of the lower half, and
$Q_3$, the median of the upper half. Together with the overall median, the
minimum, and the maximum, these five numbers form the **five-number
summary**, a description of the distribution that needs neither the mean
nor the variance.

The **interquartile range**, $\text{IQR} = Q_3 - Q_1$, measures the spread of
the middle half, once you trim away the most extreme quarter on each end.
Because it ignores the tails entirely, the IQR barely reacts to a stray
extreme value, unlike the range.

### Outliers and the 1.5 IQR rule

An **outlier** is a value that sits unusually far from the rest of the data.
"Unusually far" needs a rule: take the IQR, multiply it by 1.5, and mark off
a fence that distance below $Q_1$ and another above $Q_3$. Anything outside
those fences counts as an outlier — a flag to check, not a verdict that it
is wrong.

## The formulas you need

Write $n$ for the count of values and $x_1, \dots, x_n$ for the values.

The mean:

$$\bar x = \frac{1}{n}\sum_{i=1}^{n} x_i$$

The median: sort the data. With $n$ odd it is the middle value; with $n$
even it is the average of the two middle values.

The range:

$$\text{range} = \max(x_i) - \min(x_i)$$

The variance of the data, and the standard deviation as its square root:

$$s^2 = \frac{1}{n}\sum_{i=1}^{n} (x_i - \bar x)^2, \qquad s = \sqrt{s^2}$$

The interquartile range, once $Q_1$ and $Q_3$ are found as the medians of
the sorted data's lower and upper halves:

$$\text{IQR} = Q_3 - Q_1$$

The outlier fences:

$$Q_1 - 1.5 \times \text{IQR} \quad \text{and} \quad Q_3 + 1.5 \times \text{IQR}$$

## A worked example

Take the reading-challenge data, already sorted: 8, 10, 10, 10, 12, 13, 14,
15, 16, 17, 18, 97, with $n = 12$.

**Step 1. Centre.** The values sum to 240, so $\bar x = 240/12 = 20$ pages.
Averaging the 6th and 7th sorted values, 13 and 14, gives a median of 13.5
pages. The value 10 appears three times, more than any other, so the mode
is 10. Mean above median above mode is the signature of right-skewed data,
and here it comes entirely from one student's 97.

**Step 2. Remove the outlier and watch what happens.** Drop the 97; the
remaining 11 values sum to 143.

$$\bar x_{\text{no outlier}} = \frac{143}{11} = 13 \text{ pages}, \qquad
\text{median}_{\text{no outlier}} = 13 \text{ pages}$$

Removing one value out of twelve dropped the mean by seven pages, from 20 to
13, but dropped the median by only half a page, from 13.5 to 13: dropping
the largest value hardly changes which value sits in the middle.

**Step 3. Spread, with and without the outlier.** Squaring and summing the
deviations from the mean of 20 gives 6576, so

$$s^2 = \frac{6576}{12} = 548, \qquad s = \sqrt{548} \approx 23.4 \text{ pages}$$

The single value 97 contributes 5929 of that 6576 — over 90%. Squaring makes
a large deviation count far more than a small one, which is why one outlier
can dominate the variance. Without it, the 11 remaining deviations from
their mean of 13 sum, squared, to 108:

$$s^2_{\text{no outlier}} = \frac{108}{11} \approx 9.8, \qquad
s_{\text{no outlier}} \approx 3.1 \text{ pages}$$

The standard deviation fell from about 23.4 to about 3.1 pages, an eightfold
change caused by a single data point.

**Step 4. Quartiles and the outlier check.** The lower half, 8, 10, 10, 10,
12, 13, has median $Q_1 = 10$; the upper half, 14, 15, 16, 17, 18, 97, has
median $Q_3 = 16.5$. So $\text{IQR} = 6.5$, and the upper fence is $16.5 +
1.5 \times 6.5 = 26.25$. The value 97 sits far above it, confirming what the
histogram already showed. The five-number summary: minimum 8, $Q_1 = 10$,
median 13.5, $Q_3 = 16.5$, maximum 97.

**What it means.** Report the median, 13.5 pages, as typical, and flag the
97-page reader as outstanding rather than folding it into an average
nobody else comes close to.

## Common mistakes

- **Reporting the mean for skewed data with an outlier.** The mean of 20
  pages describes nobody in this class well. The median is the number worth
  reporting here.
- **Confusing the range with the interquartile range.** The range, 89, is
  dominated by the outlier; the IQR, 6.5, describes the consistent middle
  half instead.
- **Reporting variance instead of standard deviation.** Variance is in
  squared units — pages squared here. Take the square root before reporting
  a spread in the original units.
- **Treating "outlier" as a synonym for "mistake".** The 1.5 IQR rule flags a
  value as unusual, not as wrong; deleting a genuine observation without
  checking turns an honest summary into a misleading one.

## Stepping up

This tier treated the 12 numbers as a fixed list and computed their mean,
median, variance, and quartiles by direct arithmetic, without asking what
would happen with a different 12 students, or why dividing by $n$ suits data
you already hold in hand. The undergraduate tier reframes each number here
as an estimator of a matching population quantity, and shows the
natural-looking variance formula needs a small correction, dividing by
$n - 1$ rather than $n$, once used that way. It also replaces "the mean
moved a lot and the median barely moved" with a precise number, the
breakdown point, for how much bad data each measure tolerates before it
fails completely.
