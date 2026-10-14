---
tier: postgrad
minutes: 25
sources:
  - "McCulloch, Searle & Neuhaus, Generalized, Linear, and Mixed Models"
  - "Pinheiro & Bates, Mixed-Effects Models in S and S-PLUS"
  - "Gelman & Hill, Data Analysis Using Regression and Multilevel/Hierarchical Models"
  - "Gelman et al., Bayesian Data Analysis (3rd ed.) ch. 5"
questions:
  - q: |
      In the balanced one-way random effects model, derive $\mathbb{E}[\text{MSA}]$ and explain why the ANOVA estimator of $\sigma_u^2$ can be negative.
    a: |
      The group means $\bar Y_{i\cdot} = \mu + u_i + \bar\varepsilon_{i\cdot}$ are independent $N(\mu, \sigma_u^2 + \sigma^2/n)$, so $\sum_i(\bar Y_{i\cdot} - \bar Y_{\cdot\cdot})^2/(\sigma_u^2 + \sigma^2/n) \sim \chi^2_{m-1}$. Multiplying by $n$ gives $\text{SSA}/(\sigma^2 + n\sigma_u^2) \sim \chi^2_{m-1}$, so $\mathbb{E}[\text{MSA}] = \sigma^2 + n\sigma_u^2$. The estimator $(\text{MSA} - \text{MSE})/n$ is unbiased, but it is a difference of two independent random quantities, and it falls below zero whenever $\text{MSA} < \text{MSE}$. That event has probability $P(F_{m-1,m(n-1)} < 1/(1 + n\sigma_u^2/\sigma^2))$, which is substantial when $\sigma_u^2$ is small or $m$ is small.
  - q: |
      Why does REML estimate variance components with less bias than ML, and when should you not compare REML likelihoods?
    a: |
      ML maximises the likelihood jointly in $\boldsymbol\beta$ and the variance parameters, and it treats $\hat{\boldsymbol\beta}$ as if it were the true value, so it ignores the $p$ degrees of freedom spent estimating the mean. REML maximises the likelihood of error contrasts $K^\top\mathbf y$ with $K^\top X = 0$, whose distribution does not involve $\boldsymbol\beta$, and that likelihood carries the extra term $-\tfrac12\log\lvert X^\top V^{-1}X\rvert$ which accounts for the lost degrees of freedom. In the simplest case it turns RSS$/N$ into RSS$/(N-p)$. Because the contrasts depend on $X$, two models with different fixed effects have REML likelihoods for different data, so a likelihood ratio test on $\boldsymbol\beta$ must use ML.
  - q: |
      Why is the likelihood ratio statistic for $H_0: \sigma_u^2 = 0$ not asymptotically $\chi^2_1$, and what is its limit?
    a: |
      Wilks' theorem needs the null value to lie in the interior of the parameter space, so that the estimator can fall on either side of it. Here $\sigma_u^2 \ge 0$ and the null sits on the boundary. With many independent groups, the standardised unconstrained estimate behaves like $Z \sim N(0,1)$, and the constrained estimate is $\max(Z, 0)$, so the statistic behaves like $\max(Z,0)^2$. That equals zero with probability one half and $\chi^2_1$ otherwise, giving the mixture $\tfrac12\chi^2_0 + \tfrac12\chi^2_1$. Using $\chi^2_1$ doubles the p-value and makes the test conservative.
  - q: |
      Show that the BLUP of a group effect in the balanced one-way model, with variance components plugged in from ANOVA, shrinks the group deviation by the factor $1 - 1/F$.
    a: |
      The BLUP is $\hat u_i = \frac{n\sigma_u^2}{n\sigma_u^2 + \sigma^2}(\bar Y_{i\cdot} - \bar Y_{\cdot\cdot})$. Plug in $\hat\sigma^2 = \text{MSE}$ and $n\hat\sigma_u^2 = \text{MSA} - \text{MSE}$. The factor becomes $(\text{MSA} - \text{MSE})/\text{MSA} = 1 - \text{MSE}/\text{MSA} = 1 - 1/F$. A large $F$ says the groups differ a lot relative to noise, so the factor is near one and the data speak for themselves; an $F$ near one says the differences look like noise, and the predictions collapse to the grand mean.
