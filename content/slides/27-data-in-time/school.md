---
title: Data in time
subtitle: Trends, seasons, index numbers, and control charts
notes: |
  Every record your company keeps arrives in order: sales by the month, costs by the year, measurements by the hour. Today we read those records well, using one bottling company's books as the running example, and we finish with a chart that tells a factory when to stop the line.
---

# Introduction

One company, three records, one box of tools.

Note:
We open with a business you can picture and the three records it keeps. Each record needs a different idea, and together they set the plan for the hour.

### Three records at Bright Springs {#three-records book=s-the-idea video=three-records}

Bright Springs bottles drinking water and keeps three records:

- **Monthly sales:** is the business growing?
- **Yearly input costs:** how much dearer is a bottle to make?
- **Hourly fill volumes:** is the machine filling 500 ml?

> [!KEY]
> The chapter's question: what changes when the observations arrive in order?

Note:
Picture a small water-bottling firm. It logs sales every month, the price of plastic, caps, and labels every year, and the fill of a few bottles every hour. All three are records taken in order over time. Ask the room which record they would look at first if a customer complained about half-empty bottles. That question is where we finish; we start with sales.

### What you already know {#already-know book=s-the-idea}

- The mean and the range of a set of numbers
- A least-squares line through a scatter of points
- About 99.7% of a normal distribution lies within three standard deviations

> [!QUESTION] Why not treat the monthly sales as an ordinary sample?
> The order carries information. Six falling months in a row is a different fact from any one month's total.

Note:
Three tools from earlier chapters come back today. The least-squares line becomes a trend line, with time on the horizontal axis. The three-standard-deviation rule becomes the control limits on a quality chart. The callout is the idea behind the whole chapter: when values arrive in order, which value came first matters, and a method that ignores order throws that information away.

### The road ahead {#roadmap}

We follow Bright Springs' three records in turn.

```mermaid
flowchart LR
  A["Sales: trend and season"] --> B["Costs: index numbers"]
  B --> C["Fill volumes: control charts"]
  C --> D["Summary"]
```

Note:
Here is the plan. First we pull a sales record apart into a trend, a season, and the rest. Second, we turn a basket of changing input prices into one number, an index. Third, we build a control chart for the filling line and use it on five hours of real measurements. We close with the formulas to keep.

# Reading a time series

Separate the long-run direction from the wobble around it.

Note:
The first record is monthly sales. Before we fit anything, we name the four things mixed together in the raw numbers, then learn two tools that reveal the trend.

## Components and smoothing

### Four components in one line {#components book=s-the-idea video=components}

A **time series** is a sequence of values at evenly spaced times.

```mermaid
flowchart LR
  Y["Observed sales"] --> T["Trend: long-run direction"]
  Y --> S["Seasonal: fixed period"]
  Y --> C["Cyclical: no fixed length"]
  Y --> I["Irregular: one-off shocks"]
```

> [!QUESTION] How do I tell seasonal from cyclical?
> Seasonal returns at the same point every year. Cyclical follows the wider economy, with no fixed length.

Note:
Monthly sales mix four things. The trend is the direction over years. The seasonal part repeats on a fixed calendar: Bright Springs sells more every summer. The cyclical part also rises and falls, but over an unpredictable stretch tied to booms and downturns. The irregular part is the rest, such as a flood that shuts the factory for a week. Stress the seasonal and cyclical distinction, because mixing them up forecasts a boom to end exactly twelve months after it starts.

### A moving average reveals the trend {#moving-average book=s-the-formulas-you-need video=smoothing}

Replace each value with the average of it and its neighbours:

$$M_t = \frac{1}{k}\sum_{j=-(k-1)/2}^{(k-1)/2} Y_{t+j}$$

- $k$ is the window length, here an odd number
- A window of one full season holds every season once
- Summer highs and winter lows cancel inside each average

> [!QUESTION] Why must the window match the season?
> A shorter window holds the summer in some averages and not others, so the wobble survives.

