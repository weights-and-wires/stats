---
title: Markov chains and stochastic processes
subtitle: If tomorrow depends only on today, where does the system end up?
notes: |
  Every limit theorem so far averaged independent draws. Today the draws depend on each other, one step at a time, and we find out what can still be computed: short-run probabilities, absorption, the long run, and arrivals in continuous time.
---

# Introduction

From independent draws to sequences with memory.

Note:
This section sets up the question, recalls the five facts we lean on, and lays out the route through the talk.

### Systems with one step of memory {#hook}

- Tomorrow's weather depends on today's
- A gambler's next fortune is today's fortune plus or minus one chip
- A student is in year 1, year 2, graduated, or gone
- Buses arrive at random moments in continuous time

> [!KEY]
> Today's question: if the next state depends only on the present one, what happens in the short run and in the long run?

Note:
Open with these four systems, because each returns later. Independence fails in all of them: knowing today's weather changes the odds for tomorrow. But the dependence is simple, since only the present matters. That one restriction, the Markov property, is enough to compute almost anything we want. The student example is the worked example at the end of the talk.

### What you already know {#already-know book=s-what-you-already-know}

- Law of total probability: $P(A) = \sum_k P(A \mid B_k)P(B_k)$
- Linearity of expectation and the tower rule
- The exponential distribution is memoryless
- Poisson pmf $e^{-\mu}\mu^k/k!$, and independent Poisson counts add
- The law of large numbers for independent samples

Note:
Five facts carry the talk. The law of total probability becomes Chapman–Kolmogorov and first-step analysis. Memorylessness becomes the Poisson process. The law of large numbers returns in a form for dependent sequences: the fraction of time a chain spends in a state settles down, even though the steps are not independent.

### The road ahead {#roadmap}

The talk climbs from one-step rules to the long run.

```mermaid
flowchart LR
  A["Transition matrix"] --> B["n-step probabilities"]
  B --> C["Classifying states"]
  C --> D["Absorption"]
  D --> E["Stationary distribution"]
  E --> F["Poisson process"]
  F --> G["Worked example"]
```

Note:
We set up a chain with a matrix and compute several steps ahead. We classify states by whether the chain keeps coming back. We solve for absorption probabilities with gambler's ruin. We find the distribution the chain settles into, and say exactly when it settles. Then we move to continuous time with the Poisson process, and finish on the student example.

# Markov chains in discrete time

Note:
This section defines a Markov chain, its transition matrix, and the rule for multi-step probabilities, then classifies the states of a chain.

## Setting up a chain

### The Markov property {#markov-property book=s-the-markov-property-and-the-transition-matrix}

$$P(X_{n+1} = j \mid X_n = i, X_{n-1}, \dots, X_0) = P(X_{n+1} = j \mid X_n = i)$$

- The future depends on the past only through the present
- **Time-homogeneous:** $p_{ij}$ does not depend on $n$

> [!QUESTION] Is anything in the real world really Markov?
> Often only approximately. If yesterday matters too, make the state the pair (yesterday, today), and the property holds again.

Note:
Read the formula as "conditioning on more history adds nothing once you know the present". Stress that this is a modelling choice. The trick of enlarging the state is how almost any finite-memory system becomes a Markov chain, at the cost of a bigger state space. Time homogeneity is a second assumption: the same rule applies every day.

### The transition matrix {#transition-matrix book=s-the-markov-property-and-the-transition-matrix}

Weather with states sunny, cloudy, rainy:

$$P = \begin{bmatrix} 0.7 & 0.2 & 0.1 \\ 0.3 & 0.5 & 0.2 \\ 0.2 & 0.3 & 0.5 \end{bmatrix}$$

- Row $i$ is tomorrow's distribution given today is $i$
- Entries are nonnegative, and every row sums to 1

> [!WARNING]
> Rows sum to 1, not columns. Check rows first when a matrix looks wrong.

Note:
This matrix runs through the rest of the talk. Point at row one: a sunny day is followed by sun with probability 0.7, cloud 0.2, and rain 0.1. The columns have no such constraint, and students often check the wrong direction. A matrix whose columns also sum to 1 is called doubly stochastic, and its stationary distribution is uniform, which appears in the problems.

### Chapman–Kolmogorov {#chapman-kolmogorov book=s-n-step-probabilities-and-chapman-kolmogorov}

To go from $i$ to $j$ in $m + n$ steps, pass through some $k$ at step $m$:

$$p_{ij}^{(m+n)} = \sum_{k} p_{ik}^{(m)} \, p_{kj}^{(n)}$$

