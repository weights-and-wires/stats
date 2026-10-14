---
title: Survey sampling
subtitle: Estimates and standard errors when the randomness is the draw itself
notes: |
  Every interval so far assumed independent draws from an endless population. Today the population is a finite list, the values are fixed, and the only randomness is the one we put there by choosing whom to visit.
---

# Introduction

A finite list, fixed values, and a random draw.

Note:
This section sets up the problem, recalls the four facts we lean on, and lays out the route from simple random sampling to clusters.

### A billion people from a hundred thousand households {#hook}

- The National Sample Survey visits about 100,000 households
- It reports spending for the whole country
- Nobody thinks household spending is a draw from a bell curve
- The only randomness is **which** households were visited

> [!KEY]
> In a survey, probability comes from the design you chose, not from a model of the data.

Note:
Open with the scale contrast. A hundred thousand interviews describe more than a billion people, and the claim comes with an error bar. Ask the room where the randomness in that error bar comes from. The household's spending is a fixed number on the day of the visit. What is random is the selection, and the survey designer controls it completely. Everything today follows from taking that seriously, and the payoff is that the designer can use knowledge of the list to make the error bar smaller.

### What you already know {#already-know book=s-what-you-already-know}

- Expectation is linear, with no independence needed
- $\operatorname{Var}\left(\sum a_iZ_i\right) = \sum_i\sum_j a_ia_j\operatorname{Cov}(Z_i, Z_j)$
- An interval is estimate $\pm z_{\alpha/2}\,\widehat{\operatorname{SE}}$
- Without replacement, $\sigma^2/n$ picks up the factor $(N-n)/(N-1)$
- Strata help when they differ from each other

Note:
Five facts, all from earlier chapters. The second is the workhorse: every variance today is the variance of a weighted sum of inclusion indicators, and the covariances between indicators carry the design. The fourth was stated without proof in the first chapter; today we derive it. The fifth was one line of arithmetic; today it becomes an allocation rule.

### The road ahead {#roadmap}

The talk moves from the simplest design to the ones surveys actually use.

```mermaid
flowchart LR
  A["Simple random sampling"] --> B["Stratified"]
  B --> C["Systematic"]
  C --> D["Ratio and regression"]
  D --> E["Cluster and two-stage"]
  E --> F["District example"]
```

Note:
Each step answers a practical pressure. Stratification uses what you know about groups. Systematic sampling is cheap to run from a list. Ratio and regression estimators use an auxiliary variable known for everyone. Clustering cuts travel cost and pays for it in precision. We finish with a district consumption survey where the allocation choice cuts the variance by three-quarters.

# Simple random sampling

Note:
This section builds the baseline design, derives the finite population correction, and turns it into a sample size rule.

### The population is a list {#the-list book=s-simple-random-sampling-from-a-list}

$$\mu = \frac{1}{N}\sum_{i=1}^N y_i, \qquad S_U^2 = \frac{1}{N-1}\sum_{i=1}^N (y_i - \mu)^2$$

- $N$ units, each with a fixed value $y_i$
- Lowercase $y$: the values are constants, not random variables
- $\bar y$ and $s^2$ are random only through the selection
- SRSWOR: every subset of size $n$ is equally likely

Note:
Stress the notation, because it carries the idea. We write lowercase $y$ because nothing about a household's value is random. The sample mean is random because the set of households in it is random. $S_U^2$ uses divisor $N-1$, which makes the formulas tidy and makes the sample variance $s^2$ unbiased for it under simple random sampling without replacement.

### Where the correction comes from {#fpc-derivation book=s-simple-random-sampling-from-a-list}

Write $\bar y = n^{-1}\sum_i I_iy_i$, with $I_i = 1$ if unit $i$ is drawn.

- $\mathbb{E}[I_i] = f = n/N$ and $\operatorname{Var}(I_i) = f(1-f)$
- The $I_i$ sum to the fixed $n$, so $\operatorname{Cov}(I_i, I_j) = -f(1-f)/(N-1)$

$$\operatorname{Var}(\bar y) = (1-f)\,\frac{S_U^2}{n}$$

> [!QUESTION] Why is the covariance negative?
> If unit $i$ is in, one of the $n$ places is taken, so unit $j$ is slightly less likely to be in.

