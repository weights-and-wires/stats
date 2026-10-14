---
title: Index numbers and official statistics
subtitle: Tests for index formulas, and the same weighted averages applied to births and deaths
notes: |
  A statistics office publishes two kinds of summary number: price indices and population rates. Today we see that both are weighted averages, learn the tests that separate good index formulas from bad ones, and learn why a crude death rate can rank two towns the wrong way round.
---

# Introduction

Every official summary is a weighted average, and the weights are a choice.

Note:
This section states the question, recalls what the school tier settled, and lays out the route.

### Two published numbers, one idea {#hook book=s-what-you-already-know}

- Inflation: a weighted average of price relatives, weighted by spending
- A crude death rate: a weighted average of age-specific rates, weighted by population
- Change the weights and either number changes

> [!QUESTION] Why put prices and deaths in one session?
> An age-standardised death rate is an index number with ages in place of goods. The same tools work on both.

Note:
Open with the link that organises the whole chapter. A price index weights goods by spending. A death rate weights ages by population. In both cases two honest people can get different answers by choosing different weights, and the job of the statistician is to make the choice visible and defensible.

### What you already know {#already-know book=s-what-you-already-know}

- Laspeyres $L_{01} = \sum p_1 q_0 / \sum p_0 q_0$, Paasche $P_{01} = \sum p_1 q_1 / \sum p_0 q_1$
- Fisher $F_{01} = \sqrt{L_{01} P_{01}}$
- A weighted mean depends on the weights as well as the values
- A real value is a money value divided by a price index
- A rate is events divided by the population exposed

Note:
From here on, indices are written as ratios, so 1.2792 rather than 127.92, which keeps the algebra clean. The school tier called Fisher ideal without saying by what standard. That is where we start.

### The road ahead {#roadmap}

The session runs from index formulas to population rates.

```mermaid
flowchart LR
  A["Tests for indices"] --> B["Chains and splicing"]
  B --> C["Cost of living"]
  C --> D["Death rates and life tables"]
  D --> E["Fertility and India's system"]
  E --> F["Worked example"]
```

Note:
We start with three tests an index formula should pass, and prove which formulas pass. Then the practical side: chaining, rebasing, and splicing. Then the cost of living index. Then the switch to demography: standardised death rates, the life table, and fertility. We finish with the agencies that publish all of this in India and a full standardisation example.

# Tests for index formulas

Note:
This section states Fisher's three consistency tests, proves which formulas pass each, and shows that none of the standard formulas passes all three.

### Time reversal {#time-reversal book=s-tests-an-index-should-pass}

$$P_{01}\,P_{10} = 1$$

- Laspeyres: $L_{10} = 1/P_{01}$, so $L_{01}L_{10} = L_{01}/P_{01}$
- On the school basket: $1.2792 / 1.2688 \approx 1.008$
- Fisher: $F_{01}F_{10} = \sqrt{L_{01}P_{01} / (P_{01}L_{01})} = 1$
- Marshall–Edgeworth passes: $q_0 + q_1$ is symmetric

> [!QUESTION] Why should going forward and back give exactly 1?
> Comparing 2020 with 2024 and 2024 with 2020 describe the same change. A formula that disagrees with itself invents a price movement.

Note:
The key step is seeing that Laspeyres reversed is the reciprocal of Paasche. With period 1 as base, the weights become the period 1 quantities, which is Paasche's denominator and numerator swapped. So Laspeyres passes only when it equals Paasche. Fisher multiplies both, so the reversed product cancels exactly.

### Factor reversal {#factor-reversal book=s-tests-an-index-should-pass}

$$P_{01}\,Q_{01} = V_{01} = \frac{\sum p_1 q_1}{\sum p_0 q_0}$$

- Fisher: two numerators are $\sum p_1q_1$, two denominators $\sum p_0q_0$, the rest cancel
- Basket: $1.2740 \times 0.9623 = 1.2260 = 4720/3850$
- Laspeyres, Paasche, Marshall–Edgeworth fail

