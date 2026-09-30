---
tier: postgrad
minutes: 28
sources:
  - title: "Bickel and Freedman (1981), Some asymptotic theory for the bootstrap, Annals of Statistics 9(6)"
    url: "https://doi.org/10.1214/aos/1176345637"
  - title: "Athreya (1987), Bootstrap of the mean in the infinite variance case, Annals of Statistics 15(2)"
    url: "https://doi.org/10.1214/aos/1176350371"
  - title: "Hodges and Lehmann (1956), The efficiency of some nonparametric competitors of the t-test, Annals of Mathematical Statistics 27(2)"
    url: "https://doi.org/10.1214/aoms/1177728261"
  - title: "Chung and Romano (2013), Exact and asymptotically robust permutation tests, Annals of Statistics 41(2)"
    url: "https://doi.org/10.1214/13-AOS1090"
  - title: "Politis and Romano (1994), Large sample confidence regions based on subsamples under minimal assumptions, Annals of Statistics 22(4)"
    url: "https://doi.org/10.1214/aos/1176325770"
  - title: "Künsch (1989), The jackknife and the bootstrap for general stationary observations, Annals of Statistics 17(3)"
    url: "https://doi.org/10.1214/aos/1176347265"
---

The core tier stated bootstrap consistency through the functional delta method,
the second-order accuracy of the studentised bootstrap through an Edgeworth
expansion, and the Hodges-Lehmann bound. This page proves the cases that carry
the ideas. It gives a complete consistency proof for the bootstrap of the mean
in Mallows distance and shows exactly where it breaks for infinite variance.
It computes the wrong limit the bootstrap converges to at the uniform maximum,
derives the Edgeworth terms that separate the percentile and studentised
intervals and checks their rates by simulation, derives the limiting size of
the unstudentised permutation test under unequal variances, and proves the
0.864 bound by Cauchy-Schwarz.

## Bootstrap consistency for the mean: a complete proof in Mallows distance

The functional delta method covers smooth functionals in general. For the mean,
Bickel and Freedman (1981) gave a proof that needs nothing beyond a coupling,
and it shows precisely which moment the bootstrap needs.

**Definition.** For distributions $F, G$ on $\mathbb{R}$ with finite second
moments, the Mallows distance is
$d_2(F, G) = \inf\{(\mathbb{E}|U - V|^2)^{1/2}\}$, the infimum over all pairs
$(U, V)$ with $U \sim F$ and $V \sim G$ defined on a common probability space.

Three properties do the work:

1. $d_2(G_k, G) \to 0$ if and only if $G_k \to G$ weakly and
   $\int x^2\,dG_k \to \int x^2\,dG$. This is the standard characterisation of
   convergence in the Wasserstein-2 metric.
2. If $U_1, \dots, U_n$ are independent, $V_1, \dots, V_n$ are independent, and
   $\mathbb{E}U_i = \mathbb{E}V_i$ for each $i$, then
   $d_2^2\bigl(\sum U_i, \sum V_i\bigr) \le \sum d_2^2(U_i, V_i)$. To see it,
   couple each pair $(U_i, V_i)$ within $\varepsilon$ of optimally,
   independently across $i$. Then
   $\mathbb{E}\bigl(\sum(U_i - V_i)\bigr)^2 = \sum\mathbb{E}(U_i-V_i)^2$,
   because the cross terms factor into products of zero means. Let
   $\varepsilon \to 0$.
3. $d_2(aU, aV) = |a|\,d_2(U, V)$, and
   $d_2^2(U - \mathbb{E}U, V - \mathbb{E}V) = d_2^2(U, V) - (\mathbb{E}U - \mathbb{E}V)^2$
   for any coupling, so centering never increases the distance.

**Theorem 1.** If $\mathbb{E}X^2 < \infty$, then for almost every sequence of
observations, the conditional law of $\sqrt n(\bar X^* - \bar X)$ converges to
$N(0, \sigma^2)$, and
$d_2\bigl(\mathcal{L}^*(\sqrt n(\bar X^* - \bar X)),\,\mathcal{L}(\sqrt n(\bar X - \mu))\bigr) \to 0$.