Note:
Walk through the logic rather than the algebra. The indicators must add up to exactly $n$, so if one is 1 the others are pushed down. That negative covariance subtracts from the variance. Plug the three moments into the variance of a weighted sum and the factor $1-f$ falls out. This is the finite population correction, and it reaches zero only at a census.

### Totals, proportions, and the estimate {#totals-proportions book=s-simple-random-sampling-from-a-list}

| Target | Estimator | Estimated variance |
|---|---|---|
| Mean $\mu$ | $\bar y$ | $(1-f)s^2/n$ |
| Total $T$ | $N\bar y$ | $N^2(1-f)s^2/n$ |
| Proportion $p$ | $\hat p$ | $(1-f)\hat p(1-\hat p)/(n-1)$ |

> [!QUESTION] When can I drop the correction?
> Below a 5% sampling fraction it changes the standard error by under 2.5%.

Note:
One estimator, three targets. A proportion is the mean of a 0-1 variable, so its formula is the mean's formula with $s^2$ written out; that is where $n-1$ in the denominator comes from. A total is $N$ times a mean, so its standard error is $N$ times the mean's, not $\sqrt N$ times. That slip appears in exam answers every year.

### How many households to visit {#sample-size book=s-simple-random-sampling-from-a-list}

$$n_0 = \frac{z_{\alpha/2}^2S_U^2}{e^2}, \qquad n = \frac{n_0}{1 + n_0/N}$$

- Proportion near 0.3, margin 0.03, 95%: $n_0 \approx 896.4$
- A town of 5,000 needs 761
- A country of a billion needs 897

> [!QUESTION] Shouldn't a bigger country need a bigger sample?
> Barely. Once $N$ is large, precision depends on $n$, not on $n/N$.

Note:
This surprises almost everyone. The required sample depends on the variability and the margin you want, and only through the correction on the population size. A town of five thousand needs 761 because the sample is a large fraction of the town. A billion people need 897. The cook tasting soup needs one spoonful whatever the size of the pot, provided the pot is stirred, and stirring is what random selection does.

# Stratified sampling

Note:
This section uses knowledge of groups in the list to cut the variance, and derives the allocation that cuts it most.

### Sample within each stratum {#stratified-estimator book=s-stratified-sampling}

$$\bar y_{st} = \sum_h W_h\bar y_h, \qquad \operatorname{Var}(\bar y_{st}) = \sum_h W_h^2(1-f_h)\frac{S_h^2}{n_h}$$

- Split the list into strata with weights $W_h = N_h/N$
- Draw an SRSWOR independently in each
- Only within-stratum spread $S_h^2$ enters

Note:
The stratified estimator weights each stratum mean by the stratum's share of the population. Because sampling is independent across strata, the variance is a weighted sum of within-stratum variances. Between-stratum differences have vanished from the formula. That is the whole point: if strata differ a lot from one another, you have removed most of the variance by design.

### Proportional or Neyman {#allocations book=s-stratified-sampling}

- **Proportional:** $n_h = nW_h$
- **Neyman:** minimise variance for fixed $n$

$$n_h = n\,\frac{N_hS_h}{\sum_k N_kS_k}$$

- With costs $c_h$: $n_h \propto N_hS_h/\sqrt{c_h}$

> [!QUESTION] Why should a small stratum ever get more than its share?
> If its values are spread out, its mean is uncertain, and each extra unit there buys more precision.

Note:
Proportional allocation is the natural default: each stratum gets its share. Neyman allocation comes from minimising the variance with a Lagrange multiplier, and the answer weights by size times spread. A large stratum matters more to the total, and a variable stratum needs more data. When interviews cost different amounts, divide by the square root of the cost, so cheap strata get a little more.

### The three designs line up {#ordering book=s-stratified-sampling}

$$V_{\text{prop}} - V_{\text{opt}} = \frac{1}{n}\sum_h W_h(S_h - \bar S)^2, \qquad \bar S = \sum_h W_hS_h$$

- Exact, and never negative
- For large strata, $V_{\text{srs}} - V_{\text{prop}} \approx \frac{1-f}{n}\sum_h W_h(\mu_h - \mu)^2$
- Proportional removes the between-strata variance
- Neyman also exploits unequal spreads

> [!KEY]
> $V_{\text{opt}} \le V_{\text{prop}} \lesssim V_{\text{srs}}$.

