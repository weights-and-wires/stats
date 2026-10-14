---
tier: school
minutes: 15
sources:
  - "NCERT Mathematics XI ch. 13"
  - "NCERT Statistics for Economics XI ch. 5"
  - "Weiss ch. 3"
questions:
  - q: "When you compute a mean from a grouped frequency table, what assumption do you make about the values inside each class, and why is the answer only approximate?"
    a: "You assume every value in a class sits at the class midpoint, so a class from 20 to 40 minutes with frequency 9 counts as nine values of 30. The real values could all sit near 21 or all near 39, and the table cannot tell you which. When values spread fairly evenly through each class, the errors above and below the midpoint roughly cancel and the grouped mean lands close to the true mean. It is an estimate of the raw-data mean, not the raw-data mean itself."
  - q: "Every student in section A adds 10 minutes to their homework time. The old mean was 54 minutes and the old standard deviation 24 minutes. Find the new mean, the new standard deviation, and the new coefficient of variation."
    a: "Adding a constant is a change of origin. It moves every measure of centre by that constant and leaves every measure of spread alone. The new mean is $54 + 10 = 64$ minutes and the standard deviation stays 24 minutes. The coefficient of variation does change, because its denominator moved: $24/64 \\times 100 = 37.5\\%$, down from $44.4\\%$."
  - q: "Section A has mean 54 minutes and standard deviation 24 minutes. Section B has mean 62 minutes and standard deviation 16 minutes. Which section is more consistent, and why is the coefficient of variation the right tool here?"
    a: "Section A's coefficient of variation is $24/54 \\times 100 \\approx 44.4\\%$ and section B's is $16/62 \\times 100 \\approx 25.8\\%$. The lower value means more consistent, so section B is more consistent. The coefficient of variation measures spread as a share of the mean, so it compares groups whose averages differ. Here both measures agree, but when one group has both a larger mean and a larger standard deviation, only the coefficient of variation settles which is steadier."
  - q: "In the homework table, 29 of the 50 students spent under 60 minutes. What is the percentile rank of 60 minutes, and what does it mean?"
    a: "The percentile rank is the percentage of values below the given value: $29/50 \\times 100 = 58$. So 60 minutes has a percentile rank of 58, which means 58% of the students spent less time than that on homework. Equivalently, 60 minutes is the 58th percentile of this distribution."
  - q: "Why is the standard deviation of two groups combined not the average of their two standard deviations?"
    a: "The combined spread has two sources. One is the spread inside each group, which the separate standard deviations measure. The other is the gap between the two group means, since values from the higher group sit above the combined mean and values from the lower group sit below it. The combined variance formula adds the squared distance from each group mean to the combined mean, $d_i^2$, to each group's variance before averaging. Averaging the standard deviations ignores that second source, so it understates the spread whenever the group means differ."
---

A school survey asks 50 students in section A how long they spent on
homework yesterday. The report you are handed does not list 50 numbers. It
says 5 students spent under 20 minutes, 9 spent 20 to 40, 15 spent 40 to 60,
13 spent 60 to 80, and 8 spent 80 to 100. The teacher wants the average,
the spread, and a comparison with section B, from the counts alone.

## The idea

Each row is a **class**, an interval such as 40–60 minutes, with a
**frequency** $f$. The frequencies total $N = 50$. A boundary value such as
60 belongs to the class it starts, so 40–60 means 40 up to, but not
including, 60.

### One honest assumption

Grouping throws away where each value sits inside its class, so you must
put the values somewhere. For sums, treat every value in a class as sitting
at the class **midpoint** $x$, so 15 students in 40–60 count as fifteen 50s.
For positions, treat the values as spread evenly across the class. Every
formula here rests on one of these two choices, so the answers estimate what
the raw list would give. They are close when values fill each class fairly
evenly.

### The mean, three ways

The **direct method** computes $\sum fx / N$. Two shortcuts shrink the
arithmetic. The **assumed-mean method** picks a convenient central midpoint
$A$ and works with $d = x - A$. The **step-deviation method** also divides by
the class width $h$, giving small whole numbers $u = (x - A)/h$ such as
$-2, -1, 0, 1, 2$. All three give exactly the same mean.

### Shifting and rescaling

