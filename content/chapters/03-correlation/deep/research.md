---
tier: research
minutes: 24
sources:
  - title: "Chatterjee (2021), A new coefficient of correlation"
    url: "https://arxiv.org/abs/1909.10140"
  - title: "Shi, Drton, and Han (2022), On the power of Chatterjee's rank correlation"
    url: "https://arxiv.org/abs/2008.11619"
  - title: "Berrett, Kontoyiannis, and Samworth (2021), Optimal rates for independence testing via U-statistic permutation tests"
    url: "https://arxiv.org/abs/2001.05513"
  - title: "Zhu, Yao, Zhang, and Shao (2020), Distance-based and RKHS-based dependence metrics in high dimension"
    url: "https://arxiv.org/abs/1902.03291"
  - title: "Sejdinovic, Sriperumbudur, Gretton, and Fukumizu (2013), Equivalence of distance-based and RKHS-based statistics in hypothesis testing"
    url: "https://arxiv.org/abs/1207.6076"
  - title: "McAllester and Stratos (2020), Formal limitations on the measurement of mutual information"
    url: "https://arxiv.org/abs/1811.04251"
  - title: "Kim, Balakrishnan, and Wasserman (2022), Minimax optimality of permutation tests"
    url: "https://arxiv.org/abs/2003.13208"
  - title: "Lin and Han (2023), On boosting the power of Chatterjee's rank correlation"
    url: "https://arxiv.org/abs/2108.06828"
  - title: "Auddy, Deb, and Nandy (2021), Exact detection thresholds and minimax optimality of Chatterjee's correlation coefficient"
    url: "https://arxiv.org/abs/2104.15140"
---

## Two proof techniques, worked on one statistic

