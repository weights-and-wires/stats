---
title: Statistical quality control
subtitle: When should the operator stop the line?
notes: |
  A filling line produces thousands of bottles a shift, and someone has to decide when a change in the numbers is worth stopping for. Today we build every standard quality tool as a hypothesis test and measure it the way we measure tests.
---

# Introduction

A control chart is a hypothesis test, repeated every few minutes.

Note:
This section sets up the bottling problem, recalls the four facts we lean on, and lays out the route from control charts to acceptance sampling.

### A machine fills 500 ml bottles {#hook}

- Every bottle differs a little: 499.6, 500.9, 500.2 ml
- Some days a nozzle wears and the whole line fills low
- Stop for ordinary scatter: an hour of production lost
- Miss a real drift: short-filled bottles reach customers

> [!KEY]
> Today's question: how do you tell ordinary scatter from a real change, and how often will you get it wrong?

Note:
Open with the line, because the worked example at the end uses it. Both errors cost money, and that is a Type I and Type II error trade-off in factory clothing. The previous chapter showed that a test repeated many times raises false alarms. A production line repeats its test every few minutes for years, so it is the extreme case of that problem.

### What you already know {#already-know book=s-what-you-already-know}

- $\bar X \sim N(\mu, \sigma^2/n)$ for a normal sample
- $\text{Bin}(n, p)$ has variance $np(1-p)$; a Poisson count has variance equal to its mean
- Trials to the first success are geometric with mean $1/p$
- $m$ independent level-$\alpha$ tests of true nulls: $P(\text{at least one false alarm}) = 1 - (1-\alpha)^m$
- The power function $\beta(\theta)$ is the chance of rejecting at $\theta$

Note:
Five facts carry the whole talk. The normal mean gives control limits for variables. The binomial and Poisson variances give limits for attribute charts. The geometric mean turns a per-point signal probability into an average run length. The false-alarm formula is the previous chapter's family-wise error rate. And the power function reappears in acceptance sampling under the name operating characteristic curve.

### The road ahead {#roadmap}

The talk moves from one chart to the whole quality toolkit.

```mermaid
flowchart LR
  A["Chart as a test"] --> B["Variables charts"]
  B --> C["Attribute charts"]
  C --> D["Run lengths, CUSUM, EWMA"]
  D --> E["Capability"]
  E --> F["Acceptance sampling"]
```

Note:
We start by writing a control chart as a test. Then we derive limits for measured quantities and for counts. Then we measure charts by their run lengths and build charts that catch small shifts. Last we compare a stable process with its specification, and we judge whole lots from a sample.

# Control charts as tests

Note:
This section separates the two kinds of variation and shows that every plotted point is a z-test of the target mean.

### Chance causes and assignable causes {#two-causes book=s-chance-causes-assignable-causes-and-subgroups}

- **Chance causes**: many small, stable influences every process has
- Chance causes alone: the process is **in statistical control**
- Output then behaves like independent draws from one distribution
- **Assignable causes**: identifiable events, such as a worn nozzle or a bad batch of material
- They shift the mean or inflate the spread

> [!QUESTION] Why not remove the chance causes too?
> They are built into the process. Removing them needs a redesign, not a stop.

Note:
This is Shewhart's split, from the 1920s. The operator's job is not to chase every wiggle; that makes things worse, because adjusting a stable process in response to noise adds variation. The job is to find the specific events that change the distribution. A control chart is the tool that tells the two apart.

### Rational subgroups {#subgroups book=s-chance-causes-assignable-causes-and-subgroups}

- Take small samples, often $n = 4$ or $5$, close together in time
- Within a subgroup, only chance causes act
- So the within-subgroup spread estimates $\sigma$
- The chart looks for change **between** subgroups

> [!TIP]
> Five bottles in a row from one nozzle make a rational subgroup. Five bottles from five nozzles do not.

Note:
The design choice that makes everything work is how you form the subgroup. If a subgroup mixes nozzles, the within-subgroup spread includes nozzle-to-nozzle differences, sigma is overestimated, and the limits become too wide to catch anything. Rational subgrouping puts the variation you want to detect between subgroups and keeps it out of the within-subgroup estimate.

