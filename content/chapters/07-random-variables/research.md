---
tier: research
minutes: 15
sources:
  - "Papamakarios, Nalisnick, Rezende, Mohamed, and Lakshminarayanan (2021), Normalizing Flows for Probabilistic Modeling and Inference"
  - "Kingma and Welling (2014), Auto-Encoding Variational Bayes"
  - "Jang, Gu, and Poole (2017), Categorical Reparameterization with Gumbel-Softmax"
  - "Mathieu and Nickel (2020), Riemannian Continuous Normalizing Flows"
  - "De Bortoli, Mathieu, Hutchinson, Thornton, Teh, and Doucet (2022), Riemannian Score-Based Generative Modelling"
  - "Lipman, Chen, Ben-Hamu, Nickel, and Le (2023), Flow Matching for Generative Modeling"
  - "Chewi, Niles-Weed, and Rigollet (2024), Statistical Optimal Transport"
questions:
  - q: "Why does the reparameterisation trick work for a normal latent variable but not directly for a categorical one?"
    a: "A normal draw $z \\sim N(\\mu, \\sigma^2)$ can be written as a deterministic, differentiable function of noise, $z = \\mu + \\sigma \\epsilon$ with $\\epsilon \\sim N(0, 1)$, so gradients with respect to $\\mu$ and $\\sigma$ pass straight through the sampling step. A categorical draw is normally produced by an argmax or a discrete choice, and argmax is not differentiable: an infinitesimal change to the underlying probabilities almost never changes which category is chosen, and on the rare occasion it does, the output jumps discontinuously. There is no way to write the discrete sample itself as a smooth function of continuous noise and the parameters, which is why categorical variables need a relaxation, such as Gumbel-Softmax, or a different gradient estimator entirely."
  - q: "A manifold has a Riemannian volume form to dominate a distribution on it. Why doesn't that settle the question of what a density should mean on a general non-Euclidean space?"
    a: "A Riemannian manifold, such as a sphere or a torus, does carry a canonical dominating measure, its Riemannian volume form, so a normalising flow can be built there by the same change-of-variables logic as on $\\mathbb{R}^d$, tracking a Jacobian defined with respect to that volume form. The harder cases are spaces with no such canonical measure at all: a discrete combinatorial structure like the set of graphs on $n$ vertices, or an infinite-dimensional function space, has no analogue of a volume form that every reasonable observer would agree on. Solving the manifold case is a genuine result, but it does not generalise to say what a density, or even a good notion of a distribution, should mean on a space without that geometric structure to lean on."
  - q: "A benchmark dataset scraped from the web has an unknown, content-dependent chance of any given item being included. Why does this make it hard to say the dataset is a sample from a well-defined random variable at all?"
    a: "A random variable presupposes a probability space $(\\Omega, \\mathcal{F}, P)$ and a measurable map out of it; treating scraped data as a sample from a distribution over 'the population of text on the internet' requires that population and its selection mechanism to be well-defined, but crawl filters, deduplication heuristics, and quality classifiers each modify what gets included in ways nobody chose at random and few can fully describe. Without a known or even a well-defined inclusion mechanism, there is no $P$ to induce the law, so statements like 'this corpus is representative of X' are modelling assumptions about an unobserved selection process, not consequences of how the data was drawn."
  - q: "Why is estimating a Wasserstein distance between two high-dimensional distributions from samples harder than estimating a mean?"
    a: "A sample mean converges to the population mean at the parametric rate $n^{-1/2}$ regardless of dimension, because averaging is a linear functional. The empirical distribution's distance, in the Wasserstein metric, to the true distribution converges at a rate that degrades with dimension $d$, roughly $n^{-1/d}$ in the worst case, because approximating an entire distribution's shape from finitely many points gets exponentially harder as the space it lives in grows, a manifestation of the curse of dimensionality. Closing that gap needs a structural assumption, such as a smooth transport map or a low intrinsic dimension, and the choice of assumption is itself an open question."
---

