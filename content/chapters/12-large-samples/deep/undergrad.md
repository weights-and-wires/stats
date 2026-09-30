---
tier: undergrad
minutes: 22
sources:
  - title: "MIT OCW 18.650 Statistics for Applications, Fall 2016"
    url: "https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/"
  - title: "Larry Wasserman, CMU 36-705 Intermediate Statistics course page"
    url: "https://www.stat.cmu.edu/~larry/=stat705/"
  - title: "MIT OCW 18.05 Introduction to Probability and Statistics, Spring 2022"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/"
  - title: "Penn State STAT 414 Introduction to Probability Theory, online notes"
    url: "https://online.stat.psu.edu/stat414/"
---

The core tier proved the weak law and the central limit theorem, stated Slutsky's theorem, and justified the delta method with a Taylor expansion "controlled by Slutsky's theorem". This page proves Slutsky's theorem, turns the delta method into an exact argument that needs no second derivative, extends it to several variables, and uses it to find the large-sample variance of $S^2$. It then works three more variance-stabilising transformations, measures how fast the normal approximation arrives, and gives three concrete ways the large-sample story breaks.

## Proving Slutsky's theorem

**Claim.** If $X_n \xrightarrow{d} X$ and $Y_n \xrightarrow{p} c$ for a constant $c$, then $X_n + Y_n \xrightarrow{d} X + c$ and $X_nY_n \xrightarrow{d} cX$.

**Proof of the sum.** Let $F$ be the distribution function of $X$, and fix $x$ with $x - c$ a continuity point of $F$. For $\varepsilon > 0$ chosen so that $x - c \pm \varepsilon$ are also continuity points, split on whether $|Y_n - c| \le \varepsilon$:

$$P(X_n + Y_n \le x) \le P(X_n \le x - c + \varepsilon) + P(|Y_n - c| > \varepsilon)$$

$$P(X_n + Y_n \le x) \ge P(X_n \le x - c - \varepsilon) - P(|Y_n - c| > \varepsilon)$$

As $n \to \infty$ the upper bound tends to $F(x - c + \varepsilon)$ and the lower bound to $F(x - c - \varepsilon)$. A distribution function has at most countably many jumps, so $\varepsilon$ can shrink to 0 through continuity points, and both bounds tend to $F(x - c)$. That is the distribution function of $X + c$ at $x$. $\blacksquare$

**Proof of the product.** Write $X_nY_n = cX_n + X_n(Y_n - c)$. The first term converges in distribution to $cX$, since multiplying by a constant rescales the distribution function. For the second term you need one more idea: a sequence converging in distribution is **bounded in probability**. Given $\eta > 0$, choose $M$ with $\pm M$ continuity points of $F$ and $P(|X| > M) < \eta$. Then $P(|X_n| > M) < 2\eta$ for all large $n$. So

$$P\bigl(|X_n(Y_n - c)| > \varepsilon\bigr) \le P(|X_n| > M) + P\!\left(|Y_n - c| > \frac{\varepsilon}{M}\right) < 2\eta + o(1)$$

and $X_n(Y_n - c) \xrightarrow{p} 0$. The sum part, applied with this term in the role of $Y_n$, finishes the proof. $\blacksquare$

The boundedness step is where the constant limit matters. If $Y_n$ converged in distribution to a random $Y$, nothing would tie $Y_n$ to $X_n$ on the same outcome, and the product could converge to anything or to nothing.

## The delta method, proved and extended

**An exact argument.** Suppose $\sqrt n(\hat\theta_n - \theta) \xrightarrow{d} N(0, \sigma^2)$ and $g$ is differentiable at $\theta$. Define

$$h(x) = \frac{g(x) - g(\theta)}{x - \theta} \ \ (x \ne \theta), \qquad h(\theta) = g'(\theta)$$

