---
title: Markov chain Monte Carlo and variational inference
subtitle: Computing with a posterior that has no formula
notes: |
  The Bayesian account gave us the posterior as prior times likelihood over an integral. Today we compute with posteriors where nobody can do that integral, first by simulation and then by optimisation, and we ask how to tell when either answer can be trusted.
---

# Introduction

The recipe has a step nobody can do by hand.

Note:
This section states the computational problem, recalls the facts we build on, and lays out the route from importance sampling to variational inference.

### The missing integral {#hook}

- The posterior is $p(\theta \mid x) = p(x \mid \theta)p(\theta)/p(x)$
- The numerator is easy to evaluate at any $\theta$
- The denominator $p(x)$ is a $d$-dimensional integral
- Every posterior mean, interval, and probability is another such integral

> [!KEY]
> Today's question: how do you average against a density you can evaluate only up to a constant, and how do you know the average is right?

Note:
Outside the conjugate pairs from the Bayesian account, $p(x)$ has no closed form. A hierarchical model with a dozen parameters, or a logistic regression with a normal prior, already defeats it. The whole chapter is about replacing that integral with something a computer can do, and about the price each replacement charges. Throughout, $\pi$ means the target density, usually the posterior.

### What you already know {#already-know book=s-what-you-already-know}

- Posterior summaries are integrals against $p(\theta \mid x)$
- The strong law and the CLT hold for independent draws with finite variance
- A finite irreducible aperiodic chain converges to its stationary $\pi$
- Inversion and rejection give exact draws in one dimension
- $\operatorname{KL}(q \,\|\, p) \ge 0$, with equality only when $q = p$

Note:
Each of these carries over. The Markov chain fact comes from the Markov chains chapter; today we need its general-state version. The KL fact is the engine of variational inference at the end. Stress that the CLT for independent draws is what we lose when draws become correlated, and what we have to win back with a Markov chain CLT.

### The road ahead {#roadmap}

The talk moves from independent draws to dependent ones, then to optimisation.

```mermaid
flowchart LR
  A["Why integrals are hard"] --> B["Importance sampling"]
  B --> C["Metropolis-Hastings and Gibbs"]
  C --> D["Convergence and diagnostics"]
  D --> E["HMC"]
  E --> F["Variational inference"]
```

Note:
We start by seeing why grids fail and Monte Carlo does not. Importance sampling is the first fix and it breaks in high dimension. Markov chains fix that, at the cost of correlated draws, so we need convergence theory and diagnostics. Hamiltonian Monte Carlo uses gradients to move further. Variational inference gives up exactness for speed, and we name its bias.

# Simulation without a formula

Note:
This section shows why Monte Carlo beats quadrature, and why reweighting draws from a convenient proposal stops working as dimension grows.

### Grids against draws {#grids book=s-why-posterior-integrals-are-hard}

- A product rule with $m$ nodes per axis costs $m^d$ evaluations
- $m = 10$, $d = 10$: $10^{10}$ evaluations
- Monte Carlo standard error is $\sqrt{\operatorname{Var}_\pi(f)/n}$, whatever $d$ is

> [!QUESTION] If the rate does not depend on dimension, what is the catch?
> You need draws from $\pi$ itself, and producing those is the hard part.

Note:
The $n^{-1/2}$ rate is the whole case for simulation. A grid that is coarse in each direction becomes impossible in ten dimensions, while ten thousand draws give the same standard error in one dimension or a hundred. The catch on the slide sets up everything that follows: every method today is a way of getting draws from, or close to, a density you can only evaluate up to a constant.

### Reweighting a convenient proposal {#is-estimator book=s-importance-sampling-and-weight-degeneracy}

Draw $\theta_i \sim q$, set $w_i = \gamma(\theta_i)/q(\theta_i)$ with $\gamma \propto \pi$:

$$\hat\pi_n(f) = \frac{\sum_i w_i f(\theta_i)}{\sum_i w_i}, \qquad \mathrm{ESS} = \frac{(\sum_i w_i)^2}{\sum_i w_i^2} \approx \frac{n}{\mathbb{E}_q[w^2]}$$

