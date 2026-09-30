# Statistics in LLM research

This note maps classical statistical concepts onto large language model research. Use it
as a starting point when you write the research tier of a chapter: each section gives you
the one-line bridge from the classical concept to the LLM setting, a small set of papers
that anchor the claim, and an open question a PhD student could pick up.

The organization follows the statistical concept, not the ML subfield, because the same
concept resurfaces in training, evaluation, alignment, and interpretability under
different names.

## Maximum likelihood

### The bridge

Training a language model with cross-entropy loss on next-token prediction is maximum
likelihood estimation of the conditional distribution of the next token given its
history, and every property you know about MLE (consistency, asymptotic efficiency, and
sensitivity to model misspecification) applies to it directly.

### The papers

- Kaplan et al., ["Scaling laws for neural language models"](https://arxiv.org/abs/2001.08361) (2020), treats the cross-entropy loss surface as the object of study and shows it follows power laws in model size, data, and compute, which only makes sense because the loss is a proper (negative log-likelihood) scoring rule.
- Bachmann and Nagarajan, ["The pitfalls of next-token prediction"](https://arxiv.org/abs/2403.06963) (2024), separates teacher-forced training from autoregressive inference and constructs a minimal planning task where a model can drive its training loss to near zero while still failing to generate a correct sequence, showing that likelihood fit doesn't imply generation quality.
- Arora, El Asri, Bahuleyan, and Cheung, ["Why exposure bias matters: an imitation learning perspective of error accumulation in language generation"](https://arxiv.org/abs/2204.01171) (2022), reframes the training-inference mismatch as a distribution-shift problem in imitation learning terms and shows that perplexity, an MLE-native metric, doesn't detect the resulting error accumulation.

### The open question

MLE optimizes the model to match the next-token distribution under teacher forcing, but
deployment scores the model on autoregressive rollouts under its own distribution.
Nobody has a tight, non-vacuous bound that connects a model's held-out cross-entropy to
its expected rollout quality on tasks with compounding errors, such as multi-step
reasoning or agentic tool use. A bound like that would tell you how much likelihood
improvement a given amount of exposure-bias correction is worth, and whether the industry
practice of tracking validation loss as a proxy for capability has a shelf life.

## Sufficient statistics and data reduction

### The bridge

A sufficient statistic compresses a dataset without losing the information needed to
estimate a parameter, and self-attention does the analogous job at inference time: it
compresses an arbitrarily long context into a fixed-size weighted summary that a later
layer can act on, which is exactly why KV-cache compression can throw away most cached
keys and values without much loss in output quality.

### The papers

- Xie, Raghunathan, Liang, and Ma, ["An explanation of in-context learning as implicit Bayesian inference"](https://arxiv.org/abs/2111.02080) (2021), models pretraining documents as generated from a latent concept and shows that a model trained to predict the next token must implicitly infer that concept from the prompt, which is a sufficiency argument: the prompt only matters through the statistic it induces over the latent concept.
- Zhang and Nanda, ["Towards best practices of activation patching in language models: metrics and methods"](https://arxiv.org/abs/2309.16042) (2023), documents how sensitive causal-tracing conclusions are to the choice of corruption distribution and metric, a reminder that a "sufficient" summary for one downstream task can be lossy for another.
- Devoto, Jeblick, and Jégou, ["Expected attention: KV cache compression by estimating attention from future queries distribution"](https://arxiv.org/abs/2510.00636) (2025), estimates which cached keys and values a future query is likely to attend to and drops the rest, an explicit bet that a small subset of the cache is a sufficient statistic for future generation.

### The open question

Classical sufficiency has a clean characterization through the factorization theorem.
Attention has no equivalent theorem: you don't have a way to certify that a given
KV-cache compression scheme preserves everything the downstream computation needs, only
empirical benchmarks that catch failures after the fact. A PhD student could look for a
task-agnostic sufficiency criterion for transformer intermediate representations, in the
spirit of the information bottleneck, that predicts which compression schemes will fail
before you run them.

## Expectation, moments, and concentration

### The bridge

Scaling laws are regressions on the expected loss, gradient noise scale is the variance
of the per-example gradient normalized by the squared mean gradient, and both quantities
only mean anything because concentration inequalities tell you how far a finite-batch
estimate can stray from the population value you actually want.

### The papers

- McCandlish, Kaplan, Amodei, and the OpenAI Dota team, ["An empirical model of large-batch training"](https://arxiv.org/abs/1812.06162) (2018), defines the gradient noise scale as the ratio of gradient variance to squared gradient norm and uses it to predict the critical batch size beyond which more data per step stops helping.
- Hoffmann et al., ["Training compute-optimal large language models"](https://arxiv.org/abs/2203.15556) (2022), fits the expected loss as a function of parameter count and token count and derives the compute-optimal frontier, correcting the earlier scaling exponents from Kaplan et al.
- Xu, Zhang, Sun, Zhou, Cao, and Aggarwal (2026) analyze how repeated model tuning against a fixed benchmark distorts the expectation you'd naively compute; see the discussion in the multiple testing section for the full citation, since the moment-based diagnostics it proposes overlap with concentration arguments.

### The open question

Gradient noise scale assumes the per-example gradients are close enough to independent
and identically distributed that a single variance-to-mean ratio is meaningful, but
mixture-of-experts routing, curriculum changes mid-run, and long-context batches with
correlated sequences all violate that assumption. Nobody has published a noise-scale
theory that handles routing-induced heterogeneity, so practitioners tune the critical
batch size for mixture-of-experts models by trial and error. That is an open regression
problem waiting for someone to model the batch as a mixture rather than an IID sample.

## Sampling distributions and estimators

### The bridge

A benchmark score is a sample mean over test items, so it has a sampling distribution
with a standard error, and reporting one seed's accuracy on 30 questions without a
confidence interval is the same statistical mistake as reporting a poll result without
a margin of error.

### The papers

- Miller, ["Adding error bars to evals: a statistical approach to language model evaluations"](https://arxiv.org/abs/2411.00640) (2024), treats each benchmark question as drawn from a super-population, derives clustered standard errors for eval scores, and shows that accounting for question-level clustering can inflate reported standard errors by up to 3 times compared to a naive calculation.
- A 2025 reproducibility study on reasoning benchmarks finds that pass@1 on AIME 2024 and AMC 2023 varies by 13 to 15 percentage points across random seeds alone, driven by the small number of test items; see ["A sober look at progress in language model reasoning: pitfalls and paths to reproducibility"](https://arxiv.org/abs/2504.07086) (2025).
- Alzahrani, Alyahya, and colleagues' line of work on prompt sensitivity, surveyed alongside ["On the stability of prompt ranking in large language model evaluation"](https://arxiv.org/abs/2606.24381) (2026), shows that which prompt template ranks highest can flip under a fixed evaluation budget, meaning the estimator itself, not just the underlying model, carries substantial sampling variance.

### The open question

Most public leaderboards still report a single number per model per benchmark, with no
standard error and no seed count. A PhD student could build a standardized variance
budget for LLM evaluation: given a fixed compute budget, how should you split it between
more test items, more seeds per item, and more prompt paraphrases to minimize the
variance of the model-ranking decision, not just the variance of the score itself.

## Hypothesis testing

### The bridge

Deciding whether a text was watermarked, whether a data point was in a model's training
set, or whether one model is really better than another are all instances of a
Neyman-Pearson hypothesis test, complete with a null distribution, a test statistic, a
p-value, and a false-positive rate you have to control.

### The papers

- Kirchenbauer, Geiping, Wen, Katz, Miers, and Goldstein, ["A watermark for large language models"](https://arxiv.org/abs/2301.10226) (2023), biases sampling toward a pseudo-random "green" token list and reduces detection to a one-sided test on the count of green tokens in a candidate text, with an explicit p-value under the null of unwatermarked text.
- Carlini, Chien, Nasr, Song, Terzis, and Tramèr, ["Membership inference attacks from first principles"](https://arxiv.org/abs/2112.03570) (2022), reframes membership inference as a likelihood-ratio test calibrated per example by shadow models, and shows that attacks should be evaluated at low false-positive rates rather than by average accuracy.
- Zhang, Lin, and Wan, ["PaCoST: paired confidence significance testing for benchmark contamination detection in large language models"](https://arxiv.org/abs/2406.18326) (2024), constructs a paired counterpart for each benchmark item and runs a significance test on the confidence gap between the original and the paraphrase, flagging contamination when the gap is implausibly large under the null of no memorization.
- Miller's ["Adding error bars to evals"](https://arxiv.org/abs/2411.00640) (2024), covered above, also argues for a paired t-test when comparing two models on the same question set, since it captures the correlation an unpaired test throws away.

### The open question

Watermark detection, membership inference, and contamination detection all run many
tests against the same model over its lifetime, yet almost none of the literature treats
detection as a sequential or repeated-testing problem with a global error budget. An
e-process-based framework, of the kind explored for online watermark detection, could
unify these three testing problems, but nobody has connected it to membership inference
or contamination detection specifically. That unification is open.

## Multiple testing and selective inference

### The bridge

A leaderboard that lets developers submit many model variants and report only the
best-scoring one is running an implicit multiple-comparisons procedure without a
correction, so the winning score is a biased estimate of that model's true population
performance, which is the winner's curse.

### The papers

- Singh, Nan, Wang, D'Souza, Kapoor, Üstün, Koyejo, Deng, Longpre, Smith, Ermis, Fadaee, and Hooker, ["The leaderboard illusion"](https://arxiv.org/abs/2504.20879) (2025), documents that a small number of providers privately test many variants on Chatbot Arena and disclose only the best-performing one, and that proprietary models receive disproportionately more comparison data than open-weight models, both of which distort the leaderboard through selection.
- Zrnic and Fithian, ["A flexible defense against the winner's curse"](https://arxiv.org/abs/2411.18569) (2024), formalizes the winner's curse for cherry-picked candidates in general and proposes a "zoom correction" that gives valid inference on the top performer's true population value, applicable to any setting where you pick the best of many candidates.
- Xu, Zhang, Sun, Zhou, Cao, and Aggarwal, ["Towards reliable LLM evaluation: correcting the winner's curse in adaptive benchmarking"](https://arxiv.org/abs/2605.05973) (2026), shows that reusing benchmark items during model tuning means the observed winning score no longer estimates fresh-data performance, and proposes a bootstrap-based selection-aware reporting protocol.

### The open question

Leaderboard operators face a real incentive problem: correcting for the winner's curse
shrinks the reported gap between the top few models, which is exactly the headline number
a leaderboard sells. Nobody has proposed a correction that both platform operators and
model developers would actually adopt, because it requires reporting a shrunken, less
flattering number by design. A viable mechanism design for public LLM leaderboards, one
that keeps incentives aligned while stopping score inflation, is unsolved.

## Bayesian inference

### The bridge

You can read a transformer's in-context learning as posterior updating over a latent task
or concept given the examples in the prompt, and the prompt tokens play the role of
observed data conditioning that posterior, an interpretation with real predictive power:
it explains sensitivity to example order and count as sensitivity to the amount of
posterior evidence.

### The papers

- Xie, Raghunathan, Liang, and Ma, ["An explanation of in-context learning as implicit Bayesian inference"](https://arxiv.org/abs/2111.02080) (2021), is the founding argument, casting in-context learning as inferring a shared latent concept across a pretraining corpus modeled as a hidden Markov model.
- Zhang, Zhang, Yang, and Wang, ["What and how does in-context learning learn? Bayesian model averaging, parameterization, and generalization"](https://arxiv.org/abs/2305.19420) (2023), shows that in-context learning implicitly implements Bayesian model averaging over the demonstrations, approximately parameterized by the attention mechanism itself, connecting this section back to the sufficient-statistics section.
- Leng, Huang, Zhu, and Huang, ["Taming overconfidence in LLMs: reward calibration in RLHF"](https://arxiv.org/abs/2410.09724) (2024), shows that reward models trained for RLHF are systematically biased toward high-confidence responses regardless of correctness, so RLHF-tuned models' verbalized confidence is no longer a calibrated posterior over correctness, and proposes two training-time corrections.

### The open question

The Bayesian story for in-context learning is derived under strong generative assumptions
(a hidden Markov model, a fixed latent-concept structure) that real pretraining corpora
don't satisfy. A PhD student could test how far the Bayesian predictions, such as
order-invariance under a well-specified posterior or the specific rate at which more
examples should sharpen the posterior, actually hold on production-scale models and real
task distributions, rather than the synthetic corpora used to derive the theory.

## Conformal prediction and distribution-free uncertainty

### The bridge

Conformal prediction wraps any model, however wrong, in a procedure that returns a
prediction set with a guaranteed coverage rate under only an exchangeability assumption,
and applying it to language generation turns "how confident is this answer" into "what is
the smallest claim I can make about this answer that I can still guarantee is correct."

### The papers

- Quach, Fisch, Schuster, Yala, Sohn, Jaakkola, and Barzilay, ["Conformal language modeling"](https://arxiv.org/abs/2306.10193) (2023), calibrates a stopping rule for sampling candidate generations so that the resulting set of outputs contains at least one admissible answer with a guaranteed probability.
- Mohri and Hashimoto, ["Language models with conformal factuality guarantees"](https://arxiv.org/abs/2402.10978) (2024), progressively backs off claims in a generated answer, using entailment to remove specific but unsupported details, until the output meets a user-specified factuality guarantee.
- Rubashevskii, Piatrashyn, Nakov, and Panov, ["Adaptive conformal prediction for improving factuality of generations by large language models"](https://arxiv.org/abs/2604.13991) (2026), extends conformal score calibration to be prompt-conditional, improving coverage that holds not just on average but within specific question types.

### The open question

Conformal guarantees rely on exchangeability between your calibration set and your test
queries, but production LLM traffic drifts: new topics, adversarial users, and shifting
question distributions all break exchangeability silently. There's no deployed,
production-grade method for detecting when a conformal factuality guarantee has silently
stopped holding because the calibration set has gone stale, which leaves a real gap
between the theory's guarantee and what a deployed system can actually promise a user.

## Bradley-Terry models and preference learning

### The bridge

RLHF reward models and DPO both start from the same statistical object, the Bradley-Terry
model of pairwise comparison, which converts "response A beats response B" votes into a
scalar strength for each response through a logistic likelihood, and Chatbot Arena runs
the identical model at the scale of an entire leaderboard.

### The papers

- Rafailov, Sharma, Mitchell, Ermon, Manning, and Finn, ["Direct preference optimization: your language model is secretly a reward model"](https://arxiv.org/abs/2305.18290) (2023), shows that the Bradley-Terry preference likelihood can be rewritten so that its maximum-likelihood solution is a closed-form function of the policy itself, eliminating the separate reward-modeling step of RLHF.
- Chiang, Zheng, Sheng, Angelopoulos, Li, Li, Zhang, Zhu, Jordan, Gonzalez, and Stoica, ["Chatbot Arena: an open platform for evaluating LLMs by human preference"](https://arxiv.org/abs/2403.04132) (2024), documents the platform's move from online Elo updates to a Bradley-Terry maximum-likelihood fit over all pairwise votes, because the latter is a more statistically stable estimator of model strength than sequential Elo updates.
- A 2024 line of work on generalizing the reward model, summarized in ["Beyond Bradley-Terry models: a general preference model for language model alignment"](https://arxiv.org/abs/2410.02197), points out that Bradley-Terry assumes preferences are transitive and driven by a single latent scalar per response, an assumption that breaks when annotators disagree systematically or preferences are cyclic.

### The open question

Bradley-Terry assumes a single global strength parameter per model or response, but
human preference is heterogeneous: different annotator populations can have contradictory
preferences that a single scalar averages away. Extending Chatbot Arena's estimator to a
mixed-membership or annotator-random-effects model, one that reports a preference
distribution instead of a single Elo-like number, is a concrete, tractable statistics
problem that current leaderboards don't solve.

## Estimation and importance sampling

### The bridge

Policy-gradient methods for LLM post-training, from REINFORCE through GRPO, are Monte
Carlo estimators of an expectation over generations, so every trick for reducing
estimator variance in classical statistics, control variates, baselines, and importance
weighting, reappears as a named RL technique, and speculative decoding is exactly a
rejection-sampling algorithm that guarantees an unbiased sample from the target model's
distribution.

### The papers

- Shao, Wang, Zhu, Xu, Song, Bi, Zhang, Zhang, Li, Wu, and Guo, ["DeepSeekMath: pushing the limits of mathematical reasoning in open language models"](https://arxiv.org/abs/2402.03300) (2024), introduces Group Relative Policy Optimization, which replaces a learned value-function baseline with the empirical mean reward across a sampled group of completions for the same prompt, an explicit control-variate construction that removes the need to train a critic.
- Leviathan, Kalman, and Matias, ["Fast inference from transformers via speculative decoding"](https://arxiv.org/abs/2211.17192) (2022), proves that a modified rejection-sampling rule, accepting a small model's draft token with a probability set by the ratio of the target and draft likelihoods, produces samples exactly distributed as the target model, giving a 2 to 3 times speedup with no change to the output distribution.
- A 2026 analysis of GRPO's off-policy behavior, ["Group-relative REINFORCE is secretly an off-policy algorithm: demystifying some myths about GRPO and its friends"](https://arxiv.org/abs/2509.24203), shows that once a policy is updated for multiple steps on the same sampled group, the group-mean baseline is really an importance-weighted off-policy estimator in disguise, and analyzes when this introduces bias.

### The open question

GRPO's group-mean baseline reduces variance cheaply, but it also couples the baseline to
the same batch used for the gradient estimate, which can introduce a subtle bias that the
original paper doesn't quantify. A clean, finite-sample bias-variance decomposition for
group-relative baselines, comparable to what's known for classical leave-one-out
baselines in Monte Carlo estimation, is missing and would tell practitioners how large a
group size actually buys them.

## Causal inference

### The bridge

Activation patching, ablation studies, and causal tracing in interpretability research
are all applications of the potential-outcomes framework to a neural network's internal
activations: you intervene on one activation while holding the rest of the computation
fixed, and read the change in output as an estimate of that activation's causal effect.

### The papers

- Zhang and Nanda, ["Towards best practices of activation patching in language models: metrics and methods"](https://arxiv.org/abs/2309.16042) (2023), shows that the choice of corruption distribution and evaluation metric changes which components activation patching identifies as causally important, a direct analogue of choosing the wrong counterfactual distribution in a causal estimate.
- Heimersheim and Nanda, ["How to use and interpret activation patching"](https://arxiv.org/abs/2404.15255) (2024), works through the mechanics of computing a causal effect at a single activation and details the specific pitfalls, such as confounding between the metric and the intervention, that make a patching result hard to interpret as a clean causal effect.
- A 2026 analysis, ["The curse of multiple mediators: hidden interaction effects in activation patching"](https://arxiv.org/abs/2606.27510), shows that when an effect flows through more than one mediating component, single-site activation patching can badly misattribute the total causal effect, echoing the classical causal-mediation problem of multiple, interacting mediators.

### The open question

Mechanistic interpretability borrows the language of causal inference (intervention,
mediation, ablation) but rarely borrows its identification machinery: assumptions like no
unmeasured confounding or well-defined potential outcomes are almost never stated
explicitly for a patching experiment. Formalizing activation patching as a causal
mediation analysis, with an explicit causal graph and identification assumptions stated
up front, would let a PhD student determine which published circuit-discovery claims
survive under a proper causal identification argument, and which don't.

## Regression and regularization

### The bridge

LoRA constrains a fine-tuning update to a low-rank subspace, which is a hard regression
constraint in the same family as ridge regression's shrinkage, and a scaling law is
nothing more than a regression of loss on model size and data size, so the debate over
which power-law form fits best is an ordinary model-selection debate in regression
clothing.

### The papers

- Hu, Shen, Wallis, Allen-Zhu, Li, Wang, Wang, and Chen, ["LoRA: low-rank adaptation of large language models"](https://arxiv.org/abs/2106.09685) (2021), constrains the fine-tuning weight update to a low-rank factorization, motivated by the empirical claim that the update has low intrinsic rank, and shows this constraint matches full fine-tuning quality with far fewer trained parameters.
- D'Angelo, Andriushchenko, Varre, and Flammarion, ["Why do we need weight decay in modern deep learning?"](https://arxiv.org/abs/2310.04415) (2023), shows that for underparameterized models such as production LLMs, weight decay's practical benefit comes from balancing a bias-variance tradeoff during stochastic optimization, not from the classical regularization story of shrinking toward zero to control variance.
- Pearce and Song, ["Reconciling Kaplan and Chinchilla scaling laws"](https://arxiv.org/abs/2406.12907) (2024), re-derives both sets of published scaling exponents from the same data and shows the apparent disagreement between the two original regressions traces to a specific methodological choice in how each paper fit its power law, which is a case study in how sensitive a scaling-law regression is to fitting procedure.

### The open question

Scaling-law papers routinely fit a handful of parametric power-law forms and pick
whichever minimizes held-out error, without reporting confidence intervals on the fitted
exponents or a principled model-selection criterion for choosing the functional form. A
PhD student could bring standard regression diagnostics, confidence intervals on the
exponents, residual analysis across the fitted range, and out-of-range extrapolation
error, to bear on published scaling laws, and check how much of the compute-optimal
frontier debate would resolve if every published fit reported its uncertainty.
