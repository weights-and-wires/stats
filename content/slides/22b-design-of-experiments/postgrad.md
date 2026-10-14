---
title: Design of experiments as linear models
subtitle: Information matrices, confounding, fractions, strata, and optimality
notes: |
  The undergraduate recipes break when blocks are small, runs are expensive, or a factor is hard to change. Today we write every design as one linear model and make each of those problems a choice about one matrix.
---

# Introduction

One matrix replaces a shelf of recipes.

Note:
This section names the three situations where the classical recipes fail, recalls the linear-model facts we need, and lays out the route.

### Where the recipes break {#hook}

- Blocks of 3 plots, but 7 treatments to compare
- Six factors at two levels: 64 runs you can't afford
- An oven whose temperature takes a day to change
- A response you want to maximise rather than compare

> [!KEY]
> Each problem becomes a choice about the design's information matrix.

Note:
Every bullet is a real constraint from industry or agriculture. Complete blocks need block size equal to the number of treatments, full factorials grow as two to the k, and complete randomisation assumes every factor is cheap to reset. The undergraduate recipes assume all of that. The linear-model view doesn't, and it also tells you how to search for the best settings and the best design.

### What you already know {#already-know book=s-what-you-already-know}

- Cochran's theorem: orthogonal projections give independent chi-square sums of squares
- $\boldsymbol\ell^\top\boldsymbol\beta$ is estimable iff $\boldsymbol\ell$ lies in the row space of $X$
- RBD and Latin square analyses, missing plots, Yates' algorithm
- In a mixed model, expected mean squares pick the F denominator

Note:
Four facts carry the talk. Cochran's theorem gives every F test today, applied stratum by stratum. The estimability criterion decides which treatment contrasts an incomplete design can see. The undergraduate designs are special cases we recover. Expected mean squares return for split plots, where the denominator is the whole point.

### The road ahead {#roadmap}

The talk moves from the model to the best design.

```mermaid
flowchart LR
  M["Design as linear model"] --> B["Incomplete blocks"]
  B --> C["Confounding and fractions"]
  C --> S["Split plots"]
  S --> R["Response surfaces"]
  R --> O["Optimal design"]
  O --> W["Where it bites"]
```

Note:
We derive the information matrix for treatments after blocks. BIBDs are the case where that matrix is as symmetric as possible. Confounding and fractions trade effects for runs. Split plots introduce a second error. Response surfaces search for an optimum. Optimal design asks which design maximises information, and we end with the conditions people forget.

# Designs and their information

Note:
This section derives the information matrix for treatments, states when contrasts are estimable, and specialises to balanced incomplete blocks.

### The model and its information matrix {#c-matrix book=s-designs-as-linear-models}

$$\mathbf y = \mu\mathbf 1 + X\boldsymbol\tau + Z\boldsymbol\beta + \boldsymbol\varepsilon$$

$$C = R - NK^{-1}N^\top, \qquad \mathbf Q = \mathbf T - NK^{-1}\mathbf B$$

- Eliminate blocks: reduced normal equations $C\hat{\boldsymbol\tau} = \mathbf Q$
- $R = \operatorname{diag}(r_i)$, $K = \operatorname{diag}(k_j)$, $N$ the incidence matrix
- Rows of $C$ sum to zero, so $\operatorname{rank} C \le v - 1$

Note:
Project the data onto the orthogonal complement of the block columns. What survives is a model for treatments alone, with information matrix C and adjusted treatment totals Q. Q subtracts from each treatment total the block totals it shared, scaled by block size. C plays the role X transpose X plays in regression, and everything that follows reads properties off it.

### Connected and orthogonal designs {#connected book=s-designs-as-linear-models}

- **Theorem**: every contrast is estimable iff $\operatorname{rank} C = v - 1$, iff the design is connected
- Estimate $\boldsymbol\ell^\top C^-\mathbf Q$, variance $\sigma^2\boldsymbol\ell^\top C^-\boldsymbol\ell$, any $C^-$
- Orthogonal when $n_{ij} = r_ik_j/n$: treatment and block SS add
- Complete blocks are orthogonal; incomplete blocks can't be

> [!QUESTION] What does a disconnected design look like?
> Treatments 1 and 2 only ever share blocks with each other, and 3 and 4 likewise. Then $\tau_1 - \tau_3$ is confounded with blocks.

