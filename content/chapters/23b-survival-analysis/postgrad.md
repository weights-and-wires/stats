---
tier: postgrad
minutes: 28
sources:
  - "Kalbfleisch & Prentice ch. 1–4"
  - "Klein & Moeschberger ch. 3–4, 7–9"
  - "Fleming & Harrington ch. 1–4"
  - "Aalen, Borgan & Gjessing ch. 2–4"
questions:
  - q: "Why does the Kaplan–Meier estimator take the product form $\\prod_{t_j \\le t}(1 - d_j/n_j)$, and in what sense is it a maximum likelihood estimator?"
    a: "Restrict attention to distributions that put mass only at the observed death times and beyond the last observation; any mass placed between death times lowers the censored likelihood. Parametrise such a distribution by its discrete hazards $h_j = P(T = t_j \\mid T \\ge t_j)$. The censored likelihood then factorises as $\\prod_j h_j^{d_j}(1-h_j)^{n_j - d_j}$, a product of binomial likelihoods, each maximised at $\\hat h_j = d_j/n_j$. Since $S(t) = \\prod_{t_j \\le t}(1 - h_j)$, invariance of the maximum likelihood estimator gives the Kaplan–Meier product. It is a nonparametric maximum likelihood estimator: the maximiser over all distributions, not over a parametric family."
  - q: "In the Cox model, why does the baseline hazard $\\lambda_0(t)$ disappear from the partial likelihood?"
    a: "Each factor of the partial likelihood is the conditional probability that the subject who died at $t_j$ is the one observed, given that exactly one death occurs at $t_j$ among the risk set $R_j$. That probability is $\\lambda_0(t_j)e^{\\mathbf{z}_i^\\top\\boldsymbol\\beta} / \\sum_{l \\in R_j}\\lambda_0(t_j)e^{\\mathbf{z}_l^\\top\\boldsymbol\\beta}$. The baseline hazard is common to every subject at the same time, so it is a factor of the numerator and of every term in the denominator, and it cancels. Only the relative risks $e^{\\mathbf{z}^\\top\\boldsymbol\\beta}$ remain."
  - q: "Show that the log-rank test is the score test of $\\beta = 0$ in a Cox model with one binary covariate, when there are no ties."
    a: "The Cox score is $U(\\beta) = \\sum_j (z_{i_j} - \\bar z_j(\\beta))$, where $\\bar z_j(\\beta)$ is the mean of $z$ over the risk set weighted by $e^{\\beta z}$. At $\\beta = 0$ the weights are equal, so $\\bar z_j(0) = n_{1j}/n_j$, the fraction of the risk set in group 1. Summing $z_{i_j}$ counts the observed deaths in group 1, and summing $n_{1j}/n_j$ gives the expected count, so $U(0) = O - E$. The information at $0$ is $\\sum_j (n_{1j}/n_j)(1 - n_{1j}/n_j)$, which is the hypergeometric variance when $d_j = 1$. So $U(0)^2/I(0)$ is exactly the log-rank statistic."
  - q: "Why does one minus the Kaplan–Meier estimator, computed for cause 1 with deaths from cause 2 treated as censored, overstate the probability of dying from cause 1?"
    a: "Treating cause-2 deaths as censored estimates $1 - \\exp(-\\Lambda_1(t))$, the probability of a cause-1 death in a world where cause 2 has been removed. In the real world, a subject who dies of cause 2 can never die of cause 1, so the cumulative incidence is $F_1(t) = \\int_0^t S(u^-)\\lambda_1(u)\\,du$, where $S$ is overall survival and is smaller than $\\exp(-\\Lambda_1)$. With constant hazards $0.1$ and $0.2$, at $t = 5$ the first quantity is $0.393$ and the true cumulative incidence is $0.259$."
---

In a survival study a subject still alive at the close, or lost to
follow-up, contributes only a lower bound on their lifetime. This tier writes
the likelihood for such data, derives from it the nonparametric estimators of
the survival curve and the log-rank test, and builds the Cox model, whose
partial likelihood estimates covariate effects without estimating the
baseline hazard.

