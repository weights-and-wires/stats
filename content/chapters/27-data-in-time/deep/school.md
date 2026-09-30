---
tier: school
minutes: 15
sources:
  - title: "NCERT Statistics for Economics, class 11, chapter 8: Index numbers"
    url: "https://ncert.nic.in/textbook/pdf/kest107.pdf"
  - title: "NIST/SEMATECH e-Handbook of Statistical Methods, section 6.3.2: What are variables control charts?"
    url: "https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc32.htm"
  - title: "NIST/SEMATECH e-Handbook of Statistical Methods, section 6.3.2.1: Shewhart X-bar and R and S control charts"
    url: "https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc321.htm"
  - title: "NIST/SEMATECH e-Handbook of Statistical Methods, section 6.4: Introduction to time series analysis"
    url: "https://www.itl.nist.gov/div898/handbook/pmc/section4/pmc4.htm"
  - title: "Hyndman and Athanasopoulos, Forecasting: Principles and Practice (3rd ed.), section 3.3: Moving averages"
    url: "https://otexts.com/fpp3/moving-averages.html"
  - title: "Ministry of Statistics and Programme Implementation, Consumer Price Index"
    url: "https://mospi.gov.in/cpi"
---

The core tier built one control chart from five hours of fill volumes. This
page works three more examples from Bright Springs' records, one for each
tool in the chapter, and for each formula it asks the question a careful
student asks: why this formula, and not a simpler one? It ends with three
exercises and their answers.

## Fitting a trend line with coded years

Bright Springs' yearly sales, in thousands of bottles, are shown in the
following table. The last three columns are explained after it.

| Year | Sales $y$ | Coded year $t$ | $t \times y$ | $t^2$ |
|---|---|---|---|---|
| 2018 | 42 | $-3$ | $-126$ | 9 |
| 2019 | 45 | $-2$ | $-90$ | 4 |
| 2020 | 43 | $-1$ | $-43$ | 1 |
| 2021 | 49 | 0 | 0 | 0 |
| 2022 | 52 | 1 | 52 | 1 |
| 2023 | 54 | 2 | 108 | 4 |
| 2024 | 58 | 3 | 174 | 9 |
| Total | 343 | 0 | 75 | 28 |

You could fit $\hat Y_t = a + bt$ with $t$ running 2018, 2019, and so on, but
the arithmetic would be heavy and nothing would be gained. Instead, number the
years from the middle: the middle year, 2021, gets $t = 0$, the years before
it get $-1, -2, -3$, and the years after get $1, 2, 3$. This is called coding
the time variable.

Coding does not change the fitted line. It only moves where $t = 0$ sits. What
it buys is that $\sum t = 0$, and with that one fact the two least-squares
equations from the chapter on fitting a line collapse. The general formulas are
$b = \sum (t - \bar t)(y - \bar y) / \sum (t - \bar t)^2$ and
$a = \bar y - b \bar t$. When $\bar t = 0$, they become

$$b = \frac{\sum ty}{\sum t^2}, \qquad a = \bar y$$

**Step 1.** The mean sales figure is $\bar y = 343/7 = 49$, so $a = 49$.

**Step 2.** The slope is $b = 75/28 = 2.679$ thousand bottles per year.

**Step 3.** The trend line is $\hat Y_t = 49 + 2.679t$, with $t = 0$ in 2021.

**Step 4.** To forecast 2025, which is $t = 4$, compute
$\hat Y_4 = 49 + 2.679 \times 4 = 59.71$ thousand bottles.

The slope says sales grow by about 2,680 bottles a year on average. Check the
line against the data: 2020 sits at 43, below its trend value of
$49 - 2.679 = 46.3$. That dip is the irregular component, perhaps a bad
summer. A line fitted to seven points says nothing about next year's weather,
so a forecast of 59.71 is a statement about the trend, not a promise.

Why least squares and not a line drawn by eye? Two people drawing by eye get
two different lines, and neither can say which is right. Least squares gives
one answer that anyone can reproduce, and it is the line that makes the total
squared vertical miss as small as possible.

When the number of years is even, say six, there is no middle year. Code the
years as $-5, -3, -1, 1, 3, 5$ instead, which keeps $\sum t = 0$ and keeps the
codes whole numbers. Each unit of $t$ is then half a year, so the slope per
year is $2b$. Forgetting to double it is a classic examination error.

## Moving averages when the season has an even length

Quarterly sales, in thousands of bottles, for two years are shown in the
following table. Summer (quarter 2) is always the peak.

| Quarter | 2023 | 2024 |
|---|---|---|
| Q1 | 30 | 34 |
| Q2 | 52 | 58 |
| Q3 | 44 | 48 |
| Q4 | 26 | 30 |

The season repeats every four quarters, so the moving average must cover four
quarters. That is the whole reason the method works: every four-quarter window
holds exactly one of each quarter, so the summer high and the winter low are
both inside every average and cancel against each other.

