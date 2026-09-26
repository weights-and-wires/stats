---
tier: postgrad
minutes: 18
sources:
  - "Casella & Berger §5.2, §5.4"
  - "Marden §2.2, §2.6"
questions:
  - q: "Compute the influence function of the mean and explain why it is unbounded."
    a: "Write $T(F) = \\int y\\,dF(y)$. Contaminating $F$ with a point mass at $x$ gives $T((1-\\epsilon)F + \\epsilon\\delta_x) = (1-\\epsilon)\\mu + \\epsilon x$, which is linear in $\\epsilon$, so the Gateaux derivative at $\\epsilon = 0$ is $IF(x; T, F) = x - \\mu$. This grows without bound as $x \\to \\infty$, meaning a single contaminating observation, placed far enough out, can move the mean by an arbitrarily large amount. Unboundedness of the influence function is the formal statement of the mean's fragility."
  - q: "Give the influence function of the median and explain why it is bounded."
    a: "For $F$ with density $f$ continuous and positive at the median $\\theta$, $IF(x; \\text{median}, F) = \\operatorname{sign}(x - \\theta) / (2f(\\theta))$. Its magnitude never exceeds $1/(2f(\\theta))$, a constant that does not depend on how far $x$ is from $\\theta$: moving a contaminating point from immediately past $\\theta$ to infinity changes its effect on the median hardly at all, because the median only uses the position of a point relative to the centre, not its distance from it. This is exactly what a bounded influence function means."
  - q: "State the asymptotic distribution of a sample quantile and explain why a flat density makes estimation hard."
    a: "For the $p$th population quantile $\\xi_p = F^{-1}(p)$ with $F$ differentiable and $f(\\xi_p) > 0$, $\\sqrt{n}(\\hat\\xi_p - \\xi_p) \\xrightarrow{d} N(0, p(1-p)/f(\\xi_p)^2)$. When $f(\\xi_p)$ is small, meaning the density is flat near the quantile, a wide range of $x$ values all have nearly the same fraction of the distribution below them, so many different values are nearly equally good candidates for $\\xi_p$ and the estimator's variance, scaled by $1/f(\\xi_p)^2$, is large. A sharply peaked density near $\\xi_p$ pins the quantile down precisely; a flat one leaves it loosely determined."
  - q: "Give the general definition of the finite-sample breakdown point and explain why no translation-equivariant estimator can exceed $1/2$."
    a: "For an estimator $T_n$ and sample $x = (x_1,\\dots,x_n)$, the breakdown point is the smallest fraction $m/n$ of the data points that can be replaced by arbitrary values so that $T_n$ applied to the corrupted sample can be made to leave every bounded set. If more than half the data is corrupted, the adversary can construct a corrupted sample that looks, from the statistician's point of view, exactly like an uncorrupted sample with the roles of 'good' and 'bad' points reversed and shifted arbitrarily far away; a translation-equivariant estimator cannot tell which half is real, so it cannot be kept bounded. This symmetry argument caps the breakdown point of any such estimator at $1/2$."
---

The undergraduate tier stated that the sample mean and the sample median
estimate their population counterparts, that $S^2$ needs a divisor of
$n - 1$, and that the mean's breakdown point is $0$ against the median's
$1/2$, all as separate facts about separate formulas. What is missing is a
single object that generates every summary statistic in this chapter as one
instance of the same construction, and a single derivative that explains,
rather than merely asserts, why some summaries resist contamination and
others do not.

## What you already know

- A random sample is $X_1, \dots, X_n$ i.i.d. from a distribution $F$, and a
  statistic is a measurable function of the sample.
- $\mathbb{E}[S^2] = \sigma^2$ where $S^2$ divides the sum of squared
  deviations by $n - 1$.
- The breakdown points of the mean and median are $0$ and $1/2$
  respectively, stated without a general definition.
- $\hat F_n(x) = n^{-1}\sum_i \mathbf{1}\{X_i \le x\}$ estimates $F(x)$
  pointwise, with $\mathbb{E}[\hat F_n(x)] = F(x)$.
- Chebyshev's inequality bounds tail probability using only the variance.

## The empirical measure and the plug-in principle

Every observation $X_i$ induces a point mass $\delta_{X_i}$, and the
**empirical measure**

$$\mathbb{P}_n = \frac{1}{n}\sum_{i=1}^{n}\delta_{X_i}$$

is a genuine probability measure that puts mass $1/n$ on each observed
point. It is an unbiased estimator of $P$ in the strongest sense available:
for any measurable set $A$, $\mathbb{P}_n(A)$ is an average of $n$ i.i.d.
Bernoulli$(P(A))$ indicators, so $\mathbb{E}[\mathbb{P}_n(A)] = P(A)$
exactly, for every $A$ at once. $\hat F_n$ from the undergraduate tier is the
special case $A = (-\infty, x]$.

