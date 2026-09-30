---
tier: undergrad
minutes: 24
sources:
  - title: "Wasserman, All of Statistics, chapter 2 (random variables)"
    url: "https://www.stat.cmu.edu/~larry/all-of-statistics/"
  - title: "Blitzstein and Hwang, Introduction to Probability, chapters 3, 5, and 8 (free online edition)"
    url: "http://probabilitybook.net"
  - title: "Devroye, Non-Uniform Random Variate Generation, chapter 2 (inversion method)"
    url: "http://luc.devroye.org/rnbookindex.html"
  - title: "MIT 18.05 Introduction to Probability and Statistics (Spring 2022), reading 5b: continuous random variables"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class05-prep-b_pdf/"
---

## Every property of a distribution function, proved

The core tier stated the properties of $F(x) = P(X \le x)$ and proved
monotonicity. The rest follow from one tool from
[Probability as a measure](/book/05-probability-as-measure): continuity of
probability. If events $A_1 \subseteq A_2 \subseteq \cdots$ increase to
$A = \bigcup_n A_n$, then $P(A_n) \to P(A)$. If events
$B_1 \supseteq B_2 \supseteq \cdots$ decrease to $B = \bigcap_n B_n$, then
$P(B_n) \to P(B)$.

**Right-continuity.** Because $F$ is non-decreasing, it is enough to check
one sequence approaching $x$ from the right. Take $x_n = x + 1/n$. The
events $B_n = \{X \le x + 1/n\}$ decrease, and their intersection is
$\{X \le x\}$, because an outcome with $X \le x + 1/n$ for every $n$ has
$X \le x$. Continuity from above gives $F(x + 1/n) \to F(x)$.

**Limits at the ends.** The events $\{X \le -n\}$ decrease to the empty
set, because no real number is below every $-n$. So $F(-n) \to 0$. The
events $\{X \le n\}$ increase to the whole sample space, because every
real number is below some $n$. So $F(n) \to 1$. Here the fact that $X$
takes real values, never $\pm\infty$, is doing the work.

**Left limits and the size of a jump.** The events $\{X \le x - 1/n\}$
increase, and their union is $\{X < x\}$, not $\{X \le x\}$. The point $x$
itself is never included. Continuity from below gives

$$F(x^-) = \lim_{n \to \infty} F(x - 1/n) = P(X < x), \qquad P(X = x) = F(x) - F(x^-)$$

This is the asymmetry behind the convention. $F$ is defined with $\le$, so
approaching from the right keeps the point and approaching from the left
loses it. A book that defined $F$ with $<$ would get a left-continuous
function instead.

**At most countably many jumps.** Fix $n$. Jumps of size greater than $1/n$
are disjoint pieces of total probability at most 1, so there are fewer than
$n$ of them. Every jump has size greater than $1/n$ for some $n$, so the set
of jumps is a countable union of finite sets, which is countable. This fact
is used in [Large samples](/book/12-large-samples), where convergence in
distribution is asked of $F$ only at its continuity points. Those points
are everything except a countable set.

With left limits available, every interval probability comes from $F$. The
endpoints matter only through jumps:

$$P(a < X \le b) = F(b) - F(a), \qquad P(a \le X \le b) = F(b) - F(a^-)$$

$$P(a < X < b) = F(b^-) - F(a), \qquad P(X > a) = 1 - F(a)$$

For a continuous $F$, all four interval formulas agree, which is why
continuous problems never ask you to track endpoints.

## Building a random variable from any distribution function

The core tier said that any function with the three properties is the
distribution function of some random variable, and pointed to the book for
the argument. Here is a complete proof. It is constructive, and the
construction is the sampling algorithm that most software uses.

Let $F$ be non-decreasing and right-continuous with limits 0 and 1. For
$0 < u < 1$, define the **generalised inverse**, or quantile function,

$$F^{-1}(u) = \inf\{x : F(x) \ge u\}$$

