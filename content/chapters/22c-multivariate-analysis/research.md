---
tier: research
minutes: 20
sources:
  - "Johnstone (2001), On the distribution of the largest eigenvalue in principal components analysis, https://doi.org/10.1214/aos/1009210544"
  - "Baik, Ben Arous, and Péché (2005), Phase transition of the largest eigenvalue for non-null complex sample covariance matrices, https://arxiv.org/abs/math/0403022"
  - "Berthet and Rigollet (2013), Optimal detection of sparse principal components in high dimension, https://doi.org/10.1214/13-AOS1127"
  - "Donoho, Gavish, and Johnstone (2018), Optimal shrinkage of eigenvalues in the spiked covariance model, https://arxiv.org/abs/1311.0851"
  - "Chen and Qin (2010), A two-sample test for high-dimensional data with applications to gene-set testing, https://doi.org/10.1214/09-AOS716"
  - "Kornblith, Norouzi, Lee, and Hinton (2019), Similarity of neural network representations revisited, https://arxiv.org/abs/1905.00414"
questions:
  - q: "In the spiked covariance model with $p/n \\to \\gamma$, what happens to the leading sample eigenvalue and eigenvector when the spike is below the BBP threshold?"
    a: >-
      Take noise variance 1 and one population eigenvalue $\ell > 1$. If $\ell \le 1 + \sqrt\gamma$,
      the largest sample eigenvalue converges to the Marchenko-Pastur edge $(1+\sqrt\gamma)^2$, the
      same limit it has when there is no spike, and the squared cosine between the leading sample
      eigenvector and the true one converges to zero. The sample covariance then carries no
      consistent signal about the spike's direction. Above the threshold the eigenvalue separates
      from the bulk at $\ell(1 + \gamma/(\ell - 1))$, and the squared cosine converges to
      $(1 - \gamma/(\ell-1)^2)/(1 + \gamma/(\ell-1))$, which is positive but below one.
  - q: "What is the computational-statistical gap in sparse PCA, and what kind of evidence supports it?"
    a: >-
      Detecting a $k$-sparse spike of strength $\theta$ in dimension $p$ is possible in principle with
      about $k \log p / \theta^2$ samples, by scanning every $k$-subset of coordinates. Every known
      polynomial-time method needs about $k^2/\theta^2$ samples, up to logarithmic factors. Berthet and
      Rigollet showed that beating this rate in polynomial time would solve planted clique faster than
      anyone knows how to. Later reductions by Brennan, Bresler, and Huleihel and low-degree
      likelihood ratio calculations give further evidence. None of this is an unconditional proof,
      which is why the gap is a conjecture, not a theorem.
  - q: "Why does Kornblith and colleagues' paper argue against comparing neural network layers with plain canonical correlation?"
    a: >-
      Canonical correlation is invariant to every invertible linear transformation of either
      representation. When a layer has at least as many units as there are examples, almost any two
      representations can be linearly mapped onto each other, so the canonical correlations are all
      close to one and say nothing. Kornblith and colleagues propose centred kernel alignment, which
      is invariant only to orthogonal transformations and isotropic scaling. It keeps enough
      structure to tell layers and networks apart.
---

The postgraduate tier fixed the dimension $p$ and let $n$ grow, and in that
regime multivariate analysis is finished mathematics: Hotelling's $T^2$,
Wilks' $\Lambda$, Anderson's eigenvalue asymptotics, and the factor and
discriminant models are textbook results. What is not finished is the regime
in which $p$ grows with $n$ or exceeds it. There, the sample covariance
matrix is a biased picture of the population one, principal components can be
pure noise, and a sparse signal can be detectable in principle but
apparently not in polynomial time. The same eigenvector problems also reappear
inside representation learning, where the open questions are about what a
learned embedding identifies.

## What is settled

