---
tier: postgrad
minutes: 25
sources:
  - "Casella & Berger §7.2.3, §7.3.4"
  - "Marden §11.6, ch. 20"
questions:
  - q: "Prove that a unique Bayes estimator is admissible."
    a: "Suppose $\\delta$ is the unique minimiser of the Bayes risk $r(\\pi,\\delta) = \\int R(\\theta,\\delta)\\,\\pi(d\\theta)$ and $\\delta'$ dominates $\\delta$, meaning $R(\\theta,\\delta') \\le R(\\theta,\\delta)$ for every $\\theta$ with strict inequality somewhere. Integrating the dominance inequality against $\\pi$ gives $r(\\pi,\\delta') \\le r(\\pi,\\delta)$. Since $\\delta$ uniquely minimises Bayes risk, $r(\\pi,\\delta') \\ge r(\\pi,\\delta)$ too, forcing $r(\\pi,\\delta') = r(\\pi,\\delta)$, so $\\delta'$ is also Bayes. Uniqueness then forces $\\delta' = \\delta$ almost everywhere, contradicting strict domination somewhere unless that somewhere has $\\pi$-measure zero and the risk functions are continuous, which rules out genuine dominance. Hence no such $\\delta'$ exists, and $\\delta$ is admissible."
  - q: "State the James-Stein result and explain, beyond 'it shrinks', why the dimension-three threshold is exactly where domination starts."
    a: "For $X \\sim N_p(\\theta, I)$ with $p \\ge 3$, the estimator $\\delta_{JS}(X) = \\left(1 - \\frac{p-2}{\\lVert X \\rVert^2}\\right)X$ has risk $\\mathbb{E}\\lVert \\delta_{JS} - \\theta\\rVert^2 = p - (p-2)^2\\,\\mathbb{E}[1/\\lVert X\\rVert^2] < p$ for every $\\theta$, strictly beating the MLE's constant risk of $p$. Writing $\\delta_{JS} = X + g(X)$ with $g(x) = -(p-2)x/\\lVert x\\rVert^2$, Stein's identity gives $\\nabla\\cdot g(x) = -(p-2)^2/\\lVert x\\rVert^2$, which produces the risk formula directly. Two separate conditions both reduce to $p > 2$: the divergence $\\nabla\\cdot(x/\\lVert x\\rVert^2) = (p-2)/\\lVert x\\rVert^2$ only carries the sign needed for a reduction once $p>2$, and $\\mathbb{E}[1/\\lVert X\\rVert^2]$ is only finite once $p>2$, since $1/\\lVert x\\rVert^2$ is not integrable near the origin in one or two dimensions. Both conditions are the same inequality, so the phenomenon begins exactly at three dimensions rather than at an unrelated cutoff."
  - q: "State the Bernstein-von Mises theorem and name one setting where it fails even though the posterior is consistent."
    a: "Under a regular parametric model with a prior whose density is positive and continuous at the true value $\\theta_0$, the posterior distribution of $\\sqrt{n}(\\theta - \\hat\\theta_n)$ converges in total variation, in $P_{\\theta_0}$-probability, to $N(0, I(\\theta_0)^{-1})$, the same limit as the sampling distribution of the MLE. It fails in nonparametric and many semiparametric models: the posterior can concentrate at the right rate around the true infinite-dimensional parameter, yet the shape of the posterior around a finite-dimensional functional of interest does not converge to the efficient normal limit, so Bayesian credible sets can have the wrong asymptotic coverage even though the posterior is consistent."
  - q: "Why does using Jeffreys' prior for a multivariate normal mean give an inadmissible Bayes rule?"
    a: "Jeffreys' prior for the mean of a multivariate normal with known covariance is flat, $\\pi(\\theta) \\propto 1$ on $\\mathbb{R}^p$, because the Fisher information does not depend on $\\theta$. The resulting posterior mean equals the MLE, the sample mean. Under squared error loss in $p \\ge 3$ dimensions, the sample mean is exactly the estimator the James-Stein result shows is dominated by a shrinkage estimator. A prior built to be 'objective' by a reparameterisation-invariance argument does not automatically produce a decision rule that is good in the frequentist risk sense."
