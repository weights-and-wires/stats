---
tier: research
minutes: 18
sources:
  - "Dalalyan (2017), Theoretical guarantees for approximate sampling from smooth and log-concave densities, https://arxiv.org/abs/1412.7392"
  - "Vempala and Wibisono (2019), Rapid convergence of the unadjusted Langevin algorithm: isoperimetry suffices, https://arxiv.org/abs/1903.08568"
  - "Chewi, Lu, Ahn, Cheng, Le Gouic, and Rigollet (2021), Optimal dimension dependence of the Metropolis-adjusted Langevin algorithm, https://arxiv.org/abs/2012.12810"
  - "Wang and Blei (2019), Frequentist consistency of variational Bayes, https://arxiv.org/abs/1705.03439"
  - "Chen, Chewi, Li, Li, Salim, and Zhang (2023), Sampling is as easy as learning the score, https://arxiv.org/abs/2209.11215"
  - "Cranmer, Brehmer, and Louppe (2020), The frontier of simulation-based inference, https://arxiv.org/abs/1911.01429"
questions:
  - q: "Why do sampling-complexity results split the analysis into a continuous-time part and a discretisation part?"
    a: |
      Langevin and Hamiltonian samplers are discretisations of continuous-time processes whose stationary law is exactly the target. The continuous process converges at a rate set by a functional inequality of the target, such as a Poincaré or log-Sobolev constant, which strong log-concavity guarantees. Discretising with step size $h$ introduces a bias or a rejection rate that grows with $h$ and with dimension. Bounding the two pieces separately and then choosing $h$ to balance them gives the number of gradient evaluations needed to reach accuracy $\varepsilon$, as a function of $d$ and the condition number.
  - q: 'What does a coupling of two Markov chains give you that $\hat R$ does not?'
    a: |
      If two copies of a chain are coupled so that they meet and stay together after a random time $T$, the total variation distance between the chain's law at time $t$ and the target is bounded by $P(T > t)$, and simulating many coupled pairs estimates that probability. The result is an upper bound on distance to stationarity, a quantitative statement $\hat R$ cannot make, and with a lag the same construction gives unbiased estimators of posterior expectations. The cost is designing a coupling that meets quickly, which is hard in high dimension.
  - q: "In what precise sense is a diffusion model a sampler, and what assumption replaces log-concavity in its guarantees?"
    a: |
      A diffusion model runs a noising process that carries the data distribution to a Gaussian, and samples by integrating the time-reversed process, whose drift depends on the score $\nabla \log p_t$ of each noised marginal. Learning the scores from data replaces evaluating a density. Convergence guarantees of the Chen et al. type assume the learned score is accurate in $L^2$ along the forward process and the data distribution has finite second moment, and then bound the distance to the data distribution polynomially in dimension without any log-concavity. The difficulty moves from mixing to score estimation.
  - q: "Why is simulation-based inference needed even when MCMC works well?"
    a: |
      Every MCMC algorithm in the postgraduate tier evaluates the likelihood, or at least an unnormalised posterior, at each step. In many scientific models the likelihood is an intractable integral over the simulator's internal randomness, so it cannot be evaluated, even though you can draw synthetic data from the model. Simulation-based inference trains a neural density estimator or classifier on simulated pairs of parameters and data to approximate the posterior, likelihood, or likelihood ratio directly.
---

The postgraduate tier left the samplers with qualitative guarantees: the
chain converges, ergodic averages obey a central limit theorem, and
mean-field variational inference understates variance. Those statements
are settled. What is not settled is the quantitative theory. How many
gradient evaluations does a sampler need in dimension $d$, and does the
answer survive without log-concavity? When is a variational
approximation accurate enough to report its intervals? Can convergence
be certified rather than diagnosed? And what happens when the likelihood
is replaced by a simulator or by a neural network's estimate of
$\nabla\log\pi$? As of 2026, statisticians, applied probabilists, and
machine learning theorists work on these questions together.

