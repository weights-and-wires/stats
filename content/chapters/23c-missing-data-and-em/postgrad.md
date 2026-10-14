---
tier: postgrad
minutes: 25
sources:
  - "Casella & Berger §7.2"
  - "Little & Rubin ch. 1, 6, 8, 10, 15"
  - "McLachlan & Krishnan ch. 3–5"
  - "Dempster, Laird & Rubin (1977), JRSS B 39(1)"
questions:
  - q: |
      State the conditions under which the missingness mechanism is ignorable for likelihood inference, and explain why each is needed.
    a: |
      Two conditions are needed. The data must be missing at random, $P(R \mid y_{\text{obs}}, y_{\text{mis}}; \psi) = P(R \mid y_{\text{obs}}; \psi)$ at the observed $y_{\text{obs}}$ and $R$, so that the mechanism factor comes out of the integral over $y_{\text{mis}}$. The parameters must also be distinct: $(\theta, \psi)$ ranges over a product space, so that the mechanism factor carries no information about $\theta$. With both, the full likelihood is $L(\theta \mid y_{\text{obs}}) \times g(\psi)$, and maximising over $\theta$ ignores $g$. Without the first, the mechanism factor depends on $y_{\text{mis}}$ and cannot be separated; without the second, dropping it throws away information about $\theta$.
  - q: |
      Prove that one EM iteration never decreases the observed-data log-likelihood.
    a: |
      Write $\ell(\theta) = Q(\theta \mid \theta^{(t)}) - H(\theta \mid \theta^{(t)})$, where $H(\theta \mid \theta^{(t)}) = \mathbb{E}_{\theta^{(t)}}[\log k(Y_{\text{mis}} \mid y_{\text{obs}}; \theta) \mid y_{\text{obs}}]$ and $k$ is the conditional density of the missing data. The M-step gives $Q(\theta^{(t+1)} \mid \theta^{(t)}) \ge Q(\theta^{(t)} \mid \theta^{(t)})$. Jensen's inequality gives $H(\theta \mid \theta^{(t)}) - H(\theta^{(t)} \mid \theta^{(t)}) = -\mathrm{KL}(k_{\theta^{(t)}} \,\Vert\, k_\theta) \le 0$ for every $\theta$. Subtracting the two decompositions at $\theta^{(t+1)}$ and $\theta^{(t)}$ gives $\ell(\theta^{(t+1)}) - \ell(\theta^{(t)}) \ge 0$.
  - q: |
      In the genetic linkage example EM converges with rate about 0.133. What does that number measure, and how does it relate to the standard error?
    a: |
      It is the fraction of missing information at the MLE, $I_{\text{mis}}(\hat\theta)/I_{\text{com}}(\hat\theta) = 57.8/435.3 \approx 0.133$: the share of the complete-data information that the unobserved split of the first cell would have supplied. Each iteration shrinks the error by this factor. The observed information is what remains, $I_{\text{obs}} = I_{\text{com}} - I_{\text{mis}} \approx 377.5$, so the standard error is $377.5^{-1/2} \approx 0.051$. A rate near one would signal both slow convergence and a weakly identified parameter.
  - q: |
      Why does single imputation from the fitted model give confidence intervals that are too narrow, and how do Rubin's rules fix this?
    a: |
      A completed dataset is analysed as if the imputed values had been observed, so the analysis counts them as data and ignores the uncertainty about what they should be. Multiple imputation draws $m$ completed datasets from the posterior predictive distribution of the missing values, including uncertainty about the parameters. Rubin's rules add the between-imputation variance $B$ to the average within-imputation variance $W$, giving $T = W + (1 + 1/m)B$. The extra term is exactly the variance that single imputation leaves out.
  - q: |
      Why is inverse probability weighting unbiased under MAR, and what does it share with the Horvitz-Thompson estimator?
    a: |
      With response propensity $\pi(x) = P(R = 1 \mid X = x) > 0$ and MAR given $X$, $\mathbb{E}[RY/\pi(X)] = \mathbb{E}[Y\,\mathbb{E}[R \mid X, Y]/\pi(X)] = \mathbb{E}[Y]$, because $\mathbb{E}[R \mid X, Y] = \pi(X)$. The Horvitz-Thompson estimator weights each sampled unit by the reciprocal of its known inclusion probability; IPW does the same with response in place of selection, except that $\pi$ is estimated rather than set by design. Both need every unit to have a positive probability of being seen.
---

Every likelihood so far assumed you saw the whole sample. Real datasets have
gaps, and latent-variable models such as mixtures have gaps by construction:
the component label is a value nobody recorded. This tier asks three
questions. When can you write the likelihood of what you saw and ignore why
the rest is missing? How do you maximise that likelihood when it is an
integral over the missing values? And how do you report uncertainty, or
check a conclusion, when the reason for missingness cannot be learned from
the data?

