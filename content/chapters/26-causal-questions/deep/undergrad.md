---
tier: undergrad
minutes: 26
sources:
  - title: "Ding, A First Course in Causal Inference (2023), chapters 3 to 5 and 10 to 12"
    url: "https://arxiv.org/abs/2305.18793"
  - title: "Hernán and Robins, Causal Inference: What If, chapters 2, 7, 8, and 12"
    url: "https://miguelhernan.org/whatifbook"
  - title: "Cunningham, Causal Inference: The Mixtape, chapters on directed acyclic graphs and on matching and subclassification"
    url: "https://mixtape.scunning.com/"
  - title: "Wager, Causal Inference: A Statistical Learning Approach, chapters 1 and 2"
    url: "https://web.stanford.edu/~swager/causal_inf_book.pdf"
---

The core tier derived the randomisation identity and the selection-bias
decomposition, then stated three results without proof: that the propensity
score removes as much confounding as the full covariate vector, that
regression adjustment recovers the average treatment effect, and that
adjusting for a collider manufactures bias. This page proves the first,
shows the second needs a constant effect and says what the coefficient
estimates otherwise, and puts an exact number on the third. It also
covers the two classical ways to analyse a randomised experiment, derives
inverse probability weighting, and gives a simulation that runs every
estimator on the same confounded data.

## Two ways to analyse a randomised experiment

Take a small experiment: 8 plots of land, 4 chosen at random to receive a
fertiliser, yields in the following table.

| | Yields | Mean |
|---|---|---|
| Treated | 7, 9, 8, 10 | 8.50 |
| Control | 5, 6, 8, 4 | 5.75 |

The difference in means is $\hat\tau = 2.75$. Two traditions ask different
questions of it.

**Fisher's exact test** asks whether the data are compatible with the
**sharp null** that the fertiliser did nothing to any plot,
$Y_i(1) = Y_i(0)$ for every $i$. Under that null, every plot's yield would
have been the same whichever group it landed in, so all eight yields are
fixed, and the only randomness is which 4 of the 8 were labelled
treated. There are $\binom84 = 70$ equally likely labellings. The
difference in means for a labelling with treated total $S$ is
$(S/4) - (57 - S)/4 = (2S - 57)/4$, since the eight yields sum to 57. It
reaches 2.75 or more when $S \ge 34$, which happens for $\{10, 9, 8, 8\}$
and for $\{10, 9, 8, 7\}$ with either of the two 8s: three labellings. The
exact one-sided p-value is $3/70 \approx 0.043$. No distributional
assumption was made. The randomisation itself is the model, the same
permutation logic as in [Resampling and rank methods](/book/24-resampling-and-rank-methods).

**Neyman's approach** asks how precisely $\hat\tau$ estimates the average
effect $\tau = \frac1n\sum_i(Y_i(1) - Y_i(0))$ over these $n$ units, with
potential outcomes held fixed and only the assignment random. With $n_1$
treated and $n_0$ controls under complete randomisation, the treated mean is
a simple random sample of size $n_1$, without replacement, from the $n$
values $Y_i(1)$. Write $S_1^2$, $S_0^2$ for the finite-population variances
of the $Y_i(1)$ and $Y_i(0)$, $S_{10}$ for their covariance, and $S_\tau^2$
for the variance of the individual effects, all four dividing by $n - 1$.
The sampling-without-replacement
variance formula gives

$$\operatorname{Var}(\bar Y_1) = \frac{S_1^2}{n_1} - \frac{S_1^2}{n}, \qquad \operatorname{Var}(\bar Y_0) = \frac{S_0^2}{n_0} - \frac{S_0^2}{n}, \qquad \operatorname{Cov}(\bar Y_1, \bar Y_0) = -\frac{S_{10}}{n}$$

and since $S_\tau^2 = S_1^2 + S_0^2 - 2S_{10}$,

$$\operatorname{Var}(\hat\tau) = \frac{S_1^2}{n_1} + \frac{S_0^2}{n_0} - \frac{S_\tau^2}{n}$$

The last term needs both potential outcomes of each unit, so it can never
be estimated. Dropping it gives the usual estimate $s_1^2/n_1 + s_0^2/n_0$,
which is **conservative**: too large unless the effect is the same for
every unit. For the fertiliser data, $s_1^2 = 1.67$ and $s_0^2 = 2.92$, so
the estimated standard error is $\sqrt{1.67/4 + 2.92/4} \approx 1.07$.

