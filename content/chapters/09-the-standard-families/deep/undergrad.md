---
tier: undergrad
minutes: 22
sources:
  - title: "MIT OCW 18.05 Introduction to Probability and Statistics, Spring 2022"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/"
  - title: "Berkeley Stat 134 Concepts of Probability (Aldous)"
    url: "https://www.stat.berkeley.edu/~aldous/134/"
  - title: "Blitzstein and Hwang, Introduction to Probability, chapters 4, 5, and 8"
    url: "http://probabilitybook.net"
  - title: "Wasserman, All of Statistics, chapters 2 and 3"
    url: "https://link.springer.com/book/10.1007/978-0-387-21736-9"
---

The core tier built each family from its story and derived most of the
moments. It stated three things without proof: the hypergeometric variance,
the fact that chi-square is a gamma, and the claim that the exponential and
geometric are the only memoryless distributions. This page proves all
three. It then joins the Poisson, exponential, gamma, and beta into one
object, the Poisson process, shows what happens to the Poisson model when
its constant-rate assumption fails, and ends with a computation you can run.

## Moments without summing the pmf

Two tricks remove most of the algebra from moment calculations. The first
writes a count as a sum of indicators. The second writes a mean as a sum of
tail probabilities.

**The hypergeometric variance from indicators.** Draw $n$ items without
replacement from $N$, of which $K$ are successes, and let $I_i = 1$ if draw
$i$ is a success. Write $p = K/N$. By symmetry, every draw has
$P(I_i = 1) = p$, and every pair of distinct draws has

$$P(I_i = 1, I_j = 1) = \frac{K}{N} \cdot \frac{K-1}{N-1}$$

because the second draw sees one fewer success in one fewer item. So

$$\operatorname{Cov}(I_i, I_j) = \frac{K(K-1)}{N(N-1)} - \frac{K^2}{N^2} = -\frac{K(N-K)}{N^2(N-1)} = -\frac{p(1-p)}{N-1}$$

The covariance is negative: a success on one draw makes a success on
another less likely. The variance of $X = \sum_i I_i$ has $n$ variance terms
and $n(n-1)$ covariance terms:

$$\operatorname{Var}(X) = np(1-p) - n(n-1)\frac{p(1-p)}{N-1} = np(1-p)\left(1 - \frac{n-1}{N-1}\right) = np(1-p)\frac{N-n}{N-1}$$

This is the finite population correction the core tier quoted. It equals 1
when $n = 1$, falls to 0 when $n = N$ (drawing everything leaves no
randomness), and tends to 1 when $N$ grows with $n$ fixed, which is why the
binomial approximation works for large populations.

**The geometric mean from its tail.** For any random variable taking values
in $\{1, 2, \dots\}$,

$$\mathbb{E}[X] = \sum_{k=1}^{\infty} k\,P(X = k) = \sum_{k=1}^{\infty} \sum_{j=1}^{k} P(X = k) = \sum_{j=1}^{\infty} P(X \ge j)$$

where the middle step writes $k$ as a sum of $k$ ones and the last swaps the
order of summation, which is allowed because every term is non-negative.
For the geometric, $P(X \ge j) = (1-p)^{j-1}$, since the first $j - 1$ trials
must fail. The mean is $\sum_{j \ge 1} (1-p)^{j-1} = 1/p$, a single
geometric series. For the variance, differentiate the geometric series
$\sum_k q^k = 1/(1-q)$ twice to get $\sum_k k(k-1)q^{k-2} = 2/(1-q)^3$, and
use it with $q = 1-p$:

$$\mathbb{E}[X(X-1)] = p(1-p)\sum_{k} k(k-1)(1-p)^{k-2} = \frac{2(1-p)}{p^2}$$

$$\operatorname{Var}(X) = \mathbb{E}[X(X-1)] + \mathbb{E}[X] - \mathbb{E}[X]^2 = \frac{2(1-p)}{p^2} + \frac1p - \frac1{p^2} = \frac{1-p}{p^2}$$

## The Gaussian integral, and why chi-square is a gamma

