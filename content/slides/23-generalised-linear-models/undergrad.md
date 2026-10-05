---
title: Generalised linear models, derived
subtitle: What do you do when the response is a count, or a yes or no?
notes: |
  The school session fitted a line to the log-odds and asked you to trust it. Today we derive that line from two modelling choices, fit it by maximum likelihood, and find where it breaks.
---

# Introduction

Keep the linear predictor; change what it predicts.

Note:
We open with the two failures of the linear model on counts and yes-or-no answers, recall what the audience already has, and lay out the route.

### Two responses the linear model mishandles {#two-failures}

- **Readmitted within 30 days?** A yes or no, so the mean is a probability in $(0, 1)$
- **Complaints per hour?** A count, never negative, more spread on busy days
- The linear model assumes any real value is possible
- It also assumes the same variance for every observation

> [!KEY]
> A generalised linear model keeps $\eta = \mathbf{x}^\top\boldsymbol\beta$ and changes how $\eta$ connects to the mean.

Note:
Both responses break two assumptions at once. The mean has a restricted range, and the variance depends on the mean: a Bernoulli has variance p times 1 minus p, a Poisson has variance equal to its mean. Force a line through them and you get probabilities of 1.4 and negative counts. The fix keeps almost everything about the linear model and changes one connection.

### What the school session left open {#left-open book=s-what-you-already-know}

The school session gave you two rules without reasons:

- The S-shaped logistic curve
- The slope read as an odds multiplier, $e^{b_1}$

Today's questions:

- **Why** the log-odds, and not some other scale?
- **Where** do the coefficients come from?

Note:
Be candid with this audience. The school session asserted the curve and the reading of the slope. Professionals want to know why those are right and how the numbers are produced, because that is what lets them judge a model someone hands them. Both answers drop out of naming the model's structure precisely.

### What you already know {#already-know book=s-what-you-already-know}

- Least squares: $\hat{\boldsymbol\beta} = (X^\top X)^{-1}X^\top \mathbf{y}$
- Maximum likelihood: maximise $\ell(\theta \mid x)$; Newton's method finds the peak
- Bernoulli($p$): mean $p$, variance $p(1-p)$; Poisson($\mu$): mean and variance $\mu$
- Fisher information $I(\theta)$: negative expected second derivative of $\ell$
- Independent observations: log-likelihoods add

Note:
These five facts carry the whole talk. Least squares is the special case we will recover at the end of the fitting section. Newton's method is the engine of the fitting algorithm. The Bernoulli and Poisson moments explain why constant variance fails. And additivity of log-likelihoods lets us write the score as a sum over observations.

### The road ahead {#roadmap}

The talk moves from structure to fitting to failure.

```mermaid
flowchart LR
  A["Three pieces"] --> B["Likelihood and score"]
  B --> C["IRLS fitting"]
  C --> D["Worked example"]
  D --> E["Deviance and assumptions"]
  E --> F["Summary"]
```

Note:
First the three pieces that define any generalised linear model. Then the likelihood and score for logistic and Poisson regression, and the canonical link that makes them match. Then the fitting algorithm, iteratively reweighted least squares, run by hand on four points. We finish with deviance, overdispersion, and the assumptions that break in practice.

# The model's structure

Note:
This section names the three choices that make up a generalised linear model and shows how the link function produces the logistic curve the school session asserted.

### Three choices {#three-pieces video=three-pieces book=s-the-three-pieces-of-a-generalised-linear-model}

Every generalised linear model is three choices, made once for all $i$.

```mermaid
flowchart LR
  R["Random component: Yᵢ ~ Bernoulli or Poisson"] --> M["Mean μᵢ = E[Yᵢ]"]
  L["Linear predictor: ηᵢ = xᵢᵀβ"] --> G["Link: g(μᵢ) = ηᵢ"]
  M --> G
```

Note:
The random component is the distribution of each response: Bernoulli for a yes or no, Poisson for a count. The linear predictor is exactly the linear combination from the previous chapter. The link function g connects the two by setting g of the mean equal to the linear predictor. Change any one choice and you get a different model, but the fitting machinery stays the same.