Differentiability at $\theta$ says exactly that $h$ is continuous at $\theta$. The identity $g(\hat\theta_n) - g(\theta) = h(\hat\theta_n)(\hat\theta_n - \theta)$ holds with no approximation. Since $\sqrt n(\hat\theta_n - \theta)$ is bounded in probability, $\hat\theta_n - \theta \xrightarrow{p} 0$. Continuity of $h$ at $\theta$ then gives $h(\hat\theta_n) \xrightarrow{p} g'(\theta)$: for any $\varepsilon$, choose $\delta$ with $|h(x) - g'(\theta)| < \varepsilon$ whenever $|x - \theta| < \delta$, and $P(|\hat\theta_n - \theta| \ge \delta) \to 0$. Slutsky's theorem finishes the argument:

$$\sqrt n\bigl(g(\hat\theta_n) - g(\theta)\bigr) = h(\hat\theta_n)\cdot\sqrt n(\hat\theta_n - \theta) \xrightarrow{d} g'(\theta)\,N(0, \sigma^2) = N\bigl(0, g'(\theta)^2\sigma^2\bigr)$$

No second derivative was used, and no Taylor remainder had to be bounded. The argument also covers $g'(\theta) = 0$, where the limit is a point mass at 0. That is correct but uninformative, and the postgraduate tier rescales by $n$ instead of $\sqrt n$ to recover a non-degenerate limit.

**Several variables.** The central limit theorem holds for i.i.d. random vectors with finite covariance matrix $\Sigma$: $\sqrt n(\bar{\mathbf X}_n - \boldsymbol\mu) \xrightarrow{d} N(\mathbf 0, \Sigma)$. For $g: \mathbb R^k \to \mathbb R$ differentiable at $\boldsymbol\mu$, differentiability means $g(\mathbf x) - g(\boldsymbol\mu) = \nabla g(\boldsymbol\mu)^\top(\mathbf x - \boldsymbol\mu) + r(\mathbf x)$ with $r(\mathbf x)/\lVert\mathbf x - \boldsymbol\mu\rVert \to 0$. Put $\mathbf x = \bar{\mathbf X}_n$ and multiply by $\sqrt n$. The linear term converges to $\nabla g(\boldsymbol\mu)^\top N(\mathbf 0, \Sigma)$, and the remainder is $\sqrt n\lVert\bar{\mathbf X}_n - \boldsymbol\mu\rVert$, which is bounded in probability, times a factor tending to 0 in probability, so Slutsky's theorem removes it. The result is

$$\sqrt n\bigl(g(\bar{\mathbf X}_n) - g(\boldsymbol\mu)\bigr) \xrightarrow{d} N\bigl(0,\ \nabla g(\boldsymbol\mu)^\top\,\Sigma\,\nabla g(\boldsymbol\mu)\bigr)$$

**A ratio estimator.** A household survey records, for each of $n = 200$ households, the number of shop visits in a month, $X$, and the amount spent, $Y$. The target is the spending per visit, $R = \mu_Y/\mu_X$, estimated by $\hat R = \bar Y/\bar X$. Suppose $\mu_X = 4$, $\mu_Y = 1200$ rupees, $\sigma_X = 2$, $\sigma_Y = 500$, and the correlation is $0.6$, so $\sigma_{XY} = 600$ and $R = 300$. With $g(x, y) = y/x$, the gradient at the means is $(-R/\mu_X,\ 1/\mu_X)$, and the delta method gives

$$\operatorname{Var}(\hat R) \approx \frac{\sigma_Y^2 - 2R\,\sigma_{XY} + R^2\sigma_X^2}{n\,\mu_X^2} = \frac{250{,}000 - 360{,}000 + 360{,}000}{200 \times 16} = 78.125$$

so the standard error is about 8.84 rupees per visit. A simulation of 20,000 surveys from a bivariate normal population with these moments gives a standard deviation of about 8.8. The covariance term matters. If you ignored it and treated $\bar X$ and $\bar Y$ as independent, you would report a standard error of 13.8, more than half as large again. Households that visit more also spend more, and the ratio cancels part of that shared variation.

