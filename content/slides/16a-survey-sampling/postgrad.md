---
title: Survey sampling, design-based
subtitle: What you can prove when the only randomness is the sampling design
notes: |
  The undergraduate tier derived a variance for each design in turn. Today we find the one theorem behind all of them, and we see where auxiliary information and models enter without becoming assumptions.
---

# Introduction

One estimator, one variance formula, every design.

Note:
This section states the question, recalls what we need, and lays out the route from the design as a probability space to nonresponse weighting.

### What can you prove without a model? {#hook}

- Population values $y_1, \dots, y_N$ are fixed constants
- You choose the sampling design, so you know its law exactly
- No superpopulation, no i.i.d. assumption, no likelihood
- Question: which estimators are unbiased, with what variance, for **every** possible list?

> [!KEY]
> Design-based inference is justified by the randomisation you performed, and by nothing else.

Note:
Frame the talk as a challenge. Most of statistics posits a model for the data and reasons inside it. Here we refuse. The values are whatever they are, and the only probability in the room is the one we created by drawing the sample. The surprise is how much survives: exact unbiasedness, exact variance formulas, and a clean way to use auxiliary data. The limits teach as much.

### What you already know {#already-know book=s-what-you-already-know}

- SRSWOR: $\operatorname{Var}(\bar y) = (1-f)S_U^2/n$
- Stratified: $\sum_h W_h^2(1-f_h)S_h^2/n_h$
- Ratio and regression estimators exploit a known auxiliary $x$
- The delta method linearises smooth functions of means
- Generalised least squares minimises $\sum_i (y_i - \mathbf{x}_i^\top\beta)^2/c_i$

Note:
These five facts are the undergraduate tier and two tools. The first two will reappear as one-line corollaries of a single theorem. The third becomes a special case of calibration. The delta method drives every approximate variance today, and generalised least squares supplies the working model for the GREG estimator.

### The road ahead {#roadmap}

The talk climbs from the design to estimators that use models without trusting them.

```mermaid
flowchart LR
  A["Design p(s)"] --> B["Horvitz–Thompson"]
  B --> C["PPS designs"]
  C --> D["GREG and calibration"]
  D --> E["Design effects, nonresponse"]
  E --> F["Where it breaks"]
```

Note:
We define a design and its inclusion probabilities, then prove the Horvitz–Thompson and Sen–Yates–Grundy theorems. Probability proportional to size follows from reading the variance formula. A four-unit example makes everything concrete. Then GREG and calibration bring in auxiliary data, design effects and nonresponse weights extend the algebra, and Basu's elephant shows the limits.

# The design as a probability space

Note:
This section makes the design the only source of probability and isolates the two families of numbers inference needs.

### A design is a law on subsets {#design book=s-the-design-as-the-probability-space}

$$\pi_i = \sum_{s \ni i}p(s), \qquad \pi_{ij} = \sum_{s \ni i,j}p(s)$$

- $U = \{1, \dots, N\}$, a design $p(\cdot)$ on subsets $s \subseteq U$
- $\mathbb{E}_p$ and $\operatorname{Var}_p$ average over samples only
- $\Delta_{ij} = \pi_{ij} - \pi_i\pi_j = \operatorname{Cov}_p(I_i, I_j)$

> [!QUESTION] Isn't the full design $p(s)$ needed?
> Not for linear estimators. Their mean needs only $\pi_i$ and their variance only $\pi_{ij}$.

Note:
The design can be a complicated object, a probability on every subset of a large list. But a linear estimator is a sum of indicator times constant, so its mean involves first moments of the indicators and its variance second moments. That is why survey statisticians talk about inclusion probabilities rather than designs. Write $\Delta_{ij}$ for the covariance of two indicators; on the diagonal it is $\pi_i(1-\pi_i)$.

### Two identities {#identities book=s-the-design-as-the-probability-space}

- Every design: $\sum_i \pi_i = \mathbb{E}_p[n(s)]$
- Fixed size $n$: $\sum_j \pi_{ij} = n\pi_i$
- So under fixed size, $\sum_j \Delta_{ij} = 0$ for every $i$

> [!TIP]
> The second identity checks any table of joint inclusion probabilities.

Note:
Both come from taking expectations of $\sum_i I_i = n(s)$, the second after multiplying by $I_i$. The third line is the step that powers the Sen–Yates–Grundy form of the variance, so flag it here. When the size is random, as in Poisson sampling, $\sum_j\Delta_{ij}$ is the covariance of $I_i$ with the sample size, and it need not vanish.

