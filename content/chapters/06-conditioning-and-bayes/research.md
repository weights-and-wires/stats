---
tier: research
minutes: 16
sources:
  - "Xie, Raghunathan, Liang, and Ma (2021), An explanation of in-context learning as implicit Bayesian inference — https://arxiv.org/abs/2111.02080"
  - "Zhang, Zhang, Yang, and Wang (2023), What and how does in-context learning learn? — https://arxiv.org/abs/2305.19420"
  - "Betancourt (2017), A conceptual introduction to Hamiltonian Monte Carlo — https://arxiv.org/abs/1701.02434"
  - "Blei, Kucukelbir, and McAuliffe (2017), Variational inference: a review for statisticians — https://arxiv.org/abs/1601.00670"
  - "Cranmer, Brehmer, and Louppe (2020), The frontier of simulation-based inference — https://arxiv.org/abs/1911.01429"
questions:
  - q: "Why can't a variational posterior be trusted on the strength of its predictive checks alone, and what diagnostic catches this?"
    a: "Variational inference minimises a KL divergence that penalises putting mass where the true posterior has none far more than it penalises missing a mode entirely, so a variational fit can concentrate confidently on part of the true posterior while ignoring the rest, and downstream predictive checks built from that same fit inherit the blind spot. Pareto-smoothed importance sampling, described in Yao and colleagues' evaluation of variational inference, reweights the variational draws toward the true posterior and reports a diagnostic statistic that degrades sharply when the variational family is too far from the truth to correct by reweighting, catching the failure the predictive check alone would miss."
  - q: "State the open question about whether in-context learning is really Bayesian inference, and say what would resolve it."
    a: "Xie and colleagues derive the Bayesian account of in-context learning under a generative model where pretraining documents share a fixed latent concept drawn from a hidden Markov model, an assumption real pretraining corpora do not satisfy, so it is open whether the account's specific predictions, such as order-invariance under a well-specified posterior and a predictable rate at which more examples sharpen the posterior, hold on production-scale models trained on real text rather than on the synthetic corpora used to derive the theory. Resolving it needs experiments that test those specific predictions against production models and real task distributions, not further theoretical derivation under the same synthetic assumptions."
  - q: "A conformal prediction guarantee for a language model's factuality relies on exchangeability between the calibration set and production queries. Why is this a live problem rather than a solved one?"
    a: "The guarantee holds only as long as the distribution generating production queries stays exchangeable with the calibration set, and production traffic drifts as new topics, adversarial users, and shifting question distributions appear, silently breaking that assumption. No deployed method detects, in production, when a conformal factuality guarantee has stopped holding because the calibration set has gone stale, leaving a real gap between what the theory guarantees and what a live system can promise a user."
  - q: "Why does simulation-based inference risk overconfidence outside the region its neural density estimator was trained on, and what does this have to do with conditioning?"
    a: "Simulation-based inference approximates a posterior or a likelihood ratio, both conditional distributions, using a neural density estimator trained only on simulator draws from a chosen prior region; on data that falls outside that region the estimator continues to output a confident-looking density, because nothing in its training forces it to recognise unfamiliar inputs and abstain. The risk is specific to approximating a conditional distribution with a learned function rather than deriving it from a defining identity: an exact conditional expectation is correct wherever it is defined, while a trained approximation to one degrades exactly where you cannot see it doing so."
---

Conditional probability, the law of total probability, and Bayes' rule are
settled mathematics, unchanged since the definitions in the previous tier.
What is open is what happens once you try to compute or trust a conditional
distribution that has no closed form, and what happens when the same
arithmetic of updating is used to explain a mechanism, in-context learning in
a language model, that was never built to implement it on purpose.

## What is settled

Conditioning is the Radon-Nikodym derivative of one measure with respect to
another, unique up to a null set, and the ratio formula, the law of total
probability, and Bayes' theorem are all special cases of that one
construction. The tower property and the decomposition of variance into a
within-group and a between-group term hold as general theorems, not
heuristics. None of this moves; the open questions below are about
computing these objects and about what they explain, not about whether they
are correct.

## Open questions