- This is a matrix product, so the $n$-step matrix is $P^n$
- Starting distribution $\mu^{(0)}$ gives $\mu^{(0)}P^n$ at time $n$

> [!QUESTION] Why a matrix power and not something messier?
> Because the Markov property lets each block of steps forget how it started. Only the state at the join matters.

Note:
The derivation is the law of total probability, partitioning on the state at time $m$, plus the Markov property to drop the earlier history. Once you see the sum as a matrix product, every multi-step question becomes a matrix power, which a computer does instantly. Next we put numbers on it.

### Two steps of weather {#two-steps book=s-n-step-probabilities-and-chapman-kolmogorov}

$$p_{SR}^{(2)} = 0.7(0.1) + 0.2(0.2) + 0.1(0.5) = 0.16$$

```mermaid
xychart-beta
  title "P(sunny on day n)"
  x-axis "day n" [0, 1, 2, 3, 4, 5, 6]
  y-axis "probability" 0 --> 1
  line [1, 0.7, 0.57, 0.512, 0.486, 0.474, 0.468]
  line [0, 0.2, 0.33, 0.399, 0.433, 0.449, 0.457]
```

Note:
The formula is the sunny row of $P$ times the rainy column: rain two days after sun has probability 0.16. The chart tracks the chance of sun on day n, starting from a sunny day (upper line) and from a rainy day (lower line). The two lines approach the same value, about 0.46, within a week. That convergence is the long-run result we state later; at this point, notice that the start is forgotten.

## Classifying states

### Who can reach whom {#classes book=s-classifying-states}

- $j$ is **accessible** from $i$ if $p_{ij}^{(n)} > 0$ for some $n$
- $i$ and $j$ **communicate** if each reaches the other
- Communication splits the states into **classes**
- A class is **closed** if the chain cannot leave it
- **Irreducible:** one class holds every state

```mermaid
flowchart LR
  A["1"] <--> B["2"]
  C["3"] --> A
  C --> D["4"]
  D <--> E["5"]
```

Note:
The picture shows three classes: one and two together, three alone, four and five together. Three can leave and never come back, so its class is not closed. The other two classes are closed traps. The weather chain is irreducible, since every state reaches every other. Drawing the arrows is the fastest way to classify any small chain.

### Recurrent or transient {#recurrence book=s-classifying-states}

Let $f_i$ be the probability of ever returning to $i$.

- **Recurrent:** $f_i = 1$. **Transient:** $f_i < 1$
- Recurrent exactly when $\sum_n p_{ii}^{(n)} = \infty$
- A class property: all states in a class share it
- In a finite chain, closed classes are recurrent and the rest are transient

> [!QUESTION] How do I check recurrence on an exam?
> For a finite chain, find the closed classes. The sum criterion is for infinite chains, such as random walks.

Note:
A transient state is visited a geometric number of times, with finite mean, which is why the expected number of visits, the sum of return probabilities, separates the two cases. For finite chains the rule is mechanical: closed means recurrent. In the picture on the previous slide, three is transient and the other four states are recurrent.

### Periodicity {#period book=s-classifying-states}

$$d(i) = \gcd\{n \ge 1 : p_{ii}^{(n)} > 0\}$$

- Period 1 is called **aperiodic**
- A self-loop, $p_{ii} > 0$, makes a whole class aperiodic
- Swapping between two states forever has period 2

> [!TIP]
> Every weather state has a self-loop, so the weather chain is aperiodic at a glance.

Note:
Period measures whether returns are locked to a rhythm. In the picture, states four and five swap with probability one, so they return only at even times: period 2. Period is a class property like recurrence. Aperiodicity matters for one reason: without it, the probabilities $p_{ij}^{(n)}$ oscillate instead of converging, which we see in the long-run section.

# Absorption

Note:
This section answers "where does the chain end up, and how long does it take" with one technique: conditioning on the first step.

### First-step analysis {#first-step book=s-absorption-and-hitting-times}

Let $h_i$ be the chance of reaching a set $A$ from $i$, and $k_i$ the expected time:

$$h_i = \sum_j p_{ij} h_j, \qquad k_i = 1 + \sum_j p_{ij} k_j \qquad (i \notin A)$$

- Boundary values: $h_i = 1$ and $k_i = 0$ on $A$
- Take the smallest nonnegative solution when there are several

Note:
The equation for $h$ says: take one step, then you are at $j$ with probability $p_{ij}$, and from there the chance is $h_j$. The equation for $k$ adds the one step you spent. These are linear systems, so small chains reduce to algebra and large ones to a matrix solve. The minimality condition matters only on infinite chains.