### The logit link gives the logistic curve {#logit-link video=links book=s-the-three-pieces-of-a-generalised-linear-model}

A Bernoulli mean lives in $(0, 1)$; the logit maps it onto the whole real line:

$$g(\mu) = \ln\frac{\mu}{1-\mu}$$

Solve $g(\mu_i) = \eta_i$ for $\mu_i$:

$$\mu_i = \frac{1}{1 + e^{-\eta_i}}$$

That is the school session's S-curve, derived.

Note:
The link does the work the school session could only assert. The linear predictor can be any real number. The logit takes the interval from 0 to 1 and stretches it onto the whole line, so the two can be set equal without contradiction. Invert the link and the logistic curve appears. Nothing was assumed about S-shapes; it followed from the choice of link.

### The log link for counts {#log-link video=links book=s-the-three-pieces-of-a-generalised-linear-model}

A Poisson mean must stay positive. The log link does the same job:

$$g(\mu) = \ln \mu, \qquad \mu_i = e^{\eta_i}$$

| Response | Distribution | Mean's range | Link |
|---|---|---|---|
| Yes or no | Bernoulli | $(0, 1)$ | logit |
| Count | Poisson | $(0, \infty)$ | log |
| Measurement | Normal | $\mathbb{R}$ | identity |

> [!QUESTION] Why not the identity link with constraints?
> Nothing stops $\mathbf{x}^\top\boldsymbol\beta$ leaving the allowed range at a new $\mathbf{x}$. The link keeps every prediction legal.

Note:
For counts the problem is a floor at zero. The log link maps the positive half-line onto the real line, so the mean is e to the linear predictor and can never go negative. The table puts the three cases side by side. The ordinary linear model is the bottom row: a normal response with the identity link.

### Logit or probit? {#logit-or-probit book=d-three-routes-to-the-logit}

- A hidden propensity $Y^\star = \eta + \varepsilon$, with $Y = 1$ when $Y^\star > 0$
- Logistic $\varepsilon$ gives logistic regression; standard normal $\varepsilon$ gives **probit**, $P(Y = 1) = \Phi(\eta)$
- Logit slopes come out about $0.399/0.25 \approx 1.6$ times probit slopes
- Fitted probabilities almost always agree; the tails differ

> [!QUESTION] Which should I use?
> They rarely disagree in the middle. The logit's odds-ratio reading is why it is the default.

Note:
Someone always asks about probit. One route to the logit imagines a hidden propensity that crosses zero. A logistic error gives the logit and a normal error gives the probit. Because the scale of the hidden variable is arbitrary, the two sets of coefficients differ by a factor of about 1.6, the ratio of the two densities at zero. In practice their fitted probabilities are nearly the same.

# Fitting by maximum likelihood

Note:
This section writes the likelihood for logistic and Poisson regression, derives their scores, introduces the offset, and explains why the two scores look identical.

## Logistic regression

### The log-likelihood {#logistic-loglik video=logistic-score book=s-logistic-regression-the-likelihood-and-its-score}

For $n$ independent Bernoulli responses with $p_i = 1/(1 + e^{-\eta_i})$:

$$L(\boldsymbol\beta) = \prod_{i=1}^{n} p_i^{y_i}(1-p_i)^{1-y_i}$$

Take logs and use $\ln(1-p_i) = -\ln(1+e^{\eta_i})$:

$$\ell(\boldsymbol\beta) = \sum_{i=1}^{n} \left[y_i\eta_i - \ln(1+e^{\eta_i})\right]$$

Note:
Write the likelihood the way you did in the likelihood chapter: one Bernoulli factor per observation. Taking logs turns the product into a sum. The simplification of log of 1 minus p is worth doing on the board; it leaves a log-likelihood that depends on beta only through the linear predictors. Next we differentiate it.

