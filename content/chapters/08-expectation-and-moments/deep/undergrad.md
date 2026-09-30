---
tier: undergrad
minutes: 24
sources:
  - title: "Blitzstein and Hwang, Introduction to Probability, chapters 4, 6, and 10 (free online edition)"
    url: "http://probabilitybook.net"
  - title: "Wasserman, All of Statistics, chapters 3 and 4 (expectation and inequalities)"
    url: "https://www.stat.cmu.edu/~larry/all-of-statistics/"
  - title: "MIT 18.05 Introduction to Probability and Statistics (Spring 2022), reading 6a: expectation and variance for continuous random variables"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class06-prep-a_pdf/"
  - title: "Vershynin, High-Dimensional Probability, chapter 2 (concentration of sums of independent random variables)"
    url: "https://www.math.uci.edu/~rvershyn/papers/HDP-book/HDP-book.pdf"
---

## Linearity, the tail-sum formula, and the unconscious statistician

The core tier used three facts without proving them: that expectation is
additive, that $\mathbb{E}[g(X)] = \int g(x) f(x)\,dx$, and, implicitly,
that the two definitions of expectation, sum and integral, behave the same
way. This section proves all three with nothing beyond calculus.

**Additivity for discrete variables.** Let $X$ and $Y$ have joint mass
function $p(x, y)$. The function $g(x, y) = x + y$ applied to the joint
table gives

$$\mathbb{E}[X + Y] = \sum_{x, y} (x + y)\,p(x, y) = \sum_x x \sum_y p(x, y) + \sum_y y \sum_x p(x, y) = \mathbb{E}[X] + \mathbb{E}[Y]$$

because summing the joint mass over one variable gives the other's
marginal. Independence was never used. The only condition is that both
expectations are finite, which licenses splitting and rearranging the sum.
The hat problem in the school tier's "Going deeper" section rests
entirely on this line.

**The tail-sum formula.** For a random variable $X$ taking values in
$\{0, 1, 2, \dots\}$,

$$\mathbb{E}[X] = \sum_{k=1}^{\infty} P(X \ge k)$$

To see it, write $X = \sum_{k \ge 1} \mathbf{1}\{X \ge k\}$, which counts
the integers from 1 up to $X$, and take expectations term by term. All
terms are non-negative, so the exchange of sum and expectation is
legitimate. For a non-negative continuous $X$, the same idea with
$X = \int_0^\infty \mathbf{1}\{x < X\}\,dx$ gives

$$\mathbb{E}[X] = \int_0^\infty P(X > x)\,dx$$

Two quick uses show why this is worth having. For a geometric variable,
the number of trials up to and including the first success with success
probability $p$, $P(X \ge k) = (1 - p)^{k-1}$, so
$\mathbb{E}[X] = \sum_{k \ge 1} (1 - p)^{k-1} = 1/p$, with no
differentiation of series. For the censored bulb lifetime
$Y = \min(T, 1500)$ from the previous chapter's deeper sections, with $T$
exponential with mean 1000,

$$\mathbb{E}[Y] = \int_0^{1500} e^{-x/1000}\,dx = 1000\,(1 - e^{-1.5}) \approx 777$$

hours. The formula integrates the survival function up to the censoring
point and stops, which is exactly what censoring does to the data.

**The law of the unconscious statistician.** In the discrete case, group the
values $x$ by the value $y = g(x)$:

$$\mathbb{E}[g(X)] = \sum_y y\,P(g(X) = y) = \sum_y y \sum_{x : g(x) = y} p(x) = \sum_x g(x)\,p(x)$$

In the continuous case, take $g \ge 0$ first and apply the tail-sum formula
to $g(X)$:

$$\mathbb{E}[g(X)] = \int_0^\infty P(g(X) > t)\,dt = \int_0^\infty \int_{-\infty}^{\infty} \mathbf{1}\{g(x) > t\}\,f(x)\,dx\,dt$$

The integrand is non-negative, so the order of integration may be swapped.
The inner integral over $t$ is $\int_0^\infty \mathbf{1}\{t < g(x)\}\,dt =
g(x)$, which leaves $\int g(x) f(x)\,dx$. A general $g$ is the difference
of its positive and negative parts, and the formula holds for each part
separately, provided $\mathbb{E}|g(X)| < \infty$. This proof needs no
monotonicity and no density for $g(X)$, which is why it is the version
that generalises.

## Moment generating functions worked in full

The core tier stated the moment generating function's properties and gave
two formulas. This section derives the standard ones, extracts moments in
three different ways, and introduces the cumulant generating function,
which makes sums even simpler.