### Each point is a z-test {#chart-as-test book=s-the-control-chart-as-a-repeated-test}

$$\mathrm{UCL},\ \mathrm{LCL} = \mu_0 \pm 3\frac{\sigma}{\sqrt n}$$

- Plotting $\bar x_i$ tests $H_0\colon \mu = \mu_0$
- Statistic $(\bar x_i - \mu_0)/(\sigma/\sqrt n)$, critical value 3
- Size with normal data: $\alpha = 2\{1 - \Phi(3)\} = 0.0027$

> [!QUESTION] Why three and not 1.96?
> A line tests hundreds of times a day. At 1.96 it would stop for nothing every 20 subgroups.

Note:
The three-sigma limits are a convention from Shewhart, not a chosen alpha. A point outside them is rare enough under control that stopping to look is worth it. Keep the 0.0027 in mind, because the next sections turn it into an average run length of 370 and compare every other chart against that.

# Charts for variables

Note:
This section estimates the mean and spread from twenty subgroups and derives the constants printed in every quality table.

### The X-bar and R chart {#xbar-r book=s-charts-for-the-mean-and-the-spread}

- Estimate $\mu$ by the grand mean $\bar{\bar x}$ of 20 to 25 subgroups
- For normal data, $\mathbb{E}[R] = d_2\sigma$ and $\operatorname{sd}(R) = d_3\sigma$
- So $\hat\sigma = \bar R/d_2$

$$\bar X\text{ chart: } \bar{\bar x} \pm A_2\bar R, \qquad R\text{ chart: } [D_3\bar R,\ D_4\bar R]$$

$$A_2 = \frac{3}{d_2\sqrt n}, \quad D_3 = \max\left(0,\ 1 - \frac{3d_3}{d_2}\right), \quad D_4 = 1 + \frac{3d_3}{d_2}$$

Note:
Derive A2 on the board: take three sigma over root n, replace sigma by R-bar over d2, and A2 falls out. The R chart is the same idea applied to the range itself, whose mean is d2 sigma and standard deviation d3 sigma. The constants d2 and d3 depend only on n, because the range of a normal sample scales with sigma.

### The constants, computed {#constants-table book=s-charts-for-the-mean-and-the-spread}

The table below gives the constants from the moments of the normal range.

| $n$ | $d_2$ | $d_3$ | $A_2$ | $D_3$ | $D_4$ |
|---|---|---|---|---|---|
| 2 | 1.128 | 0.853 | 1.880 | 0 | 3.267 |
| 4 | 2.059 | 0.880 | 0.729 | 0 | 2.282 |
| 5 | 2.326 | 0.864 | 0.577 | 0 | 2.114 |
| 7 | 2.704 | 0.833 | 0.419 | 0.076 | 1.924 |

> [!QUESTION] Why is $D_3$ zero for small subgroups?
> For $n \le 6$, $3d_3/d_2 > 1$, so the lower limit would be negative.

Note:
Check one entry live: for n equal to 5, three over 2.326 times root 5 is 0.577. The zero lower limit for small subgroups means the R chart cannot flag a drop in spread until n reaches 7. A range is a noisy statistic for small samples, which is the reason.

### The X-bar and s chart {#xbar-s book=s-charts-for-the-mean-and-the-spread}

- Above about $n = 10$, the range wastes information: use $S$
- $\mathbb{E}[S] = c_4\sigma$, with $c_4 = \sqrt{2/(n-1)}\,\Gamma(n/2)/\Gamma((n-1)/2)$
- $\bar X$ chart: $\bar{\bar x} \pm A_3\bar s$, with $A_3 = 3/(c_4\sqrt n)$
- $s$ chart: $[B_3\bar s, B_4\bar s]$, with $B_{3,4} = 1 \mp 3\sqrt{1 - c_4^2}/c_4$
- For $n = 5$: $c_4 = 0.940$, $A_3 = 1.427$, $B_3 = 0$, $B_4 = 2.089$

