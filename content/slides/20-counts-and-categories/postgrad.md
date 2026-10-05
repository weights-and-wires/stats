---
title: Counts and categories
subtitle: Score, likelihood ratio, and conditioning as one theory
notes: |
  The undergraduate tier derived Pearson's limit from the multivariate
  central limit theorem and treated the likelihood ratio statistic and
  Fisher's exact test as separate tools. Today they become one theory of the
  multinomial model, and we find the exact places where that theory stops
  holding.
---

# Introduction

One model, three views.

Note:
We state the chapter's question at this level, recall the general testing
machinery from earlier chapters, and lay out the route.

### One model, three views {#three-views video=three-angles book=s-what-you-already-know}

The tools for count data are one fact seen from three angles.

```mermaid
flowchart LR
  M["Multinomial model"] --> S["Score test = Pearson X²"]
  M --> L["Likelihood ratio = G²"]
  M --> C["Condition on margins = hypergeometric"]
  S --> A["Same χ² limit"]
  L --> A
  C --> E["Exact test, no limit needed"]
```

Note:
In applied work, X squared, G squared, and Fisher's test look like three
unrelated menu items. They aren't. Pearson's statistic is the score test for
the multinomial. G squared is the likelihood ratio test. The hypergeometric
behind Fisher's test is what sufficiency forces when you condition on the
margins. The question for today is how a table of counts fits the general
theory of testing, and where that fit breaks.

### What you already know {#already-know book=s-what-you-already-know}

- Score statistic $U(\theta_0)^\top I(\theta_0)^{-1} U(\theta_0)$, asymptotically $\chi^2_{\dim\theta}$
- Likelihood ratio $-2\ln\bigl(L(\theta_0)/L(\hat\theta)\bigr)$, same limit
- $T$ sufficient: the law of the data given $T$ is free of $\theta$
- Exponential family $h(x)\exp(\eta^\top T(x) - A(\eta))$
- $\chi^2_{k-1}$: squared length of a standard normal on a $(k-1)$-dimensional hyperplane

> [!QUESTION] Is this only a tidier story?
> No. It tells you which statistic to trust in small tables, and which reference set an exact test uses.

Note:
These five facts come from the likelihood and optimal-tests chapters, and
each one does a job today. The score and likelihood ratio statistics give the
two asymptotic tests, sufficiency gives the exact test, the exponential
family gives the geometry and the log-linear models, and the last line is
the undergraduate tier's result. Here is the route.

### Roadmap {#roadmap}

Four views of the model, then the places where it breaks.

```mermaid
flowchart LR
  A["Score test"] --> B["Likelihood ratio"]
  B --> C["Exponential family"]
  C --> D["Conditional inference"]
  D --> E["Where conditions bite"]
  E --> F["Summary"]
```

Note:
We start with the score test, because it explains why Pearson's statistic
has the form it does. Then G squared and its finite-sample gap. Then the
exponential-family view, which gives the geometry and the log-linear models.
Then exact conditional inference, with its optimality theorem and its
debate. We finish with three ways the classical limit fails.

# Pearson's statistic as a score test

Not like the score test: the score test.

Note:
This section proves that Pearson's statistic is exactly the score statistic
for the multinomial, then shows the score and likelihood ratio statistics on
one curve.

### The theorem {#score-theorem video=score-test book=s-pearson-s-statistic-as-a-score-test}

**Theorem.** In the multinomial model with cell probabilities
$p = (p_1, \dots, p_{k-1})$, $p_k = 1 - \sum_{i<k} p_i$, the score statistic
for $H_0: p = p_0$ is

$$U(p_0)^\top I(p_0)^{-1} U(p_0) = \sum_{i=1}^{k} \frac{(O_i - np_{0i})^2}{np_{0i}} = X^2$$

- Pearson's statistic inherits every property of score tests
- Including local optimality against alternatives near $p_0$