Every summary statistic considered so far is now a single kind of object.
Define a **statistical functional** $T$, a map from distributions to numbers
or vectors: $T(F) = \int x\,dF(x)$ for the mean, $T(F) = F^{-1}(1/2)$ for the
median, $T(F) = \int(x - T_1(F))^2\,dF(x)$ for the variance, where $T_1$ is
the mean functional. The **plug-in principle** produces a statistic from any
such functional by evaluating it at the empirical measure instead of the
true one:

$$\text{sample statistic} = T(\mathbb{P}_n)$$

$T(\mathbb{P}_n) = n^{-1}\sum_i X_i$ recovers $\bar X$, and $T(\mathbb{P}_n)$
for the median functional recovers the sample median, since the empirical
distribution's own middle value is exactly the order statistic you would
call the sample median. Every summary in this chapter, and every estimator
in the rest of this book, is $T(\mathbb{P}_n)$ for some choice of $T$.

**Glivenko-Cantelli theorem.** For i.i.d. real-valued $X_1, X_2, \dots$ with
distribution $F$,

$$\sup_{x \in \mathbb{R}} |\hat F_n(x) - F(x)| \xrightarrow{\text{a.s.}} 0$$

The plug-in principle is only as trustworthy as $\mathbb{P}_n$'s resemblance
to $P$, and this theorem is the reason that resemblance can be trusted: the
whole distribution function, not only its value at one point, is estimated
uniformly well, and the result needs no moment condition beyond $F$ being a
distribution function on $\mathbb{R}$. It is sometimes called the
fundamental theorem of statistics for exactly that reason.

## The influence function

Trustworthy convergence as $n \to \infty$ says nothing about how a
functional responds to one bad observation at finite $n$. The **influence
function** answers that question by measuring the effect of an
infinitesimal contamination.

For a functional $T$ and distribution $F$, contaminate $F$ with a point mass
at $x$: $F_{\epsilon, x} = (1 - \epsilon)F + \epsilon\delta_x$. The influence
function is the Gateaux derivative of $T$ at $F$ in the direction of that
contamination:

$$IF(x; T, F) = \lim_{\epsilon \to 0^+} \frac{T(F_{\epsilon,x}) - T(F)}{\epsilon}$$

**The mean.** With $T(F) = \int y\,dF(y)$,
$T(F_{\epsilon,x}) = (1-\epsilon)\mu + \epsilon x$ exactly, linear in $\epsilon$, so

$$IF(x; \text{mean}, F) = x - \mu$$

This is unbounded in $x$. An infinitesimal amount of contamination placed
far enough out moves the mean by an arbitrarily large amount, which is the
precise, formal content behind the undergraduate tier's claim that the mean
has breakdown point $0$.

**The median.** For $F$ with a density $f$ continuous and strictly positive
at the median $\theta = F^{-1}(1/2)$,

$$IF(x; \text{median}, F) = \frac{\operatorname{sign}(x - \theta)}{2f(\theta)}$$

The derivation differentiates the implicit equation $F_{\epsilon,x}(T(F_{\epsilon,x})) =
1/2$ with respect to $\epsilon$ at $\epsilon = 0$, using the chain rule and
solving for $T'(0)$. The result is bounded by $1/(2f(\theta))$ for every
$x$: whether the contaminating point sits immediately past $\theta$ or arbitrarily
far away, its effect on the median is capped. **A bounded influence function
is the formal content of robustness**, and the contrast with the mean's
unbounded one is the precise version of the empirical fact that the sample
median barely moved when a single reading-challenge participant read 97
pages.

## M-estimators and Huber's loss

Both the mean and the median are special cases of a broader family. An
**M-estimator** solves

$$\hat\theta = \operatorname*{arg\,min}_\theta \sum_{i=1}^{n} \rho(X_i - \theta)$$

for a chosen loss $\rho$, equivalently solving $\sum_i \psi(X_i - \hat\theta)
= 0$ for $\psi = \rho'$. Taking $\rho(u) = u^2/2$ gives $\psi(u) = u$ and
recovers the mean; taking $\rho(u) = |u|$ gives $\psi(u) =
\operatorname{sign}(u)$ and recovers the median.

**Huber's loss** interpolates between them with a tuning constant $k$:

$$\rho_k(u) = \begin{cases} u^2/2 & |u| \le k \\ k|u| - k^2/2 & |u| > k \end{cases}$$

giving $\psi_k(u) = \max(-k, \min(k, u))$, which is quadratic, and hence
mean-like, near the centre, and linear with a capped slope, hence
median-like, in the tails. Because $\psi_k$ is bounded by $k$ for every $u$,
the resulting estimator has a bounded influence function for any finite $k$.
As $k \to \infty$ it recovers the mean's efficiency and its unbounded
influence; as $k \to 0$ it recovers the median's robustness at the cost of
efficiency under a well-behaved population. The tuning constant is a dial
between the two failure modes, not a way to avoid the trade-off.

