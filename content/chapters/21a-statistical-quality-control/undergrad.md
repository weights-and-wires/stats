---
tier: undergrad
minutes: 24
sources:
  - "Montgomery, Introduction to Statistical Quality Control, ch. 5–7, 9, 15"
  - "Gupta & Kapoor, Fundamentals of Applied Statistics, ch. 1"
  - "Wackerly §10.2"
questions:
  - q: "An $\\bar X$ chart with three-sigma limits is in control throughout. What is the average run length, and what is the chance of at least one false alarm in 100 subgroups?"
    a: "When the process is in control and $\\bar X$ is normal, each point falls outside $\\mu_0 \\pm 3\\sigma/\\sqrt n$ with probability $\\alpha = 2\\{1 - \\Phi(3)\\} = 0.0027$. The run length until the first signal is geometric with success probability $\\alpha$, so its mean is $1/\\alpha \\approx 370$ subgroups. The points are independent, so the chance of no false alarm in 100 subgroups is $(1-0.0027)^{100} \\approx 0.763$, and the chance of at least one is about $0.237$. This is the family-wise error rate of the previous chapter, applied to a test repeated in time."
  - q: "Derive the $\\bar X$ chart constant $A_2$ for subgroups of size $n$, and compute it for $n = 5$ given $d_2 = 2.326$."
    a: "For a normal sample of size $n$, the range satisfies $\\mathbb{E}[R] = d_2\\sigma$, so $\\hat\\sigma = \\bar R/d_2$ estimates $\\sigma$ without bias. The three-sigma limits for $\\bar X$ are $\\mu \\pm 3\\sigma/\\sqrt n$, and substituting the estimates gives $\\bar{\\bar x} \\pm 3\\bar R/(d_2\\sqrt n)$. The constant is therefore $A_2 = 3/(d_2\\sqrt n)$. For $n = 5$, $A_2 = 3/(2.326 \\times 2.236) = 0.577$."
  - q: "Why is $C_{pk}$ never larger than $C_p$, and when are they equal?"
    a: "$C_p = (\\mathrm{USL} - \\mathrm{LSL})/6\\sigma$ divides the full width of the specification by the process spread. $C_{pk} = \\min(\\mathrm{USL} - \\mu, \\mu - \\mathrm{LSL})/3\\sigma$ uses only the distance to the nearer limit. The two distances add to the full width, so the smaller is at most half of it, which gives $C_{pk} \\le C_p$. They are equal exactly when the two distances are equal, that is, when the process mean sits at the midpoint of the specification."
  - q: "For the sampling plan $n = 50$, $c = 1$, what are the producer's risk at an AQL of 1% and the consumer's risk at an LTPD of 8%?"
    a: "The probability of accepting a lot with fraction defective $p$ is $P_a(p) = (1-p)^{50} + 50p(1-p)^{49}$. At $p = 0.01$, $P_a = 0.911$, so the producer's risk, the chance of rejecting a good lot, is $1 - 0.911 = 0.089$. At $p = 0.08$, $P_a = 0.083$, and that is the consumer's risk, the chance of accepting a bad lot."
  - q: "Why does a CUSUM chart detect a one-sigma shift in about 10 observations when a Shewhart chart on individual values needs about 44?"
    a: "A Shewhart chart decides from the most recent point alone, so a one-sigma shift moves each point only one standard deviation towards a limit three standard deviations away, and each point signals with probability about 0.023. A CUSUM adds up the excesses $x_i - \\mu_0 - K$ over successive points. Under a shift of one sigma each term has mean $0.5\\sigma$ when $K = 0.5\\sigma$, so the sum drifts upwards steadily and crosses $H = 5\\sigma$ after about 10 points. Accumulating evidence across observations is what buys the speed."
---

A control chart is a hypothesis test, repeated every time the operator plots
a point. This tier derives the limits of the standard charts, measures each
chart by its average run length, builds charts that accumulate evidence for
small shifts, and treats acceptance sampling as a test whose power function
has its own name.

## What you already know

