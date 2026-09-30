---
tier: research
minutes: 32
sources:
  - title: "Le Cam (1964), Sufficiency and approximate sufficiency, Annals of Mathematical Statistics"
    url: "https://doi.org/10.1214/aoms/1177700372"
  - title: "Barndorff-Nielsen and Pedersen (1968), Sufficient data reduction and exponential families, Mathematica Scandinavica"
    url: "https://doi.org/10.7146/math.scand.a-10883"
  - title: "Hipp (1974), Sufficient statistics and exponential families, Annals of Statistics"
    url: "https://doi.org/10.1214/aos/1176342879"
  - title: "Efron (1975), Defining the curvature of a statistical problem (with applications to second order efficiency), Annals of Statistics"
    url: "https://doi.org/10.1214/aos/1176343282"
  - title: "Katharopoulos, Vyas, Pappas, and Fleuret (2020), Transformers are RNNs: fast autoregressive transformers with linear attention"
    url: "https://arxiv.org/abs/2006.16236"
  - title: "Haris and Onak (2025), Compression barriers for autoregressive transformers"
    url: "https://arxiv.org/abs/2502.15955"
  - title: "Heinsen (2024), Softmax attention with constant cost per token"
    url: "https://arxiv.org/abs/2404.05843"
  - title: "Devoto, Jeblick, and Jégou (2025), Expected attention: KV cache compression by estimating attention from future queries distribution"
    url: "https://arxiv.org/abs/2510.00636"
  - title: "Zhang et al. (2023), H2O: heavy-hitter oracle for efficient generative inference of large language models"
    url: "https://arxiv.org/abs/2306.14048"
  - title: "Barnes, Han, and Özgür (2019), Lower bounds for learning distributions under communication constraints via Fisher information"
    url: "https://arxiv.org/abs/1902.02890"
  - title: "Zaheer et al. (2017), Deep sets"
    url: "https://arxiv.org/abs/1703.06114"
  - title: "Wagstaff et al. (2019), On the limitations of representing functions on sets"
    url: "https://arxiv.org/abs/1901.09006"
  - title: "Amjad and Geiger (2018), Learning representations for neural network-based classification using the information bottleneck principle"
    url: "https://arxiv.org/abs/1802.09766"
  - title: "Kolchinsky, Tracey, and Van Kuyk (2018), Caveats for information bottleneck in deterministic scenarios"
    url: "https://arxiv.org/abs/1808.07593"
  - title: "Goldfeld et al. (2018), Estimating information flow in deep neural networks"
    url: "https://arxiv.org/abs/1810.05728"
  - title: "Xu, Zhao, Song, Stewart, and Ermon (2020), A theory of usable information under computational constraints"
    url: "https://arxiv.org/abs/2002.10689"
  - title: "Fearnhead and Prangle (2010), Constructing summary statistics for approximate Bayesian computation: semi-automatic ABC"
    url: "https://arxiv.org/abs/1004.1112"
  - title: "Chen, Zhang, Gutmann, Courville, and Zhu (2020), Neural approximate sufficient statistics for implicit models"
    url: "https://arxiv.org/abs/2010.10079"
---

The core research tier argued that sufficiency loses its certificate once
there is no declared likelihood. This page makes that argument sharper in
four places. It proves the classical reason fixed-size lossless summaries are
rare, proves by the same kind of argument that softmax attention has no
fixed-size exact summary while linear attention does, gives the quantitative
notions of approximate sufficiency that a certificate would have to use, and
states the open problems in a form precise enough to attack. Papers linked to
arXiv are dated by their arXiv year throughout.

## Why only exponential families compress: a proof in one dimension

**Theorem (Darmois, Koopman, Pitman).** Let $f(x;\theta)$, with $\theta$
real, be positive and continuously differentiable in $x$ on an interval $I$
that does not depend on $\theta$. Suppose that for some $n \ge 2$ a
real-valued, continuously differentiable statistic $T(x_1, \ldots, x_n)$,
with non-vanishing partial derivatives, is sufficient. Then $f$ is a
one-parameter exponential family.

The proof is short, and its method, differentiating the factorisation and
separating variables, is the technique behind every result of this type.
Fix $\theta_0$ and let $\ell(x;\theta) = \log f(x;\theta) - \log f(x;\theta_0)$.
The factorisation theorem gives $\sum_i \ell(x_i;\theta) = G(T(x), \theta)$,
with $G$ defined on the range of $T$. The factorisation holds only
$\mu$-almost everywhere, but both sides are continuous in $x$, so it extends
to every point of $I^n$. The left side is continuously differentiable in
$x$, and moving $x_1$ alone moves $T$ at non-zero speed, so $G$ is
continuously differentiable in $t$. Differentiate with respect to $x_1$ and
$x_2$:

$$\ell'(x_1;\theta) = \partial_t G(T,\theta)\,\partial_1 T(x), \qquad \ell'(x_2;\theta) = \partial_t G(T,\theta)\,\partial_2 T(x)$$

where $\ell'$ is the derivative in $x$. Dividing,

$$\frac{\ell'(x_1;\theta)}{\ell'(x_2;\theta)} = \frac{\partial_1 T(x)}{\partial_2 T(x)}$$

The right side does not involve $\theta$. Fix $x_2 = c$ and the remaining
coordinates. Then $\ell'(x;\theta) = \ell'(c;\theta)\,r(x)$ with $r$ free of
$\theta$, and this holds even when $\ell'(c;\theta) = 0$, because the
cross-multiplied identity then forces $\ell'(\cdot\,;\theta) \equiv 0$. So
$\ell'(x;\theta) = a(\theta)u(x)$, and integrating in $x$,

$$f(x;\theta) = f(x;\theta_0)\exp\big(a(\theta)\,t(x) + b(\theta)\big), \qquad t' = u$$

which is the exponential family form. $\square$

Three remarks fix the scope. First, smoothness of $T$ is essential, not
technical: a Borel isomorphism between $\mathbb{R}^n$ and $\mathbb{R}$ is a
one-dimensional, exactly sufficient statistic for every family, so without
regularity the theorem says nothing. Hipp (1974) weakens continuous
differentiability to a local Lipschitz condition, and Barndorff-Nielsen and
Pedersen (1968) treat $k$-dimensional statistics, where a smooth sufficient
statistic of dimension $k < n$ forces a $k$-parameter exponential family.
Second, the fixed support is essential too. The uniform family escapes
through its moving endpoint, which is why its sufficient statistic is a
maximum rather than a sum. Third, the conclusion is an additive statistic,
$T = \sum_i t(X_i)$: a running total updated one observation at a time in
constant memory. Within these hypotheses, a smooth constant-memory lossless
summary exists only for an exponential family.

## Softmax attention has no fixed-size exact summary

Treat a transformer's cache as data and a future query as the unknown
"question". For one attention head, with cache $C = \{(k_i, v_i)\}_{i=1}^n$,
keys $k_i \in \mathbb{R}^d$, and values $v_i \in \mathbb{R}^{d_v}$, the output
at query $q$ is

$$A(q; C) = \frac{N_C(q)}{D_C(q)}, \qquad N_C(q) = \sum_i e^{q^\top k_i}v_i, \quad D_C(q) = \sum_i e^{q^\top k_i}$$

Call a summary $S$ of caches **exact** if, for every continuation $C''$ (a
finite list of further pairs) and every query $q$, the output
$A(q; C \oplus C'')$ is a function of $(S(C), q, C'')$.

**Lemma.** Exponentials $e^{q^\top k}$ with distinct $k$ are linearly
independent functions of $q$.

*Proof.* Choose a direction $u$ with the numbers $a_i = u^\top k_i$ distinct,
which holds for all $u$ outside finitely many hyperplanes. If
$\sum_i c_i e^{q^\top k_i} = 0$ for all $q$, set $q = su$ to get
$\sum_i c_i e^{s a_i} = 0$ for all real $s$. Divide by $e^{s a_{\max}}$ and
let $s \to \infty$: the coefficient of the largest $a_i$ is zero. Repeat.
$\square$

**Proposition.** Take one head with the exponential kernel and exact real
arithmetic.

1. A summary is exact if and only if it determines the finite set of triples
   $\big(k,\ m_k,\ \sum_{i : k_i = k} v_i\big)$ over the distinct keys $k$,
   where $m_k$ is the number of pairs with key $k$.
2. A continuous exact summary, restricted to caches of $n$ pairs with
   distinct keys, has dimension at least $n(d + d_v)$.

*Proof.* Appending one pair $(k, v)$ gives
$A = (N_C + e^{q^\top k}v)/(D_C + e^{q^\top k})$. This is affine in $v$ with
slope $e^{q^\top k}/(D_C + e^{q^\top k})$, so the outputs over all
continuations determine $D_C(q)$ and then $N_C(q)$ for every $q$. By the
lemma, $D_C = \sum_k m_k e^{q^\top k}$ determines the distinct keys and their
multiplicities, and $N_C$ then determines the summed value at each key.
Conversely, those triples determine $N_C$ and $D_C$, hence every future
output. For part 2, near a cache with distinct keys the configuration space
is locally an open subset of $\mathbb{R}^{n(d+d_v)}$, on which an exact $S$ is
injective. Invariance of domain forbids a continuous injection into a space
of lower dimension. $\square$

