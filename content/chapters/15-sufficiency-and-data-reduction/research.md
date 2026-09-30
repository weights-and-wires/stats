---
tier: research
minutes: 18
sources:
  - "Tishby, Pereira, and Bialek (1999), The information bottleneck method"
  - "Tishby and Zaslavsky (2015), Deep learning and the information bottleneck principle"
  - "Saxe et al. (2018), On the information bottleneck theory of deep learning"
  - "Xie et al. (2021), An explanation of in-context learning as implicit Bayesian inference"
  - "Zhang and Nanda (2023), Towards best practices of activation patching in language models: metrics and methods"
  - "Devoto, Jeblick, and Jégou (2025), Expected attention: KV cache compression by estimating attention from future queries distribution"
  - "Zhang, Duchi, Jordan, and Wainwright (2013), Information-theoretic lower bounds for distributed statistical estimation with communication constraints"
questions:
  - q: "Why doesn't the factorisation theorem have an equivalent for judging whether a KV-cache compression scheme keeps everything a later layer needs?"
    a: "The factorisation theorem certifies sufficiency against a declared likelihood $f(x;\\theta)$ and a named parameter $\\theta$. A transformer's cache compression scheme has neither: the mapping from context to cached keys and values was learned by gradient descent on a proxy loss, and there is no stated $\\theta$ the cache is supposed to be sufficient for, only whatever a future query happens to need. Devoto, Jeblick, and Jégou's cache-compression method bets that a subset of the cache carries what future attention needs, and validates the bet with output-quality benchmarks rather than a certifying theorem, because no such theorem is available."
  - q: "Why did the information bottleneck's claimed 'compression phase' turn out not to be a general property of deep networks?"
    a: "Tishby and Zaslavsky's original account claimed that training passes through a fitting phase and then a compression phase in which the mutual information between a hidden layer and the input drops, and attributed the second phase to the diffusion-like behaviour of stochastic gradient descent. Saxe and colleagues show the compression phase appears only for certain nonlinearities, notably double-saturating ones like tanh, and traces to how those nonlinearities squash activations into a bounded range, not to gradient noise. It is a property of the activation function, not the generic behaviour the original theory claimed."
  - q: "In the reading of in-context learning as implicit Bayesian inference, what plays the role of a sufficient statistic?"
    a: "Xie and colleagues model each pretraining document as generated from a latent concept, so a prompt's exact wording matters to the model only through what it implies about that latent concept, exactly the sufficiency pattern of a sample mattering only through a reduced summary. The difference from the classical setting is that there is no declared family $\\{P_\\theta\\}$ the concept indexes; the family is whatever structure pretraining induced, so the sufficiency claim is a modelling assumption about the pretraining distribution, not a checkable algebraic fact."
  - q: "Why can't a communication-constrained estimation problem simply use the classical sufficient statistic?"
    a: "A classical sufficient statistic can require sending an unboundedly growing summary as the sample size $n$ grows, such as a full histogram or an exact real-valued sum, and a distributed setting with a fixed per-machine bit budget $B$ may not be able to transmit it. Zhang, Duchi, Jordan, and Wainwright study exactly this regime, deriving minimax risk lower bounds as a function of $B$, and show that below the communication a full sufficient statistic would need, no estimator can match the risk that unlimited communication allows. The loss is not a shortcoming of a particular estimator; it is a property of the budget."
---

The framework this chapter built is not in dispute. Sufficiency, the
factorisation theorem, Rao-Blackwell, completeness, Lehmann-Scheffé, and the
Cramér-Rao bound form one of the most complete corners of classical
statistics: give a parametric family with a workable likelihood, and the
theory says exactly which numbers to keep, how to turn an honest guess into
the best possible one, and how good that guess can ever get. What is not
settled is what any of this means once there is no stated family and no
likelihood to factorise, which is the situation for almost every large
representation a modern machine learning system builds.

## What is settled

A statistic $T$ is sufficient for $\theta$ exactly when the factorisation
$f_\theta(x) = g_\theta(T(x))h(x)$ holds, and minimal sufficiency,
completeness, and the Lehmann-Scheffé theorem together identify a single
best unbiased estimator whenever one exists. The Cramér-Rao bound certifies
how good that estimator is against every unbiased competitor, under
regularity conditions that fail in identifiable and well-understood ways,
such as a support that depends on the parameter. None of this is where the
open questions below live.