**The large-sample variance of $S^2$.** The sample variance is unchanged by shifting the data, so take $\mu = 0$ without loss of generality. Write $m_2 = n^{-1}\sum_i X_i^2$, so that

$$S^2 = \frac{n}{n-1}\bigl(m_2 - \bar X^2\bigr)$$

The central limit theorem applied to the i.i.d. variables $X_i^2$, which have mean $\sigma^2$ and variance $\mu_4 - \sigma^4$ with $\mu_4 = \mathbb E[X^4]$, gives $\sqrt n(m_2 - \sigma^2) \xrightarrow{d} N(0, \mu_4 - \sigma^4)$. The correction term vanishes: $\sqrt n\,\bar X^2 = (\sqrt n\,\bar X)\cdot\bar X$ is a bounded-in-probability term times one converging to 0. The factor $n/(n-1)$ tends to 1, and $\sqrt n\,\sigma^2\bigl(n/(n-1) - 1\bigr) = \sqrt n\,\sigma^2/(n-1) \to 0$. By Slutsky's theorem,

$$\sqrt n\,(S^2 - \sigma^2) \xrightarrow{d} N\bigl(0,\ \mu_4 - \sigma^4\bigr) = N\bigl(0,\ \sigma^4(\kappa + 2)\bigr)$$

where $\kappa = \mu_4/\sigma^4 - 3$ is the excess kurtosis. Normal theory, $(n-1)S^2/\sigma^2 \sim \chi^2_{n-1}$, gives variance $2\sigma^4$ in the same limit, which is the case $\kappa = 0$. For any population with $\kappa \ne 0$, the chi-square test for a variance uses the wrong variance for every $n$, which is the failure the deeper page on [Sampling distributions](/book/11-sampling-distributions) measured by simulation. The mean recovers from non-normality as $n$ grows. The variance does not. Applying the delta method once more with $g(v) = \sqrt v$ gives the sample standard deviation: $\sqrt n(S - \sigma) \xrightarrow{d} N\bigl(0, (\mu_4 - \sigma^4)/(4\sigma^2)\bigr)$.

## Variance-stabilising transformations, three more

The core tier stabilised a proportion with the arcsine transformation. The general recipe is as follows. If $\sqrt n(\hat\theta_n - \theta) \xrightarrow{d} N(0, v(\theta))$, the delta method gives $g(\hat\theta_n)$ asymptotic variance $g'(\theta)^2v(\theta)/n$. Choosing

$$g(\theta) = \int\frac{d\theta}{\sqrt{v(\theta)}}$$

makes $g'(\theta)^2 v(\theta) = 1$, so the transformed estimate has asymptotic variance $1/n$ whatever $\theta$ is.

**Poisson counts.** For $\bar X$ from a Poisson($\lambda$) sample, $v(\lambda) = \lambda$, and $g(\lambda) = \int \lambda^{-1/2}d\lambda = 2\sqrt\lambda$. Equivalently, $\sqrt{\bar X}$ has asymptotic variance $1/(4n)$. A quality inspector counts surface defects on $n = 50$ steel sheets and finds a mean of $\bar x = 3.2$ per sheet. On the square-root scale, the $95\%$ interval is

$$\sqrt{3.2} \pm \frac{1.96}{2\sqrt{50}} = 1.7889 \pm 0.1386 = [1.6503,\ 1.9274]$$

and squaring the endpoints gives $[2.723, 3.715]$ for $\lambda$. The plain Wald interval $3.2 \pm 1.96\sqrt{3.2/50}$ gives $[2.704, 3.696]$. The exact interval from the Poisson-chi-square relation is $[2.723, 3.736]$. The transformed interval matches the exact lower limit to three decimals, and it is asymmetric in the right direction.

