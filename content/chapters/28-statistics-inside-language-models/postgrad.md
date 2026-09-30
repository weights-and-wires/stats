---
tier: postgrad
minutes: 22
sources:
  - "Casella & Berger ch. 3"
  - "Casella & Berger ch. 7"
  - "Casella & Berger ch. 8"
questions:
  - q: "State the softmax layer's distribution as an exponential family and say what the mean-parameter identity gives you for free."
    a: "Writing $z$ for the logits over a vocabulary of size $V$ and $x$ for a one-hot observed token, $p(x \\mid z) = \\exp(z^\\top x - A(z))$ with log-partition function $A(z) = \\log \\sum_v e^{z_v}$ is a categorical exponential family in canonical form. The identity $\\nabla A(z) = \\mathbb{E}[x]$ says the gradient of the log-partition function equals the mean of the sufficient statistic, which here is exactly the softmax probability vector itself, so the model's output probabilities are literally the family's mean parameters, and the machinery of exponential-family MLE, including the score function having mean zero at the truth, applies to the logits directly."
  - q: "Derive, in outline, why the Bradley-Terry likelihood reduces to a function of the policy alone under the direct preference optimisation reparameterisation."
    a: "Bradley-Terry gives $P(y_1 \\succ y_2) = \\sigma(r(y_1) - r(y_2))$ for a scalar reward $r$. Writing $r(y) = \\beta \\log[\\pi_\\theta(y \\mid x)/\\pi_{\\mathrm{ref}}(y \\mid x)] + c(x)$ for a policy $\\pi_\\theta$, reference policy $\\pi_{\\mathrm{ref}}$, and any function $c$ of the prompt alone, the difference $r(y_1) - r(y_2)$ cancels $c(x)$ regardless of its value, leaving $\\beta[\\log \\pi_\\theta(y_1\\mid x) - \\log \\pi_{\\mathrm{ref}}(y_1\\mid x) - \\log \\pi_\\theta(y_2\\mid x) + \\log \\pi_{\\mathrm{ref}}(y_2\\mid x)]$, a quantity expressed purely through $\\pi_\\theta$ and the fixed $\\pi_{\\mathrm{ref}}$. Maximising the resulting Bradley-Terry log-likelihood over $\\theta$ never requires fitting a separate reward network."
  - q: "State the exact distributional claim behind speculative decoding and identify which classical technique it instantiates."
    a: "Draw a candidate token from a draft distribution $q$, accept it with probability $\\min(1, p(x)/q(x))$ where $p$ is the target model's distribution, and if rejected, resample from the residual distribution proportional to $\\max(0, p(x') - q(x'))$. The accepted output is exactly distributed as $p$, with no approximation. This is the accept-reject decomposition of classical rejection sampling, applied with a token-dependent proposal, and the residual-correction step is precisely what restores the target marginal after a rejection."
  - q: "Why does the standard unbiasedness argument for a policy-gradient baseline fail for GRPO's group-relative baseline once a policy takes several gradient steps on the same sampled group?"
    a: "The REINFORCE argument needs $b$ to be independent of the sample it multiplies, so that $\\mathbb{E}[b\\nabla_\\theta \\log \\pi_\\theta(y_i)] = 0$. GRPO's group mean includes $R(y_i)$ itself, so the argument fails even with a single update per group: expanding the mean gives $\\mathbb{E}[(R_i - \\bar R)\\nabla_\\theta \\log \\pi_\\theta(y_i)] = (1 - 1/G)\\nabla J$, a shrunken but correctly directed gradient, and the leave-one-out mean removes the factor exactly. Taking several gradient steps on the same group adds a second, larger problem. After the first step the policy has moved away from the one that generated the group, so the samples are no longer on-policy, and the estimator becomes an importance-weighted, off-policy quantity whose bias the single-step derivation never accounts for."
---

The undergraduate tier used cross-entropy, temperature, scaling-law
regressions, calibration, and paired benchmark comparisons as tools with
justified but unexamined structure. This tier names the structure: which
exponential family the output layer belongs to, which classical model
generates preference data, which identity makes a sampling shortcut exact
rather than approximate, and which conditions the field's newer estimators
quietly assume.