## What you already know

- A maximum likelihood estimator solves the score equation, and
  $\hat\theta \xrightarrow{d} N(\theta, I(\theta)^{-1})$ under regularity
  conditions.
- The score, Wald, and likelihood ratio tests of a $k$-dimensional
  hypothesis all have a $\chi^2_k$ limit under the null.
- The delta method: $\operatorname{Var}(g(\hat\theta)) \approx
  g'(\theta)^2\operatorname{Var}(\hat\theta)$.
- A generalised linear model acts through a linear predictor
  $\mathbf{z}^\top\boldsymbol\beta$, often through a log link, as in
  [Generalised linear models](/book/23-generalised-linear-models).
- The exponential distribution is memoryless and Weibull lifetimes are not,
  as in [The standard families](/book/09-the-standard-families).

## Hazard, survival, and cumulative hazard

Let $T \ge 0$ be a continuous lifetime with density $f$ and survival function
$S(t) = P(T > t)$. The **hazard** is the event rate among those still at risk,

$$\lambda(t) = \lim_{h \downarrow 0} \frac{P(t \le T < t + h \mid T \ge t)}{h} = \frac{f(t)}{S(t)},$$

and the **cumulative hazard** is $\Lambda(t) = \int_0^t \lambda(u)\,du$.
Since $\lambda = -\tfrac{d}{dt}\log S$, the three determine each other:

$$S(t) = e^{-\Lambda(t)}, \qquad f(t) = \lambda(t)\,e^{-\Lambda(t)}.$$

The exponential has constant hazard $\lambda$. The Weibull with
$\Lambda(t) = \lambda t^k$ has hazard $\lambda k t^{k-1}$, increasing for
$k > 1$ and decreasing for $k < 1$. For a discrete lifetime with hazards
$h_j = P(T = t_j \mid T \ge t_j)$, the identity becomes
$S(t) = \prod_{t_j \le t}(1 - h_j)$, and this gap between product and
exponential reappears below as the gap between two estimators.

## Censoring, truncation, and the likelihood

You observe $X_i = \min(T_i, C_i)$ and $\delta_i = \mathbf{1}\{T_i \le C_i\}$
for a censoring time $C_i$. Right censoring is **type I** (a fixed end date),
**type II** (stop at the $r$-th failure), or **random** (staggered entry,
dropout). **Left** and **interval censoring** mean the event happened before
the first look or between two visits. **Truncation** is different: under
delayed entry, a unit that fails before its entry time $V_i$ never enters
the sample, so its contribution is conditional on $T_i > V_i$, and it joins
the risk set at $V_i$.

The key assumption is **independent censoring**: among subjects still under
observation at $t$, the event rate equals the population hazard,

$$P(t \le T < t + dt \mid T \ge t, C \ge t) = \lambda(t)\,dt.$$

It holds when $T \perp C$, given covariates. If the censoring law is also
**non-informative**, free of $\theta$, the likelihood factorises and the
censoring factor drops out:

$$L(\theta) \propto \prod_{i=1}^n f(x_i)^{\delta_i} S(x_i)^{1-\delta_i} = \prod_{i=1}^n \lambda(x_i)^{\delta_i} e^{-\Lambda(x_i)}.$$

A death contributes its density, and a censored subject its survival
probability. For the exponential,
$\ell(\lambda) = d\log\lambda - \lambda\sum_i x_i$ with $d = \sum_i\delta_i$,
so $\hat\lambda = d/\sum_i x_i$: deaths divided by total time at risk. The
observed information is $d/\hat\lambda^2$, so the standard error is
$\hat\lambda/\sqrt d$. Precision is counted in deaths, not in subjects.

For the Weibull, $\ell = d\log(\lambda k) + (k-1)\sum_i\delta_i\log x_i -
\lambda\sum_i x_i^k$, so $\hat\lambda(k) = d/\sum_i x_i^k$ and the profile
likelihood in $k$ is maximised numerically. Covariates can enter through
$\log T = \mathbf{z}^\top\boldsymbol\beta + \sigma W$, the **accelerated
failure time** model; the Weibull is the only such family that also has
proportional hazards.

