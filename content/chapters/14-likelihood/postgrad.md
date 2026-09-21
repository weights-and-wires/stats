---
tier: postgrad
minutes: 25
sources:
  - "Casella & Berger §7.2, §10.1"
  - "Marden ch. 13–14"
questions:
  - q: "State the information equality and explain the one differentiation step that produces it."
    a: "The information equality says $-\\mathbb{E}[\\ell''(\\theta)] = \\mathbb{E}[(\\ell'(\\theta))^2] = I(\\theta)$. It follows from differentiating the identity $\\int f(x;\\theta)\\,dx = 1$ twice with respect to $\\theta$ and interchanging differentiation with integration each time. The first differentiation gives $\\mathbb{E}[\\ell'(\\theta)] = 0$; the second, applied to $f \\cdot \\ell'$ using the product rule, gives $\\mathbb{E}[\\ell''] + \\mathbb{E}[(\\ell')^2] = 0$, which rearranges into the stated equality."
  - q: "Why does identifiability matter for the Kullback-Leibler consistency argument, specifically?"
    a: "The argument shows that the population log-likelihood $\\mathbb{E}_{\\theta_0}[\\ln f(X;\\theta)]$ is maximised at $\\theta_0$ because $\\operatorname{KL}(f_{\\theta_0} \\| f_\\theta) \\ge 0$ with equality only when $f_\\theta = f_{\\theta_0}$. Identifiability is what turns that equality condition into $\\theta = \\theta_0$ specifically, rather than into some other, observationally equivalent parameter value. Without identifiability, the population objective has more than one maximiser, and the maximum likelihood estimator has no single point to converge to."
  - q: "In the Neyman-Scott problem, why does $\\hat\\sigma^2$ converge to $\\sigma^2/2$ rather than to $\\sigma^2$, and why does a bigger sample not fix it?"
    a: "The maximum likelihood estimator plugs in $\\hat\\mu_i = (X_{i1}+X_{i2})/2$ for each pair before estimating $\\sigma^2$, and estimating a mean from only two observations absorbs half of the pair's true variability into the fitted mean rather than leaving it in the residual $(X_{i1}-X_{i2})^2$. That loss is a fixed fraction, not a fixed amount, because a new incidental parameter $\\mu_i$ arrives with every new pair. Adding more pairs adds more nuisance parameters at the same rate, so the fraction lost never shrinks."
  - q: "Under model misspecification, why does the standard error computed from $1/(nI(\\hat\\theta))$ become wrong, and what replaces it?"
    a: "That formula assumes the information equality $-\\mathbb{E}[\\ell''] = \\mathbb{E}[(\\ell')^2]$, which holds only when the fitted model is the distribution actually generating the data. Under misspecification, $\\hat\\theta_n$ still converges to a well-defined limit $\\theta^\\star$, the Kullback-Leibler minimiser, but the two sides of the information equality diverge, so a standard error built from either one alone is wrong. The sandwich estimator $n^{-1}A^{-1}BA^{-1}$, with $A$ and $B$ estimated separately, replaces it and remains valid whether or not the model is correct."
---

The undergraduate tier asserted that the maximum likelihood estimator is
approximately normal for large $n$, with variance $1/(nI(\theta))$, and named
the uniform distribution as a case where the claim breaks. Neither the
asymptotic result nor the list of failure modes was derived. This tier proves
both, starting from an identity you can differentiate as many times as you
need: the density integrates to one for every value of $\theta$.

## What you already know

- The likelihood is $L(\theta \mid x) = \prod_i f(x_i;\theta)$ for an i.i.d.
  sample, and the score is $\ell'(\theta) = \partial \ell(\theta)/\partial\theta$.
- The maximum likelihood estimator $\hat\theta$ solves the score equation
  $\ell'(\theta) = 0$.
- Fisher information for one observation is $I(\theta) = -\mathbb{E}[\partial^2
  \ln f(X;\theta)/\partial\theta^2]$.
