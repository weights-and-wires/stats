---
tier: undergrad
minutes: 26
sources:
  - title: "MIT OCW 18.05, Reading 13a: Bayesian updating with continuous priors"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class13-prep-a_pdf/"
  - title: "MIT OCW 18.05, Reading 14: Continuous data with continuous priors"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/mit18_05_s22_class14-prep.pdf"
  - title: "MIT OCW 18.05, Reading 16a: Choosing priors and probability intervals"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class16-prep-a_pdf/"
  - title: "Gelman, Carlin, Stern, Dunson, Vehtari, and Rubin, Bayesian Data Analysis, 3rd edition, chapters 2 and 5 (free PDF)"
    url: "http://www.stat.columbia.edu/~gelman/book/BDA3.pdf"
  - title: "Wasserman, All of Statistics, chapter 11"
    url: "https://link.springer.com/book/10.1007/978-0-387-21736-9"
  - title: "Johnson, Ott, and Dogucu, Bayes Rules!, chapter 3"
    url: "https://www.bayesrulesbook.com/chapter-3"
---

The core tier stated the conjugate posteriors and the loss that each point
estimate minimises, and proved one of those facts. This page derives the
rest. It completes the square that produces the normal-normal posterior,
computes the marginal likelihood and the predictive distribution that the core
named but did not use, proves which loss the median and the quantiles
minimise, and then breaks the method on purpose, four times, with numbers.
It ends with a computation you can run and an extended example in which
Bayesian shrinkage changes a league table.

## Completing the square: the normal-normal posterior derived

Let $X_1,\dots,X_n$ be i.i.d. $N(\theta,\sigma^2)$ with $\sigma^2$ known, and
give $\theta$ the prior $N(\mu_0,\tau_0^2)$. The first step is to reduce the
likelihood. Adding and subtracting $\bar x$ inside each square gives

$$\sum_{i=1}^n (x_i-\theta)^2 = \sum_{i=1}^n (x_i-\bar x)^2 + n(\bar x-\theta)^2$$

because the cross term $2(\bar x-\theta)\sum_i(x_i-\bar x)$ is zero. The first
sum does not involve $\theta$, so

$$L(\theta \mid x) \propto \exp\left(-\frac{n(\theta-\bar x)^2}{2\sigma^2}\right)$$

and the data reach the posterior only through $\bar x$. That is the
sufficiency of $\bar x$ from [sufficiency and data reduction](/book/15-sufficiency-and-data-reduction),
showing up as algebra.

Multiply by the prior density and collect the terms in $\theta$ in the
exponent:

$$-\frac12\left[\left(\frac{1}{\tau_0^2}+\frac{n}{\sigma^2}\right)\theta^2 - 2\theta\left(\frac{\mu_0}{\tau_0^2}+\frac{n\bar x}{\sigma^2}\right)\right] + \text{const}$$

Write this as $-\tfrac12(A\theta^2 - 2B\theta)$. Completing the square,
$A\theta^2 - 2B\theta = A(\theta - B/A)^2 - B^2/A$, and the last term is a
constant. What remains is the kernel of a normal density with mean $B/A$ and
variance $1/A$:

$$\mu_n = \frac{B}{A} = \frac{\mu_0/\tau_0^2 + n\bar x/\sigma^2}{1/\tau_0^2 + n/\sigma^2}, \qquad \tau_n^2 = \frac1A = \left(\frac{1}{\tau_0^2}+\frac{n}{\sigma^2}\right)^{-1}$$

which is the posterior the core tier stated. Two rewritings make it easier to
reason with.

**The prior as pseudo-data.** Define $n_0 = \sigma^2/\tau_0^2$. Then

$$\mu_n = \frac{n_0\mu_0 + n\bar x}{n_0 + n}, \qquad \tau_n^2 = \frac{\sigma^2}{n_0+n}$$

so the prior behaves exactly like $n_0$ earlier observations with mean
$\mu_0$. This is the normal counterpart of the beta prior's $a+b$ acting as a
prior sample size.

**The posterior mean as shrinkage.** Rearranging the same expression,

$$\mu_n = \bar x - B_n(\bar x - \mu_0), \qquad B_n = \frac{\sigma^2/n}{\sigma^2/n + \tau_0^2}$$

The estimate starts at $\bar x$ and moves a fraction $B_n$ of the way back to
$\mu_0$. The shrinkage factor $B_n$ is the share of the total variance that is
sampling noise. When the data are noisy compared with the spread of the prior,
$B_n$ is near 1 and the estimate stays near $\mu_0$. When they are precise, it
is near 0. The postgraduate tier estimates $B_n$ from the data themselves, and
the result is the James-Stein estimator.

