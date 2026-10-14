---
title: Markov chains and stochastic processes
subtitle: Recurrence, ergodicity, martingales, and branching
notes: |
  The undergraduate story stopped at finite chains and a limit theorem taken on trust. Today we move to countable state spaces, prove the long-run results by regeneration and coupling, and build the martingale toolkit that statisticians use for MCMC, sequential testing, and population models.
---

# Introduction

From finite chains to the general theory.

Note:
This section states what changes on a countable state space, recalls the facts we build on, and lays out the route.

### What breaks on an infinite state space {#hook}

- A finite irreducible chain always has a stationary distribution
- The random walk on the integers returns to 0 with certainty, yet has none
- Recurrence alone no longer settles the long run
- We need mean return times, regeneration, and coupling

> [!KEY]
> Today's question: exactly which chains settle down, and how do we prove it?

Note:
Open with the contrast. On a finite chain, irreducibility gave everything. The simple random walk on the integers is irreducible and recurrent, and still has no stationary distribution. The gap is the mean return time, which can be infinite. Everything today grows from two proof ideas: cut the path at returns, and couple two copies until they meet.

### What you already know {#already-know book=s-what-you-already-know}

- Finite, irreducible, aperiodic: $p_{ij}^{(n)} \to \pi_j$ and $\pi_j = 1/m_j$
- First-step analysis solves hitting problems
- Poisson process: independent Poisson increments, exponential gaps
- Kolmogorov's strong law under $\mathbb{E}|X_1| < \infty$
- Conditional expectation given a $\sigma$-field, and the tower property

Note:
The strong law is the engine of the ergodic theorem: we apply it to independent excursions. Conditional expectation given a sigma-field is the language of martingales. The undergraduate limit theorem is the special case we generalise, and its proof is the coupling argument we give today.

### The road ahead {#roadmap}

The talk moves from long-run theory to the processes statisticians use.

```mermaid
flowchart LR
  A["Recurrence"] --> B["Ergodic theorem"]
  B --> C["Reversibility"]
  C --> D["Continuous time and renewal"]
  D --> E["Martingales"]
  E --> F["Branching"]
  F --> G["Where conditions bite"]
```

Note:
Recurrence and the ergodic theorem come first, because everything else rests on them. Reversibility is the bridge to MCMC. Continuous-time chains and renewal theory handle queues and survival. Martingales give optional stopping and convergence. Branching processes use both generating functions and martingales. We finish with the counterexamples behind each hypothesis.

# Recurrence and the long run

Note:
This section splits recurrence into positive and null, then proves the ergodic and convergence theorems.

### Positive and null recurrence {#positive-null book=s-recurrence-on-a-countable-state-space}

$$T_i^+ = \inf\{n \ge 1 : X_n = i\}, \qquad m_i = \mathbb{E}_i[T_i^+]$$

- **Positive recurrent:** recurrent with $m_i < \infty$
- **Null recurrent:** recurrent with $m_i = \infty$
- Both are class properties

> [!QUESTION] Can a chain return with probability 1 and still take infinitely long on average?
> Yes. The random walk on the integers does: returns are certain, but their waiting time has a heavy tail.

Note:
The undergraduate split was recurrent versus transient. On infinite spaces recurrence splits again by the mean return time. Null recurrence is the borderline case: the chain comes back, but so slowly that it spends a vanishing fraction of time anywhere. That is exactly why no stationary distribution can exist for it.

### Pólya's theorem {#polya book=s-recurrence-on-a-countable-state-space}

The simple symmetric random walk on $\mathbb{Z}^d$ has:

| Dimension | $p_{00}^{(2n)}$ decays like | Behaviour |
|---|---|---|
| 1 | $n^{-1/2}$ | Null recurrent |
| 2 | $n^{-1}$ | Null recurrent |
| 3 or more | $n^{-3/2}$ or faster | Transient |

> [!QUESTION] Why does dimension matter?
> Each coordinate must return at once, so return probabilities multiply. In three dimensions the sum of $n^{-3/2}$ converges, and the expected number of returns is finite.

