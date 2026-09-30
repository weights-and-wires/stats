---
tier: undergrad
minutes: 24
sources:
  - title: "Germán Rodríguez, Lecture notes on generalized linear models, chapter 3: Logit models for binary data"
    url: "https://grodri.github.io/glms/notes/c3.pdf"
  - title: "Germán Rodríguez, Lecture notes on generalized linear models, chapter 4: Poisson models for count data"
    url: "https://grodri.github.io/glms/notes/c4.pdf"
  - title: "Germán Rodríguez, Appendix B: Generalized linear model theory"
    url: "https://grodri.github.io/glms/notes/a2.pdf"
  - title: "Penn State STAT 504, Analysis of discrete data"
    url: "https://online.stat.psu.edu/stat504/"
  - title: "MIT OCW 18.650, Statistics for applications (Fall 2016), lectures on generalized linear models"
    url: "https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/"
  - title: "Nelder and Wedderburn (1972), Generalized linear models, JRSS A 135(3)"
    url: "https://doi.org/10.2307/2344614"
---

The core tier assembled the model from three pieces, derived the logistic score,
and ran one step of iteratively reweighted least squares. This page fills the
gaps it left. It gives three independent reasons the logit is the natural link,
derives the reweighted least squares step for any link rather than asserting
it, proves that the logistic slope survives a sampling design that wrecks most
other estimators, works a Poisson regression with an offset from raw data to a
test, and shows what happens when the core tier's worked example is run to the
end.

## Three routes to the logit

The logit link can look like a convenient choice. Three separate arguments
arrive at it, and each tells you something different about when to trust it.

**Route 1: the exponential family.** Rewrite the Bernoulli mass function as an
exponential:

$$p^y(1-p)^{1-y} = \exp\left\{y\ln\frac{p}{1-p} + \ln(1-p)\right\}$$

The coefficient multiplying $y$ is the natural parameter, and it is the
log-odds. The same rewriting of the Poisson mass function,
$e^{-\mu}\mu^y/y! = \exp\{y\ln\mu - \mu - \ln y!\}$, has natural parameter
$\ln\mu$. Setting the linear predictor equal to the natural parameter gives the
logit link for yes-or-no data and the log link for counts. This is the canonical
link from the core tier, and it is the reason the score came out as
$X^\top(\mathbf{y}-\boldsymbol\mu)$ in both cases.

**Route 2: a hidden threshold.** Suppose each person has an unobserved
propensity $Y^\star = \mathbf{x}^\top\boldsymbol\beta + \varepsilon$, and you
observe $Y = 1$ exactly when $Y^\star > 0$. If $\varepsilon$ has a distribution
function $F$ symmetric about zero, then

$$P(Y = 1) = P(\varepsilon > -\eta) = F(\eta), \qquad \eta = \mathbf{x}^\top\boldsymbol\beta$$

A logistic distribution for $\varepsilon$, with $F(t) = 1/(1+e^{-t})$, gives
logistic regression. A standard normal $\varepsilon$ gives $P(Y=1) = \Phi(\eta)$,
the **probit** model. Only the sign of $Y^\star$ is observed, so multiplying
$Y^\star$ by any positive constant changes nothing you can see, and the scale of
$\varepsilon$ has to be fixed by convention. The logistic distribution has
standard deviation $\pi/\sqrt3 \approx 1.81$ and density $0.25$ at zero, while
the standard normal has density $\phi(0) \approx 0.399$ there. Matching the
slopes of the two curves at the centre, logit coefficients come out about
$0.399/0.25 \approx 1.6$ times the probit coefficients on the same data. The
two models almost always give nearly the same fitted probabilities. They differ
in the far tails, where the logistic curve approaches 0 and 1 more slowly.

**Route 3: two normal classes.** Suppose instead that $x$ is the random part:
$X \mid Y = 1 \sim N(\mu_1, \sigma^2)$, $X \mid Y = 0 \sim N(\mu_0, \sigma^2)$, and
$P(Y = 1) = \pi$. Bayes' rule from
[conditioning and Bayes](/book/06-conditioning-and-bayes) gives the log
posterior odds

$$\ln\frac{P(Y=1\mid x)}{P(Y=0\mid x)} = \ln\frac{\pi}{1-\pi} + \frac{(x-\mu_0)^2 - (x-\mu_1)^2}{2\sigma^2} = \underbrace{\ln\frac{\pi}{1-\pi} - \frac{\mu_1^2-\mu_0^2}{2\sigma^2}}_{\beta_0} + \underbrace{\frac{\mu_1-\mu_0}{\sigma^2}}_{\beta_1}x$$

