---
title: Mixed and hierarchical models
subtitle: Variance components, BLUP, REML, and partial pooling
notes: |
  Observations that come in groups share something unmeasured. Today we model that sharing directly, estimate how much variation lives between groups, and see that the frequentist and Bayesian answers shrink in the same way.
---

# Introduction

Grouped data, and why independence fails.

Note:
This section states the problem, recalls the five results we lean on, and lays out the route through variance components, the linear mixed model, inference on variances, and the Bayesian view.

### Where independence fails {#hook}

- Four purity samples per batch, pupils per school, visits per patient
- Members of a group share an unmeasured cause
- Independent-error models give standard errors that are too small
- They also cannot say how much variation lies **between** groups

> [!QUESTION] Why not add a dummy variable for each group?
> That answers questions about these groups only. A random effect answers questions about the population of groups, with one parameter.

Note:
Start from the plant: five batches, four samples each. Two samples from one batch resemble each other because they share raw material. Generalised estimating equations from the previous chapter treated that correlation as a nuisance and fixed the standard errors. Today the grouping becomes part of the model, and the size of the between-group variation becomes a parameter we estimate and test.

### What you already know {#already-know book=s-what-you-already-know}

- GLS: $\hat{\boldsymbol\beta} = (X^\top V^{-1}X)^{-1}X^\top V^{-1}\mathbf y$ is BLUE for known $V$
- Cochran: $\text{SST} = \text{SSA} + \text{SSE}$ splits into independent $\chi^2$ pieces
- Wilks: $2\log\Lambda \xrightarrow{d} \chi^2_k$ for an interior null
- James-Stein shrinkage is an empirical Bayes rule
- GEE fits marginal coefficients for clustered data

Note:
Each of these returns today in a modified form. GLS is the estimator for the fixed effects once the covariance is modelled. Cochran gives the distribution of the ANOVA mean squares. Wilks breaks at a boundary, and we will see exactly how. James-Stein reappears as the prediction of group effects. GEE marginal coefficients are the comparison point for mixed models with non-normal responses.

### The road ahead {#roadmap}

The talk moves from one grouping factor to the general model and then to Bayes.

```mermaid
flowchart LR
  A["One-way random effects"] --> B["Linear mixed model and BLUP"]
  B --> C["ML, REML, boundary tests"]
  C --> D["Hierarchical Bayes and GLMMs"]
  D --> E["Summary"]
```

Note:
We begin with the simplest case, one random factor in a balanced design, because every quantity has a closed form there. Then the general model and Henderson's equations. Then how to estimate variances without bias and how to test whether one is zero. Last, the Bayesian version with the eight schools, the James-Stein link, and a short look at non-normal responses.

# Variance components

Note:
This section sets up the one-way random effects model, derives the expected mean squares, and computes everything for the batch data.

### Fixed or random? {#fixed-random book=s-fixed-and-random-effects}

- **Fixed**: the levels are the ones you care about, such as three named drugs
- **Random**: the levels are a sample from a population, such as five of the plant's batches
- A random factor costs one parameter, $\sigma_u^2$, not $m - 1$
- It correlates observations that share a level

> [!QUESTION] Can the same factor be fixed in one study and random in another?
> Yes. The choice follows the target of inference, not the factor.

Note:
Hospitals are fixed if the report compares these three hospitals, and random if the question is how much hospitals vary in general. The modelling consequence is large: m minus 1 free effects become one variance, and the covariance structure of the data changes. Keep this distinction about the target, because later the fixed-effects estimator returns as the safe choice when random effects are correlated with covariates.

### The one-way model {#one-way book=s-the-one-way-random-effects-model}

$$Y_{ij} = \mu + u_i + \varepsilon_{ij}, \quad u_i \sim N(0, \sigma_u^2), \quad \varepsilon_{ij} \sim N(0, \sigma^2)$$