Note:
The proof is the estimability criterion applied to the projected model: a contrast is estimable when it lies in the row space of C. Connectedness means you can walk from any treatment to any other through shared blocks. Orthogonality is the stronger property that makes the undergraduate recipes work, and incomplete blocks always lose it.

## Balanced incomplete blocks

### BIBD parameters {#bibd-params book=s-balanced-incomplete-block-designs}

$v$ treatments, $b$ blocks of size $k < v$, each treatment $r$ times, each pair $\lambda$ times.

$$bk = vr, \qquad \lambda(v-1) = r(k-1)$$

- Count plots two ways; count pairs with treatment 1 two ways
- **Fisher's inequality** $b \ge v$: $NN^\top = (r-\lambda)I + \lambda J$ is non-singular

> [!QUESTION] Do the two relations guarantee a design exists?
> No. $(16, 8, 3, 6, 1)$ satisfies both and fails Fisher's inequality.

Note:
The first relation counts plots. The second fixes treatment 1, counts the other treatments it meets: r blocks with k minus 1 partners each, or v minus 1 partners lambda times each. Fisher's inequality comes from the determinant of N N transpose, which is r k times r minus lambda to the v minus 1, positive because lambda is less than r when k is less than v.

### Intra-block analysis {#bibd-analysis book=s-balanced-incomplete-block-designs}

$$C = \frac{\lambda v}{k}\Big(I - \frac1v J\Big), \qquad \hat\tau_i = \frac{k}{\lambda v}Q_i$$

- Adjusted treatment SS $(k/\lambda v)\sum Q_i^2$ on $v - 1$ df; error $bk - b - v + 1$ df
- Every pair: $\operatorname{Var}(\hat\tau_i - \hat\tau_j) = 2k\sigma^2/(\lambda v)$
- Efficiency factor $E = \lambda v/(rk) < 1$

Note:
Balance makes C completely symmetric, a multiple of the centring projection. Inverting it on contrasts is trivial, so the estimate is a scaled Q. Every pair is estimated with the same variance. Comparing with a complete block design with the same replication, 2 sigma squared over r, gives the efficiency factor: the information lost because each block holds only k treatments.

### The Fano plane design {#fano book=s-balanced-incomplete-block-designs}

Seven treatments in seven blocks of three, $(v, b, r, k, \lambda) = (7, 7, 3, 3, 1)$:

| Block | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Treatments | 0 1 2 | 0 3 4 | 0 5 6 | 1 3 5 | 1 4 6 | 2 3 6 | 2 4 5 |

- $E = 7/9 \approx 0.78$; error has 8 df
- **Kiefer (1975)**: a BIBD is universally optimal among block designs with its $v$, $b$, $k$

Note:
Check the balance: treatments 0 and 1 meet only in block 1, and every other pair meets exactly once too. The efficiency factor 7 over 9 is the price of blocks of three. Kiefer's universal optimality says no other design with the same block structure does better on any convex, permutation-invariant criterion that doesn't increase when C is scaled up, because a completely symmetric C with maximal trace beats every competitor.

# Factorials in blocks and fractions

Note:
This section sacrifices chosen effects to blocks, then runs only a fraction of a factorial and tracks what it costs through the defining relation.

### Confounding in blocks {#confounding book=s-confounding-in-blocks}

$2^k$ runs in $2^p$ blocks: $2^p - 1$ effects are lost to blocks.

```mermaid
flowchart LR
  A["Choose ABC"] --> G["Generalised interaction ABC·CDE = ABDE"]
  B["Choose CDE"] --> G
  G --> L["ABC, CDE, ABDE confounded"]
```

- Principal block: runs with $L = \sum_j \alpha_j x_j \equiv 0 \pmod 2$ for each chosen effect
- Other blocks are its cosets

Note:
Each chosen effect is a linear form mod 2 in the factor levels. The principal block is the set of runs where every chosen form is zero, and the other blocks are its translates. The generalised interaction is the product with squared letters cancelled. For the 2 to the 5 in four blocks, ABDE is lost along with ABC and CDE, and every main effect and two-factor interaction stays clear.

### Partial confounding {#partial book=s-confounding-in-blocks}

- Confound a different effect in each replicate
- An effect confounded in one of $m$ replicates keeps relative information $(m-1)/m$
- Some information on every interaction, instead of none on one

