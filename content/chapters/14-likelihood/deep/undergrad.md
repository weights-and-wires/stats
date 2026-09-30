---
tier: undergrad
minutes: 26
sources:
  - title: "MIT 18.650 Statistics for Applications, Fall 2016 (maximum likelihood lecture slides)"
    url: "https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/"
  - title: "Wasserman, 36-705 Intermediate Statistics, lecture notes 15 (asymptotic theory of the MLE)"
    url: "https://www.stat.cmu.edu/~larry/=stat705/"
  - title: "MIT 18.05 Reading 10b, Maximum likelihood estimates"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class10-prep-b_pdf/"
  - title: "Wasserman, All of Statistics, companion page"
    url: "https://www.stat.cmu.edu/~larry/all-of-statistics/"
---

## The normal model in full: two score equations and a global maximum

The core tier set the normal score equations to zero and reported
$\hat\mu = \bar x$ and $\hat\sigma^2 = n^{-1}\sum_i(x_i - \bar x)^2$. Two things
were left unchecked: that this stationary point is a maximum, and that it is the
highest point anywhere, not only locally.

Write $v = \sigma^2$ so that the second parameter appears without a square. The
log-likelihood is

$$\ell(\mu, v) = -\frac n2\ln(2\pi) - \frac n2\ln v - \frac{1}{2v}\sum_{i=1}^n (x_i - \mu)^2$$

and the two components of the score are

$$\frac{\partial\ell}{\partial\mu} = \frac{1}{v}\sum_{i=1}^n (x_i - \mu), \qquad \frac{\partial\ell}{\partial v} = -\frac{n}{2v} + \frac{1}{2v^2}\sum_{i=1}^n (x_i - \mu)^2$$

The first vanishes only at $\mu = \bar x$. Substituting that into the second
gives $v = n^{-1}\sum_i (x_i - \bar x)^2 = \hat v$.

**The local check.** The second derivatives are
$\partial^2\ell/\partial\mu^2 = -n/v$,
$\partial^2\ell/\partial\mu\,\partial v = -v^{-2}\sum_i(x_i - \mu)$, and
$\partial^2\ell/\partial v^2 = n/(2v^2) - v^{-3}\sum_i (x_i - \mu)^2$. At
$(\bar x, \hat v)$ the cross term is zero, because $\sum_i (x_i - \bar x) = 0$,
and the last entry is $n/(2\hat v^2) - n\hat v/\hat v^3 = -n/(2\hat v^2)$. The
Hessian is

$$\begin{bmatrix} -n/\hat v & 0 \\ 0 & -n/(2\hat v^2) \end{bmatrix}$$

which is negative definite, so the point is a strict local maximum.

**The global check.** A local maximum of a function of two variables need not be
the global one, so a separate argument is needed. For any fixed $v$, the
identity $\sum_i (x_i - \mu)^2 = \sum_i (x_i - \bar x)^2 + n(\bar x - \mu)^2$
shows that $\ell(\mu, v) \le \ell(\bar x, v)$. So it is enough to maximise the
*profile* log-likelihood

$$\ell_p(v) = \ell(\bar x, v) = \text{const} - \frac n2 \ln v - \frac{n\hat v}{2v}$$

Its derivative, $-n/(2v) + n\hat v/(2v^2)$, is positive for $v < \hat v$ and
negative for $v > \hat v$. So $\hat v$ is the unique global maximiser whenever
$\hat v > 0$, which holds unless every observation is identical.

**What the Hessian gives you.** Dividing the negative Hessian by $n$ and taking
the expectation gives the Fisher information matrix for one observation,
$\operatorname{diag}\big(1/\sigma^2,\ 1/(2\sigma^4)\big)$. Its inverse gives the
large-sample standard errors $\hat\sigma/\sqrt n$ for $\hat\mu$ and
$\hat\sigma^2\sqrt{2/n}$ for $\hat\sigma^2$. The exact variance of
$\hat\sigma^2$ under normality is $2(n-1)\sigma^4/n^2$, which agrees to first
order. The zero off-diagonal entry says that the two estimates are
asymptotically uncorrelated. Under normality they are in fact exactly
independent, a result [Sampling distributions](/book/11-sampling-distributions)
proves.

## When the score equation has no closed form: gamma rainfall by Newton's method

The core tier's three models all had score equations you could solve by
algebra. Most models do not, and the gamma distribution is the standard example.
This section finds its maximum likelihood estimate for the six rainfall values
from the previous chapter, 3.2, 5.1, 2.8, 6.4, 4.0, and 3.9 millimetres, and
compares the result with the method of moments.

**The score equations.** With shape $\alpha$ and scale $\beta$, the density is
$x^{\alpha - 1}e^{-x/\beta}/\big(\Gamma(\alpha)\beta^\alpha\big)$, so