The shortcuts rest on two rules. Subtracting $A$ from every value is a
**change of origin**: every measure of centre (mean, median, mode,
quartiles) moves by $A$, and every measure of spread stays the same.
Dividing every value by $h$ is a **change of scale**: centres and spreads
are all divided by $h$, and the variance by $h^2$. So you compute with $u$,
then multiply by $h$ and add $A$ back for centres, and multiply by $h$ alone
for spreads.

### Median, quartiles, deciles, and percentiles

Add the frequencies down the table to get the **cumulative frequency**
$cf$: 5, 14, 29, 42, 50. The median has $N/2 = 25$ values below it. Since
14 students lie below 40 and 29 below 60, it falls in 40–60. You need
$25 - 14 = 11$ of that class's 15 students, so the median sits $11/15$ of
the way across the class. This is **interpolation**.

The same recipe finds any position: $Q_1$ has $N/4$ values below it, $Q_3$
has $3N/4$, the $k$th **decile** $D_k$ has $kN/10$, and the $k$th
**percentile** $P_k$ has $kN/100$. The reverse question is the **percentile
rank** of a value: the percentage of the data below it.

### The mode

You know the **modal class**, the one with the largest frequency, but not
the most common single value. The mode formula places it inside the modal
class, pulled toward the heavier neighbouring class.

### Measures of spread from a table

The **range** is the top class's upper limit minus the bottom class's lower
limit. The **quartile deviation** is half the interquartile range.
The **mean deviation** averages the distances $|x - a|$ from a centre $a$,
the mean or the median, without squaring them. The **standard deviation**
keeps its meaning from the [last chapter](/book/02-summarising-one-variable),
and a shortcut computes it from the $u$ values.

### Comparing consistency

A standard deviation of 24 minutes is large when the mean is 54 and small
when the mean is 240. The **coefficient of variation** (CV) expresses spread
as a percentage of the mean, so it compares groups with different averages
or units. The smaller CV marks the more consistent group. Use it only for
positive data.

### Combining two groups

Section B reports only its size, mean, and standard deviation. The combined
mean weights each group's mean by its size. That is a **weighted mean**,
$\sum wx / \sum w$, with the group sizes as weights $w$. The combined variance adds the
spread within each group to the gap between each group's mean and the
combined mean.

## The formulas you need

The mean by the step-deviation method:

$$\bar x = A + h \times \frac{\sum f u}{N}, \qquad u = \frac{x - A}{h}$$

Here $x$ is a class midpoint, $f$ its frequency, $N = \sum f$, $A$ the
assumed mean, and $h$ the class width.

Any position by interpolation:

$$\text{value} = l + \frac{t - cf}{f} \times h$$

Here $t$ is $N/2$ for the median, $N/4$ for $Q_1$, $3N/4$ for $Q_3$, $kN/10$
for $D_k$, and $kN/100$ for $P_k$. The class containing the $t$th value has
lower limit $l$ and frequency $f$, and $cf$ is the cumulative frequency of
the class before it.

The mode:

$$\text{mode} = l + \frac{f_1 - f_0}{2f_1 - f_0 - f_2} \times h$$

Here $l$ is the lower limit of the modal class, $f_1$ its frequency, and
$f_0$ and $f_2$ the frequencies of the classes before and after it, with 0
for a class that does not exist.

The standard deviation by the shortcut method:

$$s = h \sqrt{\frac{\sum f u^2}{N} - \left(\frac{\sum f u}{N}\right)^2}$$

This divides by $N$, as the last chapter did.

Quartile deviation and its coefficient, mean deviation about a centre $a$,
and the coefficient of variation:

$$\text{QD} = \frac{Q_3 - Q_1}{2}, \quad \frac{Q_3 - Q_1}{Q_3 + Q_1}, \quad \text{MD}(a) = \frac{\sum f\,|x - a|}{N}, \quad \text{CV} = \frac{s}{\bar x} \times 100$$

Combined mean and standard deviation of groups of sizes $n_1, n_2$ with
means $\bar x_1, \bar x_2$ and standard deviations $s_1, s_2$:

$$\bar x = \frac{n_1 \bar x_1 + n_2 \bar x_2}{n_1 + n_2}, \qquad s^2 = \frac{n_1(s_1^2 + d_1^2) + n_2(s_2^2 + d_2^2)}{n_1 + n_2}$$

Here $d_1 = \bar x_1 - \bar x$ and $d_2 = \bar x_2 - \bar x$.

## A worked example

