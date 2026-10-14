---
title: Extremes and heavy tails
subtitle: Limit laws for the largest values, and what heavy tails do to averages
notes: |
  The central limit theorem told us what a sum looks like. Today we ask the same question of the maximum, and find a limit law that lets us extrapolate past the largest value we have seen.
---

# Introduction

The worst case has its own limit theorem.

Note:
This section states the question, recalls the tools we build on, and lays out the route from the distribution of a maximum to the Hill estimator.

### The sea wall question {#hook}

- Fifty years of tide records, a wall that must last a hundred
- An insurer's one claim that wipes out a year of premiums
- A bank's loss exceeded on one day in a hundred
- Each asks for a value **at or beyond the edge of the data**

> [!KEY]
> To extrapolate into a tail you need a model for the tail itself, and a reason to believe it.

Note:
Start with the engineer. The average tide is irrelevant; the largest tide in a century decides whether the wall holds. A normal model fitted to all the data spends its effort on the bulk, and an empirical quantile cannot see past the sample maximum. The reason to trust a tail model will come from a limit theorem, in the same way the central limit theorem justified the normal model for means.

### What you already know {#already-know book=s-what-you-already-know}

- Convergence in distribution, Slutsky, and the delta method
- MLE is asymptotically normal when, among other things, the support does not depend on $\theta$
- $\mathbb{E}[X^r] = \int_0^\infty r x^{r-1} P(X > x)\,dx$ for $X \ge 0$
- Infinite variance gives a stable limit with scaling $n^{1/\alpha}$
- Order statistics $X_{(1)} \le \dots \le X_{(n)}$

Note:
Stress the second bullet. The GEV likelihood breaks exactly that regularity condition, and we will see what survives. The third bullet is the tool for every moment calculation today. The fourth comes from the Large samples chapter, and we will connect it to the tail index at the end of the talk.

### The road ahead {#roadmap}

The talk moves from a limit law to the estimators built on it.

```mermaid
flowchart LR
  A["Limit laws for maxima"] --> B["Block maxima and return levels"]
  B --> C["Peaks over threshold"]
  C --> D["Heavy tails and the Hill estimator"]
  D --> E["Summary"]
```

Note:
We derive the possible limits of a normalised maximum and unify them as the GEV. We fit the GEV to block maxima and read off return levels. We then use every large observation through the generalised Pareto distribution. Finally we measure tail weight directly with the Hill estimator and see what heavy tails do to the sample mean.

# Limit laws for maxima

Note:
This section asks which distributions a normalised maximum can approach, and answers with the Fisher–Tippett–Gnedenko theorem.

## The distribution of the maximum

### The raw maximum is degenerate {#max-cdf book=s-the-distribution-of-the-maximum}

$$P(M_n \le x) = F(x)^n \to 0 \quad \text{for } x < x_F$$

- So normalise, as for the mean: seek $a_n > 0$ and $b_n$ with

$$F(a_n x + b_n)^n \to G(x), \quad \text{equivalently } n\bar F(a_n x + b_n) \to -\log G(x)$$

- The expected number of exceedances must settle

Note:
The first line is independence: every observation must be at most x. Below the upper endpoint the probability vanishes, so the maximum drifts to the endpoint. Taking logs and using log(1 − t) ≈ −t turns the condition into a statement about the expected count of exceedances of a moving level. That reformulation is the engine of every example and of the threshold theory later.

### Three examples, three limits {#three-examples book=s-the-distribution-of-the-maximum}

The following table shows the normalisation and the limit for three familiar laws.

| $F$ | $a_n$ | $b_n$ | Limit $G(x)$ |
|---|---|---|---|
| Exponential(1) | $1$ | $\log n$ | $\exp(-e^{-x})$ |
| Pareto, $\bar F = x^{-\alpha}$ | $n^{1/\alpha}$ | $0$ | $\exp(-x^{-\alpha})$, $x > 0$ |
| Uniform$(0,1)$ | $1/n$ | $1$ | $e^{x}$, $x < 0$ |

> [!QUESTION] Is that convergence fast?
> For the exponential, yes: with $n = 100$, $P(M_n > 7)$ is $0.0872$ exactly and by the limit.

Note:
Each row is one line of algebra: plug in, get (1 + c/n) to the n, take the limit. The three limits look different: one has full support, one lives on the positive half-line with a power tail, one lives below an endpoint. The exponential number comes from classwork: the exact and Gumbel answers agree to four decimals.