The running example follows two groups of six patients, with times in months
and $+$ marking a censored time. Group A, the control, has $3, 5, 5, 8^+, 10,
14^+$. Group B, the treatment, has $6, 9^+, 12, 16, 20^+, 24^+$. The
exponential fit gives $\hat\lambda_A = 4/45 = 0.089$ and $\hat\lambda_B =
3/87 = 0.034$ deaths per month.

## The Kaplan–Meier estimator

Let $t_1 < t_2 < \cdots$ be the distinct death times, $n_j$ the number at
risk, $\#\{i : X_i \ge t_j\}$, and $d_j$ the deaths at $t_j$. The
**Kaplan–Meier**, or product-limit, estimator is

$$\hat S(t) = \prod_{t_j \le t}\left(1 - \frac{d_j}{n_j}\right).$$

**Theorem (Kaplan and Meier, 1958).** Under independent censoring,
$\hat S$ is the nonparametric maximum likelihood estimator of $S$. The step
that carries the proof: mass placed between death times only lowers the
likelihood, so restrict to discrete hazards $h_j$ at the $t_j$. The
likelihood becomes $\prod_j h_j^{d_j}(1-h_j)^{n_j - d_j}$, a product of
binomial likelihoods maximised at $\hat h_j = d_j/n_j$, and invariance
gives $\hat S$.

**Greenwood's formula.** Write $\log\hat S(t) = \sum_{t_j\le t}\log(1 - \hat
h_j)$ and treat the $\hat h_j$ as uncorrelated binomial proportions. The
delta method gives $\operatorname{Var}(\log(1 - \hat h_j)) \approx
d_j/\{n_j(n_j - d_j)\}$, so

$$\widehat{\operatorname{Var}}\,\hat S(t) = \hat S(t)^2 \sum_{t_j \le t}\frac{d_j}{n_j(n_j - d_j)}.$$

For group A, the following table holds the computation.

| $t_j$ | $n_j$ | $d_j$ | $\hat S(t_j)$ | Greenwood SE | $\hat\Lambda(t_j)$ |
|---|---|---|---|---|---|
| 3 | 6 | 1 | 0.833 | 0.152 | 0.167 |
| 5 | 5 | 2 | 0.500 | 0.204 | 0.567 |
| 10 | 2 | 1 | 0.250 | 0.204 | 1.067 |

The subject censored at 8 counts in the risk sets at 3 and 5, then leaves
without a jump. The estimated median is 5 months, where $\hat S$ first
reaches $0.5$, and $\hat S$ is undefined beyond the censored time 14.

## The Nelson–Aalen estimator

Estimating the cumulative hazard directly gives the **Nelson–Aalen**
estimator and its variance estimate,

$$\hat\Lambda(t) = \sum_{t_j \le t}\frac{d_j}{n_j}, \qquad \widehat{\operatorname{Var}}\,\hat\Lambda(t) = \sum_{t_j\le t}\frac{d_j}{n_j^2}.$$

Kaplan–Meier is the product $\prod(1 - \Delta\hat\Lambda)$ of the same
increments, and $1 - x \le e^{-x}$ gives $e^{-\hat\Lambda(t)} \ge \hat S(t)$
always. In group A at $t = 10$, $e^{-1.067} = 0.344$ against $\hat S =
0.250$. The two agree when risk sets are large and each increment is small.

## The log-rank test

To test $H_0\colon S_1 = S_2$, form a $2\times 2$ table at each death time:
group by died or survived. Given the margins, the deaths in group 1,
$d_{1j}$, are hypergeometric under $H_0$, with

$$E_j = \frac{d_j n_{1j}}{n_j}, \qquad V_j = \frac{d_j n_{1j}(n_j - n_{1j})(n_j - d_j)}{n_j^2(n_j - 1)}.$$