> [!QUESTION] Why not always confound the highest-order interaction?
> Usually you do. Partial confounding is for when every interaction might matter, and losing one entirely is worse than losing part of several.

Note:
With full confounding, the same effect is lost in every replicate. Partial confounding rotates which effect each replicate sacrifices. An effect is then estimated from the replicates where it is clear. In four replicates, each of AB, AC, BC, and ABC could be confounded once, leaving three quarters of the information on each.

### Fractions and the defining relation {#fractions book=s-fractional-factorials-and-resolution}

- Run $2^{k-p}$ of the $2^k$ combinations
- Full factorial in $k - p$ basic factors; set each extra factor by a generator, $E = ABC$
- Defining relation: the group of $2^p - 1$ words equal to $I$
- Aliases of an effect: multiply it by every word

> [!WARNING]
> The fraction estimates only the sum of an alias chain. It can't say which member is active.

Note:
A generator like E equals ABC means the column for E is the product of the A, B, and C columns. So ABCE is the identity column, a word in the defining relation. Products of words are words too, giving a group. Multiplying an effect by each word lists everything it is confounded with in this fraction.

### Resolution {#resolution book=s-fractional-factorials-and-resolution}

Resolution is the length of the shortest word.

| Resolution | Main effects | Two-factor interactions |
|---|---|---|
| III | Aliased with 2fi | Aliased with main effects |
| IV | Clear of 2fi | Aliased with each other |
| V | Clear | Clear of each other |

- **Minimum aberration**: among maximal-resolution designs, fewest shortest words

Note:
Resolution summarises the damage. Resolution III fractions are screening designs: they find active main effects cheaply if interactions are small. Resolution IV keeps main effects clean. Resolution V separates main effects and two-factor interactions, at more cost. Minimum aberration breaks ties between designs of the same resolution by minimising how many short words they carry.

### A sixteen-run fraction in six factors {#six-factor book=s-fractional-factorials-and-resolution}

$$E = ABC,\ F = BCD \quad\Rightarrow\quad I = ABCE = BCDF = ADEF$$

- Shortest word has four letters: resolution IV
- 16 runs instead of 64
- $A = BCE = DEF = ABCDF$: main effects clear of 2fi
- 2fi chains such as $AB = CE$ and $AE = BC = DF$

> [!QUESTION] Why trust a design that aliases effects?
> Effect sparsity and hierarchy: few effects are active, and low-order ones dominate.

Note:
Multiply the two generator words to get the third, ADEF. All three have length four, so the design is resolution IV. A main effect's aliases are three- and five-factor interactions, assumed negligible. Two-factor interactions alias in chains, so a large chain needs a follow-up fraction to resolve. Sparsity and hierarchy are empirical regularities, and the design leans on them.

# Strata and surfaces

Note:
This section handles a factor too hard to reset on every unit, then turns from comparing settings to searching for the best one.

### Split-plot designs {#split-plot book=s-split-plot-designs}

$$y_{ijk} = \mu + \rho_i + \alpha_j + \delta_{ij} + \beta_k + (\alpha\beta)_{jk} + \varepsilon_{ijk}$$

- Hard factor A on whole plots; easy factor B on subplots
- $\delta_{ij} \sim N(0, \sigma_\delta^2)$ is the whole-plot error
- $r$ blocks, $a$ whole-plot levels, $b$ subplot levels

Note:
Oven temperature takes hours to change, so you set it once per whole plot, a batch, and randomise recipes to subplots, the trays inside. The randomisation happens at two sizes of unit, and the model has an error for each. The whole-plot error delta is shared by every subplot in a whole plot.

### Two error strata {#strata book=s-split-plot-designs}

| Stratum | Error df | E(MS) | Tests |
|---|---|---|---|
| Whole plot | $(r-1)(a-1)$ | $\sigma^2 + b\sigma_\delta^2$ | A |
| Subplot | $a(r-1)(b-1)$ | $\sigma^2$ | B, AB |

> [!QUESTION] Which factor should go on the subplots?
> The one you most need to estimate precisely. Subplot comparisons cancel $\delta$ and use the smaller error.

Note:
The data split into two orthogonal subspaces, each with its own variance, and Cochran's theorem applies in each. A is compared across whole plots, so its comparisons carry sigma delta squared and need the whole-plot error. B and AB are compared within whole plots, where delta cancels. Put the factor of main interest on the subplots when you have the choice.

