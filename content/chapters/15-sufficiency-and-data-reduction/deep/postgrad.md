---
tier: postgrad
minutes: 38
sources:
  - title: "Halmos and Savage (1949), Application of the Radon-Nikodym theorem to the theory of sufficient statistics, Annals of Mathematical Statistics"
    url: "https://doi.org/10.1214/aoms/1177730032"
  - title: "MIT 18.655 Mathematical Statistics, lecture notes 6: Sufficiency"
    url: "https://ocw.mit.edu/courses/18-655-mathematical-statistics-spring-2016/resources/mit18_655s16_lecnote6"
  - title: "CMU 36-705 Intermediate Statistics (Wasserman), lecture notes 11: minimal sufficiency"
    url: "https://www.stat.cmu.edu/~larry/=stat705/Lecture11a.pdf"
  - title: "CMU 36-705 Intermediate Statistics (Wasserman), lecture notes 12: exponential families"
    url: "https://www.stat.cmu.edu/~larry/=stat705/Lecture12a.pdf"
  - title: "Le Cam (1964), Sufficiency and approximate sufficiency, Annals of Mathematical Statistics"
    url: "https://doi.org/10.1214/aoms/1177700372"
  - title: "Bahadur (1954), Sufficiency and statistical decision functions, Annals of Mathematical Statistics"
    url: "https://doi.org/10.1214/aoms/1177728715"
  - title: "Pitcher (1957), Sets of measures not admitting necessary and sufficient statistics or subfields, Annals of Mathematical Statistics"
    url: "https://doi.org/10.1214/aoms/1177707055"
  - title: "Mayo (2014), On the Birnbaum argument for the strong likelihood principle, Statistical Science"
    url: "https://doi.org/10.1214/13-STS457"
---

The core tier proved the factorisation theorem for discrete data and pointed
to Halmos and Savage for the rest, gave one direction of the minimal
sufficiency criterion, and stated Basu's theorem and the completeness of
exponential families without proof. This page supplies each missing proof in
full, then gives a counterexample for every condition the theorems use, and
adds Bahadur's theorem linking completeness to minimality. It then gives
two bounds that go past Cramér-Rao: the characterisation of when it is
attained, and the Chapman-Robbins bound, which needs no regularity and
settles the uniform case exactly. It ends with Birnbaum's derivation of the
likelihood principle.

Throughout, $\mathcal P = \{P_\theta : \theta \in \Theta\}$ is a family on
$(\mathcal X, \mathcal A)$ and $T : \mathcal X \to (\mathcal T, \mathcal B)$ is
measurable. A real function is $\sigma(T)$-measurable exactly when it has the
form $g(T)$ for a measurable $g$, by the Doob-Dynkin lemma, and this page uses
the two descriptions interchangeably.

## The Halmos-Savage lemma and the general factorisation

The discrete proof works because a sum over $\{y : T(y) = t\}$ makes sense.
For continuous data the conditional law given $T$ lives on level sets of
measure zero, and the argument has to go through Radon-Nikodym derivatives
instead. The device that makes this possible is a single probability measure
that sees every null set of the family.

**Lemma (Halmos-Savage).** If $\mathcal P$ is dominated by a $\sigma$-finite
measure $\mu$, there are $\theta_1, \theta_2, \ldots$ and weights $c_j > 0$
with $\sum_j c_j = 1$ such that $P^* = \sum_j c_j P_{\theta_j}$ satisfies
$P^*(A) = 0 \Rightarrow P_\theta(A) = 0$ for every $\theta$.

*Proof.* Replacing $\mu$ by an equivalent finite measure changes each density
by a strictly positive factor and changes no null set, so assume $\mu$ is
finite. Let $S_\theta = \{f_\theta > 0\}$ and call a countable union of such
sets a chain. Let $s$ be the supremum of $\mu(C)$ over chains, which is at
most $\mu(\mathcal X) < \infty$. Chains $C_k$ with $\mu(C_k) \to s$ have a
countable union $C^*$, itself a chain, with $\mu(C^*) = s$. Write
$C^* = \bigcup_j S_{\theta_j}$, repeating indices if the chain is finite, and
$P^* = \sum_j 2^{-j} P_{\theta_j}$.