The normal density carries a constant $1/\sqrt{2\pi}$, and nothing in the
core tier explained where the $\pi$ comes from. Write
$I = \int_{-\infty}^{\infty} e^{-x^2/2}\,dx$. There is no antiderivative in
elementary functions, so square it instead and switch to polar coordinates,
where $dx\,dy = r\,dr\,d\theta$:

$$I^2 = \int\!\!\int e^{-(x^2+y^2)/2}\,dx\,dy = \int_0^{2\pi}\!\!\int_0^\infty e^{-r^2/2}\,r\,dr\,d\theta = 2\pi \left[-e^{-r^2/2}\right]_0^\infty = 2\pi$$

So $I = \sqrt{2\pi}$, and the $\pi$ is the circumference of the circle the
polar substitution sweeps out. The same integral gives
$\Gamma(\tfrac12) = \int_0^\infty t^{-1/2}e^{-t}\,dt$. Substitute
$t = x^2/2$, so $dt = x\,dx$ and $t^{-1/2} = \sqrt2/x$:

$$\Gamma(\tfrac12) = \sqrt2\int_0^\infty e^{-x^2/2}\,dx = \sqrt2 \cdot \frac{\sqrt{2\pi}}{2} = \sqrt\pi$$

The core tier deferred the proof that $\chi^2_k = \text{Gamma}(k/2, 1/2)$.
For a single square, the one-variable cdf method of [random
variables](/book/07-random-variables) is already enough: with
$Z \sim N(0,1)$, $P(Z^2 \le y) = 2\Phi(\sqrt y) - 1$, and the chain rule
gives

$$f_{Z^2}(y) = \frac{1}{\sqrt{2\pi}}\,y^{-1/2}e^{-y/2}, \qquad y > 0$$

What this chapter adds is the identification. The Gamma($\alpha$, rate
$\lambda$) density is $\lambda^\alpha y^{\alpha-1}e^{-\lambda y}/\Gamma(\alpha)$.
With $\alpha = \lambda = \tfrac12$ it is $y^{-1/2}e^{-y/2}/(\sqrt2\,\Gamma(\tfrac12))$,
and the value $\Gamma(\tfrac12) = \sqrt\pi$ from the preceding paragraph makes it the same
function. So $Z^2 \sim \text{Gamma}(\tfrac12, \tfrac12)$, with moment
generating function $(1-2t)^{-1/2}$. A sum of $k$ independent squares has
moment generating function $(1-2t)^{-k/2}$, which is Gamma($k/2$, $1/2$),
and that sum is the definition of $\chi^2_k$. [Sampling
distributions](/book/11-sampling-distributions) uses this result on every
page.

## Memorylessness forces the exponential

The core tier proved that the exponential is memoryless. The converse is
the stronger statement: a positive continuous waiting time that is
memoryless must be exponential. The proof shows how a functional equation
pins down a distribution.

Let $X > 0$ have survival function $G(t) = P(X > t)$. Memorylessness,
$P(X > s + t \mid X > s) = P(X > t)$, rearranges to

$$G(s + t) = G(s)\,G(t) \qquad \text{for all } s, t \ge 0$$

Set $a = G(1)$. Applying the equation $n$ times gives $G(1) = G(1/n)^n$, so
$G(1/n) = a^{1/n}$, and applying it $m$ more times gives $G(m/n) = a^{m/n}$.
So $G(q) = a^q$ for every positive rational $q$.

Two values of $a$ are ruled out. If $a = 0$, then $G(1/n) = 0$ for every
$n$, and right-continuity of $G$ gives $P(X > 0) = 0$, contradicting
$X > 0$. If $a = 1$, then $G = 1$ on the rationals, and since $G$ is
non-increasing it equals 1 everywhere, so $X$ is never finite. So
$0 < a < 1$, and $\lambda = -\log a > 0$ gives $G(q) = e^{-\lambda q}$ on
the rationals. For any real $t$, take rationals $q_n$ decreasing to $t$;
right-continuity of $G$ gives $G(t) = e^{-\lambda t}$. That is the
exponential survival function.