*Proof.* Write $U_i = X_i^* - \bar X$, independent draws from the centred
$\hat F_n$, and $V_i = X_i - \mu$, independent draws from the centred $F$. Both
have mean zero. By properties 3 and 2,

$$d_2^2\bigl(\sqrt n\,\bar U, \sqrt n\,\bar V\bigr) = \frac1n\,d_2^2\left(\sum_{i=1}^n U_i, \sum_{i=1}^n V_i\right) \le d_2^2(U_1, V_1) \le d_2^2(\hat F_n, F)$$

By Glivenko-Cantelli, $\hat F_n \to F$ weakly almost surely. By the strong law,
$\frac1n\sum X_i^2 \to \mathbb{E}X^2$ almost surely. Property 1 then gives
$d_2(\hat F_n, F) \to 0$ almost surely. Convergence in $d_2$ implies weak
convergence, and $\sqrt n\,\bar V \xrightarrow{d} N(0, \sigma^2)$ by the central
limit theorem, so the bootstrap law has the same limit. $\square$

The bound is striking: the distance between the bootstrap and true laws of
the normalised mean never exceeds the distance between $\hat F_n$ and $F$ at a
single observation. Averaging only contracts it.

**Where the proof breaks.** Every step uses $\mathbb{E}X^2 < \infty$, through
property 1. Without it, $\frac1n\sum X_i^2$ diverges, and $\hat F_n$ does not
approach $F$ in $d_2$. Athreya (1987) shows the failure is real, not an
artefact of the proof. In the case he treats, $F$ in the domain of attraction
of a stable law with index $\alpha \in (1, 2)$, the bootstrap distribution of the suitably
normalised mean converges in distribution to a *random* probability measure,
not to the stable limit. Resamples of size $m$ with $m/n \to 0$ restore
consistency, which is the resample-size repair of the next section at work.

## The uniform maximum: the bootstrap's limit, computed

For $X_1, \dots, X_n$ independent $\text{Uniform}(0, \theta)$ with order statistics
$X_{(1)} < \dots < X_{(n)}$, the true limit is
$n(\theta - X_{(n)})/\theta \xrightarrow{d} \text{Exponential}(1)$. The
bootstrap limit can be computed exactly.

A resample's maximum is at most $X_{(n-j)}$ exactly when every draw avoids the
top $j$ values, which has probability $((n-j)/n)^n$. So

$$P^*\bigl(X^*_{(n)} = X_{(n-j)}\bigr) = \left(1 - \frac jn\right)^n - \left(1 - \frac{j+1}{n}\right)^n \to e^{-j}(1 - e^{-1}), \qquad j = 0, 1, 2, \dots$$

The top spacings satisfy
$\frac n\theta\bigl(X_{(n)} - X_{(n-j)}\bigr)_{j \ge 1} \xrightarrow{d} (\Gamma_j)_{j\ge1}$,
where $\Gamma_j = E_1 + \dots + E_j$ are partial sums of independent standard
exponentials. Combining the two, the conditional law of
$n(X_{(n)} - X^*_{(n)})/\theta$ converges in distribution, as a random measure,
to

$$\mathbb{Q} = \sum_{j=0}^\infty e^{-j}(1 - e^{-1})\,\delta_{\Gamma_j}, \qquad \Gamma_0 = 0$$

This limit is random, because it depends on the data through the spacings
$\Gamma_j$. It has an atom of mass $1 - e^{-1} \approx 0.632$ at zero. Its mean
is $\sum_j e^{-j}(1-e^{-1})\Gamma_j$, whose expectation is
$\sum_j j\,e^{-j}(1-e^{-1}) = 1/(e - 1) \approx 0.582$, against a true mean of 1.
The bootstrap is not merely noisy here. It converges to the wrong object.