Note:
The logic is identical to the range chart. S is biased low for sigma by the factor c4, so dividing by c4 corrects it. The standard deviation of S is sigma times the square root of one minus c4 squared, which gives the B constants. The range was used historically because operators could compute it by hand; with software, the s chart is usually preferred for larger subgroups.

### The bottle line's limits {#bottle-limits book=s-a-worked-example}

Twenty subgroups of $n = 5$ give $\bar{\bar x} = 500.80$ ml and $\bar R = 2.40$ ml.

- $\bar X$ chart: $500.80 \pm 0.577 \times 2.40$, from **499.42** to **502.18** ml
- $R$ chart: from 0 to $2.114 \times 2.40 = $ **5.07** ml
- $\hat\sigma = 2.40/2.326 = 1.032$ ml
- Next subgroup averages 502.4 ml: above the limit, so stop and look

> [!QUESTION] What if one of the twenty subgroups was itself out of control?
> Drop it and recompute. Limits from contaminated data are too wide.

Note:
This is the worked example from the book, and we return to it for capability. The limits come straight from the table. The next subgroup at 502.4 is a signal, and the operator investigates rather than adjusts blindly. The phase-one question matters in practice: the first limits are trial limits, and you revise them after removing subgroups with known causes.

# Charts for attributes

Note:
This section handles data that are counts: defective items out of n, or defects on a unit.

### p and np charts {#p-np book=s-charts-for-proportions-and-counts}

- Each item conforms or not: the count in $n$ is $\text{Bin}(n, p)$
- $p$ chart: $\bar p \pm 3\sqrt{\bar p(1-\bar p)/n}$
- $np$ chart: $n\bar p \pm 3\sqrt{n\bar p(1-\bar p)}$
- A negative lower limit is set to 0

> [!QUESTION] Which should I use, p or np?
> With constant $n$ they always agree. The $np$ chart plots a count, which operators find easier.

Note:
Both charts come from the binomial variance. With a varying sample size, the p chart is the natural one, and its limits change from point to point. A lower limit of zero means the chart cannot signal an improvement, which is a real loss: an unusually good sample is worth investigating too. Larger samples give a positive lower limit.

### c and u charts {#c-u book=s-charts-for-proportions-and-counts}

- Defects counted on a unit, such as scratches on a label roll, are Poisson
- $c$ chart: $\bar c \pm 3\sqrt{\bar c}$
- $u$ chart, for unit $i$ covering $n_i$ inspection units: $\bar u \pm 3\sqrt{\bar u/n_i}$

```mermaid
flowchart TD
  A{"What is counted?"} -->|"defective items out of n"| B["p or np chart"]
  A -->|"defects on a unit"| C{"Same size of unit?"}
  C -->|"yes"| D["c chart"]
  C -->|"no"| E["u chart"]
```

Note:
The decision is two questions. Are you counting items that fail, or flaws on an item? And for flaws, is the amount of material inspected the same each time? A u chart divides each count by its area or length, so its limits widen for small units and narrow for large ones.

# Run lengths and small shifts

Note:
This section measures every chart by how long it runs before signalling, and builds charts that catch small shifts faster.

## Average run length

### Run length is geometric {#arl book=s-average-run-length-and-runs-rules}

- Run length: points plotted until the first signal
- Each point signals with probability $p$: $\mathrm{ARL} = 1/p$
- In control: $\mathrm{ARL}_0 = 1/0.0027 \approx 370$

$$p_\delta = \Phi(-3 + \delta\sqrt n) + \Phi(-3 - \delta\sqrt n)$$

- $n = 5$, $\delta = 1$: $p_\delta = 0.222$, $\mathrm{ARL}_1 = 4.5$
- $n = 5$, $\delta = 0.5$: $\mathrm{ARL}_1 = 33.4$

Note:
ARL zero is the false-alarm side: the mean time between unnecessary stops. ARL one is the power side: how long a real shift of delta sigmas goes unnoticed. The formula for p delta is the power function of the z-test, evaluated at the shifted mean. A one-sigma shift is caught quickly with subgroups of five, but a half-sigma shift takes over thirty subgroups.