- Consistent when $q > 0$ wherever $\pi > 0$
- Biased at order $1/n$, because it is a ratio
- Weights scaled to mean 1 in the ESS approximation

Note:
Self-normalising means the unknown constant in $\gamma$ cancels between numerator and denominator, which is why this works with an unnormalised posterior. The effective sample size counts how many independent draws the weighted sample is worth. Its approximation by $n$ over the second moment of the weights tells you that everything depends on how variable the weights are.

### Weights collapse with dimension {#degeneracy book=s-importance-sampling-and-weight-degeneracy}

The following table takes $\pi = N(0, I_d)$, $q = N(0, 4I_d)$, and $n = 10{,}000$.

| $d$ | $\mathbb{E}_q[w^2] = (4/\sqrt7)^d$ | ESS |
|---|---|---|
| 1 | 1.51 | about 6,600 |
| 10 | 62 | about 160 |
| 50 | $9.5 \times 10^8$ | about 1 |

> [!QUESTION] What if the proposal has lighter tails than the target?
> Then $\mathbb{E}_q[w^2]$ is infinite and there is no CLT at all.

Note:
In one dimension the second moment of the weight is $s^2/\sqrt{2s^2 - 1}$ with $s = 2$, which is about 1.51. Coordinates are independent, so the moment raises to the power $d$. A proposal that covers the target comfortably in one dimension keeps about 160 of ten thousand draws in ten dimensions, and one draw in fifty. This is the reason to let each draw depend on the previous one.

# Markov chain samplers

Note:
This section builds the two workhorse samplers, Metropolis-Hastings and Gibbs, proves why they target the posterior, and shows where Gibbs struggles.

## Metropolis-Hastings

### One Metropolis-Hastings step {#mh-step book=s-metropolis-hastings-and-detailed-balance}

$$\alpha(x, y) = \min\left\{1, \frac{\pi(y)\,q(y, x)}{\pi(x)\,q(x, y)}\right\}$$

```mermaid
flowchart LR
  X["At x"] --> P["Propose y ~ q(x, ·)"]
  P --> U{"U ≤ α(x, y)?"}
  U -- yes --> Y["Move to y"]
  U -- no --> S["Stay at x"]
```

Note:
From the current state, propose a move, then accept it with probability alpha. A rejection repeats the current state in the output, which matters for the averages. Only the ratio of target densities appears, so the unknown evidence cancels. A symmetric proposal, like a Gaussian random walk, makes the q terms cancel too, and you get the original Metropolis rule.

### Detailed balance gives stationarity {#detailed-balance book=s-metropolis-hastings-and-detailed-balance}

For $y \ne x$:

$$\pi(x)q(x,y)\alpha(x,y) = \min\{\pi(x)q(x,y),\ \pi(y)q(y,x)\}$$

- Symmetric in $x$ and $y$, so $\pi(x)P(x, dy) = \pi(y)P(y, dx)$
- Integrate over $x$: $\pi P = \pi$

> [!QUESTION] Why is the normalising constant never needed?
> It cancels in $\pi(y)/\pi(x)$, the only place $\pi$ enters.

Note:
This is the one line that carries the proof. Multiply the target at x by the proposal and the acceptance probability, and you get the minimum of two terms that swap when x and y swap. So probability flows equally in both directions between any pair of states. Integrating that equality over the starting point shows that one step of the kernel leaves pi unchanged.

### Stationary is not the same as convergent {#tierney book=s-metropolis-hastings-and-detailed-balance}

- Tierney (1994): stationary, $\pi$-irreducible, and aperiodic give $\lVert P^n(x, \cdot) - \pi\rVert_{\mathrm{TV}} \to 0$
- Holds for $\pi$-almost every start; every start if Harris recurrent
- A random-walk proposal with positive density supplies both conditions

> [!WARNING]
> The identity kernel leaves every distribution stationary and never moves.

Note:
Detailed balance is about the target being a fixed point. Convergence from an arbitrary starting point needs the chain to be able to reach every region of positive mass and not to cycle. This is the general-state version of the finite-chain theorem from the Markov chains chapter. For a positive target and a Gaussian random-walk proposal both conditions come for free.