## What you already know

- An exponential family has the form $p(x \mid \eta) = h(x)\exp(\eta^\top T(x) - A(\eta))$,
  and $\nabla A(\eta) = \mathbb{E}_\eta[T(X)]$.
- Maximum likelihood estimation is consistent and asymptotically efficient
  under standard regularity conditions, and is the KL-projection onto the
  model under misspecification, from chapter 14 and chapter 1's postgraduate
  tier.
- A generalised linear model links a linear predictor to a distribution's
  mean through a link function, with logistic regression as the canonical
  example for binary outcomes.
- Rejection sampling accepts a draw from a proposal $q$ with probability
  proportional to $p(x)/q(x)$ to produce an exact draw from a target $p$.
- A hypothesis test compares an observed statistic against its distribution
  under a specified null to produce a p-value.

## The softmax layer as an exponential family

**Claim.** For logits $z \in \mathbb{R}^V$ over a vocabulary of size $V$ and a
one-hot observed token $x$, the categorical distribution
$p(x \mid z) \propto \exp(z^\top x)$ is a canonical exponential family with
sufficient statistic $x$ itself, natural parameter $z$, and log-partition
function $A(z) = \log\sum_v e^{z_v}$.

The identity $\nabla A(z) = \mathbb{E}[X]$, standard for any exponential
family, evaluates here to $\operatorname{softmax}(z)$: the model's output
probabilities are the mean parameters of the family, not an incidental
transformation of the logits. Consequently, the classical exponential-family
results, that the score function has mean zero at the true parameter and that
the Fisher information equals the Hessian of $A$, apply to the logits without
modification. What changes at scale is only that $z$ is itself a complicated,
shared function of the entire context, computed by a network rather than
being a free parameter per observation. See Casella and Berger, chapter 3, for
the general exponential-family theory this specialises.

## Preference learning as Bradley-Terry

**Claim.** RLHF's reward model and its direct-preference-optimisation
replacement both start from the Bradley-Terry model of pairwise comparison:
for responses $y_1, y_2$ to the same prompt $x$,
$P(y_1 \succ y_2 \mid x) = \sigma(r(y_1) - r(y_2))$ for a scalar strength
$r$ and the logistic function $\sigma$. Fitting $r$ by maximum likelihood on
observed preference votes is a logistic regression on the response-pair
difference, the generalised linear model chapter 23 develops in general.

Direct preference optimisation reparameterises $r(y) = \beta\log[\pi_\theta(y\mid x)/\pi_{\mathrm{ref}}(y\mid x)] + c(x)$
for a policy $\pi_\theta$ and a fixed reference policy $\pi_{\mathrm{ref}}$.
Substituting into the Bradley-Terry likelihood, the prompt-level term $c(x)$
cancels in the difference $r(y_1)-r(y_2)$ for any pair sharing a prompt,
leaving a loss expressed entirely through $\pi_\theta$. Maximising this loss
is still maximum likelihood for the same Bradley-Terry model; the
reparameterisation changes which parameters are being fit, not the model
being fit to the data.

## Variance reduction in policy-gradient estimators

**Claim.** For a policy-gradient estimator
$\hat g = \frac{1}{n}\sum_i (R(y_i) - b)\nabla_\theta \log \pi_\theta(y_i \mid x)$,
any baseline $b$ that does not depend on the sampled $y_i$ leaves
$\mathbb{E}[\hat g]$ unchanged while generally reducing
$\operatorname{Var}(\hat g)$.

The unbiasedness step is the same control-variate identity used to reduce
Monte Carlo estimator variance generally:
$\mathbb{E}[b \cdot \nabla_\theta \log \pi_\theta(y)] = b \cdot \mathbb{E}[\nabla_\theta \log \pi_\theta(y)] = 0$,
because the score function has expectation zero, the same fact used above for
the softmax family. Group relative policy optimisation sets $b$ to the
empirical mean reward across a sampled group of completions for the same
prompt, an explicit, data-driven control variate that removes the need for a
separately trained value function.

