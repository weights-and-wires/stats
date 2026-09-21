---
tier: research
minutes: 16
sources:
  - "Cai, Ren, and Zhou (2016), Estimating structured high-dimensional covariance and precision matrices: Optimal rates and adaptive estimation"
  - "Aas, Czado, Frigessi, and Bakken (2009), Pair-copula constructions of multiple dependence"
  - "Shah and Peters (2020), The hardness of conditional independence testing and the generalised covariance measure"
  - "Yang and colleagues (2019), XLNet: Generalized autoregressive pretraining for language understanding"
questions:
  - q: "Why can no valid test of conditional independence have power against every alternative, according to Shah and Peters, and what do practitioners do instead?"
    a: "Shah and Peters show that for any level-alpha test of X independent of Y given Z, with Z continuous, there exist alternatives arbitrarily close to the null under which the test has power no better than alpha, because a finite sample cannot distinguish a true conditional independence from a false one that differs only in a region the sample never lands in with enough density. Practitioners respond by giving up on power against every alternative and instead targeting a restricted class, such as the generalised covariance measure, which tests a specific and interpretable form of dependence, typically the extent to which residuals from flexible regressions of X and Y on Z remain correlated, at the cost of missing dependence outside that class."
  - q: "In the proportional high-dimensional regime, why does a larger sample size not restore the sample covariance matrix to the population one?"
    a: "In the proportional regime, the number of variables p and the sample size n grow together so that p/n converges to a positive constant gamma, rather than n growing with p fixed. Under that regime the eigenvalues of the sample covariance matrix spread out according to a Marchenko-Pastur-type limiting law even when the population covariance is the identity, and this spreading persists no matter how large n and p both become, because what matters is the ratio, not the raw sample size. Estimating the population covariance, or objects built from it such as ridge regression risk, then requires either more data relative to p, so that the ratio itself shrinks, or an estimator that accounts for the spectral distortion directly, such as a shrinkage or random-matrix-corrected estimator."
  - q: "What can a vine copula represent that a single Gaussian copula cannot, and why does this matter for tail risk?"
    a: "A Gaussian copula ties every pair of variables together with the same elliptical dependence shape and gives zero tail dependence, meaning extreme values in one variable carry no extra information about extreme values in another beyond what the correlation already implies. A vine copula builds a joint distribution from a cascade of bivariate copulas, one per edge of a tree structure, and lets each pair use a different copula family, so some pairs can carry heavy tail dependence, such as a Student-t or Clayton copula, while others stay Gaussian or independent. This matters for tail risk because a portfolio's joint extreme-loss probability depends on tail dependence specifically, and a model that assumes it away by using a single Gaussian copula for everything will understate the chance of simultaneous large losses."
  - q: "In what sense is a transformer's attention weight a conditional distribution, and what does the kernel-smoothing view of attention explain?"
    a: "For a fixed query position, the softmax over similarity scores to every key position produces a set of non-negative weights summing to 1, which is formally a probability distribution over positions, and the attention output is the expectation of the value vectors under that distribution. The kernel-smoothing view identifies this construction with the Nadaraya-Watson estimator, which estimates a conditional expectation by weighting nearby training points more heavily according to a kernel; under this view, the query-key similarity plays the role of the kernel bandwidth and shape, and this explains why attention behaves like local averaging over positions the query finds similar, and why changing the similarity function or the temperature of the softmax has the same qualitative effect as changing a kernel's bandwidth in classical nonparametric regression."
---

The postgraduate tier closed the finite-dimensional theory of several
variables: joint and conditional distributions are well defined under
Fubini-Tonelli, the multivariate normal is closed under affine maps and
conditioning, and its independence and covariance properties are settled
theorems with known exceptions. What stays open is what happens once "several"
becomes "many": estimating a joint object with more unknown parameters than
there is data to pin them down, representing dependence that is not linear or
Gaussian, and testing whether a dependence exists at all without assuming its
shape in advance. The same three problems resurface, under different names, in
machine learning research.

## What is settled

