---
tier: postgrad
minutes: 28
sources:
  - "Coles, An Introduction to Statistical Modeling of Extreme Values, ch. 3–4"
  - "Embrechts, Klüppelberg & Mikosch, Modelling Extremal Events, ch. 2, 3, 6"
  - "de Haan & Ferreira, Extreme Value Theory, ch. 1–3"
  - "Resnick, Extreme Values, Regular Variation and Point Processes, ch. 0–1"
questions:
  - q: "Why must any non-degenerate limit of the normalised maximum be max-stable, and which family does max-stability pick out?"
    a: "If $(M_n - b_n)/a_n \\xrightarrow{d} G$, then the maximum of $nk$ observations is the maximum of $k$ independent blocks of size $n$, so its distribution function is $F^{nk} = (F^n)^k$. Applying the convergence-to-types theorem to the sequence $M_{nk}$ normalised two ways shows that $G^k(A_k x + B_k) = G(x)$ for some constants $A_k > 0$ and $B_k$, for every $k$. That functional equation is the definition of max-stability, and its only non-degenerate solutions are the generalised extreme value distributions $G(z) = \\exp\\{-[1 + \\xi(z-\\mu)/\\sigma]_+^{-1/\\xi}\\}$, with the Gumbel law as the case $\\xi = 0$."
  - q: "A fitted GEV for annual maxima has $\\mu = 40$, $\\sigma = 10$, and $\\xi = 0.1$. What is the 100-year return level, and how does it compare with the Gumbel fit with the same $\\mu$ and $\\sigma$?"
    a: "With $p = 0.01$, $y_p = -\\log(0.99) = 0.01005$, and the return level is $z_p = \\mu - (\\sigma/\\xi)(1 - y_p^{-\\xi}) = 40 - 100(1 - 1.584) \\approx 98.4$. The Gumbel level is $\\mu - \\sigma\\log y_p = 40 + 10 \\times 4.600 \\approx 86.0$. A shape of only $0.1$ adds about 12 units at the 100-year level and about 30 units at the 1000-year level, which is why forcing $\\xi = 0$ is risky when the data cannot rule out a positive shape."
  - q: "State the condition under which the Hill estimator is consistent, and explain why its choice of $k$ is a bias-variance trade-off."
    a: "If $X_1, \\dots, X_n$ are i.i.d. with $\\bar F$ regularly varying with index $-\\alpha$, and $k = k_n \\to \\infty$ with $k/n \\to 0$, then the Hill estimator of $\\gamma = 1/\\alpha$ converges in probability to $\\gamma$. Its standard deviation is about $\\gamma/\\sqrt k$, so a larger $k$ lowers the variance. A larger $k$ also reaches further into the body of the distribution, where the slowly varying factor $L$ is far from constant and the Pareto approximation is poor, so the bias grows with $k$. The mean squared error is minimised at an intermediate $k$ that depends on the second-order behaviour of the tail."
  - q: "If $\\bar F(x) = x^{-1.5}$ for $x \\ge 1$, at what rate does the sample mean approach $\\mu$, and why is this not the $\\sqrt n$ rate?"
    a: "Here $\\alpha = 1.5$, so $\\mu = \\alpha/(\\alpha - 1) = 3$ is finite but the variance is infinite, because $\\mathbb{E}[X^r] < \\infty$ only for $r < 1.5$. The generalised central limit theorem gives $n^{1 - 1/\\alpha}(\\bar X - \\mu) \\xrightarrow{d}$ a non-normal $1.5$-stable law, so the error shrinks like $n^{-1/3}$ instead of $n^{-1/2}$. The sum is dominated by its few largest terms, whose size grows like $n^{1/\\alpha} = n^{2/3}$, faster than the $\\sqrt n$ fluctuations finite variance would allow."
---

The [Large samples](/book/12-large-samples) chapter controlled sums. This
tier controls the maximum $M_n = \max(X_1, \dots, X_n)$ in the same
distribution-free spirit. Two limit theorems, one for maxima and one for
excesses over a high threshold, share one shape parameter, and a positive
shape breaks the averages of earlier chapters.

## What you already know

- Convergence in distribution, Slutsky's theorem, and the delta method.
- Maximum likelihood is asymptotically normal when, among other
  conditions, the support does not depend on $\theta$.
- $\mathbb{E}[X^r] = \int_0^\infty r x^{r-1}\, P(X > x)\, dx$ for
  $X \ge 0$.
- Under infinite variance a normalised sum converges to a stable law with
  scaling $n^{1/\alpha}$, as in [Large samples](/book/12-large-samples).
- The order statistics $X_{(1)} \le \dots \le X_{(n)}$ of an i.i.d. sample.

## The distribution of the maximum

