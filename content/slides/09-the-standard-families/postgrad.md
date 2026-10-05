---
title: The standard families, as one template
subtitle: Exponential families, their cumulants, and where the template breaks
notes: |
  Welcome. The undergraduate tier built five families from five separate
  arguments. Today we replace all five with one algebraic template, the
  exponential family, and show that the recurring conveniences, moments
  without integrals, fixed-size sufficient statistics, conjugate priors,
  well-behaved regressions, are structural consequences of that template.
  We finish with the counterexamples that mark its edges.
---

# Introduction

Five derivations, one pattern.

Note:
We open with the pattern the undergraduate tier left unexplained, check the
background we rely on, and lay out the route from the template to its
consequences and its failures.

### Five derivations, one unexplained pattern {#one-pattern video=one-template book=s-what-you-already-know}

- Binomial: a counting rule. Poisson: a limit. Exponential: memorylessness. Gamma: a sum. Beta: a normalising integral
- Every time, the mean and variance came out without a fresh integral
- Logistic regression, Poisson regression, and conjugate priors all lean on the same convenience

> [!QUESTION] Is that a coincidence of five well-chosen examples?
> No. It is a property of one template that all five share. This talk makes the template explicit and proves the convenience.

Note:
Remind the room of the undergraduate story: five families, five different
arguments, each of which worked. What none of them explained is why the
same two conveniences kept appearing. A working statistician meets those
conveniences daily, in generalised linear models, in Bayesian updating, in
sufficient statistics. The claim of this talk is that they come from one
structure. Next, the background facts we will use.

### What you already know {#background book=s-what-you-already-know}

- An MGF that exists on an open interval around 0 determines the distribution
- $\mathbb{E}[\bar X] = \mu$ and $\operatorname{Var}(\bar X) = \sigma^2/n$ for an independent sample with finite variance
- Differentiation under the integral is valid when the integrand and its derivative are dominated by an integrable function near the point
- $T(X)$ is **sufficient** for $\theta$ when the law of the data given $T(X)$ does not depend on $\theta$

> [!KEY] Dominated convergence is the one analytic tool the whole talk rests on.

Note:
Four facts carry the talk. MGF uniqueness proves completeness later on.
Dominated differentiation is what licenses every derivative of the
log-partition function, so be ready to say exactly where it applies.
Sufficiency is the concept the Pitman-Koopman-Darmois theorem is about. If
anyone is shaky on dominated convergence, the cumulant proofs will feel
like sleight of hand, so pause here. Next, the route.

### The route through this talk {#roadmap}

```mermaid
flowchart LR
  T["Template: h · exp of ηT − A"] --> C["Cumulants: A′ and A″"]
  T --> G["Geometry: full, curved, location-scale"]
  C --> W["Consequences: sufficiency, completeness, MLE, conjugacy, GLMs"]
  G --> W
  W --> B["Where it breaks: moving support, boundary, curvature, mixtures"]
```

Note:
The template comes first. From it we derive moments by differentiation.
Then we look at the geometry of parameter spaces, curved against full, and
at location-scale families, a separate kind of structure. Those feed into
the consequences that make the class central to statistics. We end with
the failures, because each condition in a theorem is best understood
through the example that violates it.

# The exponential family template

Note:
This section states the template, puts the familiar families into it, and
derives the identity that gives every moment as a derivative of one
function.

## The form

### The definition {#ef-form video=ef-form book=s-the-exponential-family}

A family is a one-parameter **exponential family** when

$$f(x \mid \theta) = h(x)\exp\{\eta(\theta)T(x) - A(\eta(\theta))\}$$

- $h(x) \ge 0$ does not depend on $\theta$; $T(x)$ is the sufficient statistic
- $\eta$ is the **natural parameter**; in terms of $\eta$, the **canonical form** is $h(x)\exp\{\eta T(x) - A(\eta)\}$
- $A$ is the **log-partition function**, fixed by normalisation

$$A(\eta) = \log\int h(x)\,e^{\eta T(x)}\,dx$$

Note:
Read the template from the outside in. The base measure h carries no
parameter. The parameter enters only through the product of eta and T,
which is why T is sufficient. A is not a free choice: it is whatever makes
the density integrate to one. That last point is the engine of the talk,
because A carries all the information about the normalising constant, and
differentiating it will give us the moments. Let's put a family into this
form.