---

[The linear model](/book/22-the-linear-model) allowed a known covariance
$\sigma^2 V$, and generalised estimating equations in
[Generalised linear models](/book/23-generalised-linear-models) left the
within-cluster correlation unmodelled. This tier models it. A random effect is
a group-level coefficient drawn from a distribution whose variance, a variance
component, becomes the target. You estimate the components, predict the
realised effects, test whether they exist, and see the frequentist and
Bayesian routes reach the same shrinkage.

## What you already know

- For known $V$, $\hat{\boldsymbol\beta}_{\text{GLS}} = (X^\top V^{-1}X)^{-1}X^\top V^{-1}\mathbf y$ is the best linear unbiased estimator.
- Cochran's theorem: one-way ANOVA's $\text{SST} = \text{SSA} + \text{SSE}$ splits into independent $\chi^2$ pieces.
- Wilks' theorem gives $2\log\Lambda \xrightarrow{d} \chi^2_k$ when the null value lies in the interior of $\Theta$.
- James-Stein shrinkage dominates the MLE of a normal mean in three or more dimensions, and it is an empirical Bayes rule.
- Generalised estimating equations fit marginal coefficients for clustered responses.

## Fixed and random effects

A factor's effects are **fixed** when the levels in the data are the ones you
care about, such as three named drugs. They are **random** when the levels are
a sample from a population you want to describe, such as five of the plant's
batches. The distinction concerns the target of inference. A random factor
with $m$ levels costs one parameter, $\sigma_u^2$, instead of $m-1$, and it
correlates observations in the same group.

## The one-way random effects model

The model has $m$ groups with $n$ observations each:

$$Y_{ij} = \mu + u_i + \varepsilon_{ij}, \qquad u_i \sim N(0, \sigma_u^2), \quad \varepsilon_{ij} \sim N(0, \sigma^2)$$

with every $u_i$ and $\varepsilon_{ij}$ independent. Then
$\operatorname{Var}(Y_{ij}) = \sigma_u^2 + \sigma^2$ and
$\operatorname{Cov}(Y_{ij}, Y_{ik}) = \sigma_u^2$ for $j \ne k$, so the
**intraclass correlation** $\rho = \sigma_u^2/(\sigma_u^2 + \sigma^2)$ is both
the within-group correlation and the between-group share of variance.

**Theorem (expected mean squares).** In the balanced model,
$\text{SSE}/\sigma^2 \sim \chi^2_{m(n-1)}$ and
$\text{SSA}/(\sigma^2 + n\sigma_u^2) \sim \chi^2_{m-1}$, independently. So
$\mathbb{E}[\text{MSE}] = \sigma^2$ and $\mathbb{E}[\text{MSA}] = \sigma^2 + n\sigma_u^2$.
The step that carries it: the group means $\bar Y_{i\cdot}$ are independent
$N(\mu, \sigma_u^2 + \sigma^2/n)$, SSA is $n$ times their sum of squared
deviations, and SSE uses only within-group deviations, independent of those
means.

The **ANOVA estimators** follow by matching moments:
$\hat\sigma^2 = \text{MSE}$ and $\hat\sigma_u^2 = (\text{MSA} - \text{MSE})/n$.
Both are unbiased, and $\hat\sigma_u^2$ is negative whenever
$F = \text{MSA}/\text{MSE} < 1$. Under $H_0: \sigma_u^2 = 0$, $F$ has an exact
$F_{m-1, m(n-1)}$ distribution.

The following table shows purity measurements, four from each of five batches:

| Batch | Measurements | Mean |
|---|---|---|
| 1 | 62, 70, 66, 74 | 68 |
| 2 | 58, 63, 55, 60 | 59 |
| 3 | 71, 66, 75, 72 | 71 |
| 4 | 64, 59, 68, 61 | 63 |
| 5 | 54, 61, 57, 52 | 56 |

