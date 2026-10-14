---
title: Survival analysis
subtitle: Hazards, censoring, and the partial likelihood
notes: |
  Today's data are waiting times, and for many subjects the wait hasn't ended when the study stops. We build every method in survival analysis from one object, the hazard, and one likelihood that knows how much a censored time is worth.
---

# Introduction

What do you do with a lifetime you only partly saw?

Note:
This section states the problem, recalls the tools we lean on, and lays out the route from the hazard to the Cox model.

### Lifetimes cut short {#hook}

- A trial stops on a fixed date: some patients died, some are alive, some moved away
- For a survivor you know only $T > C$, a lower bound
- Dropping survivors biases lifetimes downward; treating $C$ as a death does the same
- The same shape: machine failures, subscription churn, time to a new job

> [!KEY]
> Today's question: what likelihood does a censored time contribute, and what can you estimate from it?

Note:
Start with the cancer trial from the chapter opening. Ask the room what they would do with a patient alive at eight months. Two tempting answers, dropping the patient or recording eight months as the lifetime, both push estimates of survival down, because the subjects you drop or truncate are the ones who lived longest. The rest of the talk replaces both shortcuts with a likelihood that counts exactly what is known.

### What you already know {#already-know book=s-what-you-already-know}

- Maximum likelihood, with $\hat\theta \xrightarrow{d} N(\theta, I(\theta)^{-1})$
- Score, Wald, and likelihood ratio tests, each $\chi^2_k$ under the null
- The delta method
- A linear predictor $\mathbf{z}^\top\boldsymbol\beta$ through a log link
- Exponential lifetimes are memoryless, and Weibull lifetimes are not

Note:
Everything today reuses these five results. The score test matters most: the log-rank test will turn out to be a score test, and the Cox model will be fitted by a likelihood that is not quite a likelihood but behaves like one. The log link reappears as the exponential in the Cox model's relative risk.

### The road ahead {#roadmap}

The talk moves from one lifetime to regression on many.

```mermaid
flowchart LR
  A["Hazard and survival"] --> B["Censored likelihood"]
  B --> C["Kaplan–Meier and Nelson–Aalen"]
  C --> D["Log-rank test"]
  D --> E["Cox partial likelihood"]
  E --> F["Martingales and competing risks"]
```

Note:
We define the hazard and write the likelihood under censoring. Its nonparametric maximiser is the Kaplan–Meier curve. Comparing two curves gives the log-rank test, and adding covariates gives the Cox model, whose score at zero is the log-rank test again. We finish with the counting-process view that justifies the asymptotics, competing risks, and where the assumptions fail.

# Describing lifetimes

Note:
This section defines the hazard and shows that it, the survival function, and the density carry the same information.

### The hazard {#hazard book=s-hazard-survival-and-cumulative-hazard}

The event rate among those still at risk:

$$\lambda(t) = \lim_{h \downarrow 0} \frac{P(t \le T < t + h \mid T \ge t)}{h} = \frac{f(t)}{S(t)}$$

$$S(t) = e^{-\Lambda(t)}, \qquad \Lambda(t) = \int_0^t \lambda(u)\,du$$

> [!QUESTION] Is the hazard a probability?
> No, it is a rate. An exponential with rate 5 has hazard 5 everywhere.

Note:
The hazard conditions on survival to t, which is exactly what a risk set does in data: you can only die at t if you are still around. Since the hazard is minus the derivative of log S, integrating gives S equals e to the minus cumulative hazard, and the density is hazard times survival. Any one of the three determines the other two, so we are free to model whichever is most natural, and in survival work that is the hazard.

### Shapes of hazard {#weibull-hazard book=s-hazard-survival-and-cumulative-hazard}

Weibull with $\Lambda(t) = \lambda t^k$ has hazard $\lambda k t^{k-1}$.

```mermaid
xychart-beta
  title "Weibull hazards, λ = 1"
  x-axis "t" [0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2]
  y-axis "hazard" 0 --> 4
  line [1.0, 0.707, 0.577, 0.5, 0.447, 0.408, 0.378, 0.354]
  line [1, 1, 1, 1, 1, 1, 1, 1]
  line [0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4]
```