In the language of the core tier, the functional $F \mapsto \sup\{x : F(x) < 1\}$
is not even continuous in the supremum norm: an arbitrarily small mass placed
far to the right moves it by any amount. There is no Hadamard derivative to
propagate. Two repairs need far less than differentiability. The
$m$-out-of-$n$ bootstrap with $m \to \infty$ and $m/n \to 0$ is consistent
here, because the probability that a resample of size $m$ contains
$X_{(n)}$ is $1 - (1-1/n)^m \to 0$. **Subsampling**, which draws subsets of size
$b$ without replacement with $b \to \infty$ and $b/n \to 0$, is consistent
whenever the statistic, normalised at a known rate, has any nondegenerate limit
law at all. That is Politis and Romano's (1994)
theorem, and it is the reason subsampling is the fallback when the bootstrap's
conditions are in doubt.

**Dependent data.** Resampling single points from a stationary series
reproduces the marginal distribution and destroys the autocovariance. The
moving-block bootstrap of Künsch (1989) resamples overlapping blocks of length
$\ell$. It is consistent for the variance of the mean under mixing conditions
when $\ell \to \infty$ and $\ell/n \to 0$, and the mean squared error of its
variance estimate is minimised with $\ell$ of order $n^{1/3}$.

## Edgeworth terms for the mean, and what the bootstrap-t buys

Let $X$ have mean $\mu$, variance $\sigma^2$, skewness
$\gamma = \mathbb{E}(X-\mu)^3/\sigma^3$, enough moments, and a non-lattice
distribution satisfying Cramér's condition. The standardised mean
$S_n = \sqrt n(\bar X - \mu)/\sigma$ has cumulants $0$, $1$, and
$\gamma/\sqrt n$ to third order, so its characteristic function is
$e^{-t^2/2}\bigl(1 + \frac{\gamma}{6\sqrt n}(it)^3\bigr) + O(n^{-1})$. The
function $(it)^3e^{-t^2/2}$ is the Fourier transform of $-\phi'''$, so the
density of $S_n$ carries the correction $-\frac{\gamma}{6\sqrt n}\phi'''(z)$.
Integrating once, and using $\phi''(z) = (z^2-1)\phi(z)$,

$$P(S_n \le z) = \Phi(z) - \frac{\gamma}{6\sqrt n}(z^2 - 1)\phi(z) + O(n^{-1})$$

The studentised mean $T_n = \sqrt n(\bar X - \mu)/S$ has a different first
correction, because $S$ is correlated with $\bar X$ when $\gamma \ne 0$:

$$P(T_n \le z) = \Phi(z) + \frac{\gamma}{6\sqrt n}(2z^2 + 1)\phi(z) + O(n^{-1})$$

**What the bootstrap estimates.** Conditionally on the data, the resampled
$T_n^*$ has the same expansion with $\gamma$ replaced by the sample skewness
$\hat\gamma$, plus $O_p(n^{-1})$. Since $\hat\gamma - \gamma = O_p(n^{-1/2})$,

$$P^*(T_n^* \le z) - P(T_n \le z) = \frac{(\hat\gamma - \gamma)}{6\sqrt n}(2z^2+1)\phi(z) + O_p(n^{-1}) = O_p(n^{-1})$$

The bootstrap-$t$ quantiles are therefore right to $O_p(n^{-1})$: the
bootstrap estimates the $n^{-1/2}$ skewness term instead of ignoring it, which
a normal or Student quantile does not. A one-sided bootstrap-$t$ bound has
coverage error $O(n^{-1})$. The percentile method takes quantiles of
$\bar X^* - \bar X$ and uses them as if the law of $\bar X - \mu$ were their
mirror image. That reverses the sign of the skewness term, so a one-sided
percentile bound has coverage error of exact order $n^{-1/2}$ when
$\gamma \ne 0$. BCa reaches $O(n^{-1})$ by a different route. It corrects the
percentile endpoints through a bias constant and an acceleration constant
chosen to cancel the same $n^{-1/2}$ term.

