---
tier: research
minutes: 16
sources:
  - "Ramdas, Grünwald, Vovk, and Shafer (2023), Game-theoretic statistics and safe anytime-valid inference"
  - "Caprio, Sultana, Elia, and Cuzzolin (2024), Credal learning theory"
  - "Du, Torroba Hennigen, Pimentel, Meister, Eisner, and Cotterell (2023), A measure-theoretic characterization of tight language models"
  - "Parupudi, Ponnada, Kaushal, Parupudi, Dasari, and Bulusu (2026), Before and after temperature: a distributional view of creative LLM generation"
questions:
  - q: "Why does a game-theoretic probability foundation give anytime-valid guarantees that a fixed-sample measure-theoretic test does not?"
    a: "A measure-theoretic test fixes a sample size n in advance and controls the probability of a false rejection under that one sampling plan; checking the p-value at every intermediate n and stopping the first time it looks significant inflates the true error rate, because the guarantee was never stated for a random, data-dependent stopping time. A game-theoretic test instead constructs a nonnegative process that is a supermartingale under the null, so that Ville's inequality bounds the probability the process ever exceeds a threshold, at any stopping time rather than at one fixed n chosen beforehand. The guarantee is built into the object itself rather than into a sampling plan someone has to commit to and never revisit."
  - q: "What does a credal set add that a single probability measure cannot represent?"
    a: "A single probability measure commits to exact numbers for every event, which claims a precision the evidence may not support: if you genuinely do not know whether a coin's bias is 0.4 or 0.6, reporting P(heads) = 0.5 hides that ambiguity behind a number that looks as confident as if you had measured the coin precisely. A credal set is a convex set of probability measures consistent with the evidence, so an event can carry a lower and an upper probability instead of one number, and the width between them is a report of how much the ambiguity itself matters, which collapses to a single measure exactly when the evidence pins one down."
  - q: "What does it mean for a language model to be non-tight, and why can this matter in practice rather than only in theory?"
    a: "A language model defines a probability measure over strings by chaining conditional next-token probabilities, and it is tight when that measure assigns probability 1 to the set of finite strings, with no mass leaking onto infinite sequences. A non-tight model has some positive probability of generating forever, which means naive algorithms that sample until an end-of-sequence token appears can fail to terminate with positive probability, and Markov chain Monte Carlo procedures built on top of the model's distribution can be built on a measure that secretly does not sum to 1 over the intended outcome space."
  - q: "In what precise sense does temperature reshape the measure a language model induces, rather than merely make outputs 'more random'?"
    a: "At each step the model outputs a probability vector over the vocabulary; temperature T replaces each probability p with p^(1/T), renormalised to sum to 1, which is a power transformation of the measure at that single step, not an addition of noise to it. Composed across many generation steps, this per-token reshaping compounds into a different measure over entire sequences, one that redistributes mass away from the model's single most likely continuation and toward continuations the model considered less likely, and quantifying exactly how far that compounded measure sits from the original is an active empirical question rather than a settled formula."
---

The axioms, the $\sigma$-field, and the measurable-map definition of a random
variable from the tier below are not in dispute; they have been the working
foundation of probability since Kolmogorov fixed them in 1933, and no
competing account has displaced them for the problems this book solves.
What stays open is whether that foundation is the only useful one, and what
happens when you apply it to an object, such as the set of every string a
language model can produce, that measure theory was not built with in mind.

## What is settled

A probability space $(\Omega, \mathcal{F}, P)$, built from the three
Kolmogorov axioms on a $\sigma$-field, is the account every result in this
book, and almost every result in modern statistics, is stated against. The
Carathéodory extension theorem and the $\pi$-$\lambda$ theorem settle when a
measure exists and when it is unique, the Vitali construction settles why the
full power set cannot always serve as the event space, and Kolmogorov's
zero-one law settles why some events must have probability exactly 0 or 1
before any calculation identifies which. None of this is where current
research sits.

## Open questions