Note:
State the theorem plainly. Parametrise by the first k minus one cells to
remove the sum constraint, and compute the score statistic at the null. It
comes out as Pearson's sum, term for term. The consequence is the second
bullet: you don't need a separate optimality argument for Pearson's test;
it comes free with the score test. Now the ingredients.

### Score and information {#score-information video=score-test book=s-pearson-s-statistic-as-a-score-test}

From $\ell = \sum_{i<k} O_i \log p_i + O_k \log p_k$:

$$U_j = \frac{O_j}{p_{0j}} - \frac{O_k}{p_{0k}}$$

$$I_{jj} = n\Bigl(\frac{1}{p_{0j}} + \frac{1}{p_{0k}}\Bigr), \qquad I_{jl} = \frac{n}{p_{0k}}, \; j \neq l$$

- Each cell's score is measured against the reference cell $k$
- $I = n(D^{-1} + p_{0k}^{-1}\mathbf 1 \mathbf 1^\top)$ with $D = \operatorname{diag}(p_{01}, \dots, p_{0,k-1})$

Note:
Differentiate the log-likelihood with respect to p j; because p k depends on
every p j, each score has a minus O k over p k term. The information has a
diagonal part and a rank-one part from the reference cell. That structure,
diagonal plus rank one, is what makes the inverse explicit. That inverse is
the one step that carries the proof.

### The step that carries the proof {#score-inverse video=score-test book=d-the-multinomial-trio-with-every-line-of-algebra}

$$I(p_0)^{-1} = \tfrac{1}{n}\bigl(D - p_0 p_0^\top\bigr)$$

- This is the sampling covariance of $\hat p = O/n$ under $p_0$
- Write $d_i = O_i - np_{0i}$, so $\sum_i d_i = 0$ and $U_j = d_j/p_{0j} - d_k/p_{0k}$
- Then $U^\top I^{-1} U = n^{-1}\bigl[U^\top D U - (p_0^\top U)^2\bigr] = \sum_i d_i^2 / (np_{0i})$

> [!QUESTION] And the Wald test?
> Evaluate the information at $\hat p$ instead and you get Neyman's statistic, $\sum (O_i - E_i)^2/O_i$.

Note:
Check the inverse by multiplication, using D inverse p equals the ones
vector. Then substitute O equals n p plus d; the n's cancel. The two pieces
of the quadratic form give the sum over the first k minus one cells plus two
terms in d k, and subtracting p transpose U squared leaves exactly the k-th
term. That is Pearson's sum. The Wald version completes the classical trio.

### Slope at the null, height to the peak {#slope-height video=score-and-lr book=s-pearson-s-statistic-as-a-score-test}

Face five of a die: 15 in 60 rolls, $p_0 = 1/6$.

```mermaid
xychart-beta
  title "ℓ(p) − ℓ(1/6) for 15 fives in 60 rolls"
  x-axis "p" [0.125, 0.15, 0.175, 0.2, 0.225, 0.25, 0.275, 0.3, 0.325]
  y-axis "Log-likelihood gain" -2.5 --> 1.5
  line [-2.12, -0.69, 0.28, 0.9, 1.24, 1.34, 1.24, 0.97, 0.53]
```

Score: $U = 36$, $I = 432$, $U^2/I = 3 = X^2$. Likelihood ratio: peak 1.34 at $\hat p = 0.25$, $G^2 = 2.68$.

Note:
This chart makes the two tests concrete. The score test stands at the null
and measures the slope, 36, scaled by the information, 432: thirty-six
squared over 432 is 3, Pearson's value. The likelihood ratio test climbs to
the maximum at 0.25 and doubles the height gained: 2.68. Two measurements of
one disagreement. Next, why they share a limit.

# The likelihood ratio statistic

$G^2$, its limit, and its family.

Note:
G squared and X squared agree to first order. This section proves it,
shows where they part company, and places both in a one-parameter family.

### $G^2$ and the theorem {#g2-theorem video=lr-expansion book=s-the-likelihood-ratio-statistic-and-its-finite-sample-gap-from-x}