Note:
This is the classic exam proof. Subtract the two variances, watch the $1/N$ terms cancel, and what remains is a weighted variance of the stratum standard deviations. So Neyman beats proportional exactly when the strata differ in spread. Proportional beats simple random sampling, to a close approximation, exactly when the strata differ in mean. The approximation sign on the second inequality is honest: with tiny strata and equal means, proportional can be very slightly worse.

### A district with three strata {#district-setup book=s-a-worked-example}

| Stratum | $N_h$ | $\mu_h$ | $S_h$ |
|---|---|---|---|
| Rural | 500 | 20 | 4 |
| Small towns | 300 | 35 | 10 |
| City | 200 | 60 | 25 |

- Monthly consumption in thousands of rupees
- $\mu = 32.5$, $S_U^2 = 393.9$, $n = 100$

Note:
This is the worked example from the tier, and we carry it through. A thousand households, three strata that differ both in mean and in spread. The city is a fifth of the population but its standard deviation is six times the rural one. Before the next slide, ask the room to guess how Neyman allocation will split a sample of one hundred.

### What each design delivers {#district-variances book=s-a-worked-example}

```mermaid
xychart-beta
  title "Variance of the estimated mean, n = 100"
  x-axis ["SRS", "Proportional", "Neyman"]
  y-axis "Variance" 0 --> 4
  bar [3.545, 1.467, 0.837]
```

- Proportional takes 50, 30, 20
- Neyman takes 20, 30, 50
- Standard errors: 1.88, 1.21, 0.91

Note:
The simple random sample has variance 0.9 times 393.9 over 100, which is 3.545. Proportional allocation gives 0.009 times 163, which is 1.467. Neyman allocation gives 10 squared over 100 minus 163 over 1,000, which is 0.837. The identity checks: 1.467 minus 0.837 is 0.63, and the weighted variance of the standard deviations over $n$ is 63 over 100. Neyman cuts the SRS variance by 76%, and an SRS would need about 320 households to match it.

# Systematic sampling and auxiliary data

Note:
This section covers a cheap design whose behaviour depends entirely on the order of the list, then two estimators that use a variable known for every unit.

### Every kth unit {#systematic book=s-systematic-sampling}

- Set $k = N/n$, draw a random start $r \le k$
- Take units $r, r + k, r + 2k, \dots$
- Only $k$ possible samples

$$\operatorname{Var}(\bar y_{sy}) = \frac{\sigma^2}{n}\bigl[1 + (n-1)\rho_w\bigr]$$

> [!WARNING]
> If the list repeats with period $k$, every sampled unit sits at the same phase, and $\rho_w$ is near 1.

Note:
Systematic sampling is what a field worker does with a register: count off every tenth name. The variance depends on $\rho_w$, the correlation between units in the same systematic sample, which is a property of the ordering. A random ordering makes it behave like SRS. A cycle that matches $k$, like daily sales with $k = 7$, makes it see only Mondays.

### Order decides everything {#systematic-trend book=s-systematic-sampling}

For $y_i = i$, $n = 10$, $k = 5$:

```mermaid
xychart-beta
  title "Variance of the mean under a linear trend"
  x-axis ["One per block", "Systematic", "SRSWOR"]
  y-axis "Variance" 0 --> 18
  bar [0.2, 2.0, 17.0]
```

> [!QUESTION] Can I estimate the variance from one systematic sample?
> Not without an assumption about the ordering, because only one start was drawn.

Note:
On a list sorted by a variable linked to $y$, a systematic sample spreads across the trend, much like stratification with one unit per block. For the pure trend $y_i = i$ the variances are 0.2, 2.0, and 17.0. The catch is that a single systematic sample gives you no internal replication, so in practice people treat it as random or pair neighbouring units, and both are assumptions.

### The ratio estimator {#ratio book=s-ratio-and-regression-estimators}

Suppose last census's household count $x_i$ is known for every village.

$$\bar y_R = \frac{\bar y}{\bar x}\,\mu_x, \qquad \operatorname{Var}(\bar y_R) \approx \frac{1-f}{n}\bigl(S_y^2 - 2RS_{xy} + R^2S_x^2\bigr)$$

- Bias of order $1/n$, so it fades faster than the standard error
- Beats $\bar y$ when $\rho > \tfrac{1}{2}C_x/C_y$