The $x^2$ terms cancel because the two variances are equal, so the log-odds is
exactly linear in $x$. With unequal variances the $x^2$ terms survive, and the
correct logistic model needs $x^2$ as a second predictor. This route tells you
when a straight line on the log-odds scale is wrong: when the two groups differ
in spread as well as in centre.

## Newton's method for any link, written out

The core tier stated the reweighted least squares update. Here is where it comes
from, for any link $g$ and any response whose log-likelihood satisfies
$\partial\ell_i/\partial\mu_i = (y_i - \mu_i)/\operatorname{Var}(Y_i)$. That
identity holds for every family in this chapter. For the Bernoulli,
$\partial\ell_i/\partial p_i = y_i/p_i - (1-y_i)/(1-p_i) = (y_i - p_i)/(p_i(1-p_i))$.
For the Poisson, $\partial\ell_i/\partial\mu_i = y_i/\mu_i - 1 = (y_i-\mu_i)/\mu_i$.

**The score.** Write $d_i = d\mu_i/d\eta_i$, the slope of the inverse link. The
chain rule through $\mu_i$ and $\eta_i = \mathbf{x}_i^\top\boldsymbol\beta$ gives

$$U(\boldsymbol\beta) = \sum_{i=1}^n \frac{y_i - \mu_i}{\operatorname{Var}(Y_i)}\,d_i\,\mathbf{x}_i$$

For a canonical link $d_i = V(\mu_i)$, the variance function, which equals
$\operatorname{Var}(Y_i)$ for the Bernoulli and the Poisson. The two cancel, and the
core tier's $X^\top(\mathbf{y}-\boldsymbol\mu)$ drops out. For the probit link,
$d_i = \phi(\eta_i)$ and $\operatorname{Var}(Y_i) = \Phi(\eta_i)(1-\Phi(\eta_i))$,
which do not cancel.

**The information.** Differentiate the score once more. One term carries a
factor $(y_i - \mu_i)$, whose expectation is zero. The other survives, so the
expected information is

$$I(\boldsymbol\beta) = \sum_{i=1}^n \frac{d_i^2}{\operatorname{Var}(Y_i)}\,\mathbf{x}_i\mathbf{x}_i^\top = X^\top W X, \qquad w_i = \frac{d_i^2}{\operatorname{Var}(Y_i)}$$

**The step.** Newton's method with the expected information in place of the
observed second derivative, a variant called Fisher scoring, updates
$\boldsymbol\beta^{(t+1)} = \boldsymbol\beta + (X^\top WX)^{-1}U(\boldsymbol\beta)$.
Multiply through by $X^\top WX$, and write the score as
$U = X^\top W \mathbf{r}$ with $r_i = (y_i-\mu_i)/d_i$:

$$X^\top WX\,\boldsymbol\beta^{(t+1)} = X^\top W\left(X\boldsymbol\beta + \mathbf{r}\right) = X^\top W\mathbf{z}, \qquad z_i = \eta_i + \frac{y_i - \mu_i}{d_i}$$

That is the weighted least squares normal equation with the core tier's
working response. For the canonical links of this chapter, observed and
expected information coincide, so this is Newton's method exactly. The
postgraduate tier proves that.

**A check against the linear model.** For a normal response with the identity
link, $d_i = 1$, $w_i = 1/\sigma^2$, and $z_i = y_i$. The update is
$(X^\top X)^{-1}X^\top \mathbf{y}$ from any starting point, and it converges in
one step. Least squares from [the linear model](/book/22-the-linear-model) is
the special case in which the reweighting never changes anything.

The following function implements the update for any link, given the inverse
link, its derivative, and the variance function:

```python
import numpy as np
from scipy import stats

def irls(X, y, mean, dmean, var, offset=0.0, steps=25):
    beta = np.zeros(X.shape[1])
    for _ in range(steps):
        eta = X @ beta + offset
        mu, d = mean(eta), dmean(eta)
        w = d**2 / var(mu)                   # working weights
        z = eta - offset + (y - mu) / d      # working response
        beta = np.linalg.solve(X.T @ (w[:, None] * X), X.T @ (w * z))
    return beta, np.sqrt(np.diag(np.linalg.inv(X.T @ (w[:, None] * X))))

x = np.array([1, 2, 3, 4, 5, 6, 7, 8.])
y = np.array([0, 0, 1, 0, 1, 0, 1, 1.])
X = np.column_stack([np.ones_like(x), x])
logit = irls(X, y, lambda e: 1 / (1 + np.exp(-e)),
             lambda e: np.exp(-e) / (1 + np.exp(-e))**2, lambda m: m * (1 - m))
probit = irls(X, y, stats.norm.cdf, stats.norm.pdf, lambda m: m * (1 - m))
```

On these eight points the logit fit is $\hat\beta = (-2.673, 0.594)$ with a
slope standard error of 0.432, and the probit fit is $(-1.682, 0.374)$. The
ratio of the two slopes is $0.594/0.374 \approx 1.59$, the factor Route 2
predicts.

## Case-control sampling leaves the slope alone

Rare outcomes are expensive to study by following people forward. A study of a
disease that strikes 1 person in 1,000 would need to follow tens of thousands of
people to see a few dozen cases. A **case-control study** instead samples a
fixed number of people who have the disease and a fixed number who do not, then
records their exposures. The sampling depends on the outcome, and that breaks
most estimators. It does not break the logistic slope.

Let $S = 1$ mean a person is in the sample. Cases are sampled with probability
$\pi_1$ and controls with probability $\pi_0$, whatever their $x$. By Bayes' rule,

$$P(Y=1\mid x, S=1) = \frac{\pi_1 P(Y=1\mid x)}{\pi_1 P(Y=1\mid x) + \pi_0 P(Y=0\mid x)}$$

Divide by the matching expression for $Y = 0$ and take logarithms:

$$\operatorname{logit}P(Y=1\mid x, S=1) = \operatorname{logit}P(Y=1\mid x) + \ln\frac{\pi_1}{\pi_0} = \left(\beta_0 + \ln\frac{\pi_1}{\pi_0}\right) + \mathbf{x}^\top\boldsymbol\beta_{-0}$$

The sampled data follow a logistic model with the same slopes and a shifted
intercept. This calculation shows the slopes are the right target. That the
ordinary logistic fit, with its usual standard errors, is also valid under
outcome-dependent sampling is a theorem of Prentice and Pyke (1979): treating
case-control data as if they had been collected forward in time gives
consistent estimates of every odds ratio and correct asymptotic standard
errors. What the fit cannot estimate is the absolute risk, because the
intercept absorbs the unknown ratio $\pi_1/\pi_0$. The calculation works
because the logit turns the sampling ratio into an additive constant. Repeat
it with a probit or identity link and the sampling ratio tangles with the
slopes instead of separating from them. That is why case-control studies
report odds ratios rather than risk ratios, and why the odds ratio is the
standard currency of epidemiology.

## An extended example: accidents at road junctions

A city records injury accidents over three years at ten junctions, five with
traffic signals and five without, along with the traffic volume through each
junction in millions of vehicles. The following table shows the data and, in
the last column, the fitted means from the model fitted in this section:

| Junction | Volume $t_i$ | Signal $x_i$ | Accidents $y_i$ | Fitted $\hat\mu_i$ |
|---|---|---|---|---|
| 1 | 2.1 | 0 | 7 | 8.70 |
| 2 | 3.4 | 0 | 18 | 14.09 |
| 3 | 1.8 | 0 | 4 | 7.46 |
| 4 | 4.0 | 0 | 22 | 16.57 |
| 5 | 2.7 | 0 | 7 | 11.19 |
| 6 | 3.0 | 1 | 9 | 5.35 |
| 7 | 4.4 | 1 | 5 | 7.85 |
| 8 | 2.2 | 1 | 2 | 3.92 |
| 9 | 3.8 | 1 | 11 | 6.78 |
| 10 | 5.1 | 1 | 6 | 9.10 |

The model is $Y_i \sim \text{Poisson}(\mu_i)$ with
$\ln\mu_i = \ln t_i + \beta_0 + \beta_1 x_i$. The offset turns it into a model
for the accident rate per million vehicles.