### The score {#logistic-score video=logistic-score book=s-logistic-regression-the-likelihood-and-its-score}

Differentiate, using $\partial\eta_i/\partial\boldsymbol\beta = \mathbf{x}_i$:

$$U(\boldsymbol\beta) = \sum_{i=1}^{n}(y_i - p_i)\mathbf{x}_i = X^\top(\mathbf{y} - \mathbf{p})$$

- Observed minus fitted, weighted by the predictors
- $U(\boldsymbol\beta) = \mathbf{0}$ has **no closed form**

> [!QUESTION] Why no closed form, when least squares has one?
> $\mathbf{p}$ depends on $\boldsymbol\beta$ through the logistic curve, so the equation is nonlinear in $\boldsymbol\beta$.

Note:
The derivative of y times eta is y times x. The derivative of log of 1 plus e to the eta is p times x. So the score is the sum of observed minus fitted, times the predictors. In the linear model the fitted values are X beta, so the normal equations are linear and you can invert a matrix. Here the fitted values pass through the logistic curve, and we need an iterative method.

### Reading a coefficient {#odds-ratio video=odds-ratio book=s-logistic-regression-the-likelihood-and-its-score}

Raise $x_j$ by one, holding everything else fixed:

- $\eta$ rises by exactly $\beta_j$, so the log-odds rises by $\beta_j$
- The odds are multiplied by $e^{\beta_j}$, the **odds ratio**
- A treatment coefficient of 0.7 gives $e^{0.7} \approx 2.01$: roughly double the odds

> [!WARNING]
> The odds ratio says nothing directly about percentage points; those depend on where you sit on the curve.

Note:
The school session's odds multiplier follows in one line. Because the log-odds is linear in the predictors, a one-unit change in one predictor adds its coefficient to the log-odds, whatever the other predictors are. Exponentiating gives a constant odds ratio. Warn the audience that a doubled odds is not a doubled probability.

## Poisson regression

### The Poisson score {#poisson-score video=poisson book=s-poisson-regression-and-the-offset-for-exposure}

With the log link, $\mu_i = e^{\eta_i}$ and

$$\ell(\boldsymbol\beta) = \sum_{i=1}^{n}\left[y_i\eta_i - e^{\eta_i} - \ln(y_i!)\right]$$

The same differentiation gives

$$U(\boldsymbol\beta) = X^\top(\mathbf{y} - \boldsymbol\mu)$$

Identical in form to the logistic score, with $\boldsymbol\mu$ in place of $\mathbf{p}$.

Note:
Repeat the steps for a count. The log-likelihood again has a y times eta term, minus a function of eta, plus a term free of beta. Differentiate and the score is observed minus fitted, times the predictors, exactly as before. That coincidence is not luck, and two slides later we name the reason.

### Exposure and the offset {#offset video=offset book=s-poisson-regression-and-the-offset-for-exposure}

One store is open 8 hours, another 12. At 3 complaints an hour, expect 24 and 36.

Model the **rate**: $\mu_i / t_i = e^{\eta_i}$, so

$$\ln \mu_i = \ln t_i + \eta_i$$

- $\ln t_i$ is an **offset**: its coefficient is fixed at 1
- Exposure is known, not estimated

> [!QUESTION] Why not add $\ln t_i$ as an ordinary predictor?
> You would estimate a coefficient for a quantity whose effect you already know is proportional.

Note:
Counts pile up over different exposures: hours open, traffic volume, patient-years. Comparing raw totals mixes the rate with the exposure. Modelling the rate per unit of exposure and taking logs puts log exposure into the linear predictor with a coefficient of exactly one. That term is the offset. It converts a model for counts into a model for rates.

### The canonical link {#canonical-link video=canonical-link book=s-the-canonical-link}

The logit for Bernoulli and the log for Poisson each set $\eta$ equal to the **natural parameter** $\theta$ of the response's exponential family.

