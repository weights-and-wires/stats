---
tier: research
minutes: 20
sources:
  - "Chernozhukov et al. (2018), Double/debiased machine learning for treatment and structural parameters"
  - "Wager and Athey (2018), Estimation and inference of heterogeneous treatment effects using random forests"
  - "Johari, Li, Murthy, and Weintraub (2024), When does interference matter? Decision-making in platform experiments"
  - "Geiger, Ibeling, Zur, and colleagues (2023), Causal abstraction: a theoretical foundation for mechanistic interpretability"
  - "Meng, Bau, Andonian, and Belinkov (2022), Locating and editing factual associations in GPT"
questions:
  - q: "What is a Neyman-orthogonal score, and why does it let a slowly converging machine learning nuisance estimate still support a root-n consistent estimate of the causal parameter?"
    a: "A Neyman-orthogonal score is a moment condition whose expected value is insensitive, to first order, to small errors in the nuisance functions plugged into it: its derivative with respect to the nuisance, evaluated at the truth, is zero. That property means the score's bias from a nuisance error is second order, proportional to the square of the nuisance error rather than the error itself. If the nuisance estimator converges at a slower machine-learning-typical rate, such as n^(-1/4), squaring that rate still gives n^(-1/2), which is fast enough for the causal parameter built from the orthogonalised score to remain root-n consistent."
  - q: "According to Johari, Li, Murthy, and Weintraub, when is a naive difference-in-means estimator still trustworthy for decision-making under interference between units, and when does it fail?"
    a: "They show that when a treatment's effect on a unit has the same sign regardless of how many other units nearby are also treated, a naive difference-in-means estimator keeps a correct false-positive rate for deciding whether to roll out the treatment, and can even have better power than a debiased estimator built to correct for interference. The guarantee breaks when the sign of the effect can flip depending on the inventory or exposure state of other units, because then the naive estimator's bias can point in either direction and no longer just distorts the magnitude of a correctly signed conclusion."
  - q: "Why does converting a heterogeneous treatment effect estimate into a treatment policy raise questions that estimating the effect itself does not?"
    a: "Estimating the conditional average treatment effect answers what happens to each type of unit under treatment. Turning that into a policy requires deciding whom to treat under real constraints, such as a fixed budget or a fairness requirement across groups, which is an optimisation problem layered on top of the estimate. Athey and Wager show this optimisation can be done with a regret guarantee relative to the best policy in a constrained class, but the guarantee is only as good as the underlying effect estimates, and Rehill's review of applied causal forest studies finds that many published applications skip the honest-inference and sample-splitting steps the guarantee depends on."
  - q: "Why does Zhang and Nanda's result mean two published activation-patching studies can disagree about which model component is responsible for a behaviour, even on the same model?"
    a: "Activation patching is a causal experiment: it corrupts an input, patches in an activation from a clean run, and checks whether the output moves. Zhang and Nanda show that the choice of corruption method and the choice of outcome metric are not incidental design details but change which components register as causally important, because different corruptions and metrics implicitly test different counterfactual contrasts. Two studies using different corruption or metric choices are, in the causal sense, asking different questions of the same model, so a disagreement between them need not mean either one made an error."
---

The framework in the postgraduate tier — potential outcomes, structural
causal models, the backdoor and frontdoor criteria, instruments, and the two
quasi-experimental designs — is not what researchers argue about. What each
tool identifies, and under which assumption, is settled mathematics. What
remains open is what happens once you stop assuming the identification
problem is solved for you: when the nuisance functions inside an estimator
are fit by flexible machine learning models, when the treatment effect is
not one number but a function of covariates you must turn into a decision,
when units are not independent of each other, and when the same causal
vocabulary is asked to explain what a trained neural network is doing
internally.

## What is settled

