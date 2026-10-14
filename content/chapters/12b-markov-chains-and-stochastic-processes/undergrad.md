---
tier: undergrad
minutes: 26
sources:
  - "Ross, Introduction to Probability Models ch. 4–5"
  - "Norris, Markov Chains ch. 1"
  - "Durrett, Essentials of Stochastic Processes ch. 1–2"
  - "Blitzstein & Hwang ch. 11, ch. 13"
questions:
  - q: "The two-state chain that always switches state, with $p_{12} = p_{21} = 1$, has a stationary distribution. Why does $p_{11}^{(n)}$ not converge to it?"
    a: "The stationary distribution is $\\pi = (1/2, 1/2)$, since $\\pi P = \\pi$ for that vector. But the chain has period 2: starting in state 1 it is in state 1 at every even step and in state 2 at every odd step, so $p_{11}^{(n)}$ alternates between 1 and 0 and has no limit. The limit theorem needs aperiodicity for exactly this reason. Irreducibility alone still gives the long-run fraction of time: the chain spends half its steps in each state, which matches $\\pi$."
  - q: "Use first-step analysis to show that in a fair gambler's ruin on $\\{0, 1, \\dots, N\\}$ the probability of reaching $N$ from $i$ is $i/N$."
    a: "Let $h_i$ be the probability of reaching $N$ before 0 from $i$. Conditioning on the first bet gives $h_i = \\tfrac12 h_{i+1} + \\tfrac12 h_{i-1}$ for $0 < i < N$, with $h_0 = 0$ and $h_N = 1$. Rearranging gives $h_{i+1} - h_i = h_i - h_{i-1}$, so the differences are constant and $h_i$ is linear in $i$. The only linear function with $h_0 = 0$ and $h_N = 1$ is $h_i = i/N$."
  - q: "In the weather chain, the stationary probability of a sunny day is $19/41$. What is the mean number of days between sunny days, and why?"
    a: "For an irreducible finite chain the stationary probability of a state equals one over its mean return time, $\\pi_j = 1/m_j$. So the mean return time to sunny is $m_S = 41/19 \\approx 2.16$ days. The reason is a counting argument: over a long stretch of $n$ days the chain visits sunny about $n\\pi_S$ times, and the gaps between those visits average $n/(n\\pi_S) = 1/\\pi_S$ days."
  - q: "Buses arrive as a Poisson process. Given that 3 buses arrived in the first 5 minutes, what is the probability that exactly 1 arrived in the first 2 minutes, and why does the rate not matter?"
    a: "Given $N(5) = 3$, the three arrival times behave like three independent uniform points on $[0, 5]$, sorted. Each falls in $[0, 2]$ with probability $2/5$, so the count in the first 2 minutes is binomial with $n = 3$ and $p = 2/5$. The probability of exactly one is $3 \\times 0.4 \\times 0.6^2 = 0.432$. The rate $\\lambda$ cancels because conditioning on the total count removes all information about how often arrivals happen and leaves only where they fall."
---

The earlier chapters of this part studied sums of independent random
variables. This tier studies a sequence $X_0, X_1, X_2, \dots$ in which each
value depends on the one before it. You will set up such a chain with a
matrix, compute probabilities several steps ahead, classify which states the
chain keeps returning to, solve for absorption probabilities and expected
times, and find the distribution the chain settles into. The tier ends with
the Poisson process, a continuous-time model for arrivals.

## What you already know

- The law of total probability: $P(A) = \sum_k P(A \mid B_k)P(B_k)$ for a
  partition $B_1, B_2, \dots$.
- Linearity of expectation, and the tower rule
  $\mathbb{E}[Y] = \mathbb{E}[\mathbb{E}[Y \mid X]]$.
- The exponential distribution with rate $\lambda$ is memoryless:
  $P(T > s + t \mid T > s) = P(T > t)$.
- The Poisson pmf is $p(k) = e^{-\mu}\mu^k/k!$, and a sum of independent
  Poisson variables is Poisson with the summed mean.