> [!QUESTION] Why should prices times quantities equal the change in spending?
> Spending is price times quantity for each item. An index pair that doesn't multiply back to it has lost or invented some change.

Note:
Write out the product of the four fractions under Fisher's two square roots on the board. Two cross terms, sum of p1 q0 and sum of p0 q1, appear once on top and once on the bottom, and cancel. What is left is V squared under a square root. The numbers come from the school tier's basket.

### The circular test {#circular book=s-tests-an-index-should-pass}

$$P_{01}\,P_{12} = P_{02}$$

- Passes: fixed-weight $\sum p_1 q / \sum p_0 q$, geometric mean of relatives
- Both are $f(1)/f(0)$, so the middle period cancels
- Fisher fails: its weights change with each pair of periods

Note:
The circular test asks that a chain of comparisons agree with the direct one. Any index that can be written as a function of period 1 over the same function of period 0 passes, because the middle term cancels. Fisher's weights depend on which two periods you compare, so a chain drifts. A practice problem gives a three-period counterexample where the chain gives 1.897 and the direct index gives 2.

### The scorecard {#scorecard book=s-tests-an-index-should-pass}

| Formula | Time reversal | Factor reversal | Circular |
|---|---|---|---|
| Laspeyres | fails | fails | fails |
| Paasche | fails | fails | fails |
| Fisher | passes | passes | fails |
| Marshall–Edgeworth | passes | fails | fails |
| Fixed-weight aggregative | passes | fails | passes |

> [!KEY]
> None of these formulas passes all three tests.

Note:
This is the table students are asked to reproduce in exams. Fisher is ideal in the sense that it passes the two reversal tests. It fails circularity, which matters for chaining. Offices choose a formula for its practical behaviour, such as needing only base-period quantities, not for its scorecard.

# Chains, rebasing, and splicing

Note:
This section covers the three operations an office performs on a long index series: chaining link relatives, shifting the base, and splicing an old series onto a revised one.

### Chain indices {#chain book=s-chain-indices-base-shifting-and-splicing}

$C_t = C_{t-1} \cdot P_{t-1,t}$, with $C_0 = 100$.

```mermaid
xychart-beta
  title "Chain index from link relatives 110, 120, 105, 95"
  x-axis ["Year 0", "Year 1", "Year 2", "Year 3", "Year 4"]
  y-axis "Index" 90 --> 145
  line [100, 110, 132, 138.6, 131.67]
```

Note:
A link relative compares each year with the one before. Multiplying them gives the chain. The advantage is that the weights can be updated every year, so the basket stays current. The cost is that the chain equals the direct comparison only for a formula that passes the circular test.

### Shifting the base {#base-shift book=s-chain-indices-base-shifting-and-splicing}

Divide by the new base year's value, multiply by 100.

- Chain on its third year: 75.76, 83.33, 100, 105, 99.75
- Ratios between years are unchanged
- For Laspeyres, the weights stay those of the old base

Note:
Base shifting is arithmetic, but it doesn't change the weights. A Laspeyres series rebased to 2022 still uses the original base year's quantities. That's why a statistics office revises the basket separately from rebasing, and why the two operations are often confused.

### Splicing {#splicing book=s-chain-indices-base-shifting-and-splicing}

- Old series stands at 160 in the overlap year
- Revised series: 100, 104, 109.2 from the overlap year
- Multiply by $160/100$: 160, 166.4, 174.72 on the old base

> [!QUESTION] Isn't it wrong to join two indices with different baskets?
> It assumes they move together after the overlap. Offices publish a linking factor for exactly this purpose and say so.

Note:
When a CPI basket is revised, the new series starts at 100. Users with long histories need one continuous series, so they splice using the overlap year. The assumption is that the old basket would have moved like the new one after the overlap. It is an approximation, and good practice is to state it.

# The cost of living index

Note:
This section shows that the two textbook methods for a cost of living index are the same formula, and names its limitations.

### Family budget method equals Laspeyres {#family-budget book=s-the-cost-of-living-index}