Suppose $P^*(A) = 0$. Then $\int_A f_{\theta_j}\,d\mu = 0$ for each $j$, so
$\mu(A \cap S_{\theta_j}) = 0$, so $\mu(A \cap C^*) = 0$, and
$P_\theta(A \cap C^*) = 0$ because $P_\theta \ll \mu$. For the part outside
$C^*$: if $\mu(S_\theta \setminus C^*) > 0$ then $C^* \cup S_\theta$ would be
a chain of measure larger than $s$, so $\mu(S_\theta \setminus C^*) = 0$ and
$P_\theta(A \setminus C^*) \le \int_{S_\theta \setminus C^*} f_\theta\,d\mu = 0$.
$\square$

**Theorem.** In a dominated family, $T$ is sufficient if and only if every
$dP_\theta/dP^*$ has a $\sigma(T)$-measurable version $g_\theta(T)$.

*Proof of "if".* Fix $A \in \mathcal A$ and let
$\varphi_A = \mathbb{E}_{P^*}[\mathbf 1_A \mid T]$, a single function not
indexed by $\theta$. For $B \in \sigma(T)$,

$$P_\theta(A \cap B) = \mathbb{E}_{P^*}\big[\mathbf 1_A \mathbf 1_B\, g_\theta(T)\big] = \mathbb{E}_{P^*}\big[\varphi_A \mathbf 1_B\, g_\theta(T)\big] = \mathbb{E}_{\theta}\big[\varphi_A \mathbf 1_B\big]$$

where the middle step conditions on $T$ inside $P^*$, legitimate because
$\mathbf 1_B g_\theta(T)$ is $\sigma(T)$-measurable and nonnegative. So
$\varphi_A$ is a version of $P_\theta(A \mid T)$ for every $\theta$ at once,
which is sufficiency.

*Proof of "only if".* Let $\varphi_A$ be a common version of
$P_\theta(A \mid T)$. It is also a version of $P^*(A \mid T)$, since
$P^*(A \cap B) = \sum_j c_j \mathbb{E}_{\theta_j}[\varphi_A \mathbf 1_B] =
\mathbb{E}_{P^*}[\varphi_A \mathbf 1_B]$. Let $g_\theta$ be the Radon-Nikodym
derivative of $P_\theta$ with respect to $P^*$ on the smaller field
$\sigma(T)$, which exists by the lemma and is $\sigma(T)$-measurable. For any
$A \in \mathcal A$,

$$P_\theta(A) = \mathbb{E}_\theta[\varphi_A] = \mathbb{E}_{P^*}[g_\theta\,\varphi_A] = \mathbb{E}_{P^*}\big[g_\theta\,\mathbb{E}_{P^*}[\mathbf 1_A \mid T]\big] = \mathbb{E}_{P^*}[g_\theta \mathbf 1_A]$$

The second equality holds because $\varphi_A$ is $\sigma(T)$-measurable, so
its $P_\theta$-integral depends only on $P_\theta$ restricted to $\sigma(T)$.
The chain shows $g_\theta$ is $dP_\theta/dP^*$ on all of $\mathcal A$.
$\square$

The factorisation theorem follows in two lines. If $T$ is sufficient,
$f_\theta = (dP_\theta/dP^*)(dP^*/d\mu) = g_\theta(T)\,h$ with
$h = dP^*/d\mu$. Conversely, if $f_\theta = g_\theta(T)h$, then
$dP^*/d\mu = k(T)h$ with $k = \sum_j c_j g_{\theta_j}$, and
$dP_\theta/dP^* = g_\theta(T)/k(T)$ on the set $\{k(T)h > 0\}$, which has
full $P^*$-measure. That ratio is $\sigma(T)$-measurable.

Domination is not decoration here. It is what produces $P^*$, and in
undominated families the equivalence between sufficiency and a factorised
density has no meaning, because there is no common density to factorise.

## Minimal sufficiency, both directions

Say that $x$ and $y$ have **proportional likelihoods** if there is a
$k(x, y) > 0$ with $f_\theta(x) = k(x,y)\,f_\theta(y)$ for every $\theta$.
Writing it this way avoids dividing by a density that may vanish.

