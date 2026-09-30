---
tier: research
minutes: 22
sources:
  - title: "Johnstone (2001), On the distribution of the largest eigenvalue in principal components analysis"
    url: "https://doi.org/10.1214/aos/1009210544"
  - title: "Baik, Ben Arous, and Péché (2005), Phase transition of the largest eigenvalue for non-null complex sample covariance matrices"
    url: "https://arxiv.org/abs/math/0403022"
  - title: "Paul (2007), Asymptotics of sample eigenstructure for a large dimensional spiked covariance model"
    url: "https://www3.stat.sinica.edu.tw/statistica/j17n4/j17n418/j17n418.html"
  - title: "Ledoit and Wolf (2004), A well-conditioned estimator for large-dimensional covariance matrices"
    url: "https://doi.org/10.1016/S0047-259X(03)00096-4"
  - title: "Meinshausen and Bühlmann (2006), High-dimensional graphs and variable selection with the lasso"
    url: "https://arxiv.org/abs/math/0608017"
  - title: "Ravikumar, Wainwright, Raskutti, and Yu (2011), High-dimensional covariance estimation by minimizing l1-penalized log-determinant divergence"
    url: "https://arxiv.org/abs/0811.3628"
  - title: "Misra, Vuffray, and Lokhov (2017), Information theoretic optimal learning of Gaussian graphical models"
    url: "https://arxiv.org/abs/1703.04886"
  - title: "Neykov, Balakrishnan, and Wasserman (2021), Minimax optimal conditional independence testing"
    url: "https://arxiv.org/abs/2001.03039"
  - title: "Kelner, Koehler, Meka, and Moitra (2020), Learning some popular Gaussian graphical models without condition number bounds"
    url: "https://arxiv.org/abs/1905.01282"
  - title: "Baik and Silverstein (2006), Eigenvalues of large sample covariance matrices of spiked population models"
    url: "https://doi.org/10.1016/j.jmva.2005.08.003"
  - title: "Benaych-Georges and Nadakuditi (2011), The eigenvalues and eigenvectors of finite, low rank perturbations of large random matrices"
    url: "https://arxiv.org/abs/0910.2120"
  - title: "Nelsen, An Introduction to Copulas (Springer, 2006)"
    url: "https://link.springer.com/book/10.1007/0-387-28678-0"
  - title: "von Oswald and colleagues (2023), Transformers learn in-context by gradient descent"
    url: "https://arxiv.org/abs/2212.07677"
  - title: "Torroba Hennigen and Kim (2023), Deriving language models from masked language models"
    url: "https://arxiv.org/abs/2305.15501"
---

The core tier named three open fronts: high-dimensional covariance and
precision estimation, dependence beyond the Gaussian copula, and
conditional independence testing, and it linked attention and
autoregressive factorisation to joint distributions. This page works the
central proof technique of the first front on a concrete instance, derives
the phase transition that governs principal components, computes tail
dependence for three copulas, and turns the machine learning links into
identities you can check. It closes with a map of the literature and open
problems stated at the level of a first research project.

## The moment method, on the sample covariance spectrum

Let $\mathbf{X}$ be an $n \times p$ matrix of independent $N(0, 1)$ entries,
so the population covariance is $I_p$, and let
$\hat\Sigma = \mathbf{X}^\top\mathbf{X}/n$. Every population eigenvalue is 1.
The **moment method** studies the empirical distribution of the eigenvalues
$\lambda_1, \dots, \lambda_p$ of $\hat\Sigma$ through its moments,
$\frac1p\sum_j\lambda_j^k = \frac1p\operatorname{tr}\hat\Sigma^k$, because a
trace is a sum over products of entries whose expectations can be counted.

**The worked instance, $k = 2$.** Here $\hat\Sigma$ is uncentred, because
the mean is known to be 0, and the entries are Gaussian, so
$\mathbb{E}[X_{ij}^4] = 3$. Write
$\operatorname{tr}(\mathbf{X}^\top\mathbf{X})^2 = \sum_{j,l}\left(\sum_i X_{ij}X_{il}\right)^2$.
For $j = l$, the inner sum is $\sum_i X_{ij}^2$, a $\chi^2_n$ variable with
second moment $n^2 + 2n$. For $j \ne l$, the cross terms have mean zero and
$\mathbb{E}[(\sum_i X_{ij}X_{il})^2] = \sum_i\mathbb{E}[X_{ij}^2]\mathbb{E}[X_{il}^2] = n$.
So