## The marginal likelihood and the predictive distribution

The core tier called $m(x) = \int L(\theta \mid x)\pi(\theta)\,d\theta$ a
normalising constant. It is also the probability model for the data with
$\theta$ averaged out, which makes it the object you need for prediction and
for comparing models.

**Beta-binomial.** With a $\text{Beta}(a,b)$ prior and $X \mid \theta \sim \text{Binomial}(n,\theta)$,

$$m(x) = \int_0^1 \binom nx \theta^{x}(1-\theta)^{n-x}\,\frac{\theta^{a-1}(1-\theta)^{b-1}}{B(a,b)}\,d\theta = \binom nx \frac{B(a+x,\,b+n-x)}{B(a,b)}$$

because the integrand is an unnormalised $\text{Beta}(a+x, b+n-x)$ density.
With a uniform prior, $a=b=1$, this becomes
$\binom nx \frac{x!\,(n-x)!}{(n+1)!} = \frac{1}{n+1}$ for every $x$: before any
data, each count from 0 to $n$ is equally likely. That is the calculation in
the argument Thomas Bayes used in his essay to justify the uniform prior.

**Predicting the next trial.** The probability that trial $n+1$ is a success,
given the first $n$, averages $\theta$ over the posterior:

$$P(X_{n+1}=1 \mid x) = \int_0^1 \theta\,\pi(\theta \mid x)\,d\theta = \frac{a+x}{a+b+n}$$

With $a=b=1$ this is Laplace's rule of succession, $(x+1)/(n+2)$. After 10
successes in 10 trials it predicts $11/12$ for the next one, not 1. The
posterior mean is not only a point estimate; it is the forecast.

**Predicting a normal observation.** In the normal-normal model, a future
observation is $X_{\text{new}} = \theta + \varepsilon$ with
$\varepsilon \sim N(0,\sigma^2)$ independent of $\theta$ given the data. The
sum of two independent normals is normal, so

$$X_{\text{new}} \mid x \sim N(\mu_n,\ \sigma^2 + \tau_n^2)$$

The predictive variance has two parts: the noise in a single observation,
which no amount of data removes, and your remaining uncertainty about
$\theta$, which shrinks like $1/n$. A 95% prediction interval is therefore
never narrower than $\mu_n \pm 1.96\sigma$, however large $n$ grows.

**Gamma-Poisson.** With $Y \mid \theta \sim \text{Poisson}(\theta e)$ for a
known exposure $e$ and $\theta \sim \text{Gamma}(a,b)$, integrating out
$\theta$ gives a negative binomial distribution,

$$m(y) = \frac{\Gamma(a+y)}{\Gamma(a)\,y!}\left(\frac{b}{b+e}\right)^{a}\left(\frac{e}{b+e}\right)^{y}$$

with mean $ea/b$ and variance $ea/b + e^2a/b^2$. The second term is the extra
variation that comes from $\theta$ differing between units. Count data with
variance larger than the mean, which is common, is what this marginal model
predicts.

**Normal with unknown variance.** Put a prior on the precision
$\omega = 1/\sigma^2 \sim \text{Gamma}(a_0, b_0)$, and given $\omega$ let
$\theta \sim N(\mu_0, 1/(\kappa_0\omega))$, so $\kappa_0$ plays the part of a
prior sample size. The same completing of the square, followed by collecting
powers of $\omega$, shows the posterior has the same form with

$$\kappa_n = \kappa_0 + n, \quad \mu_n = \frac{\kappa_0\mu_0 + n\bar x}{\kappa_n}, \quad a_n = a_0 + \frac n2, \quad b_n = b_0 + \frac12\sum_i(x_i-\bar x)^2 + \frac{\kappa_0 n(\bar x-\mu_0)^2}{2\kappa_n}$$

Integrating $\omega$ out of the joint posterior gives a $t$ distribution for
$\theta$ with $2a_n$ degrees of freedom, centre $\mu_n$, and squared scale
$b_n/(a_n\kappa_n)$. The predictive for a fresh observation is $t$ with the
same degrees of freedom and centre and squared scale
$b_n(\kappa_n+1)/(a_n\kappa_n)$. Estimating $\sigma$ fattens the tails of
both, which is the Bayesian counterpart of replacing $z$ by $t$. In the limit
$\kappa_0 \to 0$, $a_0 \to -1/2$, $b_0 \to 0$, which corresponds to the
improper prior $\pi(\theta,\sigma) \propto 1/\sigma$, the degrees of freedom
become $n-1$ and the squared scale becomes $s^2/n$, so the 95% credible
interval is exactly the $t$ confidence interval. The postgraduate tier shows
that a different "uninformative" prior breaks this agreement.