- $m$ groups, $n$ per group, everything independent
- $\operatorname{Var}(Y_{ij}) = \sigma_u^2 + \sigma^2$ and $\operatorname{Cov}(Y_{ij}, Y_{ik}) = \sigma_u^2$

$$\rho = \frac{\sigma_u^2}{\sigma_u^2 + \sigma^2}$$

Note:
The intraclass correlation does two jobs at once. It is the correlation between two members of one group, and it is the share of total variance that lies between groups. Both readings come from the covariance line: the only thing two members share is the group effect, so their covariance is the group variance. When rho is zero, the groups carry no information beyond the individual errors.

### Expected mean squares {#ems book=s-the-one-way-random-effects-model}

**Theorem.** In the balanced model, independently,

$$\frac{\text{SSE}}{\sigma^2} \sim \chi^2_{m(n-1)}, \qquad \frac{\text{SSA}}{\sigma^2 + n\sigma_u^2} \sim \chi^2_{m-1}$$

- So $\mathbb{E}[\text{MSE}] = \sigma^2$ and $\mathbb{E}[\text{MSA}] = \sigma^2 + n\sigma_u^2$
- Key step: group means are iid $N(\mu, \sigma_u^2 + \sigma^2/n)$

Note:
The proof is one observation. The group means are independent normals with variance sigma u squared plus sigma squared over n, and SSA is n times their sum of squared deviations, so it is a scaled chi-square on m minus 1 degrees of freedom. SSE uses only deviations within groups, where the group effect cancels, and those deviations are independent of the means. Under the null of no group variance, the ratio of mean squares is exactly F.

### ANOVA estimators {#anova-estimators book=s-the-one-way-random-effects-model}

$$\hat\sigma^2 = \text{MSE}, \qquad \hat\sigma_u^2 = \frac{\text{MSA} - \text{MSE}}{n}$$

- Both unbiased, by matching moments
- $\hat\sigma_u^2 < 0$ exactly when $F = \text{MSA}/\text{MSE} < 1$
- Under $H_0: \sigma_u^2 = 0$, $F \sim F_{m-1, m(n-1)}$ exactly

> [!QUESTION] What do I do with a negative variance estimate?
> Report zero, and know that truncation makes the estimator biased upwards.

Note:
A negative estimate is not a bug. The estimator is a difference of two independent noisy quantities, and when the true group variance is small it falls below zero often. With five groups of four and a true ratio of a quarter, that happens about a quarter of the time. Truncating at zero is what software does, and REML does it automatically, at the cost of unbiasedness.

### The batch data {#batch-data book=s-the-one-way-random-effects-model}

| Batch | Measurements | Mean |
|---|---|---|
| 1 | 62, 70, 66, 74 | 68 |
| 2 | 58, 63, 55, 60 | 59 |
| 3 | 71, 66, 75, 72 | 71 |
| 4 | 64, 59, 68, 61 | 63 |
| 5 | 54, 61, 57, 52 | 56 |

$\bar y = 63.4$, $\text{MSA} = 153.2$ on 4 df, $\text{MSE} = 16.53$ on 15 df

$\hat\sigma_u^2 = 34.17$, $\hat\rho = 0.674$, $F = 9.27$, $p = 0.00056$

Note:
Work it at the board. SSA is four times the sum of squared deviations of the batch means from 63.4, which is 612.8. SSE is 248, the sum of squared deviations inside batches. Dividing by 4 and 15 gives the mean squares. The between-batch variance estimate is 153.2 minus 16.53, over 4. Two thirds of the variance in purity lies between batches, and the F test is decisive.

# The linear mixed model

Note:
This section generalises to any design, defines BLUP, and shows Henderson's equations and the shrinkage they produce.

### The general model {#lmm book=s-the-linear-mixed-model}

$$\mathbf y = X\boldsymbol\beta + Z\mathbf u + \boldsymbol\varepsilon, \quad \mathbf u \sim N(\mathbf 0, G), \quad \boldsymbol\varepsilon \sim N(\mathbf 0, R)$$