$$\frac{\sum w R}{\sum w} = \frac{\sum p_0 q_0 \cdot p_1/p_0}{\sum p_0 q_0} = \frac{\sum p_1 q_0}{\sum p_0 q_0}$$

- Weights $w = p_0 q_0$: base spending 800, 1500, 800, 750
- Relatives 1.25, 1.20, 1.25, 1.50
- Result $4925/3850 \approx 1.2792$, the Laspeyres value

Note:
The aggregate expenditure method is Laspeyres. The family budget method averages relatives with base-year spending as weights. Cancel p0 inside the sum and they are identical. That matters because surveys give you spending shares, not quantities, so offices compute Laspeyres in its budget form.

### What a fixed basket misses {#col-limits book=s-the-cost-of-living-index}

- **Substitution:** Laspeyres overstates the rise for base-period living standards
- Paasche understates it for current-period standards
- **Quality change** and **new goods**
- Holds only for the group whose survey supplied the weights

> [!QUESTION] So is the CPI biased upward?
> As a cost of living measure, a fixed-basket index tends to overstate, because it ignores substitution. How much depends on how fast relative prices move.

Note:
The bound statements come from consumer theory: under standard assumptions, Laspeyres is an upper bound on the true cost of living change at base-period utility, and Paasche a lower bound at current-period utility. Quality change and new goods add further gaps that no formula fixes. Keep the claim that narrow when the question comes.

# Death rates and the life table

Note:
This section moves from prices to people. The crude death rate is a weighted average, standardisation fixes the weights, and the life table turns death rates into life expectancy.

### The crude rate is a weighted average {#crude book=s-death-rates-and-standardisation}

$$\text{CDR} = \frac{D}{P} \times 1000 = \frac{\sum_x P_x m_x}{\sum_x P_x}$$

- $m_x = D_x / P_x \times 1000$, the age-specific death rate
- The weights $P_x$ are the population's own age structure
- An old population has a high CDR even if healthy at every age

Note:
This is the same trap as an unweighted price index, in reverse. Here the weights are always there, but they belong to each population, so two towns are being averaged with different weights. Standardisation imposes one set of weights.

### Direct and indirect standardisation {#standardise book=s-death-rates-and-standardisation}

$$\text{STDR} = \frac{\sum_x m_x P^s_x}{\sum_x P^s_x}$$

$$E = \sum_x m^s_x P_x / 1000, \quad \text{SMR} = D/E$$

- **Direct:** your rates, a standard population
- **Indirect:** standard rates, your population; rate $= \text{SMR} \times \text{CDR}^s$

Note:
Direct standardisation needs the population's own age-specific rates and applies them to a common standard population. Indirect is for when those rates are missing or based on tiny counts: apply standard rates to your own age structure to get expected deaths, then compare actual deaths with that. Direct is a Laspeyres-style fixed-weight index; indirect is closer to Paasche, weighting by the population's own structure.

### Building a life table {#life-table book=s-the-life-table}

- $d_x = l_x - l_{x+1}$ and $q_x = d_x / l_x$
- $L_x \approx (l_x + l_{x+1})/2$, deaths spread evenly
- $T_x = \sum_{y \ge x} L_y$, person-years still to live
- $e^0_x = T_x / l_x$, expectation of life

> [!QUESTION] Whose life does a life table describe?
> A hypothetical cohort living its whole life under this year's death rates. No real cohort does.

Note:
Walk down the columns in order. Survivors give deaths, deaths give probabilities, and averaging neighbouring survivors gives person-years. Adding person-years from the bottom gives T, and dividing by survivors gives the average remaining life. The question matters: period life expectancy assumes death rates stay fixed, which is why it understates the lifetime of babies born when mortality is falling.

### A toy life table {#toy-life-table book=s-the-life-table}

A cohort of 1,000 laboratory rats, $l_x$ at ages 0 to 6.