To see why the length matters, try a three-quarter average instead. The
first six three-quarter averages are 42.0, 40.7, 34.7, 39.3, 46.7, and 45.3.
They still rise and fall with the seasons, because some windows hold the
summer quarter and some do not. A three-quarter average smooths a
three-period cycle, not a four-period one.

A four-quarter window has a problem of its own. The average of Q1 to Q4 of
2023 belongs to the midpoint of those four quarters, which falls between Q2
and Q3. No actual quarter sits there. The fix is to centre it: average two
neighbouring four-quarter averages, so the result lands on a real quarter.

**Step 1.** Compute the four-quarter moving totals: $30+52+44+26 = 152$, then
156, 162, 166, and 170.

**Step 2.** Add neighbouring totals in pairs and divide by 8, since each pair
covers eight quarter-values. The first centred value, which belongs to Q3 of
2023, is $(152 + 156)/8 = 38.5$.

**Step 3.** The rest are $(156+162)/8 = 39.75$ for Q4 2023, $(162+166)/8 = 41$
for Q1 2024, and $(166+170)/8 = 42$ for Q2 2024.

The trend runs 38.5, 39.75, 41, and 42, rising steadily by about a thousand
bottles a quarter. Subtracting the trend from each actual value shows the
season: Q3 2023 is $44 - 38.5 = 5.5$ above trend, Q4 2023 is $13.75$ below,
Q1 2024 is $7$ below, and Q2 2024 is $16$ above. With several years of data,
you average these deviations quarter by quarter to estimate a seasonal effect
for each quarter.

One price of any moving average is that it has no value at the ends. With
four-quarter centring, you lose two quarters at the start and two at the end.
The last few quarters, which matter most for decisions, are exactly where the
trend is missing.

## Why Laspeyres usually runs above Paasche

Bright Springs buys three inputs. The following table shows the prices and
quantities in 2020, the base year, and in 2024.

| Input | $p_0$ (2020) | $q_0$ (2020) | $p_1$ (2024) | $q_1$ (2024) |
|---|---|---|---|---|
| Plastic, per 10 kg | 100 | 50 | 150 | 40 |
| Caps, per 1,000 | 40 | 20 | 44 | 22 |
| Labels, per 1,000 | 20 | 30 | 22 | 33 |

Plastic rose by 50%, while caps and labels rose by only 10%. The company
responded by using less plastic, switching to lighter bottles, and buying more
of everything else.

**Step 1.** For Laspeyres, $\sum p_1 q_0 = 150(50) + 44(20) + 22(30) = 9040$
and $\sum p_0 q_0 = 5000 + 800 + 600 = 6400$. The index is
$9040/6400 \times 100 = 141.25$.

**Step 2.** For Paasche, $\sum p_1 q_1 = 150(40) + 44(22) + 22(33) = 7694$ and
$\sum p_0 q_1 = 4000 + 880 + 660 = 5540$. The index is
$7694/5540 \times 100 = 138.88$.

Laspeyres says input prices rose by 41.3%, and Paasche says 38.9%. Neither is
wrong. They answer different questions. Laspeyres asks what the 2020 shopping
list costs at 2024 prices, and that list is heavy in plastic, the input whose
price jumped most. Paasche asks the same question about the 2024 shopping list,
which holds less plastic because the company substituted away from it.

This pattern is general. Buyers tend to buy less of what has become relatively
expensive, so base-year weights overweight the goods whose prices rose most.
That is why Laspeyres tends to overstate the rise in the cost of living, and
Paasche tends to understate it. Irving Fisher proposed splitting the
difference with a geometric mean, which he called the ideal index:

$$P_{01}^{F} = \sqrt{P_{01}^{L} \times P_{01}^{P}} = \sqrt{141.25 \times 138.88} = 140.06$$

Why do national statistics offices build a consumer price index as a
fixed-basket, Laspeyres-type index? Because it needs quantities from only one
survey. A household
expenditure survey is expensive, so the basket is fixed from one survey and
priced every month. Paasche would need a fresh basket every period.

A common use of a price index is to deflate money into real terms. A
worker's monthly wage rose from ₹18,000 in 2020 to ₹22,500 in 2024, a rise of
25%. If the consumer price index for 2024, on base 2020 = 100, is 120, the
2024 wage is worth $22{,}500 \times 100/120 = 18{,}750$ in 2020 rupees. The
real rise is $18{,}750/18{,}000 - 1 = 4.2\%$, far smaller than the 25% on the
pay slip.

## Where the three-sigma limits come from

The core tier's chart used $A_2 = 0.729$ for subgroups of four and read it from
a table. The number is not magic, and knowing where it comes from tells you
what a signal means.