### Adding runs rules {#western-electric book=s-average-run-length-and-runs-rules}

Western Electric rules signal on any of the following, all on one side:

- One point beyond three sigma
- Two of three points beyond two sigma
- Four of five beyond one sigma
- Eight in a row

> [!QUESTION] More rules catch more shifts. What is the catch?
> Each rule is one more test. With all four, $\mathrm{ARL}_0$ falls from 370 to about 92.

Note:
This is the previous chapter's lesson in a factory. On a chart of individual values, the rules cut the time to catch a one-sigma shift from about 44 points to about 9, but they quadruple the false stops. Whether that trade is worth it depends on what a stop costs and what a missed shift costs. Neither choice is wrong; the error is not knowing which one you made.

## Charts that accumulate evidence

### The tabular CUSUM {#cusum book=s-cusum-and-ewma-charts-for-small-shifts}

$$C_i^+ = \max\{0,\ x_i - (\mu_0 + K) + C_{i-1}^+\}$$

$$C_i^- = \max\{0,\ (\mu_0 - K) - x_i + C_{i-1}^-\}$$

- Start at 0; signal when either sum exceeds $H$
- $K$ is usually half the shift to detect
- $K = 0.5\sigma$, $H = 5\sigma$: $\mathrm{ARL}_0 \approx 465$, one-sigma shift caught in about 10.4 points

Note:
A Shewhart chart uses the most recent point alone. The CUSUM adds up how far each observation sits above the target plus K. In control, each increment has negative mean, so the sum keeps resetting to zero. After a one-sigma shift each increment has mean half a sigma, so the sum climbs steadily and crosses H after about ten points. A Shewhart chart on individual values needs about 44.

### The EWMA chart {#ewma book=s-cusum-and-ewma-charts-for-small-shifts}

$$z_i = \lambda x_i + (1 - \lambda)z_{i-1}, \qquad z_0 = \mu_0$$

$$\text{steady-state limits: } \mu_0 \pm L\sigma\sqrt{\lambda/(2 - \lambda)}$$

- $\lambda = 0.1$, $L = 2.7$: $\mathrm{ARL}_0 \approx 370$, one-sigma shift caught in about 9.7 points
- $\lambda = 1$ gives back the Shewhart chart

> [!QUESTION] CUSUM or EWMA?
> They perform alike for small shifts. EWMA is easier to explain and tune with one weight.

Note:
The EWMA is a weighted average with geometrically decaying weights on past observations. Its variance settles at sigma squared times lambda over two minus lambda, so small lambda means narrow limits and strong smoothing. Matching the in-control ARL of 370 makes the comparison with the Shewhart chart fair: same false-alarm rate, about a quarter of the detection delay for a one-sigma shift.

### Detection speed at a one-sigma shift {#arl-compare book=s-cusum-and-ewma-charts-for-small-shifts}

Average run length after a one-sigma shift, on individual values:

```mermaid
xychart-beta
  title "ARL after a one-sigma shift"
  x-axis ["Shewhart", "Western Electric", "CUSUM h=5", "EWMA 0.1"]
  y-axis "Points to signal" 0 --> 50
  bar [43.9, 9, 10.4, 9.7]
```

In-control ARLs: 370, about 92, about 465, and about 370.

Note:
Read the two rows together. Western Electric rules match CUSUM and EWMA on speed but pay with a false alarm every 92 points. CUSUM and EWMA reach the same speed while keeping false alarms as rare as the plain Shewhart chart, or rarer. That is why charts that accumulate evidence are the standard choice when the shifts you care about are small.

# Capability and acceptance

Note:
This section asks two different questions: can a stable process meet its specification, and should a buyer accept a lot from a sample?

## Process capability

### Cp and Cpk {#cp-cpk book=s-process-capability}

$$C_p = \frac{\mathrm{USL} - \mathrm{LSL}}{6\sigma}, \qquad C_{pk} = \frac{\min(\mathrm{USL} - \mu,\ \mu - \mathrm{LSL})}{3\sigma}$$