```mermaid
flowchart LR
  A["∂ℓᵢ/∂θᵢ = yᵢ − μᵢ"] --> B["∂θᵢ/∂ηᵢ = 1 if canonical"]
  B --> C["∂ηᵢ/∂β = xᵢ"]
  C --> D["Score = Xᵀ(y − μ)"]
```

A non-canonical link, such as the probit, keeps an extra derivative in the middle.

Note:
Here is the reason the two scores match. By the chain rule, the derivative of one observation's log-likelihood passes through the natural parameter and then the linear predictor. The first factor is y minus mu, and the last is x. Under the canonical link the natural parameter equals the linear predictor, so the middle factor is one and drops out. The postgraduate session gives the general reason this tidiness matters.

## Iteratively reweighted least squares

### Newton's method on the score {#newton video=irls book=s-fitting-by-iteratively-reweighted-least-squares}

No closed form, so iterate from a guess $\boldsymbol\beta^{(0)}$:

$$\boldsymbol\beta^{(t+1)} = \boldsymbol\beta^{(t)} + I(\boldsymbol\beta^{(t)})^{-1}U(\boldsymbol\beta^{(t)})$$

Repeat until the updates stop moving.

> [!TIP]
> Each step is a Newton step: the score says which way is uphill, the information says how far.

Note:
This is Newton's method from the likelihood chapter, written for a vector. The score points uphill on the log-likelihood. The inverse information scales the step by the curvature: a sharply curved surface means small steps. For the canonical links of this chapter, observed and expected information coincide, so this is Newton's method exactly. Next, the same step rewritten in a form every statistician recognises.

### The step is weighted least squares {#wls-step video=irls book=s-fitting-by-iteratively-reweighted-least-squares}

$$\boldsymbol\beta^{(t+1)} = (X^\top W X)^{-1}X^\top W \mathbf{z}$$

Both recomputed from $\boldsymbol\beta^{(t)}$ at every step:

- Weights: $w_i = \operatorname{Var}(Y_i)^{-1}(\partial\mu_i/\partial\eta_i)^2$
- Working response: $z_i = \eta_i + (y_i - \mu_i)/(\partial\mu_i/\partial\eta_i)$
- For logistic regression, $w_i = p_i(1-p_i)$

Note:
Rearranging the Newton step gives the normal equations of a weighted least squares fit. The response is not y but a working response z: the current linear predictor plus a correction for the gap between observed and fitted. The weights are larger where the variance is small. For the logit link the weight is p times 1 minus p, which we use in the worked example.

### The loop {#irls-loop video=irls book=d-newton-s-method-for-any-link-written-out}

Each pass linearises the mean around the current fit, then reweights.

```mermaid
flowchart LR
  A["Current β"] --> B["Compute η, μ"]
  B --> C["Compute weights w and working response z"]
  C --> D["Solve weighted least squares"]
  D --> E{"β stopped moving?"}
  E -->|"no"| A
  E -->|"yes"| F["Report β̂"]
```

> [!QUESTION] Why not compute the weights once?
> They depend on the fit. One solve moves $\boldsymbol\beta$ and makes them stale.

Note:
This is why the method is called iteratively reweighted least squares. Solve one weighted least squares problem and beta moves, which makes the weights and working response stale. Recompute them and solve again. For a normal response with the identity link the weights never change, and the loop converges in one step to ordinary least squares.

# A worked example

Four points, by hand: $x = (-1, 0, 1, 2)$, $y = (0, 1, 0, 1)$.

Note:
This section runs the algorithm by hand on four observations, then changes two labels to show what separation does to it.

### Step 1 to 3: the first weights {#worked-first-step video=worked-first-step book=s-a-worked-example}

Start at $\boldsymbol\beta^{(0)} = (0, 0)$.

1. Every $\eta_i = 0$, so every $p_i = 1/(1 + e^0) = 0.5$
2. Every weight $w_i = p_i(1-p_i) = 0.25$
3. Working response $z_i = 0 + (y_i - 0.5)/0.25$, so $\mathbf{z} = (-2, 2, -2, 2)$