```mermaid
xychart-beta
  title "Survivors l(x)"
  x-axis [0, 1, 2, 3, 4, 5, 6]
  y-axis "Survivors" 0 --> 1000
  line [1000, 900, 820, 700, 500, 200, 0]
```

$T_0 = 3620$, so $e^0_0 = 3.62$ years; $e^0_3 = 1050/700 = 1.5$.

Note:
The person-years are 950, 860, 760, 600, 350, and 100, adding to 3,620. A newborn rat expects 3.62 years. At age 3, the remaining person-years are 600 plus 350 plus 100, or 1,050, shared among 700 survivors. A human abridged table does the same with five-year age groups.

# Fertility and India's statistical system

Note:
This section measures whether a population is replacing itself, and names the agencies that produce the numbers in India.

### Fertility measures {#fertility book=s-fertility-and-reproduction}

$$\text{TFR} = 5\sum_x i_x, \qquad \text{NRR} = \sum_x i^F_x \, \frac{{}_5L_x}{l_0}$$

- CBR $= B/P$, GFR $= B/W$ with $W$ women aged 15 to 49
- GRR $= 5 \sum_x i^F_x$, daughters only
- Rates 20, 120, 150, 100, 50, 15, 5 per 1,000: TFR $= 2.3$, GRR $\approx 1.12$

Note:
Each age-specific rate applies for five years of a woman's life, hence the 5. The TFR counts all children, the GRR only daughters, using 100 girls per 205 births. The NRR also allows for daughters who die before or during their childbearing years, using the life table's person-years. It is the number that says whether a generation replaces itself.

### Replacement {#replacement book=s-fertility-and-reproduction}

- NRR $= 1$: each woman replaced by exactly one surviving daughter
- NRR $< 1$: each generation smaller than the last
- TFR near 2.1 is replacement where mortality is low

> [!QUESTION] Why is replacement 2.1 and not 2?
> About 105 boys are born per 100 girls, and some girls die before bearing children. Higher mortality pushes the figure up.

Note:
The TFR is the headline number, but the NRR is the one with a clean interpretation. A TFR of 2 gives an NRR a little below 1, because slightly under half of births are girls and not all survive. Where child mortality is high, replacement needs a TFR well above 2.1.

### Who publishes what in India {#india book=s-india-s-official-statistical-system}

```mermaid
flowchart TD
  M["MoSPI"] --> N["NSO: national accounts, CPI, IIP"]
  N --> S["NSS survey rounds"]
  C["Commerce ministry"] --> W["WPI"]
  R["Registrar General"] --> K["Census, 2011 and 2027"]
  R --> SRS["Sample Registration System"]
```

Note:
The National Statistical Office, under MoSPI, was formed in 2019 from the Central Statistics Office and the National Sample Survey Office. It compiles the national accounts, the CPI, and the index of industrial production. The WPI comes from the Office of the Economic Adviser. The Registrar General runs the census, last completed in 2011, with the next on a reference date of 1 March 2027 for most of the country, and the Sample Registration System, which supplies annual birth and death rates and abridged life tables.

# Putting it to work

Note:
This section lists the conditions every result in the chapter needs, then works a full standardisation example.

### Assumptions and when they fail {#assumptions book=s-assumptions-and-when-they-fail}

- A basket that represents the group reported on
- A basket that isn't stale
- The circular test, for chaining and rebasing
- Complete registration of births and deaths
- A standard that doesn't decide the ranking
- Constant mortality, for period life expectancy

> [!WARNING]
> If age-specific rates cross, two standards can rank two populations differently.

Note:
Each line names a condition and the failure it causes. The warning deserves an example: one population worse among the young and better among the old will look worse under a young standard and better under an old one. A practice problem shows exactly this reversal. When rates cross, report the age-specific rates.

### Two districts {#districts book=s-a-worked-example}

| Age | A pop. | A deaths | B pop. | B deaths |
|---|---|---|---|---|
| 0–14 | 30,000 | 90 | 40,000 | 160 |
| 15–59 | 50,000 | 150 | 55,000 | 220 |
| 60+ | 20,000 | 1,000 | 5,000 | 300 |