- If $X_1,\dots,X_n$ are independent $N(\mu, \sigma^2)$, then $\bar X \sim N(\mu, \sigma^2/n)$.
- $\text{Bin}(n, p)$ has variance $np(1-p)$, and a Poisson count has variance equal to its mean.
- The number of independent trials to the first success is geometric with mean $1/p$.
- $m$ independent level-$\alpha$ tests of true nulls raise at least one false alarm with probability $1 - (1-\alpha)^m$.
- The power function $\beta(\theta)$ is the probability of rejecting $H_0$ at $\theta$.

## Chance causes, assignable causes, and subgroups

Walter Shewhart split variation into two kinds. **Chance causes** are the many
small, stable influences every process has. A process running with chance
causes alone is **in statistical control**: its output behaves like
independent draws from one fixed distribution. **Assignable causes** are
identifiable events, such as a worn nozzle or a bad batch of raw material,
that shift the mean or inflate the spread.

You monitor through **rational subgroups**: small samples, often $n = 4$ or
$5$, taken close together in time. Within a subgroup only chance causes act,
so its spread estimates $\sigma$, and the chart looks for change between
subgroups.

## The control chart as a repeated test

Plot the subgroup mean $\bar x_i$ against time, with a centre line at $\mu_0$
and limits

$$\mathrm{UCL} = \mu_0 + 3\frac{\sigma}{\sqrt n}, \qquad \mathrm{LCL} = \mu_0 - 3\frac{\sigma}{\sqrt n}$$

Each point is a two-sided test of $H_0\colon \mu = \mu_0$ with $z$-statistic
$(\bar x_i - \mu_0)/(\sigma/\sqrt n)$ and critical value 3. With normal data
its size is $\alpha = 2\{1 - \Phi(3)\} = 0.0027$. The three-sigma limits are a
convention: a point outside them is rare enough to justify stopping the line.

## Charts for the mean and the spread

You estimate $\mu$ and $\sigma$ from $m = 20$ to $25$ subgroups
taken while the process seems in control. The grand mean $\bar{\bar x}$
estimates $\mu$. For $\sigma$, use the subgroup ranges: for a
normal sample of size $n$, $\mathbb{E}[R] = d_2\sigma$ and
$\operatorname{sd}(R) = d_3\sigma$, where $d_2$ and $d_3$ depend only on $n$.
So $\hat\sigma = \bar R/d_2$, and substituting into the limits gives the
**$\bar X$–$R$ chart**:

$$\bar X\text{ chart: } \bar{\bar x} \pm A_2\bar R, \qquad R\text{ chart: } [D_3\bar R,\ D_4\bar R]$$

with $A_2 = 3/(d_2\sqrt n)$, $D_3 = \max(0,\ 1 - 3d_3/d_2)$, and
$D_4 = 1 + 3d_3/d_2$. The following table lists the constants, computed from
the moments of the normal range. For $n \le 6$ the $R$ chart has no lower limit.

| $n$ | $d_2$ | $d_3$ | $A_2$ | $D_3$ | $D_4$ |
|---|---|---|---|---|---|
| 2 | 1.128 | 0.853 | 1.880 | 0 | 3.267 |
| 4 | 2.059 | 0.880 | 0.729 | 0 | 2.282 |
| 5 | 2.326 | 0.864 | 0.577 | 0 | 2.114 |
| 7 | 2.704 | 0.833 | 0.419 | 0.076 | 1.924 |

For subgroups above about 10, the range wastes information, so you use $S$.
Since $\mathbb{E}[S] = c_4\sigma$ with
$c_4 = \sqrt{2/(n-1)}\,\Gamma(n/2)/\Gamma((n-1)/2)$, the **$\bar X$–$s$ chart**
uses $\bar{\bar x} \pm A_3\bar s$ and $[B_3\bar s,\ B_4\bar s]$, with
$A_3 = 3/(c_4\sqrt n)$ and $B_{3,4} = 1 \mp 3\sqrt{1 - c_4^2}/c_4$, the lower
one floored at 0. For $n = 5$, $c_4 = 0.940$, $A_3 = 1.427$, $B_3 = 0$, and
$B_4 = 2.089$.

## Charts for proportions and counts