The grand mean is $63.4$, $\text{SSA} = 612.8$, and $\text{SSE} = 248$, so
$\text{MSA} = 153.2$ on 4 degrees of freedom and $\text{MSE} = 16.53$ on 15.
Then $\hat\sigma_u^2 = (153.2 - 16.53)/4 = 34.17$ and $\hat\rho = 0.674$,
and $F = 9.27$ gives $p = 0.00056$.

## The linear mixed model

The general form is

$$\mathbf y = X\boldsymbol\beta + Z\mathbf u + \boldsymbol\varepsilon, \qquad \mathbf u \sim N(\mathbf 0, G), \quad \boldsymbol\varepsilon \sim N(\mathbf 0, R)$$

with $\mathbf u$ and $\boldsymbol\varepsilon$ independent, and $G$ and $R$
depending on variance parameters $\boldsymbol\theta$. Marginally
$\mathbf y \sim N(X\boldsymbol\beta, V)$ with $V = ZGZ^\top + R$. The one-way
model has blocks $\sigma^2 I_n + \sigma_u^2 J_n$, with $J_n$ the matrix of
ones; a random intercept and slope per subject gives $2 \times 2$ blocks in
$G$. For fixed $\boldsymbol\theta$, $\hat{\boldsymbol\beta}$ is GLS with
this $V$.

**Theorem (BLUP).** Let $G$ and $R$ be known and $\mathbf k^\top\boldsymbol\beta$
estimable. Among linear predictors $\mathbf a^\top\mathbf y$ with
$\mathbb{E}[\mathbf a^\top\mathbf y] = \mathbb{E}[\mathbf k^\top\boldsymbol\beta + \mathbf m^\top\mathbf u]$,
the one with smallest mean squared prediction error is
$\mathbf k^\top\hat{\boldsymbol\beta} + \mathbf m^\top\hat{\mathbf u}$, where

$$\hat{\mathbf u} = GZ^\top V^{-1}(\mathbf y - X\hat{\boldsymbol\beta})$$

The step that carries it: $GZ^\top V^{-1}(\mathbf y - X\boldsymbol\beta)$ is
the best linear predictor of $\mathbf u$ from $\mathbf y$ when $\boldsymbol\beta$ is known, and under normality it is
$\mathbb{E}[\mathbf u \mid \mathbf y]$. Replacing $\boldsymbol\beta$ by its
GLS estimate keeps the predictor optimal within the unbiased class. Robinson
(1991) collects several derivations.

**Henderson's mixed model equations** produce both estimates at once, without
inverting the $N \times N$ matrix $V$:

$$\begin{bmatrix} X^\top R^{-1}X & X^\top R^{-1}Z \\ Z^\top R^{-1}X & Z^\top R^{-1}Z + G^{-1} \end{bmatrix}\begin{bmatrix} \hat{\boldsymbol\beta} \\ \hat{\mathbf u} \end{bmatrix} = \begin{bmatrix} X^\top R^{-1}\mathbf y \\ Z^\top R^{-1}\mathbf y \end{bmatrix}$$

They are the normal equations for minimising
$(\mathbf y - X\boldsymbol\beta - Z\mathbf u)^\top R^{-1}(\mathbf y - X\boldsymbol\beta - Z\mathbf u) + \mathbf u^\top G^{-1}\mathbf u$,
so BLUP is ridge regression on $\mathbf u$ with penalty matrix $G^{-1}$.

In the balanced one-way model, $\hat\mu = \bar Y_{\cdot\cdot}$ and

$$\hat u_i = \frac{n\sigma_u^2}{n\sigma_u^2 + \sigma^2}(\bar Y_{i\cdot} - \bar Y_{\cdot\cdot})$$

With unequal sizes the factor is $n_i\sigma_u^2/(n_i\sigma_u^2 + \sigma^2)$,
so small groups shrink more. Plugging in the ANOVA estimates gives the factor
$1 - 1/F = 0.892$. Batch 3 is predicted at $63.4 + 0.892 \times 7.6 = 70.18$
rather than 71, and batch 5 at $56.80$ rather than 56.