- The [law of large numbers](/book/12-large-samples) for independent
  samples.

## The Markov property and the transition matrix

A sequence $X_0, X_1, \dots$ taking values in a countable set $S$, the
**state space**, is a **Markov chain** if

$$P(X_{n+1} = j \mid X_n = i, X_{n-1} = i_{n-1}, \dots, X_0 = i_0) = P(X_{n+1} = j \mid X_n = i)$$

for every $n$ and every choice of states. The future depends on the past
only through the present. This tier assumes the chain is
**time-homogeneous**: the one-step probability $p_{ij} = P(X_{n+1} = j \mid
X_n = i)$ does not depend on $n$. The numbers $p_{ij}$ form the
**transition matrix** $P$, whose entries are nonnegative and whose rows sum
to 1.

Take a weather chain with states sunny (S), cloudy (C), and rainy (R):

$$P = \begin{bmatrix} 0.7 & 0.2 & 0.1 \\ 0.3 & 0.5 & 0.2 \\ 0.2 & 0.3 & 0.5 \end{bmatrix}$$

Row $i$ is the distribution of tomorrow's weather given today's state $i$.
A sunny day is followed by a sunny day with probability 0.7.

## n-step probabilities and Chapman–Kolmogorov

Write $p_{ij}^{(n)} = P(X_{m+n} = j \mid X_m = i)$. To go from $i$ to $j$ in
$m + n$ steps, the chain must be somewhere, say $k$, after $m$ steps.
Conditioning on $k$ and using the Markov property gives the
**Chapman–Kolmogorov equations**:

$$p_{ij}^{(m+n)} = \sum_{k \in S} p_{ik}^{(m)} \, p_{kj}^{(n)}$$

The right side is the $(i, j)$ entry of a matrix product, so the $n$-step
matrix is the $n$th power $P^n$. If the initial distribution is a row vector
$\mu^{(0)}$, the distribution at time $n$ is $\mu^{(0)}P^n$.

For the weather chain, the sunny row of $P^2$ is $(0.57, 0.27, 0.16)$. Rain
two days after a sunny day has probability
$0.7 \times 0.1 + 0.2 \times 0.2 + 0.1 \times 0.5 = 0.16$.

## Classifying states

State $j$ is **accessible** from $i$ if $p_{ij}^{(n)} > 0$ for some
$n \ge 0$. States $i$ and $j$ **communicate** if each is accessible from
the other. Communication splits $S$ into disjoint **communicating classes**.
A class is **closed** if the chain cannot leave it, and the chain is
**irreducible** if all states form one class.

Let $f_i$ be the probability that a chain started at $i$ ever returns to
$i$. State $i$ is **recurrent** if $f_i = 1$ and **transient** if
$f_i < 1$. A transient state is visited a geometric number of times, with
finite mean $1/(1 - f_i)$, so

$$i \text{ is recurrent} \iff \sum_{n=1}^\infty p_{ii}^{(n)} = \infty$$

Recurrence is a class property: either every state in a class is
recurrent or every state is transient. In a finite chain, a class is
recurrent exactly when it is closed, and at least one class is closed.

The **period** of $i$ is $d(i) = \gcd\{n \ge 1 : p_{ii}^{(n)} > 0\}$.
Period is also a class property. A state with period 1 is **aperiodic**,
and one self-loop, $p_{ii} > 0$, makes its whole class aperiodic. Every
weather state has a self-loop, so the weather chain is irreducible and
aperiodic.

## Absorption and hitting times

Let $A$ be a set of states, and let $h_i$ be the probability that the chain
started at $i$ ever reaches $A$. Conditioning on the first step, a method
called **first-step analysis**, gives a linear system:

$$h_i = 1 \text{ for } i \in A, \qquad h_i = \sum_j p_{ij} h_j \text{ for } i \notin A$$

The expected time to reach $A$, $k_i$, satisfies $k_i = 0$ on $A$ and
$k_i = 1 + \sum_j p_{ij} k_j$ off it. When the system has several
solutions, $h$ and $k$ are the smallest nonnegative ones.