The **log-rank statistic** is $\left(\sum_j (d_{1j} - E_j)\right)^2/\sum_j
V_j$, which tends to $\chi^2_1$ under $H_0$. In the running example, group B
has $O = 3$ deaths against $E = 4.724$ expected, with $V = 1.301$, so the
statistic is $2.29$ and $p = 0.13$. The test is most powerful against
proportional hazards alternatives and loses power when the hazards cross.

## The Cox model and partial likelihood

The **Cox proportional hazards model** is

$$\lambda(t \mid \mathbf{z}) = \lambda_0(t)\exp(\mathbf{z}^\top\boldsymbol\beta),$$

with the baseline hazard $\lambda_0$ left unspecified. Two subjects have
hazard ratio $\exp((\mathbf{z}_1 - \mathbf{z}_2)^\top\boldsymbol\beta)$ at
every $t$.

With no ties, let $i_j$ die at $t_j$ with risk set $R_j$. Given that one
death occurs at $t_j$, the probability that it is $i_j$ is
$\lambda_0(t_j)e^{\mathbf{z}_{i_j}^\top\boldsymbol\beta}/\sum_{l\in
R_j}\lambda_0(t_j)e^{\mathbf{z}_l^\top\boldsymbol\beta}$, and
$\lambda_0(t_j)$ cancels. Cox's **partial likelihood** is the product,

$$PL(\boldsymbol\beta) = \prod_j \frac{\exp(\mathbf{z}_{i_j}^\top\boldsymbol\beta)}{\sum_{l \in R_j}\exp(\mathbf{z}_l^\top\boldsymbol\beta)}.$$

**Theorem (Cox, 1975; Andersen and Gill, 1982).** Under independent
censoring and bounded covariates, the partial likelihood score
$U(\boldsymbol\beta) = \sum_j(\mathbf{z}_{i_j} - \bar{\mathbf{z}}_j(\boldsymbol\beta))$,
where $\bar{\mathbf{z}}_j$ is the mean of $\mathbf{z}$ over $R_j$ with weights
$e^{\mathbf{z}^\top\boldsymbol\beta}$, has mean zero, and
$\hat{\boldsymbol\beta}$ is consistent and asymptotically normal with
covariance $I(\boldsymbol\beta)^{-1}$. Here $I$ is the sum over death times
of the weighted covariance of $\mathbf{z}$ over $R_j$. The step that carries
the proof: $U$ is a martingale in $t$, so the martingale central limit
theorem applies.

At $\beta = 0$ with a binary group indicator, $\bar z_j(0) = n_{1j}/n_j$, so
$U(0) = O - E$. The log-rank test is the score test from the Cox model.
Having $\hat{\boldsymbol\beta}$, the **Breslow estimator** recovers the
baseline: $\hat\Lambda_0(t) = \sum_{t_j\le t} d_j/\sum_{l\in
R_j}e^{\mathbf{z}_l^\top\hat{\boldsymbol\beta}}$.

**Ties.** For $d_j$ tied deaths in the set $D_j$, write $W_R$ and $W_D$ for
the sums of $e^{\mathbf{z}^\top\boldsymbol\beta}$ over $R_j$ and $D_j$.
The two standard denominators are

$$\text{Breslow: } W_R^{\,d_j}, \qquad \text{Efron: } \prod_{k=0}^{d_j-1}\left(W_R - \tfrac{k}{d_j}W_D\right).$$

Efron's tracks the average over orderings of the tied deaths more closely. In the running
example, with $z = 1$ for group B and the tie at 5, Efron gives $\hat\beta
= -1.283$, a hazard ratio of $0.277$ with standard error $0.886$, and
Breslow gives $\hat\beta = -1.248$. Breslow's score at zero is exactly $O -
E = -1.724$; its score statistic is $2.20$ against the log-rank $2.29$,
because its information omits the factor $(n_j - d_j)/(n_j - 1)$.

## Checking proportional hazards