For i.i.d. $X_i$ with distribution function $F$, $P(M_n \le x) = F(x)^n$,
which tends to 0 below the upper endpoint $x_F = \sup\{x : F(x) < 1\}$. The
raw maximum has a degenerate limit, so ask, as for the sample mean, whether
constants $a_n > 0$ and $b_n$ exist with

$$P\!\left(\frac{M_n - b_n}{a_n} \le x\right) = F(a_n x + b_n)^n \to G(x)$$

for a non-degenerate $G$. Taking logarithms, this holds if and only if
$n\,\bar F(a_n x + b_n) \to -\log G(x)$, where $\bar F = 1 - F$: the
expected number of exceedances must settle to a finite limit.

For the exponential, $b_n = \log
n$ and $a_n = 1$ give $(1 - e^{-x}/n)^n \to \exp(-e^{-x})$. For the Pareto
tail $\bar F(x) = x^{-\alpha}$, $b_n = 0$ and $a_n = n^{1/\alpha}$ give
$\exp(-x^{-\alpha})$ for $x > 0$. For the uniform on $(0, 1)$, $b_n = 1$
and $a_n = 1/n$ give $e^{x}$ for $x < 0$.

## The Fisher–Tippett–Gnedenko theorem

**Theorem.** If $(M_n - b_n)/a_n \xrightarrow{d} G$ with $G$
non-degenerate, then $G$ is a generalised extreme value (GEV) distribution:

$$G(z) = \exp\left\{-\left[1 + \xi\,\frac{z - \mu}{\sigma}\right]_+^{-1/\xi}\right\}$$

with $\sigma > 0$, read as $\exp\{-e^{-(z-\mu)/\sigma}\}$ when $\xi = 0$.
The types are Fréchet ($\xi > 0$, power tail), Gumbel ($\xi = 0$, light
tail), and reversed Weibull ($\xi < 0$, endpoint $\mu - \sigma/\xi$). The
three examples have $\xi = 0$, $1/\alpha$, and $-1$.

The proof rests on **convergence to types**: if two normalisations of one
sequence converge to non-degenerate limits $G$ and $G^*$, then $G^*(x) =
G(Ax + B)$ for some $A > 0$ and $B$. The maximum of $nk$ observations has
distribution function $(F^n)^k$, so it converges after normalisation to
both $G$ and $G^k$. Hence
$G^k(A_k x + B_k) = G(x)$ for every $k$. Distributions with this property
are **max-stable**, and solving the functional equation gives exactly the
GEV family (Coles §3.1, de Haan and Ferreira Theorem 1.1.3).

## Domains of attraction

$F$ lies in the **domain of attraction** of the GEV with shape $\xi$ when
its normalised maxima converge to it. Gnedenko's conditions are these:

- **$\xi > 0$**: $x_F = \infty$ and $\bar F$ is regularly varying with
  index $-1/\xi$. Examples are the Pareto, Student $t_\nu$ with
  $\xi = 1/\nu$, and Cauchy.
- **$\xi < 0$**: $x_F < \infty$ and $\bar F(x_F - 1/x)$ is regularly
  varying with index $1/\xi$. Examples are the uniform and beta.
- **$\xi = 0$**: some auxiliary $f$ gives $\bar F(t + x f(t))/\bar F(t)
  \to e^{-x}$ as $t \to x_F$. Examples are the normal, exponential, gamma,
  and lognormal.

Not every $F$ has a limit. A discrete distribution needs $P(X = x)/P(X \ge
x) \to 0$, which the Poisson and geometric fail.

## Block maxima and maximum likelihood

Split the data into $m$ blocks, usually years, and fit the GEV to the block
maxima $z_1, \dots, z_m$ by maximum likelihood. With $t_i = 1 + \xi(z_i -
\mu)/\sigma$ and $\xi \ne 0$,

$$\ell(\mu, \sigma, \xi) = -m\log\sigma - \left(1 + \frac{1}{\xi}\right)\sum_{i=1}^m \log t_i - \sum_{i=1}^m t_i^{-1/\xi}$$

valid when every $t_i > 0$. The support depends on the parameters, and
Smith (1985) showed what survives. For $\xi > -1/2$ the estimator is
asymptotically normal and efficient. For $-1 < \xi < -1/2$ it converges at a
non-standard rate. For $\xi < -1$ the likelihood is unbounded. Long blocks
make the GEV accurate but leave few maxima: the first bias-variance
trade-off of the chapter.

## Return levels and return periods

The **return level** $z_p$ is exceeded by the block maximum with
probability $p$, and $T = 1/p$ blocks is its **return period**. With $y_p =
-\log(1 - p)$,

