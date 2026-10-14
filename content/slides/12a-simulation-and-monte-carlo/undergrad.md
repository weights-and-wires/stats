---
title: Simulation and Monte Carlo
subtitle: When the integral is too hard, roll the dice a million times
notes: |
  Today we turn the central limit theorem into a computing tool. We generate random draws on a machine, average them to estimate hard quantities, put an honest error bar on the answer, and use the same machinery to audit confidence intervals and tests.
---

# Introduction

Easy to define, hard to compute.

Note:
This section sets up the problem, recalls the five facts we lean on, and lays out the route through the talk.

### A number with no formula {#hook}

- Does a 95% $t$ interval really cover 95% of the time when data are skewed?
- What is $\int_0^1 e^{-x^2}\,dx$, which has no antiderivative?
- What is $P(Z > 4)$, too small to see in a sample?
- Each is one line to define and has no tidy formula

> [!KEY]
> If you can write a quantity as an expectation and simulate the randomness, you can estimate it by averaging.

Note:
Open with the coverage question, because it is the one an analyst actually meets: a colleague hands you a dashboard with intervals on skewed revenue data and asks whether they mean anything. A pencil does not answer it. A simulation answers it in a few seconds. The other two show the same idea in calculus and in rare events. All three are expectations, and that is the thread for the whole talk.

### What you already know {#already-know book=s-what-you-already-know}