- $\sqrt n(\hat\theta-\theta) \xrightarrow{d} N(0, 1/I(\theta))$ was asserted
  under conditions not yet stated.
- The central limit theorem and Slutsky's theorem for sums of i.i.d. terms.

## The score identity

**Theorem.** Suppose the support of $f(x;\theta)$ does not depend on $\theta$
and differentiation under the integral sign is justified, which dominated
convergence with an integrable envelope is the standard sufficient condition
for. Then for a single observation $X \sim f(\cdot;\theta)$,

$$\mathbb{E}_\theta[\ell'(\theta;X)] = 0, \qquad \operatorname{Var}_\theta(\ell'(\theta;X)) = I(\theta) = -\mathbb{E}_\theta[\ell''(\theta;X)]$$

The one step that carries the proof: differentiate the identity $\int
f(x;\theta)\,dx = 1$ with respect to $\theta$, and interchange differentiation
with integration.

$$0 = \frac{\partial}{\partial\theta}\int f(x;\theta)\,dx = \int \frac{\partial f(x;\theta)}{\partial\theta}\,dx = \int \frac{\partial \ln f(x;\theta)}{\partial\theta} f(x;\theta)\,dx = \mathbb{E}_\theta[\ell'(\theta;X)]$$

using $\partial f/\partial\theta = f \cdot \partial \ln f/\partial\theta$.
Differentiating the same identity again, applying the product rule to
$f \cdot \ell'$, gives $\mathbb{E}[\ell''] + \mathbb{E}[(\ell')^2] = 0$, which
rearranges to the **information equality**
$-\mathbb{E}[\ell''] = \mathbb{E}[(\ell')^2] = \operatorname{Var}(\ell')$,
since $\mathbb{E}[\ell'] = 0$. See Casella and Berger §7.3 for the full
interchange argument.

## Consistency by a Kullback-Leibler argument

**Theorem.** Under identifiability of $\{f(\cdot;\theta) : \theta \in
\Theta\}$ and enough regularity for a uniform law of large numbers to hold,
the maximum likelihood estimator $\hat\theta_n$ converges in probability to
the true parameter $\theta_0$.

The one step that carries the proof: by the law of large numbers,
$n^{-1}\ell_n(\theta) \to \mathbb{E}_{\theta_0}[\ln f(X;\theta)]$ for every
$\theta$. This limit is maximised at $\theta = \theta_0$, because

$$\mathbb{E}_{\theta_0}[\ln f(X;\theta_0)] - \mathbb{E}_{\theta_0}[\ln f(X;\theta)] = \operatorname{KL}(f_{\theta_0} \,\|\, f_\theta) \ge 0$$

with equality only when $f_\theta = f_{\theta_0}$, which identifiability rules
out for $\theta \ne \theta_0$. The population objective the sample
log-likelihood converges to therefore has a unique maximum at the truth, and
under regularity that lets convergence of the objective transfer to
convergence of its maximiser, $\hat\theta_n \xrightarrow{p} \theta_0$. See
Marden §13.2 for the uniform convergence step that licenses that transfer.

## Asymptotic normality by a Taylor expansion

**Theorem.** Suppose $\theta_0$ is an interior point of $\Theta$, $\ell$ is
three-times differentiable with a third derivative dominated by an integrable
function near $\theta_0$, and $0 < I(\theta_0) < \infty$. Then

$$\sqrt n (\hat\theta_n - \theta_0) \xrightarrow{d} N\!\left(0, \frac{1}{I(\theta_0)}\right)$$

The one step that carries the proof: Taylor-expand the score equation
$0 = \ell_n'(\hat\theta_n)$ around $\theta_0$,

$$0 = \ell_n'(\theta_0) + (\hat\theta_n - \theta_0)\ell_n''(\theta_0) + o_p(\hat\theta_n - \theta_0)$$

Rearranging and multiplying by $\sqrt n$,

$$\sqrt n(\hat\theta_n - \theta_0) = \frac{n^{-1/2}\ell_n'(\theta_0)}{-n^{-1}\ell_n''(\theta_0)} + o_p(1)$$

The numerator is $n^{-1/2}$ times a sum of $n$ i.i.d. mean-zero terms with
variance $I(\theta_0)$, so it converges in distribution to $N(0, I(\theta_0))$
by the central limit theorem. The denominator converges in probability to
$I(\theta_0)$ by the law of large numbers and the information equality.
Slutsky's theorem combines the two into the stated limit. See Casella and
Berger §10.1 for the full argument, including the $o_p$ remainder.

Each condition earns its place. The interior point gives the Taylor expansion
room to run in both directions; a truth sitting on a boundary has no such
neighbourhood. The dominated third derivative justifies discarding the $o_p$
remainder and the earlier interchange of derivative and expectation. A finite,
positive $I(\theta_0)$ keeps the denominator from vanishing or exploding,
which is what gives the limit a non-degenerate scale.

## Where the conditions bite

**Boundary parameters.** For $X_1,\dots,X_n \sim \text{Uniform}(0,\theta)$,
the maximum likelihood estimator $\hat\theta = X_{(n)}$ sits at a boundary of
the support, not an interior stationary point, so the Taylor expansion above
has no room to run. The exact limiting behaviour is

$$n(\theta - X_{(n)}) \xrightarrow{d} \text{Exponential}(\text{mean } \theta)$$

a rate of $n$ rather than $\sqrt n$, and a limit that is not normal at all.
The uniform case fails the support condition specifically, and the failure
changes both the rate and the shape of the limit, not merely the constant in
front of it.

**Non-identifiable models.** If $\theta_1 \ne \theta_2$ but $f_{\theta_1} =
f_{\theta_2}$, the Kullback-Leibler argument above has two minimisers rather
than one, and the score equation cannot distinguish them. The two-component
mixture from the sampling chapter is the standard example, and the Fisher
information matrix is singular in the unidentifiable direction.

**A parameter count that grows with the sample.** Neyman and Scott's classic
example takes pairs $(X_{i1}, X_{i2}) \sim N(\mu_i, \sigma^2)$ for $i =
1,\dots,n$, with $n$ incidental means $\mu_i$ and one structural variance
$\sigma^2$ shared across pairs. Maximising jointly gives $\hat\mu_i =
(X_{i1}+X_{i2})/2$ and

$$\hat\sigma^2 = \frac{1}{4n}\sum_{i=1}^n (X_{i1}-X_{i2})^2$$

Since $X_{i1}-X_{i2} \sim N(0, 2\sigma^2)$ for each pair, $\mathbb{E}[\hat\sigma^2]
= \sigma^2/2$: the estimator converges to half the true variance, however
large $n$ grows. A count of nuisance parameters growing at the same rate as
the sample size breaks consistency outright, not merely efficiency.

**Misspecification.** If the true distribution $P$ is not any $P_\theta$ in
your model, $\hat\theta_n$ converges instead to the $\theta^\star$ minimising
$\operatorname{KL}(P \,\|\, P_\theta)$, a well-defined but different target.
The asymptotic variance $1/I(\theta^\star)$ computed from the model's own
information is then wrong, because it assumes the model is correct; the fix
is the sandwich variance $n^{-1}A^{-1}BA^{-1}$, with $A = -\mathbb{E}[\ell'']$
and $B = \operatorname{Var}(\ell')$ evaluated at $\theta^\star$, which no
longer requires $A = B$.

## Stepping up

This tier assumed a fixed, finite-dimensional $\theta$ and let $n$ grow
without bound. Research statistics increasingly asks what happens when the
number of parameters grows alongside the sample: the Neyman-Scott failure is a
mild case of a phenomenon that dominates high-dimensional regression and
classification, where the classical formulas for bias and variance stop
holding even approximately. It also follows the score and the log-likelihood
into settings where the full likelihood is not tractable or belongs to a
different discipline's vocabulary altogether: the next-token cross-entropy
loss behind autoregressive language models is a log-likelihood in exactly this
chapter's sense.
