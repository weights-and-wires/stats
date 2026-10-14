---
tier: research
minutes: 20
sources:
  - "Tsybakov (2009), Introduction to Nonparametric Estimation, https://doi.org/10.1007/b13794"
  - "Yu (1997), Assouad, Fano, and Le Cam, https://doi.org/10.1007/978-1-4612-1880-7_29"
  - "Schmidt-Hieber (2020), Nonparametric regression using deep neural networks with ReLU activation function, https://arxiv.org/abs/1708.06633"
  - "Oko, Akiyama, and Suzuki (2023), Diffusion models are minimax optimal distribution estimators, https://arxiv.org/abs/2303.01861"
  - "Wibisono, Wu, and Yang (2024), Optimal score estimation via empirical Bayes smoothing, https://arxiv.org/abs/2402.07747"
questions:
  - q: "What does Lepski's method do, and what does adaptation cost?"
    a: "Lepski's method computes estimates on a grid of bandwidths and picks the largest bandwidth whose estimate agrees with every smaller-bandwidth estimate up to that smaller estimate's noise level, inflated by a logarithmic factor. The comparison detects the bandwidth at which bias starts to dominate without knowing the smoothness $\\beta$. The resulting estimator attains the minimax rate over every Hölder class in a range of $\\beta$ simultaneously, up to a logarithmic factor, and for pointwise loss that factor is unavoidable: no estimator can adapt to unknown smoothness at a point for free."
  - q: "How do Le Cam's method, Fano's inequality, and Assouad's lemma differ as tools for lower bounds?"
    a: "All three reduce estimation to testing between hypotheses that are well separated in the loss but close in distribution. Le Cam's method uses two hypotheses and suits a single functional, such as a density at a point. Fano's inequality uses many hypotheses, requires their pairwise separation and an average Kullback–Leibler bound, and suits global losses in high dimension. Assouad's lemma uses a hypercube of hypotheses indexed by sign vectors, and suits losses that decompose into a sum over coordinates, such as integrated squared error with one bump per cell."
  - q: "Why does Schmidt-Hieber's analysis of deep ReLU networks escape the curse of dimensionality, and what does it leave open?"
    a: "It assumes the regression function is a composition of functions, each of which depends on only a few of its inputs and has some Hölder smoothness. The rate is then governed by the worst ratio of smoothness to effective input dimension along the composition, rather than by the ambient dimension $d$, and sparse deep networks fitted by least squares attain it up to logarithmic factors. It analyses the global empirical risk minimiser over a sparse network class, so it leaves open whether networks trained by gradient descent, in the overparametrised regime used in practice, reach the same rates."
  - q: "In what sense is score estimation for a diffusion model a density estimation problem?"
    a: "A diffusion model needs the score $\\nabla\\log p_t$ of the data distribution convolved with Gaussian noise at each noise level $t$. The noisy density $p_t$ is a Gaussian kernel density with the noise scale as bandwidth, and a kernel density estimate of it gives a plug-in score estimate as the ratio of the estimated gradient to the estimated density. Rates for score estimation, and the minimax rate for the sampled distribution, therefore follow from the bias-variance analysis of kernel smoothing, with the noise level playing the role of the bandwidth."
---

The postgraduate tier fixed the smoothness $\beta$, chose the bandwidth to
match it, and proved the rate $n^{-2\beta/(2\beta+d)}$ is optimal. That much
is settled, and so are the tools that prove it. What is open sits at three
edges. The first is adaptation and uncertainty: you can estimate at a rate
you don't know, but you can't always say how wrong you are. The second is
deep networks, whose rates are known for idealised estimators and not for
the ones people train. The third is generative modelling, where diffusion
models estimate a family of smoothed scores and the theory of kernel
smoothing has started to explain why they work.

## What is settled

Over a Hölder or Sobolev class of smoothness $\beta$ in dimension $d$, the
minimax squared-error rate is $n^{-2\beta/(2\beta+d)}$. Kernel, local
polynomial, spline, and wavelet estimators attain it, and Le Cam, Fano, and
Assouad lower bounds prove nobody does better. Adaptive procedures such as
Lepski's method attain the rate without knowing $\beta$, at the cost of a
logarithmic factor for pointwise loss and at no cost for integrated loss
over many classes.