## Proving which loss each summary minimises

The core tier proved that the posterior mean minimises expected squared error.
Here are the other cases, with $F$ the posterior distribution function and
$\pi(\theta \mid x)$ its density.

**Absolute error gives the median.** For a constant $c$,

$$g(c) = \mathbb{E}\big[\,|\theta-c|\,\big|\,x\big] = \int_{-\infty}^{c}(c-\theta)\,\pi(\theta\mid x)\,d\theta + \int_{c}^{\infty}(\theta-c)\,\pi(\theta\mid x)\,d\theta$$

Differentiate under the integral. The terms from moving the limits vanish
because each integrand is zero at $\theta = c$, which leaves

$$g'(c) = F(c) - \big(1-F(c)\big) = 2F(c) - 1$$

This is negative below the median and positive above it, so $g$ is minimised
where $F(c) = 1/2$.

**Asymmetric loss gives a quantile.** Suppose under-estimating costs $k_1$ per
unit and over-estimating costs $k_2$ per unit. The same calculation gives
$g'(c) = k_2F(c) - k_1\big(1-F(c)\big)$, which is zero when

$$F(c) = \frac{k_1}{k_1+k_2}$$

So the Bayes estimate is the $k_1/(k_1+k_2)$ quantile of the posterior. A
pharmacy that loses three times as much from running out of a drug as from
over-ordering should stock to the 75% quantile of its posterior for demand,
not to the mean. The median is the symmetric case, $k_1 = k_2$.

**Zero-one loss gives the mode, in a limit.** Take the loss to be 1 if
$|\theta - c| > \varepsilon$ and 0 otherwise. The expected loss is
$1 - P(|\theta-c| \le \varepsilon \mid x)$, which for small $\varepsilon$ is
about $1 - 2\varepsilon\,\pi(c \mid x)$. It is minimised by making
$\pi(c \mid x)$ as large as possible, which is the mode. The statement is only
exact as $\varepsilon \to 0$, which is why the mode is the weakest-founded of
the three summaries.

For the call-centre posterior from the core tier, $\text{Beta}(49,11)$, the
three summaries are mean $0.817$, median $0.820$, and mode $48/58 \approx 0.828$.
The posterior is skewed to the left, so the mean is pulled furthest into the
long tail.

**Which interval.** The core tier used the equal-tailed interval, cutting
$2.5\%$ from each end. Another choice is the highest posterior density (HPD)
interval, the shortest interval holding $95\%$. To find it, minimise $U - L$
subject to $F(U) - F(L) = 0.95$. A Lagrange multiplier gives the condition
$\pi(U \mid x) = \pi(L \mid x)$: for a single-peaked posterior, the shortest
interval has equal density at its two ends. For $\text{Beta}(49,11)$ the
equal-tailed interval is $(0.710, 0.903)$ and the HPD interval is
$(0.718, 0.909)$, slightly shorter. For a strongly skewed posterior the
difference is larger. The HPD interval has a cost: it is not preserved under a
change of parameter, while the equal-tailed interval is, because quantiles
transform with any increasing function.

## Four failures, each with numbers

The core tier listed the assumptions. Each case below makes one of them fail
in a way you can compute.

**An improper prior that stays improper.** Haldane's prior
$\pi(\theta) \propto \theta^{-1}(1-\theta)^{-1}$ is the $\text{Beta}(0,0)$ limit,
and it is sometimes used as the "least informative" prior for a proportion.
Observe $x = 0$ successes in $n = 10$ trials. The posterior kernel is
$\theta^{-1}(1-\theta)^{9}$, and near zero the integral
$\int_0 \theta^{-1}\,d\theta$ diverges. There is no posterior at all. With
$1 \le x \le n-1$ the same prior gives the proper posterior
$\text{Beta}(x, n-x)$. Whether an improper prior works depends on the data you
happened to see, not only on the model.

