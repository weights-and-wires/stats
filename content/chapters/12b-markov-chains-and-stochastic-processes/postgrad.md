---
tier: postgrad
minutes: 30
sources:
  - "Norris, Markov Chains ch. 1–4"
  - "Durrett, Probability: Theory and Examples ch. 4–5"
  - "Karlin & Taylor, A First Course in Stochastic Processes ch. 2–5"
  - "Resnick, Adventures in Stochastic Processes ch. 2–5"
questions:
  - q: "Explain why the simple symmetric random walk on $\\mathbb{Z}$ is recurrent but has no stationary distribution."
    a: "By Stirling's formula $p_{00}^{(2n)} = \\binom{2n}{n}2^{-2n} \\sim (\\pi n)^{-1/2}$, whose sum diverges, so the walk returns to 0 with probability 1 and is recurrent. A stationary distribution would have to be invariant under shifts, because every state looks the same, so it would assign equal mass to every integer, which no probability distribution can do. Equivalently, the mean return time $m_0$ is infinite, so the walk is null recurrent, and an irreducible chain has a stationary distribution exactly when it is positive recurrent."
  - q: "The symmetric walk started at 0 and stopped at $T$, the first time it hits 1, has $S_T = 1$, so $\\mathbb{E}[S_T] = 1 \\ne 0 = \\mathbb{E}[S_0]$. Which hypothesis of the optional stopping theorem fails?"
    a: "$T$ is finite almost surely because the walk is recurrent, but $T$ is not bounded and $\\mathbb{E}[T] = \\infty$. The increments are bounded, so the version requiring $\\mathbb{E}[T] < \\infty$ with bounded increments fails at the first condition. The stopped process $S_{n \\wedge T}$ is also not uniformly integrable, since it can fall arbitrarily far below 0 before reaching 1. Every version of the theorem needs some such control, and without it a fair game can be stopped at a favourable time."
  - q: "Show that the extinction probability of a Galton–Watson process with offspring probabilities $p_0 = 1/4$, $p_1 = 1/4$, $p_2 = 1/2$ is $1/2$."
    a: "The offspring generating function is $\\varphi(s) = 1/4 + s/4 + s^2/2$, and the mean is $\\varphi'(1) = 1/4 + 1 = 5/4 > 1$. The extinction probability is the smallest root of $\\varphi(s) = s$ in $[0, 1]$. That equation is $2s^2 - 3s + 1 = 0$, with roots $1/2$ and $1$, so the extinction probability is $1/2$. The smallest root is the right one because $P(Z_n = 0) = \\varphi_n(0)$ increases from 0 and stops at the first fixed point it meets."
  - q: "A chain on three states arranged in a cycle moves clockwise with probability $2/3$ and anticlockwise with probability $1/3$. Is its stationary distribution uniform, and is the chain reversible?"
    a: "The matrix is doubly stochastic, since each column also sums to 1, so the uniform distribution is stationary. Detailed balance would need $\\tfrac13 \\cdot \\tfrac23 = \\tfrac13 \\cdot \\tfrac13$ for each neighbouring pair, which fails. Kolmogorov's criterion confirms this: around the cycle, the product of clockwise probabilities is $8/27$ and the anticlockwise product is $1/27$. The chain is stationary but not reversible, and detailed balance is a sufficient condition for stationarity, not a necessary one."
---

The undergraduate tier worked with finite chains and stated the limit
theorem without proof. This tier moves to countable state spaces, where
recurrence alone no longer guarantees a stationary distribution, and gives
the two proof ideas that carry the theory: regeneration at return times and
coupling. It then develops reversibility, continuous-time chains, renewal
theory, martingales, and branching processes, the toolkit a statistician
needs for Markov chain Monte Carlo, sequential testing, and survival models.

## What you already know

- For a finite irreducible aperiodic chain, $p_{ij}^{(n)} \to \pi_j$ with
  $\pi = \pi P$ unique, and $\pi_j = 1/m_j$.
