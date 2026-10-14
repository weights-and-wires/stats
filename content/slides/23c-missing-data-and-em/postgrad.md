---
title: Missing data and the EM algorithm
subtitle: Likelihoods with hidden pieces, and how to be honest about them
notes: |
  Every likelihood so far assumed you saw the whole sample. Today we ask when you can ignore why the rest is missing, how to maximise a likelihood that is an integral over the missing values, and how to report uncertainty when the reason for missingness cannot be learned.
---

# Introduction

Gaps in data, and gaps by construction.

Note:
This section states the problem, recalls the five facts we build on, and lays out the route from mechanisms to EM to imputation and weighting.

### Where the gaps come from {#hook}

- A clinic misses readings: a strike, a move, a patient who felt worse
- A survey question people skip
- A mixture model's component label, which nobody ever records

> [!KEY]
> Three questions: when can you ignore why data are missing, how do you maximise the likelihood of what you saw, and how do you check a conclusion when the reason is unknowable?

Note:
The patient who stopped coming because the treatment made them feel worse is the case to hold in mind all session. Deleting that patient biases the analysis, and filling the gap with an average makes it look too certain. Latent-variable models are the same problem in disguise: the label in a mixture is missing for every unit, by design. One algorithm, EM, serves both.

### What you already know {#already-know book=s-what-you-already-know}

- The MLE solves $\ell'(\theta) = 0$; $I(\theta)^{-1}$ approximates its variance
- Jensen's inequality, and $\mathrm{KL}(p \,\Vert\, q) \ge 0$ with equality iff $p = q$
- Exponential family MLEs match observed and expected sufficient statistics
- A posterior predictive integrates the model over the posterior of $\theta$
- Propensity scores reweight units to remove selection on covariates

Note:
Each of these returns. The likelihood facts give EM's target and its standard errors. Jensen and KL give the proof that EM climbs. The exponential family fact makes the E-step a computation of expected sufficient statistics. The posterior predictive is the engine of multiple imputation, and propensity scores reappear as response propensities in weighting.

### The road ahead {#roadmap}

The session moves from why values are missing to three ways of handling them.

```mermaid
flowchart LR
  A["Mechanisms and ignorability"] --> B["EM and its ascent"]
  B --> C["Rate and standard errors"]
  C --> D["Imputation and weighting"]
  D --> E["MNAR sensitivity"]
```

Note:
We classify mechanisms and find when the mechanism can be ignored. We build EM, prove it never decreases the likelihood, and work three examples. We measure its speed and recover standard errors. We then turn to multiple imputation and inverse probability weighting, and close with what to do when the data are missing not at random.

# Why values go missing

Note:
This section names the three mechanisms, shows when the mechanism drops out of the likelihood, and shows why the two easy fixes fail.

### Three mechanisms {#mechanisms book=s-missingness-mechanisms-and-ignorability}

Split $y = (y_{\text{obs}}, y_{\text{mis}})$ and let $R$ hold the response indicators.

```mermaid
flowchart TD
  Q["What does P(R | y) depend on?"] --> A["Nothing in y: MCAR"]
  Q --> B["Only observed values: MAR"]
  Q --> C["The missing values: MNAR"]
```

Note:
Rubin named these in 1976. Use the clinic. A reading lost to a train strike is MCAR. A patient dropped because their last recorded reading was high is MAR, since the reason is in the data. A patient who stops coming because of how they feel today, which is what the missing reading would have measured, is MNAR. The classification is about the mechanism, not about the variable.

### When the mechanism can be ignored {#ignorability book=s-missingness-mechanisms-and-ignorability}

$$L(\theta, \psi \mid y_{\text{obs}}, R) = \int f(y_{\text{obs}}, y_{\text{mis}}; \theta)\, P(R \mid y_{\text{obs}}, y_{\text{mis}}; \psi)\, dy_{\text{mis}}$$

