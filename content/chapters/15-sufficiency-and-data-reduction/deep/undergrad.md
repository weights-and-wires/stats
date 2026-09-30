---
tier: undergrad
minutes: 26
sources:
  - title: "CMU 36-705 Intermediate Statistics (Wasserman), lecture notes 11: minimal sufficiency"
    url: "https://www.stat.cmu.edu/~larry/=stat705/Lecture11a.pdf"
  - title: "CMU 36-705 Intermediate Statistics (Wasserman), lecture notes 12: exponential families"
    url: "https://www.stat.cmu.edu/~larry/=stat705/Lecture12a.pdf"
  - title: "Cambridge Part IB Statistics, lecture notes by Dexter Chua"
    url: "https://dec41.user.srcf.net/notes/IB_L/statistics.pdf"
  - title: "MIT 18.655 Mathematical Statistics, lecture notes 6: Sufficiency"
    url: "https://ocw.mit.edu/courses/18-655-mathematical-statistics-spring-2016/resources/mit18_655s16_lecnote6"
---

The core tier stated the definition of sufficiency, used the factorisation
theorem as a shortcut, and proved Rao-Blackwell in one line. This page does
the work the core left implicit. It computes the conditional distribution of
the sample given the statistic in three models, so you see the definition
hold rather than take the factorisation theorem's word for it. It then shows
how to read a sufficient statistic off any exponential family, runs
Rao-Blackwell on three estimators with every variance computed, and ends with
what the discarded part of the data is good for when the model is wrong.

## The conditional distribution, computed three times

The definition says the law of $X = (X_1, \ldots, X_n)$ given $T = t$ must
not involve $\theta$. Here it is checked directly.

**Poisson.** Let $X_i \sim \text{Poisson}(\lambda)$ independently, and
$T = \sum_i X_i \sim \text{Poisson}(n\lambda)$. For counts
$x_1, \ldots, x_n$ with $\sum_i x_i = t$,

$$P(X = x \mid T = t) = \frac{\prod_i e^{-\lambda}\lambda^{x_i}/x_i!}{e^{-n\lambda}(n\lambda)^t/t!} = \frac{t!}{x_1!\cdots x_n!}\left(\frac{1}{n}\right)^{t}$$

Every $\lambda$ cancels. The answer is the multinomial distribution with $t$
trials and $n$ equally likely cells: given the total, the counts are what you
get by dropping $t$ balls into $n$ boxes at random. You can simulate that
without knowing $\lambda$, which is the operational meaning of sufficiency.

**Normal with known variance.** Let $X_i \sim N(\mu, \sigma_0^2)$ and
$T = \bar X$. Write $X = \bar X \mathbf{1} + R$, where $R_i = X_i - \bar X$ is
the vector of residuals. The pair $(\bar X, R)$ is jointly normal, and

$$\operatorname{Cov}(X_i - \bar X, \bar X) = \operatorname{Cov}(X_i, \bar X) - \operatorname{Var}(\bar X) = \frac{\sigma_0^2}{n} - \frac{\sigma_0^2}{n} = 0$$

Uncorrelated jointly normal variables are independent, so $R$ is independent
of $\bar X$. Also $\mathbb{E}[R_i] = \mu - \mu = 0$, and the covariance of $R$
involves only $\sigma_0^2$. So $R$ has a fixed law, free of $\mu$, and given
$\bar X = \bar x$ the sample is $\bar x\mathbf{1} + R$: a normal vector
centred at $\bar x\mathbf{1}$ with covariance
$\sigma_0^2(I - \mathbf{1}\mathbf{1}^\top/n)$. No $\mu$ appears.

**Uniform.** Let $X_i \sim U(0,\theta)$ and $M = \max_i X_i$, with density
$f_M(m) = n m^{n-1}/\theta^n$ on $(0,\theta)$. For a point $x$ with maximum
$m$, the ratio of the joint density to the density of $M$ is