## What you already know

- The MLE solves $\ell'(\theta) = 0$, and $I(\theta)^{-1}$ approximates its
  variance ([Likelihood](/book/14-likelihood)).
- Jensen's inequality, and $\mathrm{KL}(p \,\Vert\, q) \ge 0$ with
  equality if and only if $p = q$.
- Exponential family MLEs match observed and expected sufficient statistics.
- A posterior predictive distribution integrates the model over the
  posterior of $\theta$.
- Propensity scores reweight units to remove selection on covariates
  ([Causal questions](/book/26-causal-questions)).

## Missingness mechanisms and ignorability

Split the complete data into $y = (y_{\text{obs}}, y_{\text{mis}})$ and let
$R$ be the matrix of response indicators. Model $f(y; \theta)$ for the data
and $P(R \mid y; \psi)$ for the mechanism. Rubin (1976) named three cases:

- **MCAR**: $P(R \mid y; \psi)$ does not depend on $y$.
- **MAR**: $P(R \mid y; \psi) = P(R \mid y_{\text{obs}}; \psi)$, evaluated at
  the observed data.
- **MNAR**: the mechanism depends on $y_{\text{mis}}$.

The full likelihood is

$$L(\theta, \psi \mid y_{\text{obs}}, R) = \int f(y_{\text{obs}}, y_{\text{mis}}; \theta)\, P(R \mid y_{\text{obs}}, y_{\text{mis}}; \psi)\, dy_{\text{mis}}$$

Under MAR the mechanism leaves the integral, and the likelihood factorises
into $L(\theta \mid y_{\text{obs}}) \cdot P(R \mid y_{\text{obs}}; \psi)$,
with $L(\theta \mid y_{\text{obs}}) = \int f(y; \theta)\, dy_{\text{mis}}$.
If, in addition, $\theta$ and $\psi$ are **distinct**, ranging over a product
space, the mechanism is **ignorable**: likelihood and Bayesian inference
about $\theta$ use $L(\theta \mid y_{\text{obs}})$ alone. MAR is a statement
about the realised data, and it suffices for likelihood inference; frequentist
statements over repeated samples need it for every possible response pattern
(Seaman and colleagues, 2013, call this "everywhere MAR").

## Why complete cases and single imputation mislead

Complete-case analysis is unbiased for every estimand under MCAR, at a cost
in precision. Under MAR it can be biased. If $Y$ goes missing more often when
$X$ is large, the complete-case mean of $Y$ under-represents large-$X$ units.
The complete-case regression of $Y$ on $X$ stays unbiased whenever
missingness depends on $X$ alone, because conditioning on $X$ removes the
selection.

Single imputation repairs the bias and breaks the variance. Mean imputation
leaves $\bar y$ unchanged but multiplies the sample variance by
$(n_{\text{obs}} - 1)/(n - 1)$ and attenuates correlations. Imputing a fitted
regression prediction keeps relationships but places every imputed point on
the line. Either way, a standard analysis of the completed data counts guesses
as observations, and intervals are too short.

## The EM algorithm

Maximising $L(\theta \mid y_{\text{obs}})$ directly needs the integral.
Dempster, Laird, and Rubin (1977) observed that the complete-data likelihood
is usually easy, and alternated two steps from a starting value $\theta^{(0)}$:

$$Q(\theta \mid \theta^{(t)}) = \mathbb{E}_{\theta^{(t)}}\big[\log f(y_{\text{obs}}, Y_{\text{mis}}; \theta) \mid y_{\text{obs}}\big], \qquad \theta^{(t+1)} = \operatorname*{arg\,max}_\theta Q(\theta \mid \theta^{(t)})$$

The first is the **E-step** and the second the **M-step**. When the complete
data form an exponential family, the E-step reduces to computing the expected
sufficient statistics, and the M-step is the complete-data MLE with those in
place of the unseen ones.

**Theorem (ascent).** Every EM iteration satisfies
$\ell(\theta^{(t+1)}) \ge \ell(\theta^{(t)})$, where $\ell$ is the
observed-data log-likelihood. The step that carries it: with
$k(y_{\text{mis}} \mid y_{\text{obs}}; \theta)$ the conditional density of the
missing data,

$$\ell(\theta) = Q(\theta \mid \theta^{(t)}) - H(\theta \mid \theta^{(t)}), \qquad H(\theta \mid \theta^{(t)}) = \mathbb{E}_{\theta^{(t)}}\big[\log k(Y_{\text{mis}} \mid y_{\text{obs}}; \theta) \mid y_{\text{obs}}\big]$$

