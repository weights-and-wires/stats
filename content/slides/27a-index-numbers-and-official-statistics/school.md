---
title: Index numbers and official statistics
subtitle: Prices rose. By how much, and for whom?
notes: |
  Every month a single number tells a whole country how much prices rose. Today we take that number apart: what goes into it, which choices change it, and how to use it to see whether a pay rise was real.
---

# Introduction

One number stands in for millions of prices.

Note:
This section sets up the question with a family's grocery bill, connects it to what the audience already knows from the chapter on data in time, and lays out the route for the session.

### A grocery bill that rose 23% {#hook book=s-the-idea}

- 2020: ₹3,850 a month
- 2024: ₹4,720 a month
- The family also changed what it bought: less rice, more milk, fewer vegetables
- Part of the rise is prices, part is the shopping list

> [!QUESTION] So did prices rise by 23%?
> No. Prices rose by about 27%. The bill rose less because the family bought less of what got dearer.

Note:
Open with the bill, because everyone has a version of it. Ask the room whether prices rose 23%. Most will say yes. The point of the session is that a bill mixes two changes, prices and quantities, and an index number pulls them apart. We will reach the 27% figure in the worked example, with every step shown.

### What you already know {#already-know}

- From **data in time**: Laspeyres weights prices by base-year quantities
- Paasche weights them by current-year quantities
- An odd-order moving average smooths a series
- A least-squares line fits a trend

Note:
The previous chapter met index numbers and moving averages as one tool among several. Today they are the whole story. We add two compromise formulas, the way the government builds the consumer price index, deflating, even-order moving averages, and a shortcut for the trend line.

### The road ahead {#roadmap}

The session moves from a single price to a national index, and then to trends.

```mermaid
flowchart LR
  A["One price to a basket"] --> B["Official indices"]
  B --> C["Reading a trend"]
  C --> D["Worked example"]
  D --> E["Summary"]
```

Note:
First we combine prices without weights and see why that fails. Then weights, and the two compromise formulas. Then how the CPI and WPI are built and used. Then trends with moving averages and a least-squares line. The worked example brings the index formulas together on one basket.

# One price to a basket

Note:
This section starts with a single item's price relative and builds up to weighted indices that use both years' quantities.

### The price relative {#price-relative book=s-the-idea}

An **index number** compares a current period with a base period set to 100.

$$\text{price relative} = \frac{p_1}{p_0} \times 100$$

Rice: ₹40 in 2020, ₹50 in 2024, so the relative is $50/40 \times 100 = 125$.

> [!KEY]
> 125 means 25% above the base year, not 125% above.

Note:
Start with one item, because every index is built from relatives like this one. The base is always 100, so the index minus 100 is the percentage change since the base. Stress the key idea: an index of 125 is 25% up, not 125% up. Next, the question of how to combine many items.

### Two indices without weights {#unweighted book=s-the-idea}

- **Simple aggregative:** $\sum p_1 / \sum p_0 \times 100$
- **Average of relatives:** the mean of the items' relatives
- Aggregative depends on units: a ₹800 cylinder swamps ₹40 rice
- Average of relatives treats salt and rent as equally important

> [!QUESTION] Which one should I use?
> Neither for official work. Both ignore how much of each item people buy.

Note:
Walk through both. The aggregative index adds rupee amounts, so the most expensive unit dominates, and quoting rice per 20 kilograms instead of per kilogram changes the answer. The average of relatives fixes the units problem but gives every item the same say. Both ignore quantities, which is the gap the weighted indices fill.

### Weighted indices {#weighted book=s-the-idea}

| Index | Weights |
|---|---|
| Laspeyres | base quantities $q_0$ |
| Paasche | current quantities $q_1$ |
| Fisher | geometric mean of Laspeyres and Paasche |
| Marshall–Edgeworth | $q_0 + q_1$ |

> [!QUESTION] Why do Laspeyres and Paasche disagree?
> People buy less of what got dearer. Laspeyres ignores that shift and Paasche builds it in.

Note:
Laspeyres asks what the old basket costs at new prices. Paasche asks what the new basket would have cost at old prices. When buyers move away from goods that rose fastest, Laspeyres tends to overstate the rise and Paasche to understate it. Fisher and Marshall–Edgeworth use both periods. Swap prices and quantities in any formula and you get a quantity index, such as India's index of industrial production.

### Fisher's index sits between {#fisher-between book=s-the-formulas-you-need}

$$P^F = \sqrt{L \times P}$$

$$P^{ME} = \frac{\sum p_1 (q_0 + q_1)}{\sum p_0 (q_0 + q_1)} \times 100$$

> [!TIP]
> A geometric mean of two positive numbers always lies between them, so Fisher is a built-in check on your Laspeyres and Paasche.