# The Horvitz–Thompson estimator

Note:
This section proves the central theorem, rewrites its variance for fixed-size designs, and shows what design-based theory alone can't decide.

### Weight by the inverse inclusion probability {#ht-theorem book=s-the-horvitz-thompson-estimator}

$$\hat T_{HT} = \sum_{i \in s}\frac{y_i}{\pi_i}, \qquad \operatorname{Var}_p(\hat T_{HT}) = \sum_i\sum_j\Delta_{ij}\check y_i\check y_j$$

- Condition: $\pi_i > 0$ for every unit
- Proof: linearity on $\sum_i I_i\check y_i$, with $\check y_i = y_i/\pi_i$
- No assumption on the $y_i$ at all

> [!QUESTION] What if some unit has $\pi_i = 0$?
> HT then targets the total over the reachable units, and no design argument reaches the rest.

Note:
State it as Horvitz and Thompson did in 1952. Each sampled unit stands for $1/\pi_i$ units of the population. Unbiasedness is linearity, because the indicators are the only random objects. The variance is the covariance expansion of the same sum. Stress the condition: a unit that can never be selected is invisible, which is exactly the frame undercoverage problem from the undergraduate tier, restated as a theorem's hypothesis.

### The Sen–Yates–Grundy form {#syg book=s-the-horvitz-thompson-estimator}

For a fixed-size design:

$$\operatorname{Var}_p(\hat T_{HT}) = -\frac{1}{2}\sum_{i \ne j}\Delta_{ij}(\check y_i - \check y_j)^2$$

- Expanding the square and using $\sum_j\Delta_{ij} = 0$ gives it
- Zero when $\pi_i \propto y_i$
- Estimator $\hat V_{SYG}$ weights each pair by $(\pi_i\pi_j - \pi_{ij})/\pi_{ij}$
- Unbiased if all $\pi_{ij} > 0$; nonnegative if $\pi_{ij} \le \pi_i\pi_j$

Note:
This form is the one to read. The variance is a weighted sum of squared differences of the expanded values $y_i/\pi_i$. If those are all equal, the variance is zero, and that is the design principle for the next section. The variance estimator divides each pair term by its chance of being observed together, which is the Horvitz–Thompson idea applied to pairs, and it needs every pair to have a positive chance.

### SRSWOR as a corollary {#srs-corollary book=s-the-horvitz-thompson-estimator}

- $\pi_i = n/N$, $\pi_{ij} = n(n-1)/[N(N-1)]$
- $-\Delta_{ij} = n(N-n)/[N^2(N-1)]$
- Use $\sum_{i \ne j}(y_i - y_j)^2 = 2N(N-1)S_U^2$

$$\operatorname{Var}_p(N\bar y) = N^2(1-f)\frac{S_U^2}{n}$$

Note:
This is homework three, and it is worth doing at the board. Every undergraduate formula is a corollary: compute the design's $\pi_{ij}$, plug into SYG, simplify. Stratified sampling follows the same way, with $\pi_{ij}$ equal to the product across strata. The general theorem replaces a catalogue of derivations with one computation of joint inclusion probabilities.

### No uniformly best estimator {#godambe book=s-the-horvitz-thompson-estimator}

**Godambe (1955), Basu (1971).** For any non-census design, no design-unbiased estimator of $T$ has uniformly minimum variance.

- For any $y^\ast$: $T^\ast + \sum_{i \in s}(y_i - y_i^\ast)/\pi_i$ is unbiased
- Its variance is zero at $y^\ast$
- A uniformly best estimator would need zero variance everywhere

> [!QUESTION] Then how do you choose an estimator?
> With information beyond the design: auxiliary variables, or a model. That is the rest of the talk.

Note:
This is the result that forced design-based theory to look outside itself. Any guess $y^\ast$ gives an unbiased estimator that is perfect if the guess is right. So nothing is best for every population. Godambe proved it inside the linear class, where unicluster designs such as systematic sampling are the exception. Horvitz–Thompson is admissible, but admissibility doesn't pick it. Auxiliary information decides which guess to centre on, and GREG is that idea made systematic.

# Probability proportional to size

Note:
This section turns the zero-variance condition into a design principle and works a four-unit example end to end.

### With replacement: Hansen–Hurwitz {#hansen-hurwitz book=s-sampling-with-probability-proportional-to-size}

Draw $n$ times independently with $p_i = x_i/T_x$.