Note:
If your sample happened to pick larger-than-average villages, $\bar x$ exceeds $\mu_x$ and the ratio estimator scales the estimate down. Its variance is the variance of residuals from a line through the origin with slope $R$. The bias is order $1/n$ while the standard error is order $1/\sqrt n$, so for moderate samples the bias is negligible. The condition on $\rho$ says the auxiliary must be correlated enough with $y$ to repay the noise it adds.

### The regression estimator {#regression book=s-ratio-and-regression-estimators}

$$\bar y_{lr} = \bar y + b(\mu_x - \bar x), \qquad \operatorname{Var}(\bar y_{lr}) \approx (1-f)\frac{S_y^2(1-\rho^2)}{n}$$

- $b$ is the least-squares slope in the sample
- Never worse than $\bar y$ or $\bar y_R$ to first order
- Ratio is the right choice when $y \propto x$ through the origin

> [!QUESTION] Then why ever use the ratio estimator?
> It is simpler, and when the line truly passes through the origin it does as well with one fewer estimated quantity.

Note:
The regression estimator fits a free slope rather than forcing the line through the origin. Its variance is the SRS variance times one minus rho squared. With rho of 0.8, that factor is 0.36, so a sample of 100 does the work of almost 280. The ratio estimator remains popular because with small samples it is more stable and the proportional model is often close to right.

# Cluster and two-stage sampling

Note:
This section trades precision for cost: visiting whole villages is cheaper than visiting scattered households, and we measure exactly what that saving costs.

### Clusters are cheap and correlated {#cluster-deff book=s-cluster-and-two-stage-sampling}

Draw $k$ of $K$ clusters of size $M$, and measure everyone.

$$\text{deff} \approx 1 + (M-1)\rho$$

- $\rho$ is the intraclass correlation within clusters
- $\rho = 0.05$ with $M = 21$ doubles the variance
- Effective sample size is $n/\text{deff}$

> [!QUESTION] Isn't a correlation of 0.05 negligible?
> Not when it is multiplied by 20 neighbours. Small $\rho$ with large clusters is still expensive.

Note:
Neighbours resemble each other: same water source, same school, same market prices. So the 21st interview in a village tells you less than the first. The design effect measures this as a variance multiplier relative to SRS of the same size. Analysing a cluster sample as if it were SRS reports a standard error too small by the square root of the design effect, which is the most common analysis error in survey work.

### Two-stage sampling {#two-stage book=s-cluster-and-two-stage-sampling}

Draw $k$ clusters, then $m$ of the $M$ units inside each.

$$\operatorname{Var}(\bar y) = (1-f_1)\frac{S_1^2}{k} + (1-f_2)\frac{S_2^2}{km}$$

- $S_1^2$: variance among cluster means
- $S_2^2$: average variance within clusters
- The first term usually dominates

Note:
The two terms show where the uncertainty comes from: which clusters you happened to pick, and which units inside them. Only more clusters shrink the first term. So for a fixed number of interviews, spreading them over more clusters usually wins, and the real limit is the travel cost per cluster. That trade-off is how national surveys choose how many villages to visit and how many households per village.

### Picking a design {#design-choice book=s-cluster-and-two-stage-sampling}

The choice follows from what you know about the list and what visits cost.

```mermaid
flowchart TD
  A["Know a grouping variable?"] -->|yes| B["Stratify; Neyman if spreads differ"]
  A -->|no| C["Units scattered and costly to reach?"]
  C -->|yes| D["Cluster or two-stage; report deff"]
  C -->|no| E["SRS or systematic"]
  B --> F["Auxiliary x known for all?"]
  E --> F
  F -->|yes| G["Ratio or regression estimator"]
```

Note:
Use this as the decision guide. Stratification and auxiliary variables are free precision if you have the information. Clustering is a cost decision, and its price is the design effect. The designs combine: national surveys stratify by state, sample villages in two stages within each stratum, and use ratio estimators with census counts at the end.

# Practice and pitfalls

Note:
This section collects the assumptions that the formulas rely on and works one more set of numbers.

### What the formulas assume {#assumptions book=s-assumptions-and-when-they-fail}

- The frame matches the population
- Selection follows the design, with no substitutions
- Everyone selected responds
- The analysis matches the design
- Samples are large enough for the approximations

