---
tier: postgrad
minutes: 26
sources:
  - "Robert & Casella, Monte Carlo Statistical Methods, ch. 3, 6, 7, 10, 12"
  - "Gelman et al., Bayesian Data Analysis (3rd ed.), ch. 10–13"
  - "Blei, Kucukelbir & McAuliffe (2017), Variational inference: a review for statisticians"
  - "Vehtari, Gelman, Simpson, Carpenter & Bürkner (2021), Rank-normalization, folding, and localization"
questions:
  - q: "Why does a Metropolis-Hastings sampler need the target density only up to a constant, and what property of its kernel makes the target stationary?"
    a: |
      The target enters the algorithm only through the ratio $\pi(y)/\pi(x)$ in the acceptance probability, so any normalising constant cancels and the unnormalised posterior $p(x \mid \theta)p(\theta)$ is enough. Stationarity comes from detailed balance: $\pi(x)q(x,y)\alpha(x,y) = \min\{\pi(x)q(x,y), \pi(y)q(y,x)\}$ is symmetric in $x$ and $y$, so the flow of probability from $x$ to $y$ equals the flow back. Integrating detailed balance over $x$ gives $\int \pi(x)P(x,dy)\,dx = \pi(dy)$, which is stationarity. Detailed balance alone does not give convergence; that also needs irreducibility and aperiodicity.
  - q: "A Gibbs sampler for a bivariate normal with correlation 0.9 runs for 10,000 iterations. Roughly how many independent draws is the output worth for estimating the mean of the first coordinate, and why?"
    a: |
      About 1,050. Each sweep draws $X \mid Y$ and then $Y \mid X$, each a normal regression with slope $\rho$, so the sequence of $X$ values is an AR(1) process with coefficient $\rho^2 = 0.81$. The integrated autocorrelation time of an AR(1) with coefficient $\phi$ is $(1+\phi)/(1-\phi) = 1.81/0.19 \approx 9.53$, and the effective sample size is $n/\tau \approx 10{,}000/9.53 \approx 1{,}050$. The strong correlation makes each conditional update a short step along a narrow ridge, so successive draws barely move.
  - q: "Mean-field variational inference fitted to the same bivariate normal returns marginal variances of 0.19 instead of 1. Explain where the 0.19 comes from and why the error has that sign."
    a: |
      For a Gaussian target with precision matrix $\Lambda$, the optimal mean-field factor for coordinate $j$ is normal with the correct mean and variance $1/\Lambda_{jj}$, the conditional variance of $\theta_j$ given the other coordinates. With unit variances and correlation $0.9$, $\Lambda_{jj} = 1/(1-\rho^2)$, so the variance is $1-0.81 = 0.19$. The sign comes from the direction of the divergence: $\operatorname{KL}(q \,\|\, p)$ is an expectation under $q$ of $\log(q/p)$, so it is large wherever $q$ puts mass that $p$ does not, and a factorised $q$ cannot stretch along the diagonal ridge without putting mass off it. The minimiser shrinks to fit inside the ridge and understates every marginal variance.
  - q: 'Four chains all report $\hat R = 1.00$. Does that prove the sampler has converged?'
    a: |
      No. $\hat R$ compares between-chain and within-chain variation, so it detects chains that disagree. If every chain is stuck in the same mode of a multimodal posterior, or all chains move too slowly to have left the region near a common starting point, they agree with each other and $\hat R$ is near 1 while the output misrepresents the target. $\hat R$ near 1 is necessary evidence, not sufficient: you still need dispersed starting points, adequate effective sample sizes, and problem-specific checks such as divergent-transition warnings in HMC.
---

[The Bayesian account](/book/17-the-bayesian-account) wrote the posterior as
$p(\theta \mid x) = p(x \mid \theta)p(\theta)/p(x)$ and then worked only
with pairs where $p(x)$ came out in closed form. This tier treats the
general case. You can evaluate the numerator at any $\theta$, the
denominator is an integral you cannot do, and every quantity you want is
another such integral. The tier builds samplers whose output averages to
those integrals, states the theorems that justify the averages and their
error bars, and then replaces sampling by optimisation and names the bias
that optimisation brings. Throughout, $\pi$ is the target density, usually
the posterior, and $\pi(f) = \int f\,d\pi$.