The M-step raises $Q$. Jensen's inequality gives
$H(\theta \mid \theta^{(t)}) - H(\theta^{(t)} \mid \theta^{(t)}) = -\mathrm{KL}(k_{\theta^{(t)}} \,\Vert\, k_\theta) \le 0$,
so $-H$ cannot fall. Any step that merely raises $Q$, a **generalised EM**,
keeps the property; the ECM algorithm replaces a hard M-step by a sequence of
conditional maximisations for this reason. Equivalently,
$\ell(\theta) \ge \mathbb{E}_q[\log f(y_{\text{obs}}, Y_{\text{mis}}; \theta)] + \operatorname{Ent}(q)$
for every density $q$, with equality at $q = k_\theta$, and EM is coordinate
ascent on this lower bound.

## Three examples

**Genetic linkage.** Counts $y = (125, 18, 20, 34)$ fall in four cells with
probabilities $\big(\tfrac12 + \tfrac\theta4, \tfrac{1-\theta}4, \tfrac{1-\theta}4, \tfrac\theta4\big)$.
Split the first cell into unseen parts $x_1$ and $x_2$ with probabilities
$\tfrac12$ and $\tfrac\theta4$. The complete data are binomial in $\theta$,
so the steps are

$$x_2^{(t)} = 125\,\frac{\theta^{(t)}/4}{1/2 + \theta^{(t)}/4}, \qquad \theta^{(t+1)} = \frac{x_2^{(t)} + 34}{x_2^{(t)} + 34 + 18 + 20}$$

From $\theta^{(0)} = 0.5$, the iterates are $0.6082$, $0.6243$, $0.6265$,
$0.6268$, converging to $\hat\theta = 0.6268$.

**Gaussian mixture.** For $K$ components with weights $\lambda_j$, means $\mu_j$,
and variances $\sigma_j^2$, the label is the missing datum. The E-step computes
responsibilities $w_{ij} = \lambda_j \phi_j(x_i) / \sum_l \lambda_l \phi_l(x_i)$, with
$\phi_j$ the $N(\mu_j, \sigma_j^2)$ density. The M-step sets
$\lambda_j = \sum_i w_{ij}/n$, $\mu_j$ to the $w$-weighted mean, and $\sigma_j^2$
to the $w$-weighted variance.

**Censored normal.** With $X_i \sim N(\mu, 1)$ and values above $c$ recorded
only as exceeding $c$, the E-step replaces each censored value by
$\mathbb{E}[X \mid X > c] = \mu + \phi(c - \mu)/(1 - \Phi(c - \mu))$, and
the M-step averages. The same E-step drives the Tobit model and censored
survival times.

## Rate of convergence and missing information

Write $I_{\text{com}}(\theta) = \mathbb{E}_\theta[-\nabla^2 \log f(y; \theta) \mid y_{\text{obs}}]$
and $I_{\text{mis}}(\theta) = \operatorname{Var}_\theta[\nabla \log k(Y_{\text{mis}} \mid y_{\text{obs}}; \theta) \mid y_{\text{obs}}]$.
Differentiating the identity $\ell = Q - H$ twice at $\hat\theta$ gives the
**missing information principle**,

$$I_{\text{obs}}(\hat\theta) = I_{\text{com}}(\hat\theta) - I_{\text{mis}}(\hat\theta)$$

Differentiating the M-step equation shows that the EM map $M$ has Jacobian
$DM = I_{\text{com}}^{-1} I_{\text{mis}}$ at $\hat\theta$, so near the
maximum $\theta^{(t+1)} - \hat\theta \approx DM\,(\theta^{(t)} - \hat\theta)$.
EM converges linearly, at a rate equal to the largest eigenvalue of $DM$, the
largest **fraction of missing information**. In the linkage example,
$I_{\text{com}} = 435.3$ and $I_{\text{mis}} = 57.8$, so the rate is
$0.133$, which the iterates confirm. Newton's method is quadratic but needs
$I_{\text{obs}}$; EM trades speed for stability and simplicity.

## Standard errors from EM

EM returns no Hessian. **Louis' formula** (1982) computes the observed
information from complete-data quantities at the MLE:

$$I_{\text{obs}}(\hat\theta) = \mathbb{E}\big[-\nabla^2 \ell_c(\hat\theta) \mid y_{\text{obs}}\big] - \operatorname{Var}\big[\nabla \ell_c(\hat\theta) \mid y_{\text{obs}}\big]$$

where $\ell_c$ is the complete-data log-likelihood. In the linkage example,
$x_2$ given the data is binomial, the variance term is
$125\, p(1-p)/\hat\theta^2 = 57.8$ with $p = \hat\theta/(2 + \hat\theta)$, and
$I_{\text{obs}} = 377.5$, so $\operatorname{se}(\hat\theta) = 0.0515$.
The **SEM** algorithm of Meng and Rubin (1991) avoids the second term: it
estimates $DM$ by running single EM steps from perturbed points, then
returns $(\mathrm{Id} - DM)^{-1} I_{\text{com}}^{-1}$ as the
covariance, which equals $I_{\text{obs}}^{-1}$ by the principle above.