---

The undergraduate tier built the posterior from a prior and a likelihood and
reported the mean, median, or mode as a point estimate, without asking what
makes any one of those choices the right one, or in what sense a Bayes
estimator is a good estimator by frequentist lights as well as Bayesian ones.
This tier answers both questions from decision theory, and the same framework
explains a result that looks unrelated at first: the ordinary sample mean,
the most natural estimator there is, turns out to be inadmissible once you
are estimating three or more parameters at once.

## What you already know

- A loss function $L(\theta, a)$ scores the cost of reporting $a$ when the
  truth is $\theta$, and the risk of an estimator $\delta$ is
  $R(\theta,\delta) = \mathbb{E}_\theta[L(\theta,\delta(X))]$.
- The posterior mean minimises posterior expected squared error, the
  posterior median minimises posterior expected absolute error, and the
  posterior mode minimises posterior expected 0-1 loss.
- $\text{Beta}(a,b)$ has mean $a/(a+b)$, and the beta-binomial and
  normal-normal posteriors are exact.
- An estimator $\delta$ is unbiased if $\mathbb{E}_\theta[\delta(X)] = \theta$
  for every $\theta$.

## Bayes estimators and Bayes risk

Fix a prior $\pi$ on $\Theta$ and a loss function $L$. The **Bayes risk** of
an estimator $\delta$ is the risk averaged over the prior:

$$r(\pi,\delta) = \int_\Theta R(\theta,\delta)\,\pi(d\theta) = \mathbb{E}_\pi\big[\mathbb{E}_\theta[L(\theta,\delta(X))]\big]$$

Fubini's theorem lets you swap the order of integration, so $r(\pi,\delta)$
also equals $\mathbb{E}_X\big[\mathbb{E}[L(\theta,\delta(X)) \mid X]\big]$, the
average over $X$ of the **posterior expected loss**. Minimising the outer
expectation is achieved by minimising the inner one for (almost) every $x$:
the **Bayes estimator** $\delta^\pi$ is defined pointwise by

$$\delta^\pi(x) = \operatorname*{arg\,min}_a\, \mathbb{E}[L(\theta,a) \mid X=x]$$

This is exactly why the undergraduate tier's three point estimates are Bayes
estimators for three different losses: squared error gives the posterior
mean, absolute error gives the median, and 0-1 loss gives the mode. The
correspondence between loss and posterior summary is not a list of separate
facts; it is one theorem specialised three ways.

## Admissibility and the uniqueness argument