Note:
A moving average slides a window along the series and averages what it sees. The trick is choosing the window to be exactly one season long. Then every window contains one summer and one winter, and they cancel. A three-quarter average on quarterly data still rises and falls with the seasons, because some windows catch the summer quarter and some miss it. Next, what to do when the season has an even length, such as four quarters.

### Centring a four-quarter average {#centred-average book=d-moving-averages-when-the-season-has-an-even-length}

Quarterly sales, in thousands of bottles; Q2 is always the peak.

| Quarter | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| 2023 | 30 | 52 | 44 | 26 |
| 2024 | 34 | 58 | 48 | 30 |

- Four-quarter totals: 152, 156, 162, 166, 170
- Centre by pairing: $(152 + 156)/8 = 38.5$ for Q3 2023
- Trend: 38.5, 39.75, 41, 42

> [!WARNING]
> A moving average has no value at the ends: here you lose two quarters at each end.

Note:
A four-quarter average lands between two quarters, between Q2 and Q3, where no real quarter sits. The fix is to average two neighbouring four-quarter averages, which is the same as adding two neighbouring totals and dividing by eight. The trend rises by about a thousand bottles a quarter. Stress the warning: the most recent quarters, the ones a manager cares about most, are exactly where the moving average is missing.

## The trend line

### Fitting a straight trend line {#trend-line book=d-fitting-a-trend-line-with-coded-years}

Code the years so the middle year is $t = 0$; then $\sum t = 0$ and

$$\hat Y_t = a + bt, \qquad a = \bar y, \quad b = \frac{\sum ty}{\sum t^2}$$

```mermaid
xychart-beta
  title "Yearly sales and trend, thousands"
  x-axis "Year" [2018, 2019, 2020, 2021, 2022, 2023, 2024]
  y-axis "Bottles, thousands" 35 --> 60
  bar [42, 45, 43, 49, 52, 54, 58]
  line [40.96, 43.64, 46.32, 49.00, 51.68, 54.36, 57.04]
```

$\hat Y_t = 49 + 2.679t$; for 2025, $\hat Y_4 = 59.71$ thousand.

> [!QUESTION] Is 59,710 bottles a promise for 2025?
> No. It is the trend's value. Seven points know nothing about next summer.

Note:
This is the least-squares line from the chapter on fitting a line, with time as the explanatory variable. Coding the years from the middle, minus three to plus three, makes the sum of t zero, so a is the mean, 343 over 7, which is 49, and b is 75 over 28, about 2.68 thousand bottles a year. The 2020 bar sits below the line: that dip is the irregular component, perhaps a bad summer. With an even number of years, code them minus five, minus three, and so on, and double the slope to get the change per year. Bridge: sales were one record; the second is what Bright Springs pays for its inputs.

# Index numbers

One number for how much dearer a whole basket has become.

Note:
The second record is input costs. Bright Springs buys plastic, caps, and labels in different amounts, and we want one number for how much dearer the whole basket is.

### Laspeyres and Paasche {#laspeyres-paasche book=s-the-formulas-you-need video=laspeyres-paasche}

An **index number** sets a base period to 100; an index of 130 means 30% higher.

$$P_{01}^{L} = \frac{\sum p_1 q_0}{\sum p_0 q_0} \times 100 \qquad \text{(base-year quantities)}$$

$$P_{01}^{P} = \frac{\sum p_1 q_1}{\sum p_0 q_1} \times 100 \qquad \text{(current-year quantities)}$$

> [!QUESTION] Why do the quantities matter at all?
> Plastic matters more than labels if you buy far more of it. The quantities are the weights.

Note:
For one input, an index is a ratio times 100. For a basket, you must weight each price by how much you buy, and the question is whose quantities. Laspeyres keeps the base year's shopping list and prices it at this year's prices. Paasche uses this year's shopping list. The only difference between the formulas is q zero against q one. The next slide puts numbers on both.

### Bright Springs' basket, 2020 to 2024 {#basket book=d-why-laspeyres-usually-runs-above-paasche}