Note:
The proof is the undergraduate sum criterion applied to an explicit formula. In one dimension Stirling gives $p_{00}^{(2n)} \sim (\pi n)^{-1/2}$. In three dimensions the walk returns with probability about 0.34 and then wanders off for good. A drunk man finds his way home; a drunk bird may not.

### Stationarity needs positive recurrence {#existence book=s-stationary-distributions-and-the-ergodic-theorem}

**Theorem.** An irreducible chain has a stationary distribution if and only if it is positive recurrent. Then $\pi$ is unique and $\pi_j = 1/m_j$.

- Fix a recurrent $i$. Let $\nu_j$ be the expected visits to $j$ before returning to $i$
- Then $\nu P = \nu$ and $\sum_j \nu_j = m_i$
- Normalise when $m_i < \infty$

Note:
This is the cycle trick. One excursion from $i$ back to $i$ visits each state some expected number of times, and those expected counts form an invariant measure: condition on the step before each visit. Its total mass is the expected excursion length. If that is finite, divide by it and you have $\pi$, with $\pi_i = 1/m_i$ because $\nu_i = 1$.

### The ergodic theorem {#ergodic book=s-stationary-distributions-and-the-ergodic-theorem}

Irreducible, positive recurrent, $\sum_j \pi_j|f(j)| < \infty$, any start:

$$\frac1n\sum_{k=0}^{n-1} f(X_k) \to \sum_j \pi_j f(j) \quad \text{almost surely}$$

```mermaid
flowchart LR
  A["Visit i"] -->|"excursion 1"| B["Visit i"]
  B -->|"excursion 2"| C["Visit i"]
  C -->|"excursion 3"| D["..."]
```

Note:
The proof is regeneration. By the strong Markov property, the excursions between visits to $i$ are independent and identically distributed. Apply the strong law to the excursion sums of $f$ and, separately, to the excursion lengths. The ratio of the two limits is the expected excursion sum divided by $m_i$, which is $\sum_j \pi_j f(j)$. Aperiodicity is not used anywhere.

### Convergence by coupling {#coupling book=s-stationary-distributions-and-the-ergodic-theorem}

Add aperiodicity. Run $X$ from $i$ and $Y$ from $\pi$ independently until they meet at $\tau$:

$$\lVert P^n(i, \cdot) - \pi \rVert_{TV} \le P(\tau > n) \to 0$$

- Aperiodicity makes the product chain irreducible
- $\pi \otimes \pi$ is stationary for it, so it is recurrent and $\tau < \infty$

> [!QUESTION] Where exactly does a period-2 chain break this proof?
> Two copies started at different parities can never be in the same state at the same time, so the product chain is reducible and $\tau$ can be infinite.

Note:
After the meeting time, let $X$ follow $Y$. Then $X_n$ and $Y_n$ differ only on the event that they have not yet met, which gives the coupling inequality. The only place aperiodicity enters is irreducibility of the product chain. This is the proof behind the undergraduate limit theorem, and the same idea gives quantitative mixing bounds.

# Reversibility

Note:
This section defines reversibility, gives a test for it, and shows why it is the design principle behind Markov chain Monte Carlo.

### Detailed balance {#detailed-balance book=s-reversibility-and-detailed-balance}

$$\pi_i p_{ij} = \pi_j p_{ji} \quad \text{for all } i, j$$

- Equivalent to: the stationary chain looks the same run backwards
- Implies $\pi P = \pi$: sum over $i$
- Birth-death chains and random walks on weighted graphs are reversible
- **Kolmogorov's criterion:** cycle products match in both directions

> [!WARNING]
> Detailed balance is sufficient for stationarity, not necessary. A three-cycle walked clockwise with probability 2/3 has uniform $\pi$ but is not reversible.

Note:
Reversibility is a statement about the joint law of the path: forward and backward look alike. Kolmogorov's criterion tests it without knowing $\pi$. In the three-cycle example the clockwise product is 8/27 and the anticlockwise one is 1/27, so the chain is stationary under the uniform distribution but drifts visibly in one direction.