Note:
Three Weibull hazards with lambda equal to 1. The falling line is shape one half, a decreasing hazard, the burn-in pattern of early failures. The flat line is shape 1, the exponential, constant hazard and memoryless. The rising line is shape 2, wear-out, with hazard 2t. Asking which shape fits is often the first scientific question about a lifetime, and the hazard answers it directly where the density hides it.

# Censored data and the likelihood

Note:
This section names the kinds of incomplete observation, states the one assumption everything rests on, and writes the likelihood.

## Censoring and truncation

### Kinds of incomplete observation {#censoring-types book=s-censoring-truncation-and-the-likelihood}

You see $X_i = \min(T_i, C_i)$ and $\delta_i = \mathbf{1}\{T_i \le C_i\}$.

| Kind | What you know |
|---|---|
| Right censoring, types I, II, random | $T > C$ |
| Left censoring | $T$ below the first look |
| Interval censoring | $T$ between two visits |
| Left truncation | Unit seen only if $T > V$ |

Note:
Right censoring is the common case: type one has a fixed end date, type two stops at the r-th failure, and random censoring comes from staggered entry and dropout. Truncation is a different thing: a unit that fails before its entry time V never enters the sample at all. Its contribution is conditional on surviving to V, and in the estimators it joins the risk set at V, not at zero.

### Independent censoring {#independent-censoring book=s-censoring-truncation-and-the-likelihood}

Among those still under observation, the event rate is the population hazard:

$$P(t \le T < t + dt \mid T \ge t, C \ge t) = \lambda(t)\,dt$$

- Holds when $T \perp C$, given covariates
- Non-informative: the law of $C$ is free of $\theta$

> [!QUESTION] Can I test independent censoring from the data?
> No. Tsiatis (1975): any dependent model has an independent one giving the same law of $(X, \delta)$.

Note:
This is the assumption that lets a risk set stand in for the population. If sicker patients drop out, the risk set is healthier than the population, and every estimator today is biased upward. The bad news is that the observed pairs cannot tell you whether this happened, so the argument for independent censoring comes from how the study was run, not from the data.

## The likelihood

### The censored likelihood {#censored-likelihood book=s-censoring-truncation-and-the-likelihood}

$$L(\theta) \propto \prod_{i=1}^n f(x_i)^{\delta_i} S(x_i)^{1-\delta_i} = \prod_{i=1}^n \lambda(x_i)^{\delta_i} e^{-\Lambda(x_i)}$$

- A death contributes its density
- A censored subject contributes its survival probability
- The censoring factor drops out under the two assumptions

> [!TIP]
> Write the likelihood in the hazard form: every subject pays $e^{-\Lambda(x_i)}$, and deaths add $\lambda(x_i)$.

Note:
This one formula carries the chapter. The hazard form is easier to work with: everyone contributes the probability of surviving to their observed time, and those who died also contribute the hazard at that time. Under independent and non-informative censoring, the density and survival function of C multiply in as a factor free of the parameter and vanish from the maximisation.

### Exponential and Weibull fits {#parametric-fits book=s-censoring-truncation-and-the-likelihood}

$$\hat\lambda = \frac{d}{\sum_i x_i}, \qquad \operatorname{se}(\hat\lambda) = \frac{\hat\lambda}{\sqrt d}$$

Weibull: $\hat\lambda(k) = d/\sum_i x_i^k$, then maximise the profile in $k$.

| Group | Times (months) | $\hat\lambda$ |
|---|---|---|
| A, control | $3, 5, 5, 8^+, 10, 14^+$ | $4/45 = 0.089$ |
| B, treatment | $6, 9^+, 12, 16, 20^+, 24^+$ | $3/87 = 0.034$ |

> [!QUESTION] Why does the standard error use $d$, not $n$?
> The observed information is $d/\hat\lambda^2$. Deaths carry the information.

