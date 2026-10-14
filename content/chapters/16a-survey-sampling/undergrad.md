---
tier: undergrad
minutes: 22
sources:
  - "Cochran, Sampling Techniques, ch. 2–8, 9, 10"
  - "Lohr, Sampling: Design and Analysis, ch. 2–6"
  - "Rice ch. 7"
questions:
  - q: "Why does sampling without replacement give a smaller variance for the sample mean than sampling with replacement, and when can you ignore the difference?"
    a: "Without replacement, a unit you have already drawn can't be drawn again, so each draw is forced towards the parts of the list not yet seen. The inclusion indicators are negatively correlated, and that negative covariance subtracts from the variance, giving $\\operatorname{Var}(\\bar y) = (1-f)S_U^2/n$ with $f = n/N$. The factor $1-f$ is the finite population correction. When the sampling fraction $f$ is below about 5%, the correction changes the standard error by less than 2.5%, and you can drop it."
  - q: "Under Neyman allocation, which strata get more of the sample, and why?"
    a: "Neyman allocation sets $n_h \\propto N_h S_h$, so a stratum gets more of the sample when it holds more units or when its values are more spread out. A large stratum matters more to the overall mean, and a variable stratum needs more observations to pin its own mean down. A small, homogeneous stratum needs only a few units, because its mean is nearly known after a handful."
  - q: "When does the ratio estimator $\\hat R\\mu_x$ beat the plain sample mean $\\bar y$?"
    a: "To first order in $1/n$, the ratio estimator has the smaller variance when $\\rho > \\tfrac{1}{2}\\,C_x/C_y$, where $\\rho$ is the correlation between $y$ and the auxiliary $x$, and $C_x$, $C_y$ are their coefficients of variation. When $x$ and $y$ have similar relative spread, this needs $\\rho > 0.5$. The regression estimator does at least as well as both to first order, with variance $(1-f)S_y^2(1-\\rho^2)/n$."
  - q: "A survey samples 40 villages and interviews all 25 households in each. The intraclass correlation of the outcome within villages is 0.1. How many independently drawn households is this sample worth?"
    a: "The design effect of single-stage cluster sampling with clusters of size $M$ is about $1 + (M-1)\\rho = 1 + 24 \\times 0.1 = 3.4$. The sample has $40 \\times 25 = 1{,}000$ households, so its effective sample size is $1{,}000/3.4 \\approx 294$. Households in one village resemble each other, so the 25 interviews carry much less than 25 households' worth of information."
  - q: "Why can a systematic sample do badly when the list has a periodic pattern?"
    a: "A systematic sample takes every $k$th unit after a random start, so it sees only one position within each run of $k$ units. If the list repeats with period $k$, such as daily sales listed with seven days per week and $k = 7$, every unit in the sample sits at the same phase of the cycle. The sample then reports only Mondays, or only Saturdays, and its mean can sit far from the population mean whichever start you draw."
---

Every formula in [Confidence intervals](/book/16-confidence-intervals) started
from independent draws out of a distribution $F$. A survey starts from a list:
$N$ households in a district, each with a fixed value $y_i$ of the thing you
want to measure. Nothing about the $y_i$ is random. What is random is which
households you visit, and you control that randomness completely. This tier
builds estimators and standard errors from that one source of probability,
and shows how a designer uses knowledge of the list to buy precision.

## What you already know

- Expectation is linear, with no assumption about dependence.
- $\operatorname{Var}\left(\sum_i a_i Z_i\right) = \sum_i\sum_j a_ia_j\operatorname{Cov}(Z_i, Z_j)$.
- A $100(1-\alpha)\%$ interval for a mean is $\text{estimate} \pm z_{\alpha/2}\,\widehat{\operatorname{SE}}$ when the estimate is roughly normal.
- Sampling without replacement from a list of $N$ multiplies $\sigma^2/n$ by $(N-n)/(N-1)$, as [What statistics answers](/book/01-what-statistics-answers) stated.
- Stratification helps when strata differ from one another and are homogeneous inside.

## Simple random sampling from a list

Write the population mean, total, and two variances of the list as follows:

$$\mu = \frac{1}{N}\sum_{i=1}^N y_i, \quad T = N\mu, \quad \sigma^2 = \frac{1}{N}\sum_{i=1}^N (y_i - \mu)^2, \quad S_U^2 = \frac{N}{N-1}\sigma^2$$

Lowercase $y$ is deliberate. The values are fixed constants, so the sample
mean $\bar y$ and the sample variance $s^2$ (divisor $n-1$) are random only
through which units land in the sample.

**With replacement (SRSWR)**, each of $n$ draws picks any unit with chance
$1/N$, the draws are independent, and $\operatorname{Var}(\bar y) = \sigma^2/n$.

