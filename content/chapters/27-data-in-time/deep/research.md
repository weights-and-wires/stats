---
tier: research
minutes: 20
sources:
  - title: "Ramdas, Grünwald, Vovk, and Shafer (2023), Game-theoretic statistics and safe anytime-valid inference"
    url: "https://arxiv.org/abs/2210.01948"
  - title: "Howard, Ramdas, McAuliffe, and Sekhon (2021), Time-uniform, nonparametric, nonasymptotic confidence sequences"
    url: "https://arxiv.org/abs/1810.08240"
  - title: "Waudby-Smith and Ramdas (2024), Estimating means of bounded random variables by betting"
    url: "https://arxiv.org/abs/2010.09686"
  - title: "Shin, Ramdas, and Rinaldo (2022), E-detectors: a nonparametric framework for sequential change detection"
    url: "https://arxiv.org/abs/2203.03532"
  - title: "Gibbs and Candès (2021), Adaptive conformal inference under distribution shift"
    url: "https://arxiv.org/abs/2106.00170"
  - title: "Ramdas, Ruf, Larsson, and Koolen (2022), Testing exchangeability: fork-convexity, supermartingales, and e-processes"
    url: "https://arxiv.org/abs/2102.00630"
  - title: "Vovk and Wang (2021), E-values: calibration, combination, and applications"
    url: "https://arxiv.org/abs/1912.06116"
  - title: "Johari, Pekelis, and Walsh (2015), Always valid inference: bringing sequential analysis to A/B testing"
    url: "https://arxiv.org/abs/1512.04922"
---

The core tier named the construction behind anytime-valid inference, a
nonnegative process with expectation at most 1 under the null, and Ville's
inequality as the tool that bounds it. This page proves Ville's inequality,
builds a confidence sequence from it with every constant explicit, shows how
the SPRT and CUSUM become special cases of e-processes and e-detectors, and
proves the one guarantee adaptive conformal inference offers under arbitrary
drift. It then maps the literature and restates the open problems more
precisely than the core tier had room for.

## Ville's inequality and a confidence sequence built by hand

**Ville's inequality.** Let $M_0 = 1$ and let $(M_t)$ be a nonnegative
supermartingale. Then $P(\exists\, t : M_t \ge 1/\alpha) \le \alpha$.

*Proof.* Let $\tau = \inf\{t : M_t \ge 1/\alpha\}$. For each fixed $n$, the
stopping time $\tau \wedge n$ is bounded, so optional stopping gives
$\mathbb{E}[M_{\tau\wedge n}] \le M_0 = 1$. Since $M \ge 0$ and
$M_\tau \ge 1/\alpha$ on $\{\tau \le n\}$,
$\alpha^{-1}P(\tau \le n) \le \mathbb{E}[M_{\tau\wedge n}] \le 1$. Let
$n \to \infty$. $\square$

Compare this with Wald's identity on the postgraduate Going deeper page, which needed
$\mathbb{E}\tau < \infty$. Ville needs nothing about $\tau$, because
nonnegativity controls what happens on $\{\tau = \infty\}$. That is the
whole reason nonnegative processes are the currency of anytime-valid
inference.

**A worked instance: the normal mixture.** Let $X_i$ be i.i.d. $N(\mu, 1)$ and
$S_t = \sum_{i\le t}(X_i - \mu)$. For each $\lambda$,
$M_t(\lambda) = \exp(\lambda S_t - t\lambda^2/2)$ is a martingale with mean 1.
A mixture of martingales is a martingale, by Fubini, so mix over
$\lambda \sim N(0, \rho^{-2})$. Completing the square in the Gaussian
integral gives the closed form

$$M_t = \int M_t(\lambda)\,\frac{\rho}{\sqrt{2\pi}}e^{-\rho^2\lambda^2/2}\,d\lambda = \sqrt{\frac{\rho^2}{t+\rho^2}}\exp\Big(\frac{S_t^2}{2(t+\rho^2)}\Big)$$

