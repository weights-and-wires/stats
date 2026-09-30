---
tier: postgrad
minutes: 34
sources:
  - title: "Dvoretzky, Kiefer, and Wolfowitz (1956), Asymptotic minimax character of the sample distribution function"
    url: "https://doi.org/10.1214/aoms/1177728174"
  - title: "Massart (1990), The tight constant in the Dvoretzky-Kiefer-Wolfowitz inequality"
    url: "https://doi.org/10.1214/aop/1176990746"
  - title: "Huber (1964), Robust estimation of a location parameter"
    url: "https://doi.org/10.1214/aoms/1177703732"
  - title: "Berkeley Stat 210B (Bartlett), Theoretical Statistics, lecture notes on empirical processes"
    url: "https://www.stat.berkeley.edu/~bartlett/courses/2013spring-stat210b/"
  - title: "CMU 36-705, Intermediate Statistics (Wasserman), course page and notes"
    url: "https://www.stat.cmu.edu/~larry/=stat705/"
---

## Glivenko-Cantelli from scratch, with a rate

The core tier stated the Glivenko-Cantelli theorem. The following proof is
self-contained apart from Hoeffding's inequality, and it yields an exponential
tail bound, which the strong-law proof does not.

**Measurability first.** Both $\hat F_n$ and $F$ are right-continuous, so for
every $x$, $\hat F_n(x) - F(x) = \lim (\hat F_n(q) - F(q))$ as rational $q$
decreases to $x$. Hence $D_n = \sup_{x \in \mathbb{R}}|\hat F_n(x) - F(x)|$
equals the supremum over the rationals, a countable supremum of random
variables, and is itself a random variable. For a general indexing class this
step fails, which is the core tier's remark about outer expectations.

**Lemma (bracketing).** For an integer $k \ge 2$, let $t_j = F^{-1}(j/k)$ for
$j = 1,\dots,k-1$, with $F^{-1}(u) = \inf\{x : F(x) \ge u\}$, and put
$t_0 = -\infty$ and $t_k = +\infty$. Then

$$D_n \le \frac{1}{k} + \max_{1 \le j \le k-1}\max\Big(|\hat F_n(t_j) - F(t_j)|,\; |\hat F_n(t_j^-) - F(t_j^-)|\Big)$$

where $G(t^-)$ is the left limit of $G$ at $t$.

*Proof.* The definition of $F^{-1}$ gives $F(t_j^-) \le j/k \le F(t_j)$, so
$F(t_j^-) - F(t_{j-1}) \le 1/k$ for every $j$, with $F(t_0) = 0$ and $F(t_k^-) =
1$. Take $x \in [t_{j-1}, t_j)$. Monotonicity of both functions gives

$$\hat F_n(x) - F(x) \le \hat F_n(t_j^-) - F(t_{j-1}) \le \hat F_n(t_j^-) - F(t_j^-) + \frac{1}{k}$$

$$\hat F_n(x) - F(x) \ge \hat F_n(t_{j-1}) - F(t_j^-) \ge \hat F_n(t_{j-1}) - F(t_{j-1}) - \frac{1}{k}$$

At the ends, $\hat F_n(t_0) = F(t_0) = 0$ and $\hat F_n(t_k^-) = F(t_k^-) = 1$, so
only the interior points remain. $\square$

**Theorem.** For every $\epsilon \in (0, 1]$ and every $n$, with
$k = \lceil 2/\epsilon \rceil$,

$$P(D_n \ge \epsilon) \le 4(k-1)\,e^{-n\epsilon^2/2}$$

and consequently $D_n \to 0$ almost surely, for every distribution function $F$.

*Proof.* With $1/k \le \epsilon/2$, the lemma puts $\{D_n \ge \epsilon\}$ inside
the union of $2(k-1)$ events, each saying that a mean of $n$ i.i.d. Bernoulli
indicators, $\mathbf{1}\{X_i \le t_j\}$ or $\mathbf{1}\{X_i < t_j\}$, is at
least $\epsilon/2$ from its expectation. Hoeffding's inequality bounds each by
$2e^{-2n(\epsilon/2)^2} = 2e^{-n\epsilon^2/2}$. A union bound gives the tail
bound. It is summable in $n$, so by the Borel-Cantelli lemma $D_n < \epsilon$
for all large $n$ almost surely. Intersect these events over $\epsilon = 1/m$,
$m = 1, 2, \dots$. $\square$