The set is non-empty because $F(x) \to 1 > u$, and bounded below because
$F(x) \to 0 < u$, so the infimum is a real number. When $F$ is continuous
and strictly increasing, this agrees with the ordinary inverse. When $F$
has a jump, $F^{-1}$ is flat across the range of $u$ the jump covers. When
$F$ has a flat stretch, $F^{-1}$ jumps over it.

**Lemma.** For every $u$ in $(0, 1)$ and every real $x$,
$F^{-1}(u) \le x$ if and only if $u \le F(x)$.

*Proof.* If $u \le F(x)$, then $x$ belongs to the set whose infimum defines
$F^{-1}(u)$, so $F^{-1}(u) \le x$. Conversely, suppose
$F^{-1}(u) \le x$. By the definition of an infimum there are points $x_n$
in the set, with $F(x_n) \ge u$, decreasing to $F^{-1}(u)$. Right-continuity
gives $F(F^{-1}(u)) = \lim F(x_n) \ge u$. Monotonicity gives
$F(x) \ge F(F^{-1}(u)) \ge u$. $\square$

**Theorem.** If $U \sim \text{Uniform}(0, 1)$, then $X = F^{-1}(U)$ has
distribution function $F$.

*Proof.* By the lemma, the events $\{F^{-1}(U) \le x\}$ and
$\{U \le F(x)\}$ are the same event. So
$P(X \le x) = P(U \le F(x)) = F(x)$. $\square$

Right-continuity was used exactly once, in the lemma. That is not an
accident. A function that failed it would have no random variable behind
it, because every genuine distribution function is right-continuous.

The same lemma extends the probability integral transform past the core
tier's assumption that $F$ is strictly increasing. Suppose only that $F$ is
continuous. Applying the lemma with $x = X$, the events $\{F(X) \ge u\}$ and
$\{X \ge F^{-1}(u)\}$ coincide. Continuity of $F$ gives
$F(F^{-1}(u)) = u$, since $F$ takes every value in $(0, 1)$, and it gives
$P(X \ge c) = 1 - F(c)$ for every $c$, since no point carries mass. So

$$P(F(X) \ge u) = 1 - F(F^{-1}(u)) = 1 - u$$

and $F(X)$ is Uniform(0, 1). Flat stretches of $F$ do no harm, because $X$
lands in them with probability zero. Jumps are fatal: for a fair die,
$F(X)$ takes only the six values $1/6, 2/6, \dots, 1$.

## Transformations in full, including many-to-one maps

The core tier gave the change-of-variables formula for monotone $g$. Here
is where it comes from, and what to do when $g$ is not monotone.

**Increasing $g$.** Let $g$ be differentiable and strictly increasing on
the range of $X$, with inverse $h = g^{-1}$. Then $g(X) \le y$ exactly when
$X \le h(y)$, so $F_Y(y) = F_X(h(y))$. Differentiating by the chain rule
gives $f_Y(y) = f_X(h(y))\,h'(y)$.

**Decreasing $g$.** Here $g(X) \le y$ exactly when $X \ge h(y)$, so
$F_Y(y) = 1 - F_X(h(y))$ for continuous $X$, and
$f_Y(y) = -f_X(h(y))\,h'(y)$. Here $h' < 0$, so the minus sign makes the
density positive. Both cases together give
$f_Y(y) = f_X(h(y))\,|h'(y)|$.

The absolute value has a physical reading. Probability in a thin strip is
conserved: $f_Y(y)\,|dy| = f_X(x)\,|dx|$. Where $g$ stretches the line,
$|dx/dy|$ is small and the density thins out. Where $g$ compresses the
line, the density piles up.

**Two standard cases.** For a location-scale map $Y = a + bX$ with
$b \ne 0$, $h(y) = (y - a)/b$ and

$$f_Y(y) = \frac{1}{|b|}\, f_X\!\left(\frac{y - a}{b}\right)$$

This one formula generates every normal density from $\phi$, and every
member of any location-scale family from its standard member. For
$Y = e^X$ with $X \sim N(\mu, \sigma^2)$, $h(y) = \ln y$ and
$h'(y) = 1/y$, so