Multiplicities must be kept, not merged away: two copies of a key carry
twice the weight in $D_C$. Linear attention changes exactly one thing. With a
feature map $\phi : \mathbb{R}^d \to \mathbb{R}^m$ replacing $e^{q^\top k}$ by
$\phi(q)^\top\phi(k)$,

$$N_C(q) = \phi(q)^\top \underbrace{\sum_i \phi(k_i)v_i^\top}_{S_n}, \qquad D_C(q) = \phi(q)^\top \underbrace{\sum_i \phi(k_i)}_{z_n}$$

The pair $(S_n, z_n)$ is exact, has fixed size, and updates additively,
which is the exponential family's $\sum_i t(X_i)$ with
$t(k, v) = (\phi(k)v^\top, \phi(k))$. The exponential kernel has an infinite
feature expansion, the analogue of an infinite-dimensional $t$, and that is
why a softmax cache grows. Heinsen's constant-cost variant escapes the
proposition only because it changes the similarity function, and so the
kernel.

The proposition is the exact, continuous special case of a stronger
theorem. Haris and Onak prove, by a reduction from communication complexity,
that any algorithm for attention-based generation needs $\Theta(nd)$ space
even to approximate the output, when $d = \Omega(\log n)$. For
$d = o(\log n)$ they prove a lower bound of $\Omega(d\,e^d)$ and show that
the SubGen algorithm matches it. Their result covers approximation and
finite precision. What the sufficiency argument adds is the identity of the
minimal exact object: the cache itself, with multiplicities.

KV-cache compression is therefore lossy by necessity, and what matters is
the error on the queries that actually arrive. H2O keeps a balance of recent
tokens and pairs with large accumulated attention. It proves a guarantee,
under assumptions, for a dynamic submodular surrogate of retained attention
mass, not for output error. Expected Attention models the query distribution
from activation statistics and scores pairs by predicted contribution. It
comes with no guarantee.

## Approximate sufficiency, made quantitative

A certificate for lossy compression needs a number that is zero exactly for
sufficiency. There are three candidates, and each has a known theory.

**Deficiency.** Le Cam compares experiments
$\mathcal E = (P_\theta)$ and $\mathcal F = (Q_\theta)$ through

$$\delta(\mathcal F, \mathcal E) = \inf_K \sup_\theta \lVert K Q_\theta - P_\theta \rVert_{\mathrm{TV}}$$

over Markov kernels $K$, with
$\lVert P - Q\rVert_{\mathrm{TV}} = \sup_A |P(A) - Q(A)|$. Le Cam's own
convention uses the $L^1$ norm, twice this. In a dominated family on a
Polish space, $T$ is sufficient exactly when the experiment of $T$ has
deficiency zero relative to the full data. That is the fake-sample argument
of the school tier: a kernel that regenerates $X$ from $T$ without knowing
$\theta$. A deficiency of $\varepsilon$ means every decision rule based on $X$
can be matched, for every bounded loss, by a rule based on $T$ whose risk is
worse by at most a constant times $\varepsilon$ times the range of the loss.
This is the right notion for a certificate, because it is uniform over
tasks.

**Fisher information.** For regular models,
$I_{T}(\theta) \le I_X(\theta)$, with equality for all $\theta$ exactly when
$T$ is sufficient. The gap is a local, task-specific price. A worked instance:
reduce each $X_i \sim N(\theta, 1)$ to one bit, $\mathbf 1\{X_i > 0\}$. The
information per observation is

$$I_{\text{bit}}(\theta) = \frac{\phi(\theta)^2}{\Phi(\theta)\big(1 - \Phi(\theta)\big)}$$

which equals $2/\pi \approx 0.637$ at $\theta = 0$, $0.439$ at $\theta = 1$, and
$0.131$ at $\theta = 2$, against $1$ for the raw data. A fixed quantiser
keeps most of the information near its threshold and almost none far from
it. Barnes, Han, and Özgür turn this into minimax lower bounds under a budget
of $k$ bits per sample, through a geometric characterisation of the Fisher
information that any quantised sample can carry. For one-dimensional
statistics in curved families, Efron's statistical curvature $\gamma_\theta$
gives the second-order price exactly: the information lost by the maximum
likelihood estimator satisfies
$n I(\theta) - I_{\hat\theta}(\theta) \to \gamma_\theta^2 I(\theta)$, and
$\gamma_\theta \equiv 0$ exactly for exponential families.