### Steepest ascent {#steepest-ascent book=s-response-surfaces}

- Fit a first-order model in coded units near the current settings
- Move along $\mathbf x \propto \hat{\mathbf b}$ until the response stops rising
- When curvature appears, switch to a second-order model

$$\hat y = b_0 + \mathbf x^\top\mathbf b + \mathbf x^\top B\,\mathbf x, \qquad \mathbf x_s = -\tfrac12 B^{-1}\mathbf b$$

Note:
Response surface methodology is a sequential search. Far from the optimum, a plane fits well and its gradient points uphill. Take steps along it, running the process at each step, until the response falls. Near the top a plane can't fit the curvature, so fit a quadratic and solve for its stationary point.

### Canonical analysis and the central composite design {#ccd book=s-response-surfaces}

- Eigenvalues of $B$: all negative is a maximum; mixed signs are a saddle
- CCD: $2^k$ factorial or fraction, $2k$ axial points at $\pm\alpha$, centre points
- Rotatable when $\alpha = F^{1/4}$: $1.414$ for $k = 2$, $1.682$ for $k = 3$

> [!QUESTION] Why add centre points?
> They give pure error and a test for curvature, and they stabilise prediction variance near the middle.

Note:
The stationary point is a maximum only if B is negative definite. A saddle means the response keeps rising in some direction, so you explore along that eigenvector instead. The CCD supplies a quadratic fit cheaply: the factorial part estimates linear and interaction terms, the axial points estimate pure quadratics, and rotatability makes prediction variance depend only on distance from the centre.

# Optimal design

Note:
This section defines what makes one design better than another for a given model, and states the theorem that lets you check optimality.

### Criteria {#criteria book=s-optimal-design}

$$M(\xi) = \int f(x)f(x)^\top\,d\xi(x)$$

- $\xi$: a probability measure on the design region
- **D-optimal**: maximise $\det M(\xi)$, the smallest confidence ellipsoid
- **A-optimal**: minimise $\operatorname{tr} M(\xi)^{-1}$, the average variance
- **E-optimal**: maximise the smallest eigenvalue of $M(\xi)$
- A $2^k$ factorial has $X^\top X = nI$: D-, A-, and E-optimal for the first-order model on the cube

Note:
Approximate designs replace run counts with weights, which turns design into convex optimisation. D-optimality targets the joint confidence region for all parameters. A-optimality targets the average variance of the individual estimates. E-optimality guards the worst-estimated direction. The two-level factorial wins all three for a first-order model, because its columns are orthogonal and at the edge of the cube.

### The equivalence theorem {#equivalence book=s-optimal-design}

**Kiefer and Wolfowitz (1960).** With $d(x, \xi) = f(x)^\top M(\xi)^{-1}f(x)$, these are equivalent:

- $\xi^*$ is D-optimal
- $\xi^*$ minimises $\max_x d(x, \xi)$
- $\max_x d(x, \xi^*) = p$

> [!TIP]
> To check a candidate, plot $d(x, \xi^*)$ and see whether it ever exceeds $p$.

Note:
The function d is the prediction variance at x, scaled. The theorem says the design that best estimates the parameters also minimises the worst prediction variance, and that at the optimum the worst prediction variance equals the number of parameters. The proof step: log det is concave, and its directional derivative towards a point mass at x is d minus p.

### Quadratic regression on the interval {#quadratic-example book=s-optimal-design}

Weight $1/3$ at $-1$, $0$, $1$: $\det M = 4/27$ and $d(x) = 3 - 4.5x^2 + 4.5x^4$.

```mermaid
xychart-beta
  title "Variance function d(x) for the three-point design"
  x-axis "x" [-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1]
  y-axis "d(x)" 0 --> 3.5
  line [3, 1.89, 2.16, 2.74, 3, 2.74, 2.16, 1.89, 3]
```

- Maximum 3 $= p$, at the support points: D-optimal
- Four equally spaced points: D-efficiency 0.905

Note:
The curve touches 3 exactly at minus 1, 0, and 1, the support points, and stays below everywhere else, so the theorem certifies the design. Four equally spaced points look sensible but lose about 10 percent efficiency, measured as the cube root of the determinant ratio for three parameters.

# Where the conditions bite

Note:
This section collects the failures that come from forgetting a design's structure or its assumptions.

### Ignored strata and exact aliases {#bite-strata book=s-where-the-conditions-bite}