**Exponential means.** For exponential data with mean $\theta$, the variance of one observation is $\theta^2$, so $v(\theta) = \theta^2$ and $g(\theta) = \log\theta$. The log of the sample mean has asymptotic variance $1/n$ with no unknown in it. This is why reliability engineers report lifetimes and failure rates on a log scale.

**Correlation coefficients.** For a bivariate normal sample, the multivariate delta method applied to the five sample moments gives $\sqrt n(r - \rho) \xrightarrow{d} N\bigl(0, (1 - \rho^2)^2\bigr)$. Then $g(\rho) = \int d\rho/(1 - \rho^2) = \operatorname{artanh}\rho$, which is Fisher's $z$-transformation. With $r = 0.6$ from $n = 28$ pairs, $z = \operatorname{artanh}(0.6) = 0.6931$. Using the usual finite-sample refinement of the variance, $1/(n-3) = 1/25$, the interval on the $z$ scale is $0.6931 \pm 1.96/5 = [0.3011, 1.0851]$, and applying $\tanh$ gives $[0.292, 0.795]$ for $\rho$. The interval is lopsided around $0.6$ because correlations cannot exceed 1. A transformation chosen to fix the variance often makes the distribution more symmetric as well, which is part of why these transformations work well at moderate $n$.

## How fast the normal approximation arrives

The central limit theorem says nothing about any particular $n$. A first quantitative handle is the skewness of $\bar X$. Third central moments of independent variables add, so the sum of $n$ observations has third central moment $n\mu_3$ and standard deviation $\sigma\sqrt n$. The skewness of $\bar X$ is therefore

$$\frac{n\mu_3}{(\sigma\sqrt n)^3} = \frac{\gamma}{\sqrt n}, \qquad \gamma = \frac{\mu_3}{\sigma^3}$$

To bring the skewness of $\bar X$ below a target $s_0$, you need $n \ge (\gamma/s_0)^2$. An exponential population has $\gamma = 2$, so $n = 30$ leaves a skewness of about $0.37$, and $s_0 = 0.2$ needs $n = 100$. A lognormal population with log-scale standard deviation 1 has $\gamma = (e + 2)\sqrt{e - 1} \approx 6.18$. At $n = 30$ the mean still has skewness $1.13$, and $s_0 = 0.2$ needs $n \approx 957$. The postgraduate tier turns this heuristic into the Berry-Esseen theorem.

The following code measures the coverage of the nominal $95\%$ t-interval for a lognormal mean:

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(3)
mu = np.exp(0.5)                      # mean of a lognormal(0, 1) population
for n in (30, 100, 1000):
    x = rng.lognormal(0.0, 1.0, size=(4000, n))
    xbar, se = x.mean(axis=1), x.std(axis=1, ddof=1) / np.sqrt(n)
    c = stats.t.ppf(0.975, n - 1)
    covered = np.abs(xbar - mu) <= c * se
    too_low = xbar + c * se < mu      # whole interval below the true mean
    print(n, covered.mean().round(3), too_low.mean().round(3))