The two approaches answer different questions. Fisher tests whether any
plot responded. Neyman estimates the average response. A treatment that
helps half the plots by 2 and harms the other half by 2 has an average
effect of zero, and Fisher's sharp null is still false.

## Weighting by the inverse propensity

Stratification needs enough units in every level of $X$. When $X$ has many
values, a different estimator uses the propensity score directly. Under
ignorability and positivity,

$$\mathbb{E}\left[\frac{TY}{e(X)}\right] = \mathbb{E}\left[\frac{\mathbb{E}[T Y(1) \mid X]}{e(X)}\right] = \mathbb{E}\left[\frac{\mathbb{E}[T \mid X]\,\mathbb{E}[Y(1) \mid X]}{e(X)}\right] = \mathbb{E}[Y(1)]$$

The first step uses consistency, $TY = TY(1)$, and the tower property. The
second uses ignorability to split the conditional expectation of a product.
The third uses $\mathbb{E}[T \mid X] = e(X)$, which needs $e(X) > 0$. The
same argument gives $\mathbb{E}[(1-T)Y/(1 - e(X))] = \mathbb{E}[Y(0)]$. So

$$\hat\tau_{\text{IPW}} = \frac1n\sum_{i=1}^n\left[\frac{T_iY_i}{e(X_i)} - \frac{(1 - T_i)Y_i}{1 - e(X_i)}\right]$$

is unbiased. Each treated unit stands in for $1/e(X_i)$ units: itself and
the similar units who were not treated. A treated unit that had only a 20
per cent chance of treatment represents five people.

Apply it to the core tier's bootcamp. Enrolment probability is
$e = 40/200 = 0.2$ with no experience and $e = 160/200 = 0.8$ with some,
across 400 applicants. The treated part is
$[40(52)/0.2 + 160(70)/0.8]/400 = (10400 + 14000)/400 = 61$, and the control
part is $[160(48)/0.8 + 40(62)/0.2]/400 = (9600 + 12400)/400 = 55$. The
estimate is $61 - 55 = 6$, the stratified answer. With a discrete $X$ and
the propensity estimated by the stratum proportions, the two estimators are
algebraically identical. Weighting generalises stratification to settings
where the strata are too many to form.

The price is variance. The variance of $\hat\tau_{\text{IPW}}$ contains
terms like $\mathbb{E}[Y(1)^2/e(X)]$, which grow without bound as $e(X)$
approaches 0. A stratum where 2 per cent of units are treated gives each
treated unit a weight of 50, and the estimate swings with those few units.
Normalising the weights to sum to one within each arm, the **Hájek**
estimator, usually cuts the variance a great deal, as the simulation below
shows.

## Why the propensity score is enough

The core tier quoted Rosenbaum and Rubin's result. Here is the proof, in two
steps, for binary $T$.

**Step 1, balance.** $T \perp X \mid e(X)$. It suffices to show that
$P(T = 1 \mid X, e(X)) = P(T = 1 \mid e(X))$. The left side is $e(X)$,
because $e(X)$ is a function of $X$ and adds nothing to it. For the right
side, use the tower property:

$$P(T = 1 \mid e(X)) = \mathbb{E}\left[P(T = 1 \mid X) \mid e(X)\right] = \mathbb{E}[e(X) \mid e(X)] = e(X)$$

The two sides agree. Among units with the same propensity score, the
distribution of $X$ is the same for treated and control units, whatever the
dimension of $X$. This is what a propensity-score analysis checks when it
compares covariate means within score bands.

**Step 2, ignorability given the score.** Suppose $(Y(1), Y(0)) \perp T \mid
X$. Then, writing $\mathbf{Y} = (Y(1), Y(0))$,

$$P(T = 1 \mid \mathbf{Y}, e(X)) = \mathbb{E}\left[P(T = 1 \mid \mathbf{Y}, X) \mid \mathbf{Y}, e(X)\right] = \mathbb{E}\left[e(X) \mid \mathbf{Y}, e(X)\right] = e(X)$$

The middle step uses ignorability: given $X$, the potential outcomes carry
no information about $T$. The result does not depend on $\mathbf{Y}$, so
$\mathbf{Y} \perp T \mid e(X)$. Every stratification or weighting argument
that worked with $X$ works with the single number $e(X)$.