The bound is crude: at $n = 10{,}000$ and $\epsilon = 0.05$ it gives $5.8 \times
10^{-4}$. The Dvoretzky-Kiefer-Wolfowitz inequality, with the constant Massart
found, gives $P(D_n > \epsilon) \le 2e^{-2n\epsilon^2}$, which is $3.9 \times
10^{-22}$ at the same point, and it has no factor depending on $\epsilon$. It
also gives a distribution-free confidence band. For $n = 100$ and 95% coverage,
set $2e^{-2n\epsilon^2} = 0.05$ to get $\epsilon = \sqrt{\ln 40/200} \approx
0.136$, so $\hat F_n \pm 0.136$ covers all of $F$ at once with probability at
least 0.95, whatever $F$ is.

**Why half-lines are special.** Replace the half-lines $(-\infty, x]$ by all
Borel sets. For continuous $F$, the random finite set $A_n = \{X_1,\dots,X_n\}$
has $\mathbb{P}_n(A_n) = 1$ and $P(A_n) = 0$, so
$\sup_A |\mathbb{P}_n(A) - P(A)| = 1$ for every $n$. Two different conditions
rescue uniform convergence. Uniformly over every distribution at once, a class
of sets is Glivenko-Cantelli exactly when its Vapnik-Chervonenkis dimension is
finite, and half-lines have dimension 1. For one fixed $P$, finite bracketing
numbers suffice, and that is the route the lemma takes: $k$ brackets of
$P$-size $1/k$. The two conditions differ. Convex subsets of $\mathbb{R}^2$
have infinite VC dimension, yet they form a Glivenko-Cantelli class for every
absolutely continuous $P$.

## The sample median from first principles

The core tier cited the asymptotic normality of sample quantiles through the
Bahadur representation. For the median a direct proof takes a paragraph, and
it shows exactly which condition does what.

**Theorem.** Let $\xi = F^{-1}(1/2)$, and suppose $F$ is differentiable at $\xi$
with $f(\xi) = F'(\xi) > 0$. Let $\hat\xi_n = X_{(k_n)}$ with $k_n = \lceil n/2
\rceil$. Then

$$\sqrt{n}\,(\hat\xi_n - \xi) \xrightarrow{d} N\!\left(0, \frac{1}{4f(\xi)^2}\right)$$

*Proof.* Fix $t$. The $k_n$th order statistic is at most $y$ exactly when at
least $k_n$ observations are at most $y$, so

$$P\big(\sqrt{n}(\hat\xi_n - \xi) \le t\big) = P(B_n \ge k_n), \qquad B_n \sim \operatorname{Bin}(n, p_n), \quad p_n = F(\xi + t/\sqrt{n})$$

Differentiability gives $p_n = 1/2 + f(\xi)t/\sqrt{n} + o(n^{-1/2})$. Standardise
with $Z_n = (B_n - np_n)/\sqrt{np_n(1-p_n)}$. The threshold becomes

$$c_n = \frac{k_n - np_n}{\sqrt{np_n(1-p_n)}} = \frac{-f(\xi)t\sqrt{n} + O(1) + o(\sqrt{n})}{\sqrt{n}/2 + o(\sqrt{n})} \to -2f(\xi)\,t$$

The array of Bernoulli$(p_n)$ indicators has $p_n \to 1/2$, so the
Lindeberg-Feller theorem gives $Z_n \xrightarrow{d} N(0,1)$. Because $\Phi$ is
continuous the convergence of distribution functions is uniform, by Pólya's
theorem, so $P(Z_n \ge c_n) \to 1 - \Phi(-2f(\xi)t) = \Phi(2f(\xi)t)$, which is
the distribution function of $N(0, 1/(4f(\xi)^2))$ at $t$. $\square$

The same argument with $k_n = \lceil np \rceil$ gives the variance
$p(1-p)/f(\xi_p)^2$ for the $p$th quantile. Only differentiability at the one
point $\xi$ is used. The median needs no moments at all, which is why it works
for the Cauchy distribution, where $f(0) = 1/\pi$ gives asymptotic variance
$\pi^2/4$ and the sample mean does not converge.

Each hypothesis has a counterexample showing it cannot be dropped:

- **A density that vanishes at the median.** Let $F(x) = (1 + x^3)/2$ on
  $[-1, 1]$. It is differentiable at 0 with $f(0) = 0$. Repeating the proof
  with $p_n = F(t n^{-1/6}) = 1/2 + t^3/(2\sqrt{n})$ gives threshold $-t^3$ and
  $P(n^{1/6}\hat\xi_n \le t) \to \Phi(t^3)$. The rate drops from $n^{-1/2}$ to
  $n^{-1/6}$, and the limit is the law of $Z^{1/3}$ for $Z \sim N(0,1)$, which
  is not normal.