## Fisher–Tippett–Gnedenko

### Only one family can appear {#ftg book=s-the-fisher-tippett-gnedenko-theorem}

If $(M_n - b_n)/a_n \xrightarrow{d} G$, non-degenerate, then $G$ is GEV:

$$G(z) = \exp\left\{-\left[1 + \xi\,\frac{z - \mu}{\sigma}\right]_+^{-1/\xi}\right\}$$

- $\xi > 0$: Fréchet, power tail
- $\xi = 0$: Gumbel, $\exp\{-e^{-(z-\mu)/\sigma}\}$
- $\xi < 0$: reversed Weibull, endpoint $\mu - \sigma/\xi$

Note:
This is the central limit theorem for maxima. Whatever F is, if any linear normalisation produces a limit, the limit lies in this three-parameter family. The three examples have shape zero, one over alpha, and minus one. Having one continuous family matters in practice: you can estimate ξ instead of deciding the type in advance.

### Why max-stability forces the GEV {#max-stable book=s-the-fisher-tippett-gnedenko-theorem}

- **Convergence to types**: two normalisations of one sequence give limits differing only by location and scale
- $M_{nk}$ has distribution function $(F^n)^k$, which converges to both $G$ and $G^k$
- So $G^k(A_k x + B_k) = G(x)$ for every $k$: **max-stable**
- The only non-degenerate solutions are the GEV laws

> [!QUESTION] Can you see max-stability concretely?
> For the Gumbel, $G^k(x + \log k) = \exp(-k e^{-x - \log k}) = G(x)$.

Note:
The proof is one idea. The maximum of nk observations is the maximum of k independent block maxima. Normalising it as a size-nk maximum gives G; normalising it as k blocks gives G to the k. Convergence to types says these must agree up to location and scale. Solving the resulting functional equation is the technical part, in Coles section 3.1 or de Haan and Ferreira Theorem 1.1.3.

### Domains of attraction {#domains book=s-domains-of-attraction}

The tail decides the shape.

| Shape | Condition on the tail | Examples |
|---|---|---|
| $\xi > 0$ | $\bar F$ regularly varying, index $-1/\xi$ | Pareto, $t_\nu$, Cauchy |
| $\xi = 0$ | $\bar F(t + x f(t))/\bar F(t) \to e^{-x}$ | normal, exponential, gamma, lognormal |
| $\xi < 0$ | $x_F < \infty$, power behaviour at $x_F$ | uniform, beta |

> [!QUESTION] The lognormal has a heavy tail. Why is it Gumbel?
> Its tail beats every exponential but is not a power law, so it is not regularly varying.

Note:
For the Student t, the shape is one over the degrees of freedom, so t with 3 degrees of freedom gives one third. Not every distribution has a limit: a discrete law needs P(X = x) over P(X ≥ x) to vanish, and the Poisson and geometric fail it. Their maxima keep oscillating on the integer grid.

# Fitting block maxima

Note:
This section turns the theorem into a model: fit the GEV to block maxima by maximum likelihood, and read off return levels.

### The GEV likelihood and its regularity {#gev-mle book=s-block-maxima-and-maximum-likelihood}

With $t_i = 1 + \xi(z_i - \mu)/\sigma > 0$:

$$\ell = -m\log\sigma - \left(1 + \tfrac{1}{\xi}\right)\sum_i \log t_i - \sum_i t_i^{-1/\xi}$$

- Support moves with the parameters
- $\xi > -1/2$: usual asymptotics (Smith, 1985)
- $-1 < \xi < -1/2$: exists, non-standard rate
- $\xi < -1$: likelihood unbounded

> [!QUESTION] Does the irregular region matter in practice?
> Rarely. Environmental and financial data usually give $\xi > -1/2$.

Note:
Block maxima means splitting the series into years, say, and keeping each year's largest value. The constraint that every t_i is positive ties the support to the parameters, which is exactly the regularity condition from the recall slide. Smith's three regimes tell you when to trust the usual standard errors. Most applied fits land comfortably in the regular region.

### Choosing the block size {#block-size book=s-block-maxima-and-maximum-likelihood}

The first bias-variance trade-off of the chapter.

