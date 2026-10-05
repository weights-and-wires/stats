---
tier: school
minutes: 14
sources:
  - "12.pdf ch. 11–13"
questions:
  - q: "A shop's monthly sales are highest every December and lowest every February, year after year. Which time series component is this, and how is it different from a rise in sales that lasts through a three-year economic boom?"
    a: "This is the seasonal component: a fluctuation that repeats over a fixed period, here twelve months, and can be predicted once you know the calendar. A three-year rise tied to an economic boom is the cyclical component instead: it moves the series up or down for an extended, unpredictable length of time with no fixed period, driven by conditions in the wider economy rather than the calendar."
  - q: "Between 2020 and 2024 the price of a basket of goods rose, and the quantities people bought also changed, with buyers choosing less of the goods that got expensive. Would a Laspeyres index or a Paasche index tend to show the bigger price rise, and why?"
    a: "The Laspeyres index tends to show the bigger rise. It weights every year's prices by the base year's quantities, so it keeps applying the old, larger quantities of the goods that got expensive, and never lets a shift away from those goods pull the index down. The Paasche index weights by each year's own quantities, so it automatically gives less weight to the goods people bought less of, which is exactly the shift that softens the measured price rise."
  - q: "A bottling line's X-bar chart has nineteen points sitting comfortably inside the control limits and a twentieth point that lands slightly beyond the upper control limit. Should you shut down the line?"
    a: "Investigate before shutting anything down. One point outside a three-sigma control limit is a signal that an assignable cause may have entered the process, such as a stuck valve or a new batch of raw material, and it is worth checking. The chart does not say what happened, only that something worth investigating probably did. If you find and fix an identifiable cause, the process returns to being governed only by chance variation; if you find nothing, treat the single point cautiously rather than reacting to ordinary chance variation as though it were a crisis."
  - q: "Why can a manufacturing process be in control by the definition a control chart uses, and still be making a product with the wrong average size?"
    a: "A control chart only tells you whether the variation you are seeing is the ordinary chance variation the process always has, or whether an assignable cause has changed something. A process that is stable and predictable, hence in control, can still be centred on the wrong target if it was set up incorrectly from the start; being in control describes consistency, not correctness. Fixing that requires resetting the process to the right target, a different question from whether the process is behaving consistently."
---

Suppose you run Bright Springs, a small company that bottles drinking water.
Every month you record how many bottles you sold. Every year you track how
much the raw materials for a bottle cost. Every hour on the production line,
you check how much water actually went into each bottle. All three records are
observations taken in order over time, and reading each one well needs a
different idea from the same box of tools.

## The idea

### Time series and its components

Bright Springs' monthly sales, plotted month by month, form a **time series**:
a sequence of values recorded at successive, evenly spaced points in time.
Reading a time series well means picking apart four things that are mixed
together in the raw numbers.

The **trend** is the long-term direction: are sales generally rising, falling,
or holding steady across years, once you look past the month-to-month wobble?
The **seasonal component** repeats over a fixed, known period, such as a
year: Bright Springs sells more water every summer and less every winter,
whether the company is doing well or badly overall. The **cyclical
component** also rises and falls, but over a longer, less predictable
stretch tied to conditions such as a broader economic boom or downturn, with
no fixed length. The **irregular component** is what remains: one-off
shocks, such as a factory closure during a flood, that fit no pattern.

A **moving average** shows the trend through the seasonal noise: replace
each month's value with the average of it and several neighbouring months,
so the summer peaks and winter troughs cancel out and the smoother line
underneath becomes visible. Once the trend is visible, describe it with a
straight line fitted by least squares, the technique from the chapter on
fitting a line, with time as the variable on the horizontal axis.

### Index numbers

Bright Springs also wants to track how the cost of making a bottle has changed
since 2020, when it started out paying a fixed price for plastic, a cap, and a
label. An **index number** turns a changing quantity into a single number
relative to a fixed base period, with the base period set to 100, so an index
of 130 in a later year means costs are 30% higher than in the base year.