When each item is conforming or not, the count of nonconforming items in a
subgroup of $n$ is $\text{Bin}(n, p)$. The **$p$ chart** plots the fraction
$\hat p_i$ against
$\bar p \pm 3\sqrt{\bar p(1-\bar p)/n}$, and the **$np$ chart** plots the count against $n\bar p \pm 3\sqrt{n\bar p(1-\bar p)}$. Defects counted on a unit,
such as scratches on a label roll, are Poisson. The
**$c$ chart** uses $\bar c \pm 3\sqrt{\bar c}$, and the **$u$ chart**, for
defects per unit when unit $i$ covers $n_i$ inspection units, uses
$\bar u \pm 3\sqrt{\bar u/n_i}$. A negative lower limit is set to 0.

## Average run length and runs rules

The **run length** is the number of points plotted until the first signal.
If each point signals independently with probability $p$, it is geometric, and
the **average run length** is $\mathrm{ARL} = 1/p$. In control,
$p = 0.0027$ and $\mathrm{ARL}_0 \approx 370$. After the mean shifts by
$\delta\sigma$, an $\bar X$ chart with subgroups of $n$ signals with probability

$$p_\delta = \Phi(-3 + \delta\sqrt n) + \Phi(-3 - \delta\sqrt n)$$

For $n = 5$ and $\delta = 1$, $p_\delta = 0.222$ and $\mathrm{ARL}_1 = 4.5$. For
$\delta = 0.5$, $\mathrm{ARL}_1 = 33.4$: small shifts take a long time to show.

The **Western Electric rules** add sensitivity. Besides one point beyond three
sigma, they signal on two of three points beyond two sigma, four of five
beyond one sigma, or eight in a row, all on one side. Each rule is one more test, and false alarms add up as in
[Many tests at once](/book/21-many-tests-at-once): with all four rules,
$\mathrm{ARL}_0$ falls from 370 to about 92. On individual values, a one-sigma
shift is caught in about 9 points instead of 44, at the price of four times as
many false stops.

## CUSUM and EWMA charts for small shifts

A Shewhart chart uses the most recent point alone. Accumulating evidence catches
small shifts faster. For individual values $x_i$ with known
$\sigma$, the tabular **CUSUM** keeps two running sums,

$$C_i^+ = \max\{0,\ x_i - (\mu_0 + K) + C_{i-1}^+\}, \qquad C_i^- = \max\{0,\ (\mu_0 - K) - x_i + C_{i-1}^-\}$$

starting at 0, and signals when either exceeds $H$. The reference value $K$ is
usually half the shift to detect. With $K = 0.5\sigma$ and
$H = 5\sigma$, $\mathrm{ARL}_0 \approx 465$ and a one-sigma shift is caught in
about 10.4 points, against 43.9 for a Shewhart chart on individual values.

The **EWMA** chart smooths instead: $z_i = \lambda x_i + (1-\lambda)z_{i-1}$, with
$z_0 = \mu_0$ and $0 < \lambda \le 1$. Its variance approaches
$\sigma^2\lambda/(2-\lambda)$, so the steady-state limits are
$\mu_0 \pm L\sigma\sqrt{\lambda/(2-\lambda)}$. With $\lambda = 0.1$ and $L = 2.7$,
$\mathrm{ARL}_0 \approx 370$, as for the Shewhart chart, and a one-sigma shift
is caught in about 9.7 points. With $\lambda = 1$ it is the Shewhart chart.

## Process capability

A process in control can still make parts outside the customer's
specification limits $\mathrm{LSL}$ and $\mathrm{USL}$. Capability indices
compare the two:

$$C_p = \frac{\mathrm{USL} - \mathrm{LSL}}{6\sigma}, \qquad C_{pk} = \frac{\min(\mathrm{USL} - \mu,\ \mu - \mathrm{LSL})}{3\sigma}$$

$C_p$ measures potential, and $C_{pk}$ accounts for centring: $C_{pk} \le C_p$ with
equality only when $\mu$ sits midway between the limits. A common target is
$C_{pk} \ge 1.33$, which puts the nearer limit four sigma from the mean.

## Acceptance sampling

A buyer inspects a random sample of $n$ from a lot of $N$ items and accepts
the lot if at most $c$ are defective. This **single sampling plan** $(n, c)$
is a test of lot quality. With $N$ large relative to
$n$, the probability of acceptance at fraction defective $p$ is

$$P_a(p) = \sum_{d=0}^{c} \binom{n}{d} p^d (1-p)^{n-d}$$