$$G^2 = 2\sum_{i=1}^{k} O_i \ln\frac{O_i}{E_i}$$

**Theorem.** Under $H_0$, with $k$ fixed and $n \to \infty$,
$G^2 - X^2 \to 0$ in probability. Both tend to $\chi^2_{k-1-m}$.

- $G^2$ is the deviance of the fitted model
- $X^2$ is the score statistic from the last section

Note:
G squared is minus twice the log likelihood ratio, written in counts. With
estimated parameters, the E i are fitted counts, and the degrees of freedom
drop by m, exactly as for Pearson's statistic. The theorem says the two
statistics are interchangeable for large n. The proof is a two-line Taylor
expansion.

### Proof: the linear terms cancel {#g2-proof video=lr-expansion book=s-the-likelihood-ratio-statistic-and-its-finite-sample-gap-from-x}

Write $O_i = E_i(1 + \delta_i)$ with $\delta_i = (O_i - E_i)/E_i \to_p 0$:

$$2E_i(1+\delta_i)\ln(1+\delta_i) = 2E_i\delta_i + E_i\delta_i^2 + O(\delta_i^3)$$

- $\sum_i 2E_i\delta_i = 2\sum_i (O_i - E_i) = 0$, since both sum to $n$
- $\sum_i E_i\delta_i^2 = \sum_i (O_i - E_i)^2/E_i = X^2$
- So $G^2 = X^2 + O_p(n^{-1/2})$

Note:
Expand each term to second order in delta. The first-order terms sum to
twice the total of O minus E, which is zero because observed and expected
counts share the total. The second-order terms are exactly Pearson's sum.
What remains is a cubic remainder of order one over root n. That remainder
is the whole story of the next slide.

### The gap at finite $n$ {#g2-gap video=lr-gap book=s-the-likelihood-ratio-statistic-and-its-finite-sample-gap-from-x}

The same tables, both statistics:

| Table | $X^2$ | $G^2$ | df |
|---|---|---|---|
| Stream and gender, $n = 180$ | 11.14 | 11.32 | 2 |
| Pilot study, $n = 11$ | 4.41 | 4.75 | 1 |

- Large expected counts: the two agree closely
- Small or sparse tables: the remainder is not negligible

> [!QUESTION] Which should I report?
> In large tables it doesn't matter. In small ones neither is safe; use an exact test.

Note:
For the stream table, with expected counts near 30, the two differ in the
first decimal. For the pilot table, with expected counts near 3, they
differ by more, and both overstate the evidence compared with Fisher's exact
p-value of 0.08 that we will see later. In small or sparse tables the
choice between them stops being a matter of taste.

### The power-divergence family {#power-divergence book=d-the-power-divergence-family-and-local-power}

Cressie and Read, indexed by $\lambda$:

$$2nI^\lambda = \frac{2}{\lambda(\lambda+1)}\sum_{i=1}^{k} O_i\Bigl[\Bigl(\frac{O_i}{E_i}\Bigr)^\lambda - 1\Bigr]$$

| $\lambda$ | 1 | $\to 0$ | $-1/2$ | $-2$ |
|---|---|---|---|---|
| Statistic | $X^2$ | $G^2$ | Freeman-Tukey | Neyman |

- Every member has the same $\chi^2_{k-1-m}$ limit
- Cressie and Read recommend $\lambda = 2/3$ for small samples

Note:
One formula holds all the classical statistics. Each member is 2n times a
divergence with the same second derivative at one, so a second-order
expansion gives X squared for every lambda; that is why they share a limit.
They differ in small samples, which is where the 2/3 compromise comes from.
The same expansion also gives their local power.

### Local power and sample size {#local-power book=d-the-power-divergence-family-and-local-power}

Under $p_n = p_0 + h/\sqrt n$: noncentral $\chi^2_{k-1}$ with noncentrality $\sum_i h_i^2 / p_{0i}$.