$$f_Y(y) = \frac{1}{\sigma y}\,\phi\!\left(\frac{\ln y - \mu}{\sigma}\right), \qquad y > 0$$

which is the lognormal density. The factor $1/y$ is the stretch of the
exponential map, and it is what makes the lognormal skewed even though the
normal is symmetric.

**Many-to-one maps.** Let $Z \sim N(0, 1)$ and $Y = Z^2$. Two values of
$z$, $\pm\sqrt{y}$, map to each $y > 0$, so the formula cannot be applied
once. Go back to the cdf method:

$$F_Y(y) = P(-\sqrt{y} \le Z \le \sqrt{y}) = \Phi(\sqrt{y}) - \Phi(-\sqrt{y})$$

Differentiating, each branch contributes its own term:

$$f_Y(y) = \frac{\phi(\sqrt{y}) + \phi(-\sqrt{y})}{2\sqrt{y}} = \frac{1}{\sqrt{2\pi y}}\,e^{-y/2}, \qquad y > 0$$

This is the chi-square distribution with one degree of freedom, which
[Sampling distributions](/book/11-sampling-distributions) builds on. The
general rule for piecewise monotone $g$ is a sum over the branches,
$f_Y(y) = \sum_{x : g(x) = y} f_X(x)/|g'(x)|$. The density blows up at
$y = 0$ because $g'(0) = 0$: the map flattens out there, and a flat map
squeezes a whole neighbourhood of $z$ values into a tiny range of $y$.

**Discrete transformations** need no calculus. If $X$ is discrete, then
$p_Y(y) = \sum_{x : g(x) = y} p_X(x)$. The gap between two dice, in the
school tier's "Going deeper" section, is this rule applied to the 36
pairs.

## Extended examples: censored lifetimes and the weakest link

Both examples in this section are about a minimum, and the second shows
where independence enters a calculation that looks as if it needs none.

### Censoring, a second mixed distribution

The core tier's rainfall example put an atom at zero. A second common
source of mixed distributions is **censoring**, where the measuring process
stops before the quantity has finished.

A factory tests bulb lifetimes. Suppose a bulb's lifetime $T$ in hours is
exponential with rate $\lambda = 1/1000$, so $P(T > t) = e^{-t/1000}$. The
test rig switches off after $c = 1500$ hours, so the recorded value is
$Y = \min(T, c)$. The recorded value can never exceed 1500, and it equals
1500 for every bulb that outlived the test.

The distribution function of $Y$ follows from its definition:

$$F_Y(y) = \begin{cases} 0 & y < 0 \\ 1 - e^{-y/1000} & 0 \le y < 1500 \\ 1 & y \ge 1500 \end{cases}$$

Below 1500 it rises smoothly with slope $e^{-y/1000}/1000$. At 1500 it
jumps by $P(T \ge 1500) = e^{-1.5} \approx 0.223$. About 22 per cent of the
recorded values sit exactly on 1500, an atom, while the rest are spread
continuously.

Two mistakes follow from ignoring the atom. The first is to fit a density
to all the recorded values as if they were lifetimes. The spike at 1500 is
then read as a real peak in lifetimes, when it is an artefact of the test.
The second is to average the recorded values and call the result the mean
lifetime. That average estimates $\mathbb{E}[\min(T, c)]$, which is about
777 hours, rather than $\mathbb{E}[T] = 1000$ hours. The tail-sum formula in the deeper sections of
[Expectation and moments](/book/08-expectation-and-moments) gives the
777. Survival analysis exists because censored data needs its own
likelihood, one with a density term for observed failures and a
survival-probability term for censored ones.

### Maxima, minima, and the weakest link

Many practical questions are about the largest or smallest of several
random quantities. The flood a dam must survive is the largest of a year's
daily river levels. The first failure in a machine is the smallest of its
components' lifetimes. The cdf method handles both in one line each, and
the calculation shows exactly where independence enters.