- **A gap at the median.** Let $F$ put mass $1/2$ uniformly on $[-2, -1]$ and
  $1/2$ uniformly on $[1, 2]$. Every point of $[-1, 1]$ is a population
  median. For odd $n$ the sample median lies in the left piece exactly when at
  least $(n+1)/2$ observations do, which has probability exactly $1/2$ by
  symmetry. So $\hat\xi_n$ is below $-1$ or above 1 with probability $1/2$ each,
  for every $n$, and converges to nothing.
- **An atom at the median.** For Bernoulli$(1/2)$ data and odd $n$, the sample
  median is 1 with probability $1/2$ and 0 otherwise, for every $n$. This is the
  gap example with the pieces shrunk to points.

The efficiency comparison in the undergraduate tier's simulation follows: for
symmetric $F$ with variance $\sigma^2$, the ratio of the asymptotic variances of
the mean and the median is $4f(\xi)^2\sigma^2$.

## Influence functions, derived and checked

The core tier stated the median's influence function and said how the
derivation goes. Here it is, followed by a check that ties influence functions
to asymptotic variances.

**The median.** Let $F_\epsilon = (1-\epsilon)F + \epsilon\delta_x$ and let
$\theta_\epsilon$ be its median. Assume $F$ is continuous and strictly
increasing near $\theta$ with $f(\theta) > 0$. If $x > \theta$, then for small
$\epsilon$ the point mass lies above $\theta_\epsilon$ and contributes nothing
to $F_\epsilon(\theta_\epsilon)$, so $(1-\epsilon)F(\theta_\epsilon) = 1/2$.
Differentiating at $\epsilon = 0$ gives $f(\theta)\,\theta'(0) - F(\theta) = 0$,
so $\theta'(0) = 1/(2f(\theta))$. If $x < \theta$, then
$(1-\epsilon)F(\theta_\epsilon) + \epsilon = 1/2$, and differentiating gives
$f(\theta)\,\theta'(0) - 1/2 + 1 = 0$, so $\theta'(0) = -1/(2f(\theta))$. This is
$\operatorname{sign}(x - \theta)/(2f(\theta))$.

**The variance.** With $T(F) = \int y^2\,dF - (\int y\,dF)^2$,

$$T(F_\epsilon) = (1-\epsilon)(\sigma^2 + \mu^2) + \epsilon x^2 - \big((1-\epsilon)\mu + \epsilon x\big)^2$$

and differentiating at $\epsilon = 0$ gives
$-(\sigma^2 + \mu^2) + x^2 - 2\mu(x - \mu) = (x - \mu)^2 - \sigma^2$. It is
unbounded, and it grows quadratically, faster than the mean's.

**The check.** A first-order von Mises expansion reads $T(\mathbb{P}_n) \approx
T(F) + n^{-1}\sum_i IF(X_i; T, F)$, and $\mathbb{E}_F[IF(X; T, F)] = 0$. When
the remainder is $o_p(n^{-1/2})$, which is a real condition that has to be
proved case by case, the central limit theorem gives asymptotic variance
$\mathbb{E}_F[IF^2]$. Three cases confirm it:

- Mean: $\mathbb{E}[(X - \mu)^2] = \sigma^2$.
- Median: $\mathbb{E}[1/(4f(\theta)^2)] = 1/(4f(\theta)^2)$, the theorem in the
  previous section.
- Variance: $\mathbb{E}[((X - \mu)^2 - \sigma^2)^2] = \mu_4 - \sigma^4$, which
  is the leading term of the exact $\operatorname{Var}(S^2) = \mu_4/n -
  (n-3)\sigma^4/(n(n-1))$ computed in the undergraduate tier's deeper section.