- Die with six at 0.2, other faces at 0.16
- Noncentrality per roll: $6\bigl[(1/30)^2 + 5(1/150)^2\bigr] = 0.008$
- Power 0.80 at 5%, 5 df needs noncentrality 12.83: about **1604 rolls**
- One-sided binomial test on the six alone: about **812 rolls**

> [!QUESTION] Why does the omnibus test need twice the data?
> It spends power on five directions; the alternative moves in one.

Note:
This is the slide practitioners use. The noncentrality is n times the
chi-square divergence, so sample-size planning is one line. The omnibus test
guards against every departure from fairness, and pays for it: four of its
five degrees of freedom point where this alternative doesn't move. A
targeted test needs half the rolls. Next, the geometry behind all of this.

# Exponential family and log-linear models

The simplex, the sphere, and Poisson regression on a table.

Note:
Writing the multinomial as an exponential family gives a geometric picture
of Pearson's statistic and turns every test in the chapter into a
generalised linear model.

### The multinomial as an exponential family {#exp-family video=simplex book=s-the-multinomial-as-an-exponential-family-and-the-simplex}

With log-odds $\eta_i = \ln(p_i/p_k)$, $i = 1, \dots, k-1$:

$$p(O \mid \eta) \propto \exp\Bigl(\sum_{i=1}^{k-1} \eta_i O_i - nA(\eta)\Bigr)$$

- Full rank, $k-1$ natural parameters
- Sufficient statistic $(O_1, \dots, O_{k-1})$
- Parameter space: the open simplex in $\mathbb{R}^{k-1}$

Note:
Rewrite the multinomial in log-odds against the last category, and it is a
textbook full-rank exponential family. The counts are its sufficient
statistic, and the parameter space is the open simplex. This structure is
what lets us condition on margins later, and what makes log-linear models
work. First, the geometry.

### From the simplex to the sphere {#sqrt-map video=simplex book=s-the-multinomial-as-an-exponential-family-and-the-simplex}

The square-root map $p \mapsto (\sqrt{p_1}, \dots, \sqrt{p_k})$ sends the simplex onto a patch of the unit sphere.

```mermaid
flowchart LR
  A["p̂ and p₀ on the simplex"] --> B["√ map"]
  B --> C["Points on the unit sphere"]
  C --> D["X² ≈ 4n × squared distance"]
```

- To leading order, $X^2 \approx 4n\,\lVert \sqrt{\hat p} - \sqrt{p_0} \rVert^2$
- The factor 4 comes from $(\hat p - p_0)^2/p_0 \approx 4(\sqrt{\hat p} - \sqrt{p_0})^2$

Note:
On the sphere, Pearson's statistic is a scaled squared distance between the
observed and hypothesised points. With two cells, the simplex is a segment
and its image is a quarter circle. The exact squared distance, times 4n, is
the Freeman-Tukey member of the family. The factor of four is the easy part
to lose.

### Log-linear models {#log-linear video=log-linear book=s-log-linear-models}

Treat each cell count as Poisson with

$$\ln \mathbb{E}[O_{ij}] = u + u_i + u_j + u_{ij}$$

- $u_{ij} = 0$ is the independence model
- Fitted values $\hat E_{ij} = R_iC_j/n$; residual deviance $= G^2$
- Stream table: deviance 11.32 on 2 df
- A third variable adds higher-order terms to the same predictor

> [!QUESTION] Why does a Poisson model fit a multinomial table?
> Conditioning independent Poissons on their total gives the multinomial, so the likelihoods agree.

Note:
This is how software handles tables in practice. Fit a Poisson regression
with row and column effects, no interaction, and the fitted values are the
familiar row total times column total over n. The residual deviance is G
squared: 11.32 for the stream table. The real payoff comes with three or
more variables, as the next slide shows.

### Three-way tables and Simpson's reversal {#simpson book=d-three-way-tables-collapsibility-and-simpson-s-paradox}

800 patients, treatment by recovery by severity:

| Severity | Treatment rate | Control rate | Odds ratio |
|---|---|---|---|
| Mild | 45/50 = 0.90 | 340/400 = 0.85 | 1.59 |
| Severe | 150/300 = 0.50 | 20/50 = 0.40 | 1.50 |
| Collapsed | 195/350 = 0.557 | 360/450 = 0.80 | 0.31 |

- Treatment wins within each level, loses overall
- Treatment went mostly to severe cases

> [!WARNING]
> Which variable to condition on is a causal question, not a statistical one.

Note:
Within each severity level the treatment does better, with a common
Mantel-Haenszel odds ratio of 1.53. Collapse the table and the direction
reverses. Severity is tied to both treatment and recovery, so the margin is
not collapsible. A two-way test on the collapsed table answers a question
nobody asked. Log-linear models make this visible as a hierarchy. Now, exact
inference.

# Conditional inference

Conditioning on the margins removes the nuisance exactly.

Note:
Fisher's test is not an ad hoc trick. This section derives it from
sufficiency, proves it optimal among unbiased tests, and then shows the
honest debate about its reference set.

### The hypergeometric from conditioning {#hypergeometric video=hypergeometric book=s-conditional-inference-and-the-hypergeometric-distribution}

Fix both margins of a $2 \times 2$ table; one free count remains.

$$P(O_{11} = a \mid \text{margins}) = \frac{\binom{R_1}{a}\binom{R_2}{C_1 - a}}{\binom{n}{C_1}}$$

- Under independence, the margins are jointly sufficient for the marginal probabilities
- Those probabilities are nuisance parameters for association
- Conditioning on a sufficient statistic removes them, with no approximation

Note:
With both margins fixed, the top-left cell determines the table. The
marginal probabilities don't matter for the question of association, and the
margins are sufficient for them. Conditioning on sufficient statistics
removes nuisance parameters exactly. What is left is the hypergeometric, and
summing it over tables at least as extreme is Fisher's exact test.

### The noncentral hypergeometric {#noncentral book=d-conditioning-on-margins-why-it-is-optimal-and-what-it-costs}

Rows fixed: $X \sim \text{Bin}(R_1, \pi_1)$, $Y \sim \text{Bin}(R_2, \pi_2)$. Let $\psi$ be the log odds ratio and $T = X + Y$.

$$P_\psi(X = a \mid T = t) = \frac{\binom{R_1}{a}\binom{R_2}{t-a}e^{\psi a}}{\sum_u \binom{R_1}{u}\binom{R_2}{t-u}e^{\psi u}}$$

- Conditioning on $T$ removes the nuisance $\eta$
- At $\psi = 0$: the central hypergeometric above
- The conditional law depends only on the odds ratio

Note:
Write the two-binomial model as an exponential family in the log odds ratio
psi and a nuisance eta, with sufficient statistics X and T. Conditioning on
T removes eta. The result is Fisher's noncentral hypergeometric, which
depends only on psi. Under the null, psi is zero and we recover the central
hypergeometric. That sets up an optimality theorem.

### Conditioning is optimal {#umpu book=d-conditioning-on-margins-why-it-is-optimal-and-what-it-costs}

**Theorem (Neyman structure).** For $H_0: \psi \le 0$ against $H_1: \psi > 0$,
the randomised test rejecting for large $X$ given $T$, with conditional size
$\alpha$ for every $t$, is uniformly most powerful unbiased.

- Unbiased tests have power $\alpha$ on $\psi = 0$
- $T$ is complete there, forcing $\mathbb{E}_0[\phi \mid T] = \alpha$
- Given $T$, Karlin-Rubin picks the one-sided test

> [!QUESTION] Then why call Fisher's test conservative?
> It doesn't randomise. With 10 per arm at nominal 5%, its size stays below about 0.021.

Note:
Within unbiased tests, conditioning is forced, not chosen. Completeness of T
on the boundary means any unbiased test must have conditional size alpha,
and then the conditional problem is a one-parameter exponential family where
Karlin-Rubin applies. The catch is discreteness. The test people run doesn't
randomise, so it is often far below its nominal size.