```mermaid
flowchart LR
  L["Long blocks"] --> L1["GEV accurate"]
  L --> L2["Few maxima, high variance"]
  S["Short blocks"] --> S1["Many maxima"]
  S --> S2["Poorer approximation, bias"]
```

Note:
The theorem is asymptotic in the block size, so long blocks make the GEV a good description of each maximum. But sixty years of data give sixty annual maxima, and halving the block size doubles the sample at the price of bias. Annual blocks are the usual default because they also remove seasonality. The same trade-off returns for the threshold and for the Hill estimator's k.

### Return levels {#return-levels book=s-return-levels-and-return-periods}

$z_p$ is exceeded by a block maximum with probability $p$; $T = 1/p$ is its return period. With $y_p = -\log(1 - p)$:

$$z_p = \mu - \frac{\sigma}{\xi}\left(1 - y_p^{-\xi}\right), \qquad z_p = \mu - \sigma\log y_p \ \ (\xi = 0)$$

> [!QUESTION] Does a 100-year flood happen once a century?
> No. Over 50 years, $P(\text{at least one}) = 1 - 0.99^{50} \approx 0.395$.

Note:
The formula is the GEV inverted at 1 − p. Spend time on the question: a return period is a reciprocal annual probability, not a schedule. A structure with a fifty-year life faces roughly a forty per cent chance of meeting its hundred-year event. That framing is what an engineer or regulator needs to hear.

### Worked example: rainfall {#rainfall book=s-return-levels-and-return-periods}

$\hat\mu = 40$, $\hat\sigma = 10$, $\hat\xi = 0.1$ mm. At $T = 100$: GEV $98.4$ mm, Gumbel $86.0$ mm.

```mermaid
xychart-beta
  title "Return level (mm) against return period (years)"
  x-axis "T" [2, 5, 10, 20, 50, 100, 200, 500, 1000]
  y-axis "z" 40 --> 145
  line [43.7, 56.2, 65.2, 74.6, 87.7, 98.4, 109.8, 126.1, 139.5]
  line [43.7, 55.0, 62.5, 69.7, 79.0, 86.0, 93.0, 102.1, 109.1]
```

Note:
The upper line is the GEV with ξ equal to 0.1, the lower the Gumbel with the same μ and σ. For T = 100, y_p is 0.01005 and y_p to the minus 0.1 is 1.584, so the level is 40 plus 100 times 0.584, giving 98.4. The Gumbel gives 40 plus 10 times 4.600, giving 86.0. At a thousand years the gap is 139.5 against 109.1. A shape the data barely distinguish from zero moves long return levels by tens of millimetres.

### Intervals for return levels {#profile book=s-return-levels-and-return-periods}

- Delta method: symmetric interval from the inverse information
- The likelihood for a long return level is **skewed**
- Profile likelihood: write $\mu$ in terms of $z_p$, maximise over $(\sigma, \xi)$
- The profile interval is longer on the upper side

> [!TIP]
> Report the profile interval for any return period longer than the record.

Note:
Coles recommends the profile interval. The reason is visible on the previous chart: uncertainty about ξ fans out at long return periods, and it fans upward more than downward. A symmetric delta-method interval understates the upper risk, which is the side a designer cares about.

# Peaks over threshold

Note:
Block maxima throw away every large value that is not a block's largest. This section keeps them all.

### The Pickands–Balkema–de Haan theorem {#pbdh book=s-peaks-over-threshold-and-the-generalised-pareto-distribution}

$F$ is in the domain of attraction of the GEV with shape $\xi$ if and only if excesses over $u$ approach

$$H_{\xi,\sigma}(y) = 1 - \left(1 + \frac{\xi y}{\sigma}\right)_+^{-1/\xi}$$

uniformly as $u \to x_F$, for some scale $\sigma(u)$.

- The generalised Pareto distribution shares the GEV's $\xi$

Note:
The link is the exceedance-count condition from the start of the talk. Its ratio at two levels is a conditional tail probability, and that ratio converges to the GPD survival function. So one shape parameter governs both maxima and exceedances, and estimates from the two methods should agree.

### Threshold stability and return levels {#threshold-stable book=s-peaks-over-threshold-and-the-generalised-pareto-distribution}

- GPD above $u$ implies GPD above $v > u$, same $\xi$, scale $\sigma_u + \xi(v - u)$
- With $\zeta_u = P(X > u)$, the level exceeded once in $m$ observations:

$$x_m = u + \frac{\sigma_u}{\xi}\left[(m\,\zeta_u)^{\xi} - 1\right]$$

> [!QUESTION] Why not always use the lowest threshold?
> Below the point where the GPD holds, the body of the distribution biases the fit.

Note:
Threshold stability is what makes the method self-consistent: raising the threshold changes only the scale, linearly, and leaves the shape alone. The return-level formula solves ζ_u times the GPD survival function equal to one over m. For daily data, m is 365 times the number of years.

### The mean residual life plot {#mrl book=s-choosing-the-threshold}

$$e(v) = \mathbb{E}[X - v \mid X > v] = \frac{\sigma_u + \xi(v - u)}{1 - \xi}, \quad \xi < 1$$

```mermaid
xychart-beta
  title "Mean excess for a GPD with ξ = 0.2 and σ = 8 above u = 20"
  x-axis "v" [20, 30, 40, 50]
  y-axis "e(v)" 0 --> 20
  line [10, 12.5, 15, 17.5]
```

Note:
Above a valid threshold the mean excess is linear in v with slope ξ over 1 − ξ. Here slope 0.25 means ξ equals 0.2, and the value 10 at v = 20 means σ equals 8. In practice you plot the sample mean excess with a confidence band and choose the lowest u above which the plot is linear. A companion plot checks that the fitted ξ stays constant across thresholds.

# Heavy tails and the Hill estimator

Note:
When ξ is positive the tail is a power law. This section measures its exponent directly and asks what it does to averages.

### Regular variation {#regular-variation book=s-regular-variation-and-heavy-tails}

- $L$ slowly varying: $L(tx)/L(t) \to 1$ for every $x > 0$
- $\bar F(x) = x^{-\alpha}L(x)$: tail index $\alpha$, and $\xi = 1/\alpha$
- Potter: $x^{-\varepsilon} \le L(x) \le x^{\varepsilon}$ for large $x$
- So $\mathbb{E}[X^r] < \infty$ for $r < \alpha$, and $= \infty$ for $r > \alpha$

> [!QUESTION] What about $r = \alpha$ exactly?
> It depends on $L$: $L = 1$ gives infinity, $L = (\log x)^{-2}$ gives a finite moment.

Note:
Slowly varying functions are things like constants and powers of logs: they are negligible against any power. Potter's bounds make that precise, and plugging them into the moment integral gives the moment rule. A Student t with 3 degrees of freedom has α equal to 3, so its variance is finite and its third moment is not.

### The Hill estimator {#hill book=s-the-hill-estimator}

With $\gamma = 1/\alpha$ and the $k$ largest order statistics:

$$\hat\gamma_k = \frac{1}{k}\sum_{i=1}^{k} \log X_{(n-i+1)} - \log X_{(n-k)}$$

- Exact Pareto: log-excesses are i.i.d. exponential with mean $\gamma$ (Rényi)
- So $\hat\gamma_k$ is the MLE, unbiased, variance $\gamma^2/k$

Note:
Take logs and the Pareto tail becomes an exponential tail with mean γ. The memoryless property says the excesses over the (k+1)th largest are i.i.d. exponentials, so their average is the natural estimator. For an exact Pareto tail everything is exact. The trouble starts when the tail is only approximately Pareto.

### Consistency and the limit law {#hill-theorem book=s-the-hill-estimator}

- If $\bar F$ is regularly varying, $k \to \infty$, $k/n \to 0$: $\hat\gamma_k \xrightarrow{p} \gamma$ (Mason, 1982)
- Second-order condition with $\rho < 0$ and $\sqrt k A(n/k) \to \lambda$:

$$\sqrt k(\hat\gamma_k - \gamma) \xrightarrow{d} N\!\left(\frac{\lambda}{1-\rho},\ \gamma^2\right)$$

- Optimal $k$ of order $n^{-2\rho/(1-2\rho)}$

> [!QUESTION] Why not take $k$ as large as possible?
> Larger $k$ reaches into the body, where $L$ is far from constant, so bias grows.

Note:
k must grow so the variance vanishes, but k over n must shrink so you stay in the tail. The second-order parameter ρ measures how fast the tail approaches its Pareto form. The bias term λ over 1 − ρ is the price of a k that grows too fast. Balancing squared bias against γ squared over k gives the optimal order of k.