$$\mathbf y \sim N(X\boldsymbol\beta, V), \qquad V = ZGZ^\top + R$$

- One-way: blocks $\sigma^2 I_n + \sigma_u^2 J_n$ (compound symmetry)
- Random intercept and slope: $2 \times 2$ blocks of $G$ per subject
- For fixed variance parameters $\boldsymbol\theta$, $\hat{\boldsymbol\beta}$ is GLS

Note:
Everything in the one-way model fits this form. X holds the fixed covariates, Z maps each observation to its group effects, and G and R hold the variance parameters. Marginally the data are normal with covariance V, so for known variance parameters the fixed effects come from GLS, exactly as in the linear model chapter. The new questions are how to predict u and how to estimate theta.

### BLUP {#blup book=s-the-linear-mixed-model}

**Theorem.** With $G, R$ known, the best linear unbiased predictor of $\mathbf k^\top\boldsymbol\beta + \mathbf m^\top\mathbf u$ is $\mathbf k^\top\hat{\boldsymbol\beta} + \mathbf m^\top\hat{\mathbf u}$, where

$$\hat{\mathbf u} = GZ^\top V^{-1}(\mathbf y - X\hat{\boldsymbol\beta})$$

- Key step: best linear predictor of $\mathbf u$ from $\mathbf y$; under normality $\mathbb{E}[\mathbf u \mid \mathbf y]$
- Substituting GLS $\hat{\boldsymbol\beta}$ keeps optimality in the unbiased class

> [!QUESTION] Why "predict" rather than "estimate"?
> $\mathbf u$ is random. You predict a realised value, not a fixed parameter.

Note:
The covariance of u with y is G Z transpose, so the best linear predictor of u is that covariance times V inverse times the centred data. Under normality it is the conditional mean, which is the Bayesian reading we use later. The unknown beta is replaced by its GLS estimate, and Robinson's 1991 review collects several derivations showing this keeps the predictor best among unbiased linear predictors.

### Henderson's mixed model equations {#mme book=s-the-linear-mixed-model}

$$\begin{bmatrix} X^\top R^{-1}X & X^\top R^{-1}Z \\ Z^\top R^{-1}X & Z^\top R^{-1}Z + G^{-1} \end{bmatrix}\begin{bmatrix} \hat{\boldsymbol\beta} \\ \hat{\mathbf u} \end{bmatrix} = \begin{bmatrix} X^\top R^{-1}\mathbf y \\ Z^\top R^{-1}\mathbf y \end{bmatrix}$$

- Normal equations for $\lVert\mathbf y - X\boldsymbol\beta - Z\mathbf u\rVert^2_{R^{-1}} + \mathbf u^\top G^{-1}\mathbf u$
- BLUP is ridge regression on $\mathbf u$ with penalty $G^{-1}$

> [!QUESTION] Why not invert $V$ directly?
> $V$ is $N \times N$ and dense; $R^{-1}$ and $G^{-1}$ are usually block diagonal.

Note:
Henderson wrote these down for animal breeding, where N runs to millions. The equations solve for beta and u together and never form V inverse. They are least squares with a quadratic penalty on u, which is why the same predictor appears in machine learning as ridge regression. The penalty matrix is the inverse prior covariance: effects with small variance are penalised hard.

### Shrinkage in the batches {#batch-shrinkage book=s-the-linear-mixed-model}

$$\hat u_i = \frac{n\sigma_u^2}{n\sigma_u^2 + \sigma^2}(\bar Y_{i\cdot} - \bar Y_{\cdot\cdot}), \quad \text{plug-in factor } 1 - 1/F = 0.892$$

```mermaid
xychart-beta
  title "Batch means (bars) and BLUP predictions (line)"
  x-axis ["B1", "B2", "B3", "B4", "B5"]
  y-axis "Purity" 50 --> 75
  bar [68, 59, 71, 63, 56]
  line [67.50, 59.47, 70.18, 63.04, 56.80]
```

