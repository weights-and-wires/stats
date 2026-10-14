---
tier: school
minutes: 16
sources:
  - "NCERT Statistics for Economics XI ch. 7"
  - "CBSE Applied Mathematics XII, unit 6"
  - "ISC Mathematics XI, section C"
questions:
  - q: "A basket holds rice at ₹40 a kilogram and cooking gas at ₹800 a cylinder. Rice rises to ₹50 and gas to ₹1,000. Why does a simple aggregative price index mostly measure the change in the price of gas?"
    a: "A simple aggregative index divides the sum of current prices by the sum of base prices. Rice adds 40 to the base sum and gas adds 800, so gas makes up most of both sums, and any change in its price dominates the ratio. The index depends on the units the prices are quoted in: quote rice per 20 kilograms instead and the answer changes. An average of price relatives, or a weighted index, avoids this, because each item enters as a percentage change rather than as a rupee amount."
  - q: "Why is Fisher's index called ideal, and where does it always lie relative to the Laspeyres and Paasche indices?"
    a: "Fisher's index is the geometric mean of the Laspeyres and Paasche indices, $\\sqrt{L \\times P}$. The geometric mean of two positive numbers always lies between them, so Fisher's index lies between Laspeyres and Paasche, or equals both when they agree. It is called ideal because it uses both periods' quantities, so it favours neither, and because it passes two consistency tests that Laspeyres and Paasche fail, which the undergraduate tier states."
  - q: "A worker's monthly wage rose from ₹15,000 in 2020 to ₹18,000 in 2024. Over the same years the consumer price index for workers like them rose from 100 to 128. Did the worker become better off?"
    a: "Divide the 2024 wage by the 2024 index and multiply by 100: $18{,}000 / 128 \\times 100 \\approx ₹14{,}063$ in 2020 rupees. The real wage fell from ₹15,000 to about ₹14,063, so the worker can buy about 6% less than in 2020. The money wage rose by 20%, but prices rose by 28%, so the rise in money did not keep up with the rise in prices."
  - q: "Why does a four-yearly moving average need a second step, called centring, that a three-yearly moving average does not?"
    a: "The average of four consecutive years sits halfway between the second and third of them, so it belongs to no single year in the table. Taking the mean of two neighbouring four-yearly averages moves the result back onto a year. A three-yearly average already sits on its middle year, so no centring is needed for an odd order."
---

Your family's grocery bill was ₹3,850 a month in 2020 and ₹4,720 in 2024.
Did prices rise by 23%? Not necessarily, because your family also changed
what it bought: less rice, more milk, fewer vegetables once they got
expensive. Part of the change is prices and part is the shopping list. An
index number separates the two, and the consumer price index does it for the
whole country.

## The idea

### One price, then many

An **index number** compares a quantity in a **current period** with the same
quantity in a **base period**, with the base set to 100. The simplest is a
**price relative**: the current price of one item as a percentage of its base
price. If rice cost ₹40 a kilogram in 2020 and ₹50 in 2024, its price
relative is $50/40 \times 100 = 125$, a rise of 25%.

A household buys many items. Two unweighted ways to combine them come
first:

- The **simple aggregative index** divides the sum of current prices by the
  sum of base prices. It depends on units: an item at ₹800 swamps one at ₹40.
- The **simple average of price relatives** counts every item equally, so it
  treats salt and rent as equally important.

Neither knows how much of each item a household buys, so official indices
use weights.

### Weighted indices

[Data in time](/book/27-data-in-time) weighted prices by base-year
quantities $q_0$ (**Laspeyres**) or current quantities $q_1$ (**Paasche**).
When people buy less of what got dearer, Laspeyres tends to overstate the
rise and Paasche to understate it. **Fisher's ideal index**, their geometric
mean, always lies between them. The **Marshall–Edgeworth index** weights by
$q_0 + q_1$.

Swap $p$ and $q$ in any formula and you get a **quantity index**, which holds
prices fixed and measures how much more is bought. India's index of
industrial production is one.

### The CPI and the WPI

The **consumer price index** (CPI) measures the prices households pay. A
household survey finds what a typical household buys, and each group of
items, such as food, fuel, or housing, gets its share of spending as a
weight. Prices are collected from markets every month, and the group price
relatives are averaged with those weights. India publishes separate CPIs for
rural and urban households, industrial workers, and agricultural labourers,
because their baskets differ. The **wholesale price index** (WPI) tracks bulk
prices between businesses, so it leaves out services such as school fees.

The CPI's main use is **deflating**: dividing a money amount by the CPI and
multiplying by 100 gives its **real** value in base-year rupees, which shows
what it can buy. Pay agreements use the CPI to set dearness allowance.

Every index must choose a normal base year, its items, markets, and formula,
and must cope with new goods and changing quality. When an office moves an
index to a newer base year, **base shifting** divides every value by the new
base year's value and multiplies by 100, so a series reading 125 and 150
becomes 100 and 120 on the first of those years.

### Reading a trend

The chapter on data in time smoothed a series with an odd-order moving
average. The following table shows a company's sales, in lakh rupees.

| Year | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| Sales | 30 | 34 | 33 | 38 | 41 | 40 | 45 | 48 |

A **four-yearly** average needs one more step. The mean of 2017 to 2020,
$135/4 = 33.75$, sits between 2018 and 2019. The next, $146/4 = 36.5$, sits
between 2019 and 2020. **Centring** averages the pair: $35.125$ belongs to
2019. Continuing gives 37.25, 39.5, and 42.25 for 2020 to 2022.