- $C_p$: potential, ignoring where the mean sits
- $C_{pk}$: accounts for centring, and $C_{pk} \le C_p$
- Equal only when $\mu$ is midway between the limits
- Common target: $C_{pk} \ge 1.33$, nearer limit four sigma away

> [!WARNING]
> Control limits come from the process. Specification limits come from the customer. Never mix them.

Note:
A process can be perfectly in control and still make parts out of specification, because control is about stability and capability is about meeting a requirement. The inequality follows because the smaller of two distances is at most half their sum. A Cpk of 1.33 leaves room for the mean to wander a little before parts start failing.

### The bottle line's capability {#bottle-capability book=s-a-worked-example}

Specification 497 to 505 ml, $\bar{\bar x} = 500.80$, $\hat\sigma = 1.032$.

- $C_p = 8/(6 \times 1.032) = 1.29$
- $C_{pk} = \min(4.2, 3.8)/(3 \times 1.032) = 1.23$
- Below 1.33 because the mean sits 0.2 ml under the midpoint, 501 ml
- About 139 bottles per million outside the specification

> [!QUESTION] Should we buy a better machine?
> Not yet. Centring the fill would lift $C_{pk}$ to $C_p = 1.29$ at no cost.

Note:
This is the payoff of computing both indices. The gap between Cp and Cpk is entirely a centring problem, which an adjustment fixes. A gap in Cp itself would need less spread, which is a machine problem. The parts-per-million figure comes from the normal tails beyond 497 and 505 using the estimated sigma.

## Acceptance sampling

### A sampling plan is a test {#sampling-plan book=s-acceptance-sampling}

- Inspect $n$ items from a lot of $N$; accept if at most $c$ are defective
- With $N$ large relative to $n$:

$$P_a(p) = \sum_{d=0}^{c}\binom{n}{d}p^d(1-p)^{n-d}$$

- **Producer's risk**: $1 - P_a(\mathrm{AQL})$, a good lot rejected
- **Consumer's risk**: $P_a(\mathrm{LTPD})$, a bad lot accepted

Note:
The buyer cannot inspect everything, so the decision about a whole lot rests on a sample. The two risks are the Type I and Type II errors of this test, named after who bears them. AQL is the quality the producer is entitled to have accepted; LTPD is the quality the consumer wants rejected.

### The OC curve for n = 50, c = 1 {#oc-curve book=s-acceptance-sampling}

The probability of acceptance falls as the lot gets worse.

```mermaid
xychart-beta
  title "OC curve, n = 50, c = 1"
  x-axis "Fraction defective (%)" [0, 1, 2, 3, 4, 5, 6, 8, 10]
  y-axis "P(accept)" 0 --> 1
  line [1.0, 0.911, 0.736, 0.555, 0.4, 0.279, 0.19, 0.083, 0.034]
```

At AQL 1%, producer's risk 0.089. At LTPD 8%, consumer's risk 0.083.

Note:
One minus this curve is the power function of the test. An ideal plan would accept everything below some quality and reject everything above it, a vertical cliff. A real plan bends gradually, and a larger sample makes it steeper. This plan holds both risks under ten per cent with fifty items.

### Average outgoing quality {#aoq book=s-acceptance-sampling}

Under rectifying inspection, rejected lots are screened and defectives replaced.

$$\mathrm{AOQ}(p) = \frac{p\,P_a(p)(N - n)}{N}$$

- Good lots: few defectives to pass on
- Bad lots: mostly rejected and screened
- So AOQ peaks: the **AOQL** is the worst long-run outgoing quality

> [!QUESTION] Does sampling inspection improve the product?
> No. It sorts lots. Only process improvement lowers the incoming defect rate.

Note:
For the plan with n equal to 50, c equal to 1, and lots of 2000, the AOQ peaks at about 1.6 per cent near an incoming quality of about 3 per cent. Whatever the supplier sends, the buyer's long-run outgoing quality stays below that figure. The cost is inspection: bad lots get screened item by item, which is an incentive for the supplier to fix the process.