An estimator $\delta$ is **admissible** if no other estimator $\delta'$
satisfies $R(\theta,\delta') \le R(\theta,\delta)$ for every $\theta$ with
strict inequality for at least one $\theta$. Admissibility is a minimal
requirement: an inadmissible estimator can be replaced by another that is
never worse and sometimes strictly better.

**Theorem.** If $\delta^\pi$ is the unique Bayes estimator for some prior
$\pi$, then $\delta^\pi$ is admissible.

The proof is the uniqueness argument sketched in the first check-yourself
question: a dominating estimator would have to match $\delta^\pi$'s Bayes
risk, forcing it to equal $\delta^\pi$ by uniqueness, which contradicts strict
domination. The converse direction, that every admissible estimator is a
Bayes estimator or a limit of Bayes estimators for some (possibly improper)
prior, is the **complete class theorem**, due to Wald. It says the search for
good frequentist estimators can be restricted, without loss, to the Bayes
estimators across all priors — a striking convergence of the two philosophies
at the level of which estimators are worth considering at all, even for
someone who does not believe in the prior as a description of belief.

## The Stein phenomenon

Let $X \sim N_p(\theta, I)$, a single observation of a $p$-dimensional normal
mean with known identity covariance, standing in for $p$ independent
estimation problems bundled together. The MLE is $\hat\theta = X$, unbiased,
with constant risk $R(\theta,\hat\theta) = \mathbb{E}\lVert X-\theta\rVert^2 = p$
under squared error loss.

**Theorem (James and Stein, 1961).** For $p \ge 3$, the estimator

$$\delta_{JS}(X) = \left(1 - \frac{p-2}{\lVert X\rVert^2}\right)X$$

satisfies $R(\theta,\delta_{JS}) < p$ for every $\theta \in \mathbb{R}^p$, so
$\hat\theta = X$ is inadmissible.

The one step that carries the proof is **Stein's identity**: for a weakly
differentiable $g:\mathbb{R}^p \to \mathbb{R}^p$ with $\mathbb{E}\lVert\nabla\cdot g(X)\rVert < \infty$,
$\mathbb{E}[(X-\theta)^\top g(X)] = \mathbb{E}[\nabla\cdot g(X)]$. Write
$\delta_{JS}(X) = X + g(X)$ with $g(x) = -(p-2)x/\lVert x\rVert^2$. A direct
calculation gives $\nabla\cdot g(x) = -(p-2)^2/\lVert x\rVert^2$, and expanding
$\mathbb{E}\lVert\delta_{JS}-\theta\rVert^2 = \mathbb{E}\lVert X-\theta\rVert^2 + 2\mathbb{E}[(X-\theta)^\top g(X)] + \mathbb{E}\lVert g(X)\rVert^2$
with that identity produces the exact risk formula above. Two separate
conditions both collapse to the same inequality, $p > 2$: the divergence
$\nabla\cdot(x/\lVert x\rVert^2) = (p-2)/\lVert x\rVert^2$ only carries the
sign that reduces risk once $p$ exceeds 2, and $\mathbb{E}[1/\lVert X\rVert^2]$
is only finite once $p$ exceeds 2, because $1/\lVert x\rVert^2$ fails to be
integrable near the origin in one or two dimensions. That sign condition, not
an appeal to "shrinking helps," is why the threshold sits at three dimensions
and not at some other number: below it, the same construction has no
correction term with a usable sign, or none with a finite one.

**Why shrinkage pays.** The estimator $\delta_{JS}$ can be derived as an
empirical Bayes rule: if you imagine each coordinate $\theta_i \sim N(0,\tau^2)$
independently, the true Bayes posterior mean shrinks $X_i$ by a factor
$\tau^2/(\tau^2+1)$. Marginally, $X \sim N(0,(\tau^2+1)I)$, so
$\lVert X\rVert^2/(\tau^2+1) \sim \chi^2_p$, and since
$\mathbb{E}[1/\chi^2_p] = 1/(p-2)$ for $p>2$, the statistic
$(p-2)/\lVert X\rVert^2$ is an unbiased estimator of $1/(\tau^2+1)$. Plugging
that estimate into the Bayes shrinkage factor $1 - 1/(\tau^2+1)$ recovers
$\delta_{JS}$ exactly, without ever assuming the $\theta_i$ really came from
that prior. The gain is a genuine frequentist fact for every fixed $\theta$:
pooling the $p$ coordinates to estimate one shared shrinkage factor from
$\lVert X\rVert^2$ trades a small amount of bias in each coordinate for a
variance reduction that, from three dimensions on, more than pays for
itself.

**Empirical Bayes.** The move generalised: estimate the hyperparameters of a
prior from the marginal distribution of the data, then apply the Bayes rule
for that estimated prior as if it were known. This underlies both
James-Stein shrinkage and the two-group model behind the false discovery
rate, where a mixture of a null and non-null component is estimated from
thousands of simultaneous test statistics and used to shrink or threshold
each one.

## Bernstein-von Mises

**Theorem (informal).** Under a regular parametric model — smooth, finite
dimensional, identifiable, with a prior whose density is positive and
continuous at the true $\theta_0$ — the posterior distribution of
$\sqrt n(\theta-\hat\theta_n)$ given the data converges, in total variation
and in $P_{\theta_0}$-probability, to $N(0, I(\theta_0)^{-1})$.

The one step that carries the result is a Laplace approximation of the
posterior around its mode: the log-likelihood is well approximated by its
quadratic Taylor expansion at $\hat\theta_n$ once $n$ is large, and that
quadratic is exactly the log-density of a normal centred at $\hat\theta_n$
with covariance $I(\theta_0)^{-1}/n$, the same asymptotic distribution the
MLE has. The prior contributes only through requiring positive density at
$\theta_0$, which is why it disappears from the limit.

The consequence is that, asymptotically and in regular models, a credible
interval and a confidence interval report the same set, computed from
different justifications. This is the frequentist-Bayesian agreement that
resolves the tension the chapter opened with, but only in the large-sample,
regular case.

## Objective priors and Jeffreys' prior

An **objective** or **reference** prior aims to let the data dominate,
without injecting a specific analyst's belief. **Jeffreys' prior**,

$$\pi_J(\theta) \propto \sqrt{\det I(\theta)}$$

is derived from the Fisher information and has the property of being
**invariant to reparameterisation**: if $\phi = h(\theta)$ for a smooth
bijection $h$, the Jeffreys prior computed directly in $\phi$ equals the
Jeffreys prior for $\theta$ transformed by the usual change-of-variables
Jacobian, because $\det I(\phi)$ transforms as the square of that Jacobian,
matching exactly what a density transformation requires. No arbitrary choice
of parameterisation is privileged.

Reference priors, due to Bernardo and developed further by Berger and Sun,
generalise this to models with nuisance parameters by maximising the
expected information the data contribute about the parameter of interest,
treating the nuisance parameters asymptotically. They coincide with Jeffreys'
prior in the single-parameter case and can differ from it once nuisance
parameters are present.

## Where the conditions bite

**"Objective" does not mean "good under squared error."** Jeffreys' prior for
a $p$-dimensional normal mean with known covariance is flat, because the
Fisher information matrix does not depend on $\theta$. The resulting Bayes
estimator under squared error is the posterior mean, which equals the sample
mean, exactly the estimator the Stein phenomenon shows is inadmissible once
$p \ge 3$. Choosing a prior on grounds of invariance says nothing about the
frequentist risk of the resulting rule, and the two criteria can point in
opposite directions.

**Bernstein-von Mises needs regularity that infinite-dimensional models do
not have.** In nonparametric and many semiparametric models, the posterior
can be consistent — concentrating on shrinking neighbourhoods of the truth —
while a finite-dimensional functional of interest still has a posterior shape
that does not converge to the efficient normal limit. Credible intervals built
from such a posterior need not have the right frequentist coverage even
asymptotically, and checking Bernstein-von Mises has to be done model by
model rather than assumed from consistency alone.

**Uniqueness is doing real work in the admissibility theorem.** A Bayes
estimator that is not unique need not be admissible; there can be another
Bayes estimator for the same prior with identical Bayes risk but strictly
smaller risk at some individual $\theta$, tied only in the average. The
theorem as stated requires the minimiser to be the only minimiser.

## Stepping up

This tier treated $\{P_\theta\}$, the prior, and the likelihood as given and
asked what estimator that combination recommends. In research, none of those
three is handed to you: the posterior for a realistic model rarely has a
closed form and has to be approximated by simulation, in a way that can fail
silently, and the likelihood itself is often wrong, which breaks ordinary
Bayes in specific, documented ways. The research tier follows Bayesian
computation into the regime where exact posteriors are unavailable, replaces
the likelihood with a general loss when the model is misspecified, and
follows the same posterior-as-updated-belief idea into current machine
learning, where a transformer's behaviour on a prompt reads as an implicit
Bayesian update over a task it was never told about.