**Step 1: solve the score equations by hand.** With an intercept and one
indicator, the canonical-link score $X^\top(\mathbf{y}-\boldsymbol\mu) = \mathbf{0}$
says the fitted counts must match the observed counts in total and within the
signalled group, so they match within each group. For unsignalled junctions,
$58 = 14.0\,e^{\beta_0}$, so the rate is $e^{\hat\beta_0} = 58/14.0 \approx 4.14$
accidents per million vehicles. For signalled junctions, $33 = 18.5\,e^{\beta_0+\beta_1}$,
a rate of $1.78$. The rate ratio is $e^{\hat\beta_1} = 1.784/4.143 \approx 0.431$,
so $\hat\beta_1 \approx -0.843$. Signals go with 57% fewer accidents per vehicle.

**Step 2: standard error and Wald test.** The inverse of $X^\top WX$ at the
fit, with $w_i = \hat\mu_i$, gives
$\operatorname{se}(\hat\beta_1) = \sqrt{1/58 + 1/33} \approx 0.218$. The Wald
statistic is $-0.843/0.218 \approx -3.86$, and a 95% interval for the rate
ratio is $\exp(-0.843 \pm 1.96 \times 0.218) = (0.28, 0.66)$.

**Step 3: deviance and the likelihood ratio test.** The Poisson deviance is
$D = 2\sum_i[y_i\ln(y_i/\hat\mu_i) - (y_i - \hat\mu_i)]$. The model with
signals has $D = 14.52$ on $10 - 2 = 8$ degrees of freedom. The model with only
an intercept and the offset has $D_0 = 30.20$ on 9. The difference, $15.69$ on 1
degree of freedom, is the likelihood ratio statistic, with p-value about
$7 \times 10^{-5}$.

**Step 4: check the dispersion.** A Poisson model predicts a residual deviance
near its degrees of freedom. Here the Pearson statistic
$X^2 = \sum(y_i-\hat\mu_i)^2/\hat\mu_i = 14.52$ gives
$\hat\phi = X^2/8 \approx 1.81$. Junctions differ in ways that volume and
signals do not capture, so the counts vary more than a Poisson allows.
Quasi-likelihood keeps $\hat\beta_1$ and multiplies the standard error by
$\sqrt{1.81} \approx 1.35$, to $0.294$. The Wald statistic drops to $-2.87$,
the 95% interval for the rate ratio widens to $(0.24, 0.77)$, and the
likelihood ratio test becomes an $F$ test, $15.69/1.81 \approx 8.64$ on 1 and 8
degrees of freedom, with p-value about $0.019$.

**What it means.** The evidence that signals go with fewer accidents survives
the correction, but it is much weaker than the uncorrected Poisson analysis
claimed. A p-value of $7 \times 10^{-5}$ became $0.019$. Always compare the
residual deviance or Pearson statistic with its degrees of freedom before you
quote a Poisson p-value. And because the junctions were not randomly assigned
signals, the rate ratio is an association. Signals tend to go where planners
expected danger, which the questions of
[causal inference](/book/26-causal-questions) take up.

## When the iteration never settles

Change two labels of the core tier's worked example, to $y = (0, 0, 1, 1)$
with the same $x = (-1, 0, 1, 2)$, and run the same algorithm from
$\boldsymbol\beta^{(0)} = (0, 0)$. The first step gives
$\boldsymbol\beta^{(1)} = (-0.8, 1.6)$. The following table shows the
iterates and the log-likelihood:

| Step $t$ | $\beta_0^{(t)}$ | $\beta_1^{(t)}$ | $\ell(\boldsymbol\beta^{(t)})$ |
|---|---|---|---|
| 1 | $-0.80$ | $1.60$ | $-0.916$ |
| 2 | $-1.42$ | $2.84$ | $-0.460$ |
| 3 | $-2.27$ | $4.53$ | $-0.200$ |
| 5 | $-4.32$ | $8.63$ | $-0.027$ |
| 10 | $-9.34$ | $18.67$ | $-0.000176$ |

After the first few steps the coefficients grow by roughly one unit of
intercept and two units of slope per step, and they never stop. Within about
fifteen steps the fitted probabilities round to exactly 0 or 1 in double
precision, the weights $p_i(1-p_i)$ become zero, and a naive implementation
divides by zero.

The reason is visible in the data. Every $y_i = 0$ has $x_i \le 0$ and every
$y_i = 1$ has $x_i \ge 1$, so the line $x = 0.5$ separates the two outcomes
perfectly. Along the direction $\boldsymbol\beta = c(-1, 2)$, whose boundary
$\beta_0 + \beta_1 x = 0$ is exactly $x = 0.5$, every fitted probability moves
towards its observed $y_i$ as $c$ grows. The log-likelihood climbs towards its
ceiling of zero and never reaches it. No finite maximum likelihood estimate
exists. The core tier's labels, $y = (0, 1, 0, 1)$, overlap, and there the
same algorithm converges in a handful of steps to $\hat{\boldsymbol\beta} =
(-0.454, 0.908)$.