$$\frac{\theta^{-n}}{n m^{n-1}\theta^{-n}} = \frac{1}{n}\cdot\frac{1}{m^{n-1}}$$

and reads as a recipe: pick which of the $n$ observations is the maximum,
each with probability $1/n$, and draw the other $n-1$ independently from
$U(0, m)$. Again $\theta$ has gone.

**Any i.i.d. model.** The order statistics
$X_{(1)} \le \cdots \le X_{(n)}$ are always sufficient. Given the sorted
values, and with a continuous distribution so ties have probability zero,
each of the $n!$ ways of assigning them to positions is equally likely,
whatever $\theta$ is. This is the school tier's "order does not matter",
stated for every i.i.d. model at once. Sufficiency becomes interesting only
when a statistic reduces the data further than sorting.

## Exponential families: reading the statistic off the density

A family of densities or mass functions is a **$k$-parameter exponential
family** if it can be written

$$f(x;\theta) = h(x)\,c(\theta)\exp\Big(\sum_{j=1}^k w_j(\theta)\,t_j(x)\Big)$$

with $h \ge 0$ free of $\theta$ and the support $\{x : h(x) > 0\}$ the same
for every $\theta$. For an i.i.d. sample the joint density is

$$\prod_i h(x_i) \cdot c(\theta)^n \exp\Big(\sum_{j=1}^k w_j(\theta) \sum_{i=1}^n t_j(x_i)\Big)$$

which is the factorisation with
$T = \big(\sum_i t_1(X_i), \ldots, \sum_i t_k(X_i)\big)$. The dimension of
$T$ is $k$ whatever the sample size. The table lists the families you meet
most often.

| Family | $t(x)$ | Sufficient statistic |
|---|---|---|
| Binomial$(m, p)$, $m$ known | $x$ | $\sum_i X_i$ |
| Geometric$(p)$ | $x$ | $\sum_i X_i$ |
| Exponential, rate $\lambda$ | $x$ | $\sum_i X_i$ |
| Gamma$(\alpha, \beta)$, both unknown | $(\log x,\ x)$ | $\big(\sum_i \log X_i,\ \sum_i X_i\big)$ |
| Beta$(a, b)$ | $(\log x,\ \log(1-x))$ | $\big(\sum_i \log X_i,\ \sum_i \log(1-X_i)\big)$ |
| Normal$(\mu, \sigma^2)$, both unknown | $(x,\ x^2)$ | $\big(\sum_i X_i,\ \sum_i X_i^2\big)$ |

To place a family in this form, take logarithms and sort the terms by what
they involve. For the normal with both parameters unknown,

$$\log f(x;\mu,\sigma^2) = \underbrace{-\tfrac12\log(2\pi\sigma^2) - \tfrac{\mu^2}{2\sigma^2}}_{\log c(\theta)} + \underbrace{\tfrac{\mu}{\sigma^2}}_{w_1(\theta)}\,x + \underbrace{\left(-\tfrac{1}{2\sigma^2}\right)}_{w_2(\theta)}\,x^2$$

Every term is either free of $x$, or a function of $\theta$ times a function
of $x$. Those functions of $x$, here $x$ and $x^2$, are the $t_j$. A term that
mixes $x$ and $\theta$ in any other way, such as $\log(1 + (x-\theta)^2)$,
means the family is not exponential in this parametrisation.

The gamma row says something the arithmetic mean cannot: to estimate the
shape of a gamma distribution you need the sum of logarithms, which is the
geometric mean in disguise. A report that gives only the mean and standard
deviation of gamma data has thrown away information about $\alpha$.

Three families show what happens outside this form.

- **Uniform$(0,\theta)$.** The support moves with $\theta$, so it is not an
  exponential family, and the sufficient statistic is the maximum rather than
  a sum.
