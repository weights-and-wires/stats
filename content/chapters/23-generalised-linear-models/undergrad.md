---
tier: undergrad
minutes: 20
sources:
  - "Wackerly ch. 11"
  - "Weiss ch. 13"
questions:
  - q: "Why is there no closed-form solution for $\\boldsymbol\\beta$ in logistic regression, unlike in the linear model?"
    a: "The score equation is $U(\\boldsymbol\\beta) = X^\\top(\\mathbf{y}-\\mathbf{p}) = \\mathbf{0}$, and $\\mathbf{p}$ depends on $\\boldsymbol\\beta$ nonlinearly through the logistic function $p_i = 1/(1+e^{-\\mathbf{x}_i^\\top\\boldsymbol\\beta})$. The linear model's normal equations are linear in $\\boldsymbol\\beta$ because the mean is $X\\boldsymbol\\beta$ directly, with no link function in between, so they can be solved by matrix inversion. Logistic regression's score cannot be rearranged into a linear system, so it has to be solved by an iterative method instead."
  - q: "A logistic regression coefficient for a treatment variable is estimated as 0.7. Interpret it in terms of odds."
    a: "The odds ratio is $e^{0.7} \\approx 2.01$. Holding every other predictor fixed, receiving the treatment is associated with roughly double the odds of the outcome compared with not receiving it. This says nothing directly about how many percentage points the probability itself moves, which depends on where on the logistic curve the comparison is made."
  - q: "What does an offset do in Poisson regression, and why isn't its coefficient estimated?"
    a: "An offset such as $\\ln t_i$, for exposure $t_i$, is added to the linear predictor with a coefficient fixed at exactly 1: $\\ln\\mu_i = \\ln t_i + \\eta_i$. It converts a model for the raw count $\\mu_i$ into a model for the rate $\\mu_i/t_i$ instead. Its coefficient is not estimated because $\\ln t_i$ is a known quantity you are correcting for, not a predictor whose effect on the rate you want to measure."
  - q: "Why does the canonical link give both logistic and Poisson regression the same score equation, $X^\\top(\\mathbf{y}-\\boldsymbol\\mu)$?"
    a: "A canonical link sets the linear predictor equal to the natural parameter of the response's exponential family distribution. Differentiating the log-likelihood with respect to that natural parameter returns the mean, so the chain rule from the natural parameter through to $\\boldsymbol\\beta$ leaves exactly one factor of $\\mathbf{x}_i$ per observation and no extra derivative term. A non-canonical link introduces an additional derivative from the mean function itself, and the score no longer simplifies to the same clean difference."
  - q: "One iteratively reweighted least squares step recomputes the weights $W$ and the working response $\\mathbf{z}$ from the current $\\boldsymbol\\beta$. Why can't you compute them once and solve a single weighted least squares problem?"
    a: "Both $W$ and $\\mathbf{z}$ are built from the fitted probabilities or means at the current $\\boldsymbol\\beta$, and those change every time $\\boldsymbol\\beta$ changes. Solving one weighted least squares problem gives an updated $\\boldsymbol\\beta$, which makes the weights and working response used to obtain it stale, so the process has to repeat with freshly computed values until $\\boldsymbol\\beta$ stops moving between iterations."
---

The school tier fitted a straight line to the log-odds and told you how to
read the result. It never said why the log-odds is the right target, nor
where the coefficients come from. This tier answers both by naming the
model's structure precisely: a distribution for the response, and a link
function connecting that distribution's mean to a linear predictor. Once the
structure is explicit, fitting the model becomes a maximum likelihood problem
you can solve, and the shortcuts the school tier asked you to trust, the
S-shaped curve and the coefficient as an odds multiplier, turn out to be
consequences of that structure rather than rules to memorise.

## What you already know

- The linear model estimates $\boldsymbol\beta$ by least squares, giving
  $\hat{\boldsymbol\beta} = (X^\top X)^{-1}X^\top y$, and Gauss-Markov
  justifies that choice when the errors have constant variance and are
  uncorrelated.