### The trade-off in a simulation {#hill-sim book=s-the-hill-estimator}

$|X|$ with $X \sim t_3$, so $\gamma = 1/3$; $n = 2000$, 2000 replicates. Upper line: bias. Lower line: standard deviation.

```mermaid
xychart-beta
  title "Hill estimator: bias and standard deviation against k"
  x-axis "k" [10, 50, 100, 200, 400, 800]
  y-axis "value" 0 --> 0.3
  line [0.008, 0.026, 0.044, 0.074, 0.136, 0.283]
  line [0.108, 0.048, 0.036, 0.026, 0.021, 0.019]
```

Note:
The rising line is the bias and the falling line the standard deviation; they cross between 50 and 100. The root mean squared error is smallest there, about 0.055. At k = 800 the bias is 0.283, nearly the size of γ itself. In practice you do not know the truth, so you plot the estimate against k, the Hill plot, and look for a stable region.

### Worked example: daily losses {#hill-example book=s-the-hill-estimator}

- 9th largest loss: $10$
- 8 largest: $10.6, 11.4, 12.3, 13.9, 15.8, 19.2, 26.5, 41.0$
- $\sum \log(X/10) = 4.221$, so $\hat\gamma_8 = 0.528$ and $\hat\alpha = 1.90$
- Standard error $\hat\gamma/\sqrt 8 = 0.187$
- Plausible $\alpha$: from about 1 to 6

> [!WARNING]
> A point estimate below 2 suggests infinite variance; eight exceedances cannot establish it.

Note:
Walk through the arithmetic: divide each value by the threshold 10, take logs, add them up to 4.221, and divide by 8. The reciprocal is 1.90. An approximate 95% interval for γ is 0.528 plus or minus 0.366, from 0.16 to 0.89, which maps to α between about 1.1 and 6.2. The honest summary is that the tail is heavy and its exponent is poorly known.

### Heavy tails and the sample mean {#sample-mean book=s-heavy-tails-and-the-sample-mean}

The tail index decides the fate of $\bar X$.

| Tail index | Mean, variance | Behaviour of $\bar X$ |
|---|---|---|
| $\alpha > 2$ | both finite | $\sqrt n$ CLT |
| $1 < \alpha < 2$ | mean only | error $\asymp n^{1/\alpha - 1}$, stable limit |
| $\alpha < 1$ | neither | $\bar X \to \infty$ for $X \ge 0$ |

> [!QUESTION] How bad is $\alpha = 1.5$?
> The error shrinks like $n^{-1/3}$: ten times the accuracy costs a thousand times the data.

Note:
This connects the chapter back to Expectation and moments and Large samples. The middle row is common in finance and network traffic. A confidence interval built from S squared over n is wrong there twice over: the limit is not normal, and S squared does not converge. For α below 1, a single observation carries a fixed share of the total.

### The single big jump {#big-jump book=s-heavy-tails-and-the-sample-mean}

$$P(S_n > x) \sim n\bar F(x) \sim P(M_n > x), \qquad x \to \infty$$

- A large sum happens through **one** large term
- For a light tail, a large sum needs many moderately large terms
- So once the tail is heavy, extremes and averages cannot be studied apart

Note:
For two Pareto variables you can prove this in a few lines: the maximum gives the lower bound, and splitting on whether one term exceeds (1 − δ)x gives the upper bound. Insurers know this as the principle that a bad year is caused by one catastrophic claim, not by many ordinary ones. It is also why the heavy-tail theory in this section and the extreme-value theory before it are one subject.

# Where the conditions bite

Note:
Every result today rests on conditions that fail in real data. This section names four failures and what to do about each.

### Slow convergence and dependence {#bite-gumbel-dependence book=s-where-the-conditions-bite}

- Normal maxima reach the Gumbel at rate $1/\log n$
- Annual maxima of daily normals: $b_{365} = 2.777$, skewness $0.74$ against $1.14$, fitted $\hat\xi \approx -0.08$
- Stationary series: $P(M_n \le u_n) \approx F(u_n)^{n\theta}$, extremal index $\theta \in (0, 1]$
- Block maxima still GEV; exceedances must be declustered
- A trend makes a return period ill defined unless $\mu$ depends on time