Potential outcomes and structural causal models agree on every quantity both
languages can express, and a result derived in one carries over to the
other. The backdoor and frontdoor criteria are correct, mechanical tests for
whether a proposed adjustment identifies an interventional distribution from
observational data. Instrumental variables identify the local average
treatment effect, among compliers only, under relevance, exclusion,
independence, and monotonicity. Difference-in-differences identifies the
average effect on the treated under parallel trends, and its naive two-way
fixed effects implementation is now known to be biased under staggered
treatment timing, with corrected estimators available. None of this is where
the current work sits.

## Open questions

**Double machine learning under weak overlap.** Chernozhukov and colleagues'
[Double/debiased machine learning for treatment and structural parameters](https://arxiv.org/abs/1608.00060)
(2018) gives the general recipe: Neyman-orthogonal scores plus cross-fitting
let a flexible nuisance model support a root-n consistent causal estimate.
The recipe assumes the nuisance estimators satisfy certain convergence-rate
conditions, and those conditions can fail quietly.
["Ill-Conditioned Orthogonal Scores in Double Machine Learning"](https://arxiv.org/abs/2512.07083)
(2025) studies what happens when treatment has little residual variation
left after removing what the covariates predict, which makes the score's
Jacobian close to singular in a way standard rate conditions do not rule
out, and asks how to detect the failure before trusting the resulting
estimate.

**What a benchmark or platform experiment can conclude under interference.**
Classical experimental inference assumes one unit's outcome does not depend
on another unit's treatment, an assumption online platforms routinely
violate through shared inventory, social contagion, or marketplace effects.
Johari, Li, Murthy, and Weintraub,
["When Does Interference Matter? Decision-Making in Platform Experiments"](https://arxiv.org/abs/2410.06580)
(2024), reframe the question as a decision problem rather than only a
bias-correction problem: interference that never flips the sign of an
effect is often safe to ignore for a launch decision, while sign-flipping
interference is not. Sadegh Shirani and Mohsen Bayati's
["Causal Message Passing for Experiments with Unknown and General Network Interference"](https://arxiv.org/abs/2311.08340)
(2024) tackles the harder case, estimating a total effect under interference
whose network structure is not assumed known in advance.

**Turning a heterogeneous effect estimate into a policy with a guarantee.**
Wager and Athey's
[causal forest](https://doi.org/10.1080/01621459.2017.1319839) (2018)
gives asymptotically normal, honest confidence intervals for the conditional
average treatment effect, and Athey and Wager's
["Policy Learning with Observational Data"](https://doi.org/10.3982/ECTA15732)
(2021) converts such an estimate into a treatment-assignment rule under a
budget or fairness constraint, with a bound on how far the resulting
policy's value can fall short of the best possible one. Patrick Rehill's
["How do applied researchers use the Causal Forest?"](https://arxiv.org/abs/2404.13356)
(2024) reviews 133 published applications and finds that the honest-inference
and sample-splitting steps the guarantee depends on are frequently skipped in
practice, which leaves open how much of the published heterogeneity in
applied work would survive a stricter protocol.

**What a causal claim about a trained model's internals is entitled to
say.** Atticus Geiger and colleagues'
["Causal Abstraction: A Theoretical Foundation for Mechanistic Interpretability"](https://arxiv.org/abs/2301.04709)
(2023) treats a network's computation as a low-level structural causal model
and a proposed explanation, such as a circuit, as a high-level one the
low-level computation is supposed to abstract, giving activation patching
and related techniques a formal causal semantics. Fred Zhang and Neel
Nanda's
["Towards Best Practices of Activation Patching in Language Models"](https://arxiv.org/abs/2309.16042)
(2023) shows the corruption method and the evaluation metric an experiment
uses are themselves choices that change which components look causally
important, so a claim that a component is "used" for a behaviour is only as
precise as the intervention and counterfactual it was tested against, and
making that precision routine across the field remains unfinished work.

## How to think about this

Every open question above reduces, eventually, to the same move: find the
assumption doing the load-bearing work, and ask what can still be said once
it is weakened or removed.

Write the estimand down in potential-outcomes or do-notation before choosing
an estimator. A large share of avoidable confusion in applied causal work
comes from an estimator whose probability limit is a quantity nobody would
have picked as a target, such as a two-way fixed effects coefficient that
turns out to average over comparisons nobody intended to make.

Treat identification and estimation as separate problems, and expect the
interesting failure to live in whichever one you were not watching. Double
machine learning fixes an estimation problem, root-n inference with flexible
nuisances, without touching identification, which is why it inherits every
identification assumption of the estimand it targets and adds none.

A result becomes publishable, in this area, along one of two lines: it
identifies a quantity under an assumption strictly weaker than the field
believed necessary, or it proves that no estimator can do better, which
retires a class of attempts at once. The staggered-adoption correction to
difference-in-differences is a result of the first kind; a proof that no
estimator is consistent without an instrument's exclusion restriction is a
result of the second.

## In modern machine learning

Interpretability research asks a causal question whenever it asks whether a
component of a model is responsible for a behaviour, and the causal
vocabulary this chapter built transfers directly.

**Activation patching is an intervention in the technical sense.** Kevin
Meng and colleagues'
["Locating and Editing Factual Associations in GPT"](https://arxiv.org/abs/2202.05262)
(2022) uses causal tracing, a form of activation patching, to localise where
a language model stores a specific factual association, then edits that
location with a rank-one update to the weights, which only makes sense as an
intervention if the localisation step correctly identified a causal, not
merely correlational, role for that location.

**Ablation is the intervention $do(X = 0)$, or $do(X = \bar x)$ for a mean
ablation, applied to a hidden unit or a circuit component**, and the outcome
metric is the interventional distribution of the model's output under that
intervention compared against the unmodified run. Geiger and colleagues'
causal abstraction framework gives this the same semantics as an
intervention on a structural causal model, which is what licenses calling
the result of an ablation study a causal claim rather than a descriptive
one.

**What it means for a model to "use" a feature is an identification
question before it is an empirical one.** Zhang and Nanda's finding that the
corruption method and metric change the answer means a claim of the form
"the model uses feature $F$ for behaviour $B$" needs the same specification
a backdoor adjustment needs: which intervention, which counterfactual, and
which outcome, stated precisely enough that a different research group's
choices could be checked against it.

## Where to start reading

- Imbens and Rubin, [*Causal Inference for Statistics, Social, and Biomedical Sciences*](https://www.cambridge.org/core/books/causal-inference-for-statistics-social-and-biomedical-sciences/71126BE90C58F1A431FE9B2DD07938AB).
  The textbook treatment of potential outcomes, assignment mechanisms, and
  the propensity score that the postgraduate tier draws on.
- Rosenbaum and Rubin,
  [The central role of the propensity score in observational studies for causal effects](https://doi.org/10.1093/biomet/70.1.41)
  (1983). The original result that adjusting for the propensity score alone
  removes as much bias as adjusting for the full covariate vector.
- Chernozhukov and colleagues,
  [Double/debiased machine learning for treatment and structural parameters](https://arxiv.org/abs/1608.00060)
  (2018). The general recipe for combining flexible nuisance estimation with
  valid inference on a causal parameter.
- Wager and Athey,
  [Estimation and inference of heterogeneous treatment effects using random forests](https://doi.org/10.1080/01621459.2017.1319839)
  (2018). The causal forest, and the honest-splitting idea that gives it
  valid confidence intervals.
- Johari, Li, Murthy, and Weintraub,
  [When does interference matter? Decision-making in platform experiments](https://arxiv.org/abs/2410.06580)
  (2024). Interference reframed as a question about the sign of an effect
  rather than only its magnitude.
- Geiger, Ibeling, Zur, and colleagues,
  [Causal abstraction: a theoretical foundation for mechanistic interpretability](https://arxiv.org/abs/2301.04709)
  (2023). The formal bridge between structural causal models and
  interpretability techniques such as activation patching.
- Meng, Bau, Andonian, and Belinkov,
  [Locating and editing factual associations in GPT](https://arxiv.org/abs/2202.05262)
  (2022). Causal tracing used to find, and then edit, where a language model
  stores a fact.