$$z_p = \mu - \frac{\sigma}{\xi}\left(1 - y_p^{-\xi}\right), \qquad z_p = \mu - \sigma\log y_p \ \text{ when } \xi = 0$$

A 100-year level is not reached once per century. Each year exceeds it with
probability $0.01$, so 50 independent years exceed it at least once with
probability $1 - 0.99^{50} \approx 0.395$.

Take a GEV fitted to annual maximum daily rainfall, in millimetres, with
$\hat\mu = 40$, $\hat\sigma = 10$, and $\hat\xi = 0.1$. For $T = 100$,
$y_p = 0.01005$ and $y_p^{-0.1} = 1.584$, so $\hat z_p = 40 + 100 \times
0.584 = 98.4$ mm. The Gumbel model with the same $\mu$ and $\sigma$ gives
$40 + 10 \times 4.600 = 86.0$ mm. At $T = 1000$ the two give $139.5$ and
$109.1$ mm. A shape barely distinguishable from 0 moves long return
levels by tens of millimetres. The likelihood for $z_p$ is skewed, so Coles
prefers a **profile likelihood** interval to the delta method's symmetric
one.

## Peaks over threshold and the generalised Pareto distribution

Block maxima discard every observation that is not a block's largest. The
**peaks-over-threshold** method keeps every observation above a high
threshold $u$ and models the excess $X - u$ given $X > u$.

**Theorem (Pickands–Balkema–de Haan).** $F$ lies in the domain of
attraction of the GEV with shape $\xi$ if and only if, for some positive
function $\sigma(u)$,

$$\lim_{u \to x_F}\ \sup_{0 < y < x_F - u}\left| P(X - u \le y \mid X > u) - H_{\xi, \sigma(u)}(y)\right| = 0, \qquad H_{\xi,\sigma}(y) = 1 - \left(1 + \frac{\xi y}{\sigma}\right)_+^{-1/\xi}$$

$H_{\xi, \sigma}$ is the **generalised Pareto distribution** (GPD), with
the same $\xi$ as the GEV, because the ratio of $n\bar F(a_n x + b_n)$ at
two levels is a conditional tail probability.

The GPD is **threshold stable**: if excesses over $u$ are GPD with scale
$\sigma_u$, excesses over $v > u$ are GPD with the same $\xi$ and scale
$\sigma_u + \xi(v - u)$. With $\zeta_u = P(X > u)$ estimated by the
proportion above $u$, the level exceeded on average once in $m$
observations is

$$x_m = u + \frac{\sigma_u}{\xi}\left[(m\,\zeta_u)^{\xi} - 1\right]$$

## Choosing the threshold

Threshold stability gives the diagnostics. For $\xi < 1$ the mean excess is

$$e(v) = \mathbb{E}[X - v \mid X > v] = \frac{\sigma_u + \xi(v - u)}{1 - \xi}, \qquad v > u$$

which is linear in $v$ with slope $\xi/(1 - \xi)$. The **mean residual life
plot** graphs the sample mean excess against $v$, and you choose the lowest
$u$ above which it is linear within its confidence band. A companion plot
checks that $\hat\xi$ stays constant across thresholds. Too low a
threshold biases the fit, and too high a threshold inflates its variance.

## Regular variation and heavy tails

A positive $L$ is **slowly varying** if $L(tx)/L(t) \to 1$ as $t \to
\infty$ for every $x > 0$. $\bar F$ is **regularly varying with index
$-\alpha$** if $\bar F(x) = x^{-\alpha}L(x)$, and then $\xi = 1/\alpha$,
the reciprocal of the **tail index**. Potter's bounds squeeze $L$ between
$x^{-\varepsilon}$ and $x^{\varepsilon}$ for large $x$, so the moment
integral gives $\mathbb{E}[X^r] < \infty$ for $r < \alpha$ and $\infty$ for
$r > \alpha$. The case $r = \alpha$ depends on $L$.

## The Hill estimator

Write $\gamma = 1/\alpha$. The **Hill estimator** from the $k$ largest
order statistics is

$$\hat\gamma_{k} = \frac{1}{k}\sum_{i=1}^{k} \log X_{(n-i+1)} - \log X_{(n-k)}$$

For an exact Pareto tail it is the maximum likelihood estimator given the
threshold $X_{(n-k)}$. By Rényi's representation the log-excesses are then
i.i.d. exponential with mean $\gamma$, so $\hat\gamma_k$ is unbiased with
variance $\gamma^2/k$.

**Theorem.** If $\bar F$ is regularly varying with index $-\alpha$, $k \to
\infty$, and $k/n \to 0$, then $\hat\gamma_k \xrightarrow{p} \gamma$
(Mason, 1982). Under a second-order condition with parameter $\rho < 0$
and rate function $A$, if $\sqrt k\,A(n/k) \to \lambda$, then $\sqrt
k(\hat\gamma_k - \gamma) \xrightarrow{d} N(\lambda/(1-\rho),\ \gamma^2)$.