Note:
These are the two compromise formulas. Fisher's is called ideal, and the undergraduate tier says by what standard: it passes consistency tests that Laspeyres and Paasche fail. For now, use the tip. If your Fisher value does not lie between your Laspeyres and Paasche, you made an arithmetic error somewhere.

# Official indices

Note:
This section shows how the consumer price index is built, how it differs from the wholesale price index, and its main use, deflating.

### How a CPI is built {#cpi-build book=s-the-idea}

```mermaid
flowchart LR
  S["Household survey"] --> W["Spending-share weights"]
  P["Monthly market prices"] --> R["Group price relatives"]
  W --> C["Weighted average = CPI"]
  R --> C
```

Separate CPIs for rural, urban, industrial workers, and agricultural labourers.

Note:
A household survey tells you what a typical household buys, and each group, such as food, fuel, or housing, gets its share of spending as a weight. Price collectors visit markets every month. The CPI is the weighted average of the group relatives. India publishes several CPIs because a farm labourer's basket is not an office worker's basket.

### CPI or WPI? {#cpi-wpi book=s-the-idea}

| | CPI | WPI |
|---|---|---|
| Prices | retail, paid by households | bulk, between businesses |
| Services | included | left out |
| Used for | wages, inflation target | producer costs |

> [!QUESTION] Why do the two inflation figures differ so much some months?
> They price different baskets. A fall in raw material prices hits the WPI first.

Note:
The table is the whole slide. Households do not buy steel by the tonne, and businesses do not pay school fees, so the two indices cover different goods. A month where fuel and metals fall can show falling wholesale prices while retail prices still rise. Choose the index whose basket matches the question.

### Deflating a wage {#deflate book=s-the-idea}

$$\text{real value} = \frac{\text{money value}}{\text{CPI}} \times 100$$

- Turns rupees today into base-year rupees
- Shows what a wage can buy
- Pay agreements use it to set dearness allowance

> [!WARNING]
> Deflate by the index whose basket matches the earner.

Note:
This is the index's main use. A pay rise is only a real rise if it beats the index. Divide by the index, multiply by 100, and compare with the base-year amount. Use the CPI for agricultural labourers for a farm labourer's wage, not the all-India figure. We will deflate a real wage in the worked example.

### Problems every index faces {#problems book=s-the-idea}

- Choosing a normal base year, with no drought or price shock
- Choosing items, markets, and a formula
- New goods appear
- Quality changes: a ₹15,000 phone does more each year

Note:
These are the standard construction problems from the NCERT economics book, and they appear as short-answer questions. Each is a judgement, not arithmetic. Ask the room for an example of quality change from their own lives, then move to trends.

# Reading a trend

Note:
This section extends the odd-order moving average from the chapter on data in time to even order, and adds a quick way to fit a trend line.

### Four-yearly moving averages need centring {#centring book=s-the-idea}

Sales, lakh rupees, 2017 to 2024: 30, 34, 33, 38, 41, 40, 45, 48.

- 2017–2020 mean: $135/4 = 33.75$, sits between 2018 and 2019
- 2018–2021 mean: $146/4 = 36.5$, sits between 2019 and 2020
- Centred for 2019: $(33.75 + 36.5)/2 = 35.125$
- Then 37.25, 39.5, and 42.25 for 2020 to 2022

> [!QUESTION] Why not plot 33.75 against 2018?
> It belongs to the middle of the four years, halfway between 2018 and 2019.

Note:
An odd-order average sits on its middle year. An even-order one sits between two years, so a second averaging step moves it back onto a year. Point out that we lose two years at each end. The centred value is the same as the formula with weights one, two, two, two, one over eight.

### A least-squares trend with coded years {#trend book=s-the-idea}

Code the years so $\sum x = 0$: $x = -7, -5, \dots, 7$, one step = half a year.

$$a = \frac{309}{8} = 38.625, \qquad b = \frac{205}{168} \approx 1.220$$

```mermaid
xychart-beta
  title "Sales and fitted trend"
  x-axis [2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024]
  y-axis "Lakh rupees" 25 --> 50
  bar [30, 34, 33, 38, 41, 40, 45, 48]
  line [30.08, 32.52, 34.96, 37.40, 39.85, 42.29, 44.73, 47.17]
```

Note:
With coded years, the normal equations collapse: a is the mean of y and b is the sum of x times y over the sum of x squared. Here b is per half-year, so the trend grows about 2.44 lakh a year. The 2025 forecast, at x equal to 9, is about 49.6 lakh. Warn the room: these shortcuts only hold when the codes sum to zero.

# The worked example

Note:
This section takes one family's basket through every index formula and then deflates a wage, with every step shown.

### The basket {#basket book=s-a-worked-example}