$$\hat T_{HH} = \frac{1}{n}\sum_{k=1}^n\frac{y_{i_k}}{p_{i_k}}, \qquad \operatorname{Var}(\hat T_{HH}) = \frac{1}{n}\sum_i p_i\Bigl(\frac{y_i}{p_i} - T\Bigr)^2$$

- A mean of $n$ i.i.d. terms, so the variance estimator is the usual one
- Zero variance when $p_i \propto y_i$

Note:
With replacement, each draw is an independent unbiased estimate of $T$, namely $y/p$ for the unit drawn. Average them. The variance estimator is the sample variance of the $n$ expansions divided by $n$, which needs no joint probabilities. In homework two, three draws give expansions 1,200, 1,500, and 1,200, so the estimate is 1,300 beds with standard error 100.

### Without replacement: πps {#pips book=s-sampling-with-probability-proportional-to-size}

- Target $\pi_i = nx_i/T_x$, needing $nx_i \le T_x$
- Units that would exceed 1 go into a take-all stratum
- Many designs give these $\pi_i$; they differ in $\pi_{ij}$
- Sampford: tractable $\pi_{ij}$, SYG estimator nonnegative
- Systematic πps: simple, but some $\pi_{ij} = 0$
- Rao–Hartley–Cochran: avoids $\pi_{ij}$ altogether

> [!QUESTION] Why bother with without replacement?
> A repeat draw wastes a unit. Under Sampford's design HT beats Hansen–Hurwitz on the same $p_i$.

Note:
The first-order probabilities are fixed by the size measure, but the design still has freedom in its pairs, and that freedom decides whether you can estimate the variance and whether the estimate can go negative. Business surveys use πps designs with a take-all stratum for the very largest firms. Mention that choosing among πps designs is mostly about the second-order probabilities.

### Four units, enumerated {#toy-table book=s-a-small-design-you-can-enumerate}

$y = (11, 19, 32, 38)$, $T = 100$, $\pi = (0.2, 0.4, 0.6, 0.8)$, $n = 2$.

| Sample | $\{1,2\}$ | $\{1,3\}$ | $\{1,4\}$ | $\{2,3\}$ | $\{2,4\}$ | $\{3,4\}$ |
|---|---|---|---|---|---|---|
| $p(s)$ | 0.02 | 0.08 | 0.10 | 0.10 | 0.28 | 0.42 |
| $\hat T_{HT}$ | 102.5 | 108.3 | 102.5 | 100.8 | 95.0 | 100.8 |
| $\hat V_{SYG}$ | 168.8 | 1.4 | 33.8 | 47.6 | 0.0 | 4.9 |

Note:
The size measure is $x = (1, 2, 3, 4)$, so $\pi_i = 2x_i/10$. Check the identities from earlier: each row of pair probabilities sums to $\pi_i$; unit one appears in pairs with probability 0.02 plus 0.08 plus 0.10, which is 0.2. The HT estimates average to exactly 100. The SYG estimates average to the true variance, 13.67. Every $\pi_{ij}$ is below $\pi_i\pi_j$, so no estimate is negative.

### What matching π to y buys {#toy-chart book=s-a-small-design-you-can-enumerate}

```mermaid
xychart-beta
  title "Variance of the estimated total, n = 2"
  x-axis ["SRSWOR", "Hansen–Hurwitz", "HT, πps"]
  y-axis "Variance" 0 --> 650
  bar [600, 19.17, 13.67]
```

- Same population, same sample size
- $y$ is nearly proportional to $x$
- πps cuts the SRS variance by a factor of 44

Note:
Under SRSWOR with $n = 2$, the expansion estimator $N\bar y$ has variance 600. Hansen–Hurwitz with $p_i = x_i/10$ has 19.17, and HT under the πps design has 13.67. The gain comes entirely from making $y_i/\pi_i$ nearly constant. The small extra gain over Hansen–Hurwitz is the value of never drawing the same unit twice.

# Model-assisted estimation

Note:
This section brings in auxiliary totals through a working model, and shows the result stays design-valid even when the model is wrong.

### The GREG estimator {#greg book=s-model-assisted-estimation-and-calibration}

Working model $y_i = \mathbf{x}_i^\top\beta + \varepsilon_i$, $\operatorname{Var}(\varepsilon_i) \propto c_i$.

$$\hat T_{GREG} = \hat T_{HT} + (\mathbf{T}_x - \hat{\mathbf{T}}_{x,HT})^\top\hat{\mathbf{B}}$$