## Open questions

**A certificate for approximate sufficiency in learned representations.**
Classical sufficiency has the factorisation theorem: a clean algebraic check
against a declared likelihood. Attention and its compressed variants have no
equivalent. [Expected attention: KV cache compression by estimating attention
from future queries distribution](https://arxiv.org/abs/2510.00636) (Devoto, Jeblick, and
Jégou, 2025) estimates which cached keys and values a future query will
attend to and drops the rest, an explicit bet that a subset of the cache
approximates sufficiency for whatever computation comes next. The bet is
checked empirically, after the fact, because there is no $\theta$ the cache
is declared sufficient for and no theorem to certify the claim in advance.
Finding a task-agnostic sufficiency criterion for transformer intermediate
representations, one that predicts which compression schemes will fail before
you run them, is open.

**Whether representation compression in deep networks is the phenomenon it
was claimed to be.** [Deep learning and the information bottleneck
principle](https://arxiv.org/abs/1503.02406) (Tishby and Zaslavsky, 2015)
proposed that hidden layers pass through a compression phase, measurable as
falling mutual information with the input, and tied it to the mechanics of
stochastic gradient descent. [On the information bottleneck theory of deep
learning](https://iopscience.iop.org/article/10.1088/1742-5468/ab3985) (Saxe
and colleagues, 2018) shows the phase depends on the activation function
rather than being general, and that mutual information in a deterministic,
continuous-valued network is not even well defined without adding noise or
discretising first. Whether an information-theoretic notion of compression
can be made precise enough, and general enough, to explain generalisation in
deep networks is unresolved.

**What sufficiency means without a parametric model.** [An explanation of
in-context learning as implicit Bayesian inference](https://arxiv.org/abs/2111.02080)
(Xie and colleagues, 2021) treats a prompt as mattering to a language model
only through the latent concept it implies, a sufficiency-shaped claim made
about a family nobody declared: whatever structure the pretraining
distribution happened to induce. The claim cannot be checked directly,
because the true generative process behind a pretraining corpus is unknown,
so it functions as a modelling assumption rather than a checkable fact. A
notion of sufficiency that does not presuppose a declared family, and a way
to test it against real training corpora, is open.

**Sufficiency under a communication or memory budget.**
[Information-theoretic lower bounds for distributed statistical estimation
with communication constraints](https://proceedings.neurips.cc/paper/2013/hash/d6ef5f7fa914c19931a55bb262ec879c-Abstract.html)
(Zhang, Duchi, Jordan, and Wainwright, 2013) shows that a fixed bit budget can
force an estimator below what the classical sufficient statistic would need
to transmit, and derives the resulting minimax risk as a function of the
budget. The gap between what a sufficient statistic costs to send and what a
budget allows is exact in their framework for the models they study;
extending it to the architectures and cache-eviction schemes used in large
models, where the "communication" is a KV cache rather than a message
between machines, is open.

## How to think about this

The research move on this topic starts by asking what theorem you would need
before trusting a compression, and noticing when no such theorem exists. A
benchmark showing that a compressed cache or a pruned representation performs
as well as the original is evidence, not a certificate: it holds for the
tasks tested and can fail silently on a task nobody tried.

A second move is to look for the object playing the role of $\theta$ even
when nobody wrote a likelihood down. Xie and colleagues' latent concept is
this move: naming an unobserved variable that a sufficiency-shaped claim can
be stated about, even without a declared parametric family, turns a vague
intuition ("the model seems to compress the prompt into what matters") into
a claim that can at least be examined, if not yet proven.

A result becomes publishable here in one of two ways: it produces a checkable
certificate, an analogue of the factorisation theorem for a setting that
lacked one, or it proves a lower bound showing that no procedure can do
better under stated constraints, the way Zhang, Duchi, Jordan, and Wainwright
bound what any communication-limited estimator can achieve. Lower bounds
carry particular weight in a field crowded with proposed compression schemes,
because a bound retires every future method that cannot beat it, while a
single working example only adds one more data point to a pile of anecdotes.

## In modern machine learning

The classical object is the sufficient statistic: a fixed-size summary that
a declared likelihood needs, and nothing more. Several strands of current
research are, in substance, asking what that object becomes once the
likelihood is gone and a neural network stands in its place.

**Self-attention as an approximate sufficient statistic for context.** Xie
and colleagues' account of in-context learning reads a prompt as mattering
only through the posterior it induces over a latent task, which is the
sufficiency pattern (the data matters only through a reduced summary)
transplanted to a setting with no declared parameter. [What and how does
in-context learning learn? Bayesian model averaging, parameterization, and
generalization](https://arxiv.org/abs/2305.19420) (Zhang and colleagues, 2023)
pushes the same idea further, arguing that the attention mechanism
approximately parameterises this Bayesian model averaging.

**KV-cache compression as lossy reduction with a measurable cost.** Devoto, Jeblick, and
Jégou's cache-eviction method drops most of the stored keys and values
and keeps only what a predicted future query is likely to attend to, trading
classical sufficiency's exact guarantee for an empirical one measured in
output quality. The classical object became a cache-eviction heuristic: the
guarantee that made a sufficient statistic trustworthy did not survive the
transition.

**Task-specificity, rediscovered.** [Towards best practices of activation
patching in language models: metrics and methods](https://arxiv.org/abs/2309.16042)
(Zhang and Nanda, 2023) shows that a summary of a network's internal state
that looks reliable for one causal-tracing metric can mislead a different
one, which restates a fact this chapter proved formally: sufficiency is
always sufficiency for one named parameter, never a general licence to
compress. Without a named parameter, a compressed representation carries no
guarantee about which downstream questions it can still answer.

**The information bottleneck as the historical bridge.** Tishby and
Zaslavsky's proposal that a network learns to compress its input down to
what a downstream task needs is the direct descendant of sufficiency's
compress-without-loss idea, extended from an exact algebraic statement to an
information-theoretic one about layers of a trained network. Saxe and
colleagues' rebuttal is the reminder that the extension has not yet earned
the same certainty the classical theorem has: as of 2026, whether a
principled compression theory for deep networks exists is still contested.

## Where to start reading

- Tishby, Pereira, and Bialek, [The information bottleneck
  method](https://arxiv.org/abs/physics/0004057) (1999). The original
  formulation of compressing a variable while keeping what it predicts about
  another, the direct ancestor of the deep learning claims that followed.
- Tishby and Zaslavsky, [Deep learning and the information bottleneck
  principle](https://arxiv.org/abs/1503.02406) (2015). The paper that
  proposed a compression phase in trained networks, and the claim the field
  has spent a decade testing.
- Saxe and colleagues, [On the information bottleneck theory of deep
  learning](https://iopscience.iop.org/article/10.1088/1742-5468/ab3985)
  (2018). The rebuttal: which of the original claims survive scrutiny, and
  which turn out to depend on the choice of activation function.
- Xie, Raghunathan, Liang, and Ma, [An explanation of in-context learning as
  implicit Bayesian inference](https://arxiv.org/abs/2111.02080) (2021). A
  sufficiency-shaped argument for in-context learning, built without a
  declared parametric family.
- Zhang and Nanda, [Towards best practices of activation patching in language
  models: metrics and methods](https://arxiv.org/abs/2309.16042) (2023). A
  concrete demonstration that a summary sufficient for one downstream metric
  can be lossy for another.
- Devoto, Jeblick, and Jégou, [Expected attention: KV cache compression by
  estimating attention from future queries distribution](https://arxiv.org/abs/2510.00636)
  (2025). Lossy data reduction on a running transformer, evaluated by output
  quality rather than by a sufficiency theorem.
- Zhang, Duchi, Jordan, and Wainwright, [Information-theoretic lower bounds
  for distributed statistical estimation with communication
  constraints](https://proceedings.neurips.cc/paper/2013/hash/d6ef5f7fa914c19931a55bb262ec879c-Abstract.html)
  (2013). What sufficiency costs to communicate, and what a fixed budget
  forces you to give up.