## Gibbs sampling

### Updating one block at a time {#gibbs book=s-gibbs-sampling}

- Draw $\theta_j \sim \pi(\theta_j \mid \theta_{-j})$, cycling over blocks
- Each update is Metropolis-Hastings with the full conditional as proposal
- The Hastings ratio is identically 1: every proposal is accepted
- Suits conditionally conjugate models, where each full conditional is a standard family

Note:
Gibbs is the natural sampler for hierarchical models. The joint posterior is not a named family, but each parameter given the others often is: a normal for a mean, an inverse gamma for a variance. Because every proposal is accepted, there is nothing to tune. The cost appears when the blocks are strongly correlated, which the next slide makes precise.

### Correlation slows Gibbs down {#gibbs-correlation book=s-gibbs-sampling}

For a standard bivariate normal with correlation $\rho$:

$$X \mid Y = y \sim N(\rho y,\ 1 - \rho^2)$$

- One sweep gives $X_{t+1} = \rho^2 X_t + \text{noise}$, an AR(1) chain
- At $\rho = 0.9$ the coefficient is $0.81$

> [!QUESTION] If every move is accepted, why is mixing slow?
> Each move is short. The conditionals cut across a narrow ridge and never travel along it.

Note:
Draw X given Y, then Y given the fresh X, and substitute: the X values follow an autoregression with coefficient rho squared. At correlation 0.9 that is 0.81, so each draw remembers most of the previous one. Acceptance rate tells you nothing here. What matters is how far each accepted move goes, and the next section turns that into an effective sample size.

# Is the chain done?

Note:
This section states the limit theorems that justify MCMC averages and their error bars, and the diagnostics that check them in practice.

### Ergodic averages and their CLT {#mcmc-clt book=s-convergence-ergodic-averages-and-the-markov-chain-clt}

- Ergodic theorem: Harris recurrent, $f \in L^1(\pi)$ give $\bar f_n \to \pi(f)$ almost surely
- CLT needs more: geometric ergodicity plus $\pi(|f|^{2+\delta}) < \infty$, or reversibility plus $f \in L^2(\pi)$

$$\sqrt n\,(\bar f_n - \pi(f)) \xrightarrow{d} N(0, \sigma_f^2), \qquad \sigma_f^2 = \operatorname{Var}_\pi(f)\Big(1 + 2\sum_{k \ge 1}\rho_k\Big)$$

Note:
The ergodic theorem replaces the strong law and needs almost nothing. The CLT replaces the independent-draw CLT and needs geometric ergodicity, a total variation bound that shrinks like r to the n. You prove that with a drift condition plus a minorisation on a small set. The bracket in the variance is the integrated autocorrelation time, the factor by which correlation inflates the variance.

### Effective sample size for the Gibbs chain {#ess book=s-convergence-ergodic-averages-and-the-markov-chain-clt}

Autocorrelation $0.81^k$ of the Gibbs chain at $\rho = 0.9$:

```mermaid
xychart-beta
  title "Lag-k autocorrelation, Gibbs at ρ = 0.9"
  x-axis "lag k" [1, 2, 3, 4, 5, 6, 7, 8]
  y-axis "ρ_k" 0 --> 1
  bar [0.81, 0.656, 0.531, 0.430, 0.349, 0.282, 0.229, 0.185]
```

$\tau = (1 + 0.81)/(1 - 0.81) \approx 9.53$, so 10,000 sweeps are worth about 1,050 draws.

Note:
For an AR(1) chain with coefficient phi, the autocorrelation at lag k is phi to the k, and the series sums to one plus phi over one minus phi. At 0.81 that is about 9.53. Ten thousand sweeps therefore carry the information of about 1,050 independent draws. The tier's short Python block checks this by simulation: a single run gives a noisy estimate near ten for tau.

### Burn-in and the potential scale reduction {#rhat book=s-convergence-ergodic-averages-and-the-markov-chain-clt}