The measure-theoretic machinery from the postgraduate tier, a random
variable as a measurable map and its law as a pushforward measure decomposing
into atomic, absolutely continuous, and singular continuous parts, is not in
dispute. What is open is what happens once you leave $\mathbb{R}^d$ with its
convenient Lebesgue and counting measures, and once you ask a random variable
to be something a computer samples rather than something a formula describes,
which is the situation nearly every modern generative model is actually in.

## What is settled

A random variable is a measurable map into a space equipped with a
$\sigma$-field, and its law is the pushforward of the underlying probability
measure. On the real line, every law decomposes uniquely into an atomic part,
an absolutely continuous part with a density against Lebesgue measure, and a
singular continuous part with neither. A density, when one exists, is a
Radon-Nikodym derivative against whichever measure dominates the law. None of
this moves.

## Open questions

**Densities on spaces without a canonical dominating measure.** A manifold
has a Riemannian volume form to play the role Lebesgue measure plays on
$\mathbb{R}^d$, which is why normalising flows extend there. A discrete
combinatorial structure, such as the set of graphs on $n$ vertices, or an
infinite-dimensional function space, has no such canonical reference, so it
is unclear what "density" should even mean, let alone how to estimate one.
Mathieu and Nickel's
[Riemannian Continuous Normalizing Flows](https://arxiv.org/abs/2006.10605)
(2020) solves the manifold case; the general case is open.

**Estimating optimal transport at a usable rate in high dimension.** The
Wasserstein distance between two distributions, and the map that transports
one onto the other, are natural ways to compare distributions with different
supports, but naive empirical estimators converge at a rate that degrades
exponentially with dimension. Chewi, Niles-Weed, and Rigollet's
[Statistical Optimal Transport](https://arxiv.org/abs/2407.18163) (2024)
lays out which structural assumptions, such as a smooth transport map or a
low intrinsic dimension, recover a near-parametric rate, and the question of
which assumption best matches a given application remains active.

**Differentiating through a discrete random variable.** Training a model
that samples a discrete random variable internally, such as a categorical
choice of token or cluster, needs a gradient with respect to the parameters
of that sampling step, and argmax-style sampling is not differentiable.
Jang, Gu, and Poole's
[Categorical Reparameterization with Gumbel-Softmax](https://arxiv.org/abs/1611.01144)
(2017) trades exactness for a continuous relaxation that is differentiable;
the alternative, score-function estimators such as REINFORCE, stay unbiased
but carry high variance. No single estimator dominates across problems, and
choosing or designing one for a new discrete structure is an open, recurring
task.

**What population a non-probability sample is a sample from.** A dataset
assembled by crawling, filtering, and deduplicating text has an inclusion
mechanism that depends on the content itself and that nobody randomised.
Treating it as a sample from a random variable over "the population of
internet text" requires a probability space that nobody can fully specify.
What can be claimed about such a dataset, and what has to remain an
assumption rather than a derived fact, is unresolved.

## How to think about this

Start by asking what plays the role of the dominating measure. Every result
in this chapter that mentions a density is quietly relying on Lebesgue
measure or counting measure being available and canonical. On a new space,
the first research question is usually not "what is the density" but "what
measure, if any, would every reasonable person agree should dominate here,"
and the answer is often "none," which forces a different strategy entirely,
such as working with the law directly or with a transport map to a reference
distribution rather than with a density against it.

Treat a sampler as the primary object, not a shortcut to one. Many random
variables that matter in current machine learning research are defined
purely by a generative procedure, a sequence of transformations applied to
simple noise, rather than by a closed-form density. The research move is to
find the change-of-variables story implicit in that procedure, whether it
tracks a Jacobian exactly or bounds it, rather than to search for a density
formula that may not exist in a usable form.

A result becomes publishable rather than merely true when it does one of two
things: it exhibits a tractable construction, such as a differentiable
relaxation or a coupling, for an object previously thought not to admit one,
or it proves a matching obstruction, such as a lower bound showing no
low-variance unbiased gradient estimator exists for a class of discrete
sampling problems. Proofs in this area lean on convex duality, coupling
arguments descended from the Skorokhod representation, and, increasingly,
tools imported wholesale from the machine learning side, such as
score-matching and simulation-free training objectives, that were developed
for engineering reasons and only later given a statistical account.

## In modern machine learning

The change-of-variables formula for a monotonic function of a random
variable, from the undergraduate tier, generalises to the log-determinant of
a Jacobian for a vector-valued transformation, and chaining many such
transformations is exactly what a normalising flow does: start from a simple
base density and warp it, one differentiable and invertible layer at a time,
into a complex one. Papamakarios and colleagues'
[Normalizing Flows for Probabilistic Modeling and Inference](https://arxiv.org/abs/1912.02762)
(2021) surveys the construction and the trade-offs between expressive
transformations and a tractable Jacobian.

The probability integral transform's inverse, used in the undergraduate tier
to simulate a continuous random variable from a uniform draw, generalises to
the **reparameterisation trick**: write a sampled latent variable as a
deterministic, differentiable function of a fixed-distribution noise source
and the model's parameters, so a gradient with respect to those parameters
can pass through the sampling step. Kingma and Welling's
[Auto-Encoding Variational Bayes](https://arxiv.org/abs/1312.6114) (2014)
introduces this for training variational autoencoders, and it is the reason
gradient-based training of a model with a random internal variable is
possible at all.

Discrete random variables resist this move, because no differentiable
function of continuous noise produces a discrete output. Jang, Gu, and
Poole's [Categorical Reparameterization with Gumbel-Softmax](https://arxiv.org/abs/1611.01144)
(2017) replaces the discrete sample with a continuous relaxation that
becomes discrete only in a limit, trading a small bias for a usable
gradient, which is the applied face of the postgraduate tier's warning that
the cdf-differentiation trick assumes continuity it cannot always have.

Building distributions off $\mathbb{R}^d$ entirely is its own active line.
Mathieu and Nickel's
[Riemannian Continuous Normalizing Flows](https://arxiv.org/abs/2006.10605)
(2020) extends the flow construction to spheres, tori, and hyperbolic
spaces, and De Bortoli and colleagues'
[Riemannian Score-Based Generative Modelling](https://arxiv.org/abs/2202.02763)
(2022) does the same for diffusion-style generative models. Lipman and
colleagues' [Flow Matching for Generative Modeling](https://arxiv.org/abs/2210.02747)
(2023) replaces the expensive simulate-and-correct training of a continuous
normalising flow with a simulation-free regression objective, which is the
same change-of-variables idea from this chapter, engineered into a training
recipe rather than left as a theorem.

## Where to start reading

- Papamakarios, Nalisnick, Rezende, Mohamed, and Lakshminarayanan,
  [Normalizing Flows for Probabilistic Modeling and Inference](https://arxiv.org/abs/1912.02762)
  (2021). The standard survey connecting the change-of-variables formula to
  deep generative models.
- Kingma and Welling, [Auto-Encoding Variational Bayes](https://arxiv.org/abs/1312.6114)
  (2014). The paper that introduced the reparameterisation trick.
- Jang, Gu, and Poole, [Categorical Reparameterization with Gumbel-Softmax](https://arxiv.org/abs/1611.01144)
  (2017). A differentiable relaxation for sampling a discrete random
  variable.
- Mathieu and Nickel, [Riemannian Continuous Normalizing Flows](https://arxiv.org/abs/2006.10605)
  (2020). Extends normalising flows to manifolds with a canonical volume
  form.
- De Bortoli, Mathieu, Hutchinson, Thornton, Teh, and Doucet,
  [Riemannian Score-Based Generative Modelling](https://arxiv.org/abs/2202.02763)
  (2022). Diffusion-style generative modelling on manifolds.
- Lipman, Chen, Ben-Hamu, Nickel, and Le,
  [Flow Matching for Generative Modeling](https://arxiv.org/abs/2210.02747)
  (2023). A simulation-free training objective for continuous normalising
  flows.
- Chewi, Niles-Weed, and Rigollet,
  [Statistical Optimal Transport](https://arxiv.org/abs/2407.18163) (2024).
  Lecture notes covering the statistical rates for estimating transport maps
  and Wasserstein distances from samples.