$$\ell(\alpha, \beta) = (\alpha - 1)\sum_{i=1}^n \ln x_i - \frac{1}{\beta}\sum_{i=1}^n x_i - n\alpha\ln\beta - n\ln\Gamma(\alpha)$$

Setting $\partial\ell/\partial\beta = -n\alpha/\beta + \sum_i x_i/\beta^2$ to zero
gives $\beta = \bar x/\alpha$. Substituting this into
$\partial\ell/\partial\alpha = \sum_i \ln x_i - n\ln\beta - n\psi(\alpha)$, where
$\psi = \Gamma'/\Gamma$ is the digamma function, leaves one equation in one
unknown:

$$\ln\alpha - \psi(\alpha) = \ln\bar x - \frac1n\sum_{i=1}^n \ln x_i$$

The right side, call it $s$, is at least 0 by Jensen's inequality, and positive
unless all observations are equal. The left side decreases from $+\infty$ to 0
as $\alpha$ runs from 0 to $\infty$, so the equation has exactly one root. No
formula gives it.

**Newton's method.** To solve $g(\alpha) = 0$, iterate
$\alpha_{k+1} = \alpha_k - g(\alpha_k)/g'(\alpha_k)$. Here
$g(\alpha) = \ln\alpha - \psi(\alpha) - s$ and $g'(\alpha) = 1/\alpha - \psi'(\alpha)$,
with $\psi'$ the trigamma function. A good starting point comes from the
approximation $\ln\alpha - \psi(\alpha) \approx 1/(2\alpha)$, which gives
$\alpha_0 = 1/(2s)$. The following code runs the iteration and computes standard
errors from the information matrix.

```python
import numpy as np
from scipy.special import digamma, polygamma

x = np.array([3.2, 5.1, 2.8, 6.4, 4.0, 3.9])
n, s = len(x), np.log(x.mean()) - np.log(x).mean()
a = 1 / (2 * s)          # start from ln(a) - digamma(a), roughly 1/(2a)
for _ in range(5):       # Newton steps on the profile score for the shape
    a -= (np.log(a) - digamma(a) - s) / (1 / a - polygamma(1, a))
b = x.mean() / a
info = n * np.array([[polygamma(1, a), 1 / b], [1 / b, a / b**2]])
se = np.sqrt(np.diag(np.linalg.inv(info)))
print(a, b, se)
```

Here $\bar x = 4.2333$, the mean of the logarithms is $1.40426$, and
$s = 0.038726$, so $\alpha_0 = 12.91$. Newton's method gives 13.0735 after one
step and 13.07555 after two, after which the digits stop changing. The estimates
are $\hat\alpha \approx 13.08$ and $\hat\beta = \bar x/\hat\alpha \approx 0.324$.

**The comparison with moments.** The core tier of the previous chapter found
$\hat\alpha \approx 12.31$ and $\hat\beta \approx 0.344$ by the method of
moments, with the divide-by-$n$ variance $\hat\sigma^2 \approx 1.456$. Both fits
reproduce the sample mean, $\hat\alpha\hat\beta = \bar x$, and they differ in
shape, although the maximum likelihood shape, 13.08, is not far from the moment
value. The maximum likelihood fit uses the logarithms of the data through $s$,
and the method of moments uses the squares through $\hat\sigma^2$.

**The standard errors.** The information matrix for the gamma is
$n\begin{bmatrix}\psi'(\alpha) & 1/\beta \\ 1/\beta & \alpha/\beta^2\end{bmatrix}$,
and at the maximum the observed information equals it exactly. Inverting at
the estimates gives standard errors of about 7.45 for $\hat\alpha$ and 0.188 for
$\hat\beta$, with an estimated correlation of $-0.98$. A shape estimate of 13
with a standard error of 7 says that six observations barely constrain the
shape at all. The strong negative correlation says the data pin down the
product $\alpha\beta$ much better than either factor.