### Gambler's ruin {#gamblers-ruin book=s-absorption-and-hitting-times}

Win one chip with probability $p$, lose one with $q = 1 - p$, stop at 0 or $N$. With $r = q/p$:

$$h_i = \frac{1 - r^i}{1 - r^N} \; (p \ne \tfrac12), \qquad h_i = \frac{i}{N} \; (p = \tfrac12)$$

- Fair game: expected duration $k_i = i(N - i)$
- Unfair: $k_i = i/(q - p) - (N/(q - p))\,h_i$

Note:
The difference equation $h_i = p h_{i+1} + q h_{i-1}$ has solutions of the form $A + B r^i$, and the two boundary conditions fix $A$ and $B$. In the fair case the roots coincide and the solution is linear. The duration formulas come from the same method applied to $k$. Next, numbers that show why casinos like small edges.

### A small edge compounds {#ruin-numbers book=s-absorption-and-hitting-times}

Start with 5 chips, stop at 0 or 10:

| Win probability $p$ | $P(\text{reach } 10)$ | Expected bets |
|---|---|---|
| 0.5 | 0.500 | 25 |
| 0.4 | 0.116 | 19.2 |

> [!QUESTION] Why does a 10-point edge cut the chance by three-quarters?
> Every bet tilts the walk the same way, and reaching 10 needs a long run of luck. The edge compounds over the many bets of a typical path.

Note:
Both rows come from the formulas on the previous slide: $r = 1.5$ gives $(1 - 1.5^5)/(1 - 1.5^{10}) \approx 0.116$. The fair game is a coin flip, and the unfair one turns into ruin almost nine times in ten. The game is also shorter, because the drift pushes the walk to zero faster. The lesson carries beyond gambling: a small per-step bias dominates over many steps.

# The long run

Note:
This section finds the distribution a chain settles into and states exactly when it settles.

### Stationary distributions {#stationary book=s-stationary-distributions-and-the-long-run}

$$\pi P = \pi, \qquad \sum_j \pi_j = 1$$

- A chain started from $\pi$ keeps distribution $\pi$ forever
- Solve the linear system, dropping one redundant equation

> [!TIP]
> Always check that your $\pi$ sums to 1. It catches most algebra slips.

Note:
Stationary means invariant under one step. The equations $\pi P = \pi$ are always linearly dependent, because the rows of $P$ sum to 1, so drop one of them and add the normalisation. So when does the chain actually approach $\pi$ from any start? That is the theorem on the next slide.

### The limit theorem {#limit-theorem book=s-stationary-distributions-and-the-long-run}

**Finite, irreducible, and aperiodic** implies:

- $\pi$ exists, is unique, and every $\pi_j > 0$
- $p_{ij}^{(n)} \to \pi_j$ from every start $i$
- $\pi_j = 1/m_j$, where $m_j$ is the mean return time

> [!QUESTION] What if the chain is periodic?
> $p_{ij}^{(n)}$ can oscillate forever. A chain that always switches between two states has $\pi = (1/2, 1/2)$ but $p_{11}^{(n)}$ alternates 1, 0, 1, 0.

Note:
Each hypothesis earns its place. Without irreducibility there can be several closed classes and several stationary distributions. Without aperiodicity the probabilities oscillate. Irreducibility alone still gives the time-average result: the fraction of time in $j$ converges to $\pi_j$. The identity $\pi_j = 1/m_j$ says that a frequently visited state is revisited quickly.

### Weather in the long run {#weather-pi book=s-stationary-distributions-and-the-long-run}

$$\pi = \left(\tfrac{19}{41}, \tfrac{13}{41}, \tfrac{9}{41}\right) \approx (0.463, 0.317, 0.220)$$

```mermaid
pie title "Long-run share of days"
  "Sunny" : 19
  "Cloudy" : 13
  "Rainy" : 9
```

Note:
Solving $\pi P = \pi$ for the weather matrix gives these fractions. Every row of $P^{20}$ agrees with $\pi$ to three decimals, matching the two lines that met on the earlier chart. Mean return times are $41/19 \approx 2.16$ days for sun, $41/13 \approx 3.15$ for cloud, and $41/9 \approx 4.56$ for rain.

### Detailed balance and random walks on graphs {#detailed-balance book=s-stationary-distributions-and-the-long-run}

$$\pi_i p_{ij} = \pi_j p_{ji} \text{ for all } i, j \implies \pi P = \pi$$

