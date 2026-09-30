---
tier: undergrad
minutes: 24
sources:
  - title: "Penn State STAT 415 Introduction to Mathematical Statistics, lesson 10: power of a test and approximate Wald tests"
    url: "https://online.stat.psu.edu/stat415/Lesson10.html"
  - title: "MIT 18.650 Statistics for Applications (Rigollet), lecture slides on parametric hypothesis testing"
    url: "https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/pages/lecture-slides/"
  - title: "Cambridge Part IB Statistics lecture notes (Weber), chapters on the Neyman-Pearson lemma and generalised likelihood ratio tests"
    url: "http://www.statslab.cam.ac.uk/~rrw1/stats/Sa4.pdf"
  - title: "Wasserman, All of Statistics, chapter 10 (hypothesis testing and p-values)"
    url: "https://www.stat.cmu.edu/~larry/all-of-statistics/"
  - title: "Wilks (1938), The large-sample distribution of the likelihood ratio for testing composite hypotheses"
    url: "https://doi.org/10.1214/aoms/1177732360"
---

## The lemma in three families, worked from the likelihood

The core tier proved the Neyman-Pearson lemma in general and then asserted
the shape of the most powerful test for a normal mean. This section derives
that shape from the likelihood ratio for three families, because each one
teaches a different lesson about how the lemma behaves.

**Normal mean, known variance.** For $X_1,\dots,X_n$ i.i.d. $N(\mu, \sigma^2)$,
the log of the likelihood ratio for $\mu_1$ against $\mu_0$ is

$$\log\Lambda(x) = -\frac{1}{2\sigma^2}\sum_{i=1}^n\bigl[(x_i-\mu_1)^2 - (x_i-\mu_0)^2\bigr] = \frac{n(\mu_1-\mu_0)}{\sigma^2}\,\bar x - \frac{n(\mu_1^2-\mu_0^2)}{2\sigma^2}$$

The squares $x_i^2$ cancel, and what remains is linear in $\bar x$. When
$\mu_1 > \mu_0$ the slope is positive, so $\Lambda(x) > k$ is the same event
as $\bar x > c$ for some $c$. The value of $k$ never needs computing. You fix
$c$ from the size condition, $P_{\mu_0}(\bar X > c) = \alpha$, and $k$ is
whatever it has to be. This is the usual pattern: the lemma tells you the
shape of the region, and the null distribution tells you where its edge is.

**Exponential rate.** Let $X_1,\dots,X_n$ be i.i.d. exponential with rate
$\lambda$, density $\lambda e^{-\lambda x}$, and test $H_0: \lambda = 1$
against $H_1: \lambda = 2$. With $S = \sum X_i$,

$$\Lambda(x) = \frac{2^n e^{-2S}}{e^{-S}} = 2^n e^{-S}$$

which decreases in $S$. The most powerful test rejects for small $S$, not
large. That makes sense: a higher failure rate means shorter lifetimes. To set
the cutoff you need the null law of $S$. A sum of $n$ exponentials with rate
$\lambda$ is gamma, and $2\lambda S \sim \chi^2_{2n}$. With $n = 10$ and
$\alpha = 0.05$, reject when $2S < \chi^2_{20, 0.95} = 10.85$, which is
$S < 5.43$. Here $\chi^2_{20,0.95}$ is the upper-tail notation for the lower
5% point. Under $\lambda = 2$, $4S \sim \chi^2_{20}$, so the power is
$P(\chi^2_{20} < 21.70) \approx 0.643$.

**Binomial, where size cannot be hit exactly.** Test $H_0: p = 0.25$ against
$H_1: p = 0.7$ from $X \sim \text{Bin}(8, p)$. The ratio is
$2.8^x \, 0.4^{8-x}$, increasing in $x$, so the region is $X \ge c$. The
available sizes jump: $P_{0.25}(X \ge 5) = 0.0273$ and
$P_{0.25}(X \ge 4) = 0.1138$. No non-randomised region of this shape has size
0.05. The postgraduate tier's randomised test fills the gap. It rejects
outright when $X \ge 5$ and rejects with probability $\gamma$ when $X = 4$,
where

$$\gamma = \frac{0.05 - 0.0273}{P_{0.25}(X = 4)} = \frac{0.0227}{0.0865} = 0.262$$

Its power is $0.806 + 0.262 \times 0.136 = 0.842$, against $0.806$ for the
non-randomised test at size 0.027. Nobody runs a trial and then tosses a coin
to decide the verdict, so in practice you report the conservative test or its
$p$-value. The randomised test matters as a benchmark: it is the test the
lemma calls best, and the gap of 0.036 in power is the price of discreteness.

## The t test is a likelihood ratio test