Start with what the chart is trying to do. When the process is in control,
each fill is roughly normally distributed around a mean $\mu$ with standard
deviation $\sigma$. From the chapter on sampling distributions, the mean of a
subgroup of $n$ fills then has standard deviation $\sigma/\sqrt n$. About
99.73% of a normal distribution lies within three standard deviations of its
mean, so the limits $\mu \pm 3\sigma/\sqrt n$ should almost never be crossed
by chance.

The chart does not know $\sigma$, so it estimates it. On a factory floor in
the 1920s, when Walter Shewhart designed these charts, computing a standard
deviation by hand every hour was impractical. A range, the largest value minus
the smallest, takes seconds. For normal data, the average range of a subgroup
of $n$ values is a fixed multiple of $\sigma$, called $d_2$. For $n = 4$,
$d_2 = 2.059$, so $\sigma$ is estimated by $\bar R/2.059$. Put this into the
three-sigma limits:

$$\bar{\bar x} \pm 3 \times \frac{\bar R/d_2}{\sqrt n} = \bar{\bar x} \pm \frac{3}{d_2\sqrt n}\bar R$$

The constant in front of $\bar R$ is $A_2 = 3/(2.059 \times 2) = 0.729$, the
value in the table. Every entry in the table comes from the same reasoning
applied to a different $n$.

Why three sigma and not two? Each point has a chance of about 0.0027 of falling
outside three-sigma limits when nothing is wrong, so a false alarm comes
roughly once in 370 subgroups. With two-sigma limits, the chance is about
0.0455, or a false alarm once in 22 subgroups. At one subgroup an hour, that
is a needless shutdown most days, and workers learn to ignore the chart.

Three-sigma limits are slow to notice a small shift, so charts add run rules.
One common rule flags eight points in a row on the same side of the centre
line. If the process is centred, each point is above or below with chance
one half, so eight in a row on one given side has chance $(1/2)^8 = 1/256$,
and on either side $1/128$. A sustained small drift makes such a run far more
likely.

The limits carry one more assumption, the one the undergraduate tier examines.
The false-alarm rate of 1 in 370 assumes each subgroup is independent of the
last. If the process wanders slowly, so that one hour's mean resembles the
previous hour's, the bottles inside one subgroup are closer to each other than
bottles an hour apart. The subgroup range then underestimates the real
spread, the limits come out too narrow, and the chart raises false alarms far
more often than once in 370 subgroups, often in bursts.

## Try it yourself

Work each exercise before reading its answer.

**Exercise 1.** A café's quarterly takings, in thousands of rupees, over two
years are 20, 28, 24, 16, 22, 32, 26, and 20. Compute the centred four-quarter
moving average for the third quarter of the first year.

**Exercise 2.** In 2020, rice cost ₹40 per kg and a family bought 10 kg a
month. Dal cost ₹100 per kg, and they bought 2 kg. In 2024, rice costs ₹50
and dal ₹130. Compute the Laspeyres price index for 2024 on base 2020.

**Exercise 3.** A tablet press takes subgroups of $n = 5$ tablets, weighed in
milligrams. Over 25 subgroups, $\bar{\bar x} = 250.0$ mg and $\bar R = 4.0$ mg.
With $A_2 = 0.577$, $D_3 = 0$, and $D_4 = 2.114$, find the control limits for
both charts.

**Answer 1.** The first two four-quarter totals are $20+28+24+16 = 88$ and
$28+24+16+22 = 90$. The centred average is $(88 + 90)/8 = 22.25$ thousand
rupees.

**Answer 2.** $\sum p_1 q_0 = 50(10) + 130(2) = 760$ and
$\sum p_0 q_0 = 40(10) + 100(2) = 600$, so the index is
$760/600 \times 100 = 126.7$. The family's fixed basket costs 26.7% more.

**Answer 3.** The X-bar chart limits are $250.0 \pm 0.577 \times 4.0$, which
gives an upper limit of 252.31 mg and a lower limit of 247.69 mg. The R chart
limits are $D_4\bar R = 8.456$ mg and $D_3 \bar R = 0$.

## Further reading

- [NCERT Statistics for Economics, class 11, chapter 8](https://ncert.nic.in/textbook/pdf/kest107.pdf)
  works through simple and weighted index numbers, the consumer price index,
  and deflating, with Indian data.
- [NIST/SEMATECH e-Handbook, section 6.3.2.1 on X-bar and R charts](https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc321.htm)
  shows how the mean range estimates $\sigma$ through $d_2$, and section 6.3.2
  lists the Western Electric run rules with their probabilities.
- [NIST/SEMATECH e-Handbook, section 6.4 on time series](https://www.itl.nist.gov/div898/handbook/pmc/section4/pmc4.htm)
  covers moving averages, trend, and seasonality with worked data sets.
- [Hyndman and Athanasopoulos, section 3.3](https://otexts.com/fpp3/moving-averages.html)
  explains centred moving averages of even order, with the $2 \times 4$
  average used here written as weights.
- [MoSPI's consumer price index page](https://mospi.gov.in/cpi) describes how
  India's official index is built and publishes the monthly figures.