> [!WARNING]
> Nonresponse bias does not shrink with $n$. Doubling the sample doubles the precision of a biased answer.

Note:
Every formula today is exact given the design, and every one fails silently if the design was not followed. A unit missing from the frame has inclusion probability zero. An interviewer who swaps a locked house for the neighbour's changes the probabilities. Nonresponse turns a probability sample partly into a self-selected one. These errors enter as bias, and bias is the one thing a larger sample does not fix.

### Bounding a proportion under nonresponse {#nonresponse-bounds book=s-assumptions-and-when-they-fail}

70% respond; 40% of respondents own a two-wheeler.

- Owners among respondents: $0.7 \times 0.4 = 0.28$ of the population
- If no nonrespondent owns one: 0.28
- If every one does: $0.28 + 0.30 = 0.58$

> [!QUESTION] Can weighting close this gap?
> Only under an assumption that response is unrelated to ownership within the weighting groups.

Note:
This is from the practice problems, and it makes the warning on the previous slide concrete. Without assumptions, the data only bound the answer between 0.28 and 0.58, and that width equals the nonresponse rate. A larger sample sharpens both numbers but leaves the width alone. Weighting by region or household size narrows the gap only if, inside each group, responders resemble nonresponders.

### Effective sample size of a cluster survey {#cluster-example book=s-cluster-and-two-stage-sampling}

- 60 schools, 30 students each: 1,800 tests
- Intraclass correlation $\rho = 0.15$
- $\text{deff} = 1 + 29 \times 0.15 = 5.35$
- $n_{\text{eff}} = 1{,}800/5.35 \approx 336$

> [!TIP]
> Always report the design effect next to the sample size.

Note:
This is homework three. Classmates share a teacher, so their scores move together. 1,800 tests carry the information of about 336 independent students, and a standard error from the SRS formula would be too small by a factor of about 2.3. When you read a survey report, look for the design effect. If it is missing, the error bars are probably too short.

# Summary

Note:
This section collects the formulas, the decision guide, and the question the next chapter takes up.

### What to remember {#summary-ideas}

- The values are fixed; the draw is the only randomness
- SRSWOR: $\operatorname{Var}(\bar y) = (1-f)S_U^2/n$
- Neyman: $n_h \propto N_hS_h$, and $V_{\text{opt}} \le V_{\text{prop}} \lesssim V_{\text{srs}}$
- Ratio and regression use a known auxiliary
- Clusters cost $\text{deff} \approx 1 + (M-1)\rho$

Note:
Five lines carry the chapter. The first is the conceptual shift. The second gives the baseline. The third is the main design lesson: put sample where the size and the spread are. The fourth says known information for every unit can be turned into precision at estimation time. The fifth is the price of convenience, which every honest survey report states.

### Formulas to keep {#summary-formulas}

| Design | Variance of the mean |
|---|---|
| SRSWOR | $(1-f)S_U^2/n$ |
| Stratified | $\sum_h W_h^2(1-f_h)S_h^2/n_h$ |
| Regression | $(1-f)S_y^2(1-\rho^2)/n$ |
| Two-stage | $(1-f_1)S_1^2/k + (1-f_2)S_2^2/(km)$ |

> [!TIP]
> Sample size: $n = n_0/(1 + n_0/N)$ with $n_0 = z_{\alpha/2}^2S_U^2/e^2$.

Note:
Four variances and one sample size rule cover nearly every exam question on this topic at this level. Ask the audience which of the four is smallest for the district example and why. The answer depends on the list, and the design is how you exploit what you know about it before collecting a single interview.

### What comes next {#next book=s-stepping-up}

- Each design here had its own derivation
- The postgraduate tier finds one theorem behind them all
- Inclusion probabilities $\pi_i$ and the Horvitz–Thompson estimator
- The next chapter asks for probability statements about the parameter itself

> [!QUESTION] Is a design-based interval a probability statement about $\mu$?
> No. Like any confidence interval, its 95% describes the drawing procedure, which sets up the Bayesian account.

Note:
Close on two threads. Within this topic, every formula today is a special case of the Horvitz–Thompson estimator, which weights each sampled value by the inverse of its chance of selection. Within the book, a design-based interval is the purest frequentist statement there is: the randomness is literally the draw you made. The next chapter asks what changes when you instead put a distribution on the parameter.