- Burn-in: discard draws taken while the chain still remembers its start
- Run $m$ chains from dispersed starts; $W$ within, $B$ between

$$\hat R = \sqrt{\frac{\frac{n-1}{n}W + \frac1n B}{W}}$$

- Split chains, rank-normalise, ask for $\hat R < 1.01$ and adequate ESS

> [!QUESTION] Does $\hat R = 1.00$ prove convergence?
> No. Chains stuck in the same mode agree with each other.

Note:
B is n times the variance of the chain means. When the chains have mixed, the numerator and W estimate the same variance and the ratio is near one. Vehtari and colleagues split each chain in half to catch trends and replace the draws by rank-normal scores so heavy tails cannot hide disagreement. A value near one is necessary evidence, never proof.

# Gradients and optimisation

Note:
This section uses gradients to make proposals travel further, then trades sampling for optimisation and names the bias that trade brings.

## Hamiltonian Monte Carlo

### Random walks diffuse {#scaling book=s-hamiltonian-monte-carlo}

- Random-walk step size must shrink like $d^{-1/2}$
- So order $d$ iterations to move a fixed distance
- Optimal acceptance on product targets: $0.234$ (Roberts, Gelman, and Gilks, 1997)
- Langevin proposal: step $d^{-1/3}$; HMC: step $d^{-1/4}$

Note:
A random walk in high dimension proposes moves that mostly land in lower-density regions, so the step size has to shrink to keep acceptance away from zero. The scaling results come from diffusion limits on product targets and give the 0.234 rule that practitioners tune to. Using the gradient, as the Langevin and Hamiltonian proposals do, lets the step size shrink more slowly with dimension.

### How HMC moves {#hmc book=s-hamiltonian-monte-carlo}

$U(\theta) = -\log\pi(\theta)$, $H(\theta, p) = U(\theta) + \tfrac12 p^\top M^{-1}p$, $p \sim N(0, M)$.

```mermaid
flowchart LR
  A["Draw momentum p"] --> B["L leapfrog steps"]
  B --> C["Flip p"]
  C --> D{"Accept with min(1, exp(−ΔH))"}
  D --> A
```

> [!QUESTION] Why is HMC exact if the integrator is not?
> Leapfrog preserves volume and reverses, so the Metropolis correction fixes the error.

Note:
Think of a ball rolling on the surface minus log pi, with momentum carrying it far across the posterior in one proposal. Leapfrog is only approximate, but it is volume preserving and reversible under a momentum flip, so accepting with the exponential of minus the energy error gives an exact chain. The energy error is small, so acceptance stays high. The No-U-Turn sampler tunes the number of steps L adaptively.

## Variational inference

### The evidence lower bound {#elbo book=s-variational-inference}

Pick a family $\mathcal{Q}$ and minimise $\operatorname{KL}(q \,\|\, p(\cdot \mid x))$, using

$$\log p(x) = \underbrace{\mathbb{E}_q[\log p(x, \theta)] - \mathbb{E}_q[\log q(\theta)]}_{\mathrm{ELBO}(q)} + \operatorname{KL}(q \,\|\, p(\cdot \mid x))$$

- $\log p(x)$ does not depend on $q$
- Maximising the ELBO minimises the divergence, with no $p(x)$ needed

Note:
The divergence itself contains the unknown evidence, so you cannot minimise it directly. The identity says the evidence splits into a computable part, the ELBO, and the divergence. Since the left side is fixed, pushing the ELBO up pushes the divergence down by the same amount. Inference becomes optimisation over a family you chose.

### Coordinate ascent under mean field {#cavi book=s-variational-inference}

With $q(\theta) = \prod_j q_j(\theta_j)$, the optimal factor holding the others fixed is

$$q_j^*(\theta_j) \propto \exp\{\mathbb{E}_{-j}[\log p(x, \theta_j, \theta_{-j})]\}$$

- Cycle through $j$; the ELBO never decreases
- Converges to a local optimum
- Conditionally conjugate models give closed-form updates