- The log-likelihood $\ell(\theta \mid x)$ is maximised by the maximum
  likelihood estimator $\hat\theta$, and Newton's method finds a maximum by
  repeatedly stepping against the ratio of a function's first derivative to
  its second.
- Bernoulli($p$) has mean $p$ and variance $p(1-p)$; Poisson($\mu$) has mean
  and variance both equal to $\mu$.
- Fisher information $I(\theta)$ is the negative expected second derivative
  of the log-likelihood, and larger information means a more sharply curved
  likelihood and a more precisely pinned-down estimate.
- For independent observations, the joint log-likelihood is the sum of the
  individual log-likelihoods.

## The three pieces of a generalised linear model

A generalised linear model is built from three choices, made once and then
reused for every observation $i = 1, \dots, n$.

1. A **random component**: the response $Y_i$ has a distribution from a
   family suited to the data, such as Bernoulli($p_i$) for a yes-or-no
   outcome or Poisson($\mu_i$) for a count.
2. A **linear predictor**: $\eta_i = \mathbf{x}_i^\top\boldsymbol\beta$,
   exactly the linear combination of predictors from the linear model.
3. A **link function** $g$ connecting the two: $g(\mu_i) = \eta_i$, where
   $\mu_i = \mathbb{E}[Y_i]$.

The link does the work the school tier could only assert. For a Bernoulli
response the mean is a probability, restricted to $(0,1)$, and the **logit
link** $g(\mu) = \ln(\mu/(1-\mu))$ maps that restricted interval onto the
whole real line, exactly where a linear predictor $\eta_i$ is free to live.
Solving $g(\mu_i) = \eta_i$ for $\mu_i$ recovers the logistic curve

$$\mu_i = \frac{1}{1 + e^{-\eta_i}}$$

that the school tier handed you without derivation. For a Poisson response,
the mean $\mu_i$ must stay positive, and the **log link** $g(\mu) = \ln(\mu)$
does the equivalent job, giving $\mu_i = e^{\eta_i}$.

## Logistic regression: the likelihood and its score

Take $n$ independent Bernoulli responses with $p_i = 1/(1+e^{-\eta_i})$. The
likelihood is

$$L(\boldsymbol\beta) = \prod_{i=1}^{n} p_i^{y_i}(1-p_i)^{1-y_i}$$

and the log-likelihood, after substituting $\eta_i =
\mathbf{x}_i^\top\boldsymbol\beta$ and simplifying $\ln(1-p_i) =
-\ln(1+e^{\eta_i})$, reduces to

$$\ell(\boldsymbol\beta) = \sum_{i=1}^{n} \left[y_i\eta_i - \ln(1+e^{\eta_i})\right]$$

Differentiating with respect to $\boldsymbol\beta$ and using
$\partial \eta_i/\partial\boldsymbol\beta = \mathbf{x}_i$ gives the **score**:

$$U(\boldsymbol\beta) = \sum_{i=1}^{n}(y_i - p_i)\mathbf{x}_i = X^\top(\mathbf{y} - \mathbf{p})$$

Unlike the linear model's normal equations, $U(\boldsymbol\beta) = \mathbf{0}$
has no closed-form solution, because $\mathbf{p}$ depends on $\boldsymbol\beta$
through the logistic function. Fitting the model means solving this equation
numerically, which is where iteratively reweighted least squares comes in
below.

**Reading a coefficient.** Compare the log-odds at $x_j$ and at $x_j + 1$,
holding every other predictor fixed. The linear predictor increases by
exactly $\beta_j$, so the log-odds increases by $\beta_j$ and the odds are
multiplied by $e^{\beta_j}$. $e^{\beta_j}$ is called the **odds ratio** for a
one-unit increase in $x_j$, and it is the quantity the school tier's "odds
multiplier" was naming without deriving it.

## Poisson regression, and the offset for exposure

