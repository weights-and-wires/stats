---
tier: research
minutes: 19
sources:
  - "Sur and Candès (2019), A modern maximum-likelihood theory for high-dimensional logistic regression"
  - "Varin, Reid, and Firth (2011), An overview of composite likelihood methods"
  - "Bachmann and Nagarajan (2024), The pitfalls of next-token prediction"
  - "Kaplan et al. (2020), Scaling laws for neural language models"
questions:
  - q: "In the high-dimensional logistic regression result, what breaks in the classical proof of asymptotic normality once $p/n \\to \\kappa \\in (0,1)$?"
    a: "The classical proof Taylor-expands the score equation around the truth and discards the remainder as asymptotically negligible, which is valid only when the number of parameters stays fixed while $n$ grows. Once $p$ grows proportionally with $n$, that remainder does not vanish, and Sur and Candès show the maximum likelihood estimator is biased and more variable than the classical formula $1/(nI(\\theta))$ predicts, with an exact correction that depends on the ratio $\\kappa$."
  - q: "Why does a composite likelihood estimator need the Godambe information rather than the ordinary Fisher information for its variance?"
    a: "The ordinary information equality, $-\\mathbb{E}[\\ell''] = \\operatorname{Var}(\\ell')$, relies on the score coming from the true joint likelihood. A composite likelihood sums the scores of overlapping subsets of the data, so its pieces are correlated rather than being the clean sum of independent contributions the true score would give, and the two sides of the information equality no longer agree. The Godambe information, a sandwich-style quantity built from both the expected curvature and the variance of the composite score, replaces it and stays valid despite that correlation."
  - q: "Why can a language model reach near-zero training loss and still fail at the task that loss was meant to measure?"
    a: "Training loss measures next-token likelihood under teacher forcing, where the model always conditions on the true history. Generation feeds the model its own previous outputs instead, so a small per-token error can compound across a long sequence in a way teacher-forced training never penalises. Bachmann and Nagarajan construct a minimal planning task where exactly this happens: training likelihood goes to near zero while autoregressive generation still fails, showing that a likelihood-based training signal and downstream task success are not the same target."
  - q: "What does 'Neyman-orthogonal' mean in the double machine learning framework, and why does it matter when the nuisance function is estimated by machine learning?"
    a: "A moment condition is Neyman-orthogonal when its derivative with respect to the nuisance function is zero at the truth, so a small error in the estimated nuisance contributes only a second-order error to the target parameter rather than a first-order one. This matters because machine learning nuisance estimators typically converge at slower-than-$\\sqrt n$ rates; without orthogonality that slow nuisance error would swamp the target estimate, but with it, a nuisance error of order $r_n$ costs only $O(r_n^2)$, small enough for the target parameter to remain $\\sqrt n$-consistent."
---

The likelihood theory built at the postgraduate tier, the score identity,
consistency by a Kullback-Leibler argument, and asymptotic normality with
variance $1/I(\theta)$, holds for a fixed, finite number of parameters as the
sample size grows without bound, and it is settled to the point of being a
textbook chapter rather than a research question. Two things are not settled.
One is what happens when the number of parameters grows alongside the sample,
which the Neyman-Scott example showed can break consistency outright and
which today's high-dimensional models push far further. The other is what
"likelihood" means once the object you are fitting has no probability density
in a tractable closed form, which describes most of contemporary machine
learning.

## What is settled

For a fixed-dimensional, identifiable, regular model, the maximum likelihood
estimator is consistent, asymptotically normal with variance $1/(nI(\theta))$,
and invariant under reparameterisation, and the sandwich variance repairs its
standard errors under misspecification. None of that is where the open
questions in this chapter live; they live in what happens as those
assumptions — fixed dimension, a closed-form likelihood, a well-specified
generative model — are removed one at a time.

## Open questions