**Mutual information.** With a prior on $\theta$ and $I(\theta; X) < \infty$,
the data processing inequality gives $I(\theta; T(X)) \le I(\theta; X)$, with
equality exactly when $T$ is sufficient in the Bayesian sense. The
information bottleneck applies this to a target $Y$ in place of $\theta$,
minimising $I(X;Z) - \beta I(Z;Y)$ over representations $Z$. Two results limit
its use as a theory of deep networks. Amjad and Geiger show that for a
deterministic network the functional is infinite for almost all parameter
values when the input is continuous, and piecewise constant in the parameters
when the input is discrete, so the objective is either ill-posed or useless
for gradient descent. Kolchinsky, Tracey, and Van Kuyk show that when $Y$ is a
deterministic function of $X$, as in most classification data, the Lagrangian
cannot trace out the whole trade-off curve. Any information-theoretic
certificate for a deterministic network has to add noise or discretise
first, and the answer then depends on that choice.

## Sufficiency without a model: sets, sketches, and the empirical measure

Drop the parametric model and keep only i.i.d. sampling from an unknown
distribution on $\mathbb{R}$. The order statistics are then minimal
sufficient, and complete, so no reduction beyond sorting is lossless. The
same object has an additive form: the power sums
$p_j = \sum_i x_i^j$, $j = 1, \ldots, n$, determine the elementary symmetric
polynomials by Newton's identities, hence the polynomial
$\prod_i (z - x_i)$, hence the multiset of values. So the nonparametric
minimal sufficient statistic is an additive summary of dimension exactly
$n$.

This is the classical shadow of a machine learning result. Zaheer and
colleagues show that a permutation-invariant function of sets drawn from a
countable domain can be written $\rho\big(\sum_i \varphi(x_i)\big)$.
Wagstaff and colleagues show that with continuous $\varphi$ and $\rho$,
representing all such functions on sets of size $n$ needs a latent dimension
of at least $n$. The sufficiency view predicts this: a fixed-dimension
additive summary would be a fixed-dimension sufficient statistic for the
nonparametric family, and sorting cannot be compressed.

Streaming sketches live in the gap. The deterministic quantile summary of
Greenwald and Khanna (2001) keeps $O(\varepsilon^{-1}\log(\varepsilon n))$
values and answers every rank query within $\varepsilon n$. There is no
parametric experiment here, but by analogy with Le Cam's notion it behaves as
an approximately sufficient statistic for the class of quantile functionals,
with a guarantee uniform over that class. That uniformity over a named class
of questions is what learned summaries, such as the neural statistics of Chen
and colleagues or the regression summaries of Fearnhead and Prangle for
approximate Bayesian computation, do not come with.

## A map of the literature

The lines of work below each established one piece of the picture.

- **Fisher (1922) and Neyman (1935).** The definition and the factorisation
  criterion, for densities.
- **Halmos and Savage (1949), Bahadur (1954).** Sufficiency for dominated
  families in full generality, and the existence of minimal sufficient
  $\sigma$-fields there.
- **Rao (1945), Blackwell (1947), Lehmann and Scheffé (1950), Basu (1955).**
  The estimator-improvement results, completeness, and independence from
  ancillaries.
- **Darmois (1935), Koopman (1936), Pitman (1936), Barndorff-Nielsen and
  Pedersen (1968), Hipp (1974).** Smooth fixed-dimension sufficiency forces an
  exponential family under fixed support.
- **Blackwell (1951), Le Cam (1964), Efron (1975).** Comparison of
  experiments, deficiency as the quantitative form of sufficiency, and
  curvature as the local price of a one-dimensional reduction.
- **Tishby, Pereira, and Bialek (1999) onwards.** The information bottleneck,
  its application to deep networks, and the ill-posedness results of
  2018 that limit it.
- **Fearnhead and Prangle (2010), Chen and colleagues (2020).** Learned
  summary statistics for likelihood-free inference, judged by posterior
  quality rather than by a sufficiency theorem.
- **Zaheer and colleagues (2017), Wagstaff and colleagues (2019).** Sum
  decompositions for sets and their dimension lower bound.
- **Katharopoulos and colleagues (2020), Zhang and colleagues (2023),
  Haris and Onak (2025), Devoto, Jeblick, and Jégou (2025).** Fixed-size
  attention states, eviction rules for the softmax cache, and space lower
  bounds for any compressed cache.