Let $X_1, \dots, X_n$ be independent, each with distribution function $F$.
The maximum $M$ is at most $x$ exactly when every $X_i$ is at most $x$. The
minimum $m$ exceeds $x$ exactly when every $X_i$ exceeds $x$. Independence
turns each "every" into a product:

$$F_M(x) = F(x)^n, \qquad P(m > x) = \bigl(1 - F(x)\bigr)^n$$

The larger face of two dice, worked in the school tier's "Going deeper"
section, is the first formula with $n = 2$ and $F(k) = k/6$.

**A storage array.** A server holds $n = 20$ disks. Each disk's lifetime,
in years, is exponential with mean 5, so $P(X_i > t) = e^{-t/5}$. The time
to the first disk failure is the minimum, with

$$P(m > t) = \left(e^{-t/5}\right)^{20} = e^{-4t}$$

So $m$ is itself exponential, with rate 4 per year and mean $1/4$ year,
about three months. The chance of getting through the first year with no
disk failure is $e^{-4} \approx 0.018$. A disk that lasts five years on
average gives an array that almost certainly needs a repair in its first
year, which is why storage arrays are built with spare disks.

**The largest of several uniforms.** Let the $X_i$ be Uniform(0, 1). Then
$F_M(x) = x^n$ on $[0, 1]$ and, by differentiation,
$f_M(x) = n x^{n-1}$. With $n = 20$, the chance that the maximum exceeds
0.95 is $1 - 0.95^{20} \approx 1 - 0.358 = 0.642$. The maximum crowds up
against the right end of the range as $n$ grows. That is the reason the
largest observation is a good estimator of the upper end $\theta$ of a
Uniform(0, $\theta$) population, a fact
[What makes an estimator good](/book/13-what-makes-an-estimator-good)
returns to.

**Where independence fails.** Suppose instead that each disk can fail in
two ways: from its own fault, at rate 0.1 per year, or from a failure of
the power supply all 20 disks share, also at rate 0.1 per year. Each
disk's lifetime is then exponential with rate 0.2, mean 5, exactly as
before. But the array survives the first year only if none of the 20 own
faults occurs, total rate 2.0, and the supply does not fail, rate 0.1, so

$$P(m > 1) = e^{-2.0} \times e^{-0.1} = e^{-2.1} \approx 0.122$$

That is about 6.7 times the independent answer of 0.018. At the extreme,
suppose the disks' lifetimes are equal, $X_1 = \cdots = X_{20}$, each
still exponential with mean 5. The minimum is then a single exponential
with mean 5, and the chance of a failure-free first year is
$e^{-0.2} \approx 0.82$, a factor of $e^{3.8} \approx 45$ above the
independent answer. That comonotone case is the upper limit for any
dependence. In all three scenarios every individual distribution is the
same. Only the dependence changed. The product formula needs
independence, and the marginal distributions alone cannot tell you
whether you have it.

## Computing with distribution functions

The quantile construction of the second section works for discrete
distributions too, and it takes three lines. The following code samples
the sum of two dice by finding, for each uniform draw $u$, the smallest
value $x$ with $F(x) \ge u$:

```python
import numpy as np

rng = np.random.default_rng(seed=1)
values = np.arange(2, 13)                       # sums of two dice
pmf = np.array([1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1]) / 36
cdf = np.cumsum(pmf)

u = rng.uniform(size=100_000)
draws = values[np.searchsorted(cdf, u)]          # smallest x with F(x) >= u

freq = np.bincount(draws, minlength=13)[2:] / draws.size
print(np.round(freq[:6], 4))                     # compare with pmf[:6]
print(np.round(pmf[:6], 4))
```

The first six empirical frequencies come out as 0.0276, 0.0557, 0.0834,
0.111, 0.1402, and 0.1653, against the exact 0.0278, 0.0556, 0.0833,
0.1111, 0.1389, and 0.1667. The function `np.searchsorted` is the
generalised inverse: with its default `side="left"`, it returns the first
index where `cdf` is at least `u`.