**Detecting a failed posterior approximation without ground truth.** Exact
posterior sampling does not scale to the model sizes used in practice, and
the approximations that do scale — variational inference, normalising flows,
simulation-based inference — can fail silently, producing a confident-looking
answer that misses most of the true posterior's mass. Yao, Vehtari, Simpson,
and Gelman's
[evaluation of variational inference](https://arxiv.org/abs/1802.02538)
(2018) gives one diagnostic, built from Pareto-smoothed importance sampling,
but no general theory says which approximation strategies fail on which
model structures before you run them. The problem is hard because the
failure is precisely the case where you have no independent check: if you
could compute the true posterior to compare against, you would not have
needed the approximation.

**How far the Bayesian account of in-context learning actually extends.**
Xie, Raghunathan, Liang, and Ma's
[explanation of in-context learning as implicit Bayesian inference](https://arxiv.org/abs/2111.02080)
(2021) derives the reading under a generative model where every pretraining
document shares one latent concept from a hidden Markov model, an assumption
no real training corpus satisfies. It is open whether the theory's specific,
checkable predictions hold on production models trained on real text. The
question is hard because the honest test requires probing a production-scale
model's behaviour against a precise quantitative prediction, rather than
asking whether in-context learning "looks Bayesian" in a loose sense.

**Whether a conformal guarantee can be monitored, rather than only assumed,
in production.** Conformal prediction, and its application to factual
guarantees for generated text, gives a coverage guarantee under an
exchangeability assumption between the calibration set and the queries a
system will see. Production traffic drifts, and no deployed method flags
when that assumption has silently failed. This is hard because detecting the
failure requires distinguishing genuine distribution shift from ordinary
sampling variability in real time, using only the stream of queries the
system is serving at the time.

**Certifying a prior before combining it with data.** Reference priors
formalise "let the data dominate" for one chosen parameter, but a prior
tuned for one parameter of a model can behave badly for another parameter of
the same model, and there is no single objective standard that serves every
quantity you might later report. Berger, Bernardo, and Sun's
[overall objective priors](https://arxiv.org/abs/1504.02689) (2015) address
this for specific classes of models. Simulation-based calibration, described
in Talts, Betancourt, Simpson, Vehtari, and Gelman's work, checks a prior
and an inference algorithm together by simulating from the prior and testing
whether the resulting posteriors are calibrated on average, but a failure
there does not by itself say whether the prior or the computation caused it,
which keeps the diagnosis open.

## How to think about this

The habit that separates a working Bayesian analysis from a decorative one
is treating every modelling choice as testable before it meets the real
data. A prior-predictive check runs the model forward from the prior alone,
before touching the observations, and asks whether the simulated data are
plausible on the scale of the problem; a prior that predicts impossible
values is a bug, whatever its mathematical pedigree. Simulation-based
calibration extends the same instinct to the inference algorithm itself:
simulate parameters, simulate data from them, run your sampler, and check
whether the reported posteriors are calibrated against the parameters you
actually used to generate the data.

Matching the computational method to the problem's geometry matters as much
as getting the model right. Hamiltonian Monte Carlo uses the gradient of the
log-posterior to propose distant, low-rejection moves through a smooth,
finite-dimensional posterior, and it is the right default whenever you can
evaluate that gradient. Variational inference reframes the same problem as
optimisation, trading exactness for speed by minimising a divergence that is
known to underestimate posterior spread, so you treat its output as a
starting hypothesis rather than a finished answer. When you can only
simulate from a model rather than write down its likelihood, simulation-based
inference trains a density estimator on simulator draws instead, amortising
the cost across many future datasets at the price of degrading silently
outside the region it was trained on.

Posterior sampling is also a decision-making tool, not only an inference
target. In sequential decision problems such as bandits, drawing a single
sample from the current posterior over which action is best, and acting on
that sample as if it were certainly true, balances exploring uncertain
options against exploiting known good ones without ever computing an
expected value directly. The mental move worth keeping is that a posterior
is not only a static summary of belief; sampling from it is itself an
algorithm.

A result in this area earns attention when it either produces a diagnostic
that catches a failure mode nobody could previously detect without ground
truth, or when it identifies exactly which assumption a widely used method
depends on and shows what breaks without it. Both moves turn a vague unease
about an approximation into a specific, checkable claim.

## In modern machine learning

Bayes' rule reappears in language models both as an interpretive lens and as
the literal identity the training objective is built from.

**In-context learning as posterior updating.** A transformer given a few
examples in its prompt behaves, on Xie and colleagues' reading, as though it
were inferring a shared latent task from those examples and predicting under
the resulting posterior, the classical Bayesian object translated into an
attention pattern over the prompt. Zhang, Zhang, Yang, and Wang's
[analysis of what in-context learning learns](https://arxiv.org/abs/2305.19420)
(2023) extends this to show the mechanism implements something close to
Bayesian model averaging over the demonstrations, with the averaging weights
approximately parameterised by attention itself. The bridge is explicit: the
classical object is a posterior over a hypothesis given data, and the object
it became is an attention distribution over a prompt's examples.

**The chain rule is the training objective.** A language model factorises the
joint probability of a sequence as
$p(x_{1:n}) = \prod_{t=1}^{n} p(x_t \mid x_{<t})$, and every factor on the
right is exactly the conditional probability object this chapter defined:
the model's entire forward pass, at every position, computes
$P(\text{next token} \mid \text{everything so far})$. Training by
cross-entropy is fitting each of these conditionals by maximum likelihood
simultaneously, which is why the mechanics of conditioning covered in this
chapter, rather than being a special topic for Bayesian statisticians, sit
underneath the basic operation of a next-token predictor.

## Where to start reading

- Xie, Raghunathan, Liang, and Ma,
  [An explanation of in-context learning as implicit Bayesian inference](https://arxiv.org/abs/2111.02080)
  (2021). The founding argument connecting a prompt's examples to posterior
  updating over a latent concept.
- Zhang, Zhang, Yang, and Wang,
  [What and how does in-context learning learn?](https://arxiv.org/abs/2305.19420)
  (2023). Extends the Bayesian reading to Bayesian model averaging,
  approximately implemented by attention.
- Betancourt,
  [A conceptual introduction to Hamiltonian Monte Carlo](https://arxiv.org/abs/1701.02434)
  (2017). The clearest account of why gradient-based samplers work, and where
  they struggle.
- Blei, Kucukelbir, and McAuliffe,
  [Variational inference: a review for statisticians](https://arxiv.org/abs/1601.00670)
  (2017). The standard reference for the optimisation view of approximate
  posteriors, including where it underestimates uncertainty.
- Yao, Vehtari, Simpson, and Gelman,
  [Yes, but did it work? Evaluating variational inference](https://arxiv.org/abs/1802.02538)
  (2018). A concrete diagnostic for catching a variational approximation that
  has quietly failed.
- Cranmer, Brehmer, and Louppe,
  [The frontier of simulation-based inference](https://arxiv.org/abs/1911.01429)
  (2020). A survey of inference methods for models you can only simulate,
  not evaluate a likelihood for.
- Gelman, Vehtari, Simpson, and colleagues,
  [Bayesian workflow](https://arxiv.org/abs/2011.01808) (2020). The iterative
  loop of prior checks, posterior checks, and model comparison that turns
  conditioning from a formula into a practice.