The core derived the two-sided $Z$ test as a generalised likelihood ratio
test when $\sigma$ is known. The same derivation with $\sigma$ unknown
produces the $t$ test exactly, and it shows how a nuisance parameter is
handled: you maximise it out, separately under the null and under the full
model.

For $X_1,\dots,X_n$ i.i.d. $N(\mu,\sigma^2)$, test $H_0: \mu = \mu_0$ with
$\sigma^2$ unknown. The likelihood is

$$L(\mu, \sigma^2) = (2\pi\sigma^2)^{-n/2}\exp\left(-\frac{1}{2\sigma^2}\sum_{i=1}^n (x_i-\mu)^2\right)$$

For a fixed $\mu$, the maximising $\sigma^2$ is
$\hat\sigma^2(\mu) = n^{-1}\sum(x_i-\mu)^2$, and plugging it back in gives
$L = (2\pi\hat\sigma^2(\mu))^{-n/2}e^{-n/2}$. Over the full space, $\mu$ is
also free and the maximum is at $\mu = \bar x$. So

$$\lambda(x) = \left(\frac{\hat\sigma^2(\bar x)}{\hat\sigma^2(\mu_0)}\right)^{n/2}$$

The factor $e^{-n/2}$ has cancelled. Next, split the sum of squares about
$\mu_0$:

$$\sum_{i=1}^n (x_i-\mu_0)^2 = \sum_{i=1}^n (x_i-\bar x)^2 + n(\bar x-\mu_0)^2$$

Divide by $\sum(x_i-\bar x)^2 = (n-1)S^2$ and write
$t = \sqrt n(\bar x-\mu_0)/S$:

$$\frac{\hat\sigma^2(\mu_0)}{\hat\sigma^2(\bar x)} = 1 + \frac{n(\bar x-\mu_0)^2}{(n-1)S^2} = 1 + \frac{t^2}{n-1}, \qquad \lambda(x) = \left(1+\frac{t^2}{n-1}\right)^{-n/2}$$

$\lambda$ is a decreasing function of $|t|$. Rejecting for small $\lambda$ is
rejecting for large $|t|$, and the exact null law of $t$ is
$t_{n-1}$. So the likelihood ratio test is the two-sided $t$ test, with an
exact cutoff and no approximation needed.

This case also gives a clean check on Wilks' theorem. With $n = 12$ and an
observed $t = 2.3$, the statistic is
$-2\log\lambda = 12\log(1 + 2.3^2/11) = 4.71$. Referring 4.71 to $\chi^2_1$
gives a $p$-value of 0.030. The exact $t_{11}$ $p$-value is 0.042. The
chi-square approximation overstates the evidence, because the $t$
distribution has heavier tails than the normal and Wilks' theorem does not
know that at $n = 12$.

## Wilks' theorem for one parameter, derived

The core stated Wilks' theorem. For a single parameter, the proof is a
second-order Taylor expansion together with two results from
[Likelihood](/book/14-likelihood) and [Large samples](/book/12-large-samples).

Let $\hat\theta$ be the maximum likelihood estimate, so $\ell'(\hat\theta) = 0$.
Expand $\ell(\theta_0)$ about $\hat\theta$:

$$\ell(\theta_0) = \ell(\hat\theta) + \ell'(\hat\theta)(\theta_0-\hat\theta) + \tfrac12\ell''(\tilde\theta)(\theta_0-\hat\theta)^2$$

for some $\tilde\theta$ between $\theta_0$ and $\hat\theta$. The middle term is
zero. Rearranging,

$$-2\log\lambda = 2\bigl[\ell(\hat\theta)-\ell(\theta_0)\bigr] = \left[-\frac{\ell''(\tilde\theta)}{n}\right]\cdot\left[\sqrt n(\hat\theta-\theta_0)\right]^2$$

Under $H_0$ and the regularity conditions of the likelihood chapter, two
facts hold. First, $\hat\theta \xrightarrow{p} \theta_0$, so
$\tilde\theta \xrightarrow{p} \theta_0$ too, and by the law of large numbers
$-\ell''(\tilde\theta)/n \xrightarrow{p} I_1(\theta_0)$, the information in one
observation. Second,
$\sqrt n(\hat\theta-\theta_0) \xrightarrow{d} N(0, 1/I_1(\theta_0))$. So
$\sqrt{I_1(\theta_0)}\cdot\sqrt n(\hat\theta-\theta_0) \xrightarrow{d} N(0,1)$,
and by Slutsky's theorem the product converges to the square of a standard
normal, which is $\chi^2_1$.

The same expansion explains why the three statistics of the postgraduate tier
agree to first order. The Wald statistic replaces $-\ell''(\tilde\theta)/n$ by
$I_1(\hat\theta)$, and the score statistic uses
$\ell'(\theta_0)^2 / (nI_1(\theta_0))$, which is the same quantity after one
more expansion of $\ell'$.