### Worked example: the Poisson in canonical form {#poisson-form video=ef-form book=s-the-exponential-family}

$$\frac{e^{-\lambda}\lambda^x}{x!} = \frac{1}{x!}\exp\{x\log\lambda - \lambda\}$$

| Piece | Value |
|---|---|
| Base measure $h(x)$ | $1/x!$ |
| Sufficient statistic $T(x)$ | $x$ |
| Natural parameter $\eta$ | $\log\lambda$ |
| Log-partition $A(\eta)$ | $e^\eta = \lambda$ |

> [!TIP] Take logs, then sort terms into data-only, parameter-only, and products of the two.

Note:
The recipe is mechanical. Write the pmf as an exponential of its log.
Terms that involve only x go into h. Terms that involve only the parameter
go into A. The cross term, x times log lambda, identifies T and eta. Check
that A really is the log-normaliser: the sum of lambda to the x over x
factorial is e to the lambda, whose log is lambda, which is e to the eta.
Next, the same recipe for four families at once.

### Four families in one table {#ef-table video=ef-table book=s-the-exponential-family}

| Family | $\eta(\theta)$ | $T(x)$ | $A(\eta)$ |
|---|---|---|---|
| Bernoulli($p$) | $\log\dfrac{p}{1-p}$ | $x$ | $\log(1+e^\eta)$ |
| Poisson($\lambda$) | $\log\lambda$ | $x$ | $e^\eta$ |
| Normal($\mu$, fixed $\sigma^2$) | $\mu/\sigma^2$ | $x$ | $\sigma^2\eta^2/2$ |
| Gamma(fixed $\alpha$, rate $\lambda$) | $-\lambda$ | $x$ | $-\alpha\log(-\eta)$ |

- Binomial with known $n$: the Bernoulli raised to the $n$th power, so the same $\eta$
- Beta($\alpha,\beta$): two parameters, $T(x) = (\log x, \log(1-x))$, vector $\eta$

Note:
Four families, one shape. The Bernoulli's natural parameter is the log
odds, which is where logistic regression gets its link. The Poisson's is
the log rate, which is where Poisson regression gets its log link. The
normal with known variance and the gamma with known shape fit too. The
binomial inherits the Bernoulli's form, and the beta needs a two-parameter
version with one sufficient statistic per parameter. Now the payoff.

## Moments from one function

### The mean is the first derivative of A {#cumulants-mean video=cumulants book=s-cumulants-from-the-log-partition-function}

The density integrates to 1 for every $\eta$ in the natural parameter space. Differentiate in $\eta$ and swap derivative and integral:

$$0 = \int h(x)\bigl(T(x)-A'(\eta)\bigr)e^{\eta T(x)-A(\eta)}\,dx = \mathbb{E}[T(X)] - A'(\eta)$$

$$\mathbb{E}[T(X)] = A'(\eta)$$

> [!QUESTION] When is the swap legitimate?
> At interior points of the natural parameter space, where $|T|^r e^{(\eta+s)T}$ is dominated by an integrable function for small $|s|$.

Note:
This is the central proof of the talk, and it is one line. The integral of
the density is the constant one, for every eta. Differentiate both sides.
The right side gives zero. The left side, after swapping derivative and
integral, gives the expectation of T minus A prime. So A prime is the mean
of T. The swap needs eta in the interior: for small shifts the integrand is
dominated by a sum of two integrable exponentials. We will see a family
where the boundary breaks this.

### The variance is the second derivative {#cumulants-variance video=cumulants book=s-cumulants-from-the-log-partition-function}

Differentiate $\mathbb{E}[T(X)] - A'(\eta) = 0$ once more, with the same swap:

$$\frac{d}{d\eta}\mathbb{E}[T(X)] = \mathbb{E}[T(X)^2] - A'(\eta)\,\mathbb{E}[T(X)] = \operatorname{Var}(T(X)) = A''(\eta)$$

- More generally, $\mathbb{E}[e^{uT}] = \exp\{A(\eta+u) - A(\eta)\}$, so every cumulant of $T$ is a derivative of $A$
- $A'' = \operatorname{Var}(T) \ge 0$, so $A$ is convex

> [!KEY] Every moment you need is a derivative of one function.

Note:
Differentiate again. The derivative of the expectation brings down another
factor of T minus A prime, which gives the second moment minus the mean
squared: the variance. Point out the general statement on the slide: the
MGF of T is a ratio of exponentials of A, so A minus its value at eta is
the cumulant generating function, and every cumulant is a derivative of A.
Convexity of A falls out for free, and it drives the results on maximum
likelihood later. Let's check it on two families.

### Check: the Poisson {#poisson-check video=poisson-check book=s-cumulants-from-the-log-partition-function}

$A(\eta) = e^\eta$, with $\eta = \log\lambda$.

$$A'(\eta) = e^\eta = \lambda = \mathbb{E}[X], \qquad A''(\eta) = e^\eta = \lambda = \operatorname{Var}(X)$$

- Every derivative of $e^\eta$ is $e^\eta$, so **every cumulant** of a Poisson equals $\lambda$
- By direct summation, each of these needs its own series manipulation

> [!QUESTION] What does this buy me in practice?
> The skewness $\lambda^{-1/2}$ and every higher cumulant come free, which is what makes Poisson tail and normal-approximation arguments routine.

Note:
The undergraduate tier needed two separate sums to get the Poisson's mean
and variance. Here each is one derivative. More than that, every cumulant
of every order equals lambda, a fact that takes genuine work by summation.
The skewness, the third cumulant over the variance to the three halves, is
one over root lambda, which shrinks as lambda grows; that is the Poisson
moving towards a normal shape. Next, a family where the derivatives are
less trivial.

### Check: the Bernoulli at a 4% defect rate {#bernoulli-check video=bernoulli-check book=s-cumulants-from-the-log-partition-function}

$A(\eta) = \log(1+e^\eta)$; at $p = 0.04$, $\eta = \log(0.04/0.96) \approx -3.178$.

```mermaid
xychart-beta
  title "Bernoulli: A(η) = log(1 + e^η), convex, with slope A′(η) = p"
  x-axis "η, the log odds" [-4, -3, -2, -1, 0, 1, 2, 3, 4]
  y-axis "A(η)" 0 --> 4.2
  line [0.018, 0.049, 0.127, 0.313, 0.693, 1.313, 2.127, 3.049, 4.018]
```

$A'(\eta) = \dfrac{e^\eta}{1+e^\eta} = 0.04 = p$ and $A''(\eta) = p(1-p) = 0.0384$.

Note:
The log-partition function of the Bernoulli is the softplus curve on the
chart, convex everywhere. Its slope at any eta is the logistic function of
eta, which is exactly p, the mean. Its curvature is p times one minus p,
the variance. At the factory's four percent defect rate, eta is about minus
three point one eight, the slope is zero point zero four, and the
curvature is zero point zero three eight four. Next, the geometry of the
parameter space.

# Geometry of families

Note:
Two kinds of structure sit on top of a family: how its natural parameters
fill their space, and whether it is generated by shifting and scaling one
density. They are independent, and both matter for inference.

## Curved versus full

### Full rank and curved families {#curved video=curved book=s-curved-versus-full-families}

- **Full rank:** $\eta$ ranges over an open subset of $\mathbb{R}^k$, coordinates unconstrained
- **Curved:** a lower-dimensional parameter forces $\eta$ onto a curve inside that set
- Two-parameter normal, free $\mu$ and $\sigma^2$: $\eta_1 = \mu/\sigma^2$, $\eta_2 = -1/(2\sigma^2)$, a full family

> [!QUESTION] Why should I care whether a family is curved?
> Curvature costs you the clean identities. $A$ lives only on the curve, and Fisher information along it no longer equals $A''(\eta)$ on its own.

Note:
Full rank means the natural parameters can move in every direction of an
open set. The two-parameter normal is the model case: mean and variance
free, so both natural parameters range freely. A curved family is what you
get when a single parameter drives both coordinates at once. The next
slide shows the standard example, and its cost.

### The standard example: N(θ, θ²) {#curved-example video=curved book=s-curved-versus-full-families}

Set $\mu = \theta$, $\sigma^2 = \theta^2$: then $\eta_1 = 1/\theta$ and $\eta_2 = -\eta_1^2/2$, a parabola.

```mermaid
xychart-beta
  title "Natural parameters of N(θ, θ²) trace η₂ = −η₁²/2"
  x-axis "η₁ = 1/θ" [-2, -1.5, -1, -0.5, 0.5, 1, 1.5, 2]
  y-axis "η₂" -2.2 --> 0
  line [-2, -1.125, -0.5, -0.125, -0.125, -0.5, -1.125, -2]
```

> [!WARNING] $(\bar X, S^2)$ is sufficient but not complete: $\frac{n}{n+1}\bar X^2 - S^2$ has mean zero for every $\theta$.

Note:
One real parameter can only trace a curve, and here it traces a parabola
in the plane of natural parameters. The consequence on the warning is
concrete. The minimal sufficient statistic is two-dimensional for a
one-dimensional parameter, and a non-zero function of it has expectation
zero for every theta, so it is not complete. Lehmann-Scheffé then gives no
uniformly minimum-variance unbiased estimator by that route. Next, a
different structure entirely.

## Location-scale families

### Location-scale families and the affine group {#location-scale video=location-scale book=s-location-scale-families-and-their-group-structure}

$$\left\{\frac{1}{\sigma}f_0\left(\frac{x-\mu}{\sigma}\right) : \mu \in \mathbb{R},\ \sigma > 0\right\}$$

- Parameters compose: $(\mu_1,\sigma_1) \ast (\mu_2,\sigma_2) = (\mu_1+\sigma_1\mu_2,\ \sigma_1\sigma_2)$
- Identity $(0,1)$; inverse $(-\mu/\sigma,\ 1/\sigma)$
- If $X$ has the $(\mu,\sigma)$ density, $(X-\mu)/\sigma$ has density exactly $f_0$

> [!KEY] Standardising is the group's inverse element applied to the data.

Note:
A location-scale family is every shift and stretch of one fixed density.
The parameter pairs compose like affine maps, which form a group. That is
the precise reason standardising works for every member at once:
subtracting mu and dividing by sigma applies the inverse group element and
lands on the base density, whatever the parameters were. Normal, uniform,
and Cauchy are all location-scale families. Next, how this relates to the
exponential family.

### Two independent properties {#ls-vs-ef book=s-location-scale-families-and-their-group-structure}

| | Exponential family | Not exponential family |
|---|---|---|
| **Location-scale** | Normal | Uniform, Cauchy |
| **Not location-scale** | Poisson, Bernoulli | Two-component normal mixtures |

> [!QUESTION] Is the Cauchy excluded because it has no MGF?
> No. The Pareto with fixed scale and the lognormal are exponential families without MGFs. The Cauchy fails because its minimal sufficient statistic, the order statistics, grows with $n$.

Note:
Being location-scale and being exponential are separate properties, and
the table shows members in each cell. The question on the slide is a
common misconception. Lacking a moment generating function does not
exclude a family, as the Pareto and lognormal show. The Cauchy's log
density never splits into a parameter part times a fixed-dimensional data
part, so by Pitman-Koopman-Darmois it cannot be exponential. That theorem
opens the next section.

# Why exponential families make everything tractable

Note:
Four consequences explain why this template dominates the rest of
statistics: fixed-dimension sufficiency, completeness, conjugacy, and
concave likelihoods in generalised linear models. We take them in turn.

## Sufficiency and completeness

### Pitman-Koopman-Darmois: fixed-dimension sufficiency {#pkd video=why-tractable book=s-why-exponential-families-make-everything-else-tractable}

- Support free of $\theta$: only exponential families have a sufficient statistic of fixed dimension as $n$ grows
- In the class, $\sum_{i=1}^n T(X_i)$ is sufficient for every $n$
- Outside it, a lossless summary generally grows with $n$

> [!QUESTION] Can't any sample be packed into one number?
> Only by a discontinuous map, such as interleaving decimal digits. The theorem asks for a continuous statistic: one that summarises, not encodes.

Note:
This is the deep reason the class recurs. If you want to compress a sample
of any size into a fixed number of summaries with no loss, and the support
does not move with the parameter, you are forced into an exponential
family. The digit-interleaving question is a good one to have ready: it
shows that the continuity condition in the theorem is not a technicality.
Next, what that statistic gives you beyond sufficiency.

### Completeness and the best unbiased estimator {#completeness video=why-tractable book=s-why-exponential-families-make-everything-else-tractable}

- In a full-rank family, $T$ is **complete**: $\mathbb{E}_\eta[g(T)] = 0$ for all $\eta$ forces $g(T) = 0$ almost surely
- **Proof idea:** split $g = g^+ - g^-$; equal expectations for all $\eta$ in an open set mean two measures share an MGF near 0, so $g^+ = g^-$
- **Lehmann-Scheffé:** an unbiased estimator that is a function of a complete sufficient $T$ is the unique minimum-variance unbiased estimator

> [!TIP] Full rank is what supplies the open set. The curved $N(\theta,\theta^2)$ lacks it, and completeness fails.

Note:
Completeness says no non-trivial function of T is unbiased for zero. The
proof reduces to MGF uniqueness: if the positive and negative parts of g
had equal weighted integrals for every eta in an open interval, two
measures would share an MGF near zero and so coincide. With completeness,
Lehmann-Scheffé turns any unbiased function of T into the best unbiased
estimator, with no further search. The open set is exactly what the
curved example lacked.

### Maximum likelihood is moment matching {#mle-moments book=d-maximum-likelihood-as-moment-matching}

$$\ell(\eta) = \eta \sum_{i=1}^n T(x_i) - nA(\eta) + \text{const}, \qquad \hat\eta \text{ solves } A'(\hat\eta) = \bar T$$

- $\ell$ is concave because $A$ is convex, so a maximiser is unique
- Normal with $T = (x, x^2)$: $\hat\mu = \bar x$, $\hat\sigma^2 = n^{-1}\sum(x_i-\bar x)^2$

> [!QUESTION] When does the MLE not exist?
> When $\bar T$ sits on the boundary of the convex hull of $T$'s support. Ten Bernoulli successes give $\bar T = 1$; separable data in logistic regression is the same failure.

Note:
The log-likelihood in the natural parameter is linear in the data minus n
times A. Setting its derivative to zero says: choose eta so that the model
mean of T equals the sample mean of T. Convexity of A makes the solution
unique when it exists. The existence question matters in practice. All
successes push the log odds to infinity, and the same thing happens in
logistic regression with perfectly separated classes, which is why
software reports coefficients growing without limit.

## Conjugacy and regression

### Conjugacy: Bayes' rule preserves the form {#conjugacy video=conjugacy book=s-why-exponential-families-make-everything-else-tractable}

```mermaid
flowchart LR
  P["Prior: exp of η·τ₀ − n₀A"] --> M((×))
  L["Likelihood: exp of η·T − nA"] --> M
  M --> Q["Posterior: exp of η·(τ₀ + T) − (n₀ + n)A"]
```

- The prior acts as $n_0$ pseudo-observations with mean $\tau_0/n_0$
- Posterior mean of $\mu = A'(\eta)$: $\dfrac{\tau_0 + n\bar T}{n_0 + n}$, a weighted average

Note:
Conjugacy is closure under multiplication. The likelihood of an
exponential family sample is an exponential of eta times T minus n A.
Choose a prior of the same shape, multiply, and the posterior has the same
shape with updated statistics. The Diaconis-Ylvisaker result sharpens
this: the posterior mean of the mean parameter is an exact weighted
average of the prior guess and the sample mean. Let's put numbers in.

### Worked example: a Poisson rate with a gamma prior {#conjugacy-example book=d-conjugate-priors-and-linear-posterior-means}

Gamma($\alpha$, $\beta$) prior on $\lambda$ gives $\tau_0 = \alpha$ and $n_0 = \beta$.

$$\mathbb{E}[\lambda \mid x_1,\dots,x_n] = \frac{\alpha + \sum x_i}{\beta + n}$$

- Prior $\alpha = 2$, $\beta = 1$: a prior mean of 2, worth one observation
- Data: $n = 10$ days, $\sum x_i = 30$ calls, $\bar x = 3$
- Posterior mean $= 32/11 \approx 2.91 = \tfrac{1}{11}(2) + \tfrac{10}{11}(3)$

> [!WARNING] The prior must be proper. Diaconis-Ylvisaker need $n_0 > 0$ and $\tau_0/n_0$ inside the convex support of $T$.

Note:
Here is the identity in use. A gamma prior with shape two and rate one
says "about two calls a day, with the weight of one day's data". Ten days
averaging three calls pull the posterior mean to thirty-two elevenths,
about two point nine one, and the slide shows it as an exact weighted
average. No posterior integral was computed. The warning matters: an
improper prior, such as a beta with a zero parameter, has nothing to
average over. Next, regression.

### Generalised linear models and the canonical link {#glm video=why-tractable book=s-why-exponential-families-make-everything-else-tractable}

```mermaid
flowchart LR
  X["Covariates x"] --> LP["Linear predictor xᵀβ"]
  LP -->|"canonical link: set equal"| E["Natural parameter η"]
  E -->|"A′"| MU["Mean of Y"]
```

- Bernoulli: canonical link is the log odds, giving **logistic regression**
- Poisson: canonical link is $\log\lambda$, giving **Poisson regression**
- With the canonical link in a full-rank family, the log-likelihood is concave in $\beta$

Note:
A generalised linear model links a linear predictor to the natural
parameter. The canonical choice sets them equal. Then the log-likelihood
inherits the concavity we saw on the moment-matching slide, now as a
function of the regression coefficients. That is why logistic and Poisson
regression are convex optimisation problems that converge reliably, rather
than general non-convex fits. Ask the room how often they have fitted one
of these without thinking about convergence.

### Why these families, out of all distributions? {#max-entropy book=d-divergence-and-maximum-entropy}

**Maximum entropy.** Among densities with $\mathbb{E}_q[T] = \mu$, entropy relative to $h$ is maximised uniquely by the exponential family member with $A'(\eta) = \mu$.

- Fix mean and variance on $\mathbb{R}$: the **normal**
- Fix the mean on $(0,\infty)$: the **exponential**
- Proof: $0 \le \mathrm{KL}(q \,\|\, p_\eta)$, and KL between members is a Bregman divergence of $A$

> [!KEY] The standard families are what you get when you fix a few moments and assume nothing else.

Note:
This slide answers the chapter's question directly: which distributions
keep appearing, and why those? Fix a handful of moments, assume nothing
else, and maximum entropy hands you an exponential family. The proof is
non-negativity of Kullback-Leibler divergence. For two Poissons with rates
two and three point five, the divergence formula in terms of A gives about
zero point three eight, which a direct sum confirms. Now the conditions,
and where they fail.

# Where the conditions bite

Note:
Every theorem today had conditions: fixed support, interior parameters,
full rank, a single component. This section shows the example that breaks
each one.

### Uniform(0, θ): a support that moves {#uniform-breaks video=uniform-breaks book=s-where-the-conditions-bite}

- Support $[0, \theta]$ changes with $\theta$, so no rearrangement gives the exponential form
- MLE is the sample maximum, $\hat\theta = X_{(n)}$

$$P\left(\theta - \hat\theta > \frac{y}{n}\right) = \left(1 - \frac{y}{n\theta}\right)^n \to e^{-y/\theta}$$

- $n(\theta - \hat\theta)$ converges to an **exponential**, not a normal
- The rate is $n$, not $\sqrt n$

> [!QUESTION] Is faster convergence a bad thing?
> It is a sign the regular theory does not apply. Normal-based intervals and Fisher information arguments give the wrong answer here.

Note:
The uniform on zero to theta is the counterexample to the whole apparatus.
Its members do not even share null sets, so no choice of h and T can
represent them. The maximum likelihood estimator is the sample maximum,
and the probability that it falls more than y over n short of theta is
every observation falling below that point, which tends to an exponential
tail. So the estimator converges at rate n, with a non-normal limit. The
standard asymptotic toolkit does not apply.

### Three more places the conditions bite {#conditions video=conditions book=s-where-the-conditions-bite}

- **Boundary:** all successes push $\hat p$ to 1 and $\eta \to \infty$; information and asymptotics degrade
- **Curvature:** only the score along the curve's tangent carries information
- **Mixtures:** a two-component normal mixture has no fixed-dimension sufficient statistic, so it is not exponential

> [!QUESTION] Can $A'(\eta) = \mathbb{E}[T]$ fail at a point of the natural parameter space?
> Yes, at a boundary point it contains. For the inverse Gaussian at $\eta_1 = 0$, the density is the Lévy law, which has infinite mean.

Note:
Three more failures, each matching a condition. The cumulant identities
need interior points, and a sample of all successes sits at the edge.
Curvature loses information, as Casella and Berger work through for the
normal with variance theta squared. Mixtures lose the reduction entirely.
The question shows the boundary failure in its sharpest form: a natural
parameter space that is not open, with a member at the edge whose mean is
infinite.

# Summary

Note:
Let's collect the template, the identities, and a guide to what the
template buys and when, then look ahead.

### Key ideas {#key-ideas video=where-next book=s-stepping-up}

- An exponential family is $h(x)\exp\{\eta T(x) - A(\eta)\}$; $A$ is fixed by normalisation
- $A' = \mathbb{E}[T]$ and $A'' = \operatorname{Var}(T)$: moments by differentiation
- Full rank lets $\eta$ fill an open set; curved families lose completeness and clean information
- Location-scale structure is separate, and it is why standardising works
- Fixed-dimension sufficiency, completeness, conjugacy, and concave GLMs all come from the form
- Moving supports, boundaries, and mixtures break it

Note:
If the audience keeps one slide, it is this one. The template is short,
and almost every convenience in the rest of the subject is one of its
consequences. The last line is as important as the others: the uniform,
the boundary, and mixtures are where the convenient theory stops, and
recognising them saves you from applying normal-theory answers where they
do not hold.

### Formulas to remember {#formulas book=s-cumulants-from-the-log-partition-function}

| Object | Formula |
|---|---|
| Canonical form | $h(x)\exp\{\eta T(x) - A(\eta)\}$ |
| Log-partition | $A(\eta) = \log\int h(x)e^{\eta T(x)}\,dx$ |
| Mean, variance | $A'(\eta) = \mathbb{E}[T]$, $A''(\eta) = \operatorname{Var}(T)$ |
| MLE | $A'(\hat\eta) = \bar T$ |
| Conjugate update | $(\tau_0, n_0) \to (\tau_0 + \sum T(x_i),\ n_0 + n)$ |
| KL divergence | $A(\eta_2) - A(\eta_1) - (\eta_2-\eta_1)A'(\eta_1)$ |

Note:
These six lines are the working core of the talk, with standardising from
the location-scale slide alongside. Notice how much of the table is A and
its derivatives: the moments, the maximum likelihood
equation, and the divergence are all statements about one convex
function. Next, a guide for deciding what the template gives you for a
particular model.

### What does the template buy for my model? {#which-tool book=s-where-the-conditions-bite}

```mermaid
flowchart TD
  S{Support depends on θ?} -->|Yes| U["Not exponential: expect rate-n, non-normal limits"]
  S -->|No| E{Log density splits as ηᵀT − A?}
  E -->|No| N["No fixed-dimension sufficient statistic"]
  E -->|Yes| F{Full rank?}
  F -->|Yes| Y["Complete T, unique MLE, conjugate prior, concave canonical GLM"]
  F -->|"No, curved"| C["Sufficiency kept; completeness and clean information lost"]
```

Note:
Use this as a checklist when you meet a new model. First ask whether the
support moves with the parameter; if it does, leave the regular theory
behind. Then try to write the log density in the template. If that fails,
there is no fixed-size summary. If it works, check full rank: a full
family gives you every convenience on the list, and a curved one keeps
sufficiency but loses completeness and the clean information identity.

### What comes next {#whats-next book=s-stepping-up}

- Every family here has $A(\eta)$ in closed form, which is what made differentiation free
- **Research tier:** heavy tails, mixtures, simulator-only models, and energy-based models whose $A(\eta)$ resists computation
- **Next chapter:** every family so far describes one variable alone; real questions involve several quantities at once

> [!QUESTION] What if $A$ has no closed form?
> Then the derivatives that were free become the hard part. Estimating the normalising constant is the central difficulty in energy-based models.

Note:
Two directions from here. The research tier asks what happens when the
assumption that made today easy, a closed-form log-partition function,
fails: the normalising constant of an energy-based model is exactly the A
we differentiated for free. And the next chapter, several variables at
once, moves from one variable to joint distributions, because real
questions rarely involve one quantity alone. Thank you; let's take
questions.