| Input | $p_0$ | $q_0$ | $p_1$ | $q_1$ |
|---|---|---|---|---|
| Plastic, per 10 kg | 100 | 50 | 150 | 40 |
| Caps, per 1,000 | 40 | 20 | 44 | 22 |
| Labels, per 1,000 | 20 | 30 | 22 | 33 |

- Laspeyres: $9040/6400 \times 100 = 141.25$
- Paasche: $7694/5540 \times 100 = 138.88$
- Fisher's ideal index: $\sqrt{141.25 \times 138.88} = 140.06$

> [!QUESTION] Which one is right?
> Both. They answer different questions about different shopping lists.

Note:
Plastic rose by half; caps and labels by a tenth. Bright Springs responded by switching to lighter bottles, so it bought less plastic and more of everything else. Laspeyres says costs rose 41.3%; Paasche says 38.9%. Fisher's ideal index splits the difference with a geometric mean. Neither of the first two is wrong. The next slide explains why Laspeyres usually comes out higher.

### Why Laspeyres usually runs higher {#why-laspeyres-higher book=d-why-laspeyres-usually-runs-above-paasche}

- Buyers buy less of what got relatively dearer
- Base-year weights overweight the goods whose prices rose most
- Laspeyres tends to overstate a price rise; Paasche tends to understate it

> [!QUESTION] Then why is India's CPI a fixed-basket index?
> A fixed basket needs one expensive household survey. Paasche would need a fresh basket every period.

> [!TIP]
> Deflate pay: ₹22,500 with CPI at 120 is ₹18,750 in base-year rupees.

Note:
The pattern is general. People substitute away from what has become expensive, so the old shopping list is heavy in exactly the goods that rose most. That is why a Laspeyres index tends to overstate the rise in the cost of living. National offices accept that because the basket comes from one survey and is then priced every month. The tip shows the most common use of a price index at work: turning a pay rise into a real pay rise. A wage that rose from ₹18,000 to ₹22,500 is up 25% on the pay slip but only 4.2% in 2020 rupees.

# Statistical quality control

Chance variation, or something worth fixing?

Note:
The third record is the hourly fill volume. Here time matters in the most practical way: we want to notice a problem on the line within the hour, not at the end of the month.

## Control charts

### Chance or an assignable cause {#chance-or-cause book=s-the-idea video=chance-or-cause}

No machine fills every bottle to exactly 500 ml.

```mermaid
flowchart TD
  P["Subgroup mean plotted"] --> Q{"Inside the limits, no odd pattern?"}
  Q -->|Yes| C["Chance variation: leave it alone"]
  Q -->|No| A["Assignable cause likely: investigate"]
```

> [!WARNING]
> Adjusting the machine for every small wobble adds variation; it does not remove it.

Note:
Some wobble is chance variation: vibration, temperature, the tolerances of the machinery. It is present even when everything works. Assignable cause variation comes from something you can name, such as a worn valve or a bad batch of caps, and it should be found and fixed. A control chart is the rule for telling the two apart without guessing. Stress the warning: chasing chance variation makes a process worse, which surprises many managers.

### The X-bar and R charts {#xbar-r-charts book=s-the-formulas-you-need}

Each hour, measure a subgroup of $n$ bottles; plot its mean and its range.

$$UCL = \bar{\bar x} + A_2 \bar R, \qquad LCL = \bar{\bar x} - A_2 \bar R$$

$$UCL_R = D_4 \bar R, \qquad LCL_R = D_3 \bar R$$

- $\bar{\bar x}$: mean of the subgroup means; $\bar R$: mean of the ranges
- $A_2$, $D_3$, $D_4$: constants read from a table for each $n$

> [!QUESTION] Why the range and not the standard deviation?
> In the 1920s a range took seconds by hand. Each table constant converts it into a standard-deviation estimate.

Note:
Two charts run side by side. The X-bar chart watches the average fill; the R chart watches the consistency within each subgroup. Each has a centre line and limits above and below. The constants come from a table, and the next slide shows they are not magic. Walter Shewhart designed these charts for factory floors where nobody had a calculator, which is why the range appears instead of a standard deviation.