Note:
For the exponential, the log-likelihood is d log lambda minus lambda times total time, so the estimate is deaths over time at risk, the occurrence-exposure rate. Introduce the running example here: two groups of six, with two censored times in group A and three in group B. Group A has four deaths in 45 months of follow-up, group B three in 87. For the Weibull, fix k, solve for lambda in closed form, and maximise what is left numerically.

# Nonparametric estimates

Note:
This section estimates the survival curve without a parametric family, and gives the curve a standard error.

### The Kaplan–Meier estimator {#kaplan-meier book=s-the-kaplan-meier-estimator}

$$\hat S(t) = \prod_{t_j \le t}\left(1 - \frac{d_j}{n_j}\right), \qquad n_j = \#\{i : X_i \ge t_j\}$$

| $t_j$ | $n_j$ | $d_j$ | $\hat S(t_j)$ | Greenwood SE |
|---|---|---|---|---|
| 3 | 6 | 1 | 0.833 | 0.152 |
| 5 | 5 | 2 | 0.500 | 0.204 |
| 10 | 2 | 1 | 0.250 | 0.204 |

Note:
Group A. At 3 months all six are at risk and one dies. At 5 months five are at risk and two die, so the factor is three fifths. The subject censored at 8 is in both of those risk sets and then leaves without causing a drop. At 10 only two remain, and one dies. The median estimate is 5 months, where the curve first reaches one half.

### The curve for group A {#km-curve book=s-the-kaplan-meier-estimator}

Each bar is $\hat S$ at the start of a month.

```mermaid
xychart-beta
  title "Kaplan–Meier, group A"
  x-axis "month" [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
  y-axis "S(t)" 0 --> 1
  bar [1, 1, 1, 0.833, 0.833, 0.5, 0.5, 0.5, 0.5, 0.5, 0.25, 0.25, 0.25, 0.25, 0.25]
```

> [!QUESTION] What is $\hat S$ beyond 14 months?
> Undefined: the last observation is censored.

Note:
The curve is a step function, flat between death times and dropping only at deaths. A censored time causes no drop, but it shrinks every later risk set, so later drops are larger. The last observed time is censored, so the curve never reaches zero and the estimator says nothing beyond 14 months. That is why the mean lifetime cannot be estimated from this curve.

### Kaplan–Meier is a maximum likelihood estimator {#km-npmle book=s-the-kaplan-meier-estimator}

**Theorem (Kaplan and Meier, 1958).** Under independent censoring, $\hat S$ is the nonparametric MLE of $S$.

- Mass between death times only lowers the likelihood
- With discrete hazards $h_j$ the likelihood is $\prod_j h_j^{d_j}(1 - h_j)^{n_j - d_j}$
- Binomial factors, each maximised at $\hat h_j = d_j/n_j$
- Invariance turns $\hat h_j$ into $\hat S$

Note:
This is the result that makes Kaplan–Meier more than a clever formula. Parametrise any candidate by its discrete hazards at the death times. Each subject contributes a factor one minus h for every death time it survives, and h for the time it dies. Collecting powers gives a product of independent binomial likelihoods, one per death time, so the maximiser is deaths over number at risk, and the survival curve is the product.

### Greenwood's formula {#greenwood book=s-the-kaplan-meier-estimator}

Take logs, treat the $\hat h_j$ as uncorrelated binomial proportions, and apply the delta method:

$$\widehat{\operatorname{Var}}\,\hat S(t) = \hat S(t)^2 \sum_{t_j \le t}\frac{d_j}{n_j(n_j - d_j)}$$

At $t = 5$ in group A: $0.5^2(1/30 + 2/15) = 0.0417$, so SE $= 0.204$.

> [!QUESTION] Why is the SE at 10 no smaller than at 5?
> The risk set has shrunk to two, which adds $1/2$ to the sum.

Note:
Log S hat is a sum of log one minus h hat. Each term has delta-method variance d over n times n minus d, and treating the terms as uncorrelated adds them. Multiply by S hat squared to return to the survival scale. Work the t equals 5 value aloud: one over thirty plus two over fifteen is one sixth, times one quarter. At 10 the sum gains a half, but S hat has halved, and the two effects balance exactly here.