- Under MAR the mechanism factor leaves the integral
- With distinct $(\theta, \psi)$, inference on $\theta$ uses $L(\theta \mid y_{\text{obs}})$ alone

> [!QUESTION] Is MAR about the data I have or all possible data?
> For likelihood inference, the realised data. Repeated-sampling statements need it for every response pattern, "everywhere MAR".

Note:
Two conditions make a mechanism ignorable. MAR lets the mechanism factor come out of the integral, because it no longer depends on the missing values. Distinctness means the factor carries no information about theta, so dropping it loses nothing. The question on the slide catches a subtlety Seaman and colleagues pointed out in 2013: frequentist properties need MAR to hold for every response pattern, not only the one you saw.

### Complete cases {#complete-cases book=s-why-complete-cases-and-single-imputation-mislead}

- Unbiased for every estimand under MCAR, at a cost in precision
- Under MAR: if $Y$ goes missing more when $X$ is large, $\bar y_{\text{cc}}$ under-represents large $X$
- The regression of $Y$ on $X$ stays unbiased when missingness depends on $X$ alone

> [!QUESTION] So complete-case regression is safe under MAR?
> Only when the selection runs through the covariates in the model. Selection on another observed variable still biases it.

Note:
Conditioning on X removes selection that runs through X, because given X the responders and non-responders have the same distribution of Y. The marginal mean is not protected, because the responders' X distribution is tilted. This is the first warning that whether an estimator survives depends on the estimand as well as the mechanism.

### Single imputation {#single-imputation book=s-why-complete-cases-and-single-imputation-mislead}

- Mean imputation keeps $\bar y$ but scales the variance by $(n_{\text{obs}} - 1)/(n - 1)$
- It also attenuates correlations
- Regression imputation puts every imputed point on the line
- Either way, guesses are counted as observations

> [!WARNING]
> A standard analysis of singly imputed data reports intervals that are too short.

Note:
Single imputation repairs bias and breaks variance. The variance factor follows because the imputed points add nothing to the sum of squares but do add to the divisor. Regression imputation is better for relationships but has no residual scatter. The deeper problem is that the analysis treats the filled values as data, so it has no way to know how uncertain they were. Multiple imputation, later today, is the repair.

# The EM algorithm

Note:
This section builds EM, proves it never decreases the likelihood, and runs three examples.

## The algorithm

### Two steps {#em-steps book=s-the-em-algorithm}

$$Q(\theta \mid \theta^{(t)}) = \mathbb{E}_{\theta^{(t)}}\big[\log f(y_{\text{obs}}, Y_{\text{mis}}; \theta) \mid y_{\text{obs}}\big]$$

$$\theta^{(t+1)} = \operatorname*{arg\,max}_\theta Q(\theta \mid \theta^{(t)})$$

- **E-step**: expected complete-data log-likelihood
- **M-step**: maximise it as if the data were complete

Note:
Dempster, Laird, and Rubin observed in 1977 that the observed-data likelihood is an awkward integral, while the complete-data likelihood is usually a textbook one. EM never computes the integral. It averages the easy log-likelihood over the missing data, using the current guess, and maximises the average. The two steps alternate from a starting value.

### Exponential families {#em-expfam book=s-the-em-algorithm}

- Complete data in an exponential family: $\log f$ is linear in $T(y)$
- E-step: compute $\mathbb{E}_{\theta^{(t)}}[T(Y) \mid y_{\text{obs}}]$
- M-step: the complete-data MLE with that expectation plugged in

> [!TIP]
> Write the complete-data sufficient statistic first. The E-step is then one conditional expectation per hidden piece.

Note:
This is why EM is so often a two-line algorithm. Every example today is an exponential family in the complete data: a binomial for linkage, normals with indicator labels for the mixture, and a normal for censoring. The plug-in idea is the intuition people carry around, and for exponential families it is exactly right.

### The ascent theorem {#ascent book=s-the-em-algorithm}