**Without replacement (SRSWOR)**, every subset of size $n$ is equally likely.
Let $I_i$ indicate that unit $i$ is in the sample, so $\bar y = n^{-1}\sum_i I_iy_i$.
Each $I_i$ has mean $f = n/N$ and variance $f(1-f)$. Because the $I_i$ sum to
the fixed $n$, their covariances are forced negative:
$\operatorname{Cov}(I_i, I_j) = -f(1-f)/(N-1)$. Putting these into the
variance of a weighted sum gives

$$\operatorname{Var}(\bar y) = (1 - f)\,\frac{S_U^2}{n}, \qquad \widehat{\operatorname{Var}}(\bar y) = (1 - f)\,\frac{s^2}{n}$$

The factor $1-f$ is the **finite population correction**. The estimator on
the right is unbiased because $\mathbb{E}[s^2] = S_U^2$ under SRSWOR. For the
total, $\hat T = N\bar y$ has variance $N^2(1-f)S_U^2/n$. For a proportion
$p$, take $y_i \in \{0, 1\}$: then $\bar y = \hat p$ and
$\widehat{\operatorname{Var}}(\hat p) = (1-f)\,\hat p(1-\hat p)/(n-1)$.

**Sample size.** To get a margin of error $e$ at confidence $1-\alpha$, first
ignore the correction, $n_0 = z_{\alpha/2}^2 S_U^2/e^2$, then correct it:

$$n = \frac{n_0}{1 + n_0/N}$$

For a proportion near $0.3$, a margin of $0.03$, and 95% confidence,
$n_0 = 1.96^2 \times 0.21/0.0009 \approx 896.4$. A town of $N = 5{,}000$
then needs $n \approx 760.1$, so 761 households. A country of a billion needs
897. The required sample barely depends on $N$ once $N$ is large.

## Stratified sampling

Split the list into $H$ strata of sizes $N_h$, with weights $W_h = N_h/N$,
means $\mu_h$, and variances $S_h^2$. Draw an SRSWOR of $n_h$ from each,
independently. The stratified estimator and its variance are as follows:

$$\bar y_{st} = \sum_{h=1}^H W_h \bar y_h, \qquad \operatorname{Var}(\bar y_{st}) = \sum_{h=1}^H W_h^2 (1 - f_h)\,\frac{S_h^2}{n_h}$$

Independence across strata means only within-stratum variation enters.

**Proportional allocation**, $n_h = nW_h$, gives
$V_{\text{prop}} = \frac{1-f}{n}\sum_h W_hS_h^2$. **Neyman allocation**
minimises the variance for fixed $n$. Minimising $\sum_h W_h^2S_h^2/n_h$
subject to $\sum_h n_h = n$ with a Lagrange multiplier gives

$$n_h = n\,\frac{N_hS_h}{\sum_k N_kS_k}, \qquad V_{\text{opt}} = \frac{1}{n}\Bigl(\sum_h W_hS_h\Bigr)^2 - \frac{1}{N}\sum_h W_hS_h^2$$

When interviewing costs $c_h$ per unit in stratum $h$, the same argument gives
$n_h \propto N_hS_h/\sqrt{c_h}$.

The three designs line up. Subtracting the formulas gives the exact identity
$V_{\text{prop}} - V_{\text{opt}} = \frac{1}{n}\sum_h W_h(S_h - \bar S)^2$
with $\bar S = \sum_h W_hS_h$, which is never negative. When every $N_h$ is
large, $V_{\text{srs}} - V_{\text{prop}} \approx \frac{1-f}{n}\sum_h W_h(\mu_h - \mu)^2$.
Proportional allocation removes the between-strata variation, and Neyman
allocation also exploits unequal spreads.

## Systematic sampling

Order the list, set $k = N/n$, pick a random start $r$ in $\{1, \dots, k\}$,
and take units $r, r+k, r+2k, \dots$. Only $k$ samples are possible. With
$\rho_w$ the correlation between units in the same systematic sample,

$$\operatorname{Var}(\bar y_{sy}) = \frac{\sigma^2}{n}\bigl[1 + (n-1)\rho_w\bigr]$$

The ordering decides everything. On a randomly ordered list the design
behaves like SRSWOR. On a list sorted by a variable linked to $y$, it acts
like stratification with one unit per stratum. For $y_i = i$ with $n = 10$
and $k = 5$, the variances are 0.2 for stratified sampling with one unit per
block, 2.0 for systematic, and 17.0 for SRSWOR. A list with period $k$ makes
$\rho_w$ near 1 and the design fails. One systematic sample also can't
estimate its own variance without an assumption about the ordering.

## Ratio and regression estimators

Often you know an auxiliary total for every unit, such as last census's
household count $x_i$ for each village, with mean $\mu_x$. The ratio
estimator scales the known mean by the sample ratio:

$$\bar y_R = \frac{\bar y}{\bar x}\,\mu_x, \qquad \operatorname{Var}(\bar y_R) \approx \frac{1-f}{n}\bigl(S_y^2 - 2RS_{xy} + R^2S_x^2\bigr)$$

