---
tier: undergrad
minutes: 22
sources:
  - "Gupta & Kapoor, Fundamentals of Applied Statistics, ch. 4 and 9"
  - "Preston, Heuveline & Guillot, Demography, ch. 2–3"
  - "Allen, Price Index Numbers"
questions:
  - q: "Show that the Laspeyres index fails the time reversal test, and that Fisher's index passes it."
    a: "Time reversal asks that $P_{01} P_{10} = 1$. For Laspeyres, $L_{10}$ uses period 1 as base, so $L_{10} = \\sum p_0 q_1 / \\sum p_1 q_1 = 1/P_{01}$. Then $L_{01} L_{10} = L_{01}/P_{01}$, which equals 1 only when Laspeyres and Paasche agree. For Fisher, $L_{10} = 1/P_{01}$ and $P_{10} = \\sum p_0 q_0 / \\sum p_1 q_0 = 1/L_{01}$, so $F_{01}F_{10} = \\sqrt{L_{01}P_{01} \\cdot (1/P_{01})(1/L_{01})} = 1$ for any data."
  - q: "Why is the family budget method of computing a cost of living index the same as the aggregate expenditure method?"
    a: "The family budget method averages the price relatives $R = p_1/p_0 \\times 100$ with weights $w = p_0 q_0$, the base-year spending on each item. The numerator is $\\sum p_0 q_0 \\cdot (p_1/p_0) \\times 100 = \\sum p_1 q_0 \\times 100$ and the denominator is $\\sum p_0 q_0$, so the weighted average equals $\\sum p_1 q_0 / \\sum p_0 q_0 \\times 100$, the Laspeyres index that the aggregate expenditure method computes directly. The two methods are the same formula, written with spending shares or with quantities."
  - q: "Town A has a higher crude death rate than town B, yet B has a higher death rate in every age group. How is this possible, and which comparison should a health officer use?"
    a: "The crude death rate is a weighted average of the age-specific rates, with each town's own age structure as weights. If A has many more old people, its crude rate is pulled towards the high death rate of old age, even though each of its age-specific rates is lower than B's. The health officer should compare age-standardised rates, which apply both towns' age-specific rates to one common standard population, so that only the rates differ and not the weights."
  - q: "In a life table, what does $T_x$ count, and why does $e^0_x = T_x / l_x$ give the expectation of life at age $x$?"
    a: "$L_x$ is the total number of person-years lived between ages $x$ and $x+1$ by the cohort, and $T_x = \\sum_{y \\ge x} L_y$ is the total person-years lived from age $x$ onward by everyone still alive at $x$. Dividing the total years still to be lived by the $l_x$ people alive at age $x$ gives the average number of years remaining per person, which is the expectation of life at $x$."
  - q: "What does a net reproduction rate of 0.95 say about a population, and why can its total fertility rate be above 2 at the same time?"
    a: "An NRR of 0.95 means that, at current fertility and mortality, each woman is replaced by 0.95 daughters who survive to bear children, so in the long run each generation is 5% smaller than the last. The TFR counts children of both sexes and ignores mortality: about 105 boys are born per 100 girls, and some daughters die before or during their childbearing years. A TFR of about 2.1 is needed for replacement where mortality is low, and more where it is high."
---

The school tier called Fisher's index ideal and deflated a wage. It didn't
say what ideal means, what happens when the basket is revised, or how the
same logic carries over to the numbers a statistics office publishes about
people. This tier proves which formulas pass the standard tests, then treats
mortality and fertility with the same tools, because an age-standardised
death rate is an index number with ages in place of goods.

## What you already know

- Laspeyres $L_{01} = \sum p_1 q_0 / \sum p_0 q_0$, Paasche
  $P_{01} = \sum p_1 q_1 / \sum p_0 q_1$, and Fisher $F_{01} = \sqrt{L_{01}P_{01}}$,
  written here as ratios rather than percentages.
- A weighted mean $\sum w_i x_i / \sum w_i$ depends on the weights as well as
  on the $x_i$.
- A real value is a money value divided by a price index.
- A rate is a count of events divided by the population exposed to them.

## Tests an index should pass

Irving Fisher judged formulas by consistency tests. In a test, $P_{01}$
stands for whichever price index of period 1 on base 0 is being tested, and
$Q_{01}$ for the quantity index made from it by swapping $p$ and $q$. Inside
a proof, $L_{01}$, $P_{01}$, and $F_{01}$ name Laspeyres, Paasche, and Fisher.

The **time reversal test** asks that comparing forward and backward agree:

$$P_{01} \, P_{10} = 1$$

For Laspeyres, $L_{10} = \sum p_0 q_1 / \sum p_1 q_1 = 1/P_{01}$, so
$L_{01}L_{10} = L_{01}/P_{01}$, which is 1 only when Laspeyres equals
Paasche. With the school tier's basket, $L_{01}L_{10} = 1.2792/1.2688 \approx 1.008$.
For Fisher, $L_{10} = 1/P_{01}$ and $P_{10} = 1/L_{01}$, so
$F_{01}F_{10} = \sqrt{L_{01}P_{01}/(P_{01}L_{01})} = 1$ exactly. Marshall–Edgeworth
also passes, because swapping the periods leaves $q_0 + q_1$ unchanged.