**When the parameter count grows with the sample.** Classical asymptotic
normality assumes the number of parameters $p$ is fixed while $n \to \infty$.
In logistic regression with $p/n$ converging to a fixed ratio $\kappa \in
(0,1)$, [Sur and Candès (2019)](https://www.pnas.org/doi/10.1073/pnas.1810420116)
prove that the maximum likelihood estimator is biased, its variance is
inflated beyond what the classical formula predicts, and the likelihood-ratio
test is not asymptotically chi-squared. The result is exact rather than a
rate, derived from a system of nonlinear equations fixed by $\kappa$ and the
signal strength, and it is hard because the postgraduate tier's Taylor
expansion breaks down: the remainder terms it discards are no longer
negligible once $p$ and $n$ are comparable. Extending the exact
characterisation beyond logistic regression to other generalised linear
models, without redoing the underlying leave-one-out analysis for each one, is
open.

**Composite likelihood when the full likelihood is not tractable.** For
spatial, network, or longitudinal data, the full joint likelihood requires a
high-dimensional integral or an intractable normalising constant, and [Varin,
Reid, and Firth (2011)](https://www3.stat.sinica.edu.tw/sstest/j21n1/j21n11/j21n11.html)
survey the composite likelihood alternative: multiply together the likelihoods
of small subsets of the data, pairs, or low-order marginals, that stay
computable even when the joint distribution does not. The resulting estimator
is consistent but no longer efficient, and its variance needs the Godambe
information sandwich rather than the ordinary Fisher information, because the
score contributions from overlapping subsets are correlated. Choosing which
subsets to include, and how to weight them, trades computability against
efficiency in a way that has no general optimality theory, only
problem-specific heuristics.

**A tight bound from likelihood to generation quality.** Training a language
model by cross-entropy is maximum likelihood estimation of the next-token
distribution under teacher forcing, and [Bachmann and Nagarajan
(2024)](https://arxiv.org/abs/2403.06963) construct a minimal planning task
where a model drives that training likelihood to near zero while still
failing to generate a correct sequence at deployment, because deployment
compounds errors autoregressively in a way the training objective never sees.
Nobody has a non-vacuous bound connecting held-out cross-entropy to expected
rollout quality on tasks with compounding errors, and it is hard because the
two quantities are evaluated under different distributions over token
sequences, one from the data and one from the model's own generations, with no
assumption-free way to relate them.

**Incidental parameters at the scale of modern nuisance functions.** The
Neyman-Scott failure is a special case of a broader problem: a
finite-dimensional target parameter estimated alongside a nuisance component
that grows in complexity with the data. [Ahrens and colleagues
(2025)](https://arxiv.org/abs/2504.08324) survey the double and debiased
machine learning framework built to repair this, using Neyman-orthogonal
moment conditions and cross-fitting so that a flexibly estimated nuisance
function contributes only a second-order bias to the parameter of interest.
What is open is how far a single round of orthogonalisation can go: when the
nuisance estimator converges slower than the rates the theory assumes, a
first-order correction is not enough, and a general theory of higher-order
corrections that need not be rederived by hand for every new estimand is
unfinished.

## How to think about this

The research move in likelihood theory is almost always to find which
classical proof step assumed a condition that no longer holds, and to replace
it with a tool built for the regime where the condition fails.

When the failure is dimensional, $p$ growing with $n$, the replacement for a
Taylor expansion is usually a fixed-point equation derived from approximate
message passing or a leave-one-out argument: instead of expanding the score
around the truth and discarding a small remainder, you track how the estimate
would change if one observation were removed, and solve for a self-consistent
limit. A result in this style is exact, not a rate, and that exactness is what
makes it worth publishing over one more upper bound.

When the failure is that the likelihood itself is unavailable, the research
move is to substitute an object that shares the log-likelihood's convexity or
its estimating-equation structure, a composite likelihood, a pseudo-likelihood,
a proper scoring rule, and to re-derive an information equality and an
asymptotic variance for it from scratch, since the classical formulas were
proved for the true likelihood specifically and do not transfer on their own.

A result becomes publishable rather than merely true when it either matches a
known upper bound with a matching lower bound proving no procedure can do
better, or when it gives the first exact, rather than asymptotic-rate,
description of a regime practitioners already work in without one, the way the
high-dimensional logistic regression result did for a model that had been fit
at that scale for years before the theory caught up.

## In modern machine learning

Every idea in this chapter reappears in language model research under a
different name.

**Cross-entropy loss is maximum likelihood, exactly.** Training an
autoregressive language model to minimise the average negative log-probability
of the next token is maximum likelihood estimation of the conditional
distribution $p(x_t \mid x_{<t})$, under the factorisation the model
architecture assumes. [Kaplan and colleagues
(2020)](https://arxiv.org/abs/2001.08361) treat that loss surface as the
object of study and show it follows power laws in model size, dataset size,
and compute, a finding that only holds together because the loss is a proper
scoring rule with a well-defined population minimum: the true conditional
entropy of the data.

**A model can maximise likelihood and still fail at the task the likelihood
was a proxy for.** [Bachmann and Nagarajan
(2024)](https://arxiv.org/abs/2403.06963), covered above as an open question,
is also a worked demonstration: their minimal task shows a model reaching
near-perfect training likelihood while its autoregressive rollouts fail on a
simple planning problem, because teacher forcing feeds the model the true
history at every step and generation does not.

**High-dimensional likelihood theory has a direct analogue in overparameterised
deep learning.** The bias and variance inflation that [Sur and Candès
(2019)](https://www.pnas.org/doi/10.1073/pnas.1810420116) prove for logistic
regression at $p/n \to \kappa$ sit in the same asymptotic regime, parameter
count and sample size growing together, that governs the double-descent risk
curves reported for far larger overparameterised models, though the exact
fixed-point equations have so far been derived for particular model families
rather than for deep networks in general.

## Where to start reading

- Sur and Candès, [A modern maximum-likelihood theory for high-dimensional
  logistic regression](https://www.pnas.org/doi/10.1073/pnas.1810420116)
  (2019). The exact bias and variance inflation of the maximum likelihood
  estimator once the parameter count is a fixed fraction of the sample size.
- Varin, Reid, and Firth, [An overview of composite likelihood
  methods](https://www3.stat.sinica.edu.tw/sstest/j21n1/j21n11/j21n11.html)
  (2011). The survey of likelihood substitutes for models whose full joint
  likelihood is not tractable.
- Kaplan and colleagues, [Scaling laws for neural language
  models](https://arxiv.org/abs/2001.08361) (2020). Cross-entropy loss as a
  maximum-likelihood objective, tracked as a power law in model size, data,
  and compute.
- Bachmann and Nagarajan, [The pitfalls of next-token
  prediction](https://arxiv.org/abs/2403.06963) (2024). The minimal task
  separating a model's training likelihood from its ability to generate
  correctly.
- Arora and colleagues, [Why exposure bias
  matters](https://arxiv.org/abs/2204.01171) (2022). The training-inference
  mismatch stated as a distribution-shift problem, and why perplexity misses
  it.
- Ahrens and colleagues, [An introduction to double/debiased machine
  learning](https://arxiv.org/abs/2504.08324) (2025). The orthogonalisation
  and cross-fitting repair for a target parameter estimated alongside a
  growing nuisance function.