**Gross-error sensitivity.** The number $\gamma^* = \sup_x |IF(x; T, F)|$
measures the worst effect of a small contamination. At $F = N(\theta, 1)$ the
median has $\gamma^* = 1/(2\phi(0)) = \sqrt{\pi/2} \approx 1.253$, and Hampel
showed this is the smallest value among location M-estimators consistent at the
normal. Huber's estimator has influence function
$\psi_k(x - \theta)/(2\Phi(k) - 1)$, so $\gamma^* = k/(2\Phi(k) - 1)$, and its
asymptotic variance is $\mathbb{E}[\psi_k^2]/(2\Phi(k) - 1)^2$. At the
conventional $k = 1.345$ this gives $\gamma^* \approx 1.64$ and 95% efficiency
relative to the mean. You give up 5% efficiency at the normal and buy a bounded
influence function. The variance formula is the M-estimator sandwich. Expanding
$\sum_i \psi(X_i - \hat\theta) = 0$ to first order about $\theta$ gives
$\sqrt{n}(\hat\theta - \theta) \approx n^{-1/2}\sum_i \psi(X_i - \theta)
/\mathbb{E}[\psi'(X - \theta)]$, and the central limit theorem gives variance
$\mathbb{E}[\psi^2]/(\mathbb{E}\psi')^2$, the same as $\mathbb{E}[IF^2]$.

Influence and breakdown measure different things. The $\alpha$-trimmed mean,
which discards the lowest and highest $\lfloor \alpha n \rfloor$ observations and
averages the rest, has a bounded influence function for every $\alpha > 0$. Its
breakdown point is only about $\alpha$: move $\lfloor \alpha n \rfloor + 1$
points far to one side and one of them survives the trimming. A 1% trimmed mean
is locally robust and globally fragile.

## The breakdown bound, proved

The core tier sketched why no reasonable estimator has breakdown point above
$1/2$. Here is the exact finite-sample statement and its proof.

**Theorem.** Let $T_n$ be translation equivariant, $T_n(x + v\mathbf{1}) =
T_n(x) + v$ for every real $v$. Then for every sample $x$,

$$\epsilon_n^*(T_n, x) \le \frac{\lfloor (n+1)/2 \rfloor}{n}$$

*Proof.* Let $m = \lfloor (n+1)/2 \rfloor$ and $r = n - m$, so $r \le m$ and
$r + m = n$. Choose disjoint sets of positions $S$ and $S'$, each of size $r$,
which is possible because $2r \le n$. For a real $v$, build $y$ by setting
$y_i = x_i$ for $i \in S$, $y_i = x_i + v$ for $i \in S'$, and $y_i$ arbitrary
at the remaining positions. Then $y$ agrees with $x$ on the $r$ positions of
$S$, so it is an $m$-corruption of $x$. The sample $y - v\mathbf{1}$ agrees with
$x$ on the $r$ positions of $S'$, so it is also an $m$-corruption of $x$, with
no reordering needed. Equivariance gives $T_n(y) - T_n(y - v\mathbf{1}) = v$, so

$$|T_n(y) - T_n(x)| + |T_n(y - v\mathbf{1}) - T_n(x)| \ge |v|$$

and one of two $m$-corruptions moves $T_n$ by at least $|v|/2$. Let $v \to \infty$. $\square$

The sample median attains the bound. Suppose $c$ points are corrupted and
$g = n - c$ remain genuine. Among the $j$ smallest values of the corrupted
sample at least $j - c$ are genuine, and the $j$ smallest genuine values are all
at most the $j$th genuine order statistic. So for every rank $j$ with
$c + 1 \le j \le g$, the $j$th order statistic of the corrupted sample lies
between the $(j - c)$th and the $j$th genuine order statistics, whatever the
corrupted values are. If $c \le m - 1$, the middle rank or ranks satisfy this
condition for both odd and even $n$, so the median stays inside the range of the
genuine data. If $c = m$, sending the corrupted points to $+\infty$ fills the
top $m$ ranks, which include a middle rank, and carries the median with them.

The equivariance condition cannot be dropped. The constant estimator $T_n
\equiv 0$ never moves, so it never breaks down, and it is useless. The theorem
says that any estimator that respects a change of origin must break at half.

## Lemmas for practice, with proofs

**Lemma 1 (the mean and median are within a standard deviation).** If $X$ has
finite variance $\sigma^2$, mean $\mu$, and median $m$, then $|\mu - m| \le
\sigma$.

*Proof.* First, $m$ minimises $c \mapsto \mathbb{E}|X - c|$. For $c > m$,
$|x - c| - |x - m|$ equals $c - m$ when $x \le m$ and is at least $-(c - m)$
otherwise. So

$$\mathbb{E}|X - c| - \mathbb{E}|X - m| \ge (c - m)\big[P(X \le m) - P(X > m)\big] \ge 0$$

because $P(X \le m) \ge 1/2$. The case $c < m$ is the
mirror image. Then Jensen's inequality, this minimising property, and the
Cauchy-Schwarz inequality give, in turn,

$$|\mu - m| = |\mathbb{E}[X - m]| \le \mathbb{E}|X - m| \le \mathbb{E}|X - \mu| \le \sqrt{\mathbb{E}[(X-\mu)^2]} = \sigma \qquad \square$$

The constant is sharp. A two-point law with $P(X = 1) = p < 1/2$ has median 0,
mean $p$, and $\sigma = \sqrt{p(1-p)}$, and the ratio $\sqrt{p/(1-p)}$ tends to
1 as $p \to 1/2$. In the reading-challenge data, the gap of 6.5 pages between
mean and median is well inside the standard deviation of 23.4.

**Lemma 2 (the median is never much worse than the mean).** If $F$ is
symmetric and unimodal about $\xi$, with density $f$ and finite variance
$\sigma^2$, then $4f(\xi)^2\sigma^2 \ge 1/3$, with equality for the uniform
distribution.

*Proof.* Symmetry and unimodality put the maximum of $f$ at $\xi$. Write $M =
f(\xi)$, take $\xi = 0$, and let $u = M\,\mathbf{1}\{|x| \le a\}$ with
$a = 1/(2M)$, a density with variance $a^2/3 = 1/(12M^2)$. Since $f \le M$,
the function $(x^2 - a^2)(f(x) - u(x))$ is nonnegative everywhere: on
$|x| \le a$ both factors are nonpositive, and on $|x| > a$ both are
nonnegative. Integrating, and using $\int (f - u) = 0$,

$$\sigma^2 - \frac{1}{12M^2} = \int x^2\,(f - u)\,dx = \int (x^2 - a^2)(f - u)\,dx \ge 0$$

so $4M^2\sigma^2 \ge 4/12 = 1/3$. $\square$

Unimodality is essential. A symmetric mixture $\frac{1}{2}N(-d, 1) +
\frac{1}{2}N(d, 1)$ has $f(0) = \phi(d)$, which vanishes exponentially fast as
$d$ grows while $\sigma^2 = 1 + d^2$ grows, so the ratio tends to 0. For
symmetric unimodal data the median loses at most two-thirds of the efficiency.
For bimodal data it can lose all of it, and it is the gap counterexample from
the median section in a smoother form. The natural companion result is the
Hodges-Lehmann bound: over symmetric distributions with a density and finite
variance, the Hodges-Lehmann estimator, the median of all pairwise averages
$(X_i + X_j)/2$, has asymptotic efficiency at least $108/125 = 0.864$
relative to the mean. It loses at most 14% of the mean's efficiency, against up
to two-thirds for the median in the unimodal case, and it needs no unimodality.

**Lemma 3 (quantiles commute with monotone maps).** Let $X$ take values in an
open interval $I$ with probability 1, and let $g$ be a continuous, strictly
increasing map of $I$ onto an open interval $J$. Then $F_{g(X)}^{-1}(p) = g(F_X^{-1}(p))$ for every
$p \in (0,1)$.

*Proof.* For $y \in I$, $P(g(X) \le g(y)) = P(X \le y)$. For $p \in (0,1)$
both quantiles lie inside the open intervals, since $X \in I$ and $g(X) \in J$
with probability 1. So within $J$, $\{s : F_{g(X)}(s) \ge p\} =
g(\{y \in I : F_X(y) \ge p\})$, and a continuous increasing bijection from $I$
to $J$ maps the infimum of a set to the infimum of its image. $\square$

The mean has no such property. For $X \sim N(\mu, \tau^2)$ and $g = \exp$, which
maps $I = \mathbb{R}$ onto $J = (0, \infty)$, the
median of $e^X$ is $e^\mu$ while its mean is $e^{\mu + \tau^2/2}$, a factor
$e^{1/2} \approx 1.65$ larger at $\tau = 1$. This is why a median reported on
the log scale transforms back cleanly and a mean does not.

## Further reading

- [Dvoretzky, Kiefer, and Wolfowitz](https://doi.org/10.1214/aoms/1177728174)
  (1956). The original exponential bound on $D_n$, proved with an unspecified
  constant, and the asymptotic minimax optimality of $\hat F_n$.
- [Massart, "The tight constant in the Dvoretzky-Kiefer-Wolfowitz inequality"](https://doi.org/10.1214/aop/1176990746)
  (1990). The proof that the constant is 2, which makes the confidence band in
  the first section usable in practice.
- [Huber, "Robust estimation of a location parameter"](https://doi.org/10.1214/aoms/1177703732)
  (1964). The paper that introduced M-estimators and derived Huber's loss as
  the minimax solution over a contamination neighbourhood of the normal.
- [Berkeley Stat 210B, Theoretical Statistics](https://www.stat.berkeley.edu/~bartlett/courses/2013spring-stat210b/).
  Bartlett's lecture notes on uniform laws of large numbers, VC classes, and
  empirical processes, which generalise the bracketing proof here.
- [CMU 36-705, Intermediate Statistics](https://www.stat.cmu.edu/~larry/=stat705/).
  Wasserman's course opens with concentration inequalities and basic empirical
  process theory at the level of this section.