- First-step analysis gives hitting probabilities and expected hitting times
  as the minimal nonnegative solutions of linear systems.
- The Poisson process has independent Poisson increments, or equivalently
  independent exponential gaps.
- Kolmogorov's strong law: an i.i.d. sequence with $\mathbb{E}|X_1| < \infty$
  has $\bar X_n \to \mathbb{E}[X_1]$ almost surely.
- Conditional expectation given a $\sigma$-field, and the tower property.

## Recurrence on a countable state space

Let $T_i^+ = \inf\{n \ge 1 : X_n = i\}$ be the return time to $i$ and
$m_i = \mathbb{E}_i[T_i^+]$. A recurrent state is **positive recurrent** if
$m_i < \infty$ and **null recurrent** if $m_i = \infty$. Both are class
properties.

**Pólya's theorem.** The simple symmetric random walk on $\mathbb{Z}^d$ is
recurrent for $d \le 2$ and transient for $d \ge 3$. The proof counts
returns: $p_{00}^{(2n)}$ decays like $n^{-d/2}$, and $\sum_n n^{-d/2}$
diverges exactly when $d \le 2$. In three dimensions the walk returns to the
origin with probability about $0.34$. In one dimension it is null
recurrent.

## Stationary distributions and the ergodic theorem

**Theorem.** An irreducible chain has a stationary distribution if and only
if it is positive recurrent. The distribution is then unique and
$\pi_j = 1/m_j$.

The step that carries the proof builds an invariant measure from one
excursion. Fix a recurrent state $i$ and let $\nu_j$ be the expected number
of visits to $j$ before the chain returns to $i$. Conditioning on the last
step before each visit shows $\nu P = \nu$, and $\sum_j \nu_j = m_i$. The
measure normalises to a probability exactly when $m_i < \infty$.

**Ergodic theorem.** Let the chain be irreducible and positive recurrent
with stationary $\pi$, and let $\sum_j \pi_j |f(j)| < \infty$. From any
initial distribution,

$$\frac1n \sum_{k=0}^{n-1} f(X_k) \to \sum_j \pi_j f(j) \quad \text{almost surely}$$

The proof is regeneration. The strong Markov property makes the excursions
between successive visits to $i$ independent and identically distributed.
The strong law applied to the excursion sums of $f$ and to the excursion
lengths gives the ratio $\mathbb{E}_i[\text{excursion sum}]/m_i$, which
equals $\sum_j \pi_j f(j)$. Aperiodicity is not needed.

**Convergence theorem.** If the chain is also aperiodic, then
$\lVert P^n(i, \cdot) - \pi \rVert_{TV} \to 0$ for every $i$. The proof
couples two copies, one from $i$ and one from $\pi$, run independently
until they meet. Aperiodicity makes the product chain irreducible, and
$\pi \otimes \pi$ is stationary for it, so it is recurrent and the meeting
time $\tau$ is finite. The coupling inequality then gives

$$\lVert P^n(i, \cdot) - \pi \rVert_{TV} \le P(\tau > n) \to 0$$

## Reversibility and detailed balance

A stationary chain is **reversible** if $(X_0, \dots, X_n)$ and
$(X_n, \dots, X_0)$ have the same law. This holds exactly when
**detailed balance** holds:

$$\pi_i p_{ij} = \pi_j p_{ji} \quad \text{for all } i, j$$

Summing over $i$ shows that detailed balance implies stationarity. Every
birth-death chain that has a stationary distribution is reversible, and
random walk on a weighted graph is reversible with $\pi_v$ proportional to
the total weight at $v$. **Kolmogorov's criterion** characterises
reversibility without knowing $\pi$: the product of transition probabilities
around every cycle equals the product around the reversed cycle.

Reversibility is what makes Markov chain Monte Carlo work. To sample from a
target $\pi$ known up to a constant, propose $j$ from $i$ with probability
$q_{ij}$ and accept with probability

$$\alpha(i, j) = \min\!\left(1, \frac{\pi_j q_{ji}}{\pi_i q_{ij}}\right)$$