**Is the measure-theoretic frequentist guarantee the right one for sequential
data?** Classical hypothesis tests and confidence intervals assume a sample
size fixed before data collection, and checking a result repeatedly as data
arrives invalidates that guarantee. Ramdas, Grünwald, Vovk, and Shafer's
[Game-theoretic statistics and safe anytime-valid inference](https://arxiv.org/abs/2210.01948)
(2023) rebuilds inference on nonnegative supermartingales and Ville's maximal
inequality, and shows the resulting tests remain valid at any stopping time.
The open part is how far the betting formulation extends past sums of bounded
variables toward the general estimands the rest of this book covers, without
losing the tightness that makes fixed-$n$ theory competitive when nobody peeks
early.

**What should "probability" mean when the evidence does not pin down one
measure?** A single number $P(A)$ asserts a precision that a small or
ambiguous dataset may not support. Caprio, Sultana, Elia, and Cuzzolin's
[Credal learning theory](https://arxiv.org/abs/2402.00957) (2024) replaces the
single data-generating distribution assumed by classical statistical learning
theory with a credal set, a convex set of plausible distributions, and derives
generalisation bounds for a learner facing that whole set rather than one
member of it. Which classical results survive the move from a measure to a
set of measures, and which need new proofs, is unresolved for most of the
statistics curriculum.

**Does a trained language model actually define a probability measure, in the
sense this chapter requires?** A sequence model generates one token at a time
from a conditional distribution, and the chain of those conditionals only
defines a probability measure over finite strings if no probability mass
leaks onto the event of generating forever. Du, Torroba Hennigen, Pimentel,
Meister, Eisner, and Cotterell's
[A measure-theoretic characterization of tight language models](https://arxiv.org/abs/2212.10502)
(2023) proves several common model families are tight in this sense, but the
result is architecture-specific, and no general, checkable criterion covers
every training procedure, including models augmented with tool calls or
unbounded scratch space that can run without terminating.

**How does temperature's per-token reshaping compound across a full
generation?** Sampling temperature raises each token probability to a power
and renormalises, a well-understood transformation at a single step. Holtzman,
Buys, Du, Forbes, and Choi's
[The curious case of neural text degeneration](https://arxiv.org/abs/1904.09751)
(2020) shows that greedy and low-temperature decoding concentrate probability
mass in ways that produce degenerate, repetitive text, while Parupudi,
Ponnada, Kaushal, Parupudi, Dasari, and Bulusu's
[Before and after temperature: a distributional view of creative LLM generation](https://arxiv.org/abs/2606.01451)
(2026) measures how far temperature pushes the per-token distribution from
the model's own belief and ties that shift to human judgements of output
quality. What is missing is a theory of the compounded, sequence-level
measure: temperature is defined and understood one token at a time, and how
its effect accumulates over hundreds of autoregressive steps is measured
empirically per model rather than derived.

## How to think about this

A foundational question in probability is rarely "is this true", since the
Kolmogorov axioms settle truth once you accept them; it is "which structure
does this claim actually need", and researchers here spend most of their
effort finding the weakest hypothesis a result survives on. Ville's theorem,
that an event has probability 0 exactly when some nonnegative martingale
diverges to infinity on it, is the paradigm case: it takes a measure-theoretic
statement and rewrites it as a statement about a betting strategy, and once
you have that translation, questions about stopping times, which are
awkward in the measure-theoretic picture, become questions about a wealth
process, which are not.

The credal and imprecise-probability literature runs the same move in a
different direction: instead of asking what a single measure can express, it
asks what a whole set of measures preserves. A good question in this area
names a classical result and asks whether it has a "for every measure in the
set" version, a "for the worst measure in the set" version, or no coherent
version at all. Proofs lean on convexity, since a credal set is typically
required to be convex, and on tracking which classical arguments used
linearity of expectation in a way a set-valued expectation cannot support.

The language-model questions above are unusual for this list because the
object under study was not designed with any measure-theoretic property in
mind, and tightness or its failure is a consequence of architecture choices
nobody optimised for. The research move is to state the property you want,
such as tightness, as a mathematical condition on the model's conditional
distributions, then check which architectures satisfy it, treating the model
as a mathematical object to be characterised rather than a black box to be
benchmarked. A result becomes publishable here when it turns an empirical
observation, such as a model occasionally generating without stopping, into a
provable dichotomy naming which model families can and cannot do that.

## In modern machine learning

A trained autoregressive model is a probability measure over token sequences
by construction, built one conditional factor at a time, and every question
this chapter asks about measures reappears for it. Whether that measure
assigns all its mass to finite strings is the tightness question Du and
colleagues answer for specific architectures in
[A measure-theoretic characterization of tight language models](https://arxiv.org/abs/2212.10502);
a model that fails to be tight is a model whose "probability of ever stopping"
is a well-posed question with an answer below 1.

Sampling temperature is where the induced measure is deliberately altered
before use. [The curious case of neural text degeneration](https://arxiv.org/abs/1904.09751)
shows that sampling directly from the model's own measure at low temperature
concentrates mass on repetitive continuations, which is why nucleus sampling
truncates the measure to its top probability mass before renormalising rather
than reshaping it by a power transform.
[Before and after temperature](https://arxiv.org/abs/2606.01451) treats the
gap between the pre- and post-temperature measures at each step as a signal
in its own right, and finds it predicts human judgements of output quality
better than entropy or perplexity computed from either measure alone.

Uncertainty quantification for deep networks is where credal sets have found
their clearest machine learning use.
[Credal learning theory](https://arxiv.org/abs/2402.00957) replaces the
assumption that training and deployment data come from one fixed distribution
with a credal set of distributions consistent with the observed training
sets, and derives generalisation guarantees that hold across the whole set,
addressing domain-shift failures a single-measure analysis cannot see coming.
As of 2026, connecting that framework to the tightness and temperature
questions above, treating a language model's sequence measure
itself as uncertain rather than fixed, remains an open combination nobody has
carried out.

## Where to start reading

- Ramdas, Grünwald, Vovk, and Shafer,
  [Game-theoretic statistics and safe anytime-valid inference](https://arxiv.org/abs/2210.01948)
  (2023). The martingale-based alternative to fixed-$n$ measure-theoretic
  testing, and where Ville's inequality does its work.
- Waudby-Smith and Ramdas,
  [Estimating means of bounded random variables by betting](https://arxiv.org/abs/2010.09686)
  (2024). A concrete instance of the betting framework, built into confidence
  sequences that stay valid under continuous monitoring.
- Caprio, Sultana, Elia, and Cuzzolin,
  [Credal learning theory](https://arxiv.org/abs/2402.00957) (2024). Statistical
  learning theory rebuilt on convex sets of measures instead of one fixed
  distribution.
- Du, Torroba Hennigen, Pimentel, Meister, Eisner, and Cotterell,
  [A measure-theoretic characterization of tight language models](https://arxiv.org/abs/2212.10502)
  (2023). What it takes for an autoregressive model's induced measure to sum
  to 1 over finite strings.
- Holtzman, Buys, Du, Forbes, and Choi,
  [The curious case of neural text degeneration](https://arxiv.org/abs/1904.09751)
  (2020). Why sampling directly from a language model's own measure produces
  worse text than reshaping it first.
- Parupudi, Ponnada, Kaushal, Parupudi, Dasari, and Bulusu,
  [Before and after temperature: a distributional view of creative LLM generation](https://arxiv.org/abs/2606.01451)
  (2026). A measurement of how far temperature moves the per-token measure,
  and what that movement predicts.