- **Uniform$(\theta, \theta + 1)$.** The joint density is
  $\mathbf{1}\{\max_i x_i - 1 \le \theta \le \min_i x_i\}$, which depends on
  the data through the pair $(\min_i X_i, \max_i X_i)$. That pair is minimal
  sufficient: two numbers for one parameter, whatever $n$ is.
- **Cauchy location**, $f(x;\theta) = 1/\big(\pi(1 + (x-\theta)^2)\big)$. The
  likelihood ratio of two samples is a ratio of two degree-$2n$ polynomials in
  $\theta$, and it is constant in $\theta$ only when the two samples are
  rearrangements of each other. The minimal sufficient statistic is the full
  set of order statistics. No reduction beyond sorting is possible.

The contrast is systematic. Among families whose support does not depend on
$\theta$, essentially only exponential families have sufficient statistics of
fixed dimension, under smoothness conditions on the statistic. The research
tier's Going deeper page states that result, the Darmois-Koopman-Pitman
theorem, and proves a one-dimensional version of it.

## Rao-Blackwell, three times with the numbers

Each example starts from a crude unbiased estimator $W$, computes
$\varphi(T) = \mathbb{E}[W \mid T]$ from the conditional distributions above,
and compares variances.

**The probability of a zero count.** For Poisson data, estimate
$\tau(\lambda) = P(X = 0) = e^{-\lambda}$. The crude estimator is
$W = \mathbf{1}\{X_1 = 0\}$, unbiased with variance
$e^{-\lambda}(1 - e^{-\lambda})$. Given $T = t$, the multinomial result says
$X_1 \sim \text{Binomial}(t, 1/n)$, so

$$\varphi(T) = P(X_1 = 0 \mid T) = \left(1 - \frac{1}{n}\right)^{T}$$

To get its variance, use the probability generating function of
$T \sim \text{Poisson}(n\lambda)$, $\mathbb{E}[s^T] = e^{n\lambda(s-1)}$, at
$s = (1 - 1/n)^2$:

$$\mathbb{E}[\varphi(T)^2] = \exp\big(n\lambda((1-1/n)^2 - 1)\big) = e^{-2\lambda + \lambda/n}, \qquad \operatorname{Var}(\varphi(T)) = e^{-2\lambda}\big(e^{\lambda/n} - 1\big)$$

With $n = 10$ and $\lambda = 2$, the target is $e^{-2} \approx 0.1353$,
$\operatorname{Var}(W) \approx 0.1170$, and
$\operatorname{Var}(\varphi(T)) \approx 0.004055$: a reduction by a factor of
about 29. The plug-in maximum likelihood estimator $e^{-\bar X}$ averages
$0.1491$ here, so it is biased upwards by about $0.0137$, and its mean squared
error is about $0.00460$, larger than the Rao-Blackwellized estimator's
$0.00406$.

The Cramér-Rao bound for $e^{-\lambda}$ is
$\tau'(\lambda)^2/(n/\lambda) = e^{-2\lambda}\lambda/n \approx 0.003663$. The
estimator $\varphi(T)$ does not reach it, because $e^{\lambda/n} - 1 >
\lambda/n$ for every $\lambda > 0$. It is still the best unbiased estimator,
by the completeness argument of the postgraduate tier. The bound is a floor,
and a floor need not be attainable.

**The variance of a Bernoulli trial.** Estimate $\tau(p) = p(1-p)$ from $n$
Bernoulli trials. $W = X_1(1 - X_2)$ is unbiased, since the two tosses are
independent. Given $T = t$ heads, the heads sit in a uniformly random set of
$t$ positions, so

$$\varphi(T) = P(X_1 = 1,\ X_2 = 0 \mid T = t) = \frac{t}{n}\cdot\frac{n - t}{n - 1} = \frac{T(n - T)}{n(n-1)}$$

This is $\frac{n}{n-1}\bar X(1 - \bar X)$, which is the sample variance $S^2$
of the 0-1 data. Rao-Blackwell rediscovered the $n-1$ divisor from
[What makes an estimator good](/book/13-what-makes-an-estimator-good). With $n = 6$ and $p = 0.3$, the variance drops from $0.1659$ to
$0.00854$.

