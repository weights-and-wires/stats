---
tier: undergrad
minutes: 24
sources:
  - "Ross, Simulation, ch. 3–5 and 9"
  - "Wasserman, All of Statistics, ch. 24"
  - "Rice §5.2"
questions:
  - q: "A Monte Carlo run with $n = 10{,}000$ draws gives an estimate with standard error 0.004. How many draws do you need for a standard error of 0.001, and why?"
    a: "The standard error of a Monte Carlo average is $\\sigma/\\sqrt n$, so it falls like $1/\\sqrt n$. Cutting it by a factor of 4 needs $4^2 = 16$ times as many draws, which is $160{,}000$. Each extra decimal place of accuracy costs a hundred times more computing, which is why variance reduction, which shrinks $\\sigma$ instead of growing $n$, is worth the effort."
  - q: "In acceptance–rejection sampling with proposal density $g$ and constant $c$ such that $f(x) \\le c\\,g(x)$, what fraction of proposals is accepted, and how many proposals does one accepted draw cost on average?"
    a: "Each proposal is accepted with probability $1/c$, because $P(\\text{accept}) = \\int g(y)\\,\\frac{f(y)}{c\\,g(y)}\\,dy = \\frac{1}{c}\\int f(y)\\,dy = 1/c$. The number of proposals until the first acceptance is geometric with success probability $1/c$, so its mean is $c$. A tight envelope, with $c$ close to 1, wastes few proposals."
  - q: "Why do antithetic variates $U$ and $1 - U$ reduce variance when estimating $\\mathbb{E}[e^U]$, and when can they make things worse?"
    a: "The pair average $\\tfrac12(e^U + e^{1-U})$ has variance $\\tfrac{\\sigma^2}{2}(1 + \\rho)$, where $\\rho$ is the correlation between $e^U$ and $e^{1-U}$. Because $e^u$ is increasing, a large $U$ gives a large first term and a small second term, so $\\rho < 0$ (here $\\rho \\approx -0.968$), and the variance falls far below the $\\sigma^2/2$ of two independent draws. If the function is not monotone, for example $g(u) = (u - 0.5)^2$, then $g(U) = g(1-U)$ exactly, $\\rho = 1$, and the pair carries no more information than one draw, so the method doubles the variance per unit of computing."
  - q: "You simulate 2,000 data sets and find that a nominal 95% interval covers the truth in 1,880 of them. Is there evidence that the true coverage is below 95%?"
    a: "The estimated coverage is $1880/2000 = 0.94$. Its Monte Carlo standard error, computed under a true coverage of 0.95, is $\\sqrt{0.95 \\times 0.05/2000} \\approx 0.0049$. The shortfall of 0.01 is about $0.01/0.0049 \\approx 2.05$ standard errors, so the evidence that the coverage is below 95% is moderate, just past the usual 5% cutoff for a two-sided comparison. A run of 20,000 replications would settle it, because it cuts the standard error by a factor of about 3.2."
  - q: "What is the importance-sampling weight, and what goes wrong if the proposal density $g$ has lighter tails than the target $f$?"
    a: "To estimate $\\mathbb{E}_f[h(X)]$ from draws $X_i \\sim g$, you average $h(X_i)\\,w(X_i)$ with weight $w(x) = f(x)/g(x)$, which corrects for sampling from the wrong distribution. The estimator is unbiased whenever $g > 0$ wherever $h f \\ne 0$. If $g$ has lighter tails than $f$, the weight $f/g$ grows without bound in the tails, and the second moment $\\mathbb{E}_g[h^2 w^2]$ can be infinite. The estimator is then still unbiased but has infinite variance, so it is dominated by rare huge weights and no standard error from the central limit theorem applies."
---

The [large samples](/book/12-large-samples) chapter proved that an average
of independent draws settles on its mean and has an approximately normal
error of size $\sigma/\sqrt n$. Here you turn that result into a computing
tool. You learn how a computer manufactures draws from a chosen
distribution, how to estimate an expectation by averaging those draws, how
large the resulting error is, how to shrink it without more draws, and how to
use simulation to audit a confidence interval or a test.

## What you already know

- If $U \sim \operatorname{Uniform}(0,1)$ and $F$ is a continuous, strictly
  increasing distribution function, then $F^{-1}(U)$ has distribution
  function $F$ ([random variables](/book/07-random-variables)).