That second point has a clean form. Reparameterise by the mean
$\mu = \alpha\beta$ and the shape $\alpha$. The information matrix becomes
$n\operatorname{diag}\big(\alpha/\mu^2,\ \psi'(\alpha) - 1/\alpha\big)$, so $\mu$
and $\alpha$ are *orthogonal* parameters. The standard error of $\hat\mu$ is
$\hat\mu/\sqrt{n\hat\alpha} \approx 0.478$ mm, smaller than the model-free
$s/\sqrt n \approx 0.540$ mm because the fitted gamma is less spread out than
the raw sample variance suggests.

## Why the variance is one over the total information

The core tier stated the asymptotic normal law. The idea behind it takes three
lines, and every ingredient can be checked by hand on the exponential model.

**Step 1: expand the score.** The estimate solves $\ell'(\hat\theta) = 0$. A
first-order Taylor expansion around the true $\theta$ gives
$0 \approx \ell'(\theta) + (\hat\theta - \theta)\,\ell''(\theta)$, so

$$\hat\theta - \theta \approx \frac{\ell'(\theta)}{-\ell''(\theta)}$$

**Step 2: the numerator.** The score is a sum of $n$ independent terms, one per
observation. For the exponential, the term is
$\partial_\lambda \ln(\lambda e^{-\lambda X}) = 1/\lambda - X$. Its mean is
$1/\lambda - \mathbb{E}[X] = 0$, and its variance is
$\operatorname{Var}(X) = 1/\lambda^2$. So the score has mean 0 and variance
$n/\lambda^2$.

**Step 3: the denominator.** Each term of $-\ell''$ is $1/\lambda^2$, so
$-\ell''(\lambda) = n/\lambda^2$ exactly. For this model $-\ell''$ does not even
depend on the data. In general it is a sum of $n$ terms, and the law of large
numbers makes it close to $nI(\theta)$.

Putting the steps together, $\hat\theta - \theta$ is approximately a
mean-zero quantity with variance $(n/\lambda^2)/(n/\lambda^2)^2 = \lambda^2/n$,
and the central limit theorem applied to the score makes it approximately
normal. Notice what happened in Steps 2 and 3. The variance of one score term,
$1/\lambda^2$, equalled minus the expected second derivative, $1/\lambda^2$.
That coincidence is the *information equality*, and it is what collapses the
general expression $\operatorname{Var}(\ell')/(\mathbb{E}[\ell''])^2$ to a single
$1/(nI)$. The postgraduate tier proves it holds in every regular model and shows
what replaces it when the model is wrong.

**A simulation check.** With $\lambda = 2$ and $n = 50$, the asymptotic
standard deviation is $\lambda/\sqrt n \approx 0.283$. Over 200 000 simulated
samples, $\hat\lambda = 1/\bar X$ has mean 2.041 and standard deviation 0.295.
The exact values, from $\hat\lambda = n/S$ with $S$ gamma distributed, are
$n\lambda/(n-1) \approx 2.041$ and $n\lambda/\big((n-1)\sqrt{n-2}\big) \approx 0.295$.
So at $n = 50$ the estimate is biased up by 2% and the asymptotic standard
deviation is 4% too small. Both errors shrink like $1/n$.

**The delta method.** Invariance gives the estimate of any function
$g(\theta)$ as $g(\hat\theta)$. Its standard error comes from one more Taylor
step, $g(\hat\theta) - g(\theta) \approx g'(\theta)(\hat\theta - \theta)$, so
$\widehat{\operatorname{SE}}\big(g(\hat\theta)\big) = |g'(\hat\theta)|\,\widehat{\operatorname{SE}}(\hat\theta)$.
In the core tier's queue example, $\hat\lambda \approx 0.602$ with standard error
0.269. The mean waiting time is $g(\lambda) = 1/\lambda$, estimated by
$1/\hat\lambda = \bar x = 1.66$ minutes, with standard error
$0.269/\hat\lambda^2 \approx 0.742$ minutes. That equals $\bar x/\sqrt n$, the
standard error you would compute directly for a sample mean of exponential
data, as it must.

## Four ways maximum likelihood misbehaves, with numbers

The core tier listed the conditions behind the theory. The following four cases
each break one, and each has a number you can check.

**The maximum sits on the edge, and the standard error reads zero.** Twelve
trials, twelve successes. The likelihood $p^{12}$ increases on $[0,1]$, so
$\hat p = 1$. The observed information $n/\big(\hat p(1 - \hat p)\big)$ is
infinite, and the standard error formula reports 0: complete certainty from
twelve trials. The same failure appears in logistic regression when a covariate
separates the successes from the failures perfectly. The coefficient estimate
runs off to infinity, and software reports either a huge number or a warning.
The interior-point condition is what rules this out.

**The likelihood has no maximum at all.** Fit the two-component mixture
$\tfrac12 N(\mu_1, \sigma_1^2) + \tfrac12 N(\mu_2, \sigma_2^2)$. Set
$\mu_1 = x_1$ and hold the second component fixed. The first observation
contributes at least $\tfrac12 \phi(0)/\sigma_1$, which tends to infinity as
$\sigma_1 \to 0$, while every other observation contributes at least its
second-component term, which does not depend on $\sigma_1$. So
$\sup L = \infty$, attained by no parameter value. Practical mixture fitting
looks for a well-behaved local maximum, or bounds the variances away from
zero.

**The score has several roots.** Take a Cauchy location model and the two
observations $-3$ and $3$. The log-likelihood is
$\ell(\theta) = -\ln\big(1 + (3 - \theta)^2\big) - \ln\big(1 + (3 + \theta)^2\big)$,
and its derivative factors as

$$\ell'(\theta) = \frac{4\theta\,(8 - \theta^2)}{\big(1 + (3 - \theta)^2\big)\big(1 + (3 + \theta)^2\big)}$$

The roots are $0$ and $\pm\sqrt 8 \approx \pm 2.83$. At $\theta = 0$,
$\ell = -2\ln 10 \approx -4.605$ and $\ell''(0) = 0.32 > 0$, so it is a local
*minimum*. At $\pm 2.83$, $\ell \approx -3.584$, two equal maxima. A Newton
iteration started at the sample mean, 0, sits at the wrong root forever. For
two observations at $\pm a$, the middle root is a minimum exactly when $a > 1$.
Solving the score equation is necessary, and checking which root you found is
not optional.

Even at the right root, two versions of the information disagree here. The
observed information is $-\ell''(\sqrt 8) = 16/9 \approx 1.78$, while the
expected information for two Cauchy observations is $2 \times \tfrac12 = 1$. The
standard errors are 0.75 and 1 respectively. In the exponential model the two
coincide, because $-\ell''$ does not depend on the data. In the Cauchy model the
observed information reflects how this particular sample is spread, and
[Efron and Hinkley (1978)](https://www.jstor.org/stable/2335893) argued that
this makes it the better basis for a standard error.

**The limit is not normal.** For the uniform on $[0, \theta]$, the score
$\ell'(\theta) = -n/\theta$ has expectation $-n/\theta$, not 0, because the
support moves with $\theta$ and the differentiation in the score identity is
illegal. The maximum likelihood estimate $X_{(n)}$ satisfies
$P\big(n(\theta - X_{(n)}) > t\big) = (1 - t/(n\theta))^n \to e^{-t/\theta}$, an
exponential limit at rate $n$. With $\theta = 3$ and $n = 50$, a simulation gives
$P\big(n(\theta - X_{(n)}) > 3\big) \approx 0.365$, against the limit
$e^{-1} \approx 0.368$. A normal approximation with the formula
$1/(nI)$ would be wrong in rate and in shape, since the error $\theta - X_{(n)}$ is never
negative.

## How likelihood connects the chapters around it

The likelihood function is the object that the next several chapters take
apart, and each one uses a different feature of it.

- **Sufficiency.** The Poisson likelihood depended on the twelve helpline counts
  only through their total, and the normal likelihood depends on the data only
  through $\sum x_i$ and $\sum x_i^2$.
  [Sufficiency and data reduction](/book/15-sufficiency-and-data-reduction)
  turns this observation into the factorisation theorem.
- **Intervals.** The standard error $1/\sqrt{-\ell''(\hat\theta)}$ gives the
  Wald interval $\hat\theta \pm 1.96\,\widehat{\operatorname{SE}}$ of
  [Confidence intervals](/book/16-confidence-intervals). The uniform example
  shows when such an interval is the wrong shape.
- **Tests.** The drop in log-likelihood from the peak,
  $2\big(\ell(\hat\theta) - \ell(\theta_0)\big)$, is approximately $\chi^2_1$ when
  $\theta_0$ is true. For 70 heads in 100 tosses and $\theta_0 = 0.5$, the
  relative likelihood is 0.000267, so the statistic is
  $2\ln(1/0.000267) \approx 16.5$, far beyond 3.84.
  [Hypothesis tests](/book/18-hypothesis-tests) builds on this.
- **Regression.** Logistic and Poisson regression in
  [Generalised linear models](/book/23-generalised-linear-models) are fitted by
  exactly the Newton iteration used for the gamma shape, with the expected
  information in place of the observed one, a variant called Fisher scoring.
  For the canonical links used by logistic and Poisson regression the two
  informations coincide, so Fisher scoring is Newton's method.

## Further reading

- [MIT 18.05, Reading 10b: maximum likelihood estimates](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class10-prep-b_pdf/).
  Worked examples including the uniform endpoint, capture-recapture, and a
  Hardy-Weinberg model with a non-obvious maximum.
- [MIT 18.650, Statistics for Applications](https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/).
  The maximum likelihood slides state the consistency and asymptotic normality
  theorems with their conditions and connect them to Kullback-Leibler
  divergence.
- [Wasserman, 36-705 lecture notes](https://www.stat.cmu.edu/~larry/=stat705/).
  Lecture notes 15 give the asymptotic theory of the maximum likelihood
  estimate, the paired-measurement (Neyman-Scott) failure, and
  misspecification in a few pages. Lecture notes 16 open with the optimality
  of the maximum likelihood estimate.
- [Wasserman, All of Statistics](https://www.stat.cmu.edu/~larry/all-of-statistics/).
  Chapter 9 covers the delta method, Fisher information, and multiparameter
  models at the level of this section.