## Multiple imputation and Rubin's rules

Multiple imputation separates filling from analysing. Draw $\theta^*$ from
its posterior, draw $Y_{\text{mis}}$ from $k(\cdot \mid y_{\text{obs}}; \theta^*)$,
repeat $m$ times, and analyse each completed dataset as if it were complete,
giving estimates $\hat Q_j$ with variances $U_j$. **Rubin's rules** combine
them:

$$\bar Q = \frac1m \sum_j \hat Q_j, \qquad T = W + \Big(1 + \frac1m\Big) B$$

where $W = \frac1m \sum_j U_j$ is the mean within-imputation variance and $B$ the sample
variance of the $\hat Q_j$. Intervals use a $t$ distribution with
$\nu = (m-1)(1 + 1/r)^2$ degrees of freedom, where
$r = (1 + 1/m)B/W$. For large $\nu$, the ratio $(1 + 1/m)B/T$ estimates the
fraction of missing information for the estimand. The rules are valid when the
imputation is **proper**, drawing $\theta^*$ rather than fixing $\hat\theta$,
and **congenial** with the analysis model.

## Inverse probability weighting

Weighting fixes selection without modelling $Y$. Let
$\pi(x) = P(R = 1 \mid X = x)$ be the response propensity. Under MAR given
$X$ and $\pi > 0$,

$$\mathbb{E}\Big[\frac{R\, Y}{\pi(X)}\Big] = \mathbb{E}\Big[\frac{Y\, \mathbb{E}[R \mid X, Y]}{\pi(X)}\Big] = \mathbb{E}[Y]$$

so $\hat\mu = n^{-1} \sum_i R_i Y_i / \hat\pi(X_i)$ is consistent when
$\hat\pi$ is. This is the Horvitz-Thompson estimator of
[survey sampling](/book/16a-survey-sampling), with
response playing the role of selection, and the propensity-score weighting of
[Causal questions](/book/26-causal-questions), with response playing the role
of treatment. Normalising by $\sum_i R_i/\hat\pi(X_i)$ gives the more stable
Hájek form. Augmented IPW adds an outcome regression and stays consistent if
either model is right (Robins, Rotnitzky, and Zhao, 1994).

## Sensitivity analysis when data are missing not at random

Under MNAR, the observed data do not identify $\theta$ without untestable
assumptions. Two factorisations organise those assumptions. A **selection
model** writes $f(y \mid x)\, P(R \mid y, x)$; Heckman's model identifies the
selection only through normality. A **pattern-mixture model** writes
$f(y \mid x, R)\, P(R \mid x)$, and makes the unidentified part explicit:
for example $\mathbb{E}[Y \mid x, R = 0] = \mathbb{E}[Y \mid x, R = 1] + \delta$.
MAR is $\delta = 0$. Report the estimate across a range of $\delta$, and find
the **tipping point** at which the conclusion changes; a domain expert then
judges whether a shift that large is plausible.

## Where the conditions bite

**MAR cannot be tested.** For every MNAR model, there is an MAR model with the
same fit to the observed data (Molenberghs and colleagues, 2008). Tests
comparing respondents and non-respondents on $X$ can reject MCAR, never
confirm MAR.

**Ascent is not convergence to the MLE.** Wu (1983) shows that limit points
of EM are stationary points under continuity conditions, which includes saddle
points and local maxima. A normal mixture with unequal variances has an
unbounded likelihood: set $\mu_1 = x_1$ and let $\sigma_1 \to 0$. Run EM from
several starts, and bound the variances away from zero.

**A rate near one is a warning.** When the fraction of missing information
approaches one, EM crawls, and the parameter is close to unidentified. Fast
convergence of $\ell$ can hide slow convergence of $\theta$.

**Weights explode.** IPW variance grows like $\mathbb{E}[1/\pi(X)]$, so a few
units with small $\hat\pi$ dominate the estimate. Positivity failing in part of
the covariate space makes the mean there unidentified, not merely noisy.

## Stepping up

This chapter has no research tier, and the open problems are active. EM's
lower bound is the evidence lower bound of
[variational inference](/book/17a-monte-carlo-and-mcmc): replacing
the exact conditional $k_\theta$ with a parametric $q$ gives variational EM,
and amortising $q$ with a neural network gives the variational autoencoder
(Kingma and Welling, 2014). Balakrishnan, Wainwright, and Yu (2017) prove
finite-sample guarantees for EM from a good start, and when such starts can
be found is unsettled. Semiparametric theory asks which estimators reach the
efficiency bound under MAR, and sensitivity analysis for MNAR with
high-dimensional covariates has no agreed method.