**A refinement for two-sided intervals.** The correction polynomials
$(z^2 - 1)$ and $(2z^2 + 1)$ are even in $z$. For an equal-tailed two-sided
interval, the $n^{-1/2}$ errors at the two endpoints enter the coverage with
opposite signs and cancel. So *all* the standard equal-tailed intervals have
two-sided coverage error $O(n^{-1})$, including the percentile interval. The
first-order errors survive in each tail separately, and they matter whenever
the interval is used to reject in one direction. Hall (1988) shows that the
symmetric bootstrap-$t$ interval, which uses the quantiles of $|T_n^*|$, has
coverage error $O(n^{-2})$.

**A check by simulation.** For exponential data ($\gamma = 2$), the following
table shows the coverage of a one-sided 95% upper confidence bound for the mean,
from 20,000 samples at each $n$ with 999 resamples each:

| $n$ | Percentile | Bootstrap-$t$ | Student $t$ |
|---|---|---|---|
| 10 | 0.844 | 0.919 | 0.865 |
| 20 | 0.881 | 0.934 | 0.889 |
| 40 | 0.911 | 0.944 | 0.911 |
| 80 | 0.926 | 0.947 | 0.924 |

The Monte Carlo standard error is about 0.0025 for entries near 0.88 and 0.0017
for entries near 0.94. The percentile shortfall from 0.95 is 0.106, 0.069,
0.039, and 0.025. It falls by a factor of about 0.6 per doubling of $n$,
between the $1/\sqrt2 \approx 0.71$ of the leading $n^{-1/2}$ term and the 0.5 of
an $n^{-1}$ term, because at these sample sizes the $O(n^{-1})$ part is still
large. The bootstrap-$t$ shortfall is 0.031, 0.016, 0.006, and 0.003: three to
ten times smaller throughout, and falling at least as fast as $n^{-1}$. At
$n = 40$ and $n = 80$ it is within a few Monte Carlo standard errors of zero,
so a simulation of this size cannot pin its rate down more precisely. Student's
$t$ tracks the percentile method, because its quantiles carry no skewness
information either.

## The Behrens-Fisher failure, computed, and the studentised repair

Take $X_1, \dots, X_{n_1}$ from $F_1$ with mean $\mu$ and variance $\sigma_1^2$,
and $Y_1, \dots, Y_{n_2}$ from $F_2$ with the same mean and variance
$\sigma_2^2$. Let $n = n_1 + n_2$ with $n_1/n \to \rho \in (0, 1)$, and consider
$T = \sqrt n(\bar X - \bar Y)$ with its permutation distribution.

**The true law.** $T \xrightarrow{d} N(0, v_{\text{true}})$ with
$v_{\text{true}} = \sigma_1^2/\rho + \sigma_2^2/(1-\rho)$.

**The permutation law.** Conditionally on the pooled sample, a random
relabelling draws $n_1$ of the pooled values without replacement. The pooled
sample's variance converges to $\bar\sigma^2 = \rho\sigma_1^2 + (1-\rho)\sigma_2^2$,
since the means agree. The difference of means in a random partition has
variance $\bar\sigma^2(1/n_1 + 1/n_2)$ up to a finite-population factor, and
Hoeffding's combinatorial central limit theorem gives, in probability,

$$T^\pi \xrightarrow{d} N(0, v_{\text{perm}}), \qquad v_{\text{perm}} = \bar\sigma^2\left(\frac1\rho + \frac1{1-\rho}\right) = \frac{\rho\sigma_1^2 + (1-\rho)\sigma_2^2}{\rho(1-\rho)}$$

**The limiting size.** The two-sided permutation test at level $\alpha$ rejects
when $|T| > z_{\alpha/2}\sqrt{v_{\text{perm}}}$ asymptotically, so its size
tends to $2\bigl[1 - \Phi\bigl(z_{\alpha/2}\sqrt r\,\bigr)\bigr]$, where