Most results in modern independence testing combine two tools: a permutation
argument that makes the test exactly valid, and a U-statistic argument that
says how powerful it is. Both are clearest on the Hilbert-Schmidt independence
criterion (HSIC) of Gretton and colleagues, whose
[kernel test of independence](https://papers.nips.cc/paper/2007/hash/d5cfead94f5350c12c322b5b664544c1-Abstract.html)
is the standard reference.

**The statistic.** Fix kernels $k$ on the space of $X$ and $l$ on the space
of $Y$, bounded for simplicity. With $(X, Y)$, $(X', Y')$, and $(X'', Y'')$ independent copies,

$$\operatorname{HSIC}(X, Y) = \mathbb{E}[k(X, X')\,l(Y, Y')] + \mathbb{E}[k(X, X')]\,\mathbb{E}[l(Y, Y')] - 2\,\mathbb{E}[k(X, X')\,l(Y, Y'')].$$

It is the squared Hilbert-Schmidt norm of the cross-covariance operator
between the two feature spaces. For characteristic kernels, such as the
Gaussian kernel on $\mathbb{R}^d$, it is zero exactly under independence. With
Gram matrices $K$ and $L$ and centring matrix $H = I - \mathbf 1\mathbf 1^\top/n$,
the plug-in estimator is $\widehat{\operatorname{HSIC}}_n = n^{-2}\operatorname{tr}(KHLH)$.
Sejdinovic and colleagues (2013) show that the distance covariance of the core
tier is HSIC, up to a constant, with the kernel
$k(x, x') = \tfrac12\big(\lVert x\rVert + \lVert x'\rVert - \lVert x - x'\rVert\big)$,
so everything here applies to it too, given finite first moments, which that
unbounded kernel needs.

**Technique 1: exact validity by permutation.** Let $T$ be any statistic of the
paired sample $D = ((X_i, Y_i))_{i\le n}$, and write $D^\pi$ for the sample
with the $Y$'s rearranged by a permutation $\pi$. Draw $\pi_1, \dots, \pi_B$
uniformly and independently, and set

$$p = \frac{1 + \#\{b : T(D^{\pi_b}) \ge T(D)\}}{B + 1}.$$

*Claim.* Under $H_0: X \perp Y$, $P(p \le \alpha) \le \alpha$ for every
$\alpha$, every $n$, and every $T$.

*Proof.* Under $H_0$ with independent pairs, $D^\sigma$ has the same law as $D$
for every fixed $\sigma$. Let $\sigma$ be uniform and independent of
everything else. Replacing $D$ by $D^\sigma$ does not change the law of the
tuple $\big(T(D), T(D^{\pi_1}), \dots, T(D^{\pi_B})\big)$, which becomes
$\big(T(D^{\sigma}), T(D^{\sigma\pi_1}), \dots\big)$. The permutations
$\sigma, \sigma\pi_1, \dots, \sigma\pi_B$ are independent and uniform, so the
$B + 1$ values are exchangeable. The rank of the first among them is then
uniform, with ties only helping, and the claim follows. $\square$

The argument never mentions HSIC. Validity is free; everything interesting
about a permutation test is its power.

**Technique 2: degeneracy explains the scale.** Write the population HSIC as
$\mathbb{E}[h(Z, Z')]$ with $Z = (X, Y)$ and
$h(z, z') = \tilde k(x, x')\,\tilde l(y, y')$, where $\tilde k$ is $k$ doubly
centred under the true marginal of $X$, so $\mathbb{E}[\tilde k(x, X')] = 0$ for
every $x$, and $\tilde l$ likewise. The first Hoeffding projection is
$h_1(z) = \mathbb{E}[h(z, Z')] = \mathbb{E}[\tilde k(x, X')\,\tilde l(y, Y')]$.
Under independence, $X'$ and $Y'$ are independent, so
$h_1(z) = \mathbb{E}[\tilde k(x, X')]\,\mathbb{E}[\tilde l(y, Y')] = 0$. The
U-statistic is *degenerate*. Its fluctuations are of order $1/n$ rather than
$1/\sqrt n$, and $n\,\widehat{\operatorname{HSIC}}_n$ converges to
$\sum_{j,k}\lambda_j\mu_k Z_{jk}^2$, a weighted sum of independent $\chi^2_1$
variables whose weights are the eigenvalues of the centred kernel operators.
This $h$ is an oracle kernel, since the centring uses the unknown marginals. The
computable statistic is a U-statistic or V-statistic of order four with the
same projection behaviour, so the conclusions carry over. Under a fixed
alternative, $\operatorname{Var}(h_1(Z)) > 0$, the U-statistic is
non-degenerate, and it is asymptotically normal at scale $1/\sqrt n$. That dichotomy, $1/n$ under the null and
$1/\sqrt n$ away from it, is why a fixed alternative is detected with power
tending to one. It also makes alternatives whose HSIC is of order $1/n$, so
whose HSIC norm is of order $n^{-1/2}$, the natural detection boundary.

**A worked instance.** The following code runs the permutation HSIC test on
$Y = X^2 + \text{noise}$, the example that defeats Pearson's $r$.

```python
import numpy as np

def hsic(x, y, bw=1.0):
    n = len(x)
    K = np.exp(-(x[:, None] - x[None, :])**2 / (2 * bw**2))
    L = np.exp(-(y[:, None] - y[None, :])**2 / (2 * bw**2))
    H = np.eye(n) - 1 / n
    return np.trace(K @ H @ L @ H) / n**2

rng = np.random.default_rng(0)
x = rng.uniform(-1, 1, 50)
y = x**2 + 0.1 * rng.standard_normal(50)
t0 = hsic(x, y)
perm = [hsic(x, rng.permutation(y)) for _ in range(999)]
p = (1 + sum(t >= t0 for t in perm)) / 1000
print(np.corrcoef(x, y)[0, 1], t0, p)
```

With 50 points, $r$ is about $-0.02$ and the permutation $p$-value is about
0.004. Seeds 1 to 9 give $p$-values between 0.001, the smallest a
999-permutation test can return, and 0.013.

## Chatterjee's coefficient, worked and priced

Chatterjee (2021) proposed a coefficient that is as cheap as a rank
correlation and detects any dependence. Sort the pairs so that
$x_{(1)} < \dots < x_{(n)}$, and let $r_i$ be the number of $j$ with
$y_j \le y_{(i)}$, where $y_{(i)}$ is the $y$ paired with $x_{(i)}$. With no
ties,

$$\xi_n = 1 - \frac{3\sum_{i=1}^{n-1}|r_{i+1} - r_i|}{n^2 - 1}.$$

Its limit, a measure first proposed by Dette, Siburg, and Stoimenov in 2013, is

$$\xi(X, Y) = \frac{\int\operatorname{Var}\big(\mathbb{E}[\mathbf 1\{Y \ge t\} \mid X]\big)\,d\mu(t)}{\int\operatorname{Var}\big(\mathbf 1\{Y \ge t\}\big)\,d\mu(t)},$$

with $\mu$ the law of $Y$. It is 0 exactly when $X \perp Y$ and 1 exactly when
$Y$ is a measurable function of $X$. Under independence and continuous $Y$,
$\sqrt n\,\xi_n \xrightarrow{d} N(0, 2/5)$. In a simulation with $n = 500$,
$n\operatorname{Var}(\xi_n)$ comes out at 0.39.

**By hand.** Take $x = 1, \dots, 8$ and
$y = 12.1, 6.2, 2.3, 0.4, 0.3, 2.2, 6.1, 12.0$, a noisy parabola. The ranks
in $x$ order are $8, 6, 4, 2, 1, 3, 5, 7$. The successive gaps sum to 13, so
$\xi_8 = 1 - 39/63 \approx 0.38$, while Pearson's $r \approx -0.01$ and
Spearman's $r_s \approx -0.19$. Two features of this instance matter.

- *Finite-sample ceiling.* The gap sum is at least $n - 1$, so
  $\xi_n \le 1 - 3/(n+1) = (n-2)/(n+1)$, which is $2/3$ at $n = 8$. Small-sample
  values must be read against that ceiling, not against 1.
- *Asymmetry.* $\xi(X, Y)$ measures how well $X$ determines $Y$. For
  $X \sim \mathrm{U}(-1, 1)$ and $Y = X^2$, $\xi(X, Y) = 1$, but $\xi(Y, X) = 1/4$.
  For $t \in (0, 1)$, $\mathbb{E}[\mathbf 1\{X \ge t\} \mid Y] = \tfrac12\mathbf 1\{|X| \ge t\}$
  has variance $t(1-t)/4$. The negative $t$ contribute the same by symmetry,
  and $\mu$ has density $1/2$ on $[-1, 1]$, so the numerator is $\int_0^1 t(1-t)/4\,dt = 1/24$. The denominator is
  $\int_0^1 u(1-u)\,du = 1/6$. A simulation at $n = 5000$ gives 0.247.

**The price.** Shi, Drton, and Han (2022) study local rotation and mixture
alternatives at distance of order $n^{-1/2}$ from independence. Against them,
Hoeffding's $D$, the Blum-Kiefer-Rosenblatt statistic, and the Bergsma-Dassios
$\tau^*$ have non-trivial power, while the test based on $\xi_n$ has power
tending to its size. Auddy, Deb, and Nandy
([2021](https://arxiv.org/abs/2104.15140)) locate the detection boundary of the
$\xi_n$ test exactly, at $n^{-1/4}$. They also show that $\xi_n$ is minimax
optimal, at the $n^{-1/2}$ rate, for testing a non-trivial level of dependence
rather than independence. The loss of power near independence comes from the
one-nearest-neighbour structure: each $r_{i+1} - r_i$ compares a point with a
single neighbour, which is too noisy to estimate a smooth conditional law
efficiently. Lin and Han (2023) replace the single neighbour with $M$ right
neighbours and recover near-parametric power against Gaussian rotation
alternatives, keeping the same limit $\xi$. [Azadkia and Chatterjee](https://arxiv.org/abs/1910.12327) extend the
construction to a conditional coefficient and a variable-selection procedure
built on it.

## A map of the independence-testing literature

Five lines of work shape the field, and each settled a different question.

- **Omnibus rank tests.** Hoeffding's $D$ (1948), the Blum-Kiefer-Rosenblatt
  test (1961), and Bergsma and Dassios's $\tau^*$ are distribution-free under
  the null. The last two are consistent against every dependent alternative
  with continuous marginals. Hoeffding's $D$ needs more: its population value
  characterises independence when the joint law has a continuous density, and
  some singular continuous dependent laws have $D = 0$. Together they settled
  consistency in the univariate case.
- **Kernel and distance statistics.** HSIC and distance covariance extend
  consistency to general spaces, and Sejdinovic and colleagues (2013) show
  the two are one family. They settled how to test in any dimension with a
  single computable statistic.
- **High-dimensional behaviour.** Zhu, Yao, Zhang, and Shao (2020) prove that
  when the dimensions grow, sample distance covariance and HSIC with the usual
  bandwidths are approximated, up to an asymptotically constant factor, by the
  sum of squared componentwise cross-covariances. The joint statistic then
  sees only second-order, componentwise dependence. They propose aggregating
  marginal statistics instead.
- **Minimax rates.** Berrett, Kontoyiannis, and Samworth (2021) define
  $D(f) = \lVert f - f_Xf_Y\rVert_{L^2}^2$ and prove that no valid test is
  uniformly consistent over $\{D(f) \ge \rho^2\}$. Under Sobolev-type
  smoothness, their U-statistic permutation test achieves separation of order
  $n^{-2s/(4s+d)}$, where $d = d_X + d_Y$ and $s$ combines the two smoothness
  indices, and it is minimax optimal in many settings. Kim, Balakrishnan, and
  Wasserman (2022) give a general non-asymptotic framework for the power of
  permutation tests and build versions that adapt to unknown smoothness
  without losing much power.
- **Conditional independence.** The core tier covered Shah and Peters's
  hardness theorem. [Neykov, Balakrishnan, and Wasserman](https://arxiv.org/abs/2001.03039) then derive matching
  upper and lower bounds on the separation radius in total variation under
  smoothness of the conditional laws, which turns the impossibility result
  into a rate.

## Open problems, stated precisely

**Power in the proportional regime.** Let $d_X, d_Y \to \infty$ with $n$. Zhu
and colleagues show that standard HSIC and distance covariance reduce to
statistics of the cross-covariance matrix. The open question is to
characterise, for a class of alternatives whose componentwise
cross-covariances vanish, the minimax separation rate as a function of
$(n, d_X, d_Y)$, and to decide whether it is achievable in polynomial time.
It is hard because the relevant dependence lives in higher-order moments,
whose estimation error grows combinatorially with dimension, and because
computational lower bounds for such problems usually need planted-structure
reductions that do not yet exist here.

**An efficient, rate-optimal, functional-dependence coefficient.** Chatterjee's
$\xi$ has the population property $\xi = 1 \iff Y = g(X)$, while the classical
rank statistics have $n^{-1/2}$ power. Lin and Han move $\xi_n$ towards
parametric efficiency with growing numbers of neighbours. What remains open is
a lower bound: is there a statistic that consistently estimates a measure with
Chatterjee's two extreme properties, runs in $O(n\log n)$, and has
$n^{-1/2}$ power against every smooth local alternative, or do these
requirements trade off against each other?

**Large mutual information cannot be certified from samples.** McAllester and
Stratos prove that any distribution-free high-confidence lower bound on
$I(X; Y)$ computed from $N$ samples is at most of order $\log N$. The open
direction is structural: which assumptions on the joint law, such as
smoothness of the density ratio or a known parametric family for one
conditional, restore non-trivial certified lower bounds for large $I$, and at
what sample cost.

**Weak regression rates in conditional testing.** The generalised covariance
measure of Shah and Peters is valid when the product of the two regression
errors is $o_p(n^{-1/2})$. Between that condition and the hardness theorem
lies a gap: what can a test guarantee when both regressions converge more
slowly than $n^{-1/4}$ but faster than not at all? A precise answer needs a
lower bound indexed by the regression rates themselves.

## The machine learning bridge, worked through

**Centred kernel alignment is squared correlation, grown up.** For
activations $X \in \mathbb{R}^{n\times p}$ and $Y \in \mathbb{R}^{n\times q}$
on the same $n$ inputs, column-centred, linear CKA is

$$\operatorname{CKA}(X, Y) = \frac{\lVert Y^\top X\rVert_F^2}{\lVert X^\top X\rVert_F\,\lVert Y^\top Y\rVert_F},$$

which is HSIC with linear kernels, normalised. Take $p = q = 1$, so $X$ and $Y$
are centred vectors $\mathbf u$ and $\mathbf v$. Then
$\lVert Y^\top X\rVert_F^2 = (\mathbf u^\top\mathbf v)^2$ and
$\lVert X^\top X\rVert_F = \lVert\mathbf u\rVert^2$, so
$\operatorname{CKA} = (\mathbf u^\top\mathbf v)^2/(\lVert\mathbf u\rVert^2\lVert\mathbf v\rVert^2) = r^2$.
Linear CKA is the squared Pearson correlation, extended to sets of features.
It is also the RV coefficient that multivariate statisticians have used since
the 1970s. Its invariances follow from the formula: replacing $X$ by $XQ$ with
$Q$ orthogonal, or by $cX$, leaves it unchanged, while a general invertible
linear map does not. Zhu and colleagues' result has a direct reading here.
The numerator of linear CKA, $\lVert Y^\top X\rVert_F^2$, is exactly the sum of
squared componentwise cross-covariances, up to the factor $(n-1)^2$. Their
theorem says Gaussian-kernel HSIC approaches a constant multiple of that sum as
the dimensions grow, under a weak-dependence condition across coordinates. That
suggests kernel CKA between two wide layers mostly measures the same
second-order structure as linear CKA. The suggestion is not a theorem for
networks, because trained activations have low effective rank and strongly
dependent coordinates, which the condition need not cover.

**Contrastive learning optimises a correlation-like bound that saturates.** The
InfoNCE objective of van den Oord and colleagues scores a positive pair against
$N - 1$ negatives,

$$\mathcal L_{\text{NCE}} = -\mathbb{E}\Big[\log\frac{e^{f(x_1, y_1)}}{\sum_{j=1}^N e^{f(x_1, y_j)}}\Big],$$

and satisfies $I(X; Y) \ge \log N - \mathcal L_{\text{NCE}}$. The loss is
non-negative, so the bound can never exceed $\log N$. Make that concrete with
Gaussians. For a bivariate normal pair,
$I(X; Y) = -\tfrac12\log(1 - \rho^2)$, which is 0.144 nats at $\rho = 0.5$
and 0.830 nats at $\rho = 0.9$. Take 64 independent coordinates, each with
correlation 0.9 between the two views. The mutual information is about 53.1
nats. A batch of $N = 4096$ caps the bound at $\log 4096 \approx 8.3$ nats, and
certifying the true value would need $N \approx e^{53} \approx 1.2\times10^{23}$.
McAllester and Stratos show that the $\log N$ ceiling is not a flaw of this
estimator; it binds every distribution-free lower bound. The practical
reading is that contrastive losses train useful representations without
measuring mutual information, and any reported MI above $\log N$ from such a
bound is an artefact.

## Further reading

- [Chatterjee, "A new coefficient of correlation" (2021)](https://arxiv.org/abs/1909.10140).
  The definition of $\xi_n$, its limit, and its null distribution, with a
  readable account of why it detects functional dependence.
- [Shi, Drton, and Han, "On the power of Chatterjee's rank correlation" (2022)](https://arxiv.org/abs/2008.11619).
  The local-power analysis showing that $\xi_n$ misses $n^{-1/2}$ alternatives
  that classical rank tests detect, and a model for evaluating any proposed
  dependence coefficient.
- [Berrett, Kontoyiannis, and Samworth, "Optimal rates for independence testing via U-statistic permutation tests" (2021)](https://arxiv.org/abs/2001.05513).
  The impossibility theorem, the smoothness classes, and matching rates, all in
  one place.
- [Zhu, Yao, Zhang, and Shao, "Distance-based and RKHS-based dependence metrics in high dimension" (2020)](https://arxiv.org/abs/1902.03291).
  Why the standard omnibus statistics lose their omnibus character as the
  dimension grows.
- [Sejdinovic, Sriperumbudur, Gretton, and Fukumizu, "Equivalence of distance-based and RKHS-based statistics in hypothesis testing" (2013)](https://arxiv.org/abs/1207.6076).
  The bridge that lets results about HSIC transfer to distance covariance and
  back.
- [McAllester and Stratos, "Formal limitations on the measurement of mutual information" (2020)](https://arxiv.org/abs/1811.04251).
  The $\log N$ barrier for certified lower bounds on mutual information.