A joint density determines its marginals by integration and its conditionals
by division, and independence is exactly the factorisation of the joint
density into the marginals, on a rectangular support. The multivariate normal
is closed under affine transformation, its marginals and conditionals are
normal with the conditional mean linear in the conditioning variable, and zero
covariance implies independence for jointly normal vectors specifically, not
for normal marginals glued together some other way. None of this is where
current research sits.

## Open questions

**Estimating a high-dimensional covariance or precision matrix.** When the
number of variables $p$ is comparable to or exceeds the sample size $n$, the
sample covariance matrix is a poor estimator of the population one: its
eigenvalues spread out even when the truth is the identity, a distortion that
more data alone does not fix because it depends on the ratio $p/n$ rather than
on $n$ by itself. Recovering a usable estimate requires assuming structure,
such as sparsity in the precision matrix, which is equivalent to a graphical
model in which zero entries mark conditional independence between pairs of
variables given the rest. Cai, Ren, and Zhou's survey,
[Estimating structured high-dimensional covariance and precision matrices: optimal rates and adaptive estimation](https://doi.org/10.1214/15-EJS1081)
(2016), collects the minimax rates known for several such structural
assumptions, and matching a rate to a structure that holds in a given
application, rather than one chosen for mathematical convenience, remains an
active question.

**Modelling dependence beyond the Gaussian copula.** Any joint distribution
splits into its marginals and a copula that captures the dependence between
them alone, and the Gaussian copula, the default choice for decades, assigns
zero tail dependence to every pair, understating the chance of simultaneous
extreme outcomes. Vine copulas, built from a cascade of bivariate copulas
along a tree, let each pair carry its own dependence shape, as in Aas, Czado,
Frigessi, and Bakken's
[Pair-copula constructions of multiple dependence](https://doi.org/10.1016/j.insmatheco.2007.02.001)
(2009). Choosing the tree structure and the copula family per edge from data,
rather than by hand, scales badly past a few dozen variables, and this
combinatorial selection problem is unsolved in high dimensions.

**Testing conditional independence without assuming its form.** Two variables
being independent given a third is the defining condition of an edge missing
from a graphical model, and it is the assumption behind causal claims made
from observational data. Shah and Peters's
[The hardness of conditional independence testing and the generalised covariance measure](https://arxiv.org/abs/1804.07203)
(2020) proves that no test of conditional independence, given a continuous
conditioning variable, can have power against every alternative at a fixed
sample size: the null and some alternative are always close enough to be
statistically indistinguishable. Every practical test therefore targets a
restricted class of dependence, and knowing which restriction a given method
smuggles in, and how much it costs when the restriction is wrong, is an open
question for each new method proposed.

**Understanding the sample covariance matrix as $p$ and $n$ grow together.**
Bartlett, Long, Lugosi, and Tsigler's
[Benign overfitting in linear regression](https://www.pnas.org/doi/10.1073/pnas.1907378117)
(2020) shows that a minimum-norm estimator built from a distorted sample
covariance matrix can still generalise well, provided the population
covariance spectrum decays in a specific way. Extending this exact,
spectrum-dependent characterisation from linear regression to other joint
objects built from many correlated variables, such as high-dimensional
classifiers and kernel methods, is a live line of work in this proportional
regime.

## How to think about this

The recurring move is to ask what happens to a classical joint-distribution
result once the number of variables and the amount of data grow at comparable
rates, rather than one being fixed while the other grows without bound. A
covariance matrix, a precision matrix, and a copula are each objects with
$O(p^2)$ or more free parameters, and the question is never whether they can
be estimated exactly with finite data; they cannot. The question is which
constraint, sparsity, a low-rank structure, a tree-structured copula, a
bounded degree in a graphical model, cuts the effective number of parameters
down to something $n$ can identify, and what is lost when that constraint is
wrong.

A result becomes publishable here when it does one of two things: it names a
structural assumption under which a specific estimator attains a rate matching
a proven lower bound, closing the gap exactly, or it proves that no estimator
or test can do better than a stated rate without that assumption, which
retires an entire family of proposed fixes at once. Shah and Peters's
impossibility result is the second kind, and it is prized precisely because it
tells the field where to stop looking rather than where to look next.

Proofs in this area combine two habits worth carrying into any high-dimensional
problem: reduce the estimation question to a testing question between two
carefully chosen hypotheses that are hard to distinguish but have different
answers, and track exactly which moment or tail condition each step of the
argument consumes, because in the classical, fixed-$p$ setting those
conditions are free and in the high-dimensional setting they are the entire
difficulty.

## In modern machine learning

The joint-distribution vocabulary of this chapter reappears twice in current
language model research, in the object a transformer computes and in the
factorisation it uses to write down a probability over an entire sequence.

**Attention is a learned conditional distribution over positions.** For a
fixed query, softmax over similarity scores produces non-negative weights
summing to 1 across the key positions, and the attention output is the
expectation of the value vectors under that distribution. Tsai, Bai, Yamada,
Morency, and Salakhutdinov's
[Transformer dissection: a unified understanding of transformer's attention via the lens of kernel](https://arxiv.org/abs/1908.11775)
(2019) makes this precise by identifying attention with the Nadaraya-Watson
kernel estimator from nonparametric regression, in which the query-key
similarity plays the role of a kernel bandwidth: two tokens attend to each
other in proportion to how alike their representations look, exactly as a
kernel regression weights nearby training points more heavily.

**Factorising a joint distribution over a sequence is a choice, not a
necessity.** Writing $P(x_1,\dots,x_n)$ as
$\prod_i P(x_i \mid x_1,\dots,x_{i-1})$, left to right, is the standard
autoregressive factorisation trained by every GPT-style language model, and it
is one valid factorisation among the $n!$ orderings the chain rule of
probability permits. Yang and colleagues'
[XLNet: generalized autoregressive pretraining for language understanding](https://arxiv.org/abs/1906.08237)
(2019) trains a model to maximise the expected log-likelihood over
permutations of the factorisation order rather than committing to left-to-right,
showing the order is a modelling choice with measurable consequences for what
the model learns. Hoogeboom, Nielsen, Jaini, Forré, and Welling's
[Autoregressive diffusion models](https://arxiv.org/abs/2110.02037) (2021) push
the same point further, generalising the autoregressive factorisation to
arbitrary and even continuous-time orderings, and showing that discrete
diffusion models are a limiting case of an autoregressive model with an
unconventional order.

## Where to start reading

- Cai, Ren, and Zhou,
  [Estimating structured high-dimensional covariance and precision matrices: optimal rates and adaptive estimation](https://doi.org/10.1214/15-EJS1081)
  (2016). The survey of minimax rates for sparse, bandable, and low-rank
  covariance and precision matrices.
- Friedman, Hastie, and Tibshirani,
  [Sparse inverse covariance estimation with the graphical lasso](https://doi.org/10.1093/biostatistics/kxm045)
  (2008). The algorithm that turned sparse precision matrix estimation, and
  therefore Gaussian graphical model estimation, into routine computation.
- Aas, Czado, Frigessi, and Bakken,
  [Pair-copula constructions of multiple dependence](https://doi.org/10.1016/j.insmatheco.2007.02.001)
  (2009). The paper that introduced vine copulas as a way past the Gaussian
  copula's flat tail dependence.
- Shah and Peters,
  [The hardness of conditional independence testing and the generalised covariance measure](https://arxiv.org/abs/1804.07203)
  (2020). The impossibility result that shapes every conditional independence
  test proposed since, and the test it proposes as a practical response.
- Bartlett, Long, Lugosi, and Tsigler,
  [Benign overfitting in linear regression](https://www.pnas.org/doi/10.1073/pnas.1907378117)
  (2020). The exact characterisation of when a distorted, high-dimensional
  sample covariance matrix still supports good generalisation.
- Tsai, Bai, Yamada, Morency, and Salakhutdinov,
  [Transformer dissection: a unified understanding of transformer's attention via the lens of kernel](https://arxiv.org/abs/1908.11775)
  (2019). The paper that names attention as a kernel-weighted conditional
  expectation over positions.
- Yang and colleagues,
  [XLNet: generalized autoregressive pretraining for language understanding](https://arxiv.org/abs/1906.08237)
  (2019). The demonstration that the order in an autoregressive factorisation
  is a modelling choice, trained here as an expectation over permutations.