On $\{1, 2, \dots\}$ the same argument runs with $t$ restricted to integers:
$G(k) = G(1)^k = (1-p)^k$, which is the geometric. Memorylessness is
therefore a *characterisation*, not a curiosity.

The same idea reads more usefully through the **hazard rate**
$h(t) = f(t)/G(t)$, the rate of failure at time $t$ among items that have
survived to $t$. Since $G' = -f$, you have $h(t) = -\frac{d}{dt}\log G(t)$,
so $G(t) = \exp\{-\int_0^t h(u)\,du\}$. A constant hazard $\lambda$ gives
the exponential. The Weibull, with scale $\eta$, shape $\kappa$, and
$G(t) = e^{-(t/\eta)^\kappa}$, has hazard
$h(t) = (\kappa/\eta)(t/\eta)^{\kappa-1}$, which rises with age when
$\kappa > 1$ (wear out) and falls when $\kappa < 1$ (early failures, then
stability). Choosing
between them is a question about the physics of failure, not about the
data's histogram.

## The Poisson process: one story, four families

Place events on the time axis so that counts in disjoint intervals are
independent and an interval of length $t$ holds a Poisson($\lambda t$)
count. This is the **Poisson process** with rate $\lambda$. Write $N(t)$ for
the count in $[0, t]$ and $T_k$ for the time of the $k$th event.

**The gaps are exponential.** The first event comes after time $t$ exactly
when $[0, t]$ holds no events, so $P(T_1 > t) = P(N(t) = 0) = e^{-\lambda t}$.

**The $k$th arrival time is gamma, and the proof is a duality.** The $k$th
event has happened by time $t$ exactly when at least $k$ events fall in
$[0, t]$:

$$P(T_k \le t) = P(N(t) \ge k) = 1 - \sum_{j=0}^{k-1} e^{-\lambda t}\frac{(\lambda t)^j}{j!}$$

Differentiate term by term. Each term produces
$\lambda e^{-\lambda t}(\lambda t)^j/j! - \lambda e^{-\lambda t}(\lambda t)^{j-1}/(j-1)!$,
the sum telescopes, and only the top term survives:

$$f_{T_k}(t) = \frac{\lambda^k t^{k-1}e^{-\lambda t}}{(k-1)!}$$

which is the Gamma($k$, $\lambda$) density. The gamma cdf with an integer
shape is therefore a Poisson tail probability, which is how tables and
software compute it.

**Thinning keeps it Poisson.** Keep each event of a Poisson($\lambda$) count
independently with probability $q$, and let $M$ count the kept ones. By the
law of total probability over the original count $n$,

$$P(M = m) = \sum_{n \ge m} e^{-\lambda}\frac{\lambda^n}{n!}\binom{n}{m}q^m(1-q)^{n-m} = e^{-\lambda}\frac{(\lambda q)^m}{m!}\sum_{n \ge m}\frac{(\lambda(1-q))^{n-m}}{(n-m)!} = e^{-\lambda q}\frac{(\lambda q)^m}{m!}$$

So $M \sim \text{Poisson}(\lambda q)$. The same calculation for the joint
pmf of the kept count $M$ and the discarded count $N - M$ factors into
Poisson($\lambda q$) and Poisson($\lambda(1-q)$) pmfs, so the two counts
are independent. If 30% of calls to a help desk are billing queries, billing
calls form a Poisson process of rate $0.3\lambda$, independent of the
process of all other calls.

**The assumptions, and a case where each fails.** Poisson counts follow
from three conditions: counts in disjoint intervals are independent, the
rate does not change with time, and events arrive one at a time, in the
sense that $P(N(h) \ge 2) = o(h)$ as $h \to 0$. The third condition is the
one people forget. If buses arrive as a Poisson process of *pairs* at rate
$\lambda/2$, the count of buses in time $t$ is $2 \times \text{Poisson}(\lambda t/2)$:
increments are independent and the rate is constant, but the mean is
$\lambda t$ and the variance is $2\lambda t$, so the count is not Poisson.
Batch arrivals of this kind give a *compound Poisson* process.