Note:
In the balanced one-way model the GLS estimate of mu is the grand mean, and each batch's deviation is multiplied by the signal share of its mean's variance. Plugging in the ANOVA estimates, that share is one minus one over F, 0.892 here. Batch 3 moves from 71 to 70.18 and batch 5 from 56 to 56.80. The shrinkage is mild because F is large: the batches really differ.

### Small groups shrink more {#unequal book=s-the-linear-mixed-model}

- Unequal sizes: factor $n_i\sigma_u^2/(n_i\sigma_u^2 + \sigma^2)$
- With $\sigma_u^2 = 4$, $\sigma^2 = 8$: $n_i = 2 \Rightarrow 0.5$, $n_i = 20 \Rightarrow 0.91$
- Shrinkage is strongest where the data are weakest

> [!QUESTION] Isn't it unfair to pull a small school's mean towards the average?
> It lowers total squared error. A two-pupil mean is mostly noise, and BLUP says so.

Note:
This is the property practitioners care about. A league table of school means ranks the smallest schools at both extremes, because small samples are noisy. BLUP pulls them in by an amount that depends on their size. A group with two observations keeps half its observed deviation; one with twenty keeps 91 percent. These numbers come from the classwork problem with group means 14, 9, and 11.

# Estimating and testing variances

Note:
This section explains why maximum likelihood underestimates variance components, how REML fixes it, and why the usual likelihood ratio test fails for a variance.

### ML is biased downwards {#ml-bias book=s-ml-and-reml}

- ML treats $\hat{\boldsymbol\beta}$ as if it were the true value
- For $\mathbf y \sim N(X\boldsymbol\beta, \sigma^2 I)$: ML gives $\text{RSS}/N$, not $\text{RSS}/(N-p)$
- Balanced one-way: $\hat\sigma^2_{u,\text{ML}} = [(1 - 1/m)\text{MSA} - \text{MSE}]/n$
- ML divides SSA by $m$; the number of groups sets the bias

Note:
The familiar divide-by-n bias of the sample variance is the simplest case. Fitting the mean uses up a degree of freedom, and maximum likelihood does not charge for it. In mixed models the bias is in the between-group variance, and it scales with the number of groups, not the number of observations. With five batches, ML divides by five where it should divide by four.

### REML {#reml book=s-ml-and-reml}

Maximise the likelihood of error contrasts $K^\top\mathbf y$, with $K^\top X = 0$:

$$\ell_R(\boldsymbol\theta) = -\tfrac12\left[\log\lvert V\rvert + \log\lvert X^\top V^{-1}X\rvert + \mathbf r^\top V^{-1}\mathbf r\right], \quad \mathbf r = \mathbf y - X\hat{\boldsymbol\beta}$$

- The middle term charges for the degrees of freedom spent on $\boldsymbol\beta$
- Same as integrating $\boldsymbol\beta$ out under a flat prior (Harville, 1974)

Note:
The contrasts have a distribution that does not involve beta, so their likelihood depends only on the variance parameters. Harville showed the result does not depend on which contrasts you choose and takes this closed form. The second reading, a marginal likelihood with beta integrated out, is the Bayesian justification. In the ordinary linear model it gives RSS over N minus p.

### ML against REML in the batches {#ml-reml-batches book=s-ml-and-reml}

| Method | $\hat\sigma_u^2$ | $\hat\sigma^2$ |
|---|---|---|
| ANOVA | 34.17 | 16.53 |
| REML | 34.17 | 16.53 |
| ML | 26.51 | 16.53 |

> [!QUESTION] Which one should I report?
> REML for variance components. Use ML when a likelihood ratio test compares different fixed effects.