Note:
The first two bullets argue for fitting the full GEV rather than forcing a Gumbel: the shape parameter absorbs the slow convergence. The extremal index measures clustering; θ equal to one half means extremes arrive in pairs on average. Climate change is the live example of the last bullet: a hundred-year level computed from the past may not describe the next hundred years.

### Hill horror and the boundary case {#bite-hill-boundary book=s-where-the-conditions-bite}

- $\bar F(x) = e/(x\log x)$, $x \ge e$: $\alpha = 1$, but $1/\log x$ biases every practical $k$
- The Hill plot never settles: a **Hill horror plot**
- Symmetric $X$ with $P(|X| > x) = x^{-2}$: infinite variance, yet

$$\frac{S_n}{\sqrt{n\log n}} \xrightarrow{d} N(0, 1)$$

> [!QUESTION] So infinite variance does not always kill normality?
> Right. At $\alpha = 2$ the truncated second moment $2\log x$ is slowly varying, which keeps the normal limit.

Note:
Embrechts, Klüppelberg, and Mikosch coined the name Hill horror plot for exactly this tail. The slowly varying factor is far from constant at every scale you can observe, so no range of k is free of bias. The second example is a reminder that the tail index, not the bare fact of infinite variance, decides the limit; α equal to 2 is the boundary that stays normal at a larger scale.

# Summary

Note:
We close with the key ideas, the formulas, a guide to the method, and where the subject goes next.

### Key ideas {#key-ideas}

- Normalised maxima can only converge to a GEV, by max-stability
- One shape $\xi$ governs both block maxima (GEV) and exceedances (GPD)
- Return levels extrapolate; profile likelihood gives honest intervals
- $\xi = 1/\alpha > 0$ means a power tail; moments exist only below $\alpha$
- Hill's $k$, the threshold, and the block size are all bias-variance choices

Note:
The last line is the habit to take away. Every extreme-value method asks you to decide how far into the data to trust an asymptotic tail model, and every choice trades bias from the body against variance from too few extremes. Report the choice and show the diagnostic plot that justified it.

### Formulas to remember {#formulas-recap}

The following table collects the formulas from the talk.

| Object | Formula |
|---|---|
| GEV | $\exp\{-[1 + \xi(z-\mu)/\sigma]_+^{-1/\xi}\}$ |
| Return level | $\mu - (\sigma/\xi)(1 - y_p^{-\xi})$ |
| GPD | $1 - (1 + \xi y/\sigma)_+^{-1/\xi}$ |
| Mean excess | $(\sigma_u + \xi(v-u))/(1-\xi)$ |
| Hill | $k^{-1}\sum_{i \le k}\log X_{(n-i+1)} - \log X_{(n-k)}$ |

Note:
Five formulas cover the chapter. The return level is the GEV inverted. The mean excess is the GPD's mean after threshold stability. The Hill estimator is the GPD likelihood specialised to a pure power tail. When you report any of them, give the threshold or block size alongside.

### Which method, when {#which-when}

A guide to analysing the tail of a dataset.

```mermaid
flowchart TD
  D["Data with a tail question"] --> B{"Natural blocks, long record?"}
  B -->|yes| G["Fit GEV to block maxima"]
  B -->|no| P["Choose u by mean residual life plot"]
  P --> Q["Fit GPD to excesses"]
  G --> R["Return levels with profile intervals"]
  Q --> R
  Q --> H{"Is ξ well above 0?"}
  H -->|yes| HL["Cross-check with a Hill plot"]
```

Note:
Annual maxima are the natural choice for long environmental records. Peaks over threshold uses more data and suits financial or insurance series with short histories. Either route ends with return levels and profile intervals. When the shape is well above zero, a Hill plot gives an independent check on the tail index, provided you remember its bias.

### What's next {#whats-next book=s-stepping-up}

- Point processes: exceedances as a Poisson process, one likelihood for both methods
- Multivariate extremes: do wave height and surge peak together?
- Max-stable processes for spatial extremes
- The next chapter, **Statistics inside language models**: where classical ideas went once machines did the estimating

Note:
This chapter has no research tier, but the subject goes on. The point-process view unifies everything today. Multivariate and spatial extremes ask about joint tails, which matter for flood defences that fail when several things go wrong together. The last chapter of the book asks where all of these classical ideas live inside modern machine learning, including heavy-tailed gradient noise.