A numerical integration at $S = 3$, $t = 10$, $\rho = 1$ returns 0.45391, which
matches the closed form. Ville's inequality says that, with probability at
least $1 - \alpha$, $M_t < 1/\alpha$ at every $t$ simultaneously. Solving for
$S_t$ gives the confidence sequence

$$\mu \in \bar X_t \pm \frac{1}{t}\sqrt{(t+\rho^2)\log\frac{t+\rho^2}{\rho^2\alpha^2}} \quad \text{for all } t \ge 1$$

With $\rho = 1$ and $\alpha = 0.05$, the following table compares the
half-width with the fixed-$t$ interval $1.96/\sqrt t$.

| $t$ | Confidence sequence | Fixed-$t$ interval | Half-width times $\sqrt t$ |
|---|---|---|---|
| 10 | 0.961 | 0.620 | 3.04 |
| 100 | 0.327 | 0.196 | 3.27 |
| 1,000 | 0.114 | 0.062 | 3.59 |
| 10,000 | 0.039 | 0.020 | 3.90 |

The last column is $\sqrt t$ times the half-width, and it grows like
$\sqrt{\log t}$. The price of validity at every time is a logarithmic factor.
It cannot be avoided entirely. By the law of the iterated logarithm, $S_t$
exceeds $\sqrt{2t\log\log t}$ infinitely often, so any confidence sequence
narrower than that rate fails with probability 1. The stitching construction
of Howard and coauthors attains the $\sqrt{\log\log t / t}$ rate, and the
mixture above pays $\sqrt{\log t / t}$ in exchange for a closed form.

The alternative, testing $|\sqrt t\,\bar X_t| > 1.96$ at every $t$, is what
continuous monitoring of a dashboard does. In 20,000 simulated null runs, it
rejects at some $t \le 100$ in 37.7% of runs and at some $t \le 1000$ in
53.2%. The law of the iterated logarithm says this tends to 100% as the
horizon grows. The mixture sequence was violated in 3.0% of the same runs, as
Ville's inequality requires.

## From the SPRT to e-processes and e-detectors

An **e-variable** for a null $\mathcal P$ is a nonnegative $E$ with
$\mathbb{E}_P[E] \le 1$ for every $P \in \mathcal P$. An **e-process** is a
nonnegative process $(E_t)$ with $\mathbb{E}_P[E_\tau] \le 1$ for every
stopping time $\tau$ and every $P \in \mathcal P$. A test martingale, a
nonnegative martingale with initial value 1 under every null distribution, is
the simplest e-process.

**The SPRT is a special case.** For a simple null, the likelihood ratio
$\Lambda_t = \prod_{i\le t}f_1(X_i)/f_0(X_i)$ is a test martingale.
Rejecting when $\Lambda_t \ge 1/\alpha$, and never accepting, is a level-$\alpha$
test at every stopping time by Ville. Wald's upper boundary $A \approx (1-\beta)/\alpha$
is this rule with the constant sharpened, because Wald also stops to accept.

**Growth-rate optimality, in the simple case.** Under $f_1$, the law of large
numbers gives $t^{-1}\log\Lambda_t \to \mathrm{KL}(f_1\,\Vert\,f_0)$, so the
time to reach $1/\alpha$ is about $\log(1/\alpha)/\mathrm{KL}$. For $N(0,1)$
against $N(1,1)$ at $\alpha = 0.05$, that is $\log 20/0.5 = 6.0$. The
likelihood ratio is the best possible e-variable for this purpose. For any
e-variable $E$ against $f_0$, Jensen's inequality gives

$$\mathbb{E}_1\log E - \mathbb{E}_1\log\frac{f_1}{f_0} = \mathbb{E}_1\log\frac{E f_0}{f_1} \le \log\mathbb{E}_1\Big[\frac{Ef_0}{f_1}\Big] = \log\mathbb{E}_0[E] \le 0$$

This is Kelly betting. The e-variable that maximises expected log-wealth
under the alternative is the likelihood ratio, and the maximum growth rate is
the Kullback-Leibler divergence.