**A worked comparison.** Traffic engineers count accidents at a junction over
$n = 20$ months. The historical rate is $\lambda_0 = 2$ a month, and the
recent 20 months saw $S = 55$ accidents, so $\bar x = 2.75$. For Poisson data,
$\ell(\lambda) = S\log\lambda - n\lambda + \text{const}$, the score is
$U(\lambda) = S/\lambda - n$, and $I(\lambda) = n/\lambda$. The three statistics
for $H_0: \lambda = 2$ against $\lambda \neq 2$ are

$$\text{LR} = 2\Bigl[S\log\frac{\bar x}{\lambda_0} - n(\bar x-\lambda_0)\Bigr] = 5.03, \qquad \text{W} = \frac{n(\bar x-\lambda_0)^2}{\bar x} = 4.09, \qquad \text{S} = \frac{n(\bar x-\lambda_0)^2}{\lambda_0} = 5.63$$

with $\chi^2_1$ $p$-values 0.025, 0.043, and 0.018. The exact test uses
$S \sim \text{Poisson}(40)$ under $H_0$: $P(S \ge 55) = 0.014$, doubled to
0.028 for two sides. All four agree that the evidence is moderate. Their
$p$-values still span a factor of more than two, and the Wald statistic would
fail to reject at $\alpha = 0.04$ where the others reject. The Wald statistic
evaluates the variance at $\bar x = 2.75$, which is larger than the null value
2, so it shrinks.

## How good is the chi-square approximation?

A simulation answers this better than a theorem. The code below draws many
samples under $H_0$, computes each statistic, and records how often it
exceeds the $\chi^2_1$ cutoff of 3.84. A perfect approximation would give
0.05.

```python
import numpy as np
from scipy.stats import chi2

rng = np.random.default_rng(0)
crit = chi2.ppf(0.95, 1)
for n in [5, 10, 30, 100]:
    y = rng.standard_normal((200_000, n))            # normal, H0: mu = 0
    t = y.mean(1) / (y.std(1, ddof=1) / np.sqrt(n))
    lr_t = n * np.log(1 + t**2 / (n - 1))
    xb = rng.exponential(1.0, (200_000, n)).mean(1)   # exponential, H0: mean 1
    lr_e = 2 * n * (xb - 1 - np.log(xb))
    wald_mean = n * (xb - 1)**2 / xb**2               # Wald in the mean scale
    wald_rate = n * (xb - 1)**2                        # Wald in the rate scale
    print(n, [float(round((s > crit).mean(), 3)) for s in (lr_t, lr_e, wald_mean, wald_rate)])
```

The estimated sizes are shown in the following table.

| $n$ | $t$-test LR | Exponential LR | Wald, mean scale | Wald, rate scale |
|---|---|---|---|---|
| 5 | 0.098 | 0.054 | 0.131 | 0.043 |
| 10 | 0.072 | 0.052 | 0.097 | 0.044 |
| 30 | 0.056 | 0.050 | 0.066 | 0.048 |
| 100 | 0.051 | 0.050 | 0.054 | 0.049 |

Three lessons come out of it. The approximation is good for some models at
$n = 5$ and poor for others at $n = 30$, so "large $n$" has no universal
meaning. The likelihood ratio statistic for the exponential is close to
nominal throughout, which is typical. And the Wald statistic depends on how
you write the parameter. Testing "mean lifetime is 1" and "failure rate is 1"
is the same hypothesis, yet the Wald test rejects 13.1% of the time in one
parameterisation and 4.3% in the other at $n = 5$. The likelihood ratio
statistic takes the same value in both, because the likelihood does not care
what you call the parameter.

## Four counterexamples to the optimality story

Each result in the core depends on a condition. Here is a concrete case where
each condition fails, worked far enough to see the failure.

**No monotone likelihood ratio: the Cauchy location family.** Take one
observation from a Cauchy density $1/[\pi(1+(x-\theta)^2)]$, and test
$\theta = 0$ against $\theta = 1$. The ratio is

$$\Lambda(x) = \frac{1+x^2}{1+(x-1)^2}$$

It tends to 1 as $x \to \pm\infty$. Setting the derivative to zero gives
$x^2 - x - 1 = 0$, so the ratio peaks at $x = (1+\sqrt5)/2 \approx 1.618$,
where it equals 2.618. At a small $\alpha$, the most powerful region
$\{\Lambda > k\}$ is a short interval around 1.618, not a half-line. Against
$\theta = 2$ the same calculation gives $x^2 - 2x - 1 = 0$ and a peak at
$1+\sqrt2 \approx 2.414$. The best region moves with the alternative, so no
single region is best against both, and no uniformly most powerful test of
$\theta = 0$ against $\theta > 0$ exists. A very large observation is weak
evidence for any particular $\theta$ here, because heavy tails make it
plausible under every value.