Note:
In a balanced one-way design REML reproduces the ANOVA estimates whenever F is at least one. ML is 22 percent lower here because it divides SSA by five. The warning in the answer matters: REML likelihoods for models with different X are likelihoods of different contrasts, so they cannot be compared. Fit both models by ML for that test.

### A null on the boundary {#boundary book=s-testing-a-variance-component-on-the-boundary}

$H_0: \sigma_u^2 = 0$ sits on the edge of $[0, \infty)$, so Wilks fails.

**Theorem (Self and Liang, 1987).** With many independent groups,

$$2\log\Lambda \xrightarrow{d} \tfrac12\chi^2_0 + \tfrac12\chi^2_1$$

- Key step: the estimate behaves like $\max(Z, 0)$ with $Z \sim N(0,1)$
- 5% critical value: $\chi^2_{1,0.10} = 2.71$, not $3.84$

Note:
Wilks needs the estimator free to fall on both sides of the null. Here half the time the unconstrained estimate is negative, the constrained one is zero, and the likelihood ratio is exactly zero. The other half it behaves like a squared normal. The mixture halves every chi-square tail probability, so the naive test is conservative. Dropping a random slope and its covariance gives a half-half mixture of chi-square 1 and 2.

### Testing the batches {#boundary-batches book=s-testing-a-variance-component-on-the-boundary}

- $2\log\Lambda = 9.12$
- Mixture p-value $0.0013$; naive $\chi^2_1$ p-value $0.0025$
- Exact $F$ test: $F = 9.27$ on $(4, 15)$, $p = 0.00056$

> [!QUESTION] Should I use the mixture or the $F$ test?
> In a balanced design, the exact $F$ test. The mixture is for designs with no exact test.

Note:
All three agree here that batches differ. The mixture is an asymptotic result in the number of groups, and with five groups it is rough. The exact F test uses the distribution theory from the expected mean squares slide and needs no asymptotics. In unbalanced or crossed designs no exact test exists, and the mixture is the standard tool.

# Bayes, empirical Bayes, and GLMMs

Note:
This section puts a prior on the group effects, connects the result to James-Stein, and extends the model to non-normal responses.

### The eight schools {#eight-schools book=s-hierarchical-bayes-and-partial-pooling}

| School | A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|---|
| $y_j$ | 28 | 8 | −3 | 7 | −1 | 1 | 18 | 12 |
| $\sigma_j$ | 15 | 10 | 16 | 11 | 9 | 11 | 10 | 18 |

$$y_j \mid \theta_j \sim N(\theta_j, \sigma_j^2), \quad \theta_j \mid \mu, \tau \sim N(\mu, \tau^2), \quad p(\mu, \tau) \propto 1$$

Note:
Rubin's 1981 data: estimated effects of coaching on a test in eight schools, each with its own known standard error. The model is the one-way random effects model with unequal known error variances. The hyperparameters get a flat prior; the flat prior on tau rather than on log tau matters, as we will see. The question is how much to believe school A's 28.

### From complete to no pooling {#pooling book=s-hierarchical-bayes-and-partial-pooling}

$$\mathbb{E}[\theta_j \mid \mu, \tau, \mathbf y] = (1 - B_j)y_j + B_j\mu, \qquad B_j = \frac{\sigma_j^2}{\sigma_j^2 + \tau^2}$$

```mermaid
flowchart LR
  C["τ = 0: complete pooling, all θ = 7.69"] --> P["τ from posterior: partial pooling"]
  P --> N["τ → ∞: no pooling, θ = y"]
```

Note:
Tau is a dial. At zero every school gets the precision-weighted mean 7.69. At infinity each school keeps its own estimate. The homogeneity statistic is 4.71 on 7 degrees of freedom, so a moment estimate of tau squared truncates at zero and empirical Bayes would pool completely. Full Bayes averages over the posterior of tau, median 5.2, and lands in the middle.

### Partial pooling in the eight schools {#eight-results book=s-hierarchical-bayes-and-partial-pooling}