$$r = \frac{v_{\text{perm}}}{v_{\text{true}}} = \frac{\rho\sigma_1^2 + (1-\rho)\sigma_2^2}{(1-\rho)\sigma_1^2 + \rho\sigma_2^2}$$

The ratio equals 1 exactly when $\rho = \frac12$ or $\sigma_1 = \sigma_2$. With
balanced groups the unstudentised permutation test is asymptotically valid
whatever the variances. Otherwise it is not. For the undergraduate tier's
example, $\rho = 0.2$, $\sigma_1^2 = 16$, and $\sigma_2^2 = 1$, so
$r = 4/13 \approx 0.308$ and the limiting size is
$2[1 - \Phi(1.96 \times 0.555)] \approx 0.277$ at a nominal 0.05. A simulation
of 4,000 datasets at $n_1 = 10$, $n_2 = 40$ gave 0.305, the finite-sample
excess coming from the small group. Put the large variance in the large group
instead, $\rho = 0.8$, and $r = 13/4$: the size collapses to about 0.0004 and
the test throws away power.

**The repair.** Chung and Romano (2013) permute the Welch statistic
$\sqrt n(\bar X - \bar Y)/\bigl(S_1^2 n/n_1 + S_2^2 n/n_2\bigr)^{1/2}$ instead.
Its permutation distribution converges to $N(0, 1)$ whatever the variances, so
the test is asymptotically valid under the weak null of equal means, and it
stays exact under the sharp null, where every permuted statistic is equally
likely. In the same 4,000 datasets the studentised permutation test rejected
5.5% of the time. The general lesson is to permute an asymptotically pivotal
statistic: exactness comes from the permutation, and robustness comes from the
studentisation.

## Efficacy, the normal-theory constant, and the 0.864 bound proved

**Pitman efficacy.** For a test statistic whose mean under a parameter $\Delta$
is $\mu_n(\Delta)$ and whose null standard deviation is $\sigma_n(0)$, with
$\mu_n'(0)/\sigma_n(0) \approx c\sqrt n$, the constant $c^2$ is the test's
**efficacy**. Two tests facing the same local alternatives
$\Delta_n = h/\sqrt n$ reach the same power when their sample sizes are in the
inverse ratio of their efficacies. So the asymptotic relative efficiency of the
rank-sum test relative to the $t$ test is $n_t/n_W$, the ratio of the sample
sizes the $t$ test and the rank-sum test need for equal power. A value below 1
means the rank test needs more observations.

**The efficacies in the shift model.** Let $Y$ have distribution
$F(\cdot - \Delta)$ where $X$ has $F$, with density $f$ and variance $\sigma^2$.
The difference in means has derivative 1 in $\Delta$ and null variance
$\sigma^2(1/n_1 + 1/n_2)$. The Mann-Whitney count of pairs in which
the $Y$ value is larger, scaled by $1/(n_1n_2)$, estimates
$P(X < Y) = \int F(x + \Delta)f(x)\,dx$, whose derivative
at $\Delta = 0$ is $\int f^2$. Its null variance is
$(n+1)/(12n_1n_2) \approx (1/n_1 + 1/n_2)/12$. The common factor
$1/n_1 + 1/n_2$ cancels in the ratio, leaving

$$\operatorname{ARE}(W, t) = \frac{\left(\int f^2\right)^2 \big/ \tfrac1{12}}{1/\sigma^2} = 12\sigma^2\left(\int f^2\right)^2$$

This expression is invariant to location and scale: replacing $f$ by
$f(x/s)/s$ multiplies $\int f^2$ by $1/s$ and $\sigma^2$ by $s^2$. The
following table shows its value at several populations, each computed by
numerical integration:

| Population | $\operatorname{ARE}(W, t)$ |
|---|---|
| Parabolic, $\frac34(1 - x^2)$ on $[-1, 1]$ | $108/125 = 0.864$ |
| Normal | $3/\pi \approx 0.955$ |
| Uniform | 1 |
| Logistic | $\pi^2/9 \approx 1.097$ |
| $t$ with 5 degrees of freedom | 1.241 |
| Laplace | 1.5 |
| $t$ with 3 degrees of freedom | 1.900 |