## What you already know

- The posterior is $p(\theta \mid x) \propto p(x \mid \theta)p(\theta)$, and
  posterior means, quantiles, and predictive probabilities are integrals
  against it.
- The strong law of large numbers and the central limit theorem hold for
  averages of independent draws with finite variance.
- A Markov chain with transition kernel $P$ has stationary distribution
  $\pi$ when $\pi P = \pi$, and a finite irreducible aperiodic chain
  converges to it from any start ([Markov chains and stochastic
  processes](/book/12b-markov-chains-and-stochastic-processes)).
- Inversion and rejection sampling produce exact independent draws from a
  one-dimensional distribution ([Simulation and Monte
  Carlo](/book/12a-simulation-and-monte-carlo)).
- $\operatorname{KL}(q \,\|\, p) = \mathbb{E}_q[\log(q/p)] \ge 0$, with
  equality only when $q = p$.

## Why posterior integrals are hard

A posterior expectation $\pi(f)$ is a $d$-dimensional integral. A product
quadrature rule with $m$ nodes per axis costs $m^d$ evaluations, which is
$10^{10}$ for a modest $m = 10$ and $d = 10$. Monte Carlo replaces the grid
by $n$ draws $\theta_1, \dots, \theta_n \sim \pi$ and estimates $\pi(f)$ by
their average, with standard error $\sqrt{\operatorname{Var}_\pi(f)/n}$.
The rate $n^{-1/2}$ does not depend on $d$. That is the case for
simulation, and it needs draws from $\pi$.

## Importance sampling and weight degeneracy

Draw from a proposal $q$ instead and reweight. With unnormalised target
$\gamma \propto \pi$ and weights $w_i = \gamma(\theta_i)/q(\theta_i)$, the
self-normalised estimator is

$$\hat\pi_n(f) = \frac{\sum_{i=1}^n w_i f(\theta_i)}{\sum_{i=1}^n w_i}$$

It is consistent whenever $q > 0$ wherever $\pi > 0$, and biased at order
$1/n$ because it is a ratio. Its accuracy is governed by
$\mathbb{E}_q[w^2]$, with weights scaled to mean 1, and the rule of thumb
$\mathrm{ESS} = (\sum w_i)^2/\sum w_i^2 \approx n/\mathbb{E}_q[w^2]$ reports
how many independent draws the weighted sample is worth.

The weights collapse as dimension grows. Take $\pi = N(0, I_d)$ and
$q = N(0, 4I_d)$, a proposal that covers the target comfortably. In one
dimension $\mathbb{E}_q[w^2] = s^2/\sqrt{2s^2-1}$ with $s = 2$, which is
$4/\sqrt 7 \approx 1.51$. Coordinates are independent, so in $d$ dimensions
it is $1.51^d$: about $62$ at $d = 10$ and about $9.5 \times 10^8$ at
$d = 50$. Ten thousand draws give an effective sample size of about 160 at
$d = 10$ and essentially one at $d = 50$, where a single weight dominates
the sum. If $\pi$ has heavier tails than $q$, $\mathbb{E}_q[w^2]$ is
infinite and the estimator has no central limit theorem at all.

## Metropolis-Hastings and detailed balance

The fix is to let each draw depend on the previous one. From the current
state $x$, propose $y \sim q(x, \cdot)$ and accept it with probability

$$\alpha(x, y) = \min\left\{1, \frac{\pi(y)\,q(y, x)}{\pi(x)\,q(x, y)}\right\}$$

otherwise stay at $x$. Only the ratio $\pi(y)/\pi(x)$ appears, so the
unknown $p(x)$ cancels.

**Theorem (stationarity).** The Metropolis-Hastings kernel $P$ satisfies
detailed balance, $\pi(x)P(x, dy) = \pi(y)P(y, dx)$, and hence $\pi P = \pi$.
The step that carries the proof is that, for $y \ne x$,
$\pi(x)q(x,y)\alpha(x,y) = \min\{\pi(x)q(x,y), \pi(y)q(y,x)\}$, which is
symmetric in $x$ and $y$. Integrating detailed balance over $x$ gives
stationarity.