- The weak law: $\bar X_n \xrightarrow{p} \mu$ when the variance is finite.
- The central limit theorem: $\sqrt n(\bar X_n - \mu)/\sigma \xrightarrow{d} N(0,1)$.
- $\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\operatorname{Cov}(X, Y)$.
- A geometric random variable with success probability $p$ has mean $1/p$.

## Pseudo-random numbers and seeds

Every simulation starts from a stream of numbers that behave like independent
$\operatorname{Uniform}(0,1)$ draws. A computer produces them by a fixed rule,
so they are pseudo-random: deterministic, but hard to tell apart from random
by any statistical test you would run. The oldest rule is the **linear
congruential generator**. Given integers $a$, $c$, and $m$, and a starting
value $x_0$ called the **seed**, it computes

$$x_{k+1} = (a\,x_k + c) \bmod m, \qquad u_k = x_k/m$$

With $a = 5$, $c = 3$, $m = 16$, and seed $x_0 = 7$, the sequence runs
$6, 1, 8, 11, 10, 5, \dots$, so the first uniforms are $0.375, 0.0625, 0.5,
0.6875$. It visits all 16 values before repeating, so its **period** is 16. A
real generator uses a modulus near $2^{64}$ or a better design, such as the
PCG64 generator in `numpy`, so the period is far longer than any simulation.

The same seed always reproduces the same stream. Fix the seed and record it,
so that anyone can rerun your simulation and get the same numbers. Change the seed for a fresh run.

## Inverse-transform sampling

Turning uniforms into draws from a target $F$ is the next step. For a
continuous, strictly increasing $F$, set $X = F^{-1}(U)$. The exponential
distribution with rate $\lambda$ has $F(x) = 1 - e^{-\lambda x}$, so
$X = -\log(1-U)/\lambda$.

A discrete $F$ is a step function with no inverse, so you use the
**generalised inverse**

$$F^{-1}(u) = \min\{x : F(x) \ge u\}$$

For values $x_1 < x_2 < \cdots$, this returns $x_j$ when
$F(x_{j-1}) < U \le F(x_j)$, which happens with probability
$F(x_j) - F(x_{j-1}) = p(x_j)$. For $p(1) = 0.2$, $p(2) = 0.5$, and
$p(3) = 0.3$, the cumulative values are 0.2, 0.7, and 1, so $u = 0.62$ gives
$X = 2$.

When $F^{-1}$ has no closed form, a special construction often exists. The
**Box–Muller** transform turns two independent uniforms into two independent
standard normals: $Z_1 = \sqrt{-2\log U_1}\cos(2\pi U_2)$ and
$Z_2 = \sqrt{-2\log U_1}\sin(2\pi U_2)$.

## Acceptance–rejection

For a density $f$ that has no usable inverse, pick a **proposal** density $g$
that you can sample from and a constant $c$ with $f(x) \le c\,g(x)$ for every
$x$. Then repeat the following steps until a draw is accepted:

1. Draw $Y \sim g$ and an independent $U \sim \operatorname{Uniform}(0,1)$.
2. If $U \le f(Y)/\{c\,g(Y)\}$, return $X = Y$.

The accepted value has density $f$. The probability of accepting a proposal
with $Y \le x$ is

$$P(Y \le x, \text{accept}) = \int_{-\infty}^{x} g(y)\,\frac{f(y)}{c\,g(y)}\,dy = \frac{F(x)}{c}$$

Letting $x \to \infty$ gives an **acceptance rate** of $1/c$, and dividing
the two gives $P(X \le x) = F(x)$. The number of proposals per accepted draw
is geometric with mean $c$, so you want the smallest valid $c$, which is
$\max_x f(x)/g(x)$.

For the $\operatorname{Beta}(2,2)$ density $f(x) = 6x(1-x)$ on $(0,1)$ with a
uniform proposal, $c = \max f = 1.5$, so two proposals in three are accepted.

## Monte Carlo integration and its error

Write the quantity you want as an expectation, $\theta = \mathbb{E}[h(X)]$.
With $X_1, \dots, X_n$ independent draws, the **Monte Carlo estimator** is

$$\hat\theta_n = \frac{1}{n}\sum_{i=1}^n h(X_i), \qquad \operatorname{SE}(\hat\theta_n) = \frac{\sigma}{\sqrt n}, \quad \sigma^2 = \operatorname{Var}(h(X))$$