### The pilot table, three ways {#pilot-pvalues book=d-conditioning-on-margins-why-it-is-optimal-and-what-it-costs}

Treatment 4 of 5 recover, placebo 1 of 6. Null law of the treatment count:

```mermaid
xychart-beta
  title "Hypergeometric, margins 5, 6 and 5, 6"
  x-axis "a" [0, 1, 2, 3, 4, 5]
  y-axis "P(A = a)" 0 --> 0.45
  bar [0.013, 0.162, 0.433, 0.325, 0.065, 0.002]
```

One-sided p-values: Fisher 0.067, mid-p 0.035, Barnard 0.034.

Note:
Fisher's one-sided p-value is 31 over 462. The mid-p value counts half the
probability of the observed table, 16 over 462, about 0.035; it is the
expected value of the randomised p-value. Barnard's unconditional test,
which maximises over the nuisance parameter instead of conditioning, gives
0.034. The gap between 0.067 and 0.034 is the cost of discreteness.

### Which tables count as possible? {#reference-sets video=reference-sets book=s-conditional-inference-and-the-hypergeometric-distribution}

- Rows fixed at 5 and 6 only: $6 \times 7 = 42$ possible tables
- Columns fixed as well: 6 tables
- Fisher: both margins ancillary, so condition on both
- Barnard and others: unconditional tests keep information and can be more powerful

> [!KEY]
> "Exact" means exact relative to a reference set. The design, not a theorem, chooses it.

> [!QUESTION] So which is right?
> Both, for different designs. Choose the reference set the sampling fixed.

Note:
If the design fixed only the row totals, any of 42 tables could have
occurred. Conditioning on the column total as well keeps 6. Fisher argued
for both margins; Barnard and later critics argued an unconditional test
uses information conditioning discards. Both positions stand for different
designs. Present it to a client as a modelling decision, stated in advance.

# Where the conditions bite

Three ways the classical theory fails.

Note:
Every theorem so far assumed fixed k, the right estimator, and a sensible
reference set. This section shows what happens when each assumption is the
one under strain.

### Growing $k$ breaks the fixed-$k$ limit {#sparse video=sparse book=d-sparse-tables-and-other-failures-of-the-limit}

Exact null moments, for every $n$ and $k$:

$$\mathbb{E}[X^2] = k - 1$$

$$\operatorname{Var}(X^2) = 2(k-1) + \frac{1}{n}\Bigl(\sum_{i=1}^{k} \frac{1}{p_i} - k^2 - 2k + 2\Bigr)$$

- Tiny $p_i$ inflate the variance far beyond $2(k-1)$
- Uniform null, $n = k = 500$: $G^2$ averages 573 against 499; referred to $\chi^2_{499}$ it rejects 78% of true nulls

Note:
When k grows with n, expected counts stay small and the central limit
argument no longer applies. The exact moments show where the trouble is:
the variance term involves the sum of one over p i, which explodes when a
few cells are nearly empty. Pearson's statistic keeps its mean and can be
rescued by a normal approximation; G squared needs its own centring. This is
a different asymptotic problem, not a slower version.

### The right estimator, or a different limit {#chernoff-lehmann video=chernoff-lehmann book=s-where-the-conditions-bite}

$df = k - 1 - m$ needs the MLE on the **grouped** counts, or minimum chi-square.

Fit from the raw data instead, and the limit is

$$\chi^2_{k-1-m} + \sum_{j=1}^{m} \lambda_j Z_j^2, \qquad \lambda_j \in [0, 1)$$

- Stochastically between $\chi^2_{k-1-m}$ and $\chi^2_{k-1}$ (Chernoff and Lehmann)
- Large when grouping is coarse: normality tested with few bins, $\bar x$ and $S$ from raw data

Note:
The raw-data estimate is more efficient, so it tracks the grouped score
less closely, and subtracting the fitted part removes less than a full
projection. The lambda j measure the information grouping throws away. For
a Poisson grouped into five cells the correction is negligible; for a
normality test with a handful of bins it is not.