**Theorem 2 (Hodges and Lehmann, 1956).** For every density $f$ with finite
variance, $12\sigma^2(\int f^2)^2 \ge 108/125$, with equality exactly for the
location-scale family of $g(x) = \frac34(1 - x^2)$ on $[-1, 1]$.

*Proof.* By invariance, assume $f$ has mean 0 and variance $\frac15$, the
variance of $g$. If $\int f^2 = \infty$ there is nothing to prove. Since
$g(x) \ge \frac34(1 - x^2)$ for every $x$, with equality on $[-1, 1]$, and
$f \ge 0$,

$$\int fg \ge \frac34\int f(x)(1 - x^2)\,dx = \frac34\left(1 - \frac15\right) = \frac35$$

A direct integration gives $\int g^2 = \frac9{16}\int_{-1}^1(1-x^2)^2\,dx = \frac9{16}\cdot\frac{16}{15} = \frac35$.
By Cauchy-Schwarz, $(\int fg)^2 \le \int f^2\int g^2$, so

$$\int f^2 \ge \frac{(3/5)^2}{3/5} = \frac35 \qquad\text{and}\qquad 12\sigma^2\left(\int f^2\right)^2 \ge 12\cdot\frac15\cdot\frac9{25} = \frac{108}{125}$$

Equality in the first inequality needs $f = 0$ almost everywhere outside
$[-1, 1]$, and equality in Cauchy-Schwarz needs $f$ proportional to $g$. Together
they force $f = g$. $\square$

The proof is three lines because the extremal density is guessed correctly: $g$
is the density that minimises $\int f^2$ at fixed variance, the same
calculus-of-variations problem that makes this shape optimal as a kernel in
density estimation. Above, there is no bound. Along $t_\nu$ with $\nu \downarrow 2$,
$\sigma^2 = \nu/(\nu - 2) \to \infty$ while $\int f^2$ stays bounded away from
zero, so the ratio grows without limit.

Chernoff and Savage (1958) sharpen the picture. The normal-scores test, which
replaces ranks by expected normal order statistics, has asymptotic relative
efficiency at least 1 against the $t$ test for every $F$, with equality only at
the normal. A rank test can therefore be made never worse than the $t$ test in
this asymptotic sense, and the Wilcoxon test gives up at most 13.6% for its
simpler scores.

## Further reading

- [Bickel and Freedman (1981), Some asymptotic theory for the bootstrap](https://doi.org/10.1214/aos/1176345637).
  The Mallows-distance proofs for the mean, von Mises functionals, and
  quantiles, and the uniform-maximum counterexample.
- [Athreya (1987), Bootstrap of the mean in the infinite variance case](https://doi.org/10.1214/aos/1176350371).
  The proof that the bootstrap limit becomes a random measure without a second
  moment, and the resample-size fix.
- [Politis and Romano (1994), Large sample confidence regions based on subsamples](https://doi.org/10.1214/aos/1176325770).
  Subsampling's consistency under little more than the existence of a limit
  law, the tool to reach for when the bootstrap's conditions fail.
- [Chung and Romano (2013), Exact and asymptotically robust permutation tests](https://doi.org/10.1214/13-AOS1090).
  The general theory behind the studentised permutation repair, covering
  differences of means, medians, and other parameters.
- [Hodges and Lehmann (1956), The efficiency of some nonparametric competitors of the t-test](https://doi.org/10.1214/aoms/1177728261).
  The 0.864 bound in its original form, with the normal-theory constant and the
  heavy-tail examples.
- [Künsch (1989), The jackknife and the bootstrap for general stationary observations](https://doi.org/10.1214/aos/1176347265).
  The moving-block bootstrap and the conditions on block length under which it
  is consistent.