The resulting kernel satisfies detailed balance with $\pi$, so the ergodic
theorem turns its sample path into averages under $\pi$. A reversible $P$ is
self-adjoint on $L^2(\pi)$, so its spectrum is real, and the gap between 1
and the second largest eigenvalue modulus governs how fast it mixes. [Markov chain Monte Carlo and variational inference](/book/17a-monte-carlo-and-mcmc)
builds on these facts.

## Continuous-time chains and generators

A continuous-time chain on a countable $S$ is specified by rates $q_{ij} \ge 0$
for $j \ne i$, with $q_i = \sum_{j \ne i} q_{ij}$. It holds in $i$ for an
exponential time with rate $q_i$ and then jumps to $j$ with probability
$q_{ij}/q_i$. The **generator** $Q$ has off-diagonal entries $q_{ij}$ and
diagonal entries $-q_i$. For a finite chain $P(t) = e^{tQ}$, and the
Kolmogorov backward and forward equations are

$$P'(t) = QP(t), \qquad P'(t) = P(t)Q$$

A distribution is stationary when $\pi Q = 0$. The two-state chain with rate
$\alpha$ from 0 to 1 and $\beta$ back has
$p_{00}(t) = \beta/(\alpha + \beta) + (\alpha/(\alpha + \beta))e^{-(\alpha + \beta)t}$.
The Poisson process is the pure-birth chain with constant rate $\lambda$.
The M/M/1 queue is a birth-death chain with arrival rate $\lambda$ and
service rate $\mu$. Detailed balance gives $\pi_n = (1 - \rho)\rho^n$ with
$\rho = \lambda/\mu < 1$, and the mean number in the system is
$\rho/(1 - \rho)$. With $\lambda = 2$ and $\mu = 3$ per hour, it is 2.

## Renewal theory

Let $X_1, X_2, \dots$ be i.i.d. positive inter-arrival times with mean $\mu$,
and let $N(t)$ count arrivals by time $t$. The **elementary renewal
theorem** says $N(t)/t \to 1/\mu$ almost surely and
$\mathbb{E}[N(t)]/t \to 1/\mu$. Returns of a Markov chain to $i$ form a
renewal process, and $\pi_i = 1/m_i$ is this theorem in disguise. The
**renewal-reward theorem** says that if cycle $k$ earns reward $R_k$, with
$(X_k, R_k)$ i.i.d., the long-run reward rate is
$\mathbb{E}[R_1]/\mathbb{E}[X_1]$.

The same argument gives the **inspection paradox**. For a non-lattice
inter-arrival law, the length of the interval covering a large time $t$ has
mean tending to $\mathbb{E}[X^2]/\mathbb{E}[X]$, which is at least
$\mathbb{E}[X]$. The mean remaining wait tends to
$\mathbb{E}[X^2]/(2\mathbb{E}[X])$. For exponential gaps these are $2/\lambda$
and $1/\lambda$, which is the waiting-time paradox of the undergraduate tier.

## Martingales and optional stopping

A sequence $M_n$ adapted to a filtration $\mathcal{F}_n$ is a
**martingale** if $\mathbb{E}|M_n| < \infty$ and
$\mathbb{E}[M_{n+1} \mid \mathcal{F}_n] = M_n$. For a walk $S_n$ with steps
$+1$ with probability $p$ and $-1$ with probability $q$, the processes
$S_n - (p - q)n$ and $(q/p)^{S_n}$ are martingales. When $p = q$, so is
$S_n^2 - n$. A likelihood ratio is a martingale under the null hypothesis.

**Optional stopping theorem.** If $M$ is a martingale and $T$ a stopping
time, then $\mathbb{E}[M_T] = \mathbb{E}[M_0]$ under any one of these
conditions:

- $T$ is bounded.
- $\mathbb{E}[T] < \infty$ and the increments $|M_{n+1} - M_n|$ are bounded.
- $T < \infty$ almost surely and the stopped process $M_{n \wedge T}$ is bounded.