The theorem is about the true score. In practice $e(X)$ is estimated, often
by logistic regression, and the proof then holds only as well as the
fitted model matches the true one. And the theorem does nothing for a
confounder missing from $X$.

## What the regression coefficient on treatment averages

The core tier said regression adjustment recovers the average treatment
effect under ignorability and a correct model. When the effect varies
across strata, a regression of $Y$ on $T$ and stratum indicators is
correctly specified for the mean of $Y$ in the control group but not for the
effect, and its coefficient on $T$ estimates a different average.

Fit $Y$ on $T$ and a full set of indicators for the strata of $X$. By the
Frisch-Waugh-Lovell theorem from [The linear model](/book/22-the-linear-model),
the coefficient on $T$ equals the slope from regressing $Y$ on the residual
of $T$ after removing the stratum indicators. That residual is $T_i -
\hat e_x$, where $\hat e_x$ is the treated share in unit $i$'s stratum $x$.
So

$$\hat\beta_T = \frac{\sum_i (T_i - \hat e_{x_i})Y_i}{\sum_i (T_i - \hat e_{x_i})^2}$$

Within stratum $x$, with $n_x$ units and means $\bar y_{1x}$, $\bar y_{0x}$,
the numerator contributes $n_x\hat e_x(1 - \hat e_x)(\bar y_{1x} - \bar
y_{0x})$ and the denominator contributes $n_x\hat e_x(1 - \hat e_x)$. Hence

$$\hat\beta_T = \sum_x w_x\hat\tau_x, \qquad w_x = \frac{n_x\hat e_x(1 - \hat e_x)}{\sum_{x'} n_{x'}\hat e_{x'}(1 - \hat e_{x'})}$$

The regression averages the stratum effects with weights proportional to
the variance of treatment within each stratum, not to the stratum's share of
the population. Strata where nearly everyone or nearly no one is treated
count for little.

Take two strata of 100 units each. In stratum A, half are treated and the
effect is 2. In stratum B, 90 per cent are treated and the effect is 10. The
average treatment effect is $6$, and the effect on the treated, weighting by
treated counts 50 and 90, is $(100 + 900)/140 \approx 7.14$. The regression
weights are $100(0.5)(0.5) = 25$ and $100(0.9)(0.1) = 9$, so
$\hat\beta_T = (25 \times 2 + 9 \times 10)/34 \approx 4.12$, which is
neither. When effects are the same in every stratum all three coincide,
which is the case the core tier's statement covers.

## Each assumption, broken on purpose

The core tier listed the assumptions. Each one below gets a concrete case
where it fails and a number for what goes wrong.

**Adjusting for a collider.** Let $T$ and $Y$ be independent $N(0, 1)$, so
the true effect of $T$ on $Y$ is zero, and let $C = T + Y + U$ with $U \sim
N(0, 1)$ independent. The covariances are $\operatorname{Var}(T) = 1$,
$\operatorname{Var}(C) = 3$, $\operatorname{Cov}(T, C) = 1$,
$\operatorname{Cov}(Y, T) = 0$, and $\operatorname{Cov}(Y, C) = 1$. The
population regression of $Y$ on $(T, C)$ has coefficients

$$\begin{bmatrix} 1 & 1 \\ 1 & 3 \end{bmatrix}^{-1}\begin{bmatrix} 0 \\ 1 \end{bmatrix} = \frac12\begin{bmatrix} 3 & -1 \\ -1 & 1 \end{bmatrix}\begin{bmatrix} 0 \\ 1 \end{bmatrix} = \begin{bmatrix} -0.5 \\ 0.5 \end{bmatrix}$$

"Controlling for $C$" reports an effect of $-0.5$ where the truth is 0,
and more data only estimates the wrong number more precisely.

**An unmeasured confounder.** Let $U$ drive both, $T = U + V$ and
$Y = \tau T + \gamma U + \varepsilon$, with $U$, $V$, $\varepsilon$ independent and $U$,
$V$ of variance 1. Regressing $Y$ on $T$ alone gives $\tau + \gamma\,
\operatorname{Cov}(T, U)/\operatorname{Var}(T) = \tau + \gamma/2$. This is
the omitted-variable bias formula, and it is the potential-outcomes
selection-bias term written for a linear model. Its size depends on
$\gamma$, which no analysis of $(T, Y)$ can reveal.