### Metropolis–Hastings {#metropolis book=s-reversibility-and-detailed-balance}

Propose $j$ from $i$ with probability $q_{ij}$, accept with probability

$$\alpha(i, j) = \min\!\left(1, \frac{\pi_j q_{ji}}{\pi_i q_{ij}}\right)$$

- Then $\pi_i p_{ij} = \min(\pi_i q_{ij}, \pi_j q_{ji})$, symmetric in $i, j$
- Detailed balance holds, so $\pi$ is stationary

> [!QUESTION] Why does the posterior's unknown normalising constant not matter?
> $\alpha$ uses $\pi$ only through the ratio $\pi_j/\pi_i$, and the constant cancels.

Note:
This is the whole reason reversibility matters to statisticians. Detailed balance is a local, pairwise condition, so it can be engineered one proposal at a time. Stationarity plus the ergodic theorem then turns the sample path into posterior averages. The chapter on Markov chain Monte Carlo takes this up with convergence diagnostics and efficiency.

### Spectral view {#spectral book=s-reversibility-and-detailed-balance}

- A reversible $P$ is self-adjoint on $L^2(\pi)$
- So its eigenvalues are real, in $[-1, 1]$
- The gap between 1 and the second largest eigenvalue modulus governs mixing

> [!TIP]
> A small spectral gap means slow mixing: long autocorrelation and a small effective sample size.

Note:
Self-adjointness gives a real spectral decomposition, so the distance to $\pi$ after $n$ steps shrinks like the second largest eigenvalue modulus to the power $n$. This links the abstract theory to the practical complaint that a sampler "mixes slowly". The research frontier on mixing times starts from this observation.

# Continuous time and renewal

Note:
This section moves to continuous-time chains, described by rates instead of step probabilities, and then to renewal processes.

### Generators and holding times {#generator book=s-continuous-time-chains-and-generators}

Rates $q_{ij} \ge 0$ for $j \ne i$, and $q_i = \sum_{j \ne i} q_{ij}$:

- Hold in $i$ for an exponential time with rate $q_i$
- Jump to $j$ with probability $q_{ij}/q_i$
- Generator $Q$: off-diagonal $q_{ij}$, diagonal $-q_i$, rows sum to 0

$$P'(t) = QP(t), \qquad P'(t) = P(t)Q, \qquad \pi Q = 0$$

Note:
A continuous-time chain is a jump chain with exponential clocks. The backward equation conditions on the first jump; the forward equation conditions on the last. For a finite chain both are solved by the matrix exponential $e^{tQ}$. Stationarity becomes $\pi Q = 0$: probability flow into each state balances flow out.

### Two states, solved {#two-state book=s-continuous-time-chains-and-generators}

$$p_{00}(t) = \frac{\beta}{\alpha + \beta} + \frac{\alpha}{\alpha + \beta}e^{-(\alpha + \beta)t}$$

```mermaid
xychart-beta
  title "p₀₀(t) with α = 1, β = 2"
  x-axis "t" [0, 0.5, 1, 1.5, 2]
  y-axis "probability" 0.6 --> 1
  line [1, 0.741, 0.683, 0.670, 0.668]
```

Note:
State 0 is working and state 1 under repair, with failure rate alpha and repair rate beta. The curve starts at 1 and decays exponentially at rate alpha plus beta to the stationary value beta over alpha plus beta, here two-thirds. The decay rate is the magnitude of the nonzero eigenvalue of $Q$, which is the continuous-time version of the spectral gap.

### The M/M/1 queue {#mm1 book=s-continuous-time-chains-and-generators}

Arrivals at rate $\lambda$, service at rate $\mu$, $\rho = \lambda/\mu < 1$:

$$\pi_n = (1 - \rho)\rho^n, \qquad \mathbb{E}[N] = \frac{\rho}{1 - \rho}$$

- A birth-death chain, so detailed balance gives $\pi$ edge by edge
- $\lambda = 2$, $\mu = 3$ per hour: mean number in system 2