For a Poisson response with the log link, $\mu_i = e^{\eta_i}$, and the
log-likelihood is

$$\ell(\boldsymbol\beta) = \sum_{i=1}^{n}\left[y_i\eta_i - e^{\eta_i} - \ln(y_i!)\right]$$

whose score, by the same differentiation as above, is $U(\boldsymbol\beta) =
X^\top(\mathbf{y}-\boldsymbol\mu)$: identical in form to the logistic score,
with $\boldsymbol\mu$ in place of $\mathbf{p}$.

Counts often accumulate over different amounts of exposure: one store is open
for 8 hours, another for 12, and the count you actually want to model is a
rate per hour rather than the raw total. Write $t_i$ for the exposure and
model the rate as $\mu_i/t_i = e^{\eta_i}$, which rearranges to

$$\ln \mu_i = \ln t_i + \eta_i$$

The term $\ln t_i$ is an **offset**: it enters the linear predictor with a
coefficient fixed at exactly 1, rather than being estimated, because it
represents a term you already know rather than one you are estimating.

## The canonical link

The logit link for Bernoulli and the log link for Poisson share a property
worth naming: each sets the linear predictor equal to the natural parameter
of the response's exponential family distribution, rather than to some other
function of the mean. A link with this property is called the **canonical
link**.

Canonical links are why the score took the same clean form,
$X^\top(\mathbf{y} - \boldsymbol\mu)$, in both derivations above. A
non-canonical link, such as the probit link for a binary response,
introduces an extra derivative term from the chain rule connecting the mean
to the natural parameter, and the score no longer simplifies the same way.
The postgraduate tier gives the general reason this happens and what it buys
you.

## Fitting by iteratively reweighted least squares

Because the score equation has no closed form, software fits a generalised
linear model by Newton's method applied to the log-likelihood: guess
$\boldsymbol\beta^{(0)}$, then repeat

$$\boldsymbol\beta^{(t+1)} = \boldsymbol\beta^{(t)} + I(\boldsymbol\beta^{(t)})^{-1}U(\boldsymbol\beta^{(t)})$$

until the updates stop moving. For a generalised linear model this update can
be rewritten as an ordinary weighted least squares step,

$$\boldsymbol\beta^{(t+1)} = (X^\top W X)^{-1}X^\top W \mathbf{z}$$

where $W$ is a diagonal matrix of weights and $\mathbf{z}$ is a **working
response**, both recomputed from $\boldsymbol\beta^{(t)}$ at every step:
$w_i = \operatorname{Var}(Y_i)^{-1}(\partial\mu_i/\partial\eta_i)^2$ and
$z_i = \eta_i^{(t)} + (y_i - \mu_i^{(t)})/(\partial\mu_i/\partial\eta_i)$.
Each iteration linearises the mean function around the current fit and
solves a weighted least squares problem built from that linearisation, and
the weights and working response change at every step because they depend on
the fit, hence **iteratively reweighted least squares**.

## Deviance, overdispersion, and quasi-likelihood

The **deviance** generalises the residual sum of squares to any generalised
linear model:

$$D = 2\left[\ell(\boldsymbol\beta_{\text{saturated}}) - \ell(\hat{\boldsymbol\beta})\right]$$

where the saturated model fits one parameter per observation and so reaches
the largest log-likelihood any model of this family can reach on this data. A
small deviance means the fitted model comes close to that ceiling; comparing
the deviance of two nested models tests whether the extra parameters in the
larger one earned their place.

The Poisson model assumes $\operatorname{Var}(Y_i) = \mu_i$ exactly, and real
count data frequently has more spread than that, a symptom called
**overdispersion**. Left uncorrected, overdispersion understates the true
standard errors and overstates significance. **Quasi-likelihood** repairs
this by inserting a dispersion parameter, $\operatorname{Var}(Y_i) =
\phi\mu_i$, estimated from the data rather than fixed at 1, which inflates
the standard errors without changing the estimated coefficients themselves.