```

The coverage comes out near $0.885$ at $n = 30$, $0.92$ at $n = 100$, and $0.94$ at $n = 1000$. Almost every miss is an interval lying wholly below the true mean. A sample from a right-skewed population usually misses the rare large values, so both $\bar x$ and $s$ come out low together. The central limit theorem is working, but at $n = 30$ it has not finished.

## Three ways the large-sample story breaks

**No finite mean: the Cauchy distribution.** The standard Cauchy distribution has characteristic function $\mathbb E[e^{itX}] = e^{-|t|}$. For an i.i.d. sample, the characteristic function of $\bar X$ is

$$\left[e^{-|t|/n}\right]^n = e^{-|t|}$$

so $\bar X$ is standard Cauchy for every $n$. Averaging a million observations gives an estimate exactly as variable as one observation. The law of large numbers needs $\mathbb E|X| < \infty$, and the Cauchy distribution fails it.

**Dependence: an autoregressive series.** Let $X_t$ be a stationary series with variance $\sigma^2$ and $\operatorname{Cov}(X_t, X_{t+k}) = \sigma^2\rho^k$, the AR(1) model of [Data in time](/book/27-data-in-time). The variance of a sum is the sum of all covariances:

$$\operatorname{Var}\!\left(\sum_{t=1}^n X_t\right) = \sigma^2\left[n + 2\sum_{k=1}^{n-1}(n-k)\rho^k\right] \approx n\sigma^2\,\frac{1+\rho}{1-\rho}$$

using $\sum_{k \ge 1}\rho^k = \rho/(1-\rho)$. With $\rho = 0.5$, the true variance of $\bar X$ is about three times $\sigma^2/n$, and the exact factor at $n = 100$ is $2.96$. A central limit theorem still holds for this series, but with the inflated variance. An analyst who uses $\sigma/\sqrt n$ builds a nominal $95\%$ interval whose true coverage is $2\Phi(1.96/\sqrt3) - 1 \approx 0.742$. The law of large numbers survives. The standard error formula does not.

**Rare events: the Poisson regime.** The normal approximation to the binomial is a limit for fixed $p$ as $n \to \infty$. If $p$ shrinks so that $np = \lambda$ stays fixed, the limit is different. For each fixed $k$,

$$\binom nk\left(\frac\lambda n\right)^k\left(1 - \frac\lambda n\right)^{n-k} = \frac{n(n-1)\cdots(n-k+1)}{n^k}\cdot\frac{\lambda^k}{k!}\cdot\left(1 - \frac\lambda n\right)^{n-k} \to \frac{e^{-\lambda}\lambda^k}{k!}$$

because the first factor tends to 1 and the last to $e^{-\lambda}$. Take $n = 1000$ and $p = 0.002$, so $\lambda = 2$. The exact probability of at least 5 events is $0.0525$, and the Poisson value is $0.0527$. The normal approximation with continuity correction gives $0.038$, and it also puts probability $0.038$ on negative counts. When $np$ is small, the binomial is skewed like the Poisson, and no continuity correction repairs the shape.

## Where these tools are used next

The results on this page do most of the asymptotic work in later chapters:

- [What makes an estimator good](/book/13-what-makes-an-estimator-good) defines consistency through convergence in probability, so every consistency proof there is a law of large numbers, often followed by a continuous mapping step.
- [Likelihood](/book/14-likelihood) proves that the maximum likelihood estimator is asymptotically normal with variance $1/(nI(\theta))$. The proof is a central limit theorem for the score, a law of large numbers for the observed information, and Slutsky's theorem to combine them, the same three steps used for $S^2$ here.
- [Confidence intervals](/book/16-confidence-intervals) builds Wald intervals from exactly the Slutsky substitution of an estimated standard error, and compares them with the transformed intervals on this page.
- [Counts and categories](/book/20-counts-and-categories) derives the Pearson chi-square statistic from the multivariate central limit theorem for multinomial counts.
- [Resampling and rank methods](/book/24-resampling-and-rank-methods) replaces the delta-method standard error with a bootstrap one when $g$ is awkward to differentiate.

## Further reading

- [MIT OCW 18.650, Statistics for Applications](https://ocw.mit.edu/courses/18-650-statistics-for-applications-fall-2016/). The early lecture notes cover convergence, Slutsky's theorem, and the delta method with statistical examples, at the level of this page.
- [Larry Wasserman's CMU 36-705 course page](https://www.stat.cmu.edu/~larry/=stat705/). Lecture notes on convergence and the delta method that also cover the multivariate case and the Berry-Esseen bound, a bridge to the postgraduate tier.
- [MIT OCW 18.05, Introduction to Probability and Statistics](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/). Readings on the central limit theorem with simulation exercises, useful for rebuilding the coverage experiment on this page.
- [Penn State STAT 414 online notes](https://online.stat.psu.edu/stat414/). The lessons on the Poisson approximation and on moment generating functions give a second derivation of the rare-event limit and the core tier's central limit theorem.