- Random walk on a connected graph: $\pi_v = d(v)/(2|E|)$
- Busy vertices, with many edges, get more time

> [!QUESTION] Is this how Google ranks pages?
> PageRank uses the stationary distribution of a modified random walk on the web graph, with random jumps added so the chain is irreducible and aperiodic.

Note:
Summing detailed balance over $i$ gives stationarity in one line, which makes it a shortcut when it holds. It does not always hold: a chain can be stationary without it. For a random walk on a graph, each edge carries equal flow in both directions, which gives the degree formula. The postgraduate tier develops this as reversibility, the property MCMC is built on.

# The Poisson process

Note:
This section moves to continuous time, with arrivals that happen at random moments rather than on a fixed clock.

### Arrivals in continuous time {#poisson-definition book=s-the-poisson-process}

$N(t)$ counts arrivals in $[0, t]$, with rate $\lambda$:

- $N(0) = 0$, and counts in disjoint intervals are independent
- $N(s + t) - N(s) \sim \text{Poisson}(\lambda t)$
- Equivalently, gaps between arrivals are independent exponentials with rate $\lambda$
- The $n$th arrival time is gamma with shape $n$ and rate $\lambda$

Note:
Two descriptions of one object: counts in intervals, or gaps between arrivals. The count description answers "how many by time t"; the gap description answers "how long until the next one". Memorylessness of the exponential is what makes the counts in disjoint intervals independent.

### Conditional uniformity {#conditional-uniformity book=s-the-poisson-process}

Given $N(t) = n$, the arrival times behave like $n$ sorted uniform points on $[0, t]$:

$$N(s) \mid N(t) = n \;\sim\; \text{Binomial}(n, s/t)$$

- Given 3 buses in 5 minutes, $P(\text{exactly 1 in the first 2}) = 3(0.4)(0.6)^2 = 0.432$
- The rate $\lambda$ cancels

> [!QUESTION] Why does the rate drop out?
> Conditioning on the total says how many arrivals there were. What remains is where they fell, and a constant rate favours no moment over another.

Note:
This is a favourite exam question, because it looks like it needs $\lambda$ and does not. Each of the three arrivals independently lands in the first two minutes with probability two-fifths, so the count is binomial. This property also makes Poisson arrivals easy to simulate on a fixed window: draw the count, then scatter uniform points.

### Thinning and superposition {#thinning-superposition book=s-the-poisson-process}

```mermaid
flowchart LR
  A["Rate λ"] -->|"keep with prob p"| B["Rate λp"]
  A -->|"discard"| C["Rate λ(1 − p)"]
  D["Rate λ₁"] --> F["Rate λ₁ + λ₂"]
  E["Rate λ₂"] --> F
```

- Thinned streams are independent Poisson processes
- A merged arrival comes from stream 1 with probability $\lambda_1/(\lambda_1 + \lambda_2)$

Note:
Thinning splits a stream by an independent coin flip per arrival, such as urgent calls or spam emails. The surprise is that the kept and discarded streams are independent of each other. Superposition goes the other way: merging independent streams adds rates. Together they let you split and recombine arrival streams freely while staying inside the Poisson family.

### The waiting-time paradox {#waiting-paradox book=s-the-poisson-process}

Buses at rate 4 per hour, so the mean gap is 15 minutes.

- $P(\text{no bus in 30 minutes}) = e^{-2} \approx 0.135$
- A passenger arriving at a random time still waits 15 minutes on average
- The gap they land in averages 30 minutes

> [!QUESTION] How can the gap be twice the average gap?
> A random arrival is more likely to land in a long gap than a short one. Sampling gaps by landing in them is length-biased.

Note:
Memorylessness gives the 15-minute wait: whatever has happened, the next bus is still an exponential time away. Run time backwards and the last bus was also 15 minutes ago on average. So the gap containing you is about 30 minutes, though the typical gap is 15. This is why the bus always seems late.

### Assumptions and when they fail {#assumptions book=s-assumptions-and-when-they-fail}

The following table pairs each assumption with its failure:

| Assumption | When it fails |
|---|---|
| Markov property | Yesterday matters: enlarge the state |
| Time homogeneity | Seasons, rush hours |
| Finite state space | Recurrent chains may lack $\pi$ |
| Irreducible, aperiodic | Several limits, or oscillation |
| Independent increments | Bunched buses, group arrivals |

Note:
Walk down the table. The first two are modelling choices you can test against data. The third is the doorway to the postgraduate tier: the simple random walk on the integers returns to zero with certainty yet has no stationary distribution. The last row matters in practice: bunched arrivals make counts more variable than Poisson, so Poisson-based capacity plans underestimate peaks.