Stationarity is not convergence. **Theorem (Tierney, 1994).** If $P$ has
stationary distribution $\pi$, is $\pi$-irreducible, and is aperiodic,
then $\lVert P^n(x, \cdot) - \pi\rVert_{\mathrm{TV}} \to 0$ for
$\pi$-almost every $x$, and for every $x$ when the chain is Harris
recurrent. A random-walk proposal with positive density everywhere
supplies irreducibility and aperiodicity for any positive target. This is
the general-state version of the finite-chain theorem in
[Markov chains and stochastic processes](/book/12b-markov-chains-and-stochastic-processes).

## Gibbs sampling

Split $\theta = (\theta_1, \dots, \theta_d)$ and update one block at a time
from its full conditional $\pi(\theta_j \mid \theta_{-j})$. Each update is a
Metropolis-Hastings step whose proposal is the full conditional, and the
acceptance ratio is identically 1. It suits conditionally conjugate models,
where every full conditional is a standard family.

Its weakness is correlation. For a standard bivariate normal with
correlation $\rho$, the conditionals are $X \mid Y = y \sim N(\rho y, 1-\rho^2)$
and symmetrically for $Y$, so the sequence of $X$ values is an AR(1) process
with coefficient $\rho^2$. At $\rho = 0.9$ that coefficient is $0.81$.

## Convergence: ergodic averages and the Markov chain CLT

The estimator is the ergodic average $\bar f_n = n^{-1}\sum_{k=1}^n f(X_k)$.

**Theorem (ergodic theorem).** For a Harris recurrent chain with
stationary $\pi$ and $f \in L^1(\pi)$, $\bar f_n \to \pi(f)$ almost surely
from every starting point.

**Theorem (Markov chain CLT).** If the chain is geometrically ergodic and
$\pi(|f|^{2+\delta}) < \infty$ for some $\delta > 0$, or reversible,
geometrically ergodic, and $f \in L^2(\pi)$, then

$$\sqrt n\,(\bar f_n - \pi(f)) \xrightarrow{d} N(0, \sigma_f^2), \qquad \sigma_f^2 = \operatorname{Var}_\pi(f)\Big(1 + 2\sum_{k=1}^\infty \rho_k\Big)$$

where $\rho_k$ is the lag-$k$ autocorrelation of $f(X_k)$ at stationarity.
Geometric ergodicity, $\lVert P^n(x, \cdot) - \pi \rVert_{\mathrm{TV}} \le M(x) r^n$
with $r < 1$, is usually proved by a drift condition plus a minorisation on
a small set.

The bracket is the **integrated autocorrelation time** $\tau$, and the
**effective sample size** is $n/\tau$. For an AR(1) with coefficient
$\phi$, $\tau = (1+\phi)/(1-\phi)$. The Gibbs chain above has
$\tau = 1.81/0.19 \approx 9.53$, so 10,000 sweeps are worth about 1,050
independent draws. The following block checks that by simulation:

```python
import numpy as np
rng, rho, n = np.random.default_rng(1), 0.9, 10_000
x, y, xs = 0.0, 0.0, np.empty(n)
for k in range(n):
    x = rng.normal(rho * y, np.sqrt(1 - rho**2))
    y = rng.normal(rho * x, np.sqrt(1 - rho**2))
    xs[k] = x
acf = [np.corrcoef(xs[:-h], xs[h:])[0, 1] for h in range(1, 60)]
tau = 1 + 2 * sum(acf)
print(round(tau, 1), round(n / tau))  # theory: 9.53 and 1050
```

**Burn-in** discards the early draws, taken while the chain still remembers
its start. **$\hat R$** runs $m$ chains of length $n$ from dispersed starts,
with mean within-chain variance $W$ and between-chain variance $B$ ($n$
times the variance of the chain means), and reports

$$\hat R = \sqrt{\frac{\frac{n-1}{n}W + \frac{1}{n}B}{W}}$$

Vehtari and colleagues (2021) split each chain in half, rank-normalise the
draws so heavy tails do not distort the variances, and ask for
$\hat R < 1.01$ together with an adequate effective sample size.

## Hamiltonian Monte Carlo