For fixed $p$, the Wishart theory gives exact $F$ laws for $T^2$, exact or
chi-squared laws for Wilks' $\Lambda$, and $\sqrt n$ asymptotics for sample
eigenvalues and eigenvectors when the population eigenvalues are distinct.
When $p/n \to \gamma \in (0, \infty)$, the empirical eigenvalue distribution of
a null sample covariance converges to the Marchenko-Pastur law. Johnstone's
[On the distribution of the largest eigenvalue in principal components analysis](https://doi.org/10.1214/aos/1009210544)
(2001) shows that the largest eigenvalue, centred and scaled, has the
Tracy-Widom limit. Baik, Ben Arous, and Péché's
[Phase transition of the largest eigenvalue for non-null complex sample covariance matrices](https://arxiv.org/abs/math/0403022)
(2005) established the BBP transition for complex data, and later work
extended it to real data. A population spike $\ell$, against unit
noise, separates from the bulk only when $\ell > 1 + \sqrt\gamma$, and below that
threshold the leading sample eigenvector is asymptotically orthogonal to the
truth.

## Open questions

**Inference for components in the proportional regime.** Point estimation
has sharp answers. Donoho, Gavish, and Johnstone's
[Optimal shrinkage of eigenvalues in the spiked covariance model](https://arxiv.org/abs/1311.0851)
(2018) derive the optimal eigenvalue shrinker for each of many loss functions.
Ledoit and Wolf's
[Nonlinear shrinkage estimation of large-dimensional covariance matrices](https://doi.org/10.1214/12-AOS989)
(2012) handle a general spectrum. Confidence statements are harder. A loading
vector's sampling law depends on the unknown spectrum near the spike and on
the noise's fourth moments, and valid intervals for loadings or for the number
of components near the threshold remain open. It is hard because the limits
are not Gaussian, and they degenerate at the threshold, where any practical
procedure has to work.

**The computational gap in sparse PCA.** Berthet and Rigollet's
[Computational lower bounds for sparse PCA](https://arxiv.org/abs/1304.0828)
(2013) showed that detecting a $k$-sparse spike needs about $k$ samples
information-theoretically, up to logarithmic factors, but about $k^2$ for any
polynomial-time test if planted clique is hard. Brennan, Bresler, and
Huleihel's
[Reducibility and computational lower bounds for problems with planted sparse structure](https://arxiv.org/abs/1806.07508)
(2018) sharpened the reductions. Ding, Kunisky, Wein, and Bandeira's
[Subexponential-time algorithms for sparse PCA](https://arxiv.org/abs/1907.11635)
(2019) traced the trade-off between running time and sample size. The open
problem is to prove such gaps from weaker assumptions. The low-degree
conjecture behind much of this evidence is still a conjecture.

**Mean tests that adapt to the alternative.** $T^2$ fails at $p \ge n$. Chen and
Qin's
[A two-sample test for high-dimensional data with applications to gene-set testing](https://doi.org/10.1214/09-AOS716)
(2010) drop $S^{-1}$ and estimate $\lVert\mu_1 - \mu_2\rVert^2$ directly, which
gives power against dense alternatives. Cai, Liu, and Xia's
[Two-sample test of high dimensional means under dependence](https://doi.org/10.1111/rssb.12034)
(2014) use a maximum-type statistic after a precision-matrix transform, which
gives power against sparse ones. A test that is rate-optimal against both kinds
of alternative, under unknown dependence, with a reliable null calibration, is
not settled. The calibration is the hard part: maximum-type statistics
converge to their extreme-value limits slowly.

**How many factors, when the factors are weak.** Bai and Ng's
[Determining the number of factors in approximate factor models](https://doi.org/10.1111/1468-0262.00273)
(2002) count factors consistently when every factor loads on a non-vanishing
fraction of the $p$ series. Fan, Liao, and Mincheva's
[Large covariance estimation by thresholding principal orthogonal complements](https://arxiv.org/abs/1201.0175)
(2013) build covariance estimators on the same strong-factor assumption. When
factors are weak, their eigenvalues sit near the noise bulk, the BBP threshold
returns, and both counting and estimation lose their guarantees.

## How to think about this

Start every problem by naming the regime: fixed $p$, $p/n \to \gamma$, or
$p \gg n$ with structure such as sparsity or low rank. The same question has a
different answer in each regime, and a paper's contribution is often to move
a classical result from one regime to the next.

The workhorse proofs are spectral. In the proportional regime they use the
Stieltjes transform of the empirical spectral distribution, deterministic
equivalents for resolvents, and perturbation of a low-rank signal plus a
random matrix. For lower bounds, they compare the likelihood ratio's second
moment with one, and for computational lower bounds they use average-case
reductions or low-degree polynomials.

A result is publishable rather than merely true when it closes a gap between
an upper and a lower bound, finds a phase transition and the behaviour on both
sides, or gives a procedure whose guarantee holds without a tuning parameter
that depends on the unknown spectrum. A useful habit is to simulate the
spiked model first. If your estimator's error does not change at
$\ell = 1 + \sqrt\gamma$, either it is doing something clever or it is wrong.

## In modern machine learning

The classical objects survive inside representation learning, often under
other names.

**Principal components became the linear autoencoder.** Baldi and Hornik's
[Neural networks and principal component analysis: learning from examples without local minima](<https://doi.org/10.1016/0893-6080(89)90014-2>)
(1989) show that a linear autoencoder with a bottleneck has no spurious local
minima. Its global minima project onto the leading principal subspace. A deep
nonlinear autoencoder is the nonlinear generalisation, and anisotropy studies
of language model embeddings, such as Ethayarajh's
[How contextual are contextualized word representations?](https://arxiv.org/abs/1909.00512)
(2019), are principal component analyses in all but name.

**Canonical correlation became a representation similarity measure and a
training objective.** Raghu and colleagues'
[SVCCA](https://arxiv.org/abs/1706.05806) (2017) compares layers by canonical
correlation after a singular value decomposition. Kornblith and colleagues'
[Similarity of neural network representations revisited](https://arxiv.org/abs/1905.00414)
(2019) show that canonical correlation's invariance to every invertible linear
map is too much when width exceeds sample size, and replace it with centred
kernel alignment. As a training objective,
[Deep canonical correlation analysis](https://proceedings.mlr.press/v28/andrew13.html)
(2013) learns two nonlinear maps whose outputs are maximally correlated.
[Barlow Twins](https://arxiv.org/abs/2103.03230) (2021) pushes the
cross-correlation matrix of two augmented views towards the identity, which is
a whitened, canonical-correlation-like target.

**Spectral decomposition became contrastive learning.** HaoChen and
colleagues'
[Provable guarantees for self-supervised deep learning with spectral contrastive loss](https://arxiv.org/abs/2106.04156)
(2021) show that a contrastive loss is minimised by the leading eigenfunctions
of a graph that links augmented views. This is principal components on a
population graph instead of a covariance matrix.

**Rotation indeterminacy became identifiability.** Factor loadings are
identified only up to rotation. Roeder, Metz, and Kingma's
[On linear identifiability of learned representations](https://arxiv.org/abs/2007.00810)
(2020) show that a broad class of discriminative models learns representations
that are identified up to an invertible linear map. That is the factor
rotation question asked of a different model, and it is one reason comparison
methods quotient out a class of linear maps.

## Where to start reading

- Anderson,
  [An Introduction to Multivariate Statistical Analysis](https://www.wiley.com/en-us/An+Introduction+to+Multivariate+Statistical+Analysis%2C+3rd+Edition-p-9780471360919).
  The reference for the fixed-$p$ theory, including Wishart, $T^2$, MANOVA, and
  principal components.
- Johnstone,
  [On the distribution of the largest eigenvalue in principal components analysis](https://doi.org/10.1214/aos/1009210544)
  (2001). The paper that brought Tracy-Widom laws into statistics.
- Baik, Ben Arous, and Péché,
  [Phase transition of the largest eigenvalue for non-null complex sample covariance matrices](https://arxiv.org/abs/math/0403022)
  (2005). The source of the BBP threshold for spiked models.
- Donoho, Gavish, and Johnstone,
  [Optimal shrinkage of eigenvalues in the spiked covariance model](https://arxiv.org/abs/1311.0851)
  (2018). A model of how to turn a random matrix limit into an optimal
  estimator.
- Berthet and Rigollet,
  [Computational lower bounds for sparse PCA](https://arxiv.org/abs/1304.0828)
  (2013). One of the first reductions from planted clique to a statistical
  problem, and the start of a literature on computational lower bounds.
- Kunisky, Wein, and Bandeira,
  [Notes on computational hardness of hypothesis testing](https://arxiv.org/abs/1907.11636)
  (2019). A tutorial on the low-degree method, with spiked models as the main
  example.
- Kornblith, Norouzi, Lee, and Hinton,
  [Similarity of neural network representations revisited](https://arxiv.org/abs/1905.00414)
  (2019). Canonical correlation and its successors as tools for comparing
  learned representations.