It is unbiased, the weak law makes it consistent, and the central limit
theorem gives the approximate 95% interval $\hat\theta_n \pm 1.96\,s/\sqrt n$,
with $s$ the sample standard deviation of the $h(X_i)$. An integral
$\int_0^1 h(x)\,dx$ is the case $X \sim \operatorname{Uniform}(0,1)$.

The error falls like $1/\sqrt n$ whatever the dimension of $X$, which is why
Monte Carlo beats grid methods for integrals over many variables. The price is
slow progress: each extra decimal place costs 100 times as many draws.

**Choosing $n$.** For a 95% half-width of $\varepsilon$, you need
$n \ge (1.96\,\sigma/\varepsilon)^2$. Run a short pilot, estimate $\sigma$ by
$s$, and plug it in. For a probability $p$, $\sigma^2 = p(1-p)$, so
$p = 0.5$ gives the worst case.

```demo
{ "id": "lln-running-mean", "caption": "Watch the running mean wander early and settle, and notice that halving its wobble takes four times as many draws." }
```

## Variance reduction

Variance reduction lowers $\sigma$ so that the same $n$ buys a smaller error.
The following three methods are the standard ones.

**Antithetic variates.** Pair each $U$ with $1 - U$, which is also uniform,
and average $\tfrac12\{h(U) + h(1-U)\}$. With $\rho$ the correlation between
$h(U)$ and $h(1-U)$, each pair has variance $\tfrac{\sigma^2}{2}(1 + \rho)$,
against $\tfrac{\sigma^2}{2}$ for two independent draws. A monotone $h$ makes
$\rho < 0$, so the pair beats two independent draws.

**Control variates.** Find a variable $C$ correlated with $h(X)$ whose mean
$\mu_C$ you know exactly, and average $Y_c = h(X) + b(C - \mu_C)$. It has the
same mean for any $b$, and its variance
$\sigma^2 + b^2\operatorname{Var}(C) + 2b\operatorname{Cov}(h(X), C)$ is
smallest at

$$b^* = -\frac{\operatorname{Cov}(h(X), C)}{\operatorname{Var}(C)}, \qquad \operatorname{Var}(Y_{b^*}) = \sigma^2(1 - \rho^2)$$

Here $\rho$ is the correlation between $h(X)$ and $C$. In practice you
estimate $b^*$ from the same draws, which adds a bias that vanishes as $n$
grows.

**Importance sampling.** To estimate $\theta = \mathbb{E}_f[h(X)]$, draw
$X_1, \dots, X_n$ from another density $g$ and reweight:

$$\hat\theta_{\text{IS}} = \frac{1}{n}\sum_{i=1}^n h(X_i)\,w(X_i), \qquad w(x) = \frac{f(x)}{g(x)}$$

This is unbiased because $\mathbb{E}_g[h w] = \int h\,(f/g)\,g = \mathbb{E}_f[h]$.
A good $g$ puts its draws where $h f$ is large. For $\theta = P(Z > 3) =
0.00135$ with $Z \sim N(0,1)$, plain sampling with $n = 10{,}000$ sees about
13 exceedances and has standard error 0.00037, which is 27% of $\theta$.
Drawing from $N(3, 1)$ and using $w(x) = e^{-3x + 4.5}$ cuts the standard
error to 0.000025, a variance about 218 times smaller.

## Checking a procedure by simulation

A confidence interval or a test makes a promise: 95% coverage, or a 5% chance
of rejecting a true null. That promise rests on assumptions, and simulation
tests it directly. Fix a true model, generate $R$ data sets, apply the
procedure to each, and count. The coverage estimate $\hat p$ is a proportion,
so its Monte Carlo standard error is $\sqrt{\hat p(1-\hat p)/R}$. Pinning a
coverage near 0.95 to within $\pm 0.005$ needs $R \ge 1.96^2 \times 0.95
\times 0.05 / 0.005^2 \approx 7{,}300$ replications.

Take samples of size $n = 10$ from an exponential distribution with mean 1
and apply the 95% $t$ interval. In 200,000 replications the interval covers
the true mean only 90.0% of the time, with standard error 0.0007. The
matching two-sided $t$ test of $H_0 : \mu = 1$ at $\alpha = 0.05$ rejects 10.0%
of the time, so its **size** is about double the nominal level.