A **least-squares trend line** can be extended into the future. Code the
years so they sum to zero: with eight years, $x = -7, -5, \dots, 7$, where
one step of $x$ is half a year. Then $\sum y = 309$, $\sum xy = 205$, and
$\sum x^2 = 168$, so $a = 309/8 = 38.625$ and $b = 205/168 \approx 1.220$
per half-year, or about 2.44 lakh a year. For 2025, $x = 9$, and the trend
forecast is $38.625 + 1.220 \times 9 \approx 49.6$ lakh.

## The formulas you need

Six formulas cover the chapter, with Laspeyres $L$ and Paasche $P$ as in the
previous chapter. In each, $p_0$ and $p_1$ are an item's base and current
prices, $q_0$ and $q_1$ its base and current quantities, and a sum runs over
the items.

The **simple aggregative price index**, the ratio of summed prices:

$$P_{01} = \frac{\sum p_1}{\sum p_0} \times 100$$

**Fisher's ideal index**, the geometric mean of Laspeyres and Paasche:

$$P_{01}^{F} = \sqrt{L \times P} = \sqrt{\frac{\sum p_1 q_0}{\sum p_0 q_0} \times \frac{\sum p_1 q_1}{\sum p_0 q_1}} \times 100$$

The **Marshall–Edgeworth index**, which weights prices by the total quantity
over both periods:

$$P_{01}^{ME} = \frac{\sum p_1 (q_0 + q_1)}{\sum p_0 (q_0 + q_1)} \times 100$$

The **real value** of a money amount, in base-year rupees, where the CPI is
the consumer price index for the current year:

$$\text{real value} = \frac{\text{money value}}{\text{CPI}} \times 100$$

The **centred four-yearly moving average** for year $t$, where $Y_t$ is the
value in year $t$:

$$M_t = \frac{Y_{t-2} + 2Y_{t-1} + 2Y_t + 2Y_{t+1} + Y_{t+2}}{8}$$

The **least-squares trend** with coded time $x$ chosen so that $\sum x = 0$,
with $n$ observations:

$$\hat Y = a + bx, \qquad a = \frac{\sum y}{n}, \qquad b = \frac{\sum xy}{\sum x^2}$$

## A worked example

The following table shows a family's monthly basket in 2020 (base) and 2024
(current), with prices in rupees.

| Item | $p_0$ | $q_0$ | $p_1$ | $q_1$ |
|---|---|---|---|---|
| Rice (kg) | 40 | 20 | 50 | 18 |
| Milk (litre) | 50 | 30 | 60 | 32 |
| Cooking gas (cylinder) | 800 | 1 | 1000 | 1 |
| Vegetables (kg) | 30 | 25 | 45 | 20 |

**Step 1.** Compute the four products for each item.

| Item | $p_0 q_0$ | $p_1 q_0$ | $p_0 q_1$ | $p_1 q_1$ |
|---|---|---|---|---|
| Rice | 800 | 1000 | 720 | 900 |
| Milk | 1500 | 1800 | 1600 | 1920 |
| Cooking gas | 800 | 1000 | 800 | 1000 |
| Vegetables | 750 | 1125 | 600 | 900 |
| Total | 3850 | 4925 | 3720 | 4720 |

**Step 2.** Laspeyres and Paasche.

$$L = \frac{4925}{3850} \times 100 \approx 127.92, \qquad P = \frac{4720}{3720} \times 100 \approx 126.88$$

**Step 3.** Fisher's index.

$$P^F = \sqrt{127.92 \times 126.88} \approx 127.40$$

**Step 4.** Marshall–Edgeworth. The summed quantities are 38, 62, 2, and 45,
so $\sum p_1(q_0 + q_1) = 4925 + 4720 = 9645$ and
$\sum p_0(q_0 + q_1) = 3850 + 3720 = 7570$.

$$P^{ME} = \frac{9645}{7570} \times 100 \approx 127.41$$

**Step 5.** Compare the unweighted indices. The simple aggregative index,
$1155/920 \times 100 \approx 125.54$, is held down by gas, the largest price.
The average of the relatives 125, 120, 125, and 150 is 130.0, pulled up by
vegetables, a small part of the bill.

**Step 6.** Deflate a wage. The family's earner was paid ₹15,000 a month in
2020 and ₹18,000 in 2024. Using the Laspeyres index as the family's CPI, the
real wage in 2024 is $18{,}000 / 127.92 \times 100 \approx ₹14{,}071$.

Prices rose by about 27% by any weighted formula, so the earner can buy
about 6% less than in 2020 despite a 20% raise. The bill rose by only 23%
because the family bought less of what got dearer.

## Common mistakes

- **Adding prices quoted in different units.** A simple aggregative index
  changes when rice is quoted per 20 kg instead of per kg.
- **Forgetting to centre an even-order moving average.** A four-yearly mean
  belongs between two years. Centre it before you plot it against a year.
- **Using uncoded years in the shortcut formula.** The formulas
  $a = \sum y/n$ and $b = \sum xy/\sum x^2$ hold only when $\sum x = 0$. With
  raw years, use the full normal equations.
- **Reading an index level as this year's inflation.** A CPI of 128 means
  prices are 28% above the base year, not 28% above last year.
- **Deflating by the wrong index.** Deflate a farm labourer's wage by the
  CPI for agricultural labourers, whose basket matches theirs.

## Stepping up

This tier called Fisher's index ideal without saying by what standard. The
undergraduate tier names three tests a sensible index should pass and proves
which formulas pass each. It chains indices year by year, shifts their base,
and splices an old series onto a revised one. It then takes the same
weighted average to population statistics: age-standardised death rates, the
life table behind life expectancy, and the fertility rates that say whether a
population replaces itself.