**Theorem.** In a discrete family, suppose $x$ and $y$ have proportional
likelihoods if and only if $T(x) = T(y)$. Then $T$ is minimal sufficient.

The core tier proved minimality. Here is sufficiency. For each value $t$ in
the range of $T$, fix one point $x_t$ with $T(x_t) = t$. For any $x$, the
hypothesis applied to $x$ and $x_{T(x)}$ gives a constant
$k(x) = k(x, x_{T(x)})$ that does not depend on $\theta$. So

$$f_\theta(x) = \underbrace{f_\theta(x_{T(x)})}_{g_\theta(T(x))}\cdot\underbrace{k(x)}_{h(x)}$$

which is a factorisation. For continuous data this step is not innocent:
the choice $t \mapsto x_t$ need not be measurable, so $g_\theta$ need not be
either. The clean route in a dominated family uses $P^*$ instead: the
hypothesis makes each $f_\theta / f^*$, with $f^* = dP^*/d\mu$, constant on
the level sets of $T$, and one then needs the extra condition that this
function is $\sigma(T)$-measurable, after which the theorem of the previous
section applies. Lehmann and Romano treat the measurability conditions in
full.

The criterion also explains a pattern. In the curved family
$N(\theta, \theta^2)$, $\theta > 0$, the log ratio of two samples is

$$-\frac{1}{2\theta^2}\Big(\sum_i x_i^2 - \sum_i y_i^2\Big) + \frac{1}{\theta}\Big(\sum_i x_i - \sum_i y_i\Big)$$

and the functions $1/\theta^2$ and $1/\theta$ are linearly independent, so the
ratio is constant only if both brackets vanish. The minimal sufficient
statistic is $(\sum_i X_i, \sum_i X_i^2)$: two dimensions for one parameter.
Minimal sufficiency measures how much the data can be reduced, and it need
not match the dimension of $\Theta$.