## ML and REML

Maximum likelihood treats $\hat{\boldsymbol\beta}$ as the true value, so
its variance estimates are biased downwards: for $\mathbf y \sim N(X\boldsymbol\beta, \sigma^2 I)$
it gives RSS$/N$ rather than RSS$/(N-p)$. **Restricted maximum likelihood**
maximises the likelihood of error contrasts $K^\top\mathbf y$, where $K$ has
$N-p$ independent columns and $K^\top X = 0$. Harville (1974) showed that,
whichever $K$ you pick,

$$\ell_R(\boldsymbol\theta) = -\tfrac12\left[\log\lvert V\rvert + \log\lvert X^\top V^{-1}X\rvert + (\mathbf y - X\hat{\boldsymbol\beta})^\top V^{-1}(\mathbf y - X\hat{\boldsymbol\beta})\right] + \text{const}$$

The middle term charges for the degrees of freedom spent on
$\boldsymbol\beta$, and $\ell_R$ is also the marginal likelihood after
integrating $\boldsymbol\beta$ out under a flat prior.

In the balanced one-way model REML returns the ANOVA estimates when
$F \ge 1$, and ML returns $\hat\sigma_u^2 = [(1 - 1/m)\text{MSA} - \text{MSE}]/n$.
For the batches that is $26.51$ against REML's $34.17$. ML divides SSA by $m$
rather than $m-1$, so the number of groups, not of observations, sets the
bias.

## Testing a variance component on the boundary

The null $H_0: \sigma_u^2 = 0$ sits on the edge of $[0, \infty)$, so Wilks'
theorem does not apply.

**Theorem (Self and Liang, 1987).** For one variance component, with the
number of independent groups growing, the likelihood ratio statistic
satisfies $2\log\Lambda \xrightarrow{d} \tfrac12\chi^2_0 + \tfrac12\chi^2_1$,
where $\chi^2_0$ is a point mass at zero. The step that carries it: the
standardised unconstrained estimate is asymptotically $Z \sim N(0,1)$, the
constrained one is $\max(Z, 0)$, and the statistic behaves like
$\max(Z,0)^2$.

The 5% critical value is therefore $\chi^2_{1,0.10} = 2.71$, not $3.84$. For
the batches $2\log\Lambda = 9.12$, with mixture p-value $0.0013$ against a
naive $0.0025$. A balanced design has the exact $F$ test instead. Dropping a random slope
and its covariance with the intercept gives
$\tfrac12\chi^2_1 + \tfrac12\chi^2_2$ (Stram and Lee, 1994).

## Hierarchical Bayes and partial pooling

The eight schools data (Rubin, 1981) give coaching effects $y_j$ with known
standard errors $\sigma_j$. The following table lists them:

| School | A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|---|
| $y_j$ | 28 | 8 | −3 | 7 | −1 | 1 | 18 | 12 |
| $\sigma_j$ | 15 | 10 | 16 | 11 | 9 | 11 | 10 | 18 |

The model is $y_j \mid \theta_j \sim N(\theta_j, \sigma_j^2)$,
$\theta_j \mid \mu, \tau \sim N(\mu, \tau^2)$, and $p(\mu, \tau) \propto 1$.
Given the hyperparameters,

$$\theta_j \mid \mu, \tau, \mathbf y \sim N\big((1 - B_j)y_j + B_j\mu,\ (1 - B_j)\sigma_j^2\big), \qquad B_j = \frac{\sigma_j^2}{\sigma_j^2 + \tau^2}$$

Setting $\tau = 0$ is **complete pooling**: every $\theta_j$ equals the
precision-weighted mean $7.69$. Letting $\tau \to \infty$ is **no pooling**,
$\theta_j = y_j$. The homogeneity statistic is $Q = 4.71$ on 7 degrees of
freedom, so a moment estimate of $\tau^2$ truncates to zero. Full Bayes
averages over $p(\tau \mid \mathbf y)$, with median $5.2$ and 97.5th
percentile $20.7$. School A's posterior mean is $11.4$, standard deviation
$8.3$: between the raw $28$ and the pooled $7.69$. That is **partial
pooling**.