Note:
Starting at zero gives the flat line: every fitted probability is one half. The weights are all a quarter. The working response is minus 2 for every failure and plus 2 for every success. These numbers are easy enough to check in your head, which is why we start here.

### Step 4 and 5: the first update {#worked-update video=worked-iterations book=s-a-worked-example}

With $W = 0.25I$ and an intercept column:

$$X^\top W X = \begin{bmatrix}1 & 0.5 \\ 0.5 & 1.5\end{bmatrix}, \qquad X^\top W \mathbf{z} = \begin{bmatrix}0 \\ 1\end{bmatrix}$$

Solving gives $\beta_0^{(1)} = -0.4$ and $\beta_1^{(1)} = 0.8$.

- One step already tilts the curve the way the data lean
- Two more steps reach $\hat{\boldsymbol\beta} = (-0.454, 0.908)$

Note:
The design matrix has a column of ones and the x column, so X transpose X is 4, 2, 2, 6, and the weights scale it by a quarter. X transpose z is 0 and 4, also scaled by a quarter. Solving the two-by-two system gives a slope of 0.8. Recompute the weights from that fit and solve again; after three steps the estimates stop moving at three decimal places.

### When the iteration never settles {#separation video=separation book=d-when-the-iteration-never-settles}

Change the labels to $y = (0, 0, 1, 1)$. Then $x = 0.5$ separates them perfectly.

```mermaid
xychart-beta
  title "Slope iterates by step"
  x-axis "Step" [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
  y-axis "Slope β₁" 0 --> 20
  line [0.8, 0.904, 0.908, 0.908, 0.908, 0.908, 0.908, 0.908, 0.908, 0.908]
  line [1.6, 2.84, 4.53, 6.58, 8.63, 10.66, 12.67, 14.67, 16.67, 18.67]
```

> [!QUESTION] Is that a software bug?
> No. Separation is a property of the data.

Note:
The flat line is the original data: it settles at 0.908 within three steps. The rising line is the separated data. Every step makes the curve steeper, because a steeper curve always fits these points a little better, and the log-likelihood climbs towards zero without reaching it. No finite estimate exists. Software reports a warning or a slope with an enormous standard error.

# Checking the fit and what breaks

Note:
This section introduces the deviance, the overdispersion trap, and the five assumptions that carry a generalised linear model.

### Deviance {#deviance video=deviance book=s-deviance-overdispersion-and-quasi-likelihood}

The deviance generalises the residual sum of squares:

$$D = 2\left[\ell(\boldsymbol\beta_{\text{saturated}}) - \ell(\hat{\boldsymbol\beta})\right]$$

- The saturated model fits one parameter per observation: the ceiling
- Small $D$: the fit comes close to that ceiling
- Comparing $D$ for two nested models tests whether extra parameters earn their place

> [!WARNING]
> For ungrouped yes-or-no data, $D$ depends only on the fitted probabilities and can't check fit.

Note:
The deviance measures how far your fit falls below the best any model of this family could do on these data. Its main use is comparison: the drop in deviance from adding terms is a likelihood ratio statistic. Warn the audience about one trap: with one yes or no per row, the deviance carries no information about fit. Use it only to compare nested models there.

### Overdispersion and quasi-likelihood {#overdispersion video=deviance book=s-deviance-overdispersion-and-quasi-likelihood}

Poisson assumes $\operatorname{Var}(Y_i) = \mu_i$. Real counts often spread more.

- Left alone: standard errors too small, significance overstated
- **Quasi-likelihood:** $\operatorname{Var}(Y_i) = \phi\mu_i$, with $\phi$ estimated from the data
- Coefficients unchanged; standard errors scaled by $\sqrt{\hat\phi}$

> [!QUESTION] How big is the effect in practice?
> In a study of accidents at ten road junctions, $\hat\phi \approx 1.81$ turned a p-value of $7 \times 10^{-5}$ into 0.019.