## Open problems, stated precisely

These restate the core tier's questions in a form a paper could answer.

**Output risk of cache eviction.** Haris and Onak settle the worst case.
The deployment question is the average case: for keys, values, and queries
drawn from stated distributions, find the minimal achievable
$\mathbb{E}_{q \sim Q}\lVert A(q;C) - A(q;C')\rVert^2$ over subsets $C'$ of
$m$ retained pairs, as a function of $m$, $n$, and the distributions, and show
that a computable eviction rule attains it up to constants. The risk is
positive for any proper, non-empty subset when the sums $k_i + k_j$, $i < j$,
are distinct, the values are distinct, and the support of
$Q$ has non-empty interior. Expanding $N_C D_{C'} - N_{C'} D_C$ leaves a term
$e^{q^\top(k_i + k_j)}(v_i - v_j)$ for each evicted $i$ and retained $j$, which
the lemma forbids from vanishing, and analytic functions that differ do so on
a dense open set. The rate at which the risk can fall with $m$ is the open
part.

**Deficiency of a learned representation.** Fix a family
$\{P_\theta : \theta \in \Theta\}$ of data distributions whose parameter
indexes the downstream tasks of interest, such as the label function in a
class of classification problems. For a representation $Z = h(X)$ trained on
one task, bound the deficiency of the experiment $(P_\theta \circ h^{-1})$
relative to $(P_\theta)$ from quantities measurable on held-out data. The
activation-patching sensitivity the core tier cites is a symptom of small
deficiency for some $\theta$ and large for others.

**A compression measure with a sufficiency guarantee.** Find a functional of
a deterministic network's representation that is (i) finite, (ii) not
invariant under all bijections, (iii) estimable from samples, and (iv) on
data from a regular exponential family, zero exactly when the representation
is sufficient and bounded above and below by increasing functions of the
Fisher-information gap $I_X(\theta) - I_Z(\theta)$. Candidates meet part of
this. Predictive $\mathcal V$-information of Xu and colleagues satisfies (i)
to (iii), but it can be created by computation, so it cannot measure what
processing loses, and (iv) fails. Noise-regularised mutual information in
the style of Goldfeld and colleagues satisfies (i) and (iii) at each noise
level, but its value depends on the injected noise, and no link to (iv) has
been established in that work. Condition (iv) is the gap.

**Stability of the Darmois-Koopman-Pitman conclusion.** Fix $n$, a compact
set $K \subset \Theta$, and a $C^1$ statistic $T_n : I^n \to \mathbb{R}^k$
whose Jacobian has rank $k$. If the deficiency of $T_n$ relative to the full
sample is at most $\varepsilon$ uniformly over $\theta \in K$, how far, in
Hellinger distance over $K$, must the family be from the nearest $k$-parameter
exponential family, as a function of $(\varepsilon, n)$? The case
$\varepsilon = 0$ is the theorem above, and the local second-order case is
Efron's curvature. Fixing $n$ is necessary: in regular families a discretised
efficient estimator is asymptotically sufficient, so any smooth family admits
reductions whose deficiency tends to zero as $n$ grows. An answer would say
which data admit constant-memory approximate summaries at a given sample
size, the question behind every fixed-state sequence model.

## Further reading

- [Le Cam (1964), Sufficiency and approximate sufficiency](https://doi.org/10.1214/aoms/1177700372).
  The paper that defines deficiency and proves the basic comparison results.
  The starting point for any certificate of approximate sufficiency.
- [Haris and Onak (2025), Compression barriers for autoregressive transformers](https://arxiv.org/abs/2502.15955).
  Space lower bounds for any compressed attention cache, proved by
  communication complexity. The strong form of this page's proposition.
- [Katharopoulos and colleagues (2020), Transformers are RNNs](https://arxiv.org/abs/2006.16236).
  The fixed-size state of linear attention, which this page reads as an
  additive sufficient statistic.
- [Efron (1975), Defining the curvature of a statistical problem](https://doi.org/10.1214/aos/1176343282).
  Statistical curvature as the information a one-dimensional reduction
  loses, and why exponential families lose none.
- [Barnes, Han, and Özgür (2019)](https://arxiv.org/abs/1902.02890). Minimax
  lower bounds under a bit budget, proved through the Fisher information of
  quantised samples. A model for how to prove what compression must cost.
- [Amjad and Geiger (2018)](https://arxiv.org/abs/1802.09766). Why the
  information bottleneck functional is ill-posed for deterministic networks,
  and what stochastic or quantised variants recover.