$$\mathbb{E}\left[\frac1p\operatorname{tr}\hat\Sigma^2\right] = \frac{p(n^2 + 2n) + p(p-1)n}{pn^2} = 1 + \frac{p}{n} + \frac1n$$

For i.i.d. entries with mean 0, variance 1, and fourth moment $m_4$, the
same counting gives $1 + (p + m_4 - 2)/n$. For the book's centred sample
covariance with divisor $n - 1$ and Gaussian data, $(n-1)\hat\Sigma$ is
Wishart with $n - 1$ degrees of freedom and the answer is
$1 + (p + 1)/(n - 1)$. All three share the limit. The population value is
1. With $\gamma = \lim p/n$, the eigenvalues have
second moment $1 + \gamma$, so their variance about their mean of 1 is
$\gamma$, and it does not shrink as $n$ grows with $p/n$ fixed. The same
counting at higher $k$ reduces to non-crossing pairings of $2k$ indices,
counted by Narayana numbers, and gives the third moment $1 + 3\gamma + \gamma^2$.
These are the moments of the **Marchenko-Pastur law**, supported on
$[(1 - \sqrt\gamma)^2, (1 + \sqrt\gamma)^2]$ for $\gamma \le 1$. At
$p = 200$ and $n = 400$, fifty simulated matrices give average second and
third moments of 1.502 and 2.758, against the exact finite-$n$ values
1.5025 and 2.761 (the limit of the third moment is 2.75), and a bulk that
runs from about 0.09 to 2.9 while every population eigenvalue is 1.

**The spiked model and the phase transition.** Put one signal into the
population: $\Sigma = I + \vartheta vv^\top$ with $\lVert v\rVert = 1$. For real
Gaussian data with $\gamma \in (0, 1)$, Paul, building on Baik, Ben Arous,
and Péché's complex case, proved that as $p/n \to \gamma$ the top sample eigenvalue and eigenvector
behave as follows:

$$\lambda_{\max}(\hat\Sigma) \to \begin{cases}(1 + \vartheta)\left(1 + \dfrac{\gamma}{\vartheta}\right), & \vartheta > \sqrt\gamma \\[2mm] (1 + \sqrt\gamma)^2, & \vartheta \le \sqrt\gamma\end{cases} \qquad \langle\hat v, v\rangle^2 \to \begin{cases}\dfrac{1 - \gamma/\vartheta^2}{1 + \gamma/\vartheta}, & \vartheta > \sqrt\gamma \\[2mm] 0, & \vartheta \le \sqrt\gamma\end{cases}$$

Below the threshold $\sqrt\gamma$, principal component analysis sees
nothing: the top eigenvector is asymptotically orthogonal to the truth.
Above it, the eigenvalue separates from the bulk but is biased upward, and
the eigenvector is only partly aligned. With $\gamma = 0.5$ and $\vartheta = 2$
the predictions are 3.75 and 0.70, and thirty simulations at $p = 200$,
$n = 400$ give 3.77 and 0.69. With $\vartheta = 0.5$, below $\sqrt{0.5}
\approx 0.71$, the top eigenvalue sits at the bulk edge and the squared
overlap is 0.06, on its way to zero. This is what the core tier meant by
the sample covariance being a poor estimator in the proportional regime:
not a large variance that more data cures, but a deterministic distortion
at fixed $\gamma$.

## Graphical models, from the precision matrix to regression

The postgraduate deep page proved that for a Gaussian vector,
$X_i \perp X_j \mid \text{rest}$ exactly when $\Theta_{ij} = 0$, and that
$\mathbb{E}[X_i \mid \text{rest}] = -\sum_{j \ne i}(\Theta_{ij}/\Theta_{ii})X_j$
for centred data. Two estimation strategies come straight from those two
facts.

**Neighbourhood selection.** The regression coefficients of $X_i$ on the
rest are non-zero exactly on the neighbours of $i$ in the graph. Meinshausen
and Bühlmann regress each coordinate on all others with a lasso penalty and
read the graph from the supports, proving consistent recovery in high
dimensions under incoherence conditions.