**Gambler's ruin.** A gambler with $i$ chips bets one chip at a time, winning
with probability $p$ and losing with probability $q = 1 - p$, and stops at 0
or at $N$. The difference equation $h_i = p h_{i+1} + q h_{i-1}$, with
$h_0 = 0$ and $h_N = 1$, has the solution below, where $r = q/p$:

$$h_i = \frac{1 - r^i}{1 - r^N} \; (p \ne \tfrac12), \qquad h_i = \frac{i}{N} \; (p = \tfrac12)$$

The expected duration is $k_i = i(N - i)$ for a fair game and
$k_i = i/(q - p) - (N/(q - p))\,h_i$ otherwise. With $p = 0.4$, $i = 5$, and
$N = 10$, the gambler doubles the stake with probability $0.116$ after
$19.2$ bets on average. A fair game gives $0.5$ and $25$ bets. A small edge
against you compounds over many bets into a large one.

## Stationary distributions and the long run

A probability vector $\pi$ is **stationary** if

$$\pi P = \pi, \qquad \sum_j \pi_j = 1$$

A chain started from $\pi$ keeps distribution $\pi$ forever. The central
result of this tier is the following limit theorem.

**Theorem.** If a finite chain is irreducible and aperiodic, it has a unique
stationary distribution $\pi$, every $\pi_j > 0$, and
$p_{ij}^{(n)} \to \pi_j$ as $n \to \infty$ for every starting state $i$.
Moreover $\pi_j = 1/m_j$, where $m_j$ is the mean return time to $j$.

Irreducibility alone still gives a law of large numbers: the fraction of the
first $n$ steps spent in $j$ converges to $\pi_j$ with probability 1. For
the weather chain, solving $\pi P = \pi$ gives

$$\pi = \left(\tfrac{19}{41}, \tfrac{13}{41}, \tfrac{9}{41}\right) \approx (0.463, 0.317, 0.220)$$

Every row of $P^{20}$ agrees with $\pi$ to three decimals. Over a long
stretch, 46% of days are sunny, and sunny days recur every
$41/19 \approx 2.16$ days on average.

A shortcut sometimes finds $\pi$ faster. If a probability vector satisfies
**detailed balance**, $\pi_i p_{ij} = \pi_j p_{ji}$ for all $i$ and $j$,
then summing over $i$ gives $\pi P = \pi$. A random walk on a connected
graph, which moves to a uniformly chosen neighbour, satisfies detailed
balance with $\pi_v = d(v)/(2|E|)$, where $d(v)$ is the degree of $v$ and
$|E|$ is the number of edges. Google's PageRank ranks web pages by the
stationary distribution of a modified walk of this kind.

## The Poisson process

A **Poisson process** with rate $\lambda > 0$ counts arrivals $N(t)$ in
$[0, t]$. It starts at $N(0) = 0$, has independent increments over disjoint
intervals, and satisfies

$$N(s + t) - N(s) \sim \text{Poisson}(\lambda t)$$

An equivalent description is that the gaps between arrivals are independent
exponential variables with rate $\lambda$, so the $n$th arrival time has a
gamma distribution with shape $n$ and rate $\lambda$. Four properties do
most of the work:

- **Conditional uniformity.** Given $N(t) = n$, the arrival times are
  distributed as $n$ independent uniform points on $[0, t]$, sorted. So for
  $s < t$, $N(s)$ given $N(t) = n$ is binomial with parameters $n$ and $s/t$.
- **Thinning.** If each arrival is kept independently with probability $p$,
  the kept arrivals form a Poisson process with rate $\lambda p$,
  independent of the discarded ones.
- **Superposition.** Independent Poisson processes with rates $\lambda_1$
  and $\lambda_2$ merge into one with rate $\lambda_1 + \lambda_2$, and each
  arrival comes from the first with probability $\lambda_1/(\lambda_1 + \lambda_2)$.