The **factor reversal test** asks that the price and quantity indices
multiply to the value ratio $V_{01} = \sum p_1 q_1 / \sum p_0 q_0$:

$$P_{01} \, Q_{01} = V_{01}$$

Multiply the four fractions under Fisher's two square roots. Two of the
numerators are $\sum p_1 q_1$ and two of the denominators are $\sum p_0 q_0$,
and the other two factors cancel, leaving $\sqrt{V_{01}^2} = V_{01}$. Laspeyres,
Paasche, and Marshall–Edgeworth fail. For the basket, $F_{01} = 1.2740$ and
$Q^F_{01} = 0.9623$, and their product is $1.2260 = 4720/3850$.

The **circular test** asks that $P_{01}P_{12} = P_{02}$, so a chain of
comparisons agrees with the direct one. Fisher fails it. A fixed-weight
index $\sum p_1 q / \sum p_0 q$, with the same $q$ in every period, passes,
as does the geometric mean of relatives. None of the formulas in this
chapter passes all three tests.

## Chain indices, base shifting, and splicing

A **link relative** compares each period with the one before, $P_{t-1,t}$. A
**chain index** multiplies them: $C_t = C_{t-1} \cdot P_{t-1,t}$ with
$C_0 = 100$. Link relatives of 110, 120, 105, and 95 give a chain of 100,
110, 132, 138.6, and 131.67. A chain updates its weights every year, and it
matches the direct comparison only for a formula that passes the circular
test.

**Base shifting** divides every value by $I_b$, the value in the new base
year $b$, and multiplies by 100. Shifting the chain above to its third year
gives 75.76, 83.33, 100, 105, and 99.75. For Laspeyres, this rescales the
series but keeps the old weights.

**Splicing** joins an old series to a revised one that starts at 100 in the
overlap year. If the old series stands at 160 there, a new series of 100,
104, and 109.2 becomes 160, 166.4, and 174.72 on the old base.

## The cost of living index

A **cost of living index** asks how much more a particular group must spend
to buy what it bought in the base year. The **aggregate expenditure method**
is Laspeyres. The **family budget method** averages price relatives
$R = p_1/p_0$ with weights $w = p_0 q_0$, the base-year spending, and these
are the same formula:

$$\frac{\sum w R}{\sum w} = \frac{\sum p_0 q_0 \cdot p_1/p_0}{\sum p_0 q_0} = \frac{\sum p_1 q_0}{\sum p_0 q_0}$$

With the school tier's basket, the spending weights 800, 1500, 800, and 750
and the relatives 1.25, 1.20, 1.25, and 1.50 give $4925/3850 \approx 1.2792$.

The fixed basket is the main limitation. Under standard consumer theory,
Laspeyres overstates the rise in the cost of keeping base-period living
standards, because it ignores substitution, and Paasche understates it for
current-period standards. The index also misses quality change and new
goods, and it holds only for the group whose survey supplied the weights.

## Death rates and standardisation

The **crude death rate** is $\text{CDR} = D/P \times 1000$, with $D$ deaths in a
year and $P$ the mid-year population. The **age-specific death rate** for age
group $x$ is $m_x = D_x/P_x \times 1000$. The CDR is the weighted mean
$\sum P_x m_x / \sum P_x$, so two populations with different age structures
can't be compared by CDR.

**Direct standardisation** applies each population's $m_x$ to one
**standard population** $P^s_x$:

$$\text{STDR} = \frac{\sum_x m_x P^s_x}{\sum_x P^s_x}$$

**Indirect standardisation** is used when a population's $m_x$ are unknown
or unstable. It applies standard rates $m^s_x$ to the population's own
structure to get expected deaths $E = \sum_x m^s_x P_x / 1000$, and reports the
**standardised mortality ratio** $\text{SMR} = D/E$ and the indirectly
standardised rate $\text{SMR} \times \text{CDR}^s$, where $\text{CDR}^s$ is the
standard population's crude rate.

## The life table

A **life table** follows a hypothetical cohort of $l_0$ births through the
current age-specific death probabilities. Its columns are $l_x$, survivors to
exact age $x$, and the following quantities:

- $d_x = l_x - l_{x+1}$, deaths between $x$ and $x+1$.
- $q_x = d_x / l_x$, the probability of dying before $x+1$, and $p_x = 1 - q_x$.
- $L_x \approx (l_x + l_{x+1})/2$, person-years lived between $x$ and $x+1$,
  assuming deaths spread evenly over the year.
- $T_x = \sum_{y \ge x} L_y$, person-years still to be lived.
- $e^0_x = T_x / l_x$, the **expectation of life** at age $x$.

A cohort of 1,000 laboratory rats with $l_x$ = 1000, 900, 820, 700, 500, 200,
and 0 at ages 0 to 6 years has $L_x$ = 950, 860, 760, 600, 350, and 100, so
$T_0 = 3620$ and $e^0_0 = 3.62$ years. At age 3, $T_3 = 1050$ and
$e^0_3 = 1050/700 = 1.5$ years. An abridged table uses five-year groups.