**The uniform endpoint.** Estimate $\theta$ from $U(0,\theta)$ data, starting
from $W = 2X_1$. Using the recipe above, $X_1$ equals $M$ with probability
$1/n$ and is otherwise uniform on $(0, M)$ with mean $M/2$, so

$$\mathbb{E}[X_1 \mid M] = \frac{M}{n} + \frac{n-1}{n}\cdot\frac{M}{2} = \frac{(n+1)M}{2n}, \qquad \varphi(M) = \frac{n+1}{n}M$$

From $\mathbb{E}[M] = n\theta/(n+1)$ and $\mathbb{E}[M^2] = n\theta^2/(n+2)$,
$\operatorname{Var}(\varphi(M)) = \theta^2/(n(n+2))$. With $n = 5$ the
variances are $\theta^2/3$ for $2X_1$, $\theta^2/15$ for $2\bar X$, and
$\theta^2/35$ for $\frac{6}{5}M$. Starting from $2\bar X$ instead of $2X_1$
gives the same $\varphi(M)$, which is a first hint of the uniqueness that
completeness guarantees.

**Why the statistic must be sufficient.** Condition on something that is not
sufficient and the result need not be a statistic at all. For independent
$N(\mu, 1)$ observations, $\mathbb{E}[X_1 \mid X_2] = \mu$: a perfect estimator
you cannot compute, because it depends on the unknown. Sufficiency is exactly
what makes $\mathbb{E}[W \mid T]$ free of $\theta$.

## A simulation you can run

The following code checks the first example by simulation: the crude and
improved estimators have the same mean, and very different spreads.

```python
import numpy as np

rng = np.random.default_rng(0)
n, lam, reps = 10, 2.0, 200_000
x = rng.poisson(lam, size=(reps, n))
t = x.sum(axis=1)

crude = (x[:, 0] == 0).astype(float)       # W = 1{X_1 = 0}
improved = (1 - 1 / n) ** t                # E[W | T]
plug_in = np.exp(-x.mean(axis=1))          # MLE, biased

print(np.exp(-lam))                        # target, about 0.1353
print(crude.mean(), crude.var())           # about 0.135, 0.117
print(improved.mean(), improved.var())     # about 0.135, 0.0041
print(plug_in.mean())                      # about 0.149
```

Change `lam` to 0.5 or 5 and rerun. The improvement factor changes, but the
improved estimator stays unbiased and never has larger variance, as the
theorem promises.

## When the model is wrong, the discarded part is the evidence

Sufficiency is a statement inside a model. If the model is wrong, the part of
the data that the sufficient statistic discards is exactly where the evidence
of the misfit lives. This is useful, not a flaw.

A clinic records the number of walk-in patients in 8 one-hour slots:
0, 7, 1, 9, 2, 0, 8, 1. Under a Poisson model, the total $T = 28$ is
sufficient for $\lambda$, with $\hat\lambda = 3.5$. But a Poisson count has
variance equal to its mean, and these counts swing from 0 to 9. The
dispersion statistic measures that:

$$D = \frac{\sum_i (x_i - \bar x)^2}{\bar x} = \frac{102}{3.5} \approx 29.1$$

Under the Poisson model $D$ is approximately $\chi^2_{n-1} = \chi^2_7$, whose
mean is 7. The upper-tail probability of 29.1 is about $0.00014$.

Sufficiency makes this test exact. Given $T = 28$, the counts are
multinomial with 28 trials and 8 equal cells whatever $\lambda$ is, so the
distribution of $D$ given $T$ is fully known with no unknown parameter left.
Simulating 400,000 multinomial draws gives a conditional p-value of about
$0.0002$, close to the chi-square approximation. Either way the Poisson model
is untenable: the slots are not alike, perhaps because mornings are busier.