**Deriving the standard cases.** The following cases cover the families
that [The standard families](/book/09-the-standard-families) builds on:

- Bernoulli($p$): $M(t) = (1 - p) + p e^t$. Binomial($n, p$) is a sum of
  $n$ independent Bernoullis, so $M(t) = (1 - p + p e^t)^n$.
- Poisson($\lambda$): $M(t) = \sum_k e^{tk} e^{-\lambda}\lambda^k/k! =
  e^{-\lambda} e^{\lambda e^t} = \exp(\lambda(e^t - 1))$, finite for
  every $t$.
- Exponential with rate $\lambda$:
  $M(t) = \int_0^\infty \lambda e^{-(\lambda - t)x}\,dx = \lambda/(\lambda - t)$,
  finite only for $t < \lambda$. The interval around zero is
  $(-\infty, \lambda)$, which is enough.
- Standard normal: complete the square,
  $tz - z^2/2 = t^2/2 - (z - t)^2/2$, so
  $M(t) = e^{t^2/2}\int \phi(z - t)\,dz = e^{t^2/2}$. The location-scale map
  $X = \mu + \sigma Z$ gives $M_X(t) = e^{\mu t} M_Z(\sigma t) =
  \exp(\mu t + \sigma^2 t^2/2)$.

**Moments by differentiation.** For the Poisson,
$M'(t) = \lambda e^t M(t)$ and
$M''(t) = (\lambda e^t + \lambda^2 e^{2t}) M(t)$. At zero, $\mathbb{E}[X] =
\lambda$ and $\mathbb{E}[X^2] = \lambda + \lambda^2$, so
$\operatorname{Var}(X) = \lambda$.

**Moments by reading a series.** When $M$ is finite near zero,
$M(t) = \sum_k \mathbb{E}[X^k]\,t^k/k!$, so the $k$th moment is $k!$ times
the coefficient of $t^k$. For the exponential,
$\lambda/(\lambda - t) = \sum_k (t/\lambda)^k$, so
$\mathbb{E}[X^k] = k!/\lambda^k$ for every $k$ at once. For the standard
normal, $e^{t^2/2} = \sum_k t^{2k}/(2^k k!)$, so the odd moments vanish and

$$\mathbb{E}[Z^{2k}] = \frac{(2k)!}{2^k\,k!}, \qquad \mathbb{E}[Z^4] = \frac{24}{4 \cdot 2} = 3$$

That last number is the reason the normal distribution's kurtosis is 3,
the benchmark the core tier mentioned.