### Where the three-sigma limits come from {#three-sigma book=d-where-the-three-sigma-limits-come-from}

A subgroup mean has standard deviation $\sigma/\sqrt n$, and $\sigma \approx \bar R/d_2$:

$$\bar{\bar x} \pm 3\frac{\bar R/d_2}{\sqrt n}, \qquad A_2 = \frac{3}{d_2\sqrt n} = \frac{3}{2.059 \times 2} = 0.729$$

- Three sigma: a false alarm about once in 370 subgroups
- Two sigma: about once in 22, a needless shutdown most days

> [!QUESTION] Can a chart miss a small, steady drift?
> Yes. Run rules help: eight points in a row on either side of the centre has chance 1/128 by chance alone.

Note:
Here is the reasoning behind the table. In control, a subgroup mean of four bottles varies with standard deviation sigma over root n, and about 99.73% of a normal distribution lies within three of those. The range estimates sigma through the constant d two, which is 2.059 for four bottles. Put it together and A two is 0.729. Why three and not two? At one subgroup an hour, two-sigma limits raise a false alarm about once a day, and workers learn to ignore the chart.

## Five hours on the filling line

### Five hours on the filling line {#worked-data book=s-a-worked-example video=xbar-limits}

Bright Springs samples 4 bottles every hour.

| Hour | Fills (ml) | Mean | Range |
|---|---|---|---|
| 1 | 499, 501, 500, 500 | 500.0 | 2 |
| 2 | 498, 502, 501, 499 | 500.0 | 4 |
| 3 | 501, 499, 500, 502 | 500.5 | 3 |
| 4 | 500, 498, 501, 499 | 499.5 | 3 |
| 5 | 509, 511, 508, 510 | 509.5 | 3 |

For $n = 4$: $A_2 = 0.729$, $D_3 = 0$, $D_4 = 2.282$.

$$\bar{\bar x} = \frac{2509.5}{5} = 501.9, \qquad \bar R = \frac{15}{5} = 3.0$$

$$UCL = 501.9 + 0.729 \times 3.0 = 504.09, \qquad LCL = 501.9 - 2.19 = 499.71$$

- R chart: $UCL_R = 2.282 \times 3.0 = 6.85$, $LCL_R = 0$
- All five ranges, 2 to 4, sit inside 0 to 6.85

Note:
Here are five hours of measurements, four bottles at a time. Ask the room what they notice before computing anything: most people spot hour 5, where every bottle is about ten millilitres over, while its range is ordinary. Then compute. The grand mean is 2509.5 over 5, so 501.9 millilitres, and the mean range is 15 over 5, so 3. The X-bar limits are 501.9 plus or minus 0.729 times 3, which is 2.19, giving 499.71 to 504.09. D three is zero for small subgroups, so the R chart runs from zero to 6.85, and every range sits inside it. Next, we plot the means.

### Reading the X-bar chart {#read-chart book=s-a-worked-example video=read-charts}

The subgroup means plotted against the limits:

```mermaid
xychart-beta
  title "X-bar chart, fill volume in ml"
  x-axis "Hour" [1, 2, 3, 4, 5]
  y-axis "Subgroup mean, ml" 498 --> 511
  line [500.0, 500.0, 500.5, 499.5, 509.5]
  line [504.09, 504.09, 504.09, 504.09, 504.09]
  line [501.9, 501.9, 501.9, 501.9, 501.9]
  line [499.71, 499.71, 499.71, 499.71, 499.71]
```

Hour 5, at 509.5, sits far above the upper limit; hour 4, at 499.5, dips 0.21 below the lower limit.

Note:
The three flat lines are the upper limit, the centre line, and the lower limit. Hour 5 is an unmistakable signal, more than five millilitres above the upper limit. Look carefully at hour 4 as well: 499.5 is a fifth of a millilitre below the lower limit of 499.71. That is a marginal point, and the next slide explains why it is there and what to do about it.

### The verdict {#verdict book=s-a-worked-example video=read-charts}