### Rules of thumb are not theorems {#rules-of-thumb video=rules-of-thumb book=s-where-the-conditions-bite}

- Cochran: no more than 20% of cells with $E < 5$, none below 1
- Not derived from the limit's actual error rate
- Too lax for skewed tables, too strict for near-uniform ones
- Mehta and Patel's network algorithm: exact tests for any $r \times c$ table
- Diaconis and Sturmfels: Markov chains on tables with fixed margins

> [!QUESTION] And when the heuristic is in doubt?
> Compute the exact conditional test, and name its reference set.

Note:
Cochran's rule is a useful habit, not a bound. The exact moments from two
slides back explain why: a uniform null tolerates tiny expected counts,
while a skewed one does not. Software makes exact conditional tests
practical for general tables. And the caution from the conditioning section
still applies: exact means exact relative to a reference set.

# Summary

One theory, three views, three caveats.

Note:
Key results, a reference table, a guide to choosing a statistic, and where
the next chapter goes.

### Key results {#key-results}

- Pearson's $X^2$ is the multinomial score test, exactly
- $G^2 = X^2 + O_p(n^{-1/2})$; both tend to $\chi^2_{k-1-m}$
- The power-divergence family shares one limit and one local power
- Conditioning on sufficient margins gives the hypergeometric, and UMPU tests
- Log-linear models hold every test as a Poisson GLM; deviance $= G^2$
- All of it needs fixed $k$, the grouped-data MLE, and a design-matched reference set

Note:
These six lines are the chapter. The first four are theorems; the fifth is
the practical framework; the last line is the list of conditions to check
before you trust any of it. If someone asks which chi-square test to use,
this slide is the answer in compressed form.

### Statistics at a glance {#at-a-glance}

| Statistic | Form | Classical role | Weak spot |
|---|---|---|---|
| Pearson $X^2$ | $\sum (O-E)^2/E$ | Score | Sparse, skewed nulls |
| $G^2$ | $2\sum O\ln(O/E)$ | Likelihood ratio | Sparse tables need recentring |
| Neyman | $\sum (O-E)^2/O$ | Wald | Undefined with empty cells |
| Fisher exact | Hypergeometric | Conditional, UMPU | Conservative without randomisation |

Note:
Read across each row: the formula, where it sits in the classical trio or
the conditional theory, and its weak spot. All three asymptotic statistics
share one limit, so their differences are entirely about finite samples and
sparse tables. Fisher's test avoids the limit but pays for discreteness.

### Which statistic when {#which-statistic}

```mermaid
flowchart TD
  A["Table of counts"] --> B{"k fixed, expected counts moderate?"}
  B -->|Yes| C["X² or G², df = k − 1 − m"]
  B -->|"No, small table"| D["Exact conditional test"]
  B -->|"No, k grows with n"| E["Normal approximation for X²"]
  C --> F{"Parameters fitted from raw data?"}
  F -->|Yes| G["Chernoff–Lehmann bounds"]
  F -->|No| H["Use χ² with k − 1 − m df"]
```

Note:
Start by asking which asymptotic regime you are in. With fixed k and
moderate counts, the classical statistics agree. Small tables go exact, with
the reference set named. Sparse tables with growing k need a different
limit. And if parameters came from the raw data, the chi-square reference
is only a bound.

### What's next {#whats-next video=where-next book=s-stepping-up}

- Research tier: multinomials with $k$ comparable to or above $n$
- Contingency tables in machine learning: confusion matrices, reliability diagrams
- **Next chapter:** every test so far has been one test
- Many tests at once break the guarantee each gives alone

> [!QUESTION] Do log-linear model searches count as many tests?
> Yes. Comparing many nested models on one table is multiple testing, which the next chapter addresses.

Note:
The research tier picks up the sparse regime we flagged, where the
classical limit fails outright. The next chapter tackles something every
analyst running a model search meets: test enough hypotheses, or enough
nested log-linear models, and the five per cent guarantee for each test
says little about the collection. Thank the room and open for questions.
