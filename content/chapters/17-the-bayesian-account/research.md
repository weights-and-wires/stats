---
tier: research
minutes: 19
sources:
  - "Xie, Raghunathan, Liang, and Ma (2021), An explanation of in-context learning as implicit Bayesian inference"
  - "Yao, Vehtari, Simpson, and Gelman (2018), Yes, but did it work? Evaluating variational inference"
  - "Bissiri, Holmes, and Walker (2016), A general framework for updating belief distributions"
  - "Alquier (2024), User-friendly introduction to PAC-Bayes bounds"
  - "Lakshminarayanan, Pritzel, and Blundell (2017), Simple and scalable predictive uncertainty estimation using deep ensembles"
  - "Leng, Huang, Zhu, and Huang (2024), Taming overconfidence in LLMs: reward calibration in RLHF"
questions:
  - q: "Why can a variational posterior look confident and still be badly wrong, in a way that a wider posterior would not be?"
    a: "Variational inference minimises the KL divergence $\\operatorname{KL}(q \\,\\|\\, p)$ from the approximation $q$ to the true posterior $p$, and that direction of KL penalises $q$ for putting mass where $p$ has none far more than it penalises $q$ for missing mass that $p$ does have. The optimal $q$ within a simple family therefore tends to collapse onto a single mode or underestimate variance rather than spread out to cover everything $p$ covers, so the fitted $q$ can be sharply peaked and confidently wrong about regions of real posterior mass it never represented."
  - q: "In the generalised Bayes update, what does the learning rate control, and what happens at its two extremes?"
    a: "The learning rate rescales the loss term before it is combined with the prior in the Gibbs posterior update. At a learning rate of 1, the update reduces to ordinary Bayes, which can be inconsistent under model misspecification, with the posterior drifting toward larger, more complex models as data accumulates instead of settling down. As the learning rate shrinks toward 0, the loss term contributes less and the prior dominates indefinitely, so the posterior never concentrates however much data arrives. Calibrating the rate, for example with a sequential prediction-error criterion, is what makes the update behave well under misspecification without the two failure modes at either extreme."
  - q: "What does a PAC-Bayes bound actually certify, and why is a bound that is 'provably correct' sometimes still useless?"
    a: "A PAC-Bayes bound certifies, with high probability over the draw of the training data, that the population risk of a randomised predictor drawn from a chosen distribution over hypotheses is no larger than its empirical risk plus a term controlled by the KL divergence between that distribution and a fixed reference distribution. The bound holds unconditionally once its assumptions are met, but for a large overparameterised network the KL term can be so large that the bound exceeds 1, a trivially true but uninformative statement about a risk that is a probability. A bound is useful only when the KL term is small enough, which requires finding a hypothesis distribution that is both accurate and genuinely close to the reference."
  - q: "How does treating in-context learning as implicit Bayesian inference explain why the order of examples in a prompt changes a language model's output?"
    a: "Under the account, the model treats each example in the prompt as data that updates an implicit posterior over a latent task or concept, in the same way each new observation updates a Bayesian posterior. If the model's implicit prior or its approximation to the update is not exactly exchangeable in the examples, the accumulated posterior after processing the prompt can depend on the order the examples arrived in, exactly as a real Bayesian update depends on which data was folded in when if the updating mechanism itself is imperfect. The sensitivity to order is evidence for an approximate sequential update happening at all, not evidence against the Bayesian description."
---

The mathematics of updating a prior with a likelihood is settled: closed-form
conjugate posteriors, the admissibility of unique Bayes estimators, and the
asymptotic agreement of Bayesian and frequentist intervals in regular models
are all theorems with complete proofs, decades old. What is not settled is
almost everything that happens once the model is only approximately right,
the posterior has no closed form, and the "prior" is not a belief anyone
stated but a training objective baked into billions of parameters. Both
statisticians working on generalised Bayes and machine learning researchers
reading a language model's in-context behaviour as posterior updating are, as
of 2026, working on versions of the same open problem.

## What is settled