## Assumptions and when they fail

- **The link function is correct.** A logit link assumes the log-odds is
  genuinely linear in the predictors. If the true relationship curves on the
  log-odds scale, the fitted probabilities are systematically off in the
  same direction across a range of predictor values.
- **The mean-variance relationship is correct.** Poisson regression assumes
  variance equals the mean. Overdispersed data violates this, and the usual
  standard errors are too small, inflating false positives, until you move
  to quasi-likelihood or a distribution with its own dispersion parameter.
- **Observations are independent.** Repeated measurements on the same
  subject, or counts from the same cluster, correlate with each other, and
  treating them as independent understates the standard errors in the same
  way clustering does in the linear model.
- **The classes are not separable.** If some predictor perfectly predicts
  the outcome for a subset of the data, the score equation for logistic
  regression has no finite solution: the fitted coefficient grows without
  bound, and most software reports a warning or a suspiciously huge standard
  error rather than a clean failure to converge.
- **The linear predictor includes the right terms.** An omitted interaction
  or a predictor entered on the wrong scale biases every coefficient in the
  model, not only the one that was left out or mis-specified.

## A worked example

Four observations have a single predictor $x = (-1, 0, 1, 2)$ and a binary
outcome $y = (0, 1, 0, 1)$. Starting the iteratively reweighted least squares
algorithm at $\boldsymbol\beta^{(0)} = (0, 0)$, work out the first update.

**Step 1.** At $\boldsymbol\beta^{(0)} = (0,0)$, every $\eta_i = 0$, so every
fitted probability is $p_i = 1/(1+e^0) = 0.5$.

**Step 2.** The weight at each point is $w_i = p_i(1-p_i) = 0.25$.

**Step 3.** The working response is $z_i = \eta_i + (y_i - p_i)/w_i = 0 +
(y_i - 0.5)/0.25$, giving $z = (-2, 2, -2, 2)$.

**Step 4.** With $X$ the design matrix with an intercept column and the $x$
column, and $W = 0.25I$,

$$X^\top W X = 0.25\begin{bmatrix}4 & 2 \\ 2 & 6\end{bmatrix} = \begin{bmatrix}1 & 0.5 \\ 0.5 & 1.5\end{bmatrix}, \qquad X^\top W \mathbf{z} = 0.25\begin{bmatrix}0 \\ 4\end{bmatrix} = \begin{bmatrix}0 \\ 1\end{bmatrix}$$

**Step 5.** Solving $\begin{bmatrix}1 & 0.5 \\ 0.5 &
1.5\end{bmatrix}\boldsymbol\beta^{(1)} = \begin{bmatrix}0 \\ 1\end{bmatrix}$
gives $\beta_1^{(1)} = 0.8$ and $\beta_0^{(1)} = -0.4$.

One step already moves the intercept and slope away from zero in the
direction the data favours: $y$ tends to rise with $x$, and the updated slope
is positive. A real fit repeats these five steps, recomputing $p_i$, $w_i$, and
$z_i$ from the updated $\boldsymbol\beta$ each time. Here two more steps reach
$\hat{\boldsymbol\beta} = (-0.454, 0.908)$ to three decimal places. With
$y = (0, 0, 1, 1)$ the steps would never settle, because $x = 0.5$ separates
the outcomes perfectly.

## Stepping up

This tier treated the canonical link's tidy score as a fact to use, and
asserted that Newton's method converges to a single answer without asking
whether that answer is unique or how to test whether a coefficient is really
nonzero. The postgraduate tier proves the log-likelihood is concave for a
canonical link, which is what guarantees a unique maximum when one exists,
and separately shows that existence can still fail under separation. It also
builds the asymptotic theory, Wald, score, and likelihood ratio tests, that
turns a fitted coefficient into a hypothesis test or a confidence interval,
and gives the exponential dispersion family that houses the linear, logistic,
and Poisson models as one general result.