**Cumulants.** The cumulant generating function is $K(t) = \log M(t)$.
Differentiating, $K'(0) = M'(0)/M(0) = \mathbb{E}[X]$ and
$K''(0) = (M''(0)M(0) - M'(0)^2)/M(0)^2 = \operatorname{Var}(X)$. The
higher derivatives at zero are the cumulants $\kappa_3, \kappa_4, \dots$,
and $\kappa_3/\sigma^3$ and $\kappa_4/\sigma^4$ are the skewness and the
excess kurtosis, kurtosis minus 3. For independent $X$ and $Y$, the
product rule for $M$ becomes $K_{X+Y} = K_X + K_Y$, so every cumulant adds
over independent sums. For the Poisson, $K(t) = \lambda(e^t - 1)$ and every
cumulant equals $\lambda$. For the normal, $K(t) = \mu t + \sigma^2 t^2/2$
is a quadratic, so every cumulant beyond the second is zero. The normal is
the only distribution with that property, which is one way to see why the
central limit theorem in [Large samples](/book/12-large-samples) lands on
it. Standardising a sum of $n$ independent copies scales the $k$th
cumulant by $n^{1 - k/2}$, so every cumulant beyond the second shrinks to
zero.

**Sums of exponentials.** If $X_1, \dots, X_n$ are independent exponentials
with rate $\lambda$, the sum has $M(t) = (\lambda/(\lambda - t))^n$. That is
the gamma distribution's moment generating function, so by uniqueness the
sum is Gamma($n, \lambda$). The waiting time for the $n$th event of a
Poisson process is gamma for this reason.

## Sharper tails: from Chebyshev to Chernoff

The core tier derived Markov's and Chebyshev's inequalities. Two further
facts make them useful in practice: they cannot be improved without more
assumptions, and with more assumptions they improve enormously.

**Both bounds are tight.** For Markov, fix $a > 0$ and $m \le a$, and let
$Y = a$ with probability $m/a$ and $Y = 0$ otherwise. Then
$\mathbb{E}[Y] = m$ and $P(Y \ge a) = m/a$, which is equality. For
Chebyshev, fix $k > 1$ and let $X = \pm k$ with probability $1/(2k^2)$ each
and $X = 0$ otherwise. Then $\mu = 0$, $\sigma^2 = k^2 \cdot 1/k^2 = 1$,
and $P(|X| \ge k) = 1/k^2$, equality again. So no inequality that uses
only a mean and a variance can beat $1/k^2$. Any improvement must use
more information about the distribution.

**A one-sided improvement for free.** Chebyshev bounds both tails at once.
For one tail, Cantelli's inequality does better. For $t > 0$ and any
$u \ge 0$,

$$P(X - \mu \ge t) \le P\bigl((X - \mu + u)^2 \ge (t + u)^2\bigr) \le \frac{\sigma^2 + u^2}{(t + u)^2}$$

by Markov applied to $(X - \mu + u)^2$, whose mean is $\sigma^2 + u^2$.
Minimising over $u$ gives $u = \sigma^2/t$ and

$$P(X - \mu \ge t) \le \frac{\sigma^2}{\sigma^2 + t^2}$$

**The Chernoff method.** Apply Markov to $e^{sX}$ for any $s > 0$:
$P(X \ge a) = P(e^{sX} \ge e^{sa}) \le e^{-sa} M(s)$. The bound holds for
every $s$, so take the best one:

$$P(X \ge a) \le \inf_{s > 0}\, e^{-sa} M(s)$$

This uses the whole moment generating function, not two moments, and for
sums it pays off because $M$ factorises. For $X \sim \text{Binomial}(n, p)$
and $a = nq$ with $q > p$, minimising
$e^{-snq}(1 - p + pe^s)^n$ over $s$ gives

$$P(X \ge nq) \le \exp\bigl(-n\,D(q \,\|\, p)\bigr), \qquad D(q \,\|\, p) = q \log\frac{q}{p} + (1 - q)\log\frac{1 - q}{1 - p}$$

The exponent $D$ is the Kullback-Leibler divergence between two coin
biases. It returns as the central quantity of
[Likelihood](/book/14-likelihood) and
[Optimal tests](/book/19-optimal-tests).

**A worked comparison.** Toss a fair coin 100 times and bound the chance of
at least 70 heads. The following code computes the exact tail and three
bounds:

```python
import numpy as np
from scipy import stats

n, p, a = 100, 0.5, 70
exact = stats.binom.sf(a - 1, n, p)              # P(X >= 70)
markov = n * p / a
chebyshev = (n * p * (1 - p)) / (a - n * p) ** 2
q = a / n
kl = q * np.log(q / p) + (1 - q) * np.log((1 - q) / (1 - p))
chernoff = np.exp(-n * kl)

for name, value in [("exact", exact), ("Markov", markov),
                    ("Chebyshev", chebyshev), ("Chernoff", chernoff)]:
    print(f"{name:10s} {value:.3g}")
```

The output is 3.93e-05 for the exact tail, 0.714 for Markov, 0.0625 for
Chebyshev (the two-sided bound, $25/400$), and 0.000267 for Chernoff.
Cantelli would give $25/425 \approx 0.0588$. Markov uses only the mean and
is nearly useless. Chebyshev uses the variance and gains a factor of about
11. Chernoff uses the full moment generating function and gains a further
factor of more than 200, landing within a factor of about 7 of the truth.
The gap between polynomial and exponential decay in $t$ is what the
research tier's concentration inequalities are built on.

## Jensen at work

Jensen's inequality, $\mathbb{E}[g(X)] \ge g(\mathbb{E}[X])$ for convex $g$,
reads like a curiosity until you notice how many familiar inequalities are
special cases of it. The following cases each take one line:

- **Variance is non-negative.** With $g(x) = x^2$,
  $\mathbb{E}[X^2] \ge (\mathbb{E}[X])^2$.
- **Reciprocals.** For $X > 0$, $g(x) = 1/x$ is convex, so
  $\mathbb{E}[1/X] \ge 1/\mathbb{E}[X]$. Drive each kilometre of a trip
  at a random speed $V$. The time per kilometre averages to
  $\mathbb{E}[1/V]$, so the trip's overall speed is $1/\mathbb{E}[1/V]$,
  which is at most $\mathbb{E}[V]$. The harmonic mean never exceeds the
  arithmetic mean.
- **The arithmetic-geometric mean inequality.** Let $X$ take the positive
  values $a_1, \dots, a_n$ with probability $1/n$ each. The logarithm is
  concave, so $\mathbb{E}[\log X] \le \log \mathbb{E}[X]$, which is
  $\frac{1}{n}\sum \log a_i \le \log\bigl(\frac{1}{n}\sum a_i\bigr)$.
  Exponentiating gives $(a_1 \cdots a_n)^{1/n} \le (a_1 + \cdots + a_n)/n$.
- **Gibbs' inequality.** For mass functions $p$ and $q$ on the same values,
  with $q > 0$ wherever $p > 0$, apply the concavity of $\log$ to
  $q(X)/p(X)$ with $X \sim p$:
  $-D(p \,\|\, q) = \mathbb{E}_p[\log(q/p)] \le \log \mathbb{E}_p[q/p] =
  \log \sum_x q(x) \le 0$.
  So the Kullback-Leibler divergence in the Chernoff exponent is never
  negative, which is the fact behind the consistency of maximum likelihood.

**Where convexity on part of the range is not enough.** Take
$g(x) = x^3$, convex for $x \ge 0$ and concave for $x \le 0$, and $X = \pm
1$ with equal probability. Then $\mathbb{E}[g(X)] = 0 = g(\mathbb{E}[X])$.
Shift to $X \in \{-2, 1\}$ with probabilities $1/3$ and $2/3$, so
$\mathbb{E}[X] = 0$ and $\mathbb{E}[X^3] = -8/3 + 2/3 = -2 < 0 = g(0)$.
Jensen's direction fails because $X$ spends time where $g$ is concave.

## Heavy tails: when the mean is fragile or missing

The core tier showed the Cauchy integral $\int |x| f(x)\,dx$ diverges. It
is worth seeing what "no mean" does to a calculation and to data.

**The value depends on how you take the limit.** The Cauchy density is
symmetric, so $\int_{-R}^{R} x f(x)\,dx = 0$ for every $R$. Stretch the
right limit to $2R$ instead:

$$\int_{-R}^{2R} \frac{x}{\pi(1 + x^2)}\,dx = \frac{1}{2\pi}\log\frac{1 + 4R^2}{1 + R^2} \to \frac{\log 4}{2\pi} = \frac{\log 2}{\pi} \approx 0.221$$

Different ways of growing the limits give different answers, and with a
limit of $cR$ you can reach any number. A quantity that depends on how
you take the limit is not a property of the distribution. That is what
the condition $\mathbb{E}|X| < \infty$ rules out.

**The sample mean never settles.** The following code tracks the running
mean of normal and Cauchy samples:

```python
import numpy as np

rng = np.random.default_rng(seed=3)
n = 100_000
steps = np.arange(1, n + 1)
normal_mean = np.cumsum(rng.standard_normal(n)) / steps
cauchy_mean = np.cumsum(rng.standard_cauchy(n)) / steps

for k in [100, 1_000, 10_000, 100_000]:
    print(k, round(normal_mean[k - 1], 4), round(cauchy_mean[k - 1], 4))
```

With this seed, the normal running mean reads $-0.062$, $0.039$, $0.000$,
and $0.001$ at the four checkpoints, closing in on 0. The Cauchy running
mean reads $-1.84$, $-5.11$, $-1.07$, and $-2.27$. It does not settle, and
it never will: the postgraduate tier proves that the mean of $n$
independent standard Cauchy variables is again standard Cauchy, whatever
$n$ is. A single enormous observation can move the running mean by any
amount, and in a Cauchy sample such observations keep arriving.

**A mean without a variance.** Between the normal and the Cauchy sit laws
with a finite mean and an infinite variance. The Pareto law with
$P(X > x) = x^{-\alpha}$ for $x \ge 1$ has, by the tail-sum formula,
$\mathbb{E}[X] = 1 + \int_1^\infty x^{-\alpha}\,dx = \alpha/(\alpha - 1)$
for $\alpha > 1$, and $\mathbb{E}[X^2] < \infty$ only for $\alpha > 2$.
With $\alpha = 1.5$, the mean is 3 and the variance is infinite. The law of
large numbers still applies, since it needs only a finite mean, so the
sample mean converges to 3. But Chebyshev's inequality is silent, and the
convergence is slow and jumpy. City sizes, file sizes, and insurance
losses are often modelled with tails like this, which is why their
averages are reported with caution.

**An infinite mean from a fair-looking game.** Toss a fair coin until the
first head, and receive $2^k$ rupees if that takes $k$ tosses. The
expectation is $\sum_k 2^k \cdot 2^{-k} = \sum_k 1 = \infty$. This is the
St Petersburg game. Nobody would pay a large fee to play it, which is
historically how the idea of expected utility, the expectation of a
concave function of wealth, entered economics. The mismatch between an
infinite expectation and a modest fair price is Jensen's inequality in
another form.

## An extended example: completing a sticker album

This example uses every tool on this page so far. An album has $n = 50$
stickers. Each packet holds one sticker, equally likely to be any of the
50, independently of other packets. Let $T$ be the number of packets
needed to complete the album.

**Split $T$ into stages.** Once you hold $i - 1$ distinct stickers, each
packet brings one you lack with probability $p_i = (n - i + 1)/n$. Let
$G_i$ be the number of packets spent in that stage. Then $G_i$ is geometric
with success probability $p_i$, and $T = G_1 + G_2 + \cdots + G_n$.

**The mean, by linearity and the tail-sum formula.** A geometric variable
has mean $1/p$, so

$$\mathbb{E}[T] = \sum_{i=1}^{n} \frac{n}{n - i + 1} = n\left(1 + \frac12 + \cdots + \frac1n\right) = n H_n$$

For $n = 50$, $H_{50} \approx 4.4992$ and $\mathbb{E}[T] \approx 225$
packets. The last sticker alone costs 50 packets on average, more than
the first 30 stickers together, which take about 45.

**The variance, by the tail-sum formula again.** For a non-negative
integer variable, the same counting trick gives
$\mathbb{E}[X^2] = \sum_{k \ge 1}(2k - 1)P(X \ge k)$, since
$X^2 = \sum_{k=1}^{X}(2k - 1)$. For a geometric variable with
$q = 1 - p$,

$$\mathbb{E}[X^2] = 2\sum_{k \ge 1} k q^{k-1} - \sum_{k \ge 1} q^{k-1} = \frac{2}{p^2} - \frac{1}{p}, \qquad \operatorname{Var}(X) = \frac{1 - p}{p^2}$$

Each stage starts afresh on packets that are independent of everything
before it, so the $G_i$ are independent and their variances add. That
gives

$$\operatorname{Var}(T) = \sum_{i=1}^{n} \frac{1 - p_i}{p_i^2} = n^2 \sum_{k=1}^{n} \frac{1}{k^2} - n H_n \approx 3838$$

so the standard deviation is about 62 packets.

**How likely is a long wait?** Consider the chance of needing at least 450
packets, twice the mean. The inequalities give three answers:

- Markov: $P(T \ge 450) \le 225/450 = 0.5$.
- Chebyshev, with a deviation of 225 packets:
  $P(|T - 225| \ge 225) \le 3838/225^2 \approx 0.076$.
- Cantelli, for the upper tail only: $3838/(3838 + 225^2) \approx 0.070$.

The exact answer comes from inclusion-exclusion over the set of stickers
still missing after $t$ packets:

$$P(T > t) = \sum_{j=1}^{n} (-1)^{j+1}\binom{n}{j}\left(1 - \frac{j}{n}\right)^{t}$$

With $t = 449$ this gives $P(T \ge 450) \approx 0.0057$, more than ten
times smaller than the best of the bounds. The bounds are valid and they
are loose, because they use only two moments of a sum whose tail decays
exponentially. $T$ is a sum of independent geometric variables, so its
moment generating function is a product, and the Chernoff method would do
far better. The same pattern, a clean mean by linearity and a variance
that adds over independent pieces, recurs in almost every counting
problem in [Sampling distributions](/book/11-sampling-distributions).

## Further reading

- [Blitzstein and Hwang, *Introduction to Probability*](http://probabilitybook.net),
  chapters 4, 6, and 10. Chapter 4 covers indicators and the tail-sum
  formula, chapter 6 moment generating functions, and chapter 10 the
  inequalities, all with many worked problems.
- [Wasserman, *All of Statistics*](https://www.stat.cmu.edu/~larry/all-of-statistics/),
  chapters 3 and 4. A compact account of expectation, moment generating
  functions, and the inequalities, with the statistical uses in view.
- [MIT 18.05, reading 6a](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class06-prep-a_pdf/).
  Expectation and variance for continuous random variables, useful for
  practising the integrals.
- [Vershynin, *High-Dimensional Probability*](https://www.math.uci.edu/~rvershyn/papers/HDP-book/HDP-book.pdf),
  chapter 2. Starts from Chebyshev and Chernoff and reaches Hoeffding and
  Bernstein, the natural next step after the third section of this page.