**A prior that conflicts with the data.** Take $\sigma = 1$, $n = 4$ (so the
standard error is $0.5$), a $N(0,1)$ prior, and an observed $\bar x = 5$, ten
standard errors from the prior mean. The conjugate posterior is
$N(4.0,\ 0.447^2)$, with 95% interval $(3.12, 4.88)$. That interval excludes
the sample mean itself, and it is narrower than both the prior and the
likelihood, although the two flatly disagree. Replace the prior by a Cauchy
distribution with the same centre and scale. The posterior, found on a grid
below, has mean $4.90$ and interval $(3.91, 5.89)$. The heavy-tailed prior
yields to the data when they conflict, and when they agree it behaves almost
the same as the normal prior: with $\bar x = 1$, the same grid code with
`pdf(1.0)` in place of `pdf(5.0)` shows both give a posterior mean of
$0.80$. A normal prior cannot tell agreement from conflict, because its tails
fall off so fast that it treats a value ten standard deviations out as
essentially impossible.

**Observations that are not independent.** Suppose 40 survey responses come
from households in the same few streets, and any two responses have
correlation $0.1$. Then

$$\operatorname{Var}(\bar X) = \frac{\sigma^2}{n}\big(1 + (n-1)\rho\big) = \frac{\sigma^2}{40}(1 + 3.9) = 4.9\,\frac{\sigma^2}{40}$$

A posterior computed as if the responses were independent is too narrow by a
factor of $\sqrt{4.9} \approx 2.2$. The data carry the information of about
$40/4.9 \approx 8$ independent responses. The Bayesian machinery is exact for
the model you give it, and it cannot notice that the model is wrong.

**A flat prior that is not uninformative.** A uniform prior on a defect rate
$\theta$ says $P(\theta > 0.5) = 0.5$, a strong claim about a process expected
to fail rarely, and $P(\theta < 0.01) = 0.01$. Flatness also depends on the
scale. If $\theta$ is uniform, the log-odds $\phi = \log\{\theta/(1-\theta)\}$
has the logistic density $e^{\phi}/(1+e^{\phi})^2$, which peaks at $\phi = 0$
and falls away on both sides. A prior cannot be flat in every
parameterisation at once. The postgraduate tier's Jeffreys prior is one
answer to that problem.

## Computing a posterior on a grid, and checking its coverage

When no conjugate prior fits, a one-parameter posterior can be computed on a
fine grid. The following code reproduces the Cauchy-prior result from the
section above:

```python
import numpy as np
from scipy import stats

theta = np.linspace(-10, 15, 200_001)        # grid over the parameter
dx = theta[1] - theta[0]
prior = stats.cauchy(0, 1).pdf(theta)        # heavy-tailed prior
like = stats.norm(theta, 0.5).pdf(5.0)       # xbar = 5, standard error 0.5
post = prior * like
post /= post.sum() * dx                      # divide by m(x), numerically

mean = (theta * post).sum() * dx
cdf = np.cumsum(post) * dx
lo, hi = theta[np.searchsorted(cdf, [0.025, 0.975])]
print(mean, lo, hi)                          # about 4.90, 3.91, 5.89
```

Grids stop working beyond three or four parameters, because the number of
points grows exponentially with dimension. That is the reason Markov chain
Monte Carlo exists, and the research tier follows it.

You can also ask a frequentist question of a Bayesian interval: if $\theta$ is
held fixed and the experiment repeated, how often does the 95% credible
interval contain it? For a uniform prior and $n = 20$ trials, the coverage can
be computed exactly by summing binomial probabilities:

```python
import numpy as np
from scipy import stats

n = 20
x = np.arange(n + 1)
lo = stats.beta(1 + x, 1 + n - x).ppf(0.025)  # interval for each possible x
hi = stats.beta(1 + x, 1 + n - x).ppf(0.975)

for theta in [0.5, 0.1, 0.05, 0.01]:
    covered = (lo <= theta) & (theta <= hi)
    print(theta, stats.binom(n, theta).pmf(x)[covered].sum())
```

The coverages are $0.959$, $0.957$, $0.925$, and $0.818$. Near the boundary
the interval under-covers badly. At $\theta = 0.01$, the count $x = 0$ occurs
with probability $0.818$ and its interval contains $0.01$, but $x = 1$ occurs
with probability $0.165$ and its interval starts at $0.0117$, slightly above the
truth.

There is a precise sense in which the credible interval is still honest. If
you average this coverage over $\theta$ drawn from the uniform prior, the
answer is exactly $0.95$. A credible interval is calibrated on average over
the prior. A confidence interval, from [confidence intervals](/book/16-confidence-intervals),
is calibrated at every fixed $\theta$. Those are different guarantees, and the
code shows the gap between them.

## An extended example: ranking hospitals by infection rate