- If $F$ is continuous and strictly increasing, $F^{-1}(U)$ has distribution $F$
- Weak law: $\bar X_n \xrightarrow{p} \mu$ when the variance is finite
- Central limit theorem: $\sqrt n(\bar X_n - \mu)/\sigma \xrightarrow{d} N(0,1)$
- $\operatorname{Var}(X+Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\operatorname{Cov}(X,Y)$
- A geometric variable with success probability $p$ has mean $1/p$

Note:
Every result today rests on these five facts. The first is the probability integral transform from the random variables chapter, which becomes our first sampler. The weak law says a Monte Carlo average lands on the right answer. The central limit theorem gives its error bar. The covariance formula drives every variance-reduction trick. The geometric mean tells us what rejection sampling costs.

### The road ahead {#roadmap}

The talk moves from making draws to using them.

```mermaid
flowchart LR
  A["Uniforms from a seed"] --> B["Draws from any target"]
  B --> C["Averages with error bars"]
  C --> D["Smaller error, same cost"]
  D --> E["Auditing procedures"]
  E --> F["Worked example: e − 1"]
```

Note:
First we get uniform numbers out of a deterministic machine. Then we turn uniforms into draws from any distribution, by inversion or by rejection. Then we average them and use the central limit theorem for the error. Then three ways to shrink that error without more draws. Then simulation as an audit tool. We finish by estimating e minus 1 three ways on the same ten thousand draws.

# Generating random draws

Uniforms first, then anything.

Note:
Every sampler starts from a stream of uniform numbers. This section shows where they come from and how to bend them into any target distribution.

## Pseudo-random numbers

### The linear congruential generator {#lcg book=s-pseudo-random-numbers-and-seeds}

$$x_{k+1} = (a\,x_k + c) \bmod m, \qquad u_k = x_k/m$$

- $x_0$ is the **seed**
- With $a = 5$, $c = 3$, $m = 16$, $x_0 = 7$: states $6, 1, 8, 11, \dots$
- Uniforms $0.375, 0.0625, 0.5, 0.6875, \dots$
- All 16 values appear before a repeat: **period** 16

> [!QUESTION] If the rule is deterministic, how can the output be random?
> It isn't. It is pseudo-random: it passes the statistical tests you would run, and that is all a simulation needs.

Note:
Walk the first step on the board: five times seven plus three is 38, and 38 mod 16 is 6. Then 33 mod 16 is 1, then 8, then 43 mod 16 is 11. The point is that the rule is ordinary arithmetic. The period is the length of the cycle before the sequence repeats. Real generators use a modulus near two to the 64 or a better design such as PCG64 in numpy, so the period dwarfs any simulation.

### Seeds and reproducibility {#seeds book=s-pseudo-random-numbers-and-seeds}

- Same seed, same stream, same answer
- Record the seed with every result
- Change the seed for a fresh run

> [!QUESTION] Which seed should I use?
> Any fixed one, chosen before you look at results. Trying seeds until the answer looks good is selective reporting.

> [!TIP]
> In `numpy`, `rng = np.random.default_rng(42)` gives a seeded generator.

Note:
Reproducibility is the practical payoff. A reviewer who reruns your notebook with the same seed gets your number to the last digit. The warning matters at work: if someone reports the most favourable of twenty seeds, their error bar describes nothing. Fix the seed in advance and report it.

## Inverse transform

### Continuous targets {#inverse-continuous book=s-inverse-transform-sampling}

Set $X = F^{-1}(U)$ when $F$ is continuous and strictly increasing.

- Exponential with rate $\lambda$: $F(x) = 1 - e^{-\lambda x}$
- Solve $u = F(x)$: $X = -\log(1-U)/\lambda$
- One uniform in, one exponential out

Note:
This is the probability integral transform run backwards, and the random variables chapter proved it. The work is solving u equals F of x. When that has a closed form, you have a sampler in one line. When it doesn't, as for the normal, you need another trick, which is two slides ahead.

### Discrete targets {#inverse-discrete book=s-inverse-transform-sampling}

$$F^{-1}(u) = \min\{x : F(x) \ge u\}$$

| $x$ | 1 | 2 | 3 |
|---|---|---|---|
| $p(x)$ | 0.2 | 0.5 | 0.3 |
| $F(x)$ | 0.2 | 0.7 | 1.0 |

- $u = 0.62$: first $F(x) \ge 0.62$ is at $x = 2$
- $X = x_j$ exactly when $F(x_{j-1}) < U \le F(x_j)$

Note:
A step function has no inverse, so we take the smallest x whose cumulative probability reaches u. Picture the unit interval cut into pieces of lengths 0.2, 0.5, and 0.3. The uniform lands in one piece, and the piece names the value. Each value is returned with probability equal to its piece's length, which is its mass. That is the whole proof.

### Box–Muller for normals {#box-muller book=s-inverse-transform-sampling}

The normal $F^{-1}$ has no closed form, so use two uniforms at once.

$$Z_1 = \sqrt{-2\log U_1}\cos(2\pi U_2), \qquad Z_2 = \sqrt{-2\log U_1}\sin(2\pi U_2)$$

- $Z_1$ and $Z_2$ are independent $N(0,1)$
- The radius squared is exponential with mean 2, the $\chi^2_2$ law

Note:
This is a special construction, not a general method. It works because a pair of independent standard normals has a rotationally symmetric distribution: the angle is uniform and the squared radius is chi-square with two degrees of freedom, which is exponential with mean 2. Inverse transform gives both pieces. For a target with no such structure, we need a general method, which is next.

## Acceptance–rejection

### The algorithm {#ar-algorithm book=s-acceptance-rejection}

Need $f(x) \le c\,g(x)$ everywhere, with $g$ easy to sample.

```mermaid
flowchart LR
  A["Draw Y from g"] --> B["Draw U from Uniform(0,1)"]
  B --> C{"U ≤ f(Y) / (c·g(Y))?"}
  C -->|yes| D["Return Y"]
  C -->|no| A
```

Note:
Picture the curve c times g sitting above the target f everywhere. We throw a point uniformly under the envelope: Y from g picks the horizontal position, and U times c g of Y picks the height. We keep the point if it also lies under f. The kept horizontal positions then have density f. The next slide makes that precise.

### Why it works, and what it costs {#ar-proof book=s-acceptance-rejection}

$$P(Y \le x,\ \text{accept}) = \int_{-\infty}^{x} g(y)\,\frac{f(y)}{c\,g(y)}\,dy = \frac{F(x)}{c}$$

- Let $x \to \infty$: acceptance rate $1/c$
- Divide: $P(X \le x) = F(x)$
- Proposals per draw: geometric, mean $c$
- Best $c = \max_x f(x)/g(x)$

> [!QUESTION] What if I know $f$ only up to a constant?
> Use the unnormalised $\tilde f = Kf$ with $\tilde f \le c\,g$. The output still has density $f$; only the acceptance rate changes, to $K/c$.

Note:
The g cancels inside the integral, which is the whole trick. The acceptance rate is one over c, so c is the price: c equal to 1.5 means one and a half proposals per accepted draw on average. A tight envelope matters more than a fast proposal. Keep the proof short; the problems set has the full version.

### Example: Beta(2, 2) from uniforms {#ar-beta book=s-acceptance-rejection}

$f(x) = 6x(1-x)$ on $(0,1)$, proposal $g = 1$.

```mermaid
xychart-beta
  title "Target f and envelope c·g = 1.5"
  x-axis "x" [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]
  y-axis "density" 0 --> 1.6
  line [0, 0.54, 0.96, 1.26, 1.44, 1.5, 1.44, 1.26, 0.96, 0.54, 0]
  line [1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5]
```

$c = \max f = 1.5$, so two proposals in three are accepted.

Note:
The area under the flat envelope is 1.5 and the area under the target is 1, so the accepted fraction is two thirds. The gap between the curves near 0 and 1 is the waste. A proposal shaped more like the target would close the gap and push the acceptance rate toward 1. That is the design trade-off: a better-shaped g costs more to sample but wastes fewer proposals.

# Monte Carlo integration

An average with an error bar.

Note:
With draws from any target in hand, the next step is to use them. This section turns them into estimates and, more importantly, tells us how wrong those estimates can be.

### The estimator {#mc-estimator book=s-monte-carlo-integration-and-its-error}

Write the target as $\theta = \mathbb{E}[h(X)]$.

$$\hat\theta_n = \frac1n\sum_{i=1}^n h(X_i), \qquad \operatorname{SE}(\hat\theta_n) = \frac{\sigma}{\sqrt n}$$

- Unbiased; consistent by the weak law
- 95% interval: $\hat\theta_n \pm 1.96\,s/\sqrt n$, by the central limit theorem
- $\int_0^1 h(x)\,dx$ is the case $X \sim \operatorname{Uniform}(0,1)$

> [!QUESTION] Why does the dimension of $X$ not appear?
> $\sigma/\sqrt n$ depends only on $\operatorname{Var}(h(X))$. A grid needs exponentially many points as the dimension grows.

Note:
The estimator is a sample mean, so everything from the large samples chapter applies directly. The error bar comes free with the estimate: report the average and s over root n together. The dimension point is why physicists and Bayesian statisticians use Monte Carlo: a ten-dimensional integral on a grid of ten points per axis needs ten billion evaluations, and Monte Carlo's error rate does not care.

### The cost of a decimal place {#mc-cost book=s-monte-carlo-integration-and-its-error}

Standard error for $h(U) = e^U$, with $\sigma \approx 0.492$:

```mermaid
xychart-beta
  title "SE = 0.492 / √n"
  x-axis "n" ["100", "1,000", "10,000", "100,000", "1,000,000"]
  y-axis "Standard error" 0 --> 0.05
  bar [0.0492, 0.0156, 0.0049, 0.0016, 0.0005]
```

Each extra decimal place costs 100 times as many draws.

Note:
Every factor of 10 in n buys only a factor of about 3.16 in the standard error. To move from two correct decimals to three, you pay a hundredfold. That slow rate is the reason the variance-reduction section exists: shrinking sigma is often far cheaper than growing n.

### Choosing the number of draws {#mc-choosing-n book=s-monte-carlo-integration-and-its-error}

$$n \ge \left(\frac{1.96\,\sigma}{\varepsilon}\right)^2$$

- $\varepsilon$ is the 95% half-width you want
- Estimate $\sigma$ by $s$ from a short pilot run
- For a probability $p$: $\sigma^2 = p(1-p)$, worst at $p = 0.5$
- For $e^U$ with $\varepsilon = 0.001$: about 930,000 draws

> [!WARNING]
> A pilot from a heavy-tailed $h(X)$ can understate $\sigma$. Round $n$ up and recompute the error from the main run.

Note:
Work the number: 1.96 times 0.492 divided by 0.001 is about 964, and squared that is about 930,000. A pilot of a few hundred draws gives s. The warning is real: if the rare large values of h are missing from the pilot, the pilot's s is too small and the main run misses its target. Always report the error from the main run itself.

### Watching the average settle {#mc-demo book=s-monte-carlo-integration-and-its-error}

```demo
{ "id": "lln-running-mean", "caption": "Watch the running mean wander early and settle, and notice that halving its wobble takes four times as many draws." }
```

Note:
Run the demo and ask the room to predict how many more draws it takes to halve the wobble. The answer is four times as many. The early wandering is large, and the curve flattens slowly: that is one over root n on screen.

# Variance reduction

Shrink $\sigma$, not grow $n$.

Note:
Three methods, each a use of the covariance formula. Antithetic pairs build in negative correlation, control variates subtract a known-mean variable, and importance sampling changes where we sample.

### Antithetic variates {#antithetic book=s-variance-reduction}

Pair $U$ with $1-U$ and average $\tfrac12\{h(U) + h(1-U)\}$.

$$\operatorname{Var}\Bigl(\tfrac12\{h(U)+h(1-U)\}\Bigr) = \frac{\sigma^2}{2}(1+\rho)$$

- $\rho$: correlation of $h(U)$ and $h(1-U)$
- Monotone $h$ gives $\rho < 0$
- For $e^U$: $\rho \approx -0.968$, variance cut about 97%

> [!QUESTION] Can it make things worse?
> Yes. For $h(u) = (u - \tfrac12)^2$, $h(1-U) = h(U)$, so $\rho = 1$ and the variance doubles.

Note:
Two independent draws give sigma squared over two. The antithetic pair gives that times one plus rho. If h is increasing, a large U makes the first term big and the second small, so they cancel each other's noise. For e to the U, rho is about minus 0.968, so the pair's variance is 3% of two independent draws. The question is the trap: a symmetric h gives identical pairs.

### Control variates {#control-variates book=s-variance-reduction}

Find $C$ with known mean $\mu_C$, correlated with $h(X)$.

$$Y_b = h(X) + b\,(C - \mu_C), \qquad b^* = -\frac{\operatorname{Cov}(h(X), C)}{\operatorname{Var}(C)}$$

- Same mean for any $b$
- At $b^*$: $\operatorname{Var}(Y_{b^*}) = \sigma^2(1-\rho^2)$
- For $e^U$ with $C = U$: $b^* \approx -1.690$, $\rho \approx 0.992$, about 98% removed

Note:
The control's mean is known, so C minus mu C has mean zero and adding any multiple of it leaves the estimate unbiased. Choosing b to minimise the variance is a one-variable calculus problem, and the answer is a regression slope with a minus sign. The fraction removed is rho squared. In practice we estimate b star from the same draws, which adds a small bias that vanishes as n grows.

### Importance sampling {#importance book=s-variance-reduction}

Draw from $g$ and reweight:

$$\hat\theta_{\text{IS}} = \frac1n\sum_{i=1}^n h(X_i)\,w(X_i), \qquad w(x) = \frac{f(x)}{g(x)}$$

- Unbiased if $g > 0$ wherever $hf \ne 0$
- Put draws where $h f$ is large

> [!QUESTION] What if $g$ has lighter tails than $f$?
> The weights blow up in the tails, and the variance can be infinite. The estimate stays unbiased but its error bar means nothing.

Note:
The unbiasedness proof is one line: the g in the weight cancels the g you sample from. The art is choosing g. For rare events, shift the proposal into the rare region so most draws land where they matter, and let the weights correct the bias. The tail warning is the classic failure: an estimator that looks stable for a long time and then jumps when one enormous weight arrives.

### Rare event: $P(Z > 3)$ {#importance-example book=s-variance-reduction}

$\theta = 0.00135$, with $n = 10{,}000$ draws.

| Method | Draws from | SE |
|---|---|---|
| Plain | $N(0,1)$ | 0.00037 |
| Importance | $N(3,1)$, $w(x) = e^{-3x+4.5}$ | 0.000025 |

- Plain sees about 13 exceedances: 27% relative error
- Importance sampling: variance about 218 times smaller

Note:
Plain sampling wastes 99.9% of its draws below 3. Shifting the proposal to N of 3 comma 1 puts half the draws above 3, and the weight e to the minus 3x plus 4.5 corrects each one. The variance ratio of about 218 means plain sampling would need over two million draws to match ten thousand importance draws.

# Checking procedures

Simulation as an audit.

Note:
Every interval and test makes a promise about repeated sampling. Simulation lets you check that promise under any model you can write down.

### The recipe {#audit-recipe book=s-checking-a-procedure-by-simulation}

```mermaid
flowchart LR
  A["Fix a true model"] --> B["Simulate R data sets"]
  B --> C["Apply the procedure to each"]
  C --> D["Count covers or rejections"]
  D --> E["Report p̂ ± 1.96·√(p̂(1−p̂)/R)"]
```

Coverage near 0.95 to $\pm 0.005$ needs $R \approx 7{,}300$.

Note:
The output of a simulation study is a proportion, so its Monte Carlo error is the binomial standard error. Work the replication count: 1.96 squared times 0.95 times 0.05 over 0.005 squared is about 7,300. A study that reports coverage without that error bar cannot tell a real failure from noise.

### The $t$ interval on skewed data {#t-coverage book=s-checking-a-procedure-by-simulation}

Exponential data, mean 1, $n = 10$, nominal 95% $t$ interval.

- 200,000 replications: coverage **90.0%**, SE 0.0007
- The matching $t$ test at $\alpha = 0.05$ rejects 10.0% of the time
- Its size is about double the nominal level

> [!QUESTION] Isn't 90% close enough to 95%?
> It means misses happen twice as often as promised: 10% against 5%.

Note:
This is the hook question answered. The interval assumes normal data, and with ten exponential observations the sample mean and standard deviation are correlated, so the t statistic is skewed. The shortfall is about 70 Monte Carlo standard errors, so it is not noise. The question is worth taking seriously: what matters is the miss rate, and it doubles.

### Coverage you can watch {#coverage-demo book=s-checking-a-procedure-by-simulation}

```demo
{ "id": "confidence-coverage", "caption": "Draw many samples, build an interval from each, and compare the share that covers the truth with the nominal level." }
```

Note:
Run the demo and let the count settle. Point out that with a few dozen intervals the observed coverage jumps around by several percentage points, which is the Monte Carlo error from the previous slide. With thousands of intervals it settles near the true coverage.

### Assumptions and when they fail {#assumptions book=s-assumptions-and-when-they-fail}

- **Generator:** a poor LCG repeats or lies on planes in several dimensions
- **Finite variance:** averaging $U^{-1/2}$ for $\int_0^1 x^{-1/2}dx = 2$ has infinite variance
- **Envelope:** where $c\,g < f$, the sampler undersamples silently
- **Proposal tails:** lighter than $f$ can mean infinite variance
- **Antithetic pairs:** need a monotone $h$

Note:
Each bullet breaks one result. The generator assumption underlies everything. Finite variance underlies the error bar: the U to the minus one half example converges, but its standard error estimate is meaningless. The envelope and proposal conditions are the two ways a sampler can be wrong without telling you. Antithetic pairs we already saw backfire.

# Worked example

Estimate $e - 1$ three ways.

Note:
One integral, one budget of ten thousand uniforms, three estimators. This pulls together the whole talk.

### Set-up and exact variances {#example-setup book=s-a-worked-example}

$\theta = \int_0^1 e^x\,dx = e - 1 \approx 1.71828$, budget 10,000 uniforms.

| Method | Per-unit variance | Units | SE |
|---|---|---|---|
| Plain $e^U$ | 0.2420 | 10,000 | 0.0049 |
| Antithetic pairs | 0.00391 | 5,000 | 0.00088 |
| Control $C = U$ | 0.00394 | 10,000 | 0.00063 |

Note:
Derive the first row on the board: the second moment is e squared minus 1 over 2, minus e minus 1 squared, giving 0.2420. The antithetic covariance is e minus e minus 1 squared, about minus 0.234, so rho is about minus 0.968. The control covariance is 1 minus e minus 1 over 2, about 0.141, and with variance one twelfth that gives b star of minus 1.690. Antithetic pairs use two uniforms each.

### One seeded run {#example-run book=s-a-worked-example}

`default_rng(42)`, 10,000 uniforms:

```mermaid
xychart-beta
  title "Standard error, same 10,000 uniforms"
  x-axis "Method" ["Plain", "Antithetic", "Control"]
  y-axis "SE" 0 --> 0.005
  bar [0.00491, 0.00088, 0.00063]
```

Estimates: 1.71321, 1.71821, 1.71807. All cover $e - 1$.

> [!QUESTION] So which method should I use?
> The cheapest that fits: a control with a known mean if you have one, antithetic pairs if $h$ is monotone.

Note:
The run matches the exact calculation. The two variance-reduction methods give the accuracy of roughly 300,000 and 600,000 plain draws for the price of 10,000. In practice, use whatever structure you have. If a correlated quantity with known mean is available, it usually wins. If h is monotone, antithetic pairs cost nothing to add.

# Summary

What to keep.

Note:
Four ideas, a handful of formulas, and a choice of tool.

### Key ideas {#summary-ideas}

- A seeded generator gives reproducible uniforms
- Inverse transform and rejection turn uniforms into any target
- A Monte Carlo estimate is a sample mean: error $\sigma/\sqrt n$
- Variance reduction shrinks $\sigma$; it beats growing $n$
- Simulation audits coverage and size, with its own error bar

Note:
If the audience keeps one line, it is the third: a Monte Carlo estimate is a sample mean, so the large samples chapter tells you everything about its error. The rest are ways to get the draws and ways to make the mean less noisy. The last bullet is the one they will use at work most often.

### Formulas to remember {#summary-formulas}

$$\operatorname{SE} = \frac{\sigma}{\sqrt n}, \qquad n \ge \left(\frac{1.96\,\sigma}{\varepsilon}\right)^2$$

$$P(\text{accept}) = \frac1c, \qquad w(x) = \frac{f(x)}{g(x)}$$

- Antithetic: variance $\tfrac{\sigma^2}{2}(1+\rho)$ per pair
- Control: $b^* = -\operatorname{Cov}(h, C)/\operatorname{Var}(C)$, variance $\sigma^2(1-\rho^2)$
- Coverage error: $\sqrt{\hat p(1-\hat p)/R}$

Note:
These are the formulas the problems use. Point out that three of them are the same object: the standard error of a mean. The coverage error is that formula for a proportion, and the sample-size rule is that formula solved for n.

### Choosing a tool {#summary-guide}

Pick the sampler, then the variance reduction.

```mermaid
flowchart TD
  A{"Closed-form F⁻¹?"} -->|yes| B["Inverse transform"]
  A -->|no| C{"Envelope c·g ≥ f?"}
  C -->|yes| D["Acceptance–rejection"]
  C -->|no| E["MCMC: chapter 17a"]
  B --> F["Then: control, antithetic, or importance"]
  D --> F
```

Note:
Walk the tree. If you can invert the distribution function, do. If not, look for an envelope with a small c. If no envelope exists, as for a posterior in many dimensions known only up to a constant, you need Markov chain Monte Carlo, which the postgraduate chapter covers. Whatever the sampler, add variance reduction when the structure allows.

### What comes next {#next book=s-stepping-up}

- Every draw today ignored the one before it
- The next chapter: sequences where each step depends on the last
- Those Markov chains power Markov chain Monte Carlo
- There, the effective sample size replaces $n$ in $\sigma/\sqrt n$

Note:
Close by naming the limit of the talk. Independent draws need a target we can sample or envelope. When we can't, we build a Markov chain whose long-run distribution is the target. The next chapter studies Markov chains themselves, and the postgraduate chapter on Markov chain Monte Carlo puts them to work, with a central limit theorem for dependent draws.