```mermaid
xychart-beta
  title "Observed effects (bars) and posterior means (line)"
  x-axis ["A", "B", "C", "D", "E", "F", "G", "H"]
  y-axis "Effect" -5 --> 30
  bar [28, 8, -3, 7, -1, 1, 18, 12]
  line [11.4, 7.9, 6.1, 7.6, 5.1, 6.1, 10.7, 8.5]
```

School A: posterior mean $11.4$, sd $8.3$.

Note:
The raw effects range from minus 3 to 28. The posterior means range from about 5 to 11. School A's 28 had a standard error of 15, so the data could not distinguish it from the others, and the posterior pulls it most of the way in. Its posterior standard deviation of 8.3 is smaller than the raw 15, because school A borrows information from the other seven.

### Empirical Bayes and James-Stein {#eb-js book=s-empirical-bayes-and-james-stein}

- BLUP with estimated variances is parametric empirical Bayes
- $\mathbb{E}[1/\chi^2_{m-1}] = 1/(m-3)$ makes $(m-3)\sigma^2/\text{SSA}$ unbiased for $\sigma^2/(\sigma^2 + n\sigma_u^2)$
- That weight gives Efron-Morris shrinkage to the grand mean, dominating for $m \ge 4$
- Batches, MSE as $\sigma^2$: weight $0.054$ (Stein) against $0.108$ (ANOVA)

Note:
This is the James-Stein estimator from the Bayesian chapter, shrinking towards an estimated grand mean instead of zero. Estimating the grand mean costs one dimension, so p minus 2 becomes m minus 3. The ANOVA plug-in uses m minus 1 instead and shrinks a little more. Both are frequentist procedures with a Bayesian derivation, which is the point of the chapter.

### Generalised linear mixed models {#glmm book=s-generalised-linear-mixed-models}

$$g(\mathbb{E}[Y_{ij} \mid \mathbf u_i]) = \mathbf x_{ij}^\top\boldsymbol\beta + \mathbf z_{ij}^\top\mathbf u_i, \quad \mathbf u_i \sim N(\mathbf 0, G)$$

- Likelihood $\prod_i\int\prod_j f(y_{ij} \mid \mathbf u)\phi_G(\mathbf u)\,d\mathbf u$ has no closed form
- Laplace and adaptive Gauss-Hermite: accurate for low-dimensional $\mathbf u_i$
- Penalised quasi-likelihood: cheap, biased towards zero for binary data in small clusters

Note:
Put a random effect inside a GLM and the marginal likelihood becomes an integral that only the normal-identity case solves exactly. Adaptive quadrature is the reliable default when each cluster has one or two random effects. Penalised quasi-likelihood linearises the model and was popular because it is fast, but with binary outcomes and few observations per cluster it underestimates both variances and coefficients.

### Conditional or marginal? {#conditional-marginal book=s-generalised-linear-mixed-models}

- GLMM coefficients compare units **with the same** $\mathbf u_i$
- GEE coefficients compare population averages
- Logistic: $\beta_{\text{marg}} \approx \beta/\sqrt{1 + c^2\sigma_u^2}$, $c \approx 0.588$
- $\sigma_u = 2$: factor about $0.65$

> [!QUESTION] Which coefficient do I report?
> The one that matches the decision: an individual's risk, or a population rate.

Note:
In a linear model the two coincide. With a nonlinear link they do not, because averaging a logistic curve over random intercepts flattens it. The Zeger, Liang and Albert approximation gives the size of the effect. A clinician advising one patient wants the conditional effect; a public health agency estimating how many fewer cases a policy prevents wants the marginal one.

### Where the conditions bite {#bite book=s-where-the-conditions-bite}