## Empirical Bayes and James-Stein

BLUP with estimated variance components is parametric empirical Bayes: the
posterior mean with $\boldsymbol\theta$ estimated from the marginal law of
$\mathbf y$. In the balanced
one-way model with $\sigma^2$ known, $\bar Y_{i\cdot} \sim N(\mu + u_i, \sigma^2/n)$,
and $\mathbb{E}[1/\chi^2_{m-1}] = 1/(m-3)$ makes $(m-3)\sigma^2/\text{SSA}$
unbiased for $\sigma^2/(\sigma^2 + n\sigma_u^2)$. Using it as the shrinkage
weight gives the Efron-Morris form of the
[James-Stein estimator](/book/17-the-bayesian-account), shrinking towards the
grand mean, which dominates the group means for $m \ge 4$. The ANOVA plug-in
uses $(m-1)$ in place of $(m-3)$. For the batches, treating MSE as $\sigma^2$,
the two weights are $0.054$ and $0.108$.

## Generalised linear mixed models

A **generalised linear mixed model** sets
$g(\mathbb{E}[Y_{ij} \mid \mathbf u_i]) = \mathbf x_{ij}^\top\boldsymbol\beta + \mathbf z_{ij}^\top\mathbf u_i$
with $\mathbf u_i \sim N(\mathbf 0, G)$. The likelihood
$\prod_i \int \prod_j f(y_{ij} \mid \mathbf u)\,\phi_G(\mathbf u)\,d\mathbf u$
has no closed form outside the normal case. Laplace and adaptive
Gauss-Hermite approximations work well when $\mathbf u_i$ has low dimension;
penalised quasi-likelihood is cheaper and biased towards zero for binary data
in small clusters.

The coefficients are **conditional**, comparing units with the same
$\mathbf u_i$. Generalised estimating equations estimate **marginal**
coefficients, averaged over the population. For a logistic random intercept,
$\beta_{\text{marg}} \approx \beta/\sqrt{1 + c^2\sigma_u^2}$ with
$c = 16\sqrt3/(15\pi) \approx 0.588$ (Zeger, Liang and Albert, 1988). With
$\sigma_u = 2$ the factor is about $0.65$. The two coefficients answer
different questions.

## Where the conditions bite

**The random effects must be uncorrelated with the covariates.** If schools
with better teaching also enrol richer pupils, $u_i$ is correlated with
$\mathbf x_{ij}$ and GLS is biased. The within-group estimator differences
$u_i$ away and stays consistent; the Hausman test compares the two.

**Plug-in standard errors are too small.** GLS with $\hat V$ ignores the
uncertainty in $\hat{\boldsymbol\theta}$, seriously so with few groups. The
Kenward-Roger correction adjusts the covariance and the degrees of freedom.

**The boundary mixture needs many groups.** For $m = 5$ and $n = 4$, the ML
estimate is zero, and so $2\log\Lambda = 0$, exactly when $F \le m/(m-1)$.
Under the null that has probability $P(F_{4,15} \le 1.25) = 0.668$, not one
half.

**The hyperprior on $\tau$ must give a proper posterior.** In the eight
schools, $p(\mathbf y \mid \tau)$ tends to a positive constant as
$\tau \to 0$, so the prior $p(\tau) \propto 1/\tau$, flat on $\log\tau$,
gives an improper posterior. A flat prior on $\tau$ does not.

## Stepping up

This chapter has no research tier; its open questions live in neighbouring
ones. The ridge reading of BLUP returns in
[Model selection and regularisation](/book/25-model-selection-and-regularisation),
where prediction chooses the penalty. Deep hierarchies need
[Markov chain Monte Carlo](/book/17a-monte-carlo-and-mcmc), and the eight schools posterior is the standard example of the funnel
geometry that defeats naive samplers. The research tier of
[The Bayesian account](/book/17-the-bayesian-account) follows empirical Bayes
into large-scale inference, where thousands of estimates share one estimated
prior.