> [!QUESTION] What happens at $\rho = 1$?
> The queue length becomes null recurrent: it empties eventually but has no stationary distribution. For $\rho > 1$ it is transient and grows without bound.

Note:
The Poisson process is the pure-birth chain with constant rate, and the M/M/1 queue adds deaths. Detailed balance across the edge between $n$ and $n + 1$ gives $\pi_{n+1} = \rho\pi_n$, a geometric sequence. The condition $\rho < 1$ is positive recurrence, the theorem from the first section, wearing a queueing hat.

### Renewal theory {#renewal book=s-renewal-theory}

I.i.d. positive gaps $X_k$ with mean $\mu$, and $N(t)$ arrivals by $t$:

- **Elementary renewal theorem:** $N(t)/t \to 1/\mu$ almost surely and in mean
- **Renewal-reward:** long-run reward rate $\mathbb{E}[R_1]/\mathbb{E}[X_1]$
- Returns of a chain to $i$ are a renewal process, so $\pi_i = 1/m_i$ is this theorem

Note:
Renewal theory strips a process down to the times it regenerates. The elementary renewal theorem is the strong law for gaps, inverted. Renewal-reward handles costs and gains per cycle, such as replacement policies. Seeing $\pi_i = 1/m_i$ as a renewal statement ties the chain theory and the renewal theory together.

### The inspection paradox {#inspection book=s-renewal-theory}

For non-lattice gaps, the interval covering a large time $t$ has mean

$$\frac{\mathbb{E}[X^2]}{\mathbb{E}[X]} \ge \mathbb{E}[X]$$

- Mean remaining wait: $\mathbb{E}[X^2]/(2\mathbb{E}[X])$
- Exponential gaps: $2/\lambda$ and $1/\lambda$, the waiting-time paradox

> [!QUESTION] Does this matter outside bus stops?
> Yes. Sampling patients in hospital on a given day over-represents long stays, and surveying current jobs over-represents long tenures.

Note:
The covering interval is length-biased: an interval of length $x$ is hit with probability proportional to $x$. That turns $\mathbb{E}[X]$ into $\mathbb{E}[X^2]/\mathbb{E}[X]$. The inequality is the variance, $\operatorname{Var}(X) \ge 0$, in disguise. Any cross-sectional sample of durations has this bias, which is why survival analysis treats it explicitly.

# Martingales

Note:
This section introduces martingales, the optional stopping theorem, and the convergence theorem, with gambler's ruin as the running example.

### Fair games {#martingale-def book=s-martingales-and-optional-stopping}

$M_n$ adapted to $\mathcal{F}_n$, integrable, with $\mathbb{E}[M_{n+1} \mid \mathcal{F}_n] = M_n$.

- Walk with up-probability $p$: $S_n - (p - q)n$ and $(q/p)^{S_n}$
- Fair walk: $S_n^2 - n$
- A likelihood ratio under the null hypothesis
- A branching process divided by $m^n$

Note:
A martingale is a fair game: your expected fortune tomorrow, given everything so far, is your fortune today. The examples are chosen because each one answers a question. The two walk martingales give ruin probabilities and durations. The likelihood ratio underpins sequential tests. The normalised branching process gives the growth law at the end of the talk.

### Optional stopping {#optional-stopping book=s-martingales-and-optional-stopping}

$\mathbb{E}[M_T] = \mathbb{E}[M_0]$ for a stopping time $T$ if any one holds:

- $T$ is bounded
- $\mathbb{E}[T] < \infty$ and increments are bounded
- $T < \infty$ almost surely and $M_{n \wedge T}$ is bounded

> [!QUESTION] Why so many versions?
> Each one is a way to pass from the bounded case $T \wedge n$ to the limit. They differ only in what licenses dominated convergence.

Note:
The proof always runs the same way: the bounded stopping time $T \wedge n$ works by direct calculation, and then we let $n$ grow. The three conditions are three ways to justify the limit. Remember that some condition is essential; the last section shows a fair game stopped at a time that makes it favourable.