**Composite alternatives.** Two devices replace a single $f_1$. Mixing, as in
the normal example, averages the likelihood ratio over a prior on the
alternative. The predictable plug-in replaces $\theta_1$ at time $i$ by an
estimate $\hat\theta_{i-1}$ built from $X_1, \dots, X_{i-1}$ only. The product
$\prod_i f_{\hat\theta_{i-1}}(X_i)/f_0(X_i)$ is still a test martingale under
$f_0$, because each factor has conditional mean 1. For bounded observations
$X_i \in [0,1]$, the betting martingale

$$K_t(m) = \prod_{i \le t}\big(1 + \lambda_i(X_i - m)\big), \qquad \lambda_i \in \Big[-\frac{1}{1-m}, \frac{1}{m}\Big] \text{ predictable}$$

is a nonnegative martingale whenever $\mathbb{E}[X_i \mid \mathcal F_{i-1}] = m$,
with no independence and no parametric form assumed. The set
$\{m : K_t(m) < 1/\alpha\}$ is a confidence sequence. Waudby-Smith and Ramdas
show that choosing $\lambda_i$ well makes it the tightest known for bounded
means.

**Composite nulls.** Here the picture changes. For the null that a binary
sequence is exchangeable, Ramdas, Ruf, Larsson, and Koolen prove that every
nonnegative supermartingale under the whole null is nonincreasing, so tests
built from supermartingales are powerless. Yet a nontrivial e-process
exists, built from universal inference and the method of mixtures. E-processes
are strictly more general than test martingales, and the gap matters exactly
for the nulls a time series analyst cares about. It is proved for
exchangeability, and it plausibly matters for stationarity, which is open
(see the open problems).

**Change detection.** The postgraduate Going deeper page proved that CUSUM is a maximum of
SPRTs started at each time, and that the Shiryaev-Roberts sum $R_n$ satisfies
$\mathbb{E}_0 N \ge e^h$. Shin, Ramdas, and Rinaldo abstract both. An
**e-detector** is a sum or maximum of e-processes $E^{(k)}_t$, each started
at time $k$. Each $E^{(k)}$ is required to be an e-process conditionally on
the past at its start: $\mathbb{E}_P[E^{(k)}_\tau \mid \mathcal F_{k-1}] \le 1$
for every stopping time $\tau \ge k$. The Shiryaev-Roberts version is
$M_t = \sum_{k\le t}E^{(k)}_t$. Conditioning each term on $\mathcal F_{k-1}$
bounds its contribution by $P(N \ge k)$, and summing over $k$ gives $\mathbb{E}_P[M_N] \le \mathbb{E}_P[N]$ for every stopping
time $N$ and every pre-change law $P$. Stop at the first $t$ with
$M_t \ge 1/\alpha$. Then $\mathbb{E}_P[N] \ge \mathbb{E}_P[M_N] \ge 1/\alpha$,
the same argument as the postgraduate Going deeper page's proof of Lorden's bound. The
run-length guarantee holds for any pre-change class, parametric or not.

## Adaptive conformal inference: a guarantee without exchangeability

Gibbs and Candès run conformal prediction with a level that moves. At each
time $t$, form the conformal set $\hat C_t(\alpha_t)$ at level $\alpha_t$, observe
$Y_t$, record $\mathrm{err}_t = \mathbf 1\{Y_t \notin \hat C_t(\alpha_t)\}$, and
update

$$\alpha_{t+1} = \alpha_t + \gamma(\alpha - \mathrm{err}_t)$$

with a step size $\gamma > 0$. Use the conventions that $\alpha_t \le 0$ gives
the whole space, so $\mathrm{err}_t = 0$, and $\alpha_t \ge 1$ gives the
empty set, so $\mathrm{err}_t = 1$.

**Proposition.** For every sequence of data, with no probabilistic assumption
at all,

$$\Big|\frac1T\sum_{t=1}^T\mathrm{err}_t - \alpha\Big| \le \frac{\max(\alpha_1, 1-\alpha_1) + \gamma}{\gamma T}$$