- $\hat{\mathbf{B}}$: design-weighted least squares with weights $1/(c_i\pi_i)$
- Corrects HT by how far the sample misses the known totals
- Weights satisfy $\sum_{i \in s}w_i\mathbf{x}_i = \mathbf{T}_x$

Note:
If the sample overrepresents large shops, the HT estimate of last year's turnover overshoots the known total, and GREG pulls this year's estimate down by the fitted slope times the miss. In the classwork example the sample's turnover expands to 5,000 against a known 4,800, the fitted ratio is 2, and the estimate drops from 10,000 to 9,600, with standard error falling from about 1,058 to 400.

### Why the model need not be true {#greg-av book=s-model-assisted-estimation-and-calibration}

For a fixed-size design, with $E_i = y_i - \mathbf{x}_i^\top\mathbf{B}$ and $\mathbf{B}$ the census fit:

$$\operatorname{AV}(\hat T_{GREG}) = -\frac{1}{2}\sum_{i \ne j}\Delta_{ij}\Bigl(\frac{E_i}{\pi_i} - \frac{E_j}{\pi_j}\Bigr)^2$$

- $\hat{\mathbf{B}} - \mathbf{B} = O_p(n^{-1/2})$ multiplies another $O_p(n^{-1/2})$
- Design-consistent for every population
- A good model shrinks $E_i$; a bad one costs precision, never validity

> [!QUESTION] What if the model is badly wrong?
> The estimator stays approximately unbiased. Its residuals are large, so it may be worse than HT, but its intervals remain honest.

Note:
This is the meaning of model-assisted. The model chooses weights; the design carries the inference. Linearisation shows GREG behaves like HT applied to the population residuals, because the error in the estimated coefficient multiplies the error in the auxiliary total, a product of two small terms. Contrast this with model-based prediction, where a wrong model biases the answer.

### Calibration {#calibration book=s-model-assisted-estimation-and-calibration}

**Deville and Särndal (1992).** Minimise $\sum_{i \in s}c_i(w_i - d_i)^2/d_i$ subject to $\sum_s w_i\mathbf{x}_i = \mathbf{T}_x$.

- Solution: $w_i = d_i(1 + \mathbf{x}_i^\top\boldsymbol\lambda/c_i)$
- The weights are the GREG weights
- Other distances, such as raking, are asymptotically equivalent
- Raking can keep weights positive

> [!TIP]
> Ratio estimator: scalar $x$, $c_i = x_i$. Post-stratification: group indicators.

Note:
Calibration reverses the story: start from the design weights and move them as little as possible so that they reproduce known totals. With the chi-square distance the answer is exactly GREG, which a Lagrange multiplier shows in three lines. Statistical agencies prefer the calibration view because one set of weights serves every variable in the survey, and every published table then agrees with the census margins.

# Weights in practice

Note:
This section uses the same algebra to measure the cost of a design and to correct for units that don't respond.

### Design effects {#deff book=s-design-effects-and-nonresponse-weighting}

$$\text{deff} = \frac{\operatorname{Var}_p(\hat\theta)}{\operatorname{Var}_{\text{srs}}(\hat\theta)}, \qquad n_{\text{eff}} = \frac{n}{\text{deff}}$$

- Clustering: about $1 + (\bar M - 1)\rho$
- Unequal weights unrelated to $y$: $1 + \text{CV}_w^2$
- 400, 300, 200, 100 units at weights 1, 2, 4, 8: deff 1.657, $n_{\text{eff}} \approx 604$

> [!WARNING]
> Kish's weighting factor assumes weights unrelated to $y$. Under πps it overstates the loss.

Note:
The design effect is the variance multiplier relative to SRS of the same size. Kish's two approximations cover the common cases. The weighting example is homework four: weights summing to 2,600 with squares summing to 11,200 give 1.657. But the four-unit example showed unequal weights can help enormously when they track $y$, so never apply the weighting formula to a πps design.

### Nonresponse as a second phase {#nonresponse book=s-design-effects-and-nonresponse-weighting}

- Unit $i$ responds with propensity $\phi_i > 0$
- Known $\phi_i$: $\sum_{\text{resp}} y_i/(\pi_i\phi_i)$ is unbiased
- Estimate $\phi$ within weighting classes, or by logistic regression on $\mathbf{x}$
- Unremoved bias $\approx \operatorname{Cov}_U(\phi_i, y_i)/\bar\phi$

> [!QUESTION] When does the adjustment fully work?
> When response is unrelated to $y$ within the classes, a missing-at-random assumption no design can guarantee.