The next block checks the extended probability integral transform. It
applies each distribution's own cdf to a sample from it, then asks a
Kolmogorov-Smirnov test whether the result looks uniform:

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(seed=2)
gamma = stats.gamma(a=2.0)
poisson = stats.poisson(mu=3.0)

u_cont = gamma.cdf(gamma.rvs(size=5000, random_state=rng))
u_disc = poisson.cdf(poisson.rvs(size=5000, random_state=rng))

print(stats.kstest(u_cont, "uniform").pvalue)    # large: looks uniform
print(stats.kstest(u_disc, "uniform").pvalue)    # tiny: not uniform
print(np.unique(u_disc)[:4])                     # only a few values occur
```

The gamma sample gives a p-value of about 0.58, consistent with
uniformity. The Poisson sample gives a p-value below $10^{-200}$, and its
transformed values sit on a handful of points, starting 0.0498, 0.199,
0.423, and 0.647. Those are $F(0), F(1), F(2), F(3)$ for Poisson(3). The
transform needs continuity, and a jump in $F$ breaks it exactly as the
proof predicts.

In `scipy.stats`, the methods map onto this chapter's objects directly.
The following list gives the correspondence:

- `pmf` and `pdf` are $p$ and $f$.
- `cdf` is $F$, and `sf` is $1 - F$, computed without cancellation error
  in the far tail.
- `ppf`, the "percent point function", is the generalised inverse
  $F^{-1}$.
- `rvs` draws samples. Many families use a specialised generator, and the
  generic fallback applies `ppf` to uniform draws, which is the inversion
  proved in the second section.

## How this chapter feeds the rest of the book

The objects built here reappear under other names, so it helps to see the
thread in advance.

The quantile function $F^{-1}$ returns as the critical values
$z_\alpha, t_{n,\alpha}, \chi^2_{k,\alpha}$ of
[Confidence intervals](/book/16-confidence-intervals) and
[Hypothesis tests](/book/18-hypothesis-tests): $z_\alpha$ is
$\Phi^{-1}(1 - \alpha)$. The empirical distribution function, the
staircase with a jump of $1/n$ at each observation, is the
exam-percentile staircase from the school tier's "Going deeper" section,
written for a sample. The bootstrap in
[Resampling and rank methods](/book/24-resampling-and-rank-methods)
samples from it, using exactly the discrete inversion in the preceding
code.

The change-of-variables formula becomes the Jacobian formula of
[Several variables at once](/book/10-several-variables-at-once), where
$|h'(y)|$ is replaced by the absolute determinant of a matrix of partial
derivatives. The two-branch sum for $Z^2$ becomes the reason a sum of
squared normals is chi-square.

Right-continuity and the countability of jumps are what make convergence
in distribution in [Large samples](/book/12-large-samples) a sensible
definition. Convergence is required at continuity points because at a
jump the limit can legitimately disagree. The sequence of constants
$X_n = 1/n$ converges to 0 in every reasonable sense, yet
$F_n(0) = 0$ for every $n$ while $F(0) = 1$.

## Further reading

- [Wasserman, *All of Statistics*](https://www.stat.cmu.edu/~larry/all-of-statistics/),
  chapter 2. A compact treatment of cdfs, quantile functions, and
  transformations, with exercises at the level of this tier.
- [Blitzstein and Hwang, *Introduction to Probability*](http://probabilitybook.net),
  chapters 5 and 8. Chapter 5 gives the universality of the uniform (the
  quantile construction) with many examples, and chapter 8 covers
  transformations and the Jacobian.
- [Devroye, *Non-Uniform Random Variate Generation*](http://luc.devroye.org/rnbookindex.html),
  chapter 2. The standard reference on the inversion method and its
  alternatives, freely available from the author, with a careful treatment
  of discrete inversion.
- [MIT 18.05, reading 5b: continuous random variables](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class05-prep-b_pdf/).
  Short and computational, useful for practising cdf-method calculations.