**The wrong side of a one-sided test.** The school tier's power table shows
it. At a true mean of 98 kilograms, below the null of 100, the one-sided test
rejects with probability 0.004, far below $\alpha$. Uniformly most powerful
against $\mu > 100$ means nothing about $\mu < 100$. If both directions are
possible, the one-sided test is not a candidate.

**The null on the boundary.** Let $X_1,\dots,X_n$ be i.i.d. $N(\mu,1)$ with the
constraint $\mu \ge 0$, and test $H_0: \mu = 0$. This is the shape of testing
whether a variance or a treatment effect that cannot be negative is zero. The
constrained maximum likelihood estimate is $\hat\mu = \max(\bar x, 0)$, and

$$-2\log\lambda = \begin{cases} n\bar x^2 & \bar x > 0 \\ 0 & \bar x \le 0 \end{cases}$$

Under $H_0$, $Z = \sqrt n\bar X$ is standard normal, so the statistic is $Z^2$
half the time and exactly 0 the other half. Its law is an equal mixture of a
point mass at 0 and $\chi^2_1$, for every $n$. Using the $\chi^2_1$ cutoff 3.84
gives size $\tfrac12 P(\chi^2_1 > 3.84) = 0.025$, half the nominal level. The
correct cutoff solves $\tfrac12 P(\chi^2_1 > c) = 0.05$, which is
$c = 1.645^2 = 2.71$.

**A support that depends on the parameter.** Let $X_1,\dots,X_n$ be i.i.d.
uniform on $(0,\theta)$, and test $\theta = \theta_0$. The likelihood is
$\theta^{-n}$ for $\theta \ge X_{(n)}$ and 0 otherwise, so
$\hat\theta = X_{(n)}$ and $\lambda = (X_{(n)}/\theta_0)^n$ when
$X_{(n)} \le \theta_0$. Under $H_0$,

$$P\bigl((X_{(n)}/\theta_0)^n \le u\bigr) = P\bigl(X_{(n)} \le \theta_0 u^{1/n}\bigr) = (u^{1/n})^n = u$$

so $\lambda$ is uniform on $(0,1)$ and $-2\log\lambda$ is exponential with mean
2, which is $\chi^2_2$, for every $n$. There is one parameter and the limit
has two degrees of freedom. Wilks' Taylor expansion fails because the
log-likelihood has no derivative at its maximum: the maximum sits at the
edge of the region where the likelihood is positive. Using the $\chi^2_1$
cutoff here rejects a true null 14.7% of the time.

## Where this sits in the book

The chapter connects backwards and forwards in specific ways:

- [Sufficiency and data reduction](/book/15-sufficiency-and-data-reduction):
  by the factorisation theorem, $L(\theta_1)/L(\theta_0)$ depends on the data
  only through a sufficient statistic, so the most powerful test always does
  too. Every example above reduced to $\bar x$, $S$, or $X_{(n)}$ for that
  reason.
- [Confidence intervals](/book/16-confidence-intervals): collecting the
  values $\mu_0$ that a uniformly most powerful one-sided test does not
  reject gives a one-sided confidence bound, and inverting the likelihood
  ratio test gives the likelihood interval.
- [Counts and categories](/book/20-counts-and-categories): Pearson's
  chi-square statistic is the score statistic for the multinomial, and the
  $G^2$ statistic is its likelihood ratio twin, so the whole trio reappears
  there.
- [Generalised linear models](/book/23-generalised-linear-models): the
  deviance comparisons of nested models are likelihood ratio tests, and the
  $z$ values printed beside each coefficient are Wald tests, with the
  parameterisation problem from the simulation above.

## Further reading

- [Penn State STAT 415, lesson 10](https://online.stat.psu.edu/stat415/Lesson10.html)
  works through power functions, sample-size calculations, and a recipe for
  Wald tests, with small numerical examples at this level.
- [Weber's Cambridge Part IB Statistics notes](http://www.statslab.cam.ac.uk/~rrw1/stats/Sa4.pdf)
  give short, clean proofs of the Neyman-Pearson lemma and a careful
  treatment of generalised likelihood ratio tests and their degrees of
  freedom.
- [MIT 18.650 lecture slides](https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/pages/lecture-slides/)
  present the Wald, likelihood ratio, and score tests side by side, with the
  asymptotic arguments written out.
- Wasserman, [All of Statistics](https://www.stat.cmu.edu/~larry/all-of-statistics/),
  chapter 10, covers the Wald test, the likelihood ratio test, and the
  Neyman-Pearson lemma compactly, and is a good bridge to the postgraduate
  tier.
- Wilks, [The large-sample distribution of the likelihood ratio for testing composite hypotheses](https://doi.org/10.1214/aoms/1177732360)
  (1938), the original three-page paper, readable once you have the Taylor
  argument above.