Separation is a property of the data, not a bug in the software. It is common
when a predictor is a strong yes-or-no indicator or when the number of
predictors is large relative to the sample. Three repairs exist: collect data
in the region the separation leaves empty, penalise the likelihood (Firth's
correction at the postgraduate tier, or the ridge penalty of
[model selection and regularisation](/book/25-model-selection-and-regularisation)),
or report the result as "the effect is at least this large" by an exact
conditional method. A reported slope of 18.7 with a standard error of about
150, which is what the tenth step here gives, is the symptom to watch for.

## What the deviance can and cannot check

The deviance compares the fitted log-likelihood with the saturated one. For the
two families in this chapter it has explicit forms. For Poisson counts,

$$D = 2\sum_{i=1}^n\left[y_i\ln\frac{y_i}{\hat\mu_i} - (y_i - \hat\mu_i)\right]$$

with $0\ln 0 = 0$. For a binomial count of $y_i$ successes out of $m_i$ trials,

$$D = 2\sum_{i=1}^n\left[y_i\ln\frac{y_i}{m_i\hat p_i} + (m_i - y_i)\ln\frac{m_i - y_i}{m_i(1-\hat p_i)}\right]$$

When every $m_i$ is reasonably large, $D$ is approximately $\chi^2_{n-p}$ under
a correct model, and it works as a goodness-of-fit test. The Pearson statistic
$\sum(y_i - \hat\mu_i)^2/V(\hat\mu_i)$, the generalised-linear-model version of
the chi-square statistic from [counts and categories](/book/20-counts-and-categories),
is its close companion.

For ungrouped yes-or-no data, with every $m_i = 1$, the deviance fails as a fit
check, and the reason is a short calculation. The saturated log-likelihood is
zero, so $D = -2\sum[y_i\ln\hat p_i + (1-y_i)\ln(1-\hat p_i)]$. Rewrite this as
$D = -2\sum[y_i\hat\eta_i + \ln(1-\hat p_i)]$. The canonical-link score
equation says $\sum y_i\mathbf{x}_i = \sum\hat p_i\mathbf{x}_i$, so
$\sum y_i\hat\eta_i = \hat{\boldsymbol\beta}^\top\sum y_i\mathbf{x}_i = \sum \hat p_i\hat\eta_i$.
Therefore

$$D = -2\sum_{i=1}^n\left[\hat p_i\ln\frac{\hat p_i}{1-\hat p_i} + \ln(1-\hat p_i)\right]$$

which depends on the data only through the fitted probabilities. Two datasets
with the same fitted values have the same deviance however badly the model fits
either one, so the number carries no information about fit. It still works for
comparing nested models, where differences of deviance are likelihood ratio
statistics. To check the fit of an ungrouped logistic model, group observations
by fitted probability and compare observed and predicted proportions within
each group. That comparison is a calibration check, and the research tier
follows it into machine learning.

## Further reading

- [Germán Rodríguez, Logit models for binary data](https://grodri.github.io/glms/notes/c3.pdf).
  Clear lecture notes covering grouped and ungrouped binary data, the latent
  variable interpretation, and probit and complementary log-log links, with
  worked datasets.
- [Germán Rodríguez, Poisson models for count data](https://grodri.github.io/glms/notes/c4.pdf).
  Offsets, deviance, and overdispersion, each with a worked dataset analysed
  in the same order as the junction example.
- [Germán Rodríguez, Generalized linear model theory](https://grodri.github.io/glms/notes/a2.pdf).
  The general derivation of the score, information, and reweighted least
  squares for any exponential family and link, in about ten pages.
- [Penn State STAT 504, Analysis of discrete data](https://online.stat.psu.edu/stat504/).
  An open course whose lessons on logistic and Poisson regression give many more
  worked examples, including goodness-of-fit tests for grouped data.
- [Nelder and Wedderburn (1972), Generalized linear models](https://doi.org/10.2307/2344614).
  The paper that unified the linear, logistic, and Poisson models under one
  fitting algorithm. Readable with the derivation on this page in hand.