$$\ell(\theta) = Q(\theta \mid \theta^{(t)}) - H(\theta \mid \theta^{(t)}), \quad H = \mathbb{E}_{\theta^{(t)}}[\log k(Y_{\text{mis}} \mid y_{\text{obs}}; \theta) \mid y_{\text{obs}}]$$

- The M-step raises $Q$
- Jensen: $H(\theta \mid \theta^{(t)}) - H(\theta^{(t)} \mid \theta^{(t)}) = -\mathrm{KL}(k_{\theta^{(t)}} \Vert k_\theta) \le 0$
- So $\ell(\theta^{(t+1)}) \ge \ell(\theta^{(t)})$

> [!QUESTION] Do I need the exact maximum of Q?
> No. Any step that raises $Q$ keeps the property. That is generalised EM, and why ECM works.

Note:
The decomposition comes from writing the complete density as the observed likelihood times the conditional density k of the missing data, and averaging. The M-step pushes Q up. The H term can only go down when theta moves away from the current value, by Jensen. So the observed log-likelihood rises by at least the gain in Q. ECM replaces a hard M-step by conditional maximisations, each of which raises Q.

### EM as coordinate ascent {#lower-bound book=s-the-em-algorithm}

$$\ell(\theta) \ge \mathbb{E}_q[\log f(y_{\text{obs}}, Y_{\text{mis}}; \theta)] + \operatorname{Ent}(q)$$

- Equality when $q = k_\theta$
- E-step: maximise the bound over $q$
- M-step: maximise it over $\theta$

Note:
The same proof, read as optimisation. For any density q over the missing data, the log-likelihood sits above this bound, with a gap equal to the KL divergence from q to k. The E-step closes the gap by setting q to k. The M-step lifts the bound in theta. This lower bound is the evidence lower bound of variational inference, which is where the chapter hands off at the end.

## Three examples

### Genetic linkage {#linkage book=s-three-examples}

Counts $(125, 18, 20, 34)$ with probabilities $\big(\tfrac12 + \tfrac\theta4, \tfrac{1-\theta}4, \tfrac{1-\theta}4, \tfrac\theta4\big)$. Split cell 1 into parts with probabilities $\tfrac12$ and $\tfrac\theta4$.

$$x_2^{(t)} = 125\,\frac{\theta^{(t)}/4}{1/2 + \theta^{(t)}/4}, \qquad \theta^{(t+1)} = \frac{x_2^{(t)} + 34}{x_2^{(t)} + 72}$$

Note:
This is the example from the 1977 paper. With the first cell split, the complete data are binomial: x2 plus 34 successes and 38 failures. The E-step is the binomial mean of the hidden count given the total of 125. The M-step is the binomial proportion. Ask the room to run one step from one half before the next slide.

### The iterates {#linkage-iterates book=s-three-examples}

From $\theta^{(0)} = 0.5$ the iterates settle at $\hat\theta = 0.6268$.

```mermaid
xychart-beta
  title "EM iterates for the linkage model"
  x-axis "Iteration" [0, 1, 2, 3, 4]
  y-axis "θ" 0.45 --> 0.65
  line [0.5, 0.6082, 0.6243, 0.6265, 0.6268]
```

Note:
The first step does most of the work: x2 is 25, so theta becomes 59 over 97, 0.6082. Then 0.6243, 0.6265, 0.6268. Point out the errors: 0.0186, 0.0025, 0.0003. Each is about 0.13 of the one before. Hold that number; the next section explains where it comes from.

### Gaussian mixtures {#mixture book=s-three-examples}

The label is the missing datum.

- E-step: $w_{ij} = \lambda_j \phi_j(x_i) / \sum_l \lambda_l \phi_l(x_i)$
- M-step: $\lambda_j = \sum_i w_{ij}/n$
- $\mu_j$ and $\sigma_j^2$: the $w$-weighted mean and variance

> [!QUESTION] Is this k-means?
> It is the soft version. Each point is shared among components in proportion to its responsibilities.