| Item | $p_0$ | $q_0$ | $p_1$ | $q_1$ |
|---|---|---|---|---|
| Rice (kg) | 40 | 20 | 50 | 18 |
| Milk (litre) | 50 | 30 | 60 | 32 |
| Cooking gas | 800 | 1 | 1000 | 1 |
| Vegetables (kg) | 30 | 25 | 45 | 20 |

Note:
Base year 2020, current year 2024, prices in rupees. Point out the shifts: less rice, more milk, fewer vegetables. Vegetables rose 50%, the most of any item, and the family bought a fifth less of them. Ask the room to predict whether Laspeyres or Paasche will be higher.

### The four column totals {#totals book=s-a-worked-example}

| Item | $p_0q_0$ | $p_1q_0$ | $p_0q_1$ | $p_1q_1$ |
|---|---|---|---|---|
| Rice | 800 | 1000 | 720 | 900 |
| Milk | 1500 | 1800 | 1600 | 1920 |
| Gas | 800 | 1000 | 800 | 1000 |
| Vegetables | 750 | 1125 | 600 | 900 |
| Total | 3850 | 4925 | 3720 | 4720 |

Note:
Every weighted index needs only these four totals. The first and last are the actual bills, 3,850 and 4,720 rupees. The middle two are what the old basket would cost at new prices, and what the new basket would have cost at old prices. Compute all four before forming any ratio.

### Six indices, one basket {#six-indices book=s-a-worked-example}

```mermaid
xychart-beta
  title "Price index for 2024, base 2020 = 100"
  x-axis ["Aggregative", "Avg relatives", "Laspeyres", "Paasche", "Fisher", "M–E"]
  y-axis "Index" 120 --> 132
  bar [125.54, 130.0, 127.92, 126.88, 127.40, 127.41]
```

Laspeyres $4925/3850$, Paasche $4720/3720$, M–E $9645/7570$.

Note:
The four weighted indices agree to within about one point, all near 127. Laspeyres is highest, as predicted, because the family moved away from vegetables. The unweighted indices miss in opposite directions: the aggregative one is held down by gas, the largest price, and the average of relatives is pulled up by vegetables, a small part of the bill.

### Is the earner better off? {#real-wage book=s-a-worked-example}

- Wage: ₹15,000 in 2020, ₹18,000 in 2024, a 20% raise
- Real wage: $18{,}000 / 127.92 \times 100 \approx ₹14{,}071$
- The earner can buy about 6% less than in 2020

> [!QUESTION] Why did the bill rise only 23% if prices rose 27%?
> The family bought less of what got dearer, so its spending rose less than the price of its old basket.

Note:
This is the payoff. A 20% raise sounds generous until you deflate it. Prices for this family rose about 28% on Laspeyres, so the real wage fell. Return to the opening question: the bill's 23% rise and the price index's 27% differ by exactly the substitution the family made.

# Summary

Note:
We close with the mistakes to avoid, the formulas, and what the next tier and the next chapter add.

### Common mistakes {#mistakes book=s-common-mistakes}

- Adding prices quoted in different units
- Forgetting to centre an even-order moving average
- Using the shortcut trend formulas with uncoded years
- Reading an index level as this year's inflation
- Deflating by an index whose basket doesn't match

Note:
Each mistake appeared in the session. Ask the room to attach an example to each: gas swamping rice, the 33.75 that belongs between two years, the codes that sum to zero, the CPI of 128 that is not 28% inflation this year, and the farm labourer's wage. The fourth one is the mistake most often made in newspapers.

### Formulas to remember {#formulas-recap book=s-the-formulas-you-need}

| Quantity | Formula |
|---|---|
| Fisher | $\sqrt{L \times P}$ |
| Marshall–Edgeworth | $\sum p_1(q_0+q_1) / \sum p_0(q_0+q_1) \times 100$ |
| Real value | money value / CPI × 100 |
| Centred 4-yearly MA | $(Y_{t-2} + 2Y_{t-1} + 2Y_t + 2Y_{t+1} + Y_{t+2})/8$ |
| Trend, $\sum x = 0$ | $a = \sum y/n$, $b = \sum xy / \sum x^2$ |

Note:
Five rows cover the session, plus Laspeyres and Paasche from the previous chapter. The trend shortcut needs coded years. The centred moving average formula is the two-step calculation written in one line, which is useful as a check.

### What's next {#whats-next book=s-stepping-up}

- The undergraduate tier states the **tests** that make Fisher ideal
- It chains, rebases, and splices index series
- It measures deaths and births: standardised rates, life tables, fertility
- At school level, the book ends with [statistics inside language models](/book/28-statistics-inside-language-models)

Note:
We called Fisher's index ideal without saying ideal by what standard. The next tier names the tests and proves which formulas pass. It also applies the same weighted-average idea to populations: why a town of retirees has a high death rate even if it is healthy. At school level, the last chapter of the book asks where all of these ideas hide inside a language model.