## Speculative decoding as an exact rejection-sampling identity

**Claim.** Let $p$ be the target model's next-token distribution and $q$ a
cheaper draft model's. Draw $x \sim q$; accept it with probability
$\min(1, p(x)/q(x))$; on rejection, draw instead from the residual
distribution proportional to $\max(0, p(x') - q(x'))$. The resulting token is
distributed exactly as $p$.

This is rejection sampling with $q$ as the proposal, specialised so the
correction step exactly cancels the acceptance shortfall: conditioning on
acceptance gives $P(x, \text{accept}) = q(x)\min(1,p(x)/q(x))$, and summing
this with $P(\text{reject}) \cdot P(x \mid \text{reject})$, using the residual
above, reproduces $p(x)$ term by term. No approximation is introduced; the
speedup comes entirely from the draft model proposing several tokens cheaply
before the target model verifies them.

## Conformal prediction applied to generated outputs

**Claim.** Given calibration and test data that are exchangeable, and any
nonconformity score, the conformal prediction set built at level $1-\alpha$
achieves $P(Y_{\text{test}} \in C(X_{\text{test}})) \ge 1-\alpha$
marginally, with no assumption about the correctness of the underlying model.

Applied to generation, the "prediction" can be a stopping rule for how many
candidate completions to sample before the set of sampled completions is
guaranteed to contain an admissible answer with the stated probability, or a
threshold for how far a generated claim can be walked back before it meets a
factuality guarantee. The proof is unchanged from the classical case: under
exchangeability, the rank of the test score among the calibration scores is
uniform on $\{1,\ldots,n+1\}$, which is the same exchangeability argument
chapter 24's resampling methods rely on.

## Watermark detection as a hypothesis test

**Claim.** A watermarking scheme partitions the vocabulary into a
pseudo-random "green" list of relative size $\gamma$ at each generation step.
Under the null hypothesis that a candidate text was not produced by the
watermarked sampler, the count $G$ of green-list tokens in a text of length
$T$ is treated as $\operatorname{Binomial}(T, \gamma)$, giving the one-sided
test statistic

$$z = \frac{G - \gamma T}{\sqrt{T\gamma(1-\gamma)}}$$

which is approximately standard normal under the null by the central limit
theorem of chapter 12, yielding a p-value against unusually high green-token
counts. This is the same construction as a one-sided test of a binomial
proportion, from chapter 20's family of counting tests, applied to a count
nobody would have thought to test before language models existed.

## Where the conditions bite

**GRPO's baseline independence condition.** The unbiasedness argument above
needs $b$ independent of the sample used to compute the gradient. GRPO's group
mean includes the sample's own reward, so the condition fails even with one
update per group, and the expected gradient is $(1 - 1/G)\nabla J$ rather than
$\nabla J$. That bias only rescales the gradient, and the leave-one-out mean
removes it. When several gradient steps reuse the same sampled group before
resampling, a second bias appears. Later steps evaluate a policy that has
already moved from the one that generated the group, so the samples are no
longer on-policy for the current parameters. The group-mean baseline is then
an importance-weighted, off-policy quantity, and the bias this introduces is
not accounted for in the basic derivation.

**Bradley-Terry's single global strength.** The model attributes one scalar
$r(y)$ to each response, which assumes a single, shared preference ordering.
When annotator populations disagree systematically, a fitted Bradley-Terry
strength or an Elo-style leaderboard score is an internally consistent number
that still averages away a real, structured disagreement rather than
reporting it.

## Stepping up

This tier treated the exponential family, the preference likelihood, the
rejection-sampling identity, the coverage guarantee, and the hypothesis test
as settled machinery, applied without modification to a domain built after
the theory. The research tier asks where that transplant is incomplete: what
consistency means when the model family can never contain the true
distribution generating language, whether a single scalar strength can be
defended for a population of disagreeing annotators, and which of these
guarantees have no counterpart for the property practitioners actually want, a
generation's usefulness, rather than its likelihood under the model that
produced it.
