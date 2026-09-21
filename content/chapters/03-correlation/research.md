---
tier: research
minutes: 15
sources:
  - "Székely, Rizzo & Bakirov (2007), Measuring and testing dependence by correlation of distances"
  - "Shah & Peters (2020), The hardness of conditional independence testing and the generalised covariance measure"
  - "Bickel & Levina (2008), Regularized estimation of large covariance matrices"
  - "Kornblith, Norouzi, Lee & Hinton (2019), Similarity of neural network representations revisited"
questions:
  - q: "What does the Shah and Peters hardness result say about testing conditional independence, and what do they propose instead of chasing a universal test?"
    a: "They prove something stronger than a lack of universal power. If $Z$ is continuous and a test is required to control its size uniformly over the full nonparametric null of distributions with $X \\perp Y \\mid Z$, then that uniform validity forces the test's power against any single fixed alternative down to its significance level: it cannot reliably detect even one specific departure from conditional independence, let alone all of them. Rather than chase a test with this impossible uniform guarantee, they propose the generalised covariance measure, which regresses $X$ and $Y$ on $Z$ nonparametrically and tests whether the residuals are correlated, accepting validity against a narrower, named class of alternatives in exchange for a test that actually has power."
  - q: "In the proportional regime where $p/n$ tends to a constant, what happens to the eigenvalues of a sample covariance matrix, and what does shrinkage buy you?"
    a: "Even when the true covariance is the identity, the sample covariance's eigenvalues spread out according to the Marchenko-Pastur law rather than clustering near 1: the largest sample eigenvalues are biased upward and the smallest are biased downward, and the bias does not vanish as $n$ grows unless $p/n \\to 0$. Shrinkage estimators pull the sample covariance toward a simpler, lower-variance target, trading a small amount of bias for a large reduction in variance, which lowers the total estimation error in matrix norm precisely in the regime where the raw sample covariance is worst."
  - q: "Why can distance correlation catch a dependency that Pearson correlation misses, and what does that ability cost?"
    a: "Distance correlation is built from the characteristic functions of pairwise distances rather than from a single linear moment, and its defining property is that it equals zero if and only if the two variables are independent, whatever the shape of the dependence. It catches relationships such as $Y = X^2$ that a linear correlation is structurally blind to. The cost is computational, since the direct statistic requires $O(n^2)$ work in the sample size, and interpretive, since a nonzero value has no fixed scale comparable to $\\rho \\in [-1,1]$ to read its practical size off directly."
  - q: "Give one concrete way that correlation resurfaces inside a transformer's attention mechanism."
    a: "Before the softmax, an attention score between a query vector $q$ and a key vector $k$ is $q^\\top k / \\sqrt{d}$, an unnormalised inner product between the two vectors, scaled by the square root of their dimension. When the query and key vectors are roughly centred and of comparable norm across a layer, this score behaves like an uncentred, unscaled correlation between the two representations, and the softmax converts a row of these scores into a set of weights that favour the keys most aligned with the query in exactly this inner-product sense."
---

The chapter settled two centuries ago rests on Cauchy-Schwarz and a small
number of theorems about the Gaussian case, and none of it is contested. What
is open is everything that starts once the tidy scalar case stops holding:
testing whether two high-dimensional vectors are dependent at all,
estimating an entire covariance matrix when there are almost as many
variables as observations, and deciding what "related" even means once you
leave the linear, low-dimensional setting correlation was built for.

## What is settled

Correlation is bounded in $[-1,1]$ by Cauchy-Schwarz, with equality exactly
under an affine relationship, and independence implies zero correlation but
not the reverse outside the Gaussian family, where the two become
equivalent. Copulas separate the dependence structure of a joint
distribution from its marginals, and for a jointly Gaussian vector, a zero
partial correlation is exactly a zero in the precision matrix and exactly a
statement of conditional independence. None of this is where the open
questions live.

## Open questions