Note:
Write the complete-data log-likelihood with indicators for the labels. It is linear in them, so the E-step replaces each by its posterior probability, the responsibility. The M-step refits each component as a weighted normal. With equal variances shrinking to zero, the responsibilities harden to zero or one and you get k-means.

### Censored normal {#censored book=s-three-examples}

$X_i \sim N(\mu, 1)$; values above $c$ are recorded only as exceeding $c$.

$$\mathbb{E}[X \mid X > c] = \mu + \frac{\phi(c - \mu)}{1 - \Phi(c - \mu)}$$

- E-step: replace each censored value by this mean
- M-step: average
- The same E-step drives the Tobit model and censored survival times

Note:
The complete-data statistic is the sum of the values, so the E-step needs only the truncated normal mean. The ratio phi over one minus Phi is the inverse Mills ratio. The M-step is an ordinary average. Censoring from the previous chapter is the same structure: a value known only to exceed a bound.

# Speed and standard errors

Note:
This section explains the rate we saw in the linkage iterates, and recovers the standard error that EM does not return.

### The missing information principle {#missing-info book=s-rate-of-convergence-and-missing-information}

$$I_{\text{obs}}(\hat\theta) = I_{\text{com}}(\hat\theta) - I_{\text{mis}}(\hat\theta)$$

- $I_{\text{com}}$: expected complete-data information given $y_{\text{obs}}$
- $I_{\text{mis}}$: variance of the score of $k$, the information the missing data would add

> [!KEY]
> Observed information is complete information minus what the gaps took away.

Note:
Differentiate the identity ell equals Q minus H twice at the MLE. The second derivative of Q gives the expected complete information. The second derivative of H gives the information in the conditional distribution of the missing data. The principle is the accounting identity behind both the rate of EM and the standard errors.

### Rate equals the fraction of missing information {#em-rate book=s-rate-of-convergence-and-missing-information}

$$\theta^{(t+1)} - \hat\theta \approx DM\,(\theta^{(t)} - \hat\theta), \qquad DM = I_{\text{com}}^{-1} I_{\text{mis}}$$

- Linear convergence at the largest eigenvalue of $DM$
- Linkage: $57.8/435.3 = 0.133$, matching the iterates

> [!QUESTION] Why not use Newton's method?
> It is quadratic but needs $I_{\text{obs}}$. EM trades speed for stability and simplicity.

Note:
Differentiate the M-step equation with respect to the previous iterate. The Jacobian of the EM map at the maximum is the complete information inverse times the missing information. In the linkage example, the hidden split of one cell carries 57.8 units out of 435.3, so EM keeps 13 percent of the error each step. When the fraction approaches one, EM crawls and the parameter is close to unidentified.

### Louis' formula {#louis book=s-standard-errors-from-em}

$$I_{\text{obs}}(\hat\theta) = \mathbb{E}\big[-\nabla^2 \ell_c(\hat\theta) \mid y_{\text{obs}}\big] - \operatorname{Var}\big[\nabla \ell_c(\hat\theta) \mid y_{\text{obs}}\big]$$

- Linkage: $x_2 \mid y$ is binomial, variance term $125\,p(1-p)/\hat\theta^2 = 57.8$
- $I_{\text{obs}} = 435.3 - 57.8 = 377.5$, so $\operatorname{se}(\hat\theta) = 0.0515$

Note:
Louis gave this in 1982. Both terms are complete-data quantities that an EM implementation already has, evaluated at the MLE. In the linkage example the complete score depends on the missing data only through x2 over theta, so the variance term is a binomial variance divided by theta squared, with p equal to theta over two plus theta. A direct second derivative of the observed log-likelihood gives the same 377.5.

### The SEM algorithm {#sem book=s-standard-errors-from-em}

- Estimate $DM$ by running single EM steps from perturbed points
- Report $(\mathrm{Id} - DM)^{-1} I_{\text{com}}^{-1}$ as the covariance
- This equals $I_{\text{obs}}^{-1}$, by the missing information principle