- $u_i$ correlated with covariates: GLS is biased; the within-group estimator is not
- Plug-in standard errors ignore uncertainty in $\hat{\boldsymbol\theta}$; use Kenward-Roger
- Boundary mixture with $m = 5$, $n = 4$: $P(2\log\Lambda = 0) = 0.668$, not $0.5$
- Prior $p(\tau) \propto 1/\tau$ gives an improper posterior

> [!WARNING]
> The random effects model assumes $\mathbb{E}[u_i \mid \mathbf x] = 0$. Check it with a Hausman test.

Note:
The first condition is the one applied work forgets most. If better-taught schools also enrol richer pupils, the school effect is correlated with income, and the random effects estimate of the income effect is biased. Differencing out school means removes the problem. The third line shows the mixture is asymptotic in groups. The last line explains why the eight schools model uses a flat prior on tau.

# Summary

Note:
We close with the key ideas, the formulas, a decision guide, and where the questions go next.

### Key ideas {#key-ideas}

- Random effects turn group differences into one variance parameter
- Expected mean squares give exact estimators and an exact $F$ test in balanced designs
- BLUP shrinks each group by the signal share of its mean's variance
- REML charges for fixed effects; ML underestimates variances
- A variance on the boundary needs a mixture reference, not $\chi^2_1$
- Partial pooling, BLUP, and James-Stein are one idea

Note:
If the audience remembers one line, make it the last. The frequentist prediction of a random effect, the empirical Bayes posterior mean, and the Stein shrinkage estimator are the same formula with different justifications. Each justification tells you something: BLUP says it is optimal among unbiased linear predictors, Bayes says it is a posterior mean, and Stein says it beats the raw means for every true value.

### Formulas to remember {#formulas}

| Quantity | Formula |
|---|---|
| Intraclass correlation | $\sigma_u^2/(\sigma_u^2 + \sigma^2)$ |
| Expected mean squares | $\sigma^2 + n\sigma_u^2$ and $\sigma^2$ |
| ANOVA estimator | $(\text{MSA} - \text{MSE})/n$ |
| BLUP | $GZ^\top V^{-1}(\mathbf y - X\hat{\boldsymbol\beta})$ |
| Shrinkage weight | $\sigma_j^2/(\sigma_j^2 + \tau^2)$ |
| Boundary null | $\tfrac12\chi^2_0 + \tfrac12\chi^2_1$ |

Note:
Six formulas cover the chapter. The first three are the one-way model. BLUP is the general prediction. The shrinkage weight is the Bayesian form, and it is the same weight as BLUP's with the noise variance of a group mean in place of sigma squared over n. The last line is the reference distribution for testing whether a variance component exists.

### Which tool, when {#which-when}

A guide for a grouped-data analysis.

```mermaid
flowchart TD
  S["Grouped data"] --> Q{"Levels a sample from a population?"}
  Q -->|no| F["Fixed effects"]
  Q -->|yes| C{"u correlated with covariates?"}
  C -->|yes| W["Within-group estimator"]
  C -->|no| N{"Normal response?"}
  N -->|yes| L["LMM by REML; BLUP for groups"]
  N -->|no| G["GLMM by adaptive quadrature, or GEE for marginal effects"]
```

Note:
The first question is the target of inference. The second protects against the bias from correlated effects. The third picks the likelihood machinery. Inside each leaf, the choices from today apply: REML for variances, ML for comparing fixed effects, the exact F test or the boundary mixture for testing a variance, and a full Bayesian fit when the number of groups is small and the variance estimate sits near zero.

### What's next {#whats-next book=s-stepping-up}

- BLUP as ridge returns in **Model selection and regularisation**
- Deep hierarchies need Markov chain Monte Carlo; the eight schools funnel is the classic test
- The next chapter, **Survival analysis**: what to do when a study ends before the event happens

Note:
Every model today assumed each response is eventually observed. Survival data break that: a patient still alive at the end of the study gives only a lower bound on survival time. The next chapter builds likelihoods for censored data. The shared-frailty survival model, a random effect inside a hazard model, is where the two chapters meet.