**Positivity.** If every applicant with prior experience enrols, the
stratum "some experience, not enrolled" is empty, the within-stratum
difference does not exist, and the inverse weight $1/(1 - e)$ is infinite.
The data can still estimate the effect among the inexperienced, but not
the population average. Near-violations are more common: a propensity of
0.99 gives each control unit in that stratum a weight of 100.

**Interference.** In a vaccine trial inside one town, vaccinating many
people protects the unvaccinated through fewer infections. Each person's
$Y(0)$ then depends on how many others were treated, so $Y_i(0)$ is not a
single number. The difference in means estimates the effect of your own
vaccination at the trial's coverage, not the effect of a vaccination
programme, which also includes the protection passed to others.

**Hidden versions of treatment.** "Exercise" as a treatment covers running,
swimming, and weightlifting. If their effects differ, $Y(1)$ is not
well defined, and an observational estimate mixes the versions in whatever
proportion people happened to choose, which a policy promoting one of them
would not reproduce.

## A simulation to run

The following code builds a population where a binary confounder $X$ raises
both the chance of treatment and the outcome, and the effect is 2 when
$X = 0$ and 10 when $X = 1$, so the average treatment effect is 6. It then
applies every estimator on this page.

```python
import numpy as np

rng = np.random.default_rng(7)
n = 100_000
X = rng.binomial(1, 0.5, n)                       # confounder
e = np.where(X == 1, 0.9, 0.5)                    # propensity score
T = rng.binomial(1, e)
tau = np.where(X == 1, 10.0, 2.0)                 # effect differs by stratum
Y = 50 + 15 * X + tau * T + rng.normal(0, 5, n)   # true ATE = 6

naive = Y[T == 1].mean() - Y[T == 0].mean()
strat = sum(np.mean(X == x) * (Y[(T == 1) & (X == x)].mean()
            - Y[(T == 0) & (X == x)].mean()) for x in (0, 1))
w1, w0 = T / e, (1 - T) / (1 - e)
ht = np.mean(w1 * Y) - np.mean(w0 * Y)
hajek = (w1 @ Y) / w1.sum() - (w0 @ Y) / w0.sum()
ols = np.linalg.lstsq(np.c_[np.ones(n), T, X], Y, rcond=None)[0][1]
print([round(v, 2) for v in (naive, strat, ht, hajek, ols)])
```

This seed prints 14.33, 6.03, 7.35, 6.17, and 4.05. The naive difference
is more than double the truth, because treated units are mostly from the
high-outcome stratum; its population value is $14.29$. Stratification lands
on 6. The regression lands near $4.12$, the variance-weighted average from
the previous section, and adding more data would not move it towards 6. The
unnormalised weighting estimator is unbiased but noisy: across 40 seeds its
standard deviation is about 0.51, against 0.09 for the Hájek version,
because a control unit in stratum $X = 1$ carries weight 10 and an outcome
near 65.

These ideas run through the rest of the book. The kidney-stone reversal is
conditional probability from [Conditioning and Bayes](/book/06-conditioning-and-bayes).
Fisher's test is a permutation test. The regression weights come from the
algebra of [The linear model](/book/22-the-linear-model). A model chosen for
predictive accuracy, as in
[Model selection and regularisation](/book/25-model-selection-and-regularisation),
can include a collider and predict well while giving the wrong causal
answer. And ignorability assumes units are exchangeable once $X$ is fixed,
which observations ordered in time violate, the subject of
[Data in time](/book/27-data-in-time).

## Further reading

- Ding,
  [*A First Course in Causal Inference*](https://arxiv.org/abs/2305.18793)
  (2023). Chapters 3 to 5 develop Fisher's and Neyman's approaches with the
  finite-population variance derivation, and chapters 10 to 12 cover the
  propensity score and weighting at exactly this page's level.
- Hernán and Robins,
  [*Causal Inference: What If*](https://miguelhernan.org/whatifbook).
  Chapters 7 and 8 on confounding and selection bias, with the collider
  examples, and chapter 12 on inverse probability weighting.
- Cunningham,
  [*Causal Inference: The Mixtape*](https://mixtape.scunning.com/).
  The chapters on directed acyclic graphs and on matching and
  subclassification work collider bias, stratification, and weighting with
  code and real data.
- Wager,
  [*Causal Inference: A Statistical Learning Approach*](https://web.stanford.edu/~swager/causal_inf_book.pdf),
  chapters 1 and 2. Randomised experiments and inverse propensity weighting
  written for a student about to meet the machine learning methods of the
  research tier.