Timetabled buses break the Poisson count assumption in a different way:
the count in any 10-minute window is almost fixed, not Poisson. Suppose
buses arrive exactly every 10 minutes and you turn up at a uniformly random
moment. Your wait is Uniform$(0, 10)$, with mean 5 minutes. If instead buses
arrive as a Poisson process with the same average gap of 10 minutes, your
wait is exponential with mean 10 minutes, twice as long, even though the
buses are no less frequent. The Poisson model is not wrong here by a little;
it predicts a different average. The reason is that a random arrival is
more likely to land in a long gap than a short one, and memorylessness
means the part of the gap still ahead of you has the full exponential
distribution. This *inspection paradox* is a good test of whether a
Poisson assumption is believable: ask whether the events are scheduled,
clustered, or genuinely scattered. Traffic accidents and radioactive decays
are scattered. Buses and lectures are scheduled. Earthquakes are clustered,
because aftershocks follow large shocks, and a model with a rate that
jumps after each event fits them better.

**Order statistics of uniforms are beta.** Given that $N(1) = n$, the $n$
arrival times behave like $n$ independent Uniform$(0,1)$ points, sorted. The
$k$th smallest of $n$ uniforms, $U_{(k)}$, is at most $x$ exactly when at
least $k$ of the $n$ points fall in $[0, x]$, which is a binomial event:

$$P(U_{(k)} \le x) = \sum_{j=k}^{n}\binom{n}{j}x^j(1-x)^{n-j}$$

Differentiating telescopes in the same way as the gamma calculation and
leaves

$$f_{U_{(k)}}(x) = \frac{n!}{(k-1)!\,(n-k)!}\,x^{k-1}(1-x)^{n-k}$$

the Beta($k$, $n-k+1$) density, with mean $k/(n+1)$. This is where the beta
family comes from when no prior is in sight: it is the distribution of a
sorted uniform. [Several variables at once](/book/10-several-variables-at-once)
derives the densities of the maximum and minimum for any parent distribution.

## When the rate is not constant: overdispersion

Real counts often have variance larger than their mean, which a Poisson
model cannot produce. The standard cause is that the rate itself varies
between units: some drivers are riskier than others, some web pages busier.
Model this by letting the rate be random. Take $X \mid \Lambda \sim
\text{Poisson}(\Lambda)$ with $\Lambda \sim \text{Gamma}(\alpha, \beta)$,
rate $\beta$. Integrating the rate out,

$$P(X = k) = \int_0^\infty e^{-\lambda}\frac{\lambda^k}{k!} \cdot \frac{\beta^\alpha\lambda^{\alpha-1}e^{-\beta\lambda}}{\Gamma(\alpha)}\,d\lambda = \frac{\Gamma(k+\alpha)}{k!\,\Gamma(\alpha)}\left(\frac{\beta}{1+\beta}\right)^{\alpha}\left(\frac{1}{1+\beta}\right)^{k}$$

using $\int_0^\infty \lambda^{k+\alpha-1}e^{-(1+\beta)\lambda}\,d\lambda = \Gamma(k+\alpha)/(1+\beta)^{k+\alpha}$.
For integer $\alpha = r$, this is the negative binomial count of failures
before the $r$th success with $p = \beta/(1+\beta)$, and the formula extends
it to any $\alpha > 0$. The law of total variance gives the moments
directly:

$$\mathbb{E}[X] = \mathbb{E}[\Lambda] = \frac{\alpha}{\beta}, \qquad \operatorname{Var}(X) = \mathbb{E}[\Lambda] + \operatorname{Var}(\Lambda) = \frac{\alpha}{\beta} + \frac{\alpha}{\beta^2}$$

The extra $\alpha/\beta^2$ is the variance of the rate, added on top of the
Poisson noise.