## What is settled

Metropolis-Hastings, Gibbs, and Hamiltonian Monte Carlo kernels leave the
target invariant, and irreducible aperiodic chains converge in total
variation. Geometric ergodicity, proved through drift and minorisation,
gives a Markov chain central limit theorem with variance inflated by the
integrated autocorrelation time. Optimal scaling theory for product
targets fixes the step size of random-walk Metropolis at order $d^{-1/2}$
with acceptance near $0.234$, and the ELBO identity makes variational
inference an optimisation problem whose mean-field solution underdisperses.

## Open questions

**Mixing beyond log-concavity.** For a strongly log-concave target, the
unadjusted Langevin algorithm reaches accuracy $\varepsilon$ with a number
of gradient steps polynomial in $d$ and the condition number
([Dalalyan, 2017](https://arxiv.org/abs/1412.7392)).
[Vempala and Wibisono (2019)](https://arxiv.org/abs/1903.08568) replaced
convexity by a log-Sobolev inequality, but posteriors from mixture models,
neural networks, and weakly identified hierarchies satisfy such
inequalities only with constants that are exponentially bad in the
separation between modes. A theory of what is achievable for realistic
multimodal posteriors, in place of worst-case lower bounds, is missing.

**Sharp dimension dependence for adjusted samplers.**
[Chewi and colleagues (2021)](https://arxiv.org/abs/2012.12810) showed that
the Metropolis-adjusted Langevin algorithm mixes from a warm start in order
$d^{1/2}$ steps and that this is optimal, and
[Wu, Schmidler, and Chen (2022)](https://arxiv.org/abs/2109.13055) gave a
matching minimax analysis. Warm starts are a strong assumption, and the
corresponding sharp results for Hamiltonian Monte Carlo with realistic
tuning, and for NUTS, are open because the adaptive trajectory length
breaks the analysis that fixed-step proofs rely on.

**When variational posteriors can be trusted.**
[Wang and Blei (2019)](https://arxiv.org/abs/1705.03439) proved that the
variational posterior concentrates at the truth and is asymptotically
normal, with a covariance that differs from the posterior's.
[Katsevich and Rigollet (2023)](https://arxiv.org/abs/2301.02168) bounded
the error of Gaussian variational approximation in terms of $n$ and $d$.
The open problem is a usable, finite-sample statement of when a
variational credible set covers, for the non-Gaussian families and
amortised fits that practice uses.

**Certifying convergence.** Couplings turn convergence into something you
can estimate: [Jacob, O'Leary, and Atchadé (2020)](https://arxiv.org/abs/1708.03625)
built unbiased MCMC estimators from coupled chains, and
[Biswas, Jacob, and Vanetti (2019)](https://arxiv.org/abs/1905.09971)
used lagged couplings to bound total variation distance to stationarity.
The bounds are only as good as the coupling, and constructing couplings
that meet quickly in high dimension, especially for HMC, is hard.

**Calibrated simulation-based inference.**
[Hermans and colleagues (2022)](https://arxiv.org/abs/2110.06581) found that
neural posterior estimators trained on simulations are often overconfident,
the same failure as underdispersed VI with less theory behind it.
Guarantees that an amortised posterior is calibrated, or conservative,
without rerunning the simulator for every dataset, are open.

## How to think about this

A sampler is a discretised stochastic process. The theorist's first move
splits the analysis into the continuous process, which targets $\pi$
exactly and converges at a rate set by a functional inequality such as a
Poincaré or log-Sobolev constant, and the discretisation, which adds bias
or rejections that grow with step size and dimension. Balancing the two
gives a complexity: gradient queries to reach $\varepsilon$ in total
variation, KL, or Wasserstein distance, as a function of $d$ and the
condition number $\kappa$. A good question names the metric, the
assumption on $\pi$, the starting distribution, and the oracle.

The proofs borrow from optimisation. Langevin dynamics is gradient flow
of $\operatorname{KL}(\cdot \,\|\, \pi)$ in Wasserstein space, so
convexity, smoothness, and condition numbers carry over, and
[Ma and colleagues (2019)](https://arxiv.org/abs/1811.08413) used that
picture to show sampling can need fewer steps than optimisation on
non-convex targets. Conductance and coupling arguments handle adjusted
chains. Variational theory uses Laplace-type expansions around the
posterior mode, the same tool as Bernstein-von Mises.

A result is publishable when it is sharp: an upper bound with a matching
lower bound, an assumption removed, such as warm start or convexity, or
a diagnostic with a guarantee attached. A faster algorithm on benchmarks
without a statement about when it fails is engineering. For the applied
statistician, the publishable move is often a check, such as
simulation-based calibration or Pareto-smoothed importance weights, that
detects a failed approximation without the true posterior.

## In modern machine learning

The ELBO became the training objective of the variational autoencoder.
[Kingma and Welling (2014)](https://arxiv.org/abs/1312.6114) amortised
the variational family by letting an encoder network output each
datum's $q(z \mid x)$ over its latent variable $z$, and estimated ELBO gradients with the
reparameterisation trick. The classical object is a per-dataset
mean-field fit; the object it became is a single network that performs
approximate inference for any input, carrying the same underdispersion.

Langevin sampling became diffusion modelling.
[Ho, Jain, and Abbeel (2020)](https://arxiv.org/abs/2006.11239) and
[Song and colleagues (2021)](https://arxiv.org/abs/2011.13456) generate
images by reversing a noising process, which needs the score
$\nabla \log p_t$ at every noise level; a network learns it from data by
denoising. [Chen and colleagues (2023)](https://arxiv.org/abs/2209.11215)
showed that an $L^2$-accurate score gives samples close to the data
distribution with complexity polynomial in $d$ and no log-concavity, so
the hard part moved from mixing to estimating the score. The classical
object is the Langevin drift $\nabla \log \pi$; the object it became is a
learned, time-indexed score field.

Simulation-based inference, surveyed by
[Cranmer, Brehmer, and Louppe (2020)](https://arxiv.org/abs/1911.01429),
replaces the likelihood in Bayes' theorem by a neural estimate learned
from simulator runs. It brings posterior computation to particle physics,
cosmology, and epidemiology, where MCMC cannot start.

## Where to start reading

The following entries form a reading path from foundations to the
frontier:

- [Monte Carlo Statistical Methods](https://doi.org/10.1007/978-1-4757-4145-2)
  (Robert and Casella, 2004) is the reference for Metropolis-Hastings,
  Gibbs, and the general-state convergence theory.
- [Markov Chains and Mixing Times](https://pages.uoregon.edu/dlevin/MARKOV/)
  (Levin, Peres, and Wilmer) teaches coupling, conductance, and spectral
  methods on finite chains, the toolkit behind mixing-time proofs.
- [Log-Concave Sampling](https://chewisinho.github.io/main.pdf) (Chewi)
  develops the complexity theory of Langevin and Hamiltonian samplers
  from functional inequalities to lower bounds.
- [A conceptual introduction to Hamiltonian Monte Carlo](https://arxiv.org/abs/1701.02434)
  (Betancourt, 2017) explains why HMC works in high dimension and what
  divergent transitions mean.
- [Variational inference: a review for statisticians](https://arxiv.org/abs/1601.00670)
  (Blei, Kucukelbir, and McAuliffe, 2017) derives CAVI and stochastic VI
  and lists the open theoretical questions.
- [Rank-normalization, folding, and localization](https://arxiv.org/abs/1903.08008)
  (Vehtari and colleagues, 2021) defines the $\hat R$ and effective sample
  size that Stan and PyMC report.
- [Weak convergence and optimal scaling of random walk Metropolis algorithms](https://doi.org/10.1214/aoap/1034625254)
  (Roberts, Gelman, and Gilks, 1997) proves the $0.234$ result through a
  diffusion limit.