The proof applies the bounded case to $M_{n \wedge T}$ and passes to the
limit by dominated convergence. For the fair walk from 0 stopped on exiting
$(-a, b)$, the first martingale gives $P(S_T = b) = a/(a + b)$, and
$S_n^2 - n$ gives $\mathbb{E}[T] = ab$.

**Martingale convergence theorem.** A martingale with
$\sup_n \mathbb{E}|M_n| < \infty$ converges almost surely to an integrable
limit. Doob's upcrossing inequality carries the proof: the expected number of
upcrossings of any interval is bounded, so the path cannot oscillate forever.
Every nonnegative supermartingale converges. Convergence in $L^1$ needs
uniform integrability in addition.

## Branching processes

In a Galton–Watson process, each individual in generation $n$ has an
independent number of children with generating function
$\varphi(s) = \sum_k p_k s^k$ and mean $m = \varphi'(1)$. Starting from
$Z_0 = 1$, $\mathbb{E}[Z_n] = m^n$, and $P(Z_n = 0) = \varphi_n(0)$, the
$n$-fold composition.

**Theorem.** Assume $p_1 < 1$. The extinction probability $q$ is the smallest
root of $\varphi(s) = s$ in $[0, 1]$, and $q = 1$ if and only if $m \le 1$.

Convexity of $\varphi$ carries the proof. The sequence $\varphi_n(0)$
increases to a fixed point, and a convex curve crosses the diagonal below 1
exactly when its slope at 1 exceeds 1. With $p_0 = 1/4$, $p_1 = 1/4$, and
$p_2 = 1/2$, $m = 5/4$ and $q = 1/2$. The normalised size $W_n = Z_n/m^n$ is
a nonnegative martingale, so it converges almost surely. The Kesten–Stigum
theorem says that for $m > 1$ the limit is nonzero with positive probability
if and only if $\mathbb{E}[\xi \log \xi] < \infty$, where $\xi$ is an
offspring count.

## Where the conditions bite

- **Optional stopping without integrability.** The symmetric walk from 0
  stopped at its first visit to 1 has $\mathbb{E}[S_T] = 1$, not 0. The time
  $T$ is finite almost surely, but $\mathbb{E}[T] = \infty$ and the stopped
  process is unbounded below. The doubling strategy fails the same way, and
  a sequential test that peeks at the data inherits the problem.
- **Recurrence without a stationary distribution.** The walk on $\mathbb{Z}$
  is null recurrent. Every ergodic average of an indicator tends to 0, and no
  normalisation of the invariant counting measure is a probability.
- **Periodicity.** The ergodic theorem survives period 2, but $P^n$
  oscillates, so the coupling proof fails exactly at the step where the
  product chain must be irreducible.
- **Almost-sure convergence is not $L^1$ convergence.** A critical branching
  process with $m = 1$ and $p_1 < 1$ is a nonnegative martingale with
  $\mathbb{E}[Z_n] = 1$, yet $Z_n \to 0$ almost surely.
- **Explosion.** A pure-birth chain with rates $q_n = n^2$ makes infinitely
  many jumps in finite time, because $\sum_n 1/q_n < \infty$. Then the rows of
  $P(t)$ sum to less than 1, and $\pi Q = 0$ no longer guarantees a
  stationary distribution.

## Stepping up

This chapter has no research tier, and the next steps lie in
[Markov chain Monte Carlo and variational inference](/book/17a-monte-carlo-and-mcmc). There the state space becomes general, recurrence
becomes Harris recurrence, and convergence is quantified by drift and
minorisation conditions that give geometric ergodicity. Geometric ergodicity
in turn gives a central limit theorem for ergodic averages, which is what
puts an honest standard error on a Monte Carlo estimate. Mixing-time bounds
from spectral gaps and conductance, and the martingale methods of
[anytime-valid inference](/book/21b-anytime-valid-inference), are the
research frontiers these tools feed.