### Gambler's ruin in two lines {#ruin-ost book=s-martingales-and-optional-stopping}

Fair walk from 0, stopped on leaving $(-a, b)$:

$$0 = \mathbb{E}[S_T] = b\,P(S_T = b) - a\,(1 - P(S_T = b)) \implies P(S_T = b) = \frac{a}{a + b}$$

$$\mathbb{E}[S_T^2 - T] = 0 \implies \mathbb{E}[T] = ab$$

> [!TIP]
> For a biased walk, stop $(q/p)^{S_n}$ instead. It reproduces the undergraduate formula $h_i = (1 - r^i)/(1 - r^N)$.

Note:
The stopped walk is bounded, so the third condition applies to $S_n$. For $S_n^2 - n$, apply the bounded version at $T \wedge n$ and let $n$ grow with monotone convergence. Compare with the difference equations of the undergraduate tier: same answers, no recursion to solve. Optional stopping turns a hitting problem into one expectation identity.

### Martingale convergence {#mg-convergence book=s-martingales-and-optional-stopping}

$\sup_n \mathbb{E}|M_n| < \infty$ implies $M_n \to M_\infty$ almost surely, with $M_\infty$ integrable.

- Proof: Doob's upcrossing inequality bounds oscillations across any interval
- Every nonnegative supermartingale converges almost surely
- $L^1$ convergence needs uniform integrability as well

> [!QUESTION] Where does a statistician meet this?
> Posterior probabilities and posterior means are martingales under the prior predictive, so they converge almost surely as data accumulate.

Note:
The upcrossing argument says a path that oscillated forever across an interval would cross it infinitely often, but the expected number of crossings is bounded. Nonnegative supermartingales are the workhorse: likelihood ratios and e-processes are of this type. The gap between almost-sure and $L^1$ convergence is the critical branching example coming up.

# Branching processes

Note:
This section uses generating functions and martingales to answer whether a population dies out.

### Extinction probability {#extinction book=s-branching-processes}

Offspring generating function $\varphi(s)$, mean $m = \varphi'(1)$, $p_1 < 1$:

- $P(Z_n = 0) = \varphi_n(0)$, the $n$-fold composition
- Extinction $q$ is the smallest root of $\varphi(s) = s$ in $[0, 1]$
- $q = 1$ exactly when $m \le 1$

```mermaid
xychart-beta
  title "φ(s) = 1/4 + s/4 + s²/2 against s"
  x-axis "s" [0, 0.25, 0.5, 0.75, 1]
  y-axis "value" 0 --> 1
  line [0.25, 0.344, 0.5, 0.719, 1]
  line [0, 0.25, 0.5, 0.75, 1]
```

Note:
The curve is the generating function for offspring 0, 1, or 2 with probabilities a quarter, a quarter, and a half. It crosses the diagonal at one half and at one. Starting from zero, iterating phi climbs the curve to the first crossing, so the extinction probability is one half. Convexity guarantees at most one crossing below 1, and one exists exactly when the slope at 1 exceeds 1.

### Growth and the martingale limit {#kesten-stigum book=s-branching-processes}

$$W_n = \frac{Z_n}{m^n} \to W \quad \text{almost surely}$$

- $W_n$ is a nonnegative martingale, so it converges
- Example: $m = 5/4$, $q = 1/2$
- **Kesten–Stigum:** for $m > 1$, $P(W > 0) > 0$ iff $\mathbb{E}[\xi\log\xi] < \infty$

> [!QUESTION] Why might $W$ be zero even when the population survives?
> If the offspring law has a heavy enough tail, growth on survival is slower than $m^n$, and dividing by $m^n$ kills the limit.

Note:
Martingale convergence gives a limit for free. Kesten and Stigum pin down when the limit is informative: under the $\xi \log \xi$ moment, $Z_n$ grows like $W m^n$ on survival. Without it, $W$ is zero almost surely, and $m^n$ is the wrong scale. The mean grows like $m^n$ regardless, which is exactly the gap between almost-sure and $L^1$ behaviour.