The same thing happens with the normal model. Under normality,
$(\bar X, S^2)$ is sufficient, and the standardised residuals
$(X_i - \bar X)/S$ have a fixed law, the same for every $(\mu, \sigma^2)$, so
they carry no information about the parameters. That is exactly why
residual plots and normal quantile plots are useful: under the model they
should look like pure noise with a known shape, so any pattern in them, a
curve, a funnel, or one wild value, is evidence against the model rather than
information about the parameters. A report that keeps only $\bar x$ and $s$
has thrown away the one part of the data that could have shown the normal
model was wrong.

The general lesson is Fisher's. Use the sufficient statistic to estimate, and
use the conditional distribution of the data given it to check the model.
Conditioning on a sufficient statistic to remove an unknown parameter from a
test reappears in Fisher's exact test in
[Counts and categories](/book/20-counts-and-categories), where the table's
margins play the role of $T$.

## Where sufficiency reappears in this book

Sufficiency is a quiet organising idea for much of the rest of the book.

- [Confidence intervals](/book/16-confidence-intervals). The pivots are
  built from sufficient statistics: $\bar X$ and $S^2$ for the normal, the
  count for the binomial. An interval built from an insufficient statistic
  pays for the discarded data: for a normal mean with known $\sigma$, the
  interval built from $X_1$ alone is $\sqrt n$ times longer than the one
  built from $\bar X$.
- [The Bayesian account](/book/17-the-bayesian-account). If
  $f(x;\theta) = g(T(x),\theta)h(x)$, the posterior is
  $\pi(\theta \mid x) \propto \pi(\theta)g(T(x),\theta)$, since $h(x)$ cancels
  in the normalising constant. The posterior depends on the data only through
  $T$. When $g$ has the exponential family form, a prior of the same shape
  in $\theta$ gives a posterior of that shape too, which is where conjugate
  priors come from.
- [Optimal tests](/book/19-optimal-tests). The Neyman-Pearson likelihood
  ratio $f(x;\theta_1)/f(x;\theta_0) = g(T,\theta_1)/g(T,\theta_0)$ is a
  function of $T$, so the most powerful test rejects for extreme values of
  the sufficient statistic.
- [The linear model](/book/22-the-linear-model). For
  $y \sim N(X\beta, \sigma^2 I)$ with a fixed design $X$, the pair
  $(X^\top y,\ y^\top y)$ is sufficient for $(\beta, \sigma^2)$. Least squares
  uses nothing else.
- [Generalised linear models](/book/23-generalised-linear-models). With the
  canonical link, $X^\top y$ is sufficient for the coefficients, which is why
  the likelihood equations match the fitted totals to the observed totals.
- [Resampling and rank methods](/book/24-resampling-and-rank-methods).
  Permutation tests condition on the order statistics, the sufficient
  statistic for the i.i.d. model with no further assumptions.

## Further reading

- [CMU 36-705, lecture notes 11](https://www.stat.cmu.edu/~larry/=stat705/Lecture11a.pdf).
  Wasserman's notes on minimal sufficiency, with the likelihood-ratio
  criterion worked on several families.
- [CMU 36-705, lecture notes 12](https://www.stat.cmu.edu/~larry/=stat705/Lecture12a.pdf).
  Exponential families in canonical form, and why their sufficient statistics
  have fixed dimension.
- [Cambridge Part IB Statistics notes](https://dec41.user.srcf.net/notes/IB_L/statistics.pdf).
  Student-written notes of the Cambridge course. The chapter on estimation
  covers sufficiency, Rao-Blackwell, and the Poisson zero-count example in a
  compact form.
- [MIT 18.655, lecture notes 6](https://ocw.mit.edu/courses/18-655-mathematical-statistics-spring-2016/resources/mit18_655s16_lecnote6).
  Graduate notes that restate this page's conditional-distribution checks as
  theorems. Read them before the postgraduate tier.