- CDR: A $= 12.4$, B $= 6.8$ per 1,000
- Age-specific: A $= 3, 3, 50$; B $= 4, 4, 60$

Note:
On crude rates, A looks almost twice as deadly as B. Then look at the age-specific rates: B is worse in every age group. A's high crude rate comes from its 20,000 people over 60, a fifth of its population against a twentieth of B's. Ask the room to predict the standardised comparison before the next slide.

### Standardised, the ranking flips {#flip book=s-a-worked-example}

```mermaid
xychart-beta
  title "Death rate per 1,000"
  x-axis ["A crude", "B crude", "A standardised", "B standardised"]
  y-axis "Rate" 0 --> 14
  bar [12.4, 6.8, 8.875, 11.0]
```

Pooled standard 70,000, 105,000, 25,000: expected deaths 1,775 for A and 2,200 for B.

Note:
Direct standardisation applies each district's rates to the pooled population. A would see 1,775 deaths and B 2,200 among 200,000 people, so the standardised rates are 8.875 and 11.0. B's mortality is about 24% above A's once age structure is held fixed. The crude comparison measured age structure, not health.

### Indirect, when B's rates are missing {#indirect book=s-a-worked-example}

- National rates 3.5, 3.5, 50 per 1,000; national CDR 9.0
- B's expected deaths: $140 + 192.5 + 250 = 582.5$
- $\text{SMR} = 680 / 582.5 \approx 1.167$
- Indirect rate $\approx 1.167 \times 9.0 \approx 10.5$

> [!QUESTION] Direct and indirect gave B 11.0 and 10.5. Which is right?
> Both. They use different standards, so they answer slightly different questions. Compare like with like.

Note:
If only B's total deaths were known, indirect standardisation still works. Applying national rates to B's own population predicts 582.5 deaths, and B had 680, about 17% more. The indirect rate rescales the national crude rate by that ratio. Different standards give different numbers; what must not change is the standard within one comparison.

# Summary

Note:
We close with the key ideas, the formulas, and where the material goes beyond this chapter.

### Key ideas {#key-ideas}

- Fisher passes time and factor reversal; no standard formula passes all three tests
- Chains, rebasing, and splicing are exact only under the circular test
- The cost of living index is Laspeyres, and ignores substitution
- Crude rates mix health with age structure; standardise to compare
- The life table turns death rates into expectation of life

Note:
Five sentences cover the chapter. If someone remembers one, make it the fourth, because it explains a reversal that appears in newspapers every year. Next, the formulas on one slide.

### Formulas to remember {#formulas}

| Quantity | Formula |
|---|---|
| Time reversal | $P_{01}P_{10} = 1$ |
| Factor reversal | $P_{01}Q_{01} = \sum p_1q_1 / \sum p_0q_0$ |
| Direct standardised rate | $\sum m_x P^s_x / \sum P^s_x$ |
| SMR | $D / \sum m^s_x P_x$ |
| Expectation of life | $e^0_x = T_x / l_x$ |
| NRR | $\sum i^F_x \, {}_5L_x / l_0$ |

Note:
Six formulas carry the chapter. Each test is one line, each rate is a weighted average, and the life table's expectation is total remaining person-years per survivor. Rates per 1,000 need the factor of 1,000 in the SMR's denominator.

### Where this goes next {#whats-next book=s-stepping-up}

- This chapter has no postgraduate tier
- Demography makes the life table stochastic: survival probabilities with standard errors
- The postgraduate chapter on **survival analysis** estimates $l_x/l_0$ from censored data
- Economic index theory: Fisher is exact for a quadratic utility (Diewert)

Note:
Two threads leave from here. One treats the life table's death probabilities as parameters to estimate, which is survival analysis at the postgraduate level. The other asks which index formula is exact for a given model of consumer preferences, where Diewert showed Fisher's index is exact for a quadratic one. The book's next chapter, on extremes and heavy tails, is written for postgraduates; at this level the book closes with statistics inside language models.