In a dominated family a minimal sufficient $\sigma$-field always exists, a
result of [Bahadur (1954)](https://doi.org/10.1214/aoms/1177728715). Without
domination it can fail: [Pitcher (1957)](https://doi.org/10.1214/aoms/1177707055)
constructs families with no minimal sufficient statistic or subfield, which
is one more reason the dominated case is the working setting of the
subject.

## Proving completeness

Completeness is a statement about uniqueness: the law of $T$ cannot be
orthogonal to a non-zero function for every $\theta$. Each proof below reduces
it to a uniqueness theorem from analysis.

**Binomial.** Let $T \sim \text{Binomial}(n, p)$, $p \in (0, 1)$. With
$r = p/(1-p)$,

$$\mathbb{E}_p[g(T)] = (1-p)^n \sum_{t=0}^n g(t)\binom{n}{t} r^t$$

If this vanishes for all $p \in (0,1)$, a polynomial in $r$ vanishes on
$(0, \infty)$, so every coefficient $g(t)\binom{n}{t}$ is zero, and $g \equiv 0$
on $\{0, \ldots, n\}$.

**Full-rank exponential families.** Let $T$ have law
$dP_\eta(t) = e^{\eta^\top t - nA(\eta)}\,d\nu(t)$ with $\eta$ ranging over a
set that contains an open ball $U$. Let $g(T)$ be $P_\eta$-integrable for
every $\eta \in U$. If $\mathbb{E}_\eta[g(T)] = 0$ on $U$,
split $g = g^+ - g^-$:

$$\int e^{\eta^\top t} g^+(t)\,d\nu(t) = \int e^{\eta^\top t} g^-(t)\,d\nu(t) \quad \text{for all } \eta \in U$$

Fix $\eta_0 \in U$ and set $d\nu_\pm = e^{\eta_0^\top t} g^\pm\,d\nu$. These are
finite measures, equal in mass (take $\eta = \eta_0$), whose Laplace transforms
agree on a neighbourhood of $0$. A Laplace transform finite near $0$ extends
analytically to a complex strip, so the two transforms agree on the whole
strip, including the imaginary axis. Equal characteristic functions give
$\nu_+ = \nu_-$, so $g^+ = g^-$ $\nu$-almost everywhere and $g(T) = 0$
almost surely. The open set is used exactly once, to start the analytic
continuation.

**Uniform maximum.** For $M = \max_i X_i$ from $U(0, \theta)$ and integrable
$g$,

$$\mathbb{E}_\theta[g(M)] = \frac{n}{\theta^n}\int_0^\theta g(m)\,m^{n-1}\,dm = 0 \ \text{ for all } \theta > 0$$

forces $\int_0^\theta g(m)m^{n-1}\,dm = 0$ for every $\theta$. By the Lebesgue
differentiation theorem $g(\theta)\theta^{n-1} = 0$ for almost every $\theta$,
so $g(M) = 0$ almost surely.

**Basu's theorem, proved.** Let $T$ be complete sufficient and $S$ ancillary.
Fix a measurable set $B$. Ancillarity makes $p_B = P_\theta(S \in B)$ free of
$\theta$. Sufficiency makes $\eta_B(T) = P(S \in B \mid T)$ free of $\theta$.
Then $\eta_B(T) - p_B$ is a bounded function of $T$ with
$\mathbb{E}_\theta[\eta_B(T) - p_B] = 0$ for all $\theta$, and completeness gives
$\eta_B(T) = p_B$ almost surely. The conditional law of $S$ given $T$ equals
its marginal law, which is independence. Only bounded completeness was used.

A lemma in the style of an exercise shows what Basu buys beyond the normal
case. For $X_1, \ldots, X_n$ i.i.d. exponential with mean $\beta$,
$T = \sum_i X_i$ is complete sufficient, and $X_1/T$ is ancillary because it
is scale-free. So $X_1/T$ and $T$ are independent, and

$$\mathbb{E}[X_1^2] = \mathbb{E}\big[(X_1/T)^2\big]\,\mathbb{E}[T^2] \ \Rightarrow\ \mathbb{E}\big[(X_1/T)^2\big] = \frac{2\beta^2}{n(n+1)\beta^2} = \frac{2}{n(n+1)}$$

which agrees with the second moment of the $\text{Beta}(1, n-1)$ law that
$X_1/T$ actually has. The moment of a ratio was computed without its
distribution.

**Bahadur's theorem.** In a dominated family, a boundedly complete
sufficient statistic $T$ is minimal sufficient.

*Proof.* A minimal sufficient statistic $U$ exists by Bahadur's existence
result above, and minimality makes $U = u(T)$ for some measurable $u$. Take
any bounded measurable $g$ and put $\psi = \mathbb{E}[g(T) \mid U]$, which is
free of $\theta$ because $U$ is sufficient. It is a function of $U$, hence
of $T$, so $g(T) - \psi$ is a bounded function of $T$ with mean zero under
every $\theta$. Bounded completeness gives $g(T) = \mathbb{E}[g(T) \mid U]$
almost surely. Every bounded function of $T$ is therefore
$\sigma(U)$-measurable up to null sets, so $\sigma(T) \subseteq \sigma(U)$
modulo null sets and $T$ is, almost surely, a function of $U$. $\square$

The theorem says completeness is a stronger reduction than minimality, and it
has a sharp corollary. In $U(\theta, \theta+1)$, the minimal sufficient pair
$(X_{(1)}, X_{(n)})$ is not even boundedly complete, as the next section
shows with a bounded counterexample. If some statistic were boundedly
complete and sufficient, Bahadur's theorem would make it minimal, hence a
one-to-one function of $(X_{(1)}, X_{(n)})$ almost surely, and bounded
completeness would transfer to the pair. So this model has no boundedly
complete sufficient statistic at all, and Lehmann-Scheffé can never be
invoked there.

## A counterexample for every condition

Each theorem in this chapter has a hypothesis that a natural example breaks.

**Sufficient but not complete, from curvature.** In $N(\theta, \theta^2)$,
$\mathbb{E}[\bar X^2] = \theta^2(n+1)/n$ and $\mathbb{E}[S^2] = \theta^2$, so

$$g(\bar X, S^2) = \frac{n}{n+1}\bar X^2 - S^2$$

has mean zero for every $\theta$ but is non-zero with probability one. The
natural parameter $(\theta^{-1}, -\tfrac12\theta^{-2})$ traces a curve, which
contains no open set, and the Laplace argument above has nowhere to start.

**Sufficient but not complete, from support.** In $U(\theta, \theta + 1)$,
the minimal sufficient pair $(X_{(1)}, X_{(n)})$ has range
$R = X_{(n)} - X_{(1)}$, whose law does not involve $\theta$, with
$\mathbb{E}[R] = (n-1)/(n+1)$. So $R - (n-1)/(n+1)$ is a non-zero unbiased
estimator of zero. This is also the counterexample the core tier alluded to
for Basu's theorem: $R$ is ancillary and is a function of the sufficient
statistic, so it is certainly not independent of it.

**Complete for a large parameter space, not for a small one.** Restrict the
binomial with $n = 2$ to $p \in \{1/3, 2/3\}$. The mass functions are
$(4, 4, 1)/9$ and $(1, 4, 4)/9$, and $g = (4, -5, 4)$ has expectation
$(16 - 20 + 4)/9 = 0$ under the first and $(4 - 20 + 16)/9 = 0$ under the
second. Completeness is a property of the family, not of the statistic alone.

**A best unbiased estimator that is absurd.** Observe one
$X \sim \text{Poisson}(\lambda)$ and estimate $e^{-2\lambda}$. Unbiasedness
requires $\sum_x \delta(x)\lambda^x/x! = e^{-\lambda} = \sum_x (-1)^x\lambda^x/x!$
for all $\lambda > 0$, and uniqueness of power series coefficients forces
$\delta(x) = (-1)^x$. This is the unique unbiased estimator, hence the UMVUE,
and it estimates a probability as $-1$ whenever $X$ is odd. The truncation
$\max(\delta, 0) = \mathbf 1\{X \text{ even}\}$ is strictly closer to
$e^{-2\lambda} \in (0,1)$ on every odd $X$ and equal on every even $X$, so it
has strictly smaller mean squared error. Lehmann-Scheffé optimality is
optimality among unbiased estimators, and that class can be a poor one.

**No unbiased estimator at all.** For $X \sim \text{Binomial}(n, p)$,
$\mathbb{E}_p[g(X)]$ is a polynomial of degree at most $n$ in $p$, bounded on
$[0,1]$, so it cannot equal $1/p$. Completeness and sufficiency cannot help.

**A best unbiased estimator that misses the bound.** The undergraduate
tier's Poisson zero-count estimator $(1 - 1/n)^T$ is the UMVUE of
$e^{-\lambda}$ by completeness, yet its variance
$e^{-2\lambda}(e^{\lambda/n} - 1)$ exceeds the Cramér-Rao bound
$e^{-2\lambda}\lambda/n$. The next section explains why.

## Beyond Cramér-Rao: equality, and a bound without regularity

**When the bound is attained.** Cauchy-Schwarz is an equality exactly when
the two variables are affinely related, so equality in Cramér-Rao for
unbiased $W$ means $W - \tau(\theta) = a(\theta)\,U_\theta$ almost surely, with
$U_\theta = \partial_\theta \log f_\theta(X)$. Read that as a differential
equation in $\theta$ for fixed $x$:

$$\partial_\theta \log f_\theta(x) = \frac{W(x) - \tau(\theta)}{a(\theta)} \ \Rightarrow\ \log f_\theta(x) = A(\theta)\,W(x) - B(\theta) + H(x)$$

with $A' = 1/a$ and $B' = \tau/a$. The family must be a one-parameter
exponential family with natural statistic $W$, and $\tau(\theta)$ must be its
mean. Only affine functions of that mean can have efficient unbiased
estimators. For the Poisson, $\bar X$ attains the bound for $\lambda$, and no
unbiased estimator attains it for $e^{-\lambda}$, since that is not affine in
the mean.

**The Chapman-Robbins bound.** Let $W$ be unbiased for $\tau(\theta)$ and let
$\Delta$ be such that $P_{\theta+\Delta} \ll P_\theta$. With the likelihood
ratio $L_\Delta = f_{\theta+\Delta}(X)/f_\theta(X)$, one has
$\mathbb{E}_\theta[L_\Delta] = 1$ and
$\mathbb{E}_\theta[W L_\Delta] = \tau(\theta + \Delta)$. So
$\operatorname{Cov}_\theta(W, L_\Delta - 1) = \tau(\theta+\Delta) - \tau(\theta)$,
and Cauchy-Schwarz gives

$$\operatorname{Var}_\theta(W) \ge \sup_\Delta \frac{\big(\tau(\theta+\Delta) - \tau(\theta)\big)^2}{\mathbb{E}_\theta\big[(L_\Delta - 1)^2\big]}$$

No derivative, no interchange of limits, and no fixed support are needed.
Whenever $(L_\Delta - 1)/\Delta \to U_\theta$ in $L^2(P_\theta)$ as
$\Delta \to 0$, for instance under differentiability in quadratic mean with
continuous $I(\theta)$, the ratio at small $\Delta$ tends to the Cramér-Rao
bound, so Chapman-Robbins is never weaker. Pointwise convergence of the
ratio is not enough for this, because Fatou's lemma gives the inequality in
the wrong direction.

**The uniform case, computed.** For $U(0, \theta)$, absolute continuity needs
$\theta + \Delta \le \theta$, so write $\Delta = -\delta$ with
$0 < \delta < \theta$. Then $L_\Delta = (\theta/(\theta-\delta))^n\,
\mathbf 1\{M \le \theta - \delta\}$ and

$$\mathbb{E}_\theta[L_\Delta^2] = \left(\frac{\theta}{\theta-\delta}\right)^{2n}\left(\frac{\theta-\delta}{\theta}\right)^{n} = \left(\frac{\theta}{\theta-\delta}\right)^{n}, \qquad \operatorname{Var}_\theta(W) \ge \sup_{0<\delta<\theta}\frac{\delta^2}{(\theta/(\theta-\delta))^n - 1}$$

Put $\delta = c\,\theta/n$. For large $n$ the ratio approaches
$(\theta^2/n^2)\,c^2/(e^c - 1)$, which is largest at $c \approx 1.594$, with
value about $0.648$. So every unbiased estimator of $\theta$ has variance at
least about $0.648\,\theta^2/n^2$, while $\frac{n+1}{n}M$ achieves
$\theta^2/(n(n+2)) \approx \theta^2/n^2$. At $n = 10$ and $\theta = 1$ the
bound is $0.00559$ against the UMVUE's $0.00833$. The core tier said the
irregular model escapes the $1/n$ barrier; Chapman-Robbins shows it meets a
$1/n^2$ barrier instead, and that the maximum-based estimator is within a
constant factor of it.

**The price of a nuisance parameter.** With $\theta \in \mathbb{R}^k$, score
vector $U$, and information matrix $I_n(\theta) = \operatorname{Var}(U)$, apply
Cauchy-Schwarz to $W$ and the scalar $a^\top U$ for every $a$, and maximise
over $a$. The maximiser is $a = I_n^{-1}\nabla\tau$, and the result is

$$\operatorname{Var}_\theta(W) \ge \nabla\tau(\theta)^\top I_n(\theta)^{-1}\,\nabla\tau(\theta)$$

For $\tau(\theta) = \theta_1$ this is $[I_n^{-1}]_{11}$, which by the Schur
complement is at least $1/[I_n]_{11}$, the bound you would get if the other
parameters were known. Equality holds when the score for $\theta_1$ is
uncorrelated with the others, as for $\mu$ and $\sigma^2$ in the normal. For
the gamma family with shape $\alpha$ and scale $\beta$, the per-observation
information is

$$I(\alpha, \beta) = \begin{bmatrix} \psi'(\alpha) & 1/\beta \\ 1/\beta & \alpha/\beta^2 \end{bmatrix}, \qquad [I^{-1}]_{11} = \frac{\alpha}{\alpha\psi'(\alpha) - 1}$$

where $\psi'$ is the trigamma function. At $\alpha = 2$, $\psi'(2) =
\pi^2/6 - 1 \approx 0.645$, so the bound for the shape is about $1.55/n$ with
the scale known and about $6.90/n$ with it unknown: not knowing the scale
multiplies the best achievable variance for the shape by about 4.45.

**Rao-Blackwell without unbiasedness.** The variance inequality is the
quadratic case of a more general fact. If the loss $L(\theta, d)$ is convex
in the decision $d$ for each $\theta$, conditional Jensen gives
$L(\theta, \mathbb{E}[W \mid T]) \le \mathbb{E}[L(\theta, W) \mid T]$, and taking
expectations shows $\mathbb{E}[W \mid T]$ has risk no larger than $W$ for every
$\theta$, biased or not. Strict convexity makes the inequality strict unless
$W$ is already a function of $T$. For a non-convex loss, such as a bounded
loss that caps the penalty for large errors, the argument fails, and
averaging over the conditional law can increase the risk.

## Birnbaum's theorem: sufficiency, conditionality, and likelihood

The core tier stated the likelihood principle and its tension with
frequentist practice. Birnbaum showed in 1962 that the principle follows
from two others that most frequentists accept. Write $\operatorname{Ev}(E, x)$
for the evidential meaning of outcome $x$ in experiment $E$, whatever that
is, and work with discrete experiments.

- **Sufficiency principle.** If $T$ is sufficient in $E$ and
  $T(x) = T(y)$, then $\operatorname{Ev}(E, x) = \operatorname{Ev}(E, y)$.
- **Conditionality principle.** If $E^*$ first picks $J \in \{1, 2\}$ by a
  fair coin, independent of $\theta$, and then runs $E_J$, then
  $\operatorname{Ev}(E^*, (j, x_j)) = \operatorname{Ev}(E_j, x_j)$. An experiment
  you could have run, and did not, is irrelevant.

**Theorem (Birnbaum).** Together these imply the likelihood principle: if
$f_1(x_1;\theta) = c\,f_2(x_2;\theta)$ for all $\theta$ with $c > 0$, then
$\operatorname{Ev}(E_1, x_1) = \operatorname{Ev}(E_2, x_2)$.

*Proof.* Form the mixture $E^*$. Define $T(j, x) = (1, x_1)$ if
$(j, x) = (2, x_2)$, and $T(j, x) = (j, x)$ otherwise. Given $T = (1, x_1)$,
the outcome is $(1, x_1)$ with probability
$\tfrac12 f_1(x_1;\theta) / \big(\tfrac12 f_1(x_1;\theta) + \tfrac12 f_2(x_2;\theta)\big) = c/(c+1)$,
free of $\theta$, and given any other value of $T$ the outcome is determined.
So $T$ is sufficient, and the sufficiency principle gives
$\operatorname{Ev}(E^*, (1, x_1)) = \operatorname{Ev}(E^*, (2, x_2))$.
Conditionality turns each side into $\operatorname{Ev}(E_j, x_j)$. $\square$

The proof is four lines, and its conclusion is unwelcome to anyone who uses
p-values, since the stopping-rule example in the core tier then says two
designs with proportional likelihoods must give the same evidence. Whether
the argument is sound has been disputed ever since. [Mayo (2014)](https://doi.org/10.1214/13-STS457)
argues that the two principles, stated carefully, do not combine the way the
proof needs. The conditionality principle is also the precise form of the
idea behind relevant subsets in
[Confidence intervals](/book/16-confidence-intervals): conditioning on an
ancillary that tells you which experiment you effectively ran.

## Further reading

- [Halmos and Savage (1949)](https://doi.org/10.1214/aoms/1177730032). The
  original paper behind the first section: the mixture $P^*$, and sufficiency
  for dominated families in full generality.
- [MIT 18.655, lecture notes 6](https://ocw.mit.edu/courses/18-655-mathematical-statistics-spring-2016/resources/mit18_655s16_lecnote6).
  Kempthorne's graduate notes on sufficiency, completeness, and ancillarity,
  with the examples laid out in the order of Bickel and Doksum.
- [CMU 36-705, lecture notes 12](https://www.stat.cmu.edu/~larry/=stat705/Lecture12a.pdf).
  Exponential families, natural parameter spaces, and the rank condition
  that completeness needs.
- [Le Cam (1964), Sufficiency and approximate sufficiency](https://doi.org/10.1214/aoms/1177700372).
  The paper that turns sufficiency into a quantitative comparison between
  experiments. It is the bridge from this tier to the research tier.