## Fertility and reproduction

With $B$ births in a year, the **crude birth rate** is $B/P \times 1000$ and the
**general fertility rate** is $B/W \times 1000$, where $W$ is the number of women
aged 15 to 49. The **age-specific fertility rate** $i_x$ is births to women in
age group $x$ per woman in that group. Over seven five-year groups:

$$\text{TFR} = 5\sum_x i_x, \qquad \text{NRR} = \sum_x i^F_x \, \frac{{}_5L_x}{l_0}$$

The **total fertility rate** is the number of children a woman would bear at
current rates. The **gross reproduction rate** $\text{GRR} = 5 \sum_x i^F_x$
counts daughters only, with $i^F_x$ the rate of female births. The **net
reproduction rate** also discounts daughters who die before each age, using
the life table's ${}_5L_x$, person-years lived in the five-year group. An NRR
of 1 is replacement. With rates of 20, 120, 150, 100, 50, 15, and 5 per 1,000
women, TFR is 2.3. With 100 girls per 205 births, GRR is about 1.12.

## India's official statistical system

The Ministry of Statistics and Programme Implementation (MoSPI) runs the
**National Statistical Office** (NSO), formed in 2019 from the Central
Statistics Office and the National Sample Survey Office. The NSO compiles the
national accounts, the CPI, and the index of industrial production, and runs
the **National Sample Survey** rounds on consumption, health, and employment.
The WPI comes from the commerce ministry's Office of the Economic Adviser.
The **census**, under the Registrar General of India, last ran in 2011, and
the next has a reference date of 1 March 2027 for most of the country. Between censuses, the
Registrar General's Sample Registration System supplies annual birth and
death rates and abridged life tables.

## Assumptions and when they fail

- **A representative basket.** The weights must describe the group the index
  reports on. An all-India CPI misstates a pensioner's costs.
- **A fixed basket.** Stale weights drift from the cost of living as
  substitution, new goods, and quality change accumulate.
- **The circular test.** Without it, a chained or rebased series differs
  from the direct comparison.
- **Complete counts.** Under-registration of deaths or births biases every
  rate down, which is why India relies on the Sample Registration System.
- **A suitable standard.** If the age-specific rates cross, two standard
  populations can rank the populations differently.
- **Constant mortality.** Period life expectancy assumes today's death rates
  hold for a lifetime. When mortality is falling, it understates how long
  people born today will live.

## A worked example

Two districts report the following deaths and populations.

| Age | District A pop. | A deaths | District B pop. | B deaths |
|---|---|---|---|---|
| 0–14 | 30,000 | 90 | 40,000 | 160 |
| 15–59 | 50,000 | 150 | 55,000 | 220 |
| 60+ | 20,000 | 1,000 | 5,000 | 300 |

The crude rates are $1240/100{,}000 \times 1000 = 12.4$ for A and
$680/100{,}000 \times 1000 = 6.8$ for B. The age-specific rates are 3, 3, and
50 per 1,000 in A, and 4, 4, and 60 in B, so B is worse at every age.

Directly standardise to the pooled population, 70,000, 105,000, and 25,000.
Expected deaths are $210 + 315 + 1250 = 1775$ for A and $280 + 420 + 1500 = 2200$
for B, so the standardised rates are $1775/200 = 8.875$ and $2200/200 = 11.0$
per 1,000.

Suppose B's age-specific deaths were unknown. Indirectly standardise with
national rates 3.5, 3.5, and 50 per 1,000 and a national CDR of 9.0. B's
expected deaths are $140 + 192.5 + 250 = 582.5$, so $\text{SMR} = 680/582.5 \approx 1.167$
and the indirect rate is $1.167 \times 9.0 \approx 10.5$.

The following code computes both standardised rates.

```python
import numpy as np

pA, dA = np.array([30e3, 50e3, 20e3]), np.array([90, 150, 1000])
pB, dB = np.array([40e3, 55e3, 5e3]), np.array([160, 220, 300])
std = pA + pB
for p, d in [(pA, dA), (pB, dB)]:
    m = d / p
    print(1000 * d.sum() / p.sum(), 1000 * (m * std).sum() / std.sum())

ms = np.array([3.5, 3.5, 50]) / 1000
smr = dB.sum() / (ms * pB).sum()
print(smr, smr * 9.0)
```

A's crude rate was high because A is old. Standardised, B's mortality is
about 24% above A's and 17% above the national pattern.

## Stepping up

This chapter has no postgraduate tier. A graduate course in demography
replaces the deterministic life table with a stochastic one: the death
probabilities become parameters estimated from exposure, with standard
errors, and the cohort becomes a Markov chain. The postgraduate chapter on
[survival analysis](/book/23b-survival-analysis) builds that link, treating
$l_x / l_0$ as a survival function estimated from censored data. On the
index side, the economic theory of index numbers asks which formulas are
exact for a given utility function, and shows that Fisher's index is exact
for a quadratic one, a result due to Diewert.