A health authority compares five hospitals on infections acquired during a
stay, per 1,000 patient-days. Hospital $i$ has exposure $e_i$ (thousands of
patient-days) and $y_i$ infections. Model $y_i \mid \theta_i \sim \text{Poisson}(\theta_i e_i)$,
where $\theta_i$ is the hospital's true rate, and give each $\theta_i$ the
prior $\text{Gamma}(6, 3)$, with mean $2.0$ and 95% interval $(0.73, 3.89)$.
The prior summarises rates seen across many hospitals in earlier years.

The gamma-Poisson update with exposure is the core tier's update with $n$
replaced by $e_i$: the posterior is $\text{Gamma}(6+y_i,\ 3+e_i)$. Its mean
rewrites as a weighted average of the raw rate and the prior mean,

$$\mathbb{E}[\theta_i \mid y_i] = \frac{6+y_i}{3+e_i} = w_i\,\frac{y_i}{e_i} + (1-w_i)\,2.0, \qquad w_i = \frac{e_i}{3+e_i}$$

so a hospital's own data get more weight the more patient-days it has. The
results are in the following table:

| Hospital | $e_i$ | $y_i$ | Raw rate | Weight $w_i$ | Posterior mean | 95% credible interval | $P(\theta_i > 2.5)$ |
|---|---|---|---|---|---|---|---|
| A | 0.8 | 0 | 0.00 | 0.21 | 1.58 | (0.58, 3.07) | 0.09 |
| B | 2.5 | 9 | 3.60 | 0.45 | 2.73 | (1.53, 4.27) | 0.60 |
| C | 6.0 | 10 | 1.67 | 0.67 | 1.78 | (1.02, 2.75) | 0.06 |
| D | 12.0 | 36 | 3.00 | 0.80 | 2.80 | (2.02, 3.71) | 0.75 |
| E | 20.0 | 38 | 1.90 | 0.87 | 1.91 | (1.39, 2.52) | 0.03 |

Three things happen that the raw rates hide.

**The league table changes.** On raw rates, B is the worst hospital. After
shrinkage, D is: its rate of $3.0$ rests on $12{,}000$ patient-days, while
B's $3.6$ rests on $2{,}500$ and is pulled almost halfway back to $2.0$. The
last column says the same thing as a probability. The chance that D's true
rate exceeds $2.5$ is $0.75$, against $0.60$ for B.

**A perfect record is not evidence of a perfect hospital.** Hospital A had no
infections, but its exposure is so small that zero is unremarkable. The
marginal probability of a zero count at $e = 0.8$ is
$(3/3.8)^6 \approx 0.24$, even for a hospital with an ordinary rate. Its
posterior mean, $1.58$, is below average but nowhere near zero.

**The prior is doing identifiable work.** The weights $w_i$ make the
influence of the prior explicit, hospital by hospital, and a reader can check
how much each conclusion depends on it. The prior's parameters could
themselves be estimated from the five counts, using the negative binomial
marginal from the second section. That move is empirical Bayes, and the
postgraduate tier shows it is the idea behind the James-Stein estimator.

Ranking many units on noisy rates is a multiple-comparison problem in
disguise, because the unit at the top of a raw league table is
disproportionately likely to be there by luck. The chapter
[many tests at once](/book/21-many-tests-at-once) treats the testing version,
and [model selection and regularisation](/book/25-model-selection-and-regularisation)
shows that ridge regression is this same shrinkage with a normal prior on
regression coefficients.

## Further reading

- [MIT OCW 18.05, Reading 14](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/mit18_05_s22_class14-prep.pdf).
  The normal-normal update worked from the table method up, with the
  precision-weighted form of the posterior mean.
- [MIT OCW 18.05, Reading 16a](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class16-prep-a_pdf/).
  Choosing priors and building probability intervals, with the sensitivity of
  the posterior to the prior shown on examples.
- [Gelman and coauthors, Bayesian Data Analysis, 3rd edition](http://www.stat.columbia.edu/~gelman/book/BDA3.pdf).
  Chapter 2 covers single-parameter models, including the predictive
  distribution and the rate-with-exposure model used for the hospitals, and
  chapter 5 is the standard treatment of hierarchical shrinkage.
- [Wasserman, All of Statistics](https://link.springer.com/book/10.1007/978-0-387-21736-9).
  Chapter 11 is a compact, frequentist-minded account of Bayesian inference,
  including the coverage of credible intervals and the flat-prior problem.
- [Bayes Rules!, chapter 3](https://www.bayesrulesbook.com/chapter-3).
  The beta-binomial model with the prior, likelihood, and posterior plotted
  side by side, and a careful look at how the prior's effective sample size
  shapes the answer.