A conjugate prior and likelihood combine into a posterior in closed form, and
the posterior mean, median, and mode are the Bayes estimators for squared,
absolute, and 0-1 loss respectively. A unique Bayes estimator is admissible,
and Wald's complete class theorem places every admissible estimator among the
Bayes estimators across some family of priors. The James-Stein estimator
strictly dominates the sample mean under squared error once three or more
means are estimated at once. Under a regular parametric model with a prior
positive at the truth, the Bernstein-von Mises theorem gives Bayesian
credible sets the same asymptotic coverage as frequentist confidence sets.
None of this is where current research sits.

## Open questions

**Diagnosing a silently failed approximation.** Exact posterior sampling does
not scale to the models researchers want to fit, and the alternatives that
do scale, variational inference, normalising flows, and simulation-based
inference, can fail without any visible symptom: a variational posterior can
look smooth and confident while missing most of the true posterior mass.
[Yes, but did it work? Evaluating variational inference](https://arxiv.org/abs/1802.02538)
(Yao, Vehtari, Simpson, and Gelman, 2018) proposes importance-sampling
diagnostics to catch this without access to ground truth, and the open
question is a diagnostic that works reliably across the much larger and more
irregular posteriors that come from modern simulator-based and neural
models.

**Setting the learning rate in generalised Bayes.**
[A general framework for updating belief distributions](https://arxiv.org/abs/1306.6430)
(Bissiri, Holmes, and Walker, 2016) replaces the likelihood with an arbitrary
loss function, which is useful exactly when the likelihood is wrong or
inconvenient, but the update needs a learning rate that trades off the loss
against the prior, and there is no consensus rule for setting it.
[Inconsistency of Bayesian inference for misspecified linear models, and a
proposal for repairing it](https://arxiv.org/abs/1412.3730) (Grünwald and van
Ommen, 2017) shows ordinary Bayes can fail to converge under misspecification
and proposes tuning the rate by a sequential prediction-error criterion, but
a general theory for when that criterion itself is reliable remains open.

**Closing the gap between a PAC-Bayes bound that holds and one that helps.**
[User-friendly introduction to PAC-Bayes bounds](https://arxiv.org/abs/2110.11216)
(Alquier, 2024) surveys bounds on the population risk of a randomised
predictor in terms of empirical risk plus a KL-divergence penalty to a
reference distribution, and
[Computing nonvacuous generalization bounds for deep (stochastic) neural
networks with many more parameters than training data](https://arxiv.org/abs/1703.11008)
(Dziugaite and Roy, 2017) shows the penalty can be made small enough to be
informative by directly optimising the bound. The open question is how far
that optimisation approach extends to the architectures and training regimes
used in practice, where the gap between a provably correct bound and a
numerically informative one is still wide.

**Testing the Bayesian account of in-context learning against real
pretraining data.**
[An explanation of in-context learning as implicit Bayesian inference](https://arxiv.org/abs/2111.02080)
(Xie, Raghunathan, Liang, and Ma, 2021) derives the account under a
hidden Markov model of pretraining documents, a strong generative assumption
real corpora do not satisfy. Whether the theory's specific predictions, such
as how fast more examples should sharpen the implicit posterior, hold on
production-scale models trained on real text is open.

## How to think about this

The recurring move is to isolate the assumption a classical result depends
on and ask what happens once it is relaxed to match a real model. Ordinary
Bayes assumes the likelihood is correctly specified; generalised Bayes drops
that and asks what a coherent update looks like under an arbitrary loss.
Bernstein-von Mises assumes a regular, finite-dimensional model; the
literature on nonparametric and high-dimensional Bayes asks which of its
conclusions survive when the model does not fit that description.

A result becomes worth publishing here in one of two ways: it identifies a
quantity that was previously thought unidentifiable, under an assumption
weaker than the one the field had settled for, or it proves a matching lower
bound, that no procedure can do better without that assumption. PAC-Bayes
work is judged by whether the bound is non-vacuous on a real network, not
only by whether it holds; a bound that is technically correct but exceeds a
trivial baseline everywhere it is evaluated does not move the field, however
sound its proof.

A good question in this area names a specific failure mode before proposing
a fix. "Variational inference underestimates posterior variance" is
actionable because it says which direction the approximation is wrong in;
"variational inference is approximate" is not. The same discipline applies
to reading a machine learning result through a Bayesian lens: naming the
prior a training procedure implicitly encodes, and the specific way the
implicit posterior update departs from an exact one, is what turns an
analogy into a testable claim.

## In modern machine learning

**Bayesian deep learning trades an intractable exact posterior for a cheaper
proxy, at a cost that has to be measured rather than assumed away.**
[Simple and scalable predictive uncertainty estimation using deep
ensembles](https://arxiv.org/abs/1612.01474) (Lakshminarayanan, Pritzel, and
Blundell, 2017) trains several networks from different initialisations and
uses the spread of their predictions as an uncertainty signal, functioning as
an approximate Bayesian model average without ever defining an explicit
posterior over weights. [A study of last-layer Laplace approximations for
overconfidence in ReLU networks](https://arxiv.org/abs/2002.10118)
(Kristiadi, Hein, and Hennig, 2020) shows that placing a Gaussian
approximation over only the last layer's weights, leaving the rest of the
network as a point estimate, recovers much of the calibration benefit,
because the overconfidence in a ReLU network concentrates in that last linear
layer.

**Calibration after preference-tuning is a posterior-calibration problem in
disguise.**
[Taming overconfidence in LLMs: reward calibration in RLHF](https://arxiv.org/abs/2410.09724)
(Leng, Huang, Zhu, and Huang, 2024) shows that reward models used in RLHF are
systematically biased toward high-confidence responses regardless of whether
they are correct, so a model's verbalised confidence after preference-tuning
is no longer a calibrated posterior over correctness. The classical object,
a posterior probability that means what it says, becomes the target the
correction is trying to restore.

**In-context learning reads as posterior updating over a latent task.**
[An explanation of in-context learning as implicit Bayesian inference](https://arxiv.org/abs/2111.02080)
(Xie, Raghunathan, Liang, and Ma, 2021) models pretraining documents as
generated from a latent concept and shows a model trained to predict the next
token must implicitly infer that concept from the examples in a prompt,
exactly as a Bayesian posterior is inferred from data. [What and how does
in-context learning learn? Bayesian model averaging, parameterization, and
generalization](https://arxiv.org/abs/2305.19420) (Zhang, Zhang, Yang, and
Wang, 2023) sharpens this to show in-context learning implicitly performs
Bayesian model averaging over the demonstrations, approximately carried out
by the attention mechanism itself. The classical object, a posterior formed
by combining a prior with sequential evidence, became the mechanism by which
a frozen transformer appears to learn a new task from a handful of examples
without any weight update at all.

## Where to start reading

- Xie, Raghunathan, Liang, and Ma, [An explanation of in-context learning as
  implicit Bayesian inference](https://arxiv.org/abs/2111.02080) (2021). The
  founding argument connecting Bayes' theorem to a transformer's behaviour on
  a prompt.
- Zhang, Zhang, Yang, and Wang, [What and how does in-context learning learn?
  Bayesian model averaging, parameterization, and
  generalization](https://arxiv.org/abs/2305.19420) (2023). Extends the
  Bayesian account to model averaging over the demonstrations.
- Lakshminarayanan, Pritzel, and Blundell, [Simple and scalable predictive
  uncertainty estimation using deep ensembles](https://arxiv.org/abs/1612.01474)
  (2017). The practical alternative to an exact Bayesian treatment of every
  weight.
- Yao, Vehtari, Simpson, and Gelman, [Yes, but did it work? Evaluating
  variational inference](https://arxiv.org/abs/1802.02538) (2018). How to
  tell whether a fast approximate posterior is trustworthy.
- Bissiri, Holmes, and Walker, [A general framework for updating belief
  distributions](https://arxiv.org/abs/1306.6430) (2016). Bayes' rule as one
  instance of a more general, loss-based update.
- Alquier, [User-friendly introduction to PAC-Bayes bounds](https://arxiv.org/abs/2110.11216)
  (2024). The bridge from a prior-and-posterior over hypotheses to a
  generalisation guarantee.
- Leng, Huang, Zhu, and Huang, [Taming overconfidence in LLMs: reward
  calibration in RLHF](https://arxiv.org/abs/2410.09724) (2024). What happens
  to calibrated belief after a model is tuned on human preferences.