# A worked example

Note:
This section applies first-step analysis in matrix form to a chain with two absorbing states.

### Students moving through a programme {#student-setup book=s-a-worked-example}

```mermaid
flowchart LR
  Y1["Year 1"] -->|"0.75"| Y2["Year 2"]
  Y1 -->|"0.10"| Y1
  Y1 -->|"0.15"| D["Drop out"]
  Y2 -->|"0.80"| G["Graduate"]
  Y2 -->|"0.10"| Y2
  Y2 -->|"0.10"| D
```

Graduate and drop out are absorbing.

Note:
A two-year programme. Each year a student advances, repeats, or leaves. Two questions: what fraction of entering students graduate, and how long do they stay enrolled on average? Both are absorption questions, and the matrix method answers them together.

### The fundamental matrix {#fundamental-matrix book=s-a-worked-example}

Split $P$ into $Q$ (transient to transient) and $R$ (transient to absorbing):

$$Q = \begin{bmatrix} 0.10 & 0.75 \\ 0 & 0.10 \end{bmatrix}, \quad R = \begin{bmatrix} 0 & 0.15 \\ 0.80 & 0.10 \end{bmatrix}$$

$$M = (I - Q)^{-1} = \begin{bmatrix} 10/9 & 25/27 \\ 0 & 10/9 \end{bmatrix}$$

- $M_{ij}$: expected years in state $j$ starting from $i$

> [!QUESTION] Where does the inverse come from?
> $M = I + Q + Q^2 + \cdots$ counts expected visits over all time, and that geometric series sums to $(I - Q)^{-1}$.

Note:
The fundamental matrix is first-step analysis written once for all transient states. Its first row says an entering student expects $10/9$ years in year one, counting repeats, and $25/27$ years in year two. From here, absorption probabilities are $MR$ and expected time is the row sums of $M$.

### The answer {#student-answer book=s-a-worked-example}

$$MR = \begin{bmatrix} 20/27 & 7/27 \\ 8/9 & 1/9 \end{bmatrix}, \qquad M\mathbf{1} = \begin{bmatrix} 55/27 \\ 10/9 \end{bmatrix}$$

- An entering student graduates with probability $20/27 \approx 0.741$
- Expected enrolment: $55/27 \approx 2.04$ years
- A second-year student graduates with probability $8/9$

Note:
About three in four entering students graduate, and they spend a little over two years enrolled on average, slightly more than advertised because of repeats. The second row shows that surviving year one changes the picture a lot. The same three lines of matrix algebra work for any absorbing chain, which is why this method is the workhorse for customer churn and progression models.

# Summary

Note:
This section collects the ideas, the formulas, and the next step.

### What to remember {#summary-ideas}

- A Markov chain is set by one matrix of one-step probabilities
- Multi-step probabilities are matrix powers
- Closed classes are recurrent in a finite chain; period controls oscillation
- First-step analysis turns absorption into linear equations
- Finite, irreducible, aperiodic chains forget their start and settle at $\pi$
- Poisson arrivals: exponential gaps, uniform given the count, thin and merge freely

Note:
One sentence per section. If the audience remembers one thing, it should be first-step analysis, because it solves absorption, hitting times, and pattern-waiting problems with the same move. The second is the limit theorem with its three hypotheses.

### Formulas to keep {#summary-formulas}

$$P^{(n)} = P^n, \qquad \pi P = \pi, \qquad \pi_j = 1/m_j$$

$$h_i = \frac{1 - r^i}{1 - r^N}, \qquad N(s) \mid N(t) = n \sim \text{Binomial}(n, s/t)$$

> [!KEY]
> Short run: multiply matrices. Long run: solve $\pi P = \pi$. Absorption: condition on the first step.

Note:
These five formulas answer most exam questions on this topic. Pair each with its condition: the limit theorem needs irreducibility and aperiodicity, gambler's ruin needs $p \ne 1/2$ for the first form, and the binomial needs a Poisson process with constant rate.

### What comes next {#next}

- The next chapter asks which statistic makes the best guess at a parameter
- Chains return in Markov chain Monte Carlo, which samples posteriors
- The postgraduate tier adds infinite chains, martingales, and branching

Note:
Close by connecting forward. The book turns to estimation: with limits for independent samples and dependent sequences in hand, we can ask what makes an estimator good. Later, MCMC builds a chain whose stationary distribution is a posterior, so everything about the long run today becomes a computing tool.