### The Nelson–Aalen estimator {#nelson-aalen book=s-the-nelson-aalen-estimator}

$$\hat\Lambda(t) = \sum_{t_j \le t}\frac{d_j}{n_j}, \qquad \widehat{\operatorname{Var}}\,\hat\Lambda(t) = \sum_{t_j\le t}\frac{d_j}{n_j^2}$$

- Kaplan–Meier is $\prod(1 - \Delta\hat\Lambda)$; since $1 - x \le e^{-x}$, $e^{-\hat\Lambda} \ge \hat S$
- Group A at 10: $\hat\Lambda = 1/6 + 2/5 + 1/2 = 1.067$
- $e^{-1.067} = 0.344$ against $\hat S = 0.250$

Note:
Nelson–Aalen estimates the cumulative hazard by adding the same increments that Kaplan–Meier multiplies. The product form is the discrete version of S equals e to the minus Lambda, and the inequality one minus x at most e to the minus x means the exponentiated Nelson–Aalen curve always sits on or above Kaplan–Meier. With large risk sets each increment is small and the two agree; with group A's tiny risk sets the gap is large.

# Comparing groups and regression

Note:
This section compares two survival curves with a test, then adds covariates through a model whose baseline never needs estimating.

## The log-rank test

### One table per death time {#log-rank book=s-the-log-rank-test}

At each $t_j$, cross group with died or survived. Under $H_0\colon S_1 = S_2$, given the margins, $d_{1j}$ is hypergeometric:

$$E_j = \frac{d_j n_{1j}}{n_j}, \qquad V_j = \frac{d_j n_{1j}(n_j - n_{1j})(n_j - d_j)}{n_j^2(n_j - 1)}$$

Statistic: $\left(\sum_j (d_{1j} - E_j)\right)^2 / \sum_j V_j \xrightarrow{d} \chi^2_1$.

Note:
The log-rank test is a Mantel–Haenszel test over a sequence of two by two tables, one at each death time. At each table the margins fix how many were at risk in each group and how many died in total; under the null, which group the deaths fall in is a draw without replacement. Sum observed minus expected over the tables, square it, and divide by the summed variance.

### The running example {#log-rank-example book=s-the-log-rank-test}

The following table counts group B as group 1.

| $t_j$ | $n_j$ | $n_{1j}$ | $d_j$ | $d_{1j}$ | $E_j$ | $V_j$ |
|---|---|---|---|---|---|---|
| 3 | 12 | 6 | 1 | 0 | 0.500 | 0.250 |
| 5 | 11 | 6 | 2 | 0 | 1.091 | 0.446 |
| 6 | 9 | 6 | 1 | 1 | 0.667 | 0.222 |
| 10 | 6 | 4 | 1 | 0 | 0.667 | 0.222 |
| 12 | 5 | 4 | 1 | 1 | 0.800 | 0.160 |
| 16 | 3 | 3 | 1 | 1 | 1.000 | 0 |

$O = 3$, $E = 4.724$, $V = 1.301$: statistic $2.29$, $p = 0.13$.

Note:
Walk the first two rows. At 3 months all twelve are at risk, six in group B, so a single death is expected to land in B with probability one half. At 5 two deaths occur among eleven, six of them in B, so the expected count is twelve elevenths. Group B has fewer deaths than expected throughout, but with six patients per arm the difference is not significant at 5%.

### When the log-rank test is weak {#log-rank-power book=s-the-log-rank-test}

- Most powerful against proportional hazards alternatives
- Crossing hazards: early and late $d_{1j} - E_j$ have opposite signs and cancel
- Then compare restricted means or use a weighted version

> [!QUESTION] Is a non-significant log-rank test evidence the curves are equal?
> No. With crossing hazards, or six patients per arm, it has little power.