- Split plot analysed with one pooled error: A tested against about $\sigma^2$, not $\sigma^2 + b\sigma_\delta^2$
- With $r = 3$, $a = 2$, $b = 4$, $\sigma_\delta = \sigma$: a 5% test rejects a true null about 26% of the time
- Resolution III reports $A + BC$; a large BC is credited to A
- A foldover frees main effects from two-factor interactions

Note:
The simulation number is worth quoting: more than five times the nominal false-positive rate, from a blocked factorial analysed with one pooled error, as if every factor had been randomised to subplots. Aliasing is exact algebra, not an approximation, and no amount of replication separates aliased effects. The foldover reverses every sign, cancelling odd-length words when the two fractions are combined.

### Model-relative optimality and randomisation {#bite-model book=s-where-the-conditions-bite}

- Three-point quadratic design: no df to detect a cubic
- Nonlinear models: $M$ depends on $\boldsymbol\theta$, so optimality is local
- Fisher's sharp null, additive effects: treatment and error MS agree in expectation
- Neyman (1935): with varying effects and a zero-average null, a Latin square can break this

> [!QUESTION] So is an optimal design a bad idea?
> No. Add points for checking the model, and name the model it is optimal for.

Note:
Optimal designs put all their runs where the assumed model is most informative, leaving nothing to test that model. In nonlinear models such as dose-response curves, the information depends on the parameters you are trying to learn, which motivates Bayesian and sequential designs. The Neyman point is a reminder that the F test's randomisation justification depends on which null you mean.

# Summary

Note:
This section collects the ideas, the formulas, and a guide for choosing a design, then points to the research tier.

### What to remember {#key-ideas}

- A block design is read through $C = R - NK^{-1}N^\top$
- BIBDs make $C$ completely symmetric: efficiency $\lambda v/(rk)$
- Confounding and fractions trade effects for runs; resolution scores the trade
- Split plots have two errors; match each factor to its stratum
- D-optimality is checked by $\max_x d(x, \xi^*) = p$

Note:
Each line is one section of the talk. The information matrix is the common thread: incomplete blocks, confounding, and optimal designs are all statements about it. Split plots are the place where ignoring the design in the analysis does the most damage, so make sure the room leaves knowing which error tests which factor.

### Formulas to remember {#formulas-recap}

| Object | Formula |
|---|---|
| BIBD relations | $bk = vr$, $\lambda(v-1) = r(k-1)$, $b \ge v$ |
| BIBD variance | $2k\sigma^2/(\lambda v)$ |
| Blocks confound | $2^p - 1$ effects |
| Rotatable CCD | $\alpha = F^{1/4}$ |
| Stationary point | $\mathbf x_s = -\tfrac12 B^{-1}\mathbf b$ |

Note:
These five lines cover most qualifying-exam questions on design. The BIBD relations come from counting, the variance from the completely symmetric C. The confounding count is the degrees of freedom between blocks. The CCD and stationary-point formulas are the two you need for a response-surface question.

### Which design, when {#which-design}

A guide for choosing among today's designs.

```mermaid
flowchart TD
  Q["What limits you?"] -->|block size below v| B["BIBD"]
  Q -->|too many runs| F["Fraction: highest resolution, minimum aberration"]
  Q -->|need blocks for a 2^k| C["Confound high-order interactions"]
  Q -->|a hard-to-change factor| S["Split plot"]
  Q -->|seeking an optimum| R["Steepest ascent, then CCD"]
  Q -->|nonstandard model or region| O["Optimal design"]
```

Note:
Start from the binding constraint. Small blocks call for a BIBD. Too many runs call for a fraction chosen by resolution and aberration. Blocks for a factorial call for confounding the effects you can afford to lose. A hard-to-change factor calls for a split plot. A search calls for response surfaces, and an unusual model or region calls for computing an optimal design.

### What's next {#whats-next book=s-stepping-up}

- Research tier: designs that adapt while data arrive
- Bandits, sequential monitoring, interference in online experiments
- Bayesian optimisation as response surfaces with a nonparametric model
- Next chapter, **Multivariate analysis**: several correlated responses on each unit

Note:
Everything today fixed the design before seeing data. The research tier lets the design change as data arrive, which breaks the fixed-sample assumptions behind every F test we used. The next chapter keeps the linear-model machinery and replaces the single response with a vector of correlated responses.