Take section A's table, with $A = 50$ and $h = 20$:

| Minutes | $f$ | $x$ | $u$ | $fu$ | $fu^2$ | $cf$ |
|---|---|---|---|---|---|---|
| 0–20 | 5 | 10 | $-2$ | $-10$ | 20 | 5 |
| 20–40 | 9 | 30 | $-1$ | $-9$ | 9 | 14 |
| 40–60 | 15 | 50 | 0 | 0 | 0 | 29 |
| 60–80 | 13 | 70 | 1 | 13 | 13 | 42 |
| 80–100 | 8 | 90 | 2 | 16 | 32 | 50 |
| Total | 50 | | | 10 | 74 | |

**Step 1. Mean.** $\bar x = 50 + 20 \times 10/50 = 50 + 4 = 54$ minutes.

**Step 2. Standard deviation.**
$s = 20\sqrt{74/50 - (10/50)^2} = 20\sqrt{1.48 - 0.04} = 20 \times 1.2 = 24$
minutes.

**Step 3. Median and mode.** The 25th value lies in 40–60, so
$\text{median} = 40 + (25 - 14)/15 \times 20 \approx 54.67$ minutes. The
modal class is also 40–60, with $f_0 = 9$ and $f_2 = 13$:
$\text{mode} = 40 + (15 - 9)/(30 - 9 - 13) \times 20 = 40 + 15 = 55$
minutes. Mean, median, and mode nearly agree, so the distribution is close
to symmetric.

**Step 4. Quartiles and quartile deviation.** $N/4 = 12.5$ lies in 20–40,
so $Q_1 = 20 + (12.5 - 5)/9 \times 20 \approx 36.67$. $3N/4 = 37.5$ lies in
60–80, so $Q_3 = 60 + (37.5 - 29)/13 \times 20 \approx 73.08$. Then
$\text{QD} \approx 18.21$ minutes, and its coefficient is
$36.41/109.74 \approx 0.33$.

**Step 5. Mean deviation about the mean.** The distances from 54 are 44, 24,
4, 16, and 36. Weighted by frequency they sum to
$220 + 216 + 60 + 208 + 288 = 992$, so $\text{MD}(\bar x) = 992/50 = 19.84$
minutes.

**Step 6. Percentiles.** $P_{90}$ needs 45 values below it, which lands in
80–100: $P_{90} = 80 + (45 - 42)/8 \times 20 = 87.5$ minutes. Since 29
students spent under 60 minutes, the percentile rank of 60 minutes is
$29/50 \times 100 = 58$.

**Step 7. Compare and combine.** Section B has 30 students, mean 62, and
standard deviation 16. The CVs are $24/54 \times 100 \approx 44.4\%$ for A
and $16/62 \times 100 \approx 25.8\%$ for B. The combined mean is
$(50 \times 54 + 30 \times 62)/80 = 4560/80 = 57$ minutes, so $d_1 = -3$
and $d_2 = 5$. Then

$$s^2 = \frac{50(576 + 9) + 30(256 + 25)}{80} = \frac{37680}{80} = 471, \qquad s \approx 21.70$$

**What it means.** Section B works longer and far more consistently, and
the 80 students together average 57 minutes, give or take about 21.7.

## Common mistakes

- **Using class limits instead of midpoints.** Multiplying 15 by 40 rather
  than 50 drags the mean down by half a class width.
- **Taking $cf$ of the median class itself.** The $cf$ in the formula
  belongs to the class before. Using 29 instead of 14 puts the median below
  40, outside its own class.
- **Forgetting to multiply by $h$.** Shifting back by $A$ without scaling
  by $h$ gives a mean of $50.2$ instead of 54.
- **Comparing consistency by standard deviation alone.** Groups with
  different means need the CV.
- **Averaging two standard deviations to combine groups.** The mean of 24
  and 16 is 20, but the combined standard deviation is about 21.7, because
  the gap between the group means adds spread.

## Stepping up

This chapter is written at the school level only. The undergraduate tier of
[Summarising one variable](/book/02-summarising-one-variable) picks up two
things left out here. It treats each summary as an estimate of a population
quantity, which is why the sample variance divides by $n - 1$ rather than
$n$. It also measures how far one extreme value can move each summary. The
midpoint assumption is a third gap: grouping adds a small, predictable error
to the variance, which later courses correct when classes are wide.