Note:
Overdispersion is the most common way a Poisson model misleads. Units differ in ways the predictors don't capture, so counts vary more than a Poisson allows. Quasi-likelihood keeps the estimates and inflates the standard errors. Before you quote a Poisson p-value, compare the residual deviance or Pearson statistic with its degrees of freedom.

### Five assumptions {#assumptions video=assumptions book=s-assumptions-and-when-they-fail}

- **Right link.** If the log-odds curves, fitted probabilities are off in one direction over a range of $x$.
- **Right mean-variance relationship.** Otherwise standard errors are too small.
- **Independence.** Clusters and repeated measures break it.
- **No separation.** Otherwise coefficients run to infinity.
- **Right terms.** One omitted interaction biases every coefficient.

Note:
Each assumption has a recognisable failure. A wrong link shows as a systematic pattern in residuals against a predictor. A wrong variance shows as a deviance far above its degrees of freedom. Dependence hides in the data collection, so ask how the data were gathered. Separation shows as huge coefficients. Omitted terms are the hardest, because nothing in the output flags them.

# Summary

Note:
This section collects the key ideas, the formulas, a guide to which model and check to use, and a pointer forward.

### Key ideas {#key-ideas book=s-stepping-up}

- A generalised linear model: a response distribution, a linear predictor, and a link
- The logit link derives the logistic curve; the log link keeps counts positive
- Canonical links give one score, $X^\top(\mathbf{y} - \boldsymbol\mu)$
- Software fits by iteratively reweighted least squares, which is Newton's method
- Deviance replaces the residual sum of squares
- Watch for overdispersion and separation

Note:
Read these back as one story. Three choices define the model. The link explains the S-curve. The canonical link explains why logistic and Poisson regression share a score. The score has no closed form, so we iterate weighted least squares. And two traps, overdispersion and separation, account for most real failures.

### Formulas to remember {#formulas book=s-stepping-up}

| Quantity | Formula |
|---|---|
| Link | $g(\mu_i) = \eta_i = \mathbf{x}_i^\top\boldsymbol\beta$ |
| Logistic log-likelihood | $\sum_i [y_i\eta_i - \ln(1+e^{\eta_i})]$ |
| Canonical score | $X^\top(\mathbf{y} - \boldsymbol\mu)$ |
| IRLS step | $(X^\top W X)^{-1}X^\top W \mathbf{z}$ |
| Offset | $\ln\mu_i = \ln t_i + \eta_i$ |
| Deviance | $2[\ell_{\text{sat}} - \ell(\hat{\boldsymbol\beta})]$ |

Note:
These six lines are the chapter in compressed form. The link defines the model. The log-likelihood and the score define the estimate. The reweighted least squares step computes it. The offset handles exposure, and the deviance measures fit and compares models.

### Which model, which check {#which-model}

Pick the model from the response, then check the trap that comes with it.

```mermaid
flowchart TD
  Q["Response type"] --> Y["Yes or no"]
  Q --> C["Count"]
  Y --> L["Logistic: logit link"]
  C --> P["Poisson: log link, offset for exposure"]
  L --> S["Check for separation"]
  P --> O["Check deviance against its df for overdispersion"]
  O --> QL["If high: quasi-likelihood"]
```

Note:
This is the workflow to take back. A yes or no goes to logistic regression, and the thing to check is separation: huge coefficients or a convergence warning. A count goes to Poisson regression with an offset if exposure varies, and the thing to check is overdispersion. If the deviance is well above its degrees of freedom, switch to quasi-likelihood.

### What's next {#whats-next book=s-stepping-up}

- The postgraduate session proves the log-likelihood is concave under a canonical link
- It separates uniqueness of the estimate from its existence
- It builds the Wald, score, and likelihood ratio tests
- The next chapter, **resampling and rank methods**: every model so far named a distribution; what if you would rather not?

Note:
Close by pointing up and forward. The postgraduate session turns today's claims into theorems and attaches their conditions, including why separation is compatible with a concave log-likelihood. The next chapter drops the assumption that we can name the response's distribution at all. Thank the audience and take questions.