- **Memorylessness.** The wait from any fixed time to the next arrival is
  exponential with rate $\lambda$, whatever happened before.

Buses arriving at rate $\lambda = 4$ per hour leave a 30-minute gap with
probability $e^{-2} \approx 0.135$. Given 3 buses in 5 minutes, exactly one
came in the first 2 with probability $3(0.4)(0.6)^2 = 0.432$. Memorylessness
explains the waiting-time paradox: the mean gap between buses is 15 minutes,
and a passenger arriving at a random time also waits 15 minutes on average.
A random arrival is more likely to land in a long gap than a short one, so
the gap it lands in has mean 30 minutes.

## Assumptions and when they fail

- **The Markov property.** If tomorrow depends on today and yesterday, the
  one-step chain is wrong. Enlarging the state to the pair (yesterday, today)
  restores the property at the cost of a larger matrix.
- **Time homogeneity.** Seasonal weather or rush-hour traffic changes $P$
  or $\lambda$ over time. The formulas above then apply only within a
  stretch where the rates stay fixed.
- **A finite state space.** On a countable space, an irreducible chain can be
  recurrent and still have no stationary distribution. The simple random walk
  on the integers is one, and the postgraduate tier explains why.
- **Irreducibility.** With two closed classes, the long-run behaviour depends
  on which class the chain enters, and $\pi$ is not unique.
- **Aperiodicity.** A periodic chain oscillates, so $p_{ij}^{(n)}$ has no
  limit, though time averages still converge to $\pi$.
- **Independent increments for arrivals.** Buses that bunch, or customers who
  arrive in groups, break independence, and counts are then more variable
  than Poisson.

## A worked example

A college programme takes two years. Each year a first-year student moves to
the second year with probability 0.75, repeats the year with probability
0.10, and drops out with probability 0.15. A second-year student graduates
with probability 0.80, repeats with probability 0.10, and drops out with
probability 0.10. Graduation and dropping out are absorbing.

Order the transient states (year 1, year 2) and the absorbing states
(graduate, drop out). The transition matrix splits into a block $Q$ among
transient states and a block $R$ from transient to absorbing states:

$$Q = \begin{bmatrix} 0.10 & 0.75 \\ 0 & 0.10 \end{bmatrix}, \qquad R = \begin{bmatrix} 0 & 0.15 \\ 0.80 & 0.10 \end{bmatrix}$$

First-step analysis in matrix form says the **fundamental matrix**
$M = (I - Q)^{-1}$ holds the expected number of years spent in each
transient state. The absorption probabilities are $MR$, and the expected
years before absorption are $M\mathbf{1}$:

$$M = \begin{bmatrix} 10/9 & 25/27 \\ 0 & 10/9 \end{bmatrix}, \qquad MR = \begin{bmatrix} 20/27 & 7/27 \\ 8/9 & 1/9 \end{bmatrix}$$

The following code computes the same quantities:

```python
import numpy as np

Q = np.array([[0.10, 0.75], [0.0, 0.10]])  # year 1, year 2
R = np.array([[0.0, 0.15], [0.80, 0.10]])  # to graduate, drop out
M = np.linalg.inv(np.eye(2) - Q)            # expected visits
print(M @ R)            # [[0.741 0.259] [0.889 0.111]]
print(M @ np.ones(2))   # [2.037 1.111]
```

An entering student graduates with probability $20/27 \approx 0.741$ and
spends $55/27 \approx 2.04$ years enrolled on average, against the two
years the programme advertises.

## Stepping up

This tier kept the state space finite, proved little, and treated time as
discrete except for the Poisson process. The postgraduate tier works on
countable state spaces, where recurrence splits into positive and null
recurrence and a recurrent chain can lack a stationary distribution. It
states the ergodic theorem and the convergence theorem with their proofs by
regeneration and coupling, and it develops reversibility, the property
Markov chain Monte Carlo is built on. It adds continuous-time chains with
generators, renewal theory, martingales with the optional stopping theorem,
and branching processes.