Note:
Because the test sums signed deviations over time, any alternative where one group does worse early and better late can produce a statistic near zero. The chapter returns to this under the Cox model, where the same failure appears as a coefficient that averages a time-varying effect. Keep the running example in mind too: with so few deaths, absence of significance says little.

## The Cox model

### Proportional hazards {#cox-model book=s-the-cox-model-and-partial-likelihood}

$$\lambda(t \mid \mathbf{z}) = \lambda_0(t)\exp(\mathbf{z}^\top\boldsymbol\beta)$$

- $\lambda_0$ is left completely unspecified
- Hazard ratio between two subjects: $\exp((\mathbf{z}_1 - \mathbf{z}_2)^\top\boldsymbol\beta)$, the same at every $t$
- Semiparametric: a finite-dimensional $\boldsymbol\beta$ and an infinite-dimensional $\lambda_0$

Note:
The model multiplies an arbitrary baseline hazard by a relative risk that depends on covariates through a log-linear form, the same log link as Poisson regression. The price of leaving the baseline unspecified is that the full likelihood involves an infinite-dimensional nuisance parameter. The next slide shows how Cox removed it.

### Why the baseline drops out {#partial-likelihood book=s-the-cox-model-and-partial-likelihood}

Given one death at $t_j$ among $R_j$, the chance it is $i_j$:

$$\frac{\lambda_0(t_j)e^{\mathbf{z}_{i_j}^\top\boldsymbol\beta}}{\sum_{l\in R_j}\lambda_0(t_j)e^{\mathbf{z}_l^\top\boldsymbol\beta}} \quad\Longrightarrow\quad PL(\boldsymbol\beta) = \prod_j \frac{e^{\mathbf{z}_{i_j}^\top\boldsymbol\beta}}{\sum_{l \in R_j}e^{\mathbf{z}_l^\top\boldsymbol\beta}}$$

> [!KEY]
> $\lambda_0(t_j)$ is shared by everyone at risk at $t_j$, so it cancels.

> [!QUESTION] Isn't this throwing information away?
> Only what the timing between deaths says. With $\lambda_0$ arbitrary, that carries little about $\boldsymbol\beta$.

Note:
At each death time, ask a lottery question: given that someone in the risk set died now, who was it? Each subject's chance is proportional to their hazard, and since all hazards share the factor lambda nought at that instant, it cancels. Multiplying over death times gives the partial likelihood. What it ignores is when deaths happen, and with the baseline left free, the gaps between death times say almost nothing about beta.

### Score, information, and the theorem {#cox-theorem book=s-the-cox-model-and-partial-likelihood}

$$U(\boldsymbol\beta) = \sum_j\big(\mathbf{z}_{i_j} - \bar{\mathbf{z}}_j(\boldsymbol\beta)\big)$$

- $\bar{\mathbf{z}}_j$: mean of $\mathbf{z}$ over $R_j$, weights $e^{\mathbf{z}^\top\boldsymbol\beta}$
- $I(\boldsymbol\beta)$: sum of the weighted covariances over risk sets
- **Cox (1975); Andersen and Gill (1982).** $\hat{\boldsymbol\beta}$ is consistent and asymptotically $N(\boldsymbol\beta, I(\boldsymbol\beta)^{-1})$
- Why: $U$ is a martingale in $t$

Note:
The score compares the covariate of the subject who died with the weighted average covariate of everyone at risk. The information is the weighted spread of covariates in each risk set. The asymptotic theory is the usual likelihood theory, but its justification is different: the score is a sum of martingale increments, one per death, so the martingale central limit theorem applies, under independent censoring and bounded covariates.

### The log-rank test is the Cox score test {#score-test book=s-the-cox-model-and-partial-likelihood}

With binary $z$ and $\boldsymbol\beta = 0$, every weight is equal:

$$\bar z_j(0) = \frac{n_{1j}}{n_j} \quad\Longrightarrow\quad U(0) = O - E$$

- Breslow estimator of the baseline: $\hat\Lambda_0(t) = \sum_{t_j\le t} d_j/\sum_{l\in R_j}e^{\mathbf{z}_l^\top\hat{\boldsymbol\beta}}$