*Proof.* First, $\alpha_t \in [-\gamma, 1+\gamma]$ for all $t$, by induction.
If $\alpha_t < 0$, then $\mathrm{err}_t = 0$ and $\alpha_t$ rises by
$\gamma\alpha$. If $\alpha_t > 1$, then $\mathrm{err}_t = 1$ and it falls by
$\gamma(1-\alpha)$. From inside $[0,1]$, one step moves it by at most
$\gamma$. Second, the update telescopes:
$\alpha_{T+1} - \alpha_1 = \gamma\sum_{t\le T}(\alpha - \mathrm{err}_t)$.
Divide by $\gamma T$ and use $|\alpha_{T+1} - \alpha_1| \le \max(\alpha_1, 1-\alpha_1) + \gamma$. $\square$

With $\alpha = \alpha_1 = 0.1$, $\gamma = 0.005$, and $T = 10{,}000$, the bound
is $0.905/50 = 0.018$. The long-run miscoverage lies in $[0.082, 0.118]$ for
any sequence, even one chosen by an adversary who sees the method.

The proof shows what the guarantee is and is not. It is an online-learning
guarantee, the long-run error bound of online gradient descent on the
pinball loss. It says
nothing about $P(Y_t \in \hat C_t)$ at any particular $t$, and it says nothing
about coverage within a subgroup or a time window shorter than about
$1/\gamma$. A larger $\gamma$ adapts faster to drift and makes the sets
unstable. A smaller $\gamma$ is stable and slow. Barber, Candès, Ramdas, and
Tibshirani approach the same problem from the other side. With fixed weights
$w_i \in [0, 1]$ on calibration points, they bound the coverage loss by
$\sum_i w_i\,d_{TV}(Z, Z^i)/(1 + \sum_i w_i)$. Here $Z$ is the full data
sequence and $Z^i$ is the same sequence with the test point swapped into
position $i$. The loss is small when the weights favour
calibration points that are nearly exchangeable with the test point.

## A map of the literature

The problem of testing while the data arrive has three lines of work that
developed separately and have been converging since about 2018. The
following list names what each established:

- **Sequential testing.** Wald's SPRT (1945) and its optimality (Wald and
  Wolfowitz, 1948) settled simple against simple. Darling and Robbins, in the
  late 1960s, introduced confidence sequences and the method of mixtures, and
  Robbins and Siegmund developed boundary-crossing probabilities for them. Lai
  extended the theory to composite hypotheses and generalised likelihood
  ratios through the 1970s to 1990s.
- **Quickest change detection.** Page's CUSUM (1954), Shiryaev's Bayesian
  formulation, Roberts' statistic, Lorden's minimax criterion and asymptotic
  optimality (1971), Moustakides' exact optimality (1986), and Pollak's
  optimality results for Shiryaev-Roberts fixed the parametric theory.
  Offline changepoint estimation grew alongside it, with PELT's exact linear-time
  search (Killick, Fearnhead, and Eckley), wild binary segmentation
  (Fryzlewicz), and sparse projection for high-dimensional means (Wang and
  Samworth).
- **Anytime-valid inference.** Howard and coauthors unified sub-Gaussian,
  sub-exponential, and empirical-Bernstein confidence sequences under one
  supermartingale condition. Waudby-Smith and Ramdas recast confidence
  sequences as betting. Grünwald, de Heide, and Koolen's safe testing, and
  Shafer and Vovk's game-theoretic probability, supplied the e-value view. The
  survey by Ramdas, Grünwald, Vovk, and Shafer and the Ramdas-Wang monograph
  consolidate it. Shin, Ramdas, and Rinaldo brought change detection into
  the same framework.
- **Distribution-free prediction for dependent data.** Chernozhukov,
  Wüthrich, and Zhu gave conformal methods that are exact under
  exchangeability and approximately valid under weak dependence, using block
  permutations. Xu and Xie's ensemble method targeted time series directly.
  Gibbs and Candès dropped probabilistic assumptions in favour of a long-run
  frequency guarantee, and Angelopoulos, Candès, and Tibshirani generalised
  the update into a control-theoretic family.