The bias grows with $k$ and the variance falls, so the optimal $k$ is of
order $n^{-2\rho/(1 - 2\rho)}$. The following simulation uses $|X|$ with
$X \sim t_3$, where $\gamma = 1/3$:

```python
import numpy as np

rng = np.random.default_rng(1)
n, reps, ks = 2000, 2000, [10, 50, 100, 200, 400, 800]
est = np.empty((reps, len(ks)))
for r in range(reps):
    x = np.sort(np.abs(rng.standard_t(df=3, size=n)))  # true gamma = 1/3
    logs = np.log(x)
    for j, k in enumerate(ks):
        est[r, j] = logs[-k:].mean() - logs[-k - 1]
bias = est.mean(axis=0) - 1 / 3
sd = est.std(axis=0)
```

From $k = 10$ to $100$ to $800$, the bias rises from $0.008$ to $0.044$ to
$0.283$, and the standard deviation falls from $0.108$ to $0.036$ to
$0.019$. The root mean squared error is smallest, about $0.055$, near $k =
50$ to $100$. The **Hill plot** of $\hat\gamma_k$ against $k$ is how you
look for that region.

For a small case, suppose the 9th largest daily loss is $10$ and the 8
largest are $10.6, 11.4, 12.3, 13.9, 15.8, 19.2, 26.5$, and $41.0$. The
logs of their ratios to 10 sum to $4.221$, so $\hat\gamma_8 = 0.528$ and
$\hat\alpha = 1.90$. The standard error $\hat\gamma/\sqrt 8 = 0.187$
leaves any $\alpha$ from about 1 to 6 plausible.

## Heavy tails and the sample mean

The tail index decides how the sample mean behaves, extending [Expectation
and moments](/book/08-expectation-and-moments) and [Large
samples](/book/12-large-samples):

- **$\alpha > 2$**: finite variance and the usual $\sqrt n$ central limit
  theorem.
- **$1 < \alpha < 2$**: $n^{1 - 1/\alpha}(\bar X - \mu)$, divided by a
  slowly varying factor, converges to a non-normal $\alpha$-stable law. For
  $\alpha = 1.5$ the error shrinks like $n^{-1/3}$, so ten times the
  accuracy costs a thousand times the data.
- **$\alpha < 1$**: infinite mean. For $X \ge 0$, $\bar X \to \infty$
  almost surely, and $M_n/S_n$ has a non-degenerate limit, with
  $S_n = X_1 + \dots + X_n$.

Regularly varying tails also satisfy $P(S_n > x) \sim n\bar F(x) \sim
P(M_n > x)$ as $x \to \infty$: a large sum happens through one large term.

## Where the conditions bite

**Convergence to the Gumbel law can be slow.** For normal data the error
decays like $1/\log n$. Annual maxima of daily normal values have $b_{365}
= \Phi^{-1}(1 - 1/365) = 2.777$, skewness about $0.74$ against the Gumbel's
$1.14$, and a GEV fit returns $\hat\xi \approx -0.08$.

**The theorems assume independence and stationarity.** For a stationary
series under mixing conditions, $P(M_n \le u_n) \approx F(u_n)^{n\theta}$
with **extremal index** $\theta \in (0, 1]$, so block maxima still follow a
GEV, but clustered exceedances must be declustered before a GPD fit. A
trend makes a return period ill defined unless $\mu$ depends on time.

**A slowly varying factor far from constant ruins the Hill plot.** For
$\bar F(x) = e/(x\log x)$ on $x \ge e$, $\alpha = 1$, but the factor
$1/\log x$ biases $\hat\gamma_k$ at every practical $k$, and the Hill plot
never settles.

**Infinite variance does not always destroy normality.** If $X$ is
symmetric with $P(|X| > x) = x^{-2}$ for $x \ge 1$, the variance is
infinite, but the truncated second moment $2\log x$ is slowly varying.
Then $S_n/\sqrt{n\log n} \xrightarrow{d} N(0, 1)$: the boundary $\alpha =
2$ keeps the normal limit at a larger scale.

## Stepping up

This chapter has no research tier, but the subject continues past it. The
point-process view treats exceedances of a high level as a Poisson process
and fits block maxima and threshold excesses in one likelihood.
Multivariate extremes ask whether wave height and storm surge peak
together, and max-stable processes model extremes over a spatial field.
Bias-reduced tail estimators and extreme quantile regression remain active,
and heavy-tailed gradient noise in training large models is one place the
same ideas reappear.