**The graphical lasso.** The Gaussian log-likelihood in $\Theta$ is
$\frac n2[\log\det\Theta - \operatorname{tr}(\hat\Sigma\Theta)]$. Its gradient is
$\frac n2[\Theta^{-1} - \hat\Sigma]$, so the unpenalised maximiser is
$\hat\Sigma^{-1}$, which does not exist once $p > n$. Adding
$-\tau\sum_{i \ne j}|\Theta_{ij}|$, with a penalty weight $\tau > 0$, gives a
concave problem with a unique solution for any $p$, provided every diagonal
entry of $\hat\Sigma$ is positive (Ravikumar and coauthors, Lemma 3). Ravikumar, Wainwright, Raskutti, and Yu showed that it
recovers the sign pattern of $\Theta$ with high probability once $n$ grows
like $d^2\log p$, where $d$ is the maximum degree, under an
irrepresentability condition. The information-theoretic requirement is
only of order $d\log p/\kappa^2$, with $\kappa$ the minimum normalised edge
strength, a lower bound due to Wang, Wainwright, and Ramchandran (2010).
Misra, Vuffray, and Lokhov gave an algorithm that meets it.

## Copulas and tail dependence, computed

**Sklar's theorem.** For a pair $(X, Y)$ with continuous marginals $F_1$ and
$F_2$, the variables $U = F_1(X)$ and $V = F_2(Y)$ are Uniform$(0, 1)$ by the
probability integral transform of [random variables](/book/07-random-variables).
Their joint cdf $C(u, v) = P(U \le u, V \le v)$ is the **copula**, and
$F(x, y) = C(F_1(x), F_2(y))$ for all $x, y$. The copula is unique when the
marginals are continuous, and it carries all the dependence that survives
monotone transformations of each coordinate.

**Tail dependence** measures joint extremes:
$\lambda_U = \lim_{u \to 1}P(V > u \mid U > u)$, and $\lambda_L$ is the
analogous lower-tail limit. Three copulas give three answers.

- **Gaussian copula**, correlation $\rho = 0.5$. $\lambda_U = 0$ for every
  $|\rho| < 1$, but the approach is slow: $P(V > u \mid U > u)$ is 0.129 at
  $u = 0.99$ and 0.054 at $u = 0.999$. Independence would give 0.01 and
  0.001.
- **Student $t$ copula**, $\nu$ degrees of freedom. The tail coefficient is
  $\lambda = 2\,t_{\nu+1}\!\left(-\sqrt{(\nu + 1)(1 - \rho)/(1 + \rho)}\right)$,
  with $t_{\nu+1}$ the Student cdf. At $\nu = 4$ and $\rho = 0.5$ it is
  0.253: a quarter of extreme events in one coordinate stay extreme in the
  other, however far into the tail you go.
- **Clayton copula**, $C(u, v) = (u^{-\theta} + v^{-\theta} - 1)^{-1/\theta}$.
  Then $C(u, u)/u = (2 - u^\theta)^{-1/\theta} \to 2^{-1/\theta}$ as
  $u \to 0$, so $\lambda_L = 2^{-1/\theta}$, which is 0.707 at $\theta = 2$,
  while $\lambda_U = 0$. The dependence lives in joint crashes, not joint
  booms.

A model that fits every pair's correlation with a Gaussian copula can
therefore match the data's correlation matrix exactly and still assign
zero limiting probability to the simultaneous extremes that dominate risk.

## The machine learning links, as identities

**Softmax attention is kernel regression with a key-dependent weight.**
For a query $q$ and keys $k_j$ in $\mathbb{R}^d$,

$$\frac{q^\top k_j}{\sqrt d} = -\frac{\lVert q - k_j\rVert^2}{2\sqrt d} + \frac{\lVert q\rVert^2}{2\sqrt d} + \frac{\lVert k_j\rVert^2}{2\sqrt d}$$

The $\lVert q\rVert^2$ term is common to every $j$ and cancels in the softmax.
So the attention weights are

$$w_j \propto \exp\!\left(-\frac{\lVert q - k_j\rVert^2}{2\sqrt d}\right)\exp\!\left(\frac{\lVert k_j\rVert^2}{2\sqrt d}\right)$$