> [!TIP]
> SEM needs only the EM code and the complete-data information, no conditional variances.

Note:
Meng and Rubin proposed SEM in 1991. The observed information equals the complete information times identity minus DM, so inverting gives the formula on the slide. Numerical differentiation of the EM map supplies DM. It is the route to take when the variance term in Louis' formula is awkward to compute.

# Beyond EM

Note:
This section separates filling from analysing with multiple imputation, fixes selection without modelling the outcome with weighting, and closes with what to do under MNAR.

## Imputation and weighting

### Multiple imputation {#mi book=s-multiple-imputation-and-rubin-s-rules}

Draw the parameter, then the missing values, $m$ times.

```mermaid
flowchart LR
  P["Draw θ* from posterior"] --> I["Draw y_mis from k(· | y_obs; θ*)"]
  I --> A["Analyse completed data"]
  A --> R["Combine with Rubin's rules"]
```

Note:
Multiple imputation separates the person who fills the gaps from the person who analyses the data. Each completed dataset is analysed as if complete, giving an estimate and its variance. Drawing theta star from its posterior, rather than fixing it at the MLE, is what makes the imputation proper: it carries the uncertainty about the parameters into the imputations.

### Rubin's rules {#rubins-rules book=s-multiple-imputation-and-rubin-s-rules}

$$\bar Q = \frac1m \sum_j \hat Q_j, \qquad T = W + \Big(1 + \frac1m\Big) B$$

- $W$: mean within-imputation variance; $B$: variance of the $\hat Q_j$
- $t$ interval with $\nu = (m-1)(1 + 1/r)^2$, $r = (1 + 1/m)B/W$
- $(1 + 1/m)B/T$ estimates the fraction of missing information

> [!QUESTION] What breaks if I impute from the MLE every time?
> The imputation is improper: $B$ misses the parameter uncertainty and $T$ is too small.

Note:
W is the variance you would report if the imputations were real data. B is the extra spread caused by not knowing the missing values. The factor one plus one over m corrects for a finite number of imputations. Validity needs proper imputation and an imputation model congenial with the analysis model, meaning the two make compatible assumptions.

### Inverse probability weighting {#ipw book=s-inverse-probability-weighting}

$$\mathbb{E}\Big[\frac{R\, Y}{\pi(X)}\Big] = \mathbb{E}\Big[\frac{Y\, \mathbb{E}[R \mid X, Y]}{\pi(X)}\Big] = \mathbb{E}[Y]$$

- Needs MAR given $X$ and $\pi(X) > 0$
- Survey sampling: Horvitz-Thompson, with response as selection
- Causal questions: propensity weighting, with response as treatment

> [!QUESTION] Why not always use the Hájek form?
> It divides by $\sum R_i/\hat\pi(X_i)$ and is usually more stable; Horvitz-Thompson is the unbiased one.

Note:
Weighting models the response, not the outcome. Under MAR the expected response given X and Y is pi of X, which cancels the weight. The same estimator appears in survey sampling with known inclusion probabilities and in causal inference with treatment propensities. Augmented IPW adds an outcome regression and stays consistent if either model is right, the doubly robust property of Robins, Rotnitzky, and Zhao.

## When MAR fails

### Selection and pattern-mixture models {#mnar book=s-sensitivity-analysis-when-data-are-missing-not-at-random}

The following table compares the two factorisations.

| Model | Factorisation | Unidentified part |
|---|---|---|
| Selection | $f(y \mid x)\, P(R \mid y, x)$ | Hidden in the distributional form |
| Pattern-mixture | $f(y \mid x, R)\, P(R \mid x)$ | Explicit, such as a shift $\delta$ |

Under MNAR, no data can choose between them.

Note:
Heckman's selection model identifies the selection only through normality, which makes the identifying assumption easy to miss. The pattern-mixture model writes the non-responders' distribution separately and makes the assumption a visible number. MAR corresponds to delta equal to zero. That transparency is why sensitivity analyses usually use pattern-mixture models.