A concrete case shows what goes wrong if you ignore it. Suppose insurance
claims per policy have mean 0.5 and variance 0.8. A Poisson fit uses only
the mean and predicts $P(X \ge 3) = 0.0144$. Matching both moments with the
gamma mixture gives $\beta = 5/3$ and $\alpha = 5/6$, and the negative
binomial predicts $P(X \ge 3) = 0.0402$, almost three times as many policies
with three or more claims. It also predicts more policies with no claims,
0.676 against the Poisson's 0.607. The heterogeneity pushes mass to both
ends, and an insurer that prices with the Poisson underestimates its heavy
claimants.

The same integral appears twice more in this book. In [the Bayesian
account](/book/17-the-bayesian-account), the gamma is the conjugate prior
for a Poisson rate, and the negative binomial above is the prior predictive
distribution of the next count. In [generalised linear
models](/book/23-generalised-linear-models), negative binomial regression is
the standard repair when a Poisson regression's residuals show variance
growing faster than the mean.

## An extended example with code

A help desk receives calls as a Poisson process at 12 an hour. Work
through four questions, then check them numerically.

**(a) At least 3 calls in a 10-minute window.** The count is Poisson with
mean $12 \times \tfrac16 = 2$, so

$$P(N \ge 3) = 1 - e^{-2}\left(1 + 2 + \tfrac{4}{2}\right) = 1 - 5e^{-2} \approx 0.3233$$

**(b) The same event as a waiting time.** Three calls in 10 minutes means
$T_3 \le 1/6$ hour, where $T_3 \sim \text{Gamma}(3, 12)$. The duality says
this probability is again $0.3233$, and $\mathbb{E}[T_3] = 3/12$ hour, or 15
minutes.

**(c) Memorylessness in practice.** No call has arrived for 8 minutes. The
expected further wait is still $1/12$ hour, 5 minutes, because the gap is
exponential.

**(d) Conditioning on a total.** Exactly 5 calls arrived in the first hour.
Each lands in the first 20 minutes with probability $\tfrac13$,
independently, so the count in those 20 minutes is Binomial($5$, $\tfrac13$),
and the chance that none arrived then is $(2/3)^5 \approx 0.132$.

The following code checks (a) against (b) and measures how close the
Poisson approximation to the binomial is, using the total variation
distance $\tfrac12\sum_k |P(X=k) - P(Y=k)|$.

```python
import numpy as np
from scipy import stats

lam_window = 12 / 6
print(stats.poisson.sf(2, lam_window))           # (a): 0.3233
print(stats.gamma.cdf(1 / 6, a=3, scale=1 / 12))  # (b): 0.3233

k = np.arange(0, 400)
for n, p in [(20, 0.2), (200, 0.02), (2000, 0.002)]:
    gap = np.abs(stats.binom.pmf(k, n, p) - stats.poisson.pmf(k, n * p))
    print(n, p, 0.5 * gap.sum())  # about 0.056, 0.0051, 0.0005
```

With $np = 4$ held fixed, the distance falls by a factor of about ten each
time $p$ falls by a factor of ten. The error of the Poisson approximation is
proportional to $p$, and the research tier of this chapter proves the bound
$(1 - e^{-np})\,p$ that the output respects.

## Further reading

- [MIT OCW 18.05, Spring 2022](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/).
  The class notes on continuous distributions and on the Poisson process
  give a second set of worked examples at this level.
- [Blitzstein and Hwang, Introduction to Probability](http://probabilitybook.net).
  Chapter 4 proves the tail-sum formula for expectations, chapter 5 covers
  the exponential, its memorylessness, and the Poisson process, and chapter
  8 works through the beta-gamma connections and order statistics.
- [Berkeley Stat 134 (Aldous)](https://www.stat.berkeley.edu/~aldous/134/).
  A lecture-by-lecture course page built on Pitman's *Probability*, with
  practice exams on the binomial, Poisson, and hypergeometric families and
  the Poisson approximation.
- [Wasserman, All of Statistics](https://link.springer.com/book/10.1007/978-0-387-21736-9).
  Chapters 2 and 3 give a compact reference list of every family, its
  moments, and its moment generating function.