## Open questions

**Do trained diffusion models adapt to low intrinsic dimension?** Oko,
Akiyama, and Suzuki,
[Diffusion models are minimax optimal distribution estimators](https://arxiv.org/abs/2303.01861)
(2023), show that score matching over a suitable network class gives a
nearly minimax distribution estimator over Besov classes, but the rate
carries the ambient dimension. Azangulov, Deligiannidis, and Rousseau,
[Convergence of diffusion models under the manifold hypothesis in high-dimensions](https://arxiv.org/abs/2409.18804)
(2024), get rates driven by the dimension of a data manifold instead. Both
analyse an idealised minimiser. Whether the networks gradient descent finds
attain these rates is open, and it is hard because the score must be learned
uniformly across noise levels whose difficulty differs by orders of
magnitude.

**What can a confidence statement say after adaptation?** An adaptive
estimate converges at the rate of the unknown $\beta$, but a confidence band
whose width shrinks at that rate can't have honest coverage over the whole
range of $\beta$. Szabó, van der Vaart, and van Zanten,
[Frequentist coverage of adaptive nonparametric Bayesian credible sets](https://arxiv.org/abs/1310.4489)
(2015), show that coverage holds once you exclude functions that look
smoother than they are, through a polished tail condition. Which such
conditions are natural, and what replaces them in high dimension or for
neural network fits, is unsettled. It is hard because any condition
restoring coverage must remove a set of functions that the data can't
reliably detect.

**What rates do networks trained by gradient descent attain?**
Schmidt-Hieber,
[Nonparametric regression using deep neural networks with ReLU activation function](https://arxiv.org/abs/1708.06633)
(2020), proves near-minimax rates for the empirical risk minimiser over
sparse networks. In the lazy regime of
[the neural tangent kernel](https://arxiv.org/abs/1806.07572) (Jacot,
Gabriel, and Hongler, 2018), a wide network trained by gradient descent
behaves like kernel regression, and Ghorbani, Mei, Misiakiewicz, and
Montanari,
[Linearized two-layers neural networks in high dimension](https://arxiv.org/abs/1904.12191)
(2021), show such linearised models can't beat polynomial regression of
matching complexity. Rates for the feature-learning regime in between are
open, and the difficulty is that the optimisation path, not the function
class, decides which estimator you get.

**When is interpolation harmless in fixed dimension?** Belkin, Rakhlin, and
Tsybakov,
[Does data interpolation contradict statistical optimality?](https://arxiv.org/abs/1806.09471)
(2019), build a Nadaraya–Watson estimator with a singular kernel that fits
every data point and still attains the minimax rate. Rakhlin and Zhai,
[Consistency of interpolation with Laplace kernels is a high-dimensional phenomenon](https://arxiv.org/abs/1812.11167)
(2019), show minimum-norm interpolation with a Laplace kernel is
inconsistent in fixed dimension. Which interpolating estimators are
consistent in low dimension has no general answer yet, because the answer
depends on the local geometry of the interpolant between data points.

## How to think about this

Ask for a rate and a matching lower bound. A theorem with only an upper bound
leaves open whether the analysis or the method is weak. The lower bound has
a recipe, which Yu's chapter
[Assouad, Fano, and Le Cam](https://doi.org/10.1007/978-1-4612-1880-7_29)
(1997) sets out side by side. Build hypotheses that are separated by
$\delta$ in the loss and have small Kullback–Leibler divergence. Use two
hypotheses for a functional, a hypercube for a coordinatewise loss, and a
packing with Fano for a global loss in high dimension. A lower bound that
needs a new construction, such as one for a structured class or a
constrained estimator, is often the publishable half.

Treat the bandwidth as a model index. Lepski's method, from
[On a problem of adaptive estimation in Gaussian white noise](https://doi.org/10.1137/1135065)
(1991), compares estimates across bandwidths and stops where a larger
bandwidth disagrees with a smaller one by more than noise. Goldenshluger and
Lepski,
[Bandwidth selection in kernel density estimation](https://arxiv.org/abs/1009.1016)
(2011), turn this into oracle inequalities for multivariate densities with
anisotropic bandwidths. An oracle inequality, risk at most a constant times
the best risk in a family plus a remainder, is the standard currency.

Read a penalty as a prior, and a prior as a kernel. The smoothing spline is
the posterior mean under an integrated Brownian motion prior with a
diffuse prior on its straight-line part, and more
generally kernel ridge regression in a reproducing kernel Hilbert space is
the posterior mean of a Gaussian process. Van der Vaart and van Zanten,
[Rates of contraction of posterior distributions based on Gaussian process priors](https://arxiv.org/abs/0806.3024)
(2008), give the posterior's rate through the prior's small-ball
probability and the approximation power of its reproducing kernel Hilbert
space. The rate is optimal only when the prior's smoothness matches the
truth's.

## In modern machine learning

**A neural network is a nonparametric estimator with a learned basis.** The
classical object is a series or kernel estimator over a fixed basis, and the
object it became is a network whose basis is fitted to the data.
Schmidt-Hieber's compositional rates explain how depth helps: a function
built from low-dimensional pieces is learned at the rate of its hardest
piece, not at the ambient rate $n^{-2\beta/(2\beta+d)}$.

**Score estimation is density estimation.** Song and Ermon,
[Generative modeling by estimating gradients of the data distribution](https://arxiv.org/abs/1907.05600)
(2019), and Song and colleagues,
[Score-based generative modeling through stochastic differential equations](https://arxiv.org/abs/2011.13456)
(2021), train a network on the score $\nabla\log p_t$ of the data smoothed by
Gaussian noise at scale $t$. The classical object is a Gaussian kernel
density estimate with bandwidth $t$; the object it became is a noise
schedule. Wibisono, Wu, and Yang,
[Optimal score estimation via empirical Bayes smoothing](https://arxiv.org/abs/2402.07747)
(2024), show a kernel-smoothed plug-in score attains the optimal rate, and
Zhang, Yin, Liang, and Liu,
[Minimax optimality of score-based diffusion models](https://arxiv.org/abs/2402.15602)
(2024), use such a kernel-based score to get a minimax sampler without
assuming the density is bounded below.

**Attention is a Nadaraya–Watson smoother.** The softmax weights in one
attention head are a normalised kernel over keys, and the temperature acts
as a bandwidth, as
[Several variables at once](/book/10-several-variables-at-once) discusses at
this tier.

## Where to start reading

- Tsybakov, [*Introduction to Nonparametric Estimation*](https://doi.org/10.1007/b13794)
  (2009). Chapter 2 is the clearest account of minimax lower bounds, with
  Le Cam, Fano, and Assouad worked out for Hölder classes.
- Wasserman, [*All of Nonparametric Statistics*](https://doi.org/10.1007/0-387-30623-4)
  (2006). A fast tour of smoothers, bandwidth selection, and confidence
  bands, written for someone who wants to use them.
- Giné and Nickl, [*Mathematical Foundations of Infinite-Dimensional Statistical Models*](https://doi.org/10.1017/CBO9781107337862)
  (2016). Empirical processes, adaptation, and honest confidence sets at full
  rigour.
- Stone, [Optimal global rates of convergence for nonparametric regression](https://doi.org/10.1214/aos/1176345969)
  (1982). The paper that fixed the rate $n^{-2\beta/(2\beta+d)}$.
- Rasmussen and Williams, [*Gaussian Processes for Machine Learning*](https://gaussianprocess.org/gpml/)
  (2006). The machine-learning view of kernels, priors, and marginal
  likelihood, free online.
- Caponnetto and De Vito, [Optimal rates for the regularized least-squares algorithm](https://doi.org/10.1007/s10208-006-0196-8)
  (2007). Minimax rates for kernel ridge regression in terms of the kernel's
  eigenvalue decay.
- Schmidt-Hieber, [Nonparametric regression using deep neural networks with ReLU activation function](https://arxiv.org/abs/1708.06633)
  (2020). The reference point for rates of deep networks.
- Hyvärinen, [Estimation of non-normalized statistical models by score matching](https://jmlr.org/papers/v6/hyvarinen05a.html)
  (2005). The objective diffusion models train on.