### Tipping-point analysis {#tipping book=s-sensitivity-analysis-when-data-are-missing-not-at-random}

$$\mathbb{E}[Y \mid x, R = 0] = \mathbb{E}[Y \mid x, R = 1] + \delta$$

- Report the estimate across a range of $\delta$
- Find the tipping point where the conclusion changes
- A domain expert judges whether a shift that large is plausible

Note:
The data are silent about delta, so the analysis reports a curve rather than a number. The tipping point turns an untestable assumption into a question an expert can answer: would non-responders have to differ by this much for the conclusion to flip? It is the most useful single output of an MNAR analysis.

### Where the conditions bite {#bite book=s-where-the-conditions-bite}

- MAR cannot be tested: every MNAR model has an MAR twin with the same fit
- Ascent is not convergence to the MLE: saddle points and local maxima
- A normal mixture with unequal variances has an unbounded likelihood
- A rate near one: slow EM and a weakly identified parameter
- IPW variance grows like $\mathbb{E}[1/\pi(X)]$

> [!QUESTION] How do I make EM safe for mixtures?
> Run from several starts, and bound the variances away from zero.

Note:
Each bullet is a failure people meet in practice. Molenberghs and colleagues proved the MAR twin result in 2008. Wu showed in 1983 that EM limit points are stationary points under continuity conditions, which is weaker than reaching a maximum. The mixture singularity comes from putting one mean on a data point and shrinking its variance. Small propensities let a few units dominate a weighted estimate.

# Summary

Note:
This section collects the ideas, the formulas, and a guide to choosing a method, and hands off to the next chapter.

### What to remember {#summary}

- MAR plus distinct parameters: ignore the mechanism for likelihood inference
- EM maximises $L(\theta \mid y_{\text{obs}})$ and never decreases it
- Its rate is the fraction of missing information
- Louis or SEM recovers the standard error
- Multiple imputation and IPW handle MAR; MNAR needs sensitivity analysis

Note:
Five sentences carry the chapter. The first says when a likelihood of what you saw is enough. The next three are about EM: its target, its guarantee, its speed, and its standard errors. The last says that the methods for MAR are many, and under MNAR the honest output is a range of answers.

### Formulas to keep {#formulas}

$$\ell(\theta) = Q(\theta \mid \theta^{(t)}) - H(\theta \mid \theta^{(t)}), \qquad I_{\text{obs}} = I_{\text{com}} - I_{\text{mis}}$$

$$T = W + \Big(1 + \frac1m\Big) B, \qquad \hat\mu_{\text{IPW}} = \frac1n \sum_i \frac{R_i Y_i}{\hat\pi(X_i)}$$

Note:
The first identity proves ascent. The second gives both the rate of EM and its standard errors. Rubin's total variance is what single imputation leaves out. The IPW estimator is Horvitz-Thompson with response in place of selection. Every other formula today follows from one of these four.

### Choosing a method {#decision}

The following table matches the situation to a method.

| Situation | Method |
|---|---|
| MCAR, little missing | Complete cases |
| MAR, parametric model for all variables | EM, with Louis or SEM |
| MAR, many analyses of one dataset | Multiple imputation |
| MAR, model for response easier than for outcome | IPW or augmented IPW |
| MNAR suspected | Pattern-mixture sensitivity analysis |

Note:
This is a starting point, not a rule. Multiple imputation shines when many analysts share one dataset, because the imputer can use variables the analysts do not. IPW suits settings where response is better understood than the outcome, such as surveys with rich frame data. Whatever the primary method, report a sensitivity analysis when MNAR is plausible.

### What comes next {#next}

- Every method here leans on a model named for the complete data
- The next chapter asks what you can conclude without naming one
- Resampling and rank methods: the bootstrap, permutation tests, ranks

Note:
EM needs f, multiple imputation needs a predictive model, and even IPW needs a model for the propensity. The next chapter steps back and asks what survives when you refuse to name a distribution.