Note:
Treat response as a second sampling phase whose probabilities you must estimate. If you knew them, Horvitz–Thompson with $\pi_i\phi_i$ would be exactly unbiased. In practice you estimate them by class response rates, which works if response is unrelated to the outcome inside each class. In the practice problem with two equal halves responding at 0.8 and 0.4, the respondent mean is biased by minus 1.67, exactly the covariance formula, and class weighting removes it.

# Where it breaks

Note:
This section collects the conditions people forget, starting with the most famous counterexample in the field.

### Basu's elephants {#basu book=s-where-the-conditions-bite}

- 50 elephants; Sambo, typical, gets $\pi = 99/100$; each other gets $1/4{,}900$
- Draw one and weigh it
- Sambo drawn: $\hat T_{HT} = (100/99)y_{\text{Sambo}}$
- Jumbo drawn: $\hat T_{HT} = 4{,}900\,y_{\text{Jumbo}}$
- Exactly unbiased, useless either way

> [!KEY]
> HT is efficient only when $\pi_i$ tracks $y_i$. Otherwise prefer the Hájek ratio $\sum_s(y_i/\pi_i)/\sum_s(1/\pi_i)$.

Note:
Tell the story as Basu did in 1971. The owner wants to weigh one elephant and multiply by fifty, but the statistician insists on a design and on HT. The estimate is either the weight of about one elephant or about 150 times the herd. Unbiasedness averages over samples you didn't draw. The Hájek ratio, which divides by the estimated population size, gives fifty times the weighed elephant, and that is what the owner wanted.

### Other conditions people forget {#other-conditions book=s-where-the-conditions-bite}

- **$\pi_{ij} > 0$:** systematic samples have many zeros, so no unbiased variance estimator
- **$\pi_{ij} \le \pi_i\pi_j$:** otherwise SYG estimates can be negative
- **Asymptotics:** need nested populations, $N - n \to \infty$, and a Lindeberg-type condition (Hájek, 1960)
- **Informative nonresponse:** no weighting removes it

Note:
Each line is a hypothesis of a theorem we used. The first two concern the variance estimator, not the estimator. The third is the quiet one: a finite population has no limit, so every normal approximation imagines a sequence of growing populations, and a few enormous units, as in business surveys, can break the Lindeberg condition. The last is the boundary of design-based inference: the guarantee covers the selection you controlled, not the response you didn't.

# Summary

Note:
This section gathers the results, a guide for choosing an estimator, and where the thread goes next.

### What to remember {#summary-ideas}

- Inference needs only $\pi_i$ and $\pi_{ij}$
- HT is unbiased iff every $\pi_i > 0$; SYG gives the fixed-size variance
- Make $\pi_i \propto$ a size measure that tracks $y$
- GREG: model-assisted, calibrated, design-consistent
- Nonresponse weighting rests on a missing-at-random assumption

Note:
Five lines. The design enters only through its inclusion probabilities. One theorem gives every unbiased estimator and variance you need. The SYG form tells you how to design: make the expanded values nearly constant. GREG uses models without trusting them. And the last line marks where the design's guarantee ends.

### Choosing an estimator {#summary-guide}

The choice follows from what you know beyond the design.

```mermaid
flowchart TD
  A["Size measure tracking y?"] -->|yes| B["πps design, HT estimator"]
  A -->|no| C["Hájek or SRS-type estimator"]
  B --> D["Auxiliary totals known?"]
  C --> D
  D -->|yes| E["GREG or calibrated weights"]
  D -->|no| F["Keep HT or Hájek"]
  E --> G["Adjust weights for nonresponse"]
  F --> G
```

Note:
Use this as the decision guide. Size measures go into the design. Auxiliary totals go into the weights. Nonresponse goes into a final adjustment, with its assumption stated. The four-unit example and the shop calibration example are the two worked cases to point back to.

### What comes next {#next book=s-stepping-up}

- Research on this thread: inference without a design
- Online panels and scraped data have unknown $\pi_i$
- Meng's data defect: a huge biased sample can carry the information of a tiny random one
- Importance weights in model evaluation are inclusion probabilities by another name

> [!QUESTION] Is a design-based interval a probability statement about $T$?
> No. Its coverage is a property of the drawing procedure, which is the opening of the Bayesian account.

Note:
Close on two threads. In research, the frontier is inference when there is no design to lean on, which the research tier of the first chapter takes up through Meng's decomposition. In the book, a design-based interval is the cleanest frequentist statement there is, because its randomness is literally the draw. The next chapter asks what changes when the parameter itself gets a distribution.