```demo
{ "id": "confidence-coverage", "caption": "Draw many samples, build an interval from each, and compare the share that covers the truth with the nominal level." }
```

## Assumptions and when they fail

- **Independent, uniform inputs.** Every result here assumes the generator's
  output behaves like independent uniforms. A short-period or poorly chosen
  linear congruential generator repeats or puts its points on a few planes in
  several dimensions, and the error bars no longer mean anything. Use a
  modern library generator.
- **Finite variance.** The $\sigma/\sqrt n$ error bar needs
  $\operatorname{Var}(h(X)) < \infty$. Estimating $\int_0^1 x^{-1/2}\,dx = 2$
  by averaging $U^{-1/2}$ gives a consistent answer with infinite variance,
  so the interval from $s$ is meaningless.
- **A valid envelope.** Acceptance–rejection needs $f \le c\,g$ everywhere.
  Where the envelope dips below $f$, the output is undersampled there, and
  the sampler is silently wrong.
- **Proposal support and tails.** Importance sampling needs $g > 0$ wherever
  $h f \ne 0$. A $g$ with lighter tails than $f$ makes the weights unbounded
  and can make the variance infinite.
- **Monotonicity for antithetic pairs.** For a non-monotone $h$, $\rho$ can be
  positive, and antithetic pairs then do worse than independent draws.

## A worked example

Estimate $\theta = \int_0^1 e^x\,dx = e - 1 \approx 1.71828$ with a budget of
10,000 uniforms. The exact moments give $\sigma^2 = \operatorname{Var}(e^U)
= (e^2 - 1)/2 - (e - 1)^2 \approx 0.2420$, so plain Monte Carlo has standard
error $\sqrt{0.2420/10{,}000} \approx 0.0049$. A 95% half-width of 0.001
would need about $(1.96 \times 0.492/0.001)^2 \approx 930{,}000$ draws.

For antithetic pairs, $\operatorname{Cov}(e^U, e^{1-U}) = e - (e-1)^2 \approx
-0.2342$, so $\rho \approx -0.968$ and each pair average has variance
$\approx 0.00391$. With 5,000 pairs the standard error is about 0.00088.

For the control variate $C = U$ with $\mu_C = 1/2$,
$\operatorname{Cov}(e^U, U) = 1 - (e-1)/2 \approx 0.1409$ and
$\operatorname{Var}(U) = 1/12$, so $b^* \approx -1.690$, $\rho \approx 0.992$,
and the variance falls to $0.2420(1 - \rho^2) \approx 0.00394$, a standard
error of about 0.00063. The following code runs all three on the same draws.

```python
import numpy as np

rng = np.random.default_rng(42)          # fixed seed: reproducible run
n = 10_000                               # budget of uniform draws
u = rng.uniform(size=n)

plain = np.exp(u)                        # h(U) = e^U
anti = (np.exp(u[: n // 2]) + np.exp(1 - u[: n // 2])) / 2   # 5,000 pairs
b = -np.cov(plain, u)[0, 1] / np.var(u, ddof=1)               # estimated b*
cv = plain + b * (u - 0.5)               # control variate, E[U] = 1/2

for name, y in [("plain", plain), ("antithetic", anti), ("control", cv)]:
    est, se = y.mean(), y.std(ddof=1) / np.sqrt(len(y))
    print(f"{name:10s} {est:.5f}  SE {se:.5f}")
```

The run prints 1.71321 (SE 0.00491), 1.71821 (SE 0.00088), and 1.71807 (SE
0.00063). Each interval covers $e - 1$. The two variance-reduction methods
deliver the accuracy of roughly 300,000 and 600,000 plain draws for the price
of 10,000.

## Stepping up

This chapter drew every sample independently, which works when you can
sample the target or a close envelope of it. Many targets in Bayesian
statistics are known only up to a constant, in many dimensions, and no
envelope with a usable $c$ exists. The postgraduate chapter
[Markov chain Monte Carlo and variational inference](/book/17a-monte-carlo-and-mcmc)
replaces independent draws with a Markov chain whose long-run distribution is
the target. It covers the Metropolis–Hastings and Gibbs samplers, the
self-normalised importance sampler, and the central limit theorem for
dependent draws, where the effective sample size replaces $n$. The next
chapter, [Markov chains and stochastic processes](/book/12b-markov-chains-and-stochastic-processes),
supplies the ingredients.