Note:
Each update averages the log joint over the other factors and exponentiates. In a conditionally conjugate model that average is a standard family, so CAVI reduces to updating a few parameters in turn. The ELBO is bounded above by the log evidence and increases at every step, so the procedure converges, but only to a local optimum, which makes initialisation matter.

### The direction of KL {#kl-direction book=s-variational-inference}

- $\operatorname{KL}(q \,\|\, p)$ averages under $q$: it punishes mass where $p$ has little
- Gaussian target with precision $\Lambda$: CAVI gives exact means, variance $1/\Lambda_{jj}$
- $1/\Lambda_{jj}$ is the conditional variance, never above the marginal one
- Bivariate normal, $\rho = 0.9$: $0.19$ against a true $1$

> [!QUESTION] Will more data fix the underdispersion?
> No. The variational intervals stay too narrow at every sample size.

Note:
This is the same correlated normal the Gibbs sampler struggled with. Gibbs got the answer right slowly; mean-field VI gets it wrong quickly. A product distribution cannot stretch along the diagonal ridge without putting mass off it, and the divergence punishes that, so the optimum shrinks to fit inside. Means are exact, variances are about a fifth of the truth.

### Where the conditions bite {#conditions book=s-where-the-conditions-bite}

The following table lists three failures that the theorems allow.

| Condition | What fails without it |
|---|---|
| Practical irreducibility | A random walk on two separated modes reports one; $\hat R$ sees it only with starts in both |
| Geometric ergodicity | Independence sampler with unbounded $w = \pi/q$ stalls in the tails; no reliable CLT |
| Correct spread in VI | Mean-field credible intervals undercover, whatever $n$ |

Note:
Each row is a theorem that holds and a practice that fails anyway. The bimodal chain is technically irreducible, but crossing the gap takes longer than any run. The independence sampler leaves state x with probability at most one over w of x, so heavy target tails make it stall, and the same tail condition makes importance sampling variance infinite. VI concentrates on the truth but keeps its underdispersion.

# Summary

Note:
This section collects the results, offers a guide to choosing a method, and points to what the research tier adds.

### What to remember {#remember}

- Monte Carlo error is $n^{-1/2}$ in any dimension, given draws from $\pi$
- Importance weights degenerate: ESS $\approx n/\mathbb{E}_q[w^2]$
- Detailed balance gives stationarity; irreducibility and aperiodicity give convergence
- ESS $= n/\tau$, with $\tau = 1 + 2\sum_k \rho_k$
- $\hat R$ near 1 is necessary, not sufficient
- Mean-field VI: exact Gaussian means, variances $1/\Lambda_{jj}$, too narrow

Note:
These six lines are the chapter. If an audience member remembers only one, it should be the ESS formula, because it is what turns a long run into an honest standard error. The second most important is the warning about R-hat, which is the diagnostic people over-trust.

### Choosing a method {#choosing}

The following guide matches a model to a method.

```mermaid
flowchart TD
  A{"Full conditionals standard?"} -- yes --> G["Gibbs"]
  A -- no --> B{"Gradient of log π available?"}
  B -- yes --> H["HMC or NUTS"]
  B -- no --> R["Random-walk Metropolis"]
  G --> V["Check ESS and R-hat"]
  H --> V
  R --> V
  A -- "need speed, accept bias" --> Q["Variational inference"]
```

Note:
Gibbs when the model is conditionally conjugate, HMC when you can differentiate the log posterior, random-walk Metropolis as the fallback. Every sampler ends at the same diagnostics. Variational inference is the route when the budget forbids sampling, with the explicit understanding that its intervals are too narrow.

### What comes next {#next book=s-stepping-up}

- Research tier: how fast samplers mix as a function of $d$ and conditioning
- Langevin and HMC guarantees, couplings that certify convergence
- Diffusion models sample by learning the score $\nabla \log \pi$
- Next chapter: with a posterior in hand, is the effect there at all?

Note:
This tier stated convergence qualitatively. The research tier asks how many gradient evaluations a sampler needs, studies when variational posteriors can be trusted, and follows Langevin sampling into diffusion models and simulation-based inference. The next chapter in the book turns from estimating a quantity to testing whether it differs from nothing.