## Asymptotic normality of sample quantiles

For $F$ differentiable at $\xi_p = F^{-1}(p)$ with $f(\xi_p) > 0$, the sample
quantile $\hat\xi_p$ satisfies

$$\sqrt{n}\left(\hat\xi_p - \xi_p\right) \xrightarrow{d} N\left(0, \frac{p(1-p)}{f(\xi_p)^2}\right)$$

The proof idea inverts the Bahadur representation, which links the order
statistic to the more tractable empirical distribution function
$\hat F_n(\xi_p)$; the binomial variance $p(1-p)$ comes directly from
$\hat F_n(\xi_p)$ being an average of Bernoulli indicators, and the
$1/f(\xi_p)^2$ factor converts fluctuation in that indicator average into
fluctuation in position along the $x$-axis, via the local slope of $F$.

That factor is the entire content of "a flat density makes a quantile hard
to estimate". Where $f(\xi_p)$ is small, a broad interval of $x$ values all
have nearly the same fraction of the population below them, so the sample
cannot pin down which of those $x$ values is the true quantile, and the
asymptotic variance $p(1-p)/f(\xi_p)^2$ grows correspondingly. Contrast this
with $\operatorname{Var}(\bar X) = \sigma^2/n$, which depends on the
population's overall spread and not on the local shape of $F$ at any single
point. Means and quantiles fail in different places precisely because they
are governed by different local-versus-global properties of $F$.

## Breakdown point, defined properly

For an estimator sequence $T_n$ and an observed sample $x = (x_1,\dots,x_n)$,
let $x'$ range over samples formed by replacing $m$ of the $n$ points with
arbitrary values. The **finite-sample breakdown point** is

$$\epsilon_n^*(T_n, x) = \frac{1}{n}\min\left\{ m : \sup_{x'} \|T_n(x') - T_n(x)\| = \infty \right\}$$

the smallest corrupted fraction that can send the estimator arbitrarily far
away. For the mean, $m = 1$ already achieves this, giving
$\epsilon_n^*(\bar X, x) = 1/n \to 0$. For the median, an adversary
corrupting fewer than half the points cannot prevent at least one genuine
value from sitting on each side of the reported median, which stays
bounded; corrupting a bit more than half lets the adversary place enough
extreme values to overwhelm the genuine data, giving
$\epsilon_n^*(\text{median}, x) \to 1/2$. No translation-equivariant
estimator exceeds $1/2$: past that threshold, an adversary can construct a
corrupted sample indistinguishable, as a dataset, from an uncorrupted sample
with the good and bad points relabelled and shifted arbitrarily, and no
estimator that must commute with shifts can tell the two apart.

## Where the conditions bite

**The median's influence function needs $f(\theta) > 0$.** If the density
vanishes at the median, such as at a flat region or a gap in a mixture
distribution, the influence function's denominator vanishes and the bound
disappears; the elegant $\sqrt{n}$-asymptotic-normality result for quantiles
fails in the same way, since $1/f(\xi_p)^2$ is no longer finite.

**Discrete distributions break quantile asymptotics outright.** If $F$ has a
jump at $\xi_p$, meaning $P(X = \xi_p) > 0$, the sample quantile does not
converge to a normal limit at the $\sqrt{n}$ rate at all; the population
quantile itself may not even be uniquely defined, since a whole interval of
values can satisfy $F(\xi_p^-) \le p \le F(\xi_p)$.

**Huber's tuning constant is not free.** Every value of $k$ trades bounded
influence, hence robustness, against statistical efficiency under a
well-specified, contamination-free model. There is no value of $k$ that
achieves the mean's efficiency and the median's breakdown point
simultaneously; that would contradict the breakdown point bound above.

**Glivenko-Cantelli gives no rate.** The theorem guarantees uniform
convergence but not how fast; a distribution-free rate needs an additional
tool, such as the Dvoretzky-Kiefer-Wolfowitz inequality, and even that
inequality only bounds a probability of a given deviation, not the almost
sure rate itself.

## Stepping up

This tier fixed a single distribution $F$ and asked how a functional $T(F)$
degrades under a small, adversarially placed contamination. Research on
robust estimation asks the harder version of the same question at scale:
what happens when the contamination is not infinitesimal but a fixed
fraction $\epsilon$ of a large, high-dimensional sample, and an adversary
chooses the corrupted points with full knowledge of the estimator you plan
to use. It also asks what happens when you are not permitted to see the raw
data at all, only a private or compressed summary, and how the guarantees
this tier proved for single-pass, in-memory computation change when a
sketch has to answer quantile queries from a stream too large to store.