Note:
At beta equal to zero, the weighted risk-set mean of a group indicator is the fraction of the risk set in group one, which is the expected count in the log-rank table. Summing the observed indicators gives the observed count. So the log-rank numerator is the Cox score, and without ties the information matches the hypergeometric variance term by term. Once beta hat is in hand, the Breslow estimator recovers the baseline cumulative hazard.

### Ties: Breslow and Efron {#ties book=s-the-cox-model-and-partial-likelihood}

$$\text{Breslow: } W_R^{\,d_j}, \qquad \text{Efron: } \prod_{k=0}^{d_j-1}\left(W_R - \tfrac{k}{d_j}W_D\right)$$

| | $\hat\beta$ | HR | Score at 0 |
|---|---|---|---|
| Efron | $-1.283$ | $0.277$ | |
| Breslow | $-1.248$ | $0.287$ | $2.20$ |
| Log-rank | | | $2.29$ |

> [!QUESTION] Why do Breslow's score and the log-rank differ?
> Same numerator $O - E = -1.724$; Breslow's information omits $(n_j - d_j)/(n_j - 1)$.

Note:
W R and W D are the summed relative risks over the risk set and the tied set. Breslow keeps the full risk set in the denominator for every tied death; Efron removes the tied deaths gradually, which tracks the average over orderings more closely. In the running example, group B has hazard ratio about 0.28 against group A, with standard error of beta hat about 0.89 under Efron. Both reduce to the plain partial likelihood when there are no ties.

### Checking proportional hazards {#schoenfeld book=s-checking-proportional-hazards}

Schoenfeld residual: $\mathbf{r}_j = \mathbf{z}_{i_j} - \bar{\mathbf{z}}_j(\hat{\boldsymbol\beta})$, summing to zero.

$$\mathbf{r}_j^* = d\,I(\hat{\boldsymbol\beta})^{-1}\mathbf{r}_j, \qquad \mathbb{E}[\mathbf{r}_j^*] + \hat{\boldsymbol\beta} \approx \boldsymbol\beta(t_j)$$

- Plot $\mathbf{r}_j^* + \hat{\boldsymbol\beta}$ against time; test for zero slope
- A trend: stratify, or add an interaction with a function of $t$

Note:
Each death time leaves one residual: the covariate of the subject who died minus the weighted mean of the risk set. They sum to zero because that is the score equation. Grambsch and Therneau showed that after scaling, the residuals plus beta hat track the coefficient path, so a smooth of this plot is a picture of beta over time. Flat means proportional hazards is fine.

# Beyond one event

Note:
This section sketches the theory under the asymptotics, extends to several event types, and lists where the assumptions fail.

### Counting processes {#counting-processes book=s-counting-processes-and-competing-risks}

$N_i(t) = \mathbf{1}\{X_i \le t, \delta_i = 1\}$, $Y_i(t) = \mathbf{1}\{X_i \ge t\}$.

$$M_i(t) = N_i(t) - \int_0^t Y_i(u)\lambda(u)\,du \text{ is a martingale}$$

- $\hat\Lambda - \Lambda = \int d\bar M/\bar Y$ where $\bar Y > 0$: mean zero
- Its variation is estimated by $\sum d_j/n_j^2$
- Rebolledo's CLT: Gaussian limits for Nelson–Aalen, Kaplan–Meier, Cox score

Note:
Recast each subject as a counting process that jumps at their observed death, and an at-risk indicator. Independent censoring is exactly the statement that the integrated hazard over the at-risk period is the compensator, the Doob–Meyer predictable part, so the difference is a martingale. Every estimator today is a stochastic integral against these martingales, which is why one central limit theorem covers them all. Delayed entry changes only Y.

### Competing risks {#competing-risks book=s-counting-processes-and-competing-risks}

Cause-specific hazards $\lambda_k$; cumulative incidence $F_k(t) = \int_0^t S(u^-)\lambda_k(u)\,du$.