- The signal is in the X-bar chart, not the R chart
- The average shifted up; consistency did not change
- Likely cause: a valve stuck partly open in hour 5
- Action: stop the line and inspect that valve, not the whole machine

> [!QUESTION] Should hour 5 count when setting the limits?
> No. Its 509.5 drags the centre up. Drop it, and hours 1 to 4 give $500.0 \pm 2.19$: 497.81 to 502.19, with hour 4 inside.

Note:
A shift in the mean with an unchanged range points to something that moved the whole fill up at once, like a stuck valve, rather than a new source of random wobble. So the chart tells you where to look. The callout is a point practitioners care about: limits should come from hours when the process was in control. Hour 5 inflated the grand mean, which pulled the lower limit up past hour 4. Recompute without it and hour 4 sits inside, while hour 5 is still far outside.

## Common mistakes

### Common mistakes {#mistakes book=s-common-mistakes video=mistakes}

- Calling a multi-year economic swing seasonal
- Using the wrong period's quantities in a price index
- Treating control limits as a specification target
- Trusting a process because it is in control
- Adjusting the machine for every small wobble

> [!QUESTION] How can a process be in control and still wrong?
> In control means the variation is predictable. A line set up at 495 ml can be perfectly consistent and consistently short.

Note:
Five mistakes come up again and again. The first two we met in the earlier sections. The third and fourth are about what control limits mean: they describe what chance variation produces, not what the customer or the engineer requires. Being in control is a statement about consistency, not about correctness. The fifth is the over-adjustment trap from the chance-or-cause slide. That completes the three records; next, the summary.

# Summary

What to keep, and where the story goes next.

Note:
We close with the key ideas, the formulas on one page, a guide to which tool fits which record, and what the next tier and the next chapter pick up.

### Key ideas {#key-ideas}

- A time series mixes trend, season, cycle, and irregular shocks
- A moving average over one full season reveals the trend
- Laspeyres weights with base-year quantities; Paasche with current-year ones
- Control limits separate chance variation from an assignable cause
- In control means consistent, not on target

> [!KEY]
> When data arrive in order, the order is information.

Note:
Five ideas carry the chapter. Read them back to the room and ask which one they expect to use first at work. For most people it is either the index-number idea, through inflation and pay, or the control chart, through any process that is measured regularly. The key callout is the sentence to remember from today.

### Formulas to remember {#formulas}

The following table collects the six formulas and the question each answers.

| Tool | Formula | Answers |
|---|---|---|
| Linear trend | $\hat Y_t = a + bt$ | Long-run direction |
| Moving average | $M_t = \frac1k \sum_j Y_{t+j}$, $k$ = one season | Trend under the season |
| Laspeyres | $\sum p_1 q_0 / \sum p_0 q_0 \times 100$ | Old basket, prices today |
| Paasche | $\sum p_1 q_1 / \sum p_0 q_1 \times 100$ | Today's basket, old prices |
| X-bar limits | $\bar{\bar x} \pm A_2 \bar R$ | Has the average shifted? |
| R limits | $D_3 \bar R$ to $D_4 \bar R$ | Has the spread changed? |

Note:
Here are the six formulas on one page, with the question each one answers, which doubles as a guide to which tool to reach for. Want the direction of a series through its seasonal wobble? Smooth it, then fit a trend line. Want one number for how a basket's prices moved? Build an index and say which weights you used. Want to know whether a process has changed? Put it on the two control charts.

### What comes next {#whats-next book=s-stepping-up video=where-next}

- So far, each value was independent once trend and season were removed
- Next level: neighbouring values depend on each other, inflating the variance of a mean
- Next chapter, *Statistics inside language models*: where these ideas went once machines took over the estimating

> [!QUESTION] Does dependence break the control chart?
> It can. If one hour resembles the last, the limits come out too narrow and false alarms rise.

Note:
One assumption sat quietly under everything today: once the trend and season are removed, each value is independent of the one before. The undergraduate tier removes that assumption and measures what dependence costs. The chapter ends the book's statistical story too: the final chapter asks where all these ideas went once machines started doing most of the estimating. Thank the room and take questions.
