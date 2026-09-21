---
tier: research
minutes: 15
sources:
  - "Clauset, Shalizi, and Newman (2009), Power-law distributions in empirical data"
  - "Heinrich and Kahn (2015), Optimal rates for finite mixture estimation"
  - "Cranmer, Brehmer, and Louppe (2020), The frontier of simulation-based inference"
  - "Song and Kingma (2021), How to train your energy-based models"
questions:
  - q: "Why can more data not settle whether a dataset follows a genuine power law rather than a log-normal distribution with a similar tail?"
    a: "Clauset, Shalizi, and Newman show that a power law and a log-normal can assign nearly identical likelihoods over the observable range of a finite sample, so a goodness-of-fit or likelihood-ratio test often cannot reject either candidate. More data narrows the comparison only in the extreme tail, which is exactly where data are scarcest, so the two hypotheses stay observationally close for any dataset you could realistically collect."
  - q: "According to Heinrich and Kahn, what happens to the estimation rate for a finite mixture when you fit more components than the data actually contain?"
    a: "The optimal local rate for estimating an $m$-component mixture around a true $m_0$-component distribution is $n^{-1/(4(m-m_0)+2)}$, far slower than the parametric rate $n^{-1/2}$. Fitting even one extra component beyond the truth already drops the exponent from $1/2$ to $1/6$, and the rate keeps degrading as the excess grows, so overfitting the component count is punished by the estimation rate itself, not merely by a model-selection penalty."
  - q: "Why does simulation-based inference abandon the likelihood-based machinery built in the postgraduate tier?"
    a: "That machinery, sufficiency, the exponential family form, maximum likelihood, all require a density you can evaluate at a data point. Cranmer, Brehmer, and Louppe describe models defined only by a simulator: you can draw a sample given parameters, but the density itself has no closed form and often cannot be evaluated at all. Every tool that starts from writing down $f(x\\mid\\theta)$ is unavailable, which is why simulation-based inference instead trains a classifier or a conditional density estimator directly on simulated draws."
  - q: "What specifically makes fitting an energy-based model harder than fitting any family in the postgraduate tier's table?"
    a: "An energy-based model has the exponential family's shape, $\\exp\\{-U_\\theta(x)\\}$ divided by a normalising constant, but that constant has no closed form and cannot generally be computed even numerically once $x$ is high-dimensional. Song and Kingma show that every step which used to be a closed-form derivative of the log-partition function must instead be estimated, through Markov chain Monte Carlo sampling, score matching, or noise-contrastive estimation, each trading a different bias or variance for avoiding the constant outright."
---

The framework this chapter built is not in dispute. Populations of named
families, their generating stories, the exponential form that unifies most
of them, and the Pitman-Koopman-Darmois characterisation of which families
admit a fixed-dimension sufficient statistic, are proven results that do not
move. What is open is what to do with data that does not belong to any named
family at all, which describes most of the data now driving machine
learning research.

## What is settled

The generating-story constructions are settled: Bernoulli trials give the
binomial, geometric, and negative binomial; a limit of binomials gives the
Poisson; a sum of exponentials gives the gamma. The exponential family
representation, its cumulant identities, and the theorem restricting
fixed-dimension sufficiency to exponential families among fixed-support
models are proven and used without dispute. None of this is where the
research is.

## Open questions