# Where the conditions bite

Note:
This section collects the counterexample behind each hypothesis we used today.

### A fair game stopped unfairly {#ost-fails book=s-where-the-conditions-bite}

Fair walk from 0, stopped at $T$, its first visit to 1:

- $T < \infty$ almost surely, so $S_T = 1$ and $\mathbb{E}[S_T] = 1 \ne 0$
- But $\mathbb{E}[T] = \infty$, and $S_{n \wedge T}$ is unbounded below
- The doubling strategy fails the same way

> [!WARNING]
> A sequential test that peeks at its p-value and stops when it is small is this counterexample in practice.

Note:
Each condition of optional stopping fails here. The time is unbounded, its mean is infinite, and the stopped process can sink arbitrarily low before rising to one. That is how a fair game is turned into a sure win: by allowing unbounded losses along the way. Optional stopping with unchecked hypotheses gives wrong answers, which is why anytime-valid inference uses nonnegative supermartingales.

### Four more failures {#other-failures book=s-where-the-conditions-bite}

The following table pairs each missing condition with what fails:

| Missing condition | What fails |
|---|---|
| Positive recurrence | Walk on $\mathbb{Z}$: no stationary $\pi$ |
| Aperiodicity | $P^n$ oscillates; coupling breaks |
| Uniform integrability | Critical branching: $\mathbb{E}[Z_n] = 1$, $Z_n \to 0$ |
| Non-explosion | Rates $n^2$: infinitely many jumps in finite time |

Note:
Walk through each row. The null recurrent walk spends a vanishing fraction of time everywhere. Periodicity leaves the ergodic theorem standing but breaks convergence of $P^n$. Critical branching dies out with certainty while its mean stays at one. An explosive chain with $\sum 1/q_n < \infty$ leaves the state space in finite time, so $\pi Q = 0$ need not give a stationary distribution.

# Summary

Note:
This section collects the results, the formulas, and the route onward.

### What to remember {#summary-ideas}

- Stationary $\pi$ exists exactly for positive recurrent chains, with $\pi_j = 1/m_j$
- Ergodic theorem by regeneration; convergence of $P^n$ by coupling
- Detailed balance is the design rule for MCMC
- Continuous-time chains: generators, holding times, $\pi Q = 0$
- Optional stopping needs integrability; martingale convergence needs $L^1$ bounds
- Extinction: smallest fixed point of the generating function

Note:
One line per section. If the audience keeps two things, keep the two proof ideas: regeneration turns a dependent sequence into independent excursions, and coupling turns convergence in distribution into a meeting time. Most of the advanced theory is these two ideas with sharper estimates.

### Formulas to keep {#summary-formulas}

$$\pi_j = \frac{1}{m_j}, \qquad \lVert P^n(i, \cdot) - \pi \rVert_{TV} \le P(\tau > n)$$

$$\alpha(i, j) = \min\!\left(1, \frac{\pi_j q_{ji}}{\pi_i q_{ij}}\right), \qquad q = \min\{s \in [0, 1] : \varphi(s) = s\}$$

> [!KEY]
> Cut at returns, couple until meeting, stop with care.

Note:
Pair each formula with its hypothesis: positive recurrence for the first, aperiodicity for the coupling bound, irreducibility of the proposal for Metropolis–Hastings to converge, and $p_1 < 1$ for the extinction formula. The key line is the talk in six words.

### What comes next {#next book=s-stepping-up}

- General state spaces and Harris recurrence
- Drift and minorisation for geometric ergodicity
- A central limit theorem for ergodic averages: honest Monte Carlo standard errors
- Mixing times and martingale methods for anytime-valid inference

Note:
This chapter has no research tier, so the road continues in the chapter on Markov chain Monte Carlo. There the state space is continuous, and the questions become quantitative: how fast does the chain converge, and how large is the error of an ergodic average? The book's next chapter turns to estimation and asks which statistic makes the best guess.