```mermaid
flowchart LR
  A["Event-free"] -->|"λ₁ = 0.1"| B["Relapse"]
  A -->|"λ₂ = 0.2"| C["Death without relapse"]
```

At $t = 5$: $F_1 = 0.259$, but naive $1 - \hat S$ gives $0.393$.

Note:
With two exits from the event-free state, each has its own cause-specific hazard. The probability of relapse by time t needs the overall survival in the integrand, because a patient who has died cannot relapse. Treating deaths as censoring estimates one minus e to the minus Lambda one, a hypothetical world without the competing event. Cox regression on cause-specific hazards studies mechanism; Fine–Gray models the cumulative incidence directly.

### Where the conditions bite: censoring and tails {#bite-censoring book=s-where-the-conditions-bite}

- **Dependent censoring is untestable**: if sicker patients drop out, $\hat S$ is biased upward
- **The tail is thin**: censored last time, so $\hat S$ never reaches zero and the mean is not estimable
- Report the restricted mean $\int_0^\tau S(t)\,dt$ instead
- **Ignoring delayed entry** credits time before entry: immortal time bias

Note:
These three failures come from the data rather than the model. Dependent censoring cannot be fixed by more data because the observed law is the same under an independent model. The tail problem is visible in group A, whose curve stops at 0.25. Immortal time bias is common in registry studies, where subjects are counted at risk from diagnosis although they entered the study later.

### Where the conditions bite: the Cox model {#bite-cox book=s-where-the-conditions-bite}

- **Crossing hazards**: $\hat\beta$ estimates a censoring-weighted average of a varying log hazard ratio
- **Non-collapsibility**: omitting a prognostic covariate changes the hazard ratio, even when it is independent of treatment
- Frail subjects leave the risk set first, so survivors are selected

> [!WARNING]
> A hazard ratio conditions on survival to $t$. It is not the same as a ratio of risks.

Note:
Struthers and Kalbfleisch showed what a misspecified Cox fit estimates: an average of the log hazard ratio over time, weighted by the censoring pattern, so two trials of the same treatment can report different hazard ratios. Non-collapsibility is subtler: in a randomised trial, high-risk control patients die first, and the surviving control group becomes healthier than the surviving treated group, so the marginal ratio drifts toward one.

# Summary

Note:
This section collects the ideas, the formulas, and a guide to which tool answers which question.

### What to remember {#summary}

- Model the hazard; censored subjects contribute $e^{-\Lambda(x_i)}$
- Kaplan–Meier is the nonparametric MLE; Greenwood gives its variance
- The log-rank test is the Cox score test at $\boldsymbol\beta = 0$
- The partial likelihood removes $\lambda_0$ by conditioning on who dies
- Everything rests on independent censoring, which the data cannot check

Note:
If the audience keeps one sentence, it is the first: everything in survival analysis follows from writing the likelihood in hazard form. The rest are consequences. The last bullet is the caveat to carry into every applied analysis: the design, not the data, has to justify independent censoring.

### Which tool for which question {#decision-guide}

The following table pairs each question with the tool from today.

| Question | Tool |
|---|---|
| Survival curve, no model | Kaplan–Meier with Greenwood |
| Cumulative hazard | Nelson–Aalen |
| Do two groups differ? | Log-rank test |
| Covariate effects | Cox model, Efron ties |
| Is the hazard ratio constant? | Scaled Schoenfeld residuals |
| Several event types | Cumulative incidence |

Note:
Use this as a checklist when reading an applied paper. A survival analysis that reports one minus Kaplan–Meier with competing events, a Cox model without a proportional hazards check, or a mean lifetime from a curve that stops above zero has made one of today's errors.

### What comes next {#next}

- A censored time is a partly observed value that still carries information through the likelihood
- Censoring is one of many ways a value can go missing
- The next chapter: likelihood inference with missing data, and the EM algorithm

Note:
The censored likelihood integrated out what we did not see, the part of the lifetime after censoring. The next chapter generalises that move: when values are missing at random, the observed-data likelihood integrates over them, and the EM algorithm maximises it by alternating between filling in and refitting.