Random-walk proposals diffuse: in $d$ dimensions the step size must shrink
like $d^{-1/2}$ to keep acceptance away from zero, so the chain needs
order $d$ iterations to move a fixed distance, and the optimal acceptance
rate on product targets is $0.234$ (Roberts, Gelman, and Gilks, 1997).
Hamiltonian Monte Carlo uses the gradient. Add a momentum $p \sim N(0, M)$,
set $U(\theta) = -\log\pi(\theta)$ and
$H(\theta, p) = U(\theta) + \tfrac12 p^\top M^{-1}p$, and follow Hamilton's
equations with the leapfrog integrator for $L$ steps. The leapfrog map is
volume-preserving and reversible under a momentum flip, so a
Metropolis-Hastings correction with acceptance
$\min\{1, e^{-\Delta H}\}$ makes the chain exact, and $\Delta H$ is small
because the integrator nearly conserves energy. On product targets the
step size can scale as $d^{-1/4}$, against $d^{-1/3}$ for the Langevin
proposal and $d^{-1/2}$ for the random walk. The No-U-Turn sampler tunes $L$
adaptively.

## Variational inference

Variational inference picks a tractable family $\mathcal{Q}$ and solves
$q^* = \operatorname*{arg\,min}_{q \in \mathcal{Q}} \operatorname{KL}(q \,\|\, p(\cdot \mid x))$.
The objective contains the unknown $p(x)$, and the identity

$$\log p(x) = \underbrace{\mathbb{E}_q[\log p(x, \theta)] - \mathbb{E}_q[\log q(\theta)]}_{\mathrm{ELBO}(q)} + \operatorname{KL}(q \,\|\, p(\cdot \mid x))$$

removes it: $\log p(x)$ does not depend on $q$, so maximising the evidence
lower bound minimises the divergence.

**Mean-field CAVI.** Take $q(\theta) = \prod_j q_j(\theta_j)$. Holding the
other factors fixed, the ELBO is maximised by

$$q_j^*(\theta_j) \propto \exp\{\mathbb{E}_{-j}[\log p(x, \theta_j, \theta_{-j})]\}$$

where $\mathbb{E}_{-j}$ averages over the other factors. Coordinate ascent
cycles through these updates, increases the ELBO at every step, and
converges to a local optimum. In conditionally conjugate models each update
is a closed-form parameter update.

**The direction of KL.** $\operatorname{KL}(q \,\|\, p)$ is an expectation
under $q$, so it punishes $q$ for mass where $p$ has little and is
indifferent to mass of $p$ that $q$ misses. For a Gaussian target with
precision $\Lambda$, CAVI recovers the exact means and gives factor $j$
the variance $1/\Lambda_{jj}$, the conditional variance, which is never
larger than the marginal variance. For the bivariate normal at
$\rho = 0.9$ that is $0.19$ against a true $1$. Mean-field VI
underdisperses, and its credible intervals are too narrow.

## Where the conditions bite

**Detailed balance without irreducibility.** A random-walk sampler on a
mixture of two well-separated normals satisfies detailed balance and is
technically irreducible, but the probability of crossing the gap in any
practical run is negligible. Every chain reports one mode. $\hat R$ catches
this only when chains start in different modes.

**Ergodic is not geometrically ergodic.** An independence sampler with
weights $w = \pi/q$ leaves state $x$ with probability at most $1/w(x)$. If
$\pi$ has heavier tails than $q$, $w$ is unbounded, the chain stalls for
arbitrarily long stretches in the tails, it is not geometrically ergodic,
and the CLT and its error bar can fail even though the ergodic theorem
holds. The same tail condition makes importance sampling's variance
infinite.

**VI has no consistency guarantee for variances.** Under regularity,
variational posteriors concentrate on the truth, but the underdispersion
above does not vanish with more data, so variational credible intervals
can undercover at every sample size.

## Stepping up

This tier stated the convergence theorems qualitatively: chains converge,
averages obey a CLT, and VI underestimates spread. The research tier asks
how fast, as a function of dimension and conditioning. It covers
non-asymptotic mixing-time bounds for Langevin and Hamiltonian samplers
under log-concavity and its relaxations, theory for when variational
posteriors are accurate, couplings that estimate convergence directly,
and two machine learning descendants: diffusion models, which sample by
learning the score $\nabla \log \pi$, and simulation-based inference,
which approximates a posterior when the likelihood cannot be evaluated.