Tracking one input's price is straightforward, but Bright Springs buys many
inputs in different quantities, and a single **price index** for the whole
basket has to decide whose quantities to use as weights. The **Laspeyres
index** weights every year's prices with the base year's quantities, asking
how much this year's prices would cost if the company still bought exactly
what it bought in the base year. The **Paasche index** weights every year's
prices with that same year's quantities instead, asking how much the current
basket costs compared with what it would have cost at base-year prices. The
two rarely agree, because buying habits shift as prices shift.

India's Consumer Price Index works on the same idea at national scale: a
fixed basket of goods and services a typical household buys, priced every
month and reported relative to a base year, which is what lets a news report
say inflation is running at a given percentage.

### Statistical quality control

On the production line, every bottle should hold 500 ml of water, and no
machine fills every bottle to exactly that. Some of the wobble is **chance
variation**: small, unavoidable fluctuations from vibration, minor
temperature changes, and the machinery's own tolerances, present even when
everything works as designed. **Assignable cause variation** is different:
it comes from something identifiable going wrong, such as a worn valve or a
bad batch of caps, and it can and should be found and fixed.

A **control chart** is how you tell the two apart without guessing. Every
hour, pull a small subgroup of bottles, measure their fill volumes, and plot
the subgroup's mean and its range, the largest fill minus the smallest
within that subgroup, on two charts over time, each with a **centre line**
and **control limits** above and below it. As long as the points stay
inside the limits with no unusual pattern, the process is **in control**:
only chance variation is at work, and there is nothing to fix. A point
outside the limits signals that an assignable cause has probably entered
the process, worth investigating before it produces bottles nobody wants.

## The formulas you need

Six formulas cover everything above. In each, $t$ stands for a time index
(month 1, month 2, and so on).

The **linear trend** fitted through a time series by least squares, as in the
chapter on fitting a line, with time as the explanatory variable:

$$\hat Y_t = a + bt$$

Here $a$ is the trend's fitted value at $t = 0$ and $b$ is how much the trend
moves per time step.

A **centred moving average** of order $k$ (an odd number), which smooths a
series to reveal the trend underneath the seasonal wobble:

$$M_t = \frac{1}{k}\sum_{j=-(k-1)/2}^{(k-1)/2} Y_{t+j}$$

Here $Y_{t+j}$ is the observed value $j$ steps from time $t$, and averaging
over a full seasonal cycle cancels out the seasonal component.

The **Laspeyres price index**, comparing period 1 to base period 0:

$$P_{01}^{L} = \frac{\sum p_1 q_0}{\sum p_0 q_0} \times 100$$

Here $p_0, p_1$ are the base-period and current-period prices of each item,
and $q_0$ is the base-period quantity, used as the fixed weight for both
periods.

The **Paasche price index**:

$$P_{01}^{P} = \frac{\sum p_1 q_1}{\sum p_0 q_1} \times 100$$

The only change from Laspeyres is $q_1$, the current period's quantity, used
as the weight instead.

The **X-bar chart's three-sigma control limits**, built from several
subgroups each of size $n$, with $\bar{\bar x}$ the mean of the subgroup means
and $\bar R$ the mean of the subgroup ranges:

$$UCL = \bar{\bar x} + A_2 \bar R, \qquad LCL = \bar{\bar x} - A_2 \bar R$$

$A_2$ is a constant fixed by the subgroup size $n$ and read from a standard
table.

The **R chart's control limits**, tracking the subgroup range itself:

$$UCL_R = D_4 \bar R, \qquad LCL_R = D_3 \bar R$$

$D_3$ and $D_4$ are constants from the same table, also fixed by $n$.

## A worked example

Bright Springs samples 4 bottles every hour from the filling line and records
the fill volume in millilitres. Over five hours, the subgroups are:

| Hour | Fills (ml) | Mean | Range |
|---|---|---|---|
| 1 | 499, 501, 500, 500 | 500.0 | 2 |
| 2 | 498, 502, 501, 499 | 500.0 | 4 |
| 3 | 501, 499, 500, 502 | 500.5 | 3 |
| 4 | 500, 498, 501, 499 | 499.5 | 3 |
| 5 | 509, 511, 508, 510 | 509.5 | 3 |

**Step 1.** Compute the grand mean, the mean of the five subgroup means.

$$\bar{\bar x} = \frac{500.0+500.0+500.5+499.5+509.5}{5} = \frac{2509.5}{5} = 501.9 \text{ ml}$$

**Step 2.** Compute the mean range.

$$\bar R = \frac{2+4+3+3+3}{5} = \frac{15}{5} = 3.0 \text{ ml}$$

**Step 3.** Look up the constants for a subgroup of size $n = 4$: $A_2 =
0.729$, $D_3 = 0$, $D_4 = 2.282$.

**Step 4.** Compute the X-bar chart's limits.

$$UCL = 501.9 + 0.729 \times 3.0 = 501.9 + 2.19 = 504.09 \text{ ml}$$

$$LCL = 501.9 - 2.19 = 499.71 \text{ ml}$$

**Step 5.** Compute the R chart's limits.

$$UCL_R = 2.282 \times 3.0 = 6.85 \text{ ml}, \qquad LCL_R = 0 \times 3.0 = 0$$

**Step 6.** Plot and read. Hour 5's mean, 509.5 ml, sits far above the
upper control limit of 504.09, while its range, 3 ml, is unremarkable. Hours
1 to 3 sit inside the X-bar chart's limits, and hour 4, at 499.5, dips 0.21
ml below the lower limit of 499.71. That marginal point is an artefact of
hour 5: its high mean pulls the centre line up. Limits belong to hours when
the process was in control, so drop hour 5 and recompute: hours 1 to 4 give
$500.0 \pm 2.19$, or 497.81 to 502.19, and all four means sit inside. All
five ranges, 2 to 4, sit inside the R chart's limits of 0 to 6.85.

The signal is in the X-bar chart, not the R chart: the process shifted to a
higher average fill without becoming less consistent, pointing towards
something like a valve stuck partly open rather than a new source of random
variation. Bright Springs should stop the line and inspect the filling valve
used in hour 5, not the whole machine.

## Common mistakes

- **Mixing up seasonal and cyclical.** A pattern that returns at the same
  point every year is seasonal. A multi-year swing tied to the wider economy,
  with no fixed length, is cyclical. Confusing the two forecasts a boom to
  end exactly twelve months after it starts.
- **Weighting a price index with the wrong period's quantities.** Using this
  year's quantities in a Laspeyres index, or the base year's quantities in a
  Paasche index, produces a number that is neither index and is not
  comparable with anyone else's figures.
- **Treating the control limits as a target.** The control limits describe
  what chance variation alone produces; they are not a specification range
  set by an engineer. A bottle can sit inside the control limits and still
  fail the company's specification for an acceptable fill.
- **Reacting to a process that is stable but wrong.** A process that is in
  control, with every point inside the limits, can still be centred on the
  wrong average. Being in control means the variation is predictable, not
  that the average is correct.
- **Chasing chance variation.** Adjusting the machine every time a point
  moves slightly, without an assignable cause behind it, adds a new source
  of variation and tends to make the process less consistent, not more.

## Stepping up

This tier treated every observation as independent once trend and season were
explained away, and it never asked what a control chart's three-sigma limits
assume about the data feeding it, or why the standard error formulas from
earlier chapters cannot be used on Bright Springs' monthly sales without
adjustment. The undergraduate tier removes that assumption directly: it shows
how much a mean's variance grows when consecutive observations are
correlated, gives the condition, stationarity, under which a time series can
be analysed at all, and works through the simplest dependent model, in which
each value is built directly from the one before it.