a Gaussian kernel of variance $\sqrt d$ times a weight on each key. When
all keys have equal norm, which query-key normalisation, rescaling each key
to a fixed norm, enforces exactly,
attention is exactly the Nadaraya-Watson estimate of
$\mathbb{E}[\text{value} \mid \text{key} = q]$ with a Gaussian kernel. Plain
layer normalisation, applied before the key projection, does not enforce
equal key norms. When norms differ, keys with large norm get extra mass regardless of their
distance from the query.

**Linear attention computes a Gaussian conditional mean.** Suppose a context
holds pairs $(x_i, y_i)$ from a jointly Gaussian model with
$\operatorname{Cov}(x) = I$, and the target is
$\mathbb{E}[y \mid x_q] = \Sigma_{yx}\Sigma_{xx}^{-1}x_q = \Sigma_{yx}x_q$, the
postgraduate conditional-mean formula. The plug-in estimate
$\hat\Sigma_{yx}x_q = \frac1n\sum_i y_i\,(x_i^\top x_q)$ is a linear attention
layer with keys $x_i$, values $y_i$, and query $x_q$. It is also one step of
gradient descent from zero on the least squares loss
$\frac1{2n}\sum_i\lVert y_i - Wx_i\rVert^2$ with unit step size. von Oswald and
colleagues show that trained linear self-attention layers learn this
construction.

**The autoregressive order changes what a restricted model can represent.**
With unlimited capacity, every ordering of the chain rule represents every
joint distribution. With restricted conditionals, it does not. Let
$X \sim \text{Bernoulli}(\tfrac12)$ and $Y \mid X \sim N(2X - 1, 1)$. Take a
model class whose conditionals are either Bernoulli with logistic-linear
log-odds or Gaussian with linear mean. Ordering $(X, Y)$ is exact: a
Bernoulli, then a Gaussian with mean $2x - 1$. Ordering $(Y, X)$ fails at
its first factor, because the marginal of $Y$ is the mixture
$\frac12N(-1, 1) + \frac12N(1, 1)$, not a Gaussian, even though its second
factor, with log-odds $\log\frac{P(X = 1 \mid y)}{P(X = 0 \mid y)} = 2y$, is
representable. Masked language models go one step further and learn only
full conditionals $q(x_i \mid x_{-i})$, which need not be the conditionals of
any joint. Torroba Hennigen and Kim study how to recover the closest joint
from them.

## A map of the literature

Each line of work below settled something specific.