The **Schoenfeld residual** at $t_j$ is $\mathbf{r}_j = \mathbf{z}_{i_j} -
\bar{\mathbf{z}}_j(\hat{\boldsymbol\beta})$; they sum to zero by the score
equation. Grambsch and Therneau (1994) show that if the coefficient varies
as $\boldsymbol\beta(t)$, the scaled residuals
$\mathbf{r}_j^* = d\,I(\hat{\boldsymbol\beta})^{-1}\mathbf{r}_j$ satisfy
$\mathbb{E}[\mathbf{r}_j^*] + \hat{\boldsymbol\beta} \approx \boldsymbol\beta(t_j)$.
Plot $\mathbf{r}_j^* + \hat{\boldsymbol\beta}$ against time and test for
zero slope. A trend means the hazard ratio drifts; stratify on that
covariate or add an interaction with a function of $t$.

## Counting processes and competing risks

Let $N_i(t) = \mathbf{1}\{X_i \le t, \delta_i = 1\}$ and $Y_i(t) =
\mathbf{1}\{X_i \ge t\}$. Under independent censoring, $M_i(t) = N_i(t) -
\int_0^t Y_i(u)\lambda(u)\,du$ is a martingale: the integral is the
compensator of $N_i$ in the Doob–Meyer decomposition. Writing $\bar N$ and
$\bar Y$ for the sums, $\hat\Lambda(t) - \Lambda(t) = \int_0^t d\bar
M(u)/\bar Y(u)$ wherever $\bar Y > 0$, a stochastic integral with mean zero.
Its predictable variation is estimated by $\sum d_j/n_j^2$, and Rebolledo's
martingale central limit theorem gives Gaussian process limits for
Nelson–Aalen, Kaplan–Meier, and the Cox score. Delayed entry needs only a
different $Y_i$.

With **competing risks**, the event has a cause $K \in \{1, \dots, m\}$. The
cause-specific hazard is $\lambda_k(t) = \lim_{h\downarrow0}P(t \le T < t+h,
K = k \mid T \ge t)/h$, overall survival is $S = \exp(-\sum_k\Lambda_k)$,
and the **cumulative incidence** is $F_k(t) = \int_0^t
S(u^-)\lambda_k(u)\,du$, estimated by Aalen–Johansen. Treating other causes
as censoring estimates $1 - e^{-\Lambda_k(t)}$, which exceeds $F_k(t)$. With
constant hazards $0.1$ and $0.2$, at $t = 5$ these are $0.393$ and $0.259$.
Cox regression on $\lambda_k$ answers questions about mechanism; the
Fine–Gray model of the subdistribution hazard targets $F_k$ directly.

## Where the conditions bite

**Dependent censoring is untestable.** If sicker patients drop out, $\hat
S$ is biased upward. Tsiatis (1975) shows that any joint law of $(T, C)$ has
an independent counterpart giving the same law of $(X, \delta)$, so the data
can't detect the failure.

**The tail is thin.** When the largest time is censored, $\hat S$ never
reaches zero and the mean lifetime is not estimable. Report the restricted
mean $\int_0^\tau S(t)\,dt$ for a chosen $\tau$ instead.

**Ignoring delayed entry inflates survival.** Counting a subject at risk
before entry credits them with time in which they could not have been seen
to die: immortal time bias.

**Proportional hazards can fail.** With crossing hazards, $\hat\beta$
converges to a weighted average of a time-varying log hazard ratio, with
weights that depend on the censoring pattern (Struthers and Kalbfleisch,
1986), and the log-rank test can miss a real difference.

**Hazard ratios are not collapsible.** Omitting a prognostic covariate,
even one independent of treatment, changes the hazard ratio and breaks
proportionality, because frail subjects leave the risk set first.

## Stepping up

This chapter has no research tier, but the subject continues past it.
Causal survival analysis replaces hazard ratios, which condition on a
selected set of survivors, with contrasts of survival curves or restricted
means under interventions, using the tools of
[Causal questions](/book/26-causal-questions). Flexible regression for
censored data, from survival forests to neural Cox models, raises questions
of semiparametric efficiency and valid inference after model search.
Dependently censored data call for partial identification, and prediction
intervals for censored lifetimes are a growing use of the methods in
[Conformal prediction](/book/25a-conformal-prediction).