**Independence testing in high dimensions.** Classical tests of
independence lose power fast as the dimension of $X$ and $Y$ grows, because
the number of ways two high-dimensional vectors can be dependent grows much
faster than the sample size needed to detect any one of them. Yao, Zhang,
and Shao,
["Testing mutual independence in high dimension via distance covariance,"](https://arxiv.org/abs/1609.09380)
2018, build an aggregated distance-covariance statistic with a tractable
limiting null distribution in this regime, and the general question of how
much power any test can retain as dimension grows, against which
alternatives, stays open.

**Estimating a covariance matrix when $p$ is comparable to $n$.** The
sample covariance matrix is a poor estimator once $p/n$ does not go to
zero, because its eigenvalues spread according to the Marchenko-Pastur law
rather than tracking the population spectrum. Bickel and Levina,
["Regularized estimation of large covariance matrices,"](https://arxiv.org/abs/0803.1909)
2008, show that banding the sample covariance restores consistency in
operator norm when the variables have a natural ordering and the
dependence decays away from the diagonal, and Ledoit and Wolf's
["A well-conditioned estimator for large-dimensional covariance matrices"](<https://doi.org/10.1016/S0047-259X(03)00096-4>)
(2004) shrinks the sample covariance toward a structured target without
assuming an ordering at all. Which structural assumption to impose, and how
to detect from data that it holds, is an active design choice rather than a
solved problem.

**The hardness of conditional independence testing.** Shah and Peters,
["The hardness of conditional independence testing and the generalised
covariance measure,"](https://arxiv.org/abs/1804.07203) 2020, prove that
once $Z$ is continuous, requiring a test of $X \perp Y \mid Z$ to control
its size uniformly over the full nonparametric null forces its power
against any single fixed alternative down to the significance level. The
result retires an entire family of proposed universal
conditional-independence tests at once, and what remains open is which
specific, checkable structural assumptions (smoothness of the conditional
dependence, a parametric residual model) buy
back a test with guaranteed power.

**Choosing among nonlinear dependence measures without an agreed notion of
power.** Distance correlation, mutual information, and the maximal
information coefficient of Reshef and colleagues,
["Detecting novel associations in large data sets,"](https://doi.org/10.1126/science.1205438)
Science, 2011, each detect dependence that a linear correlation misses, but
they disagree on which alternatives they detect efficiently, and the field
has no analogue of the Neyman-Pearson theory that would say which measure
is the right one to reach for against a given class of alternatives.

## How to think about this

A good question about a dependence measure starts from a specific
alternative, not from the measure. Fix a class of joint distributions you
want to distinguish from independence, such as a sparse nonlinear signal
buried in noise, or a shift restricted to a low-rank subspace, and ask
whether a candidate statistic has power against that class as the sample
size and dimension both grow. A measure that is theoretically appealing
because it vanishes exactly under independence, such as distance
correlation or mutual information, can still have negligible power against
the alternative that matters in a given application, and demonstrating that
gap, or closing it, is where a result becomes useful rather than merely
elegant.

The proof techniques cluster around a few tools. Characteristic functions
and U-statistics build the null distribution of a distance-covariance-style
statistic without assuming a parametric form. Random matrix theory,
particularly the resolvent of the sample covariance matrix and its
deterministic equivalents, drives the exact risk calculations behind
shrinkage and banding. Two-point and mixture reductions, in the style of
Le Cam, turn a hardness claim such as Shah and Peters' into a clean
impossibility statement rather than a simulation-based impression. A result
becomes publishable rather than merely true when it either produces a test
with certified power under a named, checkable assumption, or proves that no
such test exists without one, since either outcome retires a family of
heuristic proposals at once.

## In modern machine learning

**Cosine similarity between embeddings is an uncentred correlation.**
Comparing two embedding vectors by the cosine of the angle between them is
exactly $\rho$ computed without subtracting the means first, and it
inherits the same blind spot for anything beyond a linear alignment. Steck,
Ekanadham, and Kallus,
["Is cosine-similarity of embeddings really about similarity?"](https://arxiv.org/abs/2403.05440)
2024, show that in embeddings learned by a regularised linear model, cosine
similarity can be made to output an arbitrary, implicitly regularisation-dependent
ranking, so a similarity score computed this way is not measuring a fixed
geometric property of the underlying model.

**Representational similarity analysis measures correlation between
correlation matrices.** Kriegeskorte, Mur, and Bandettini,
["Representational similarity analysis: connecting the branches of systems
neuroscience,"](https://www.frontiersin.org/journals/systems-neuroscience/articles/10.3389/neuro.06.004.2008/full)
2008, compare two systems, a brain region and a model layer, by building a
matrix of pairwise dissimilarities between their responses to the same
stimuli and correlating the two matrices, turning "do these two systems
represent stimuli similarly" into a correlation of correlations. Kornblith,
Norouzi, Lee, and Hinton,
["Similarity of neural network representations revisited,"](https://arxiv.org/abs/1905.00414)
2019, formalise a closely related quantity, centred kernel alignment, as
a normalised inner product between the Gram matrices of two layers'
activations, and show it recovers correspondences between independently
trained networks that a naive correlation of individual units cannot.

**Attention scores are scaled, unnormalised inner products.** Vaswani and
colleagues,
["Attention is all you need,"](https://arxiv.org/abs/1706.03762) 2017,
define the score between a query and a key as $q^\top k/\sqrt{d}$, and the
softmax over a row of these scores is exactly a weighting by how aligned
each key is with the query in inner-product terms, the mechanism this
chapter's inner-product view of covariance makes literal rather than
metaphorical.

## Where to start reading

- Székely, Rizzo, and Bakirov,
  ["Measuring and testing dependence by correlation of distances,"](https://doi.org/10.1214/009053607000000505)
  Annals of Statistics, 2007. The paper that defines distance correlation
  and proves it detects any dependence, not only linear dependence.
- Shah and Peters,
  ["The hardness of conditional independence testing and the generalised
  covariance measure,"](https://arxiv.org/abs/1804.07203) 2020. The
  impossibility result for universal conditional-independence testing, and
  a workable test for a structured alternative.
- Bickel and Levina,
  ["Regularized estimation of large covariance matrices,"](https://arxiv.org/abs/0803.1909)
  2008. Banding a sample covariance matrix back to consistency when $p$
  and $n$ grow together.
- Kornblith, Norouzi, Lee, and Hinton,
  ["Similarity of neural network representations revisited,"](https://arxiv.org/abs/1905.00414)
  2019. Centred kernel alignment, and why naive correlation fails to
  compare wide layers.
- Kriegeskorte, Mur, and Bandettini,
  ["Representational similarity analysis,"](https://www.frontiersin.org/journals/systems-neuroscience/articles/10.3389/neuro.06.004.2008/full)
  2008. The neuroscience origin of comparing systems through their
  dissimilarity matrices.
- Vaswani and colleagues,
  ["Attention is all you need,"](https://arxiv.org/abs/1706.03762) 2017.
  The architecture that made scaled inner products the central computation
  of modern language models.
- Steck, Ekanadham, and Kallus,
  ["Is cosine-similarity of embeddings really about similarity?"](https://arxiv.org/abs/2403.05440)
  2024. A caution against treating an embedding's cosine similarity as a
  fixed geometric fact rather than an artefact of how the embedding was
  trained.