- **Random matrices.** The Marchenko-Pastur law gives the limiting
  spectrum. Johnstone (2001) showed that the largest eigenvalue under the
  null fluctuates on the scale $n^{-2/3}$ with a Tracy-Widom limit, which
  gave principal component analysis its first high-dimensional null
  distribution for the largest eigenvalue. Baik, Ben Arous, and Péché (2005)
  found the phase transition for complex Gaussian data. Paul (2007) gave the
  eigenvector limits for real Gaussian data, [Baik and Silverstein
  (2006)](https://doi.org/10.1016/j.jmva.2005.08.003) proved the eigenvalue
  limits for i.i.d. entries with finite fourth moment, and
  [Benaych-Georges and Nadakuditi (2011)](https://arxiv.org/abs/0910.2120)
  derived eigenvalue and eigenvector limits for low-rank perturbations of
  rotationally invariant noise.
- **Covariance estimation.** Ledoit and Wolf (2004) shrank $\hat\Sigma$
  toward a multiple of the identity with a data-chosen weight, giving a
  well-conditioned estimator for any $p/n$. Cai, Ren, and Zhou's survey,
  cited in the core tier, collects the minimax rates under sparsity,
  bandedness, and low rank.
- **Graphical models.** Meinshausen and Bühlmann (2006) introduced
  neighbourhood selection. Ravikumar and coauthors (2011) analysed the
  graphical lasso. Misra, Vuffray, and Lokhov (2017) matched the
  information-theoretic sample complexity. [Kelner, Koehler, Meka, and
  Moitra (2020)](https://arxiv.org/abs/1905.01282) gave fixed
  polynomial-time algorithms that learn attractive and walk-summable
  Gaussian graphical models from a logarithmic number of samples, with no
  condition-number or incoherence assumptions.
- **Conditional independence.** Shah and Peters (2020), in the core tier,
  proved that no test has power against every alternative. Neykov,
  Balakrishnan, and Wasserman (2021) responded by imposing smoothness on how
  the conditional laws vary with $Z$. For $Z \in [0, 1]^{d_Z}$ they proved
  lower bounds on the separation in total variation that a test can
  detect, and matching upper bounds for $d_Z = 1$ and $2$, at the rate
  $n^{-2s/((4 + d_Z)s + 2)}$ for smoothness $s$.
- **Copulas.** Nelsen's text is the standard reference for Sklar's
  decomposition, the Archimedean families such as Clayton, and tail
  dependence. Aas and coauthors (2009), in the core tier, introduced
  pair-copula constructions for many variables.

## Open problems, stated precisely

**Sample-optimal and fast graphical model selection.** For Gaussian graphical
models on $p$ nodes with maximum degree $d$ and minimum normalised edge
strength $\kappa$, $n \asymp d\log p/\kappa^2$ samples are necessary and
sufficient for exact support recovery. The DICE algorithm of Misra, Vuffray,
and Lokhov achieves this in time $O(p^{2d+1})$, polynomial in $p$ only when
$d = O(1)$, and its simpler variant SLICE has a search phase costing
$O(p^{d+1})$. Kelner and coauthors remove the dependence on $d$ in the
exponent for attractive and walk-summable models. Open: for general sparse
Gaussian graphical models that are neither attractive nor walk-summable,
find an algorithm that runs in time polynomial in both $p$ and $d$ and
succeeds with $n = O(d\log p/\kappa^2)$ without incoherence conditions, or
give evidence, such as a statistical-query or low-degree lower bound, that
no such algorithm exists.

**Conditional independence with a multivariate conditioning variable.**
Neykov, Balakrishnan, and Wasserman obtain matching minimax bounds only for
$d_Z \le 2$, and their tests bin the support of $Z$, which scales badly as
$d_Z$ grows. Open: prove matching upper bounds for $d_Z > 2$, which the
authors leave open, and decide whether regression-based tests such as the
generalised covariance measure attain the rate
$n^{-2s/((4 + d_Z)s + 2)}$ or fall short of it.

**Spiked models without finite fourth moments, and near the threshold.**
For i.i.d. entries with finite fourth moment, Baik and Silverstein's
eigenvalue limits keep the threshold $\sqrt\gamma$, and Benaych-Georges and
Nadakuditi cover rotationally invariant noise. Open: the location of the
threshold and the eigenvector overlap when the entries have infinite fourth
moment or strong dependence across coordinates, and, for estimators other
than the sample covariance, such as shrinkage estimators or sparse
principal components, how the threshold and overlap change when
$\vartheta$ is near $\sqrt\gamma$ and the eigenvector is sparse.

**Joints from conditionals.** Given learned conditionals
$q(x_i \mid x_{-i})$ over sequences of length $L$, find the joint whose full
conditionals are closest to them in expected Kullback-Leibler divergence.
The exact problem is tractable for $L = 2$, which is where Torroba Hennigen
and Kim work. Open: approximation guarantees for tractable procedures at
realistic $L$, and conditions on $q$ under which Gibbs sampling from the
conditionals converges to that closest joint.

## Further reading

- [Johnstone, On the distribution of the largest eigenvalue in principal components analysis](https://doi.org/10.1214/aos/1009210544).
  The paper that brought Tracy-Widom limits into statistics and set up the
  spiked model.
- [Paul, Asymptotics of sample eigenstructure for a spiked covariance model](https://www3.stat.sinica.edu.tw/statistica/j17n4/j17n418/j17n418.html).
  The eigenvalue and eigenvector limits for real data used in the phase
  transition section.
- [Ravikumar, Wainwright, Raskutti, and Yu, l1-penalized log-determinant divergence](https://arxiv.org/abs/0811.3628).
  The graphical lasso's sample complexity and the irrepresentability
  condition behind it.
- [Neykov, Balakrishnan, and Wasserman, Minimax optimal conditional independence testing](https://arxiv.org/abs/2001.03039).
  How far smoothness assumptions recover testability after the Shah-Peters
  impossibility result.
- [Nelsen, An Introduction to Copulas](https://link.springer.com/book/10.1007/0-387-28678-0).
  Sklar's theorem, the Archimedean families, and tail dependence, with
  proofs.
- [von Oswald and colleagues, Transformers learn in-context by gradient descent](https://arxiv.org/abs/2212.07677).
  The linear attention construction worked in this page, and experiments
  showing trained models find it.