**Distinguishing power laws from their close imitators.** Heavy-tailed data,
network degree distributions, word frequencies, extreme financial returns,
often look like a power law on a log-log plot, but a log-normal or a
truncated power law can fit the same data almost as well. Clauset, Shalizi,
and Newman's
[Power-law distributions in empirical data](https://arxiv.org/abs/0706.1062)
(2009) shows the comparison is hard because the competing tail models are
close in likelihood over any range a real sample actually reaches; ruling
one out convincingly needs either an implausible amount of data or outside
knowledge of the generating mechanism that the data alone cannot supply.

**How badly overfitting the number of mixture components hurts.** A finite
mixture with the wrong number of components is not merely biased, it is
slow: Heinrich and Kahn's
[Optimal rates for finite mixture estimation](https://arxiv.org/abs/1507.04313)
(2015) derives the exact minimax rate $n^{-1/(4(m-m_0)+2)}$ for fitting $m$
components when $m_0$ are true, correcting an earlier result and showing the
rate keeps falling the further $m$ overshoots $m_0$. Choosing the number of
components well enough to stay near the parametric rate, without knowing
$m_0$ in advance, remains an open design question for any procedure that
has to pick $m$ from the same data it fits.

**Inference when only a simulator, not a density, is available.** Climate
models, particle physics detectors, and epidemic models are defined by code
you can run forward, not by a formula you can write down and differentiate.
Cranmer, Brehmer, and Louppe's
[The frontier of simulation-based inference](https://arxiv.org/abs/1911.01429)
(2020) surveys how far you can get, training a classifier or a density
estimator on simulated draws to stand in for a likelihood, and where that
substitute breaks down: it inherits the simulator's own blind spots, and
nobody has a general certificate for how far the trained substitute can be
trusted outside the region it was trained on.

**Training a model whose normalising constant nobody can compute.** An
energy-based model keeps the exponential family's shape but drops the
requirement that its log-partition function have a closed form. Song and
Kingma's
[How to train your energy-based models](https://arxiv.org/abs/2101.03288)
(2021) surveys the resulting workarounds, Markov chain Monte Carlo maximum
likelihood, score matching, and noise-contrastive estimation, and each one
trades a different approximation error for never having to compute the
constant. Which of these trade-offs is right for a given model size and
data domain is still decided empirically, one training run at a time.

## How to think about this

The recurring move in this area is to ask which piece of the postgraduate
tier's machinery your problem actually has, and to build only on that piece.
A model built from a formula gives you a density and everything downstream
of it. A model built from a simulator gives you samples and nothing else,
so any method that starts by writing $f(x\mid\theta)$ is unavailable by
construction, and the honest question becomes what a sample-only model can
still support.

When a normalising constant resists closed form, look for an objective that
never needs it rather than an approximation to it. Score matching is the
clean example: differentiating $\log f(x)$ with respect to $x$, not
$\theta$, makes the normalising constant vanish from the objective entirely,
because it does not depend on $x$. A result in this area is often exactly
this kind of substitution, trading the quantity you cannot compute for a
related quantity you can, and checking that the substitute still identifies
the same model.

A published result in this space usually takes one of two shapes: either it
identifies a quantity previously thought to need the missing piece (a
density, a known component count, a tractable constant) and shows a weaker
input suffices, or it proves a matching lower bound showing no procedure can
do better without that piece. The Heinrich-Kahn rate is a lower bound of
exactly this kind: it describes not one estimator's performance but a limit
on every estimator's performance, telling you no procedure can do better
once the component count is
overfit, which is what makes it a result about the problem rather than
about one method.

## In modern machine learning

Every family and limit in this chapter has a direct machine learning
descendant, and naming the classical object usually makes the modern one
easier to reason about.

**The categorical distribution became the softmax layer.** A softmax output
over $K$ tokens is the categorical distribution written in exactly the
exponential family form this chapter's postgraduate tier derived, with the
network's final linear layer producing the natural parameter $\eta$
directly and the softmax normalisation computing $\exp\{\eta_k\}/\sum_j
\exp\{\eta_j\}$, the categorical analogue of dividing by $e^{A(\eta)}$.
Sampling from that categorical distribution differentiably is the point of
the Gumbel-max trick and its relaxation: Jang, Gu, and Poole's
[Categorical reparameterization with Gumbel-softmax](https://arxiv.org/abs/1611.01144)
(2017) replaces the hard argmax over Gumbel-perturbed logits with a
temperature-controlled softmax, trading exactness for a gradient that
backpropagation can use.

**Mixture-of-experts gating is a categorical distribution choosing among
experts.** Shazeer and colleagues'
[Outrageously large neural networks](https://arxiv.org/abs/1701.06538)
(2017) routes each input through a sparse subset of expert networks using a
learned categorical gate, the mixing distribution of the mixture models this
chapter's undergraduate tier could combine algebraically but which the
postgraduate tier showed generally escape the exponential family once the
number of active components is chosen by the data itself.

**Diffusion models are a chain of Gaussian transitions.** Sohl-Dickstein and
colleagues'
[Deep unsupervised learning using nonequilibrium thermodynamics](https://arxiv.org/abs/1503.03585)
(2015) and Ho, Jain, and Abbeel's
[Denoising diffusion probabilistic models](https://arxiv.org/abs/2006.11239)
(2020) build a generative model entirely from this chapter's fact that a sum
of independent normals is normal: each forward step adds Gaussian noise,
each reverse step is trained to undo one Gaussian transition, and the whole
model is a long Markov chain in which every single link is the normal
family this chapter derived, chained thousands of times.

## Where to start reading

- Clauset, Shalizi, and Newman,
  [Power-law distributions in empirical data](https://arxiv.org/abs/0706.1062)
  (2009). How to test a heavy tail rigorously, and why the test often cannot
  decide between close competitors.
- Heinrich and Kahn,
  [Optimal rates for finite mixture estimation](https://arxiv.org/abs/1507.04313)
  (2015). The exact cost, in estimation rate, of not knowing how many
  mixture components you need.
- Cranmer, Brehmer, and Louppe,
  [The frontier of simulation-based inference](https://arxiv.org/abs/1911.01429)
  (2020). What remains of statistical inference once the density is gone
  and only a simulator is left.
- Song and Kingma,
  [How to train your energy-based models](https://arxiv.org/abs/2101.03288)
  (2021). A tutorial through every workaround for a normalising constant
  that resists closed form.
- Jang, Gu, and Poole,
  [Categorical reparameterization with Gumbel-softmax](https://arxiv.org/abs/1611.01144)
  (2017). How the softmax turns a discrete choice into a differentiable one.
- Shazeer and colleagues,
  [Outrageously large neural networks](https://arxiv.org/abs/1701.06538)
  (2017). Mixture gating rebuilt as a routing layer in a modern network.
- Ho, Jain, and Abbeel,
  [Denoising diffusion probabilistic models](https://arxiv.org/abs/2006.11239)
  (2020). The Gaussian chain construction, worked through as a practical
  generative model.