- **Practice.** Johari, Pekelis, and Walsh's always-valid p-values, built from
  a mixture SPRT, moved anytime-valid inference into commercial A/B testing
  platforms, where continuous monitoring had been inflating false-positive
  rates.

## Open problems, stated as theorems someone has to prove

The core tier gave four open questions. The following statements sharpen
them into the form a paper would have to establish.

**Optimal delay for nonparametric change detection.** Let $\mathcal P_0$ and
$\mathcal P_1$ be nonparametric classes, for example all laws on $[0,1]$ with
mean at most $m_0$ and at least $m_1$. E-detectors achieve an average run
length of at least $\gamma$ under every $P \in \mathcal P_0$. The open problem
is a matching pair of results. The first is a lower bound on the worst-case
delay over $\mathcal P_1$ of the form $(1 + o(1))\log\gamma/\mathcal K$, where
$\mathcal K$ is the appropriate information quantity between the classes. The
second is a procedure attaining it. Shin, Ramdas, and Rinaldo obtain
near-optimal delay in sub-Gaussian and sub-exponential cases. The general
case, and the right $\mathcal K$, are not settled.

**Coverage at each time under structured drift.** ACI's guarantee is a
long-run average, and no method can promise
$P(Y_t \in \hat C_t \mid \mathcal F_{t-1}) \ge 1 - \alpha$ at every $t$ against
arbitrary drift, because an adversary can move the distribution after seeing
the set. The open problem is to find the weakest restriction on the sequence
of laws $P_t$, such as a bound on $\sum_t d_{TV}(P_t, P_{t+1})$ or a mixing
condition, under which a per-time coverage bound
$P(Y_t \in \hat C_t) \ge 1 - \alpha - \epsilon_t$ holds with an explicit
$\epsilon_t \to 0$. It should come with a lower bound showing $\epsilon_t$
cannot be smaller.

**Which time series nulls admit powerful e-processes.** For
exchangeability, supermartingales are powerless and e-processes are not.
There is no general characterisation of which composite nulls, among
stationarity, a unit root, a given Markov order, or a given mixing rate,
admit e-processes that grow at a positive rate under a stated alternative.
The same question includes finding the growth-rate-optimal e-process when one
exists. For the unit-root null, a positive answer would give an
anytime-valid analogue of the Dickey-Fuller test with a growth-rate guarantee.

**Merging under partially known dependence.** An average of e-values is an
e-value under any dependence, and a product is one under sequential
conditioning. Under fully unknown dependence the question is settled: Vovk
and Wang show that the arithmetic mean dominates every symmetric e-merging
function. The open case sits between the two extremes. When e-processes are
computed on overlapping windows of one series with a known lag structure, or
on streams whose dependence is partly specified, beating the average should
be possible. A merging rule that uses that partial knowledge, keeps validity,
and provably gains power has not been characterised.

## Further reading

- [Ramdas, Grünwald, Vovk, and Shafer, Game-theoretic statistics and safe anytime-valid inference](https://arxiv.org/abs/2210.01948)
  (2023) surveys e-values, test martingales, and Ville's inequality from first
  principles and is the best single entry point.
- [Howard, Ramdas, McAuliffe, and Sekhon](https://arxiv.org/abs/1810.08240)
  (2021) prove the sub-$\psi$ supermartingale framework, the normal-mixture
  and stitched boundaries, and their constants.
- [Waudby-Smith and Ramdas](https://arxiv.org/abs/2010.09686) (2024) develop
  confidence sequences as betting and show how to choose the bets.
- [Shin, Ramdas, and Rinaldo](https://arxiv.org/abs/2203.03532) (2022)
  introduce e-detectors and derive run-length and delay bounds for
  nonparametric change detection.
- [Gibbs and Candès](https://arxiv.org/abs/2106.00170) (2021) give adaptive
  conformal inference and the long-run coverage proposition proved on this
  page.
- [Johari, Pekelis, and Walsh](https://arxiv.org/abs/1512.04922) (2015) show
  how a mixture SPRT becomes an always-valid p-value in a production A/B
  testing system.