### Double sampling and ASN {#double-sampling book=s-acceptance-sampling}

Plan $(n_1, c_1;\ n_2, c_2)$: inspect $n_1$, find $d_1$ defective.

- $d_1 \le c_1$: accept; $d_1 > c_2$: reject
- Otherwise inspect $n_2$ more; accept if $d_1 + d_2 \le c_2$
- $\mathrm{ASN}(p) = n_1 + n_2\,P(c_1 < d_1 \le c_2)$
- Plan $(50, 1;\ 100, 3)$ at $p = 0.02$: $P_a = 0.819$, $\mathrm{ASN} = 74.6$

Note:
A double plan gives a lot in the grey zone a second chance. Clear-cut lots, very good or very bad, are settled by the first fifty items, so the average number inspected stays well below the full 150. At two per cent defective, the first sample alone accepts with probability 0.736; the second stage lifts that to 0.819 at an average cost of about 75 items. The price is a more complicated rule and an inspection load that varies from lot to lot.

# Summary

Note:
This section collects the ideas, the formulas, and a guide to which tool answers which question.

### What to remember {#summary-ideas book=s-assumptions-and-when-they-fail}

- A control chart is a z-test repeated at every point
- Measure a chart by $\mathrm{ARL}_0$ (false alarms) and $\mathrm{ARL}_1$ (delay)
- More rules mean more tests and more false alarms
- CUSUM and EWMA accumulate evidence to catch small shifts
- Capability compares a stable process with the customer's limits
- A sampling plan's OC curve is one minus a power function

> [!WARNING]
> Every ARL here assumes independent, normal points. Autocorrelated data break the false-alarm rate.

Note:
If the audience remembers one thing, it is that a chart is a test and has error rates. The assumptions slide in the book adds that estimated limits carry error, that capability needs control first, and that the OC curve needs random sampling from the lot. Autocorrelation is the failure most often met in continuous processes.

### Formulas to keep {#summary-formulas}

| Tool | Limits or formula |
|---|---|
| $\bar X$–$R$ | $\bar{\bar x} \pm A_2\bar R$; $[D_3\bar R, D_4\bar R]$ |
| $p$ / $c$ | $\bar p \pm 3\sqrt{\bar p(1-\bar p)/n}$; $\bar c \pm 3\sqrt{\bar c}$ |
| ARL | $1/p$; in control $\approx 370$ |
| EWMA | $\mu_0 \pm L\sigma\sqrt{\lambda/(2-\lambda)}$ |
| Capability | $C_p = (\mathrm{USL}-\mathrm{LSL})/6\sigma$ |
| Sampling | $P_a(p) = P(\text{Bin}(n,p) \le c)$ |

Note:
These six lines cover the exam questions in this area: compute limits from twenty subgroups, compute an ARL, compute capability, and draw an OC curve. The constants table is the one thing to have at hand rather than memorise.

### Which tool answers which question {#decision-guide}

The diagram matches the question to the tool.

```mermaid
flowchart TD
  Q{"What do you need?"} -->|"Is the process stable?"| A["Shewhart chart"]
  A -->|"Shifts are small"| B["CUSUM or EWMA"]
  Q -->|"Can it meet the specification?"| C["Cp and Cpk"]
  Q -->|"Accept this lot?"| D["Sampling plan and OC curve"]
```

Note:
Stability comes first, because capability means nothing on an unstable process. Shewhart charts suit large shifts and are easy to read; CUSUM and EWMA suit small shifts. Acceptance sampling sits at a different point in the chain, between supplier and buyer, and judges lots rather than the process.

### What comes next {#next}

- A chart compares each subgroup with one fixed target
- The next chapter models a response whose target depends on several inputs
- A graduate course proves the CUSUM optimal and treats change-point detection

> [!KEY]
> Every quality tool is a test. Ask what it costs to be wrong in each direction.

Note:
The linear model takes the fixed target of a control chart and lets it depend on inputs such as temperature, line speed, and material batch. For those who want the theory, Lorden and Moustakides showed that the CUSUM minimises the worst-case detection delay among procedures with the same false-alarm rate.
