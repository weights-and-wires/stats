---
tier: postgrad
minutes: 25
sources:
  - "Casella & Berger §3.4"
  - "Marden ch. 12"
questions:
  - q: "State the exponential dispersion family form and identify $a(\\phi)$ and $V(\\mu)$ for the Poisson case."
    a: "The family is $f(y\\mid\\theta,\\phi) = \\exp\\{(y\\theta - b(\\theta))/a(\\phi) + c(y,\\phi)\\}$. For Poisson($\\mu$), $\\theta = \\ln\\mu$, $b(\\theta) = e^\\theta = \\mu$, $a(\\phi) = 1$, and the variance function is $V(\\mu) = \\mu$, matching $\\operatorname{Var}(Y) = \\mu$ directly since $a(\\phi)V(\\mu) = 1 \\cdot \\mu$."
  - q: "Why doesn't concavity of the log-likelihood guarantee that the maximum likelihood estimator exists?"
    a: "Concavity says that if a stationary point of the score exists, it is the unique global maximum; it says nothing about whether the score has a zero at all. Under complete separation the log-likelihood keeps increasing without bound as $\\|\\boldsymbol\\beta\\|\\to\\infty$ along the separating direction, so the supremum is approached only in the limit and no finite $\\boldsymbol\\beta$ attains it, even though the function is concave everywhere."
  - q: "Explain why Fisher scoring and Newton's method coincide for a canonical link but not in general."
    a: "Under a canonical link the Hessian of the log-likelihood is $-X^\\top WX/a(\\phi)$ with $W$ built from $b''(\\eta_i)$, which depends on $\\boldsymbol\\beta$ only through $\\eta_i$ and not on the observed $y_i$, so the Hessian already equals its own expectation. For a non-canonical link the Hessian gains a term proportional to $y_i - \\mu_i$, which has expectation zero but is not identically zero for the data at hand, so the observed information used by Newton's method differs from the expected information used by Fisher scoring."
  - q: "What does the deviance difference between two nested generalised linear models estimate asymptotically, and under what conditions?"
    a: "The deviance difference equals $2[\\ell(\\hat{\\boldsymbol\\beta}_1) - \\ell(\\hat{\\boldsymbol\\beta}_0)]$ exactly, which is the likelihood ratio statistic for testing the smaller model against the larger one. Under standard regularity conditions, with the smaller model correctly nested inside the larger one, both fitted by maximum likelihood, and the sample size large relative to a fixed number of parameters, it converges in distribution to $\\chi^2_k$, where $k$ is the difference in the number of parameters between the two models."
---

The undergraduate tier built logistic and Poisson regression as two separate
stories that happened to share a score equation. This tier gives the reason
they share it: both are instances of one exponential dispersion family, and
every property proved for that family, the shape of the score, the concavity
of the log-likelihood, the asymptotic distribution of the maximum likelihood
estimator, applies to any member of it at once. The unification also exposes
where the undergraduate tier's informal claims need conditions attached: the
log-likelihood being concave is not the same statement as its maximum
existing, and the two come apart exactly where practice runs into
separation.

## What you already know

- A generalised linear model is a random component from a distribution
  family, a linear predictor $\eta = \mathbf{x}^\top\boldsymbol\beta$, and a
  link $g$ with $g(\mu) = \eta$.
- Logistic and Poisson regression share the score $U(\boldsymbol\beta) =
  X^\top(\mathbf{y}-\boldsymbol\mu)$ under their canonical links.
- The maximum likelihood estimator solves $U(\boldsymbol\beta) = \mathbf{0}$,
  found in practice by iteratively reweighted least squares.
- Fisher information $I(\theta) = -\mathbb{E}[\partial^2\ell/\partial\theta^2]$
  measures the curvature of the log-likelihood at its maximum.
- $\hat\theta \xrightarrow{d} N(\theta, I(\theta)^{-1})$ under standard
  regularity conditions, for a maximum likelihood estimator based on $n$
  independent observations as $n \to \infty$.

## The exponential dispersion family

A response $Y$ belongs to an **exponential dispersion family** if its
density or mass function has the form

$$f(y \mid \theta, \phi) = \exp\left\{\frac{y\theta - b(\theta)}{a(\phi)} + c(y,\phi)\right\}$$

for functions $a$, $b$, $c$, a **natural parameter** $\theta$, and a
**dispersion parameter** $\phi$. Differentiating the identity $\int f(y\mid
\theta,\phi)\,dy = 1$ twice with respect to $\theta$ gives $\mathbb{E}[Y] =
b'(\theta)$ and $\operatorname{Var}(Y) = b''(\theta)a(\phi)$, the derivation
pointed to in Casella & Berger §3.4. Writing $\mu = b'(\theta)$ and inverting
to get $\theta(\mu)$ defines the **variance function** $V(\mu) =
b''(\theta(\mu))$, and the mean-variance relationship every generalised
linear model inherits from its family:

$$\operatorname{Var}(Y) = a(\phi)V(\mu)$$

Bernoulli has $V(\mu) = \mu(1-\mu)$ and $a(\phi) = 1$; Poisson has $V(\mu) =
\mu$ and $a(\phi)=1$; Gaussian has $V(\mu) = 1$ and $a(\phi) = \sigma^2$,
recovering the constant-variance linear model as the case where the
mean-variance relationship is flat. The **canonical link** is the choice $g =
(b')^{-1}$, so that $\eta = \theta$: the linear predictor and the natural
parameter coincide.

## Canonical links, concavity, and a unique maximum

**Theorem.** Under the canonical link, the log-likelihood

$$\ell(\boldsymbol\beta) = \sum_{i=1}^n \frac{y_i\eta_i - b(\eta_i)}{a(\phi)} + c(y_i,\phi), \qquad \eta_i = \mathbf{x}_i^\top\boldsymbol\beta$$

is concave in $\boldsymbol\beta$, and strictly concave whenever $X$ has full
column rank and $b''(\eta_i) > 0$ for every $i$.

The one step that carries the proof: the Hessian is
$\partial^2\ell/\partial\boldsymbol\beta\partial\boldsymbol\beta^\top =
-X^\top W X / a(\phi)$, where $W = \operatorname{diag}(b''(\eta_i))$, and
$b''$ is a variance and therefore non-negative, making $-X^\top W X$
negative semi-definite for any $X$ and strictly negative definite when $X$
has full column rank and every $b''(\eta_i) > 0$. Concavity means a
stationary point of the score, if one exists, is the global maximum; it says
nothing about whether a stationary point exists at all. Marden ch. 12 works
through the full argument, including the boundary cases where
$b''(\eta_i) \to 0$.

## Fisher scoring equals iteratively reweighted least squares

Fisher scoring replaces the observed information in Newton's method with the
expected information, $\boldsymbol\beta^{(t+1)} = \boldsymbol\beta^{(t)} +
I(\boldsymbol\beta^{(t)})^{-1}U(\boldsymbol\beta^{(t)})$, where
$I(\boldsymbol\beta) = \mathbb{E}[-\partial^2\ell/\partial\boldsymbol\beta
\partial\boldsymbol\beta^\top]$. Under a canonical link, the Hessian computed
above, $-X^\top WX/a(\phi)$, does not involve $y$ at all, only
$\boldsymbol\beta$ through $\eta_i$, so it already equals its own
expectation: observed and expected information coincide. Fisher scoring and
Newton's method are therefore the identical algorithm, and both equal the
reweighted least squares iteration from the undergraduate tier, with $W$
built from the variance function $V(\mu_i)$ rather than derived separately.
For a non-canonical link the Hessian picks up a term involving
$y_i - \mu_i$, whose expectation is zero but which does not vanish
observation by observation, so Newton's method and Fisher scoring differ,
and most software fits every generalised linear model by Fisher scoring for
this reason.

## Asymptotic inference: Wald, score, and likelihood ratio

Under standard regularity conditions, as the Fisher information accumulates,
$\hat{\boldsymbol\beta} \xrightarrow{d} N(\boldsymbol\beta,
I(\boldsymbol\beta)^{-1})$. Three tests of $H_0: \boldsymbol\beta =
\boldsymbol\beta_0$ follow from this one limit, and they use the likelihood
in three different ways:

- The **Wald** statistic, $(\hat{\boldsymbol\beta}-\boldsymbol\beta_0)^\top
  I(\hat{\boldsymbol\beta})(\hat{\boldsymbol\beta}-\boldsymbol\beta_0)$,
  needs only the unrestricted estimate and its information.
- The **score** statistic, $U(\boldsymbol\beta_0)^\top
  I(\boldsymbol\beta_0)^{-1}U(\boldsymbol\beta_0)$, needs no fitting under
  the alternative at all, only the score evaluated at $\boldsymbol\beta_0$.
- The **likelihood ratio** statistic, $2[\ell(\hat{\boldsymbol\beta}) -
  \ell(\boldsymbol\beta_0)]$, compares the two log-likelihoods directly.

All three converge to $\chi^2_p$ under $H_0$, for $p$ the number of
constraints, and they typically agree closely except in small samples or
near a boundary such as separation. The likelihood ratio version links
directly to the deviance from the undergraduate tier: the difference in
deviance between two nested models is exactly
$2[\ell(\hat{\boldsymbol\beta}_1)-\ell(\hat{\boldsymbol\beta}_0)]$, so the
deviance difference *is* the likelihood ratio statistic, and comparing it to
$\chi^2$ on the difference in parameter counts is the standard
analysis-of-deviance test.

## Separation and Firth's correction

In logistic regression, **complete separation** occurs when some direction
$\mathbf{v}$ has $\mathbf{x}_i^\top\mathbf{v} > 0$ for every $y_i = 1$ and
$\mathbf{x}_i^\top\mathbf{v} < 0$ for every $y_i = 0$: a hyperplane perfectly
sorts the two classes. Along that direction, every term in the
log-likelihood keeps improving as $\|\boldsymbol\beta\| \to \infty$, because
each fitted probability can be pushed arbitrarily close to the observed
$y_i$. The log-likelihood is still concave by the theorem above, but it has
no finite maximiser: existence fails even though uniqueness would hold if a
maximiser existed. Small samples and a large number of predictors relative
to observations make separation, or the milder quasi-complete separation,
common in practice, and the symptom is a fitting routine that reports
enormous coefficients and standard errors, or that fails to converge.

Firth's (1993) correction repairs this by penalising the score with a term
built from the Fisher information, $U^\star(\boldsymbol\beta) =
U(\boldsymbol\beta) + \tfrac{1}{2}(\partial \log\det
I(\boldsymbol\beta)/\partial\boldsymbol\beta)$, equivalent to maximising the
likelihood times a Jeffreys prior. The penalty shrinks estimates away from
infinity and guarantees a finite maximiser always exists, at the cost of a
small bias toward zero in cases where separation was never a problem.

## Quasi-likelihood and generalised estimating equations

Quasi-likelihood drops the assumption of a full distribution and specifies
only the first two moments, $\mathbb{E}[Y_i] = \mu_i$ and
$\operatorname{Var}(Y_i) = \phi V(\mu_i)$, then estimates $\boldsymbol\beta$
by solving $D^\top\operatorname{diag}\{V(\mu_i)\}^{-1}(\mathbf{y}-\boldsymbol\mu) = \mathbf{0}$,
with $D = \partial\boldsymbol\mu/\partial\boldsymbol\beta^\top$. This is the
score a full likelihood would have produced, reducing to
$X^\top(\mathbf{y}-\boldsymbol\mu)$ under the canonical link, and $\phi$
cancels from it, so it need not be known in advance. **Generalised estimating equations** extend
this to correlated or clustered responses by specifying a working
correlation matrix for observations within a cluster; the resulting
estimator of $\boldsymbol\beta$ stays consistent even when that working
correlation is wrong, provided the mean model $g(\mu_i)=\eta_i$ is correctly
specified, because the estimating equation is unbiased regardless of the
correlation structure plugged into it. Both methods buy valid inference on
the mean without committing to a likelihood that fully determines the tails
of the response's distribution.

## Where the conditions bite

**Concavity guarantees uniqueness, not existence.** Separation is a design
condition on the data, entirely compatible with a globally concave
log-likelihood that has no maximum to find. Treating a fitting failure as
evidence something is implemented incorrectly, rather than as a property of
the data, is the most common misreading of this result.

**The Fisher scoring and Newton's method equivalence needs the canonical
link.** Fit a probit model, or a Poisson model with an identity link, and
the two algorithms genuinely differ, and a package's default choice of one
over the other is a modelling decision worth knowing about rather than an
implementation detail.

**The chi-square limits need fixed $p$ and growing $n$.** Wald, score, and
likelihood ratio all rely on the same asymptotic regime as ordinary maximum
likelihood theory: the number of parameters fixed while the sample size
grows without bound. Growing the number of predictors alongside the sample
size breaks the approximation, sometimes badly, well before $p$ approaches
$n$.

**Quasi-likelihood needs the mean model right.** The method buys robustness
to the variance assumption, not to the mean function. A misspecified link or
an omitted predictor biases $\hat{\boldsymbol\beta}$ in exactly the way it
would under full maximum likelihood, and no amount of correct variance
modelling repairs it.

## Stepping up

This tier's asymptotics assume the number of parameters $p$ stays fixed
while $n$ grows. The research tier asks what survives when $p$ grows
alongside $n$: in that regime the maximum likelihood estimator for logistic
regression is provably biased even at the estimator's own probability limit,
and the classical $\chi^2$ approximations for the tests above no longer
hold, with an exact replacement theory built instead from the geometry of
high-dimensional random designs. It also follows the exponential family into
machine learning, where a network's softmax output layer is a multinomial
logistic regression fitted by the same maximum likelihood principle, and
asks why that fit produces probabilities that are not calibrated.