where $R = \mu/\mu_x$ and the approximation drops terms of order $1/n^2$. Its
bias is of order $1/n$, about $\frac{1-f}{n\mu_x}(RS_x^2 - S_{xy})$, so it
fades faster than the standard error. Comparing variances, $\bar y_R$ beats
$\bar y$ when $\rho > \tfrac{1}{2}C_x/C_y$, with $C = S/\mu$ the
coefficient of variation.

The regression estimator $\bar y_{lr} = \bar y + b(\mu_x - \bar x)$, with $b$
the least-squares slope in the sample, has approximate variance
$(1-f)S_y^2(1-\rho^2)/n$. It is never worse than either competitor to first
order. The ratio estimator is the right choice when $y$ is roughly
proportional to $x$ through the origin.

## Cluster and two-stage sampling

Suppose the list is $K$ clusters of $M$ units, such as villages of
households. Reaching a cluster is expensive; interviewing inside it is cheap.
**Single-stage cluster sampling** draws $k$ clusters by SRSWOR and measures
every unit in them. Compared with an SRSWOR of the same $kM$ units, the
variance is multiplied by the **design effect**

$$\text{deff} \approx 1 + (M - 1)\rho$$

where $\rho$ is the intraclass correlation: how alike two units in the same
cluster are. Even $\rho = 0.05$ with $M = 21$ doubles the variance.

**Two-stage sampling** draws $k$ clusters, then $m$ of the $M$ units inside
each. With $f_1 = k/K$, $f_2 = m/M$, $S_1^2$ the variance among cluster
means, and $S_2^2$ the average within-cluster variance, the mean of the
sampled cluster means has

$$\operatorname{Var}(\bar y) = (1-f_1)\frac{S_1^2}{k} + (1-f_2)\frac{S_2^2}{km}$$

The first term usually dominates, so adding clusters helps more than adding
units per cluster.

## Assumptions and when they fail

- **The frame matches the population.** Units missing from the list have
  inclusion chance zero, and no formula here detects them.
- **Selection follows the design.** An interviewer who swaps a locked house
  for the one next door breaks the equal-chance property.
- **Everyone selected responds.** Nonresponse turns a probability sample into
  a self-selected one. If responders differ from nonresponders on $y$, the
  bias does not shrink with $n$.
- **Analysis matches design.** Treating a cluster sample as SRS understates
  the variance by the design effect, so intervals are too short.
- **Large enough samples for the approximations.** Ratio and regression
  variances drop $O(1/n^2)$ terms. With fewer than about 30 units, or when
  $C_x$ is large, their bias and variance formulas mislead.
- **Normal approximation.** Intervals use $z_{\alpha/2}$. A heavily skewed
  population, such as firm turnover, needs larger $n$ before $\bar y$ is near
  normal.

## A worked example

A district has $N = 1{,}000$ households in three strata: 500 rural, 300 in
small towns, and 200 in the city. Monthly consumption, in thousands of
rupees, has stratum means 20, 35, and 60 and standard deviations 4, 10, and
25. The overall mean is $\mu = 0.5(20) + 0.3(35) + 0.2(60) = 32.5$, and the
overall $S_U^2 = 393.9$. You can afford $n = 100$, so $f = 0.1$.

**Simple random sample.** $\operatorname{Var}(\bar y) = 0.9 \times 393.9/100 = 3.545$,
a standard error of 1.88.

**Proportional allocation.** The sample is 50, 30, and 20. With
$\sum_h W_hS_h^2 = 0.5(16) + 0.3(100) + 0.2(625) = 163$,
$V_{\text{prop}} = 0.009 \times 163 = 1.467$, a standard error of 1.21.

**Neyman allocation.** $N_hS_h$ is 2,000, 3,000, and 5,000, so the sample is
20, 30, and 50. With $\bar S = 2 + 3 + 5 = 10$,

$$V_{\text{opt}} = \frac{10^2}{100} - \frac{163}{1{,}000} = 0.837$$

a standard error of 0.91. The identity checks out:
$V_{\text{prop}} - V_{\text{opt}} = (163 - 100)/100 = 0.63$.

Neyman allocation cuts the variance of an SRS by 76%. An SRS would need
about 320 households to match it. The city, a fifth of the population,
gets half the sample because that is where the spread is.

## Stepping up

This tier derived each design's formulas one at a time. The postgraduate
tier finds the single theorem behind all of them. Any design is a probability
distribution over subsets of the list, summarised by inclusion probabilities
$\pi_i$ and joint inclusion probabilities $\pi_{ij}$. The Horvitz–Thompson
estimator weights each sampled value by $1/\pi_i$ and is unbiased for every
design, with one variance formula. That frame covers sampling with
probability proportional to size, shows why the ratio and regression
estimators are special cases of calibration, and handles nonresponse weights
and design effects with the same algebra.