Plotted against $p$, this is the **operating characteristic (OC) curve**, and
$1 - P_a(p)$ is the test's power function. Two points pin a plan down.
At the **acceptable quality level** (AQL), the **producer's risk** is
$1 - P_a(\mathrm{AQL})$, the chance a good lot is rejected. At the **lot
tolerance percent defective** (LTPD), the **consumer's risk** is
$P_a(\mathrm{LTPD})$, the chance a bad lot is accepted.

Under **rectifying inspection**, every rejected lot is screened completely and
its defectives replaced. The **average outgoing quality** is then
$\mathrm{AOQ}(p) = pP_a(p)(N-n)/N$. It is small for good lots and for
screened bad lots, so it peaks at the **average outgoing quality
limit** (AOQL), the worst long-run quality the buyer receives.

A **double sampling plan** $(n_1, c_1;\ n_2, c_2)$ first inspects $n_1$
items with $d_1$ defective. It accepts if $d_1 \le c_1$, rejects if
$d_1 > c_2$, and otherwise inspects $n_2$ more and accepts if
$d_1 + d_2 \le c_2$. Clear-cut lots are settled by the first sample, so the
**average sample number** $\mathrm{ASN}(p) = n_1 + n_2\,P(c_1 < d_1 \le c_2)$
is often smaller than the $n$ of a single plan with a similar OC curve.

## Assumptions and when they fail

Each result above needs a condition:

- **Independence.** The ARL formula treats points as independent. Positive
  autocorrelation, common in chemical processes, makes limits from $\bar R$
  too tight, so false alarms come far more often than once in 370.
- **Normality.** The value 0.0027 needs $\bar X$ to be normal. An $R$ or $s$
  chart on skewed data has a false-alarm rate well away from nominal.
- **Estimated limits.** Limits from 20 subgroups carry estimation error, so
  the actual $\mathrm{ARL}_0$ varies widely around 370. Drop subgroups with
  assignable causes and recompute.
- **Capability needs control.** On an unstable process, $\sigma$ has no single
  value to plug into $C_p$ or $C_{pk}$.
- **Random sampling from the lot.** The OC curve fails if you sample only the
  top layer of a pallet.

## A worked example

A filling line takes subgroups of $n = 5$ bottles. Over 20 subgroups,
$\bar{\bar x} = 500.80$ ml and $\bar R = 2.40$ ml, and the specification is 497 to
505 ml. The following block computes the limits and capability:

```python
from scipy import stats

xbarbar, rbar, n = 500.80, 2.40, 5
A2, D3, D4, d2 = 0.577, 0.0, 2.114, 2.326
ucl, lcl = xbarbar + A2 * rbar, xbarbar - A2 * rbar  # 502.18, 499.42
r_ucl = D4 * rbar                                      # 5.07
sigma = rbar / d2                                      # 1.032
cp = (505 - 497) / (6 * sigma)                         # 1.29
cpk = min(505 - xbarbar, xbarbar - 497) / (3 * sigma)  # 1.23
ppm = 1e6 * (stats.norm.cdf((497 - xbarbar) / sigma)
             + stats.norm.sf((505 - xbarbar) / sigma))  # about 139
```

The $\bar X$ chart runs from 499.42 to 502.18 ml, and the $R$ chart from 0 to
5.07 ml. The next subgroup averages 502.4 ml, above the upper limit, so the
operator stops the line and looks for a cause. Here $C_p = 1.29$,
but $C_{pk} = 1.23$ falls short of 1.33 because the mean sits 0.2 ml below
the midpoint, 501 ml. Centring the fill would lift $C_{pk}$ to $C_p$.

## Stepping up

This chapter has no postgraduate tier. A graduate course in sequential
analysis picks up where it stops. It derives the CUSUM as a repeated
sequential probability ratio test and proves it optimal: among procedures with
the same false-alarm rate, it minimises the worst-case detection delay, a
result due to Lorden and Moustakides. It also treats change-point detection
with an unknown post-change distribution and multivariate monitoring with
Hotelling's $T^2$ chart. The research chapter
[Anytime-valid inference and e-values](/book/21b-anytime-valid-inference)
approaches the same task, monitoring data that never stop arriving, through
e-values and test martingales.
