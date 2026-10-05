---
title: Conditioning and Bayes, without the ratio
subtitle: How should evidence change what you believe?
notes: |
  Every conditional probability so far has been a ratio with a positive denominator. Today we replace the ratio with a definition that survives conditioning on events of probability zero, prove the properties everyone uses, and then see that "condition on X equals x" is a less innocent phrase than it looks.
---

# Introduction

The ratio has a hole in it, exactly where statistics needs it most.

Note:
We start by locating the hole, recall the tools we need to fill it, and lay out the route.

### Where the ratio fails {#where-ratio-fails video=where-ratio-fails}

- $P(A \mid B) = P(A \cap B)/P(B)$ needs $P(B) > 0$
- For continuous $X$: $P(X = x) = 0$ for every $x$
- Yet every posterior is "the distribution of $\theta$ given the observed data"

**The question:** what is a conditional distribution when the condition has probability zero?

> [!QUESTION] Can't we take a limit of shrinking intervals around $x$?
> Sometimes, but different shrinking families can give different answers. That is the Borel-Kolmogorov paradox, worked at the end.

Note:
Stress how ordinary the failing case is. Any density-based posterior conditions on a continuous observation, an event of probability zero. The ratio is not inconvenient there; it is undefined. Someone always proposes the limit of shrinking neighbourhoods. Acknowledge it as the natural instinct and promise that we will see exactly why it is not enough on its own.

### What you already know {#already-know book=s-what-you-already-know}

- A probability space $(\Omega, \mathcal{F}, P)$; random variables are measurable maps
- $\mathbb{E}[X] = \int_\Omega X \, dP$ for $\mathbb{E}[|X|] < \infty$
- Radon-Nikodym: $\nu \ll \mu$ gives $f = d\nu/d\mu$, unique up to $\mu$-null sets
- A sub-$\sigma$-algebra $\mathcal{G} \subseteq \mathcal{F}$ encodes partial information

Note:
The one reading to emphasise is the last line. A sigma-algebra G is the collection of events whose occurrence you can decide from some partial information, such as the value of a random variable. Conditioning on G means using exactly that information and no more. Radon-Nikodym is the existence theorem we lean on in the first section.

### The road ahead {#roadmap}

The session builds one object, then tests where it breaks:

```mermaid
flowchart LR
  A["Define E(X given G) by an integral identity"] --> B["Working properties and total variance"]
  B --> C["Regular conditional distributions and Bayes for densities"]
  C --> D["Borel-Kolmogorov: conditioning on null sets"]
```

Note:
First we define conditional expectation without a ratio, in two ways, Radon-Nikodym and orthogonal projection. Then we prove the properties that every calculation uses, including the law of total variance. Then we turn conditional expectations into honest conditional distributions and state Bayes' formula for densities as a theorem. We finish with the paradox that shows why the random variable you condition on must be named.

# Conditional expectation

Defined by what it must satisfy, not by a division.

Note:
This section gives the definition, shows it agrees with the ratio wherever the ratio works, and gives a second, geometric construction that explains why conditional expectation is the best predictor.

## The definition

### An integral identity {#definition book=s-conditional-expectation-as-a-radon-nikodym-derivative video=conditional-expectation}

For integrable $X$ and $\mathcal{G} \subseteq \mathcal{F}$, set $\nu(G) = \int_G X \, dP$ on $\mathcal{G}$. Then $\nu \ll P|_{\mathcal{G}}$, and Radon-Nikodym gives a $\mathcal{G}$-measurable $\mathbb{E}[X \mid \mathcal{G}]$ with

$$\int_G \mathbb{E}[X \mid \mathcal{G}] \, dP = \int_G X \, dP \qquad \text{for every } G \in \mathcal{G}$$

> [!KEY]
> This identity, not a ratio, is what conditional expectation is. Define $P(A \mid \mathcal{G}) = \mathbb{E}[\mathbf{1}_A \mid \mathcal{G}]$.

Note:
Two requirements: the answer must be G-measurable, meaning it uses only the information in G, and it must have the same integral as X over every event in G. Absolute continuity is automatic, because nu is built by integrating against P itself, so a P-null set gets nu-measure zero. Conditional probability becomes the special case of an indicator.

### Unique only almost surely {#uniqueness book=s-conditional-expectation-as-a-radon-nikodym-derivative}

- Two solutions $Y_1, Y_2$ agree outside a $P$-null set
- Nothing pins down their values on that set
- Each statement about $\mathbb{E}[X \mid \mathcal{G}]$ is about an equivalence class, a **version**

> [!QUESTION] Why does a.s. uniqueness matter in practice?
> Because "the value at the observed point" may sit on a null set. We meet a posterior where two valid versions disagree at the observed $x$.

Note:
This is not a pedantic footnote. Radon-Nikodym derivatives are unique only up to null sets, so conditional expectations are equivalence classes of random variables. Most of the time it changes nothing, because integrals ignore null sets. It bites exactly when you evaluate at a single point of a continuous variable, which is what reporting a posterior does. Hold that thought for the Bayes section.

### Recovering the ratio {#recover-ratio book=s-conditional-expectation-as-a-radon-nikodym-derivative video=recover-ratio}

Take $\mathcal{G} = \sigma(B) = \{\varnothing, B, B^c, \Omega\}$ with $P(B) > 0$. A $\mathcal{G}$-measurable variable is a constant $c$ on $B$. The identity with $G = B$:

$$c\,P(B) = \int_B X \, dP \quad\Longrightarrow\quad c = \frac{\mathbb{E}[X \mathbf{1}_B]}{P(B)} = \mathbb{E}[X \mid B]$$

- $X = \mathbf{1}_A$ gives $P(A \mid B) = P(A \cap B)/P(B)$

Note:
The general definition specialises to the old one. On B, a function measurable with respect to sigma of B can take only one value, so the integral identity reduces to one equation in one unknown. Solving it returns the elementary conditional expectation, and the indicator case returns the ratio. Nothing from the previous tiers is lost; the construction that produced them has been generalised.

### Countable partitions: division returns {#countable-partition book=d-the-working-properties-each-with-its-proof}

If $\mathcal{G}$ is generated by a countable partition $B_1, B_2, \dots$:

$$\mathbb{E}[X \mid \mathcal{G}] = \sum_{i : P(B_i) > 0} \frac{\mathbb{E}[X \mathbf{1}_{B_i}]}{P(B_i)} \, \mathbf{1}_{B_i} \quad \text{a.s.}$$

- Cells of probability zero form a null set: any value will do
- The undergraduate law of total probability, as an identity of random variables

Note:
Every G-measurable function is constant on each cell, and every set in G is a union of cells. The identity on one cell fixes the constant, and countable additivity extends it to unions. The cells of probability zero are exactly where division fails, and the definition says their values do not matter. This is the only case in which conditional expectation reduces to division.

## A second construction

### The best predictor: projection in L² {#projection book=d-conditional-expectation-by-orthogonal-projection}

```mermaid
flowchart LR
  X["X in L²(F)"] -->|"orthogonal projection"| Y["Y in L²(G)"]
  X -->|"residual X − Y"| R["orthogonal to every Z in L²(G)"]
```

$$\mathbb{E}[(X - Z)^2] = \mathbb{E}[(X - Y)^2] + \mathbb{E}[(Y - Z)^2]$$

- $Z = \mathbf{1}_G$ in $\mathbb{E}[(X - Y)Z] = 0$ gives the defining identity

Note:
The square-integrable random variables form a Hilbert space with inner product the expectation of the product. The G-measurable ones form a closed subspace, and the orthogonal projection onto it satisfies the defining identity. Pythagoras then shows the projection minimises mean squared error. Conditional expectation is the least-squares prediction of X from the information in G, which is regression at the population level.

### From L² to L¹ {#extension book=d-conditional-expectation-by-orthogonal-projection}

- **Positivity**: $X \ge 0$ forces $Y \ge 0$ a.s.; test on $G = \{Y < 0\}$
- **Truncate**: $X_n = X \wedge n \in L^2$; projections $Y_n$ increase
- **Limit**: monotone convergence on $\int_G Y_n = \int_G X_n$; then $X = X^+ - X^-$
- **Uniqueness**: with $G_\varepsilon = \{Y_1 - Y_2 > \varepsilon\}$, $0 \ge \varepsilon P(G_\varepsilon)$

> [!QUESTION] Why a second existence proof?
> It avoids Radon-Nikodym, and it explains the best-predictor property and the variance decomposition geometrically.

Note:
This proves existence from scratch for integrable X. Positivity is the key lemma: integrating Y over the set where it is negative would give a negative number, but integrating X there gives a non-negative one. Truncation brings any non-negative integrable X into L two, and monotone convergence passes to the limit. Uniqueness uses the same trick with an epsilon margin, then a countable union over epsilon.

# Working properties

The handful of rules every calculation uses, each with its proof.

Note:
Each property in this section follows from the defining identity plus uniqueness. The pattern of proof is always the same: guess the answer, check it is G-measurable, check the identity.

### The tower property {#tower book=s-the-tower-property-and-conditional-variance video=tower}

For $\mathcal{G} \subseteq \mathcal{H} \subseteq \mathcal{F}$:

$$\mathbb{E}\big[\mathbb{E}[X \mid \mathcal{H}] \mid \mathcal{G}\big] = \mathbb{E}[X \mid \mathcal{G}]$$

- Proof: $G \in \mathcal{G}$ is also in $\mathcal{H}$, so $\int_G \mathbb{E}[X \mid \mathcal{H}] \, dP = \int_G X \, dP$
- Trivial $\mathcal{G}$: $\mathbb{E}\big[\mathbb{E}[X \mid \mathcal{H}]\big] = \mathbb{E}[X]$

Note:
Conditioning in stages collapses to conditioning on the coarser information. The proof is one line, because a set in the smaller sigma-algebra is also in the larger one, so the inner conditional expectation already satisfies the identity there. The trivial case is the familiar statement that averaging a conditional mean over the conditioning information gives the unconditional mean.

### Known factors and independent information {#known-and-independent book=d-the-working-properties-each-with-its-proof}

- **Taking out what is known**: $Z$ $\mathcal{G}$-measurable gives $\mathbb{E}[ZX \mid \mathcal{G}] = Z\,\mathbb{E}[X \mid \mathcal{G}]$
- Proof: indicators, since $G \cap B \in \mathcal{G}$; then simple functions, monotone limits, parts
- **Independent information drops out**: $\sigma(X)$ independent of $\mathcal{G}$ gives $\mathbb{E}[X \mid \mathcal{G}] = \mathbb{E}[X]$
- Proof: $\int_G X \, dP = \mathbb{E}[X]\,P(G)$

Note:
These two rules do most of the work in practice. The first says anything already known given G behaves like a constant. Its proof follows the standard machine: indicators, simple functions, monotone convergence, positive and negative parts. The second says information independent of X is useless for predicting X; the constant mean satisfies the identity by independence. Watch the hypothesis: independence from all of G.

### Conditional Jensen, and why countability matters {#jensen book=d-the-working-properties-each-with-its-proof}

$\varphi$ convex, $\varphi(X)$ integrable:

$$\varphi\big(\mathbb{E}[X \mid \mathcal{G}]\big) \le \mathbb{E}[\varphi(X) \mid \mathcal{G}] \quad \text{a.s.}$$

- Write $\varphi = \sup_n (a_n x + b_n)$ over **countably** many supporting lines
- Each inequality holds outside a null set $N_n$; $\bigcup_n N_n$ is still null

> [!WARNING]
> An uncountable union of null sets need not be null. Every a.s. argument needs a countable reduction.

Note:
The proof is short once the convex function is written as a supremum of countably many affine functions, using supporting lines at rational points. Each affine bound passes through the conditional expectation by positivity and linearity, but only almost surely. Countability lets you discard all the exceptional sets at once. This theme returns when we build regular conditional distributions.

### Doob-Dynkin and a counterexample {#doob-dynkin book=d-the-working-properties-each-with-its-proof}

- $\mathcal{G} = \sigma(W)$ gives $\mathbb{E}[X \mid \mathcal{G}] = h(W)$ for a Borel $h$; $h(w)$ is what $\mathbb{E}[X \mid W = w]$ means, for $P_W$-a.e. $w$
- $X, Y$ independent signs, $Z = XY$: $X$ is independent of $Y$ and of $Z$
- So $\mathbb{E}[X \mid Y] = \mathbb{E}[X \mid Z] = 0$, yet $\mathbb{E}[X \mid \sigma(Y, Z)] = X$

> [!QUESTION] Isn't independence from each source enough?
> No. This is the pairwise-versus-mutual counterexample lifted to $\sigma$-fields.

Note:
Doob-Dynkin is why we may write E of X given W equals w at all: the conditional expectation is a function of W, determined for almost every w under W's law. The counterexample uses random signs. Z is independent of X, and so is Y, but together they determine X, since X equals Y times Z. Independence from each sigma-field says nothing about the sigma-field they generate.

### The law of total variance {#total-variance book=s-the-tower-property-and-conditional-variance video=total-variance}

For $\mathbb{E}[Y^2] < \infty$:

$$\operatorname{Var}(Y) = \underbrace{\mathbb{E}\big[\operatorname{Var}(Y \mid X)\big]}_{\text{within}} + \underbrace{\operatorname{Var}\big(\mathbb{E}[Y \mid X]\big)}_{\text{between}}$$

- Key step: $\operatorname{Var}(Y \mid X) = \mathbb{E}[Y^2 \mid X] - (\mathbb{E}[Y \mid X])^2$, then the tower property on $\mathbb{E}[Y^2]$
- Subtract $(\mathbb{E}[Y])^2$ and regroup

> [!QUESTION] Where does this show up at work?
> Stratified sampling: the between term is the variation across stratum means.

Note:
Total variance splits into the variation left within each value of X, averaged over X, plus the variation of the conditional mean as X moves. The algebraic proof expands the conditional variance, takes expectations, and uses the tower property on the second moment. Casella and Berger section 4.4 has every line. The stratified sampling reading connects to earlier chapters: strata means are the conditional means.

### Total variance is Pythagoras {#pythagoras book=d-conditional-expectation-by-orthogonal-projection}

$$Y - \mathbb{E}[Y] = \underbrace{\big(Y - \mathbb{E}[Y \mid X]\big)}_{\perp\, L^2(\sigma(X))} + \underbrace{\big(\mathbb{E}[Y \mid X] - \mathbb{E}[Y]\big)}_{\in\, L^2(\sigma(X))}$$

- Orthogonal pieces: squared norms add
- The within term is the mean squared error of the best predictor of $Y$ from $X$

Note:
The geometric proof is one line. The second bracket lies in the subspace of functions of X, and the first is orthogonal to it by the projection property, so their squared lengths add. The tower property identifies the first squared length with the expected conditional variance. The geometric version also says the within-group term is exactly the error of the best possible predictor, which is the population story behind R squared.

# Conditional distributions

From one conditional expectation per event to a measure per point.

Note:
Conditional expectations of indicators exist event by event. This section asks when they assemble into an honest probability measure for each value of the condition, and what Bayes' formula for densities really asserts.

### Regular conditional distributions {#regular book=s-regular-conditional-distributions video=regular}

- Each $P(A \mid X = x)$ exists, up to a null set of $x$ **that depends on** $A$
- Uncountably many $A$: nothing yet makes $A \mapsto P(A \mid X = x)$ a measure
- A **regular** version: a probability measure $\mu_x$ for (almost) every $x$
- Exists on standard Borel spaces: $\mathbb{R}^n$, Polish spaces

> [!QUESTION] Does this cover the models I use?
> Essentially every model in this course lives on $\mathbb{R}^n$ or a Polish space, so yes. Pathological spaces can fail.

Note:
The problem is the exceptional null set. Each event A has its own, and there are uncountably many events, so their union need not be null. A regular conditional distribution is a careful choice of versions that is a genuine probability measure in A for each fixed x. The theorem guaranteeing it needs a hypothesis, standard Borel, which the spaces we use satisfy.

### Building one on the real line {#rcd-construction book=d-regular-conditional-distributions-on-the-real-line-constructed}

1. Choose versions $F(q, \omega)$ of $P(Y \le q \mid \mathcal{G})$ for rational $q$
2. Monotonicity, limits 0 and 1, right-continuity: countably many a.s. statements, one null set $N$
3. Off $N$: $F(y, \omega) = \inf\{F(q, \omega) : q \in \mathbb{Q}, q > y\}$, a distribution function
4. Half-lines are a $\pi$-system; the good Borel sets form a $\lambda$-system

> [!TIP]
> Countability does the work in step 2. Without it, Dieudonné's 1948 example has no regular conditional probability at all.

Note:
Walk through the four steps. The rationals reduce uncountably many requirements to countably many, so one null set handles all of them. Filling in the reals from the right gives a genuine distribution function for each outcome off that set. The pi-lambda theorem extends from half-lines to every Borel set. Any standard Borel space is Borel-isomorphic to a subset of the line, so the argument transfers.

### Bayes' formula for densities is a theorem {#bayes-densities book=d-bayes-formula-for-densities-as-a-statement-about-versions}

Prior $\Pi$, likelihood $f(x \mid \theta)$ with respect to $\sigma$-finite $\mu$, $m(x) = \int f(x \mid \theta)\,\Pi(d\theta)$. Where $0 < m(x) < \infty$, a set of marginal probability 1:

$$\Pi(B \mid x) = \frac{\int_B f(x \mid \theta) \, \Pi(d\theta)}{m(x)}$$

is a regular version of the conditional distribution of $\theta$ given $X = x$.

- Proof: Fubini gives $P(X \in A, \theta \in B) = \int_A \Pi(B \mid x)\, m(x) \, \mu(dx)$

Note:
This is the formula behind every posterior in the course, stated with its hypotheses. Fubini shows the marginal of X has density m, so the set where m is zero has marginal probability zero. Fubini again shows the formula satisfies the defining identity integrated against the marginal. For each x the formula is a probability measure in B, so the version is regular.

### Two valid posteriors at the same point {#posterior-versions book=d-bayes-formula-for-densities-as-a-statement-about-versions}

$X \mid \theta \sim N(\theta, 1)$, $\theta \sim N(0, 1)$.

- Continuous density: posterior $N(x/2, 1/2)$; at $x = 0$, half the mass on $\theta > 0$
- Redefine $f(0 \mid \theta) = 0$ for $\theta > 0$: still a density, since $\{0\}$ is null
- That version's posterior at $x = 0$ puts **no** mass on $\theta > 0$

> [!QUESTION] Which one is right?
> Both are valid versions. The convention of a density continuous in $x$ is what fixes "the posterior at the observed value".

Note:
This makes almost-sure uniqueness concrete. Changing the likelihood on a Lebesgue-null set of x values gives another legitimate density for every theta, and the theorem applies to it. The two posteriors agree for almost every x and disagree at x equals zero. In practice everyone uses continuous densities, and that convention, not the mathematics alone, picks the version. Undominated models, such as point masses, need other methods.

# The Borel-Kolmogorov paradox

Same null set, two limits, two answers.

Note:
We close the content with the paradox that justifies all this care. It shows that conditioning on a set of probability zero is not determined by the set alone.

### A uniform point on a sphere {#sphere book=s-the-borel-kolmogorov-paradox-worked video=sphere}

Colatitude $\varphi \in [0, \pi]$, longitude $\theta \in [0, 2\pi)$. The uniform law has density

$$\frac{\sin\varphi}{4\pi} \quad \text{on } [0, \pi] \times [0, 2\pi)$$

- Condition on the equator, $\Phi = \pi/2$: uniform, $f(\theta \mid \pi/2) = 1/(2\pi)$
- Condition on a meridian, $\Theta = \theta_0$: $f(\varphi \mid \theta_0) = \sin\varphi / 2$

Note:
The sine factor appears because circles of latitude shrink near the poles. Conditioning on the equator gives a uniform law along it. Conditioning on a meridian, by the same density formula, gives a sine-weighted law, denser near the equator. The sphere's symmetry says every great circle is an equator in some coordinate system and a meridian in another. So the same circle receives two answers.

### Two limits on one great circle {#two-limits book=s-the-borel-kolmogorov-paradox-worked video=two-limits}

Density along a half-meridian, by arc position:

```mermaid
xychart-beta
  title "Meridian limit sin φ/2 against arc-length uniform 1/π"
  x-axis "Colatitude φ in degrees" [0, 15, 30, 45, 60, 75, 90, 105, 120, 135, 150, 165, 180]
  y-axis "Density" 0 --> 0.6
  line [0, 0.129, 0.25, 0.354, 0.433, 0.483, 0.5, 0.483, 0.433, 0.354, 0.25, 0.129, 0]
  line [0.318, 0.318, 0.318, 0.318, 0.318, 0.318, 0.318, 0.318, 0.318, 0.318, 0.318, 0.318, 0.318]
```

Within 30° of the poles: $1 - \cos(\pi/6) \approx 0.134$ against $1/3$.

Note:
The curved line is the meridian answer, the limit of thin longitude bands, which are wider near the equator. The flat line is the answer you get by treating the same circle as an equator of rotated coordinates, the limit of a thin colatitude band, uniform in arc length. The meridian answer puts about 13 percent of the mass within 30 degrees of the poles, against a third for arc-length uniform.

### The paradox on the unit square {#square book=d-two-limits-two-answers-the-borel-kolmogorov-paradox-computed}

$(X, Y)$ uniform on $(0,1)^2$. Condition on the diagonal through $U = Y - X = 0$ or $V = Y/X = 1$.

```mermaid
xychart-beta
  title "Density of X on the diagonal: via U (flat) and via V (rising)"
  x-axis "x" [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]
  y-axis "Density" 0 --> 2
  line [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
  line [0, 0.2, 0.4, 0.6, 0.8, 1, 1.2, 1.4, 1.6, 1.8, 2]
```

Mean $1/2$ against mean $2/3$; simulation: 0.498 and 0.669.

Note:
The map to x and u has Jacobian 1, so the section at u equals zero is uniform. The map to x and v, with y equal to v times x, has Jacobian x, so the section at v equals one has density proportional to x, which normalises to 2x. A simulation with 4 million points, keeping near-diagonal points by each criterion, gives average x values of 0.498 and 0.669.

### Why, and what it means for practice {#resolution book=d-two-limits-two-answers-the-borel-kolmogorov-paradox-computed}

- $\{|Y - X| < \varepsilon\}$ is a band of constant width; $\{|Y/X - 1| < \varepsilon\}$ is a wedge whose width grows with $x$
- Each limit is correct for its own $\sigma$-field
- Kolmogorov: conditioning on a single null event is undefined; condition on a random variable

> [!QUESTION] Does this affect real methods?
> Yes. Approximate Bayesian computation converges to the posterior given the chosen summary. Two summaries sharing a level set can converge to different posteriors.

Note:
There is no contradiction. Conditional expectations given U and given V are each determined only up to null sets of their own conditioning variable, and the diagonal is such a null set for both. Kolmogorov drew this conclusion in chapter 5 of the Foundations. For approximate Bayesian computation the lesson is precise: the choice of summary statistic changes the limit, while the choice of distance on one fixed summary does not.

### Where the conditions bite {#conditions book=s-where-the-conditions-bite video=conditions}

- **Absolute continuity**: automatic here; fails for densities between singular measures, where Lebesgue decomposition is the tool
- **Standard Borel**: needed for regular conditional distributions
- **Name the variable**: $\{X = x\}$ alone underdetermines the answer
- **Finite variance**: total variance needs $\mathbb{E}[Y^2] < \infty$

Note:
These four conditions are where the hypotheses carry weight. Absolute continuity never fails in our construction, but it does when you want the density of one distribution with respect to another. Standard Borel is needed for conditional distributions to exist point by point. Naming the variable is the Borel-Kolmogorov lesson. Finite variance keeps both sides of the total variance identity defined.

# Summary

The object, its properties, and its limits.

Note:
We pull together what to keep, the results worth memorising, and the bridge to what comes next.

### Key ideas {#summary book=s-stepping-up video=where-next}

- $\mathbb{E}[X \mid \mathcal{G}]$ is defined by an integral identity and unique almost surely
- It is the $L^2$ projection: the best predictor from the information in $\mathcal{G}$
- Tower property and total variance follow from the identity
- Regular conditional distributions exist on standard Borel spaces
- Conditioning on a null set needs the random variable named, not only the level set

Note:
If the audience keeps one sentence, make it the first: conditional expectation is whatever satisfies the identity, and it is defined only up to null sets. The projection view explains why it predicts best and why variance decomposes. The last line is the Borel-Kolmogorov warning, and it applies every time someone writes the posterior at an observed continuous value.

### Results to remember {#formulas}

| Result | Statement |
|---|---|
| Definition | $\int_G \mathbb{E}[X \mid \mathcal{G}]\,dP = \int_G X\,dP$, $G \in \mathcal{G}$ |
| Tower | $\mathbb{E}[\mathbb{E}[X \mid \mathcal{H}] \mid \mathcal{G}] = \mathbb{E}[X \mid \mathcal{G}]$, $\mathcal{G} \subseteq \mathcal{H}$ |
| Total variance | $\operatorname{Var}(Y) = \mathbb{E}[\operatorname{Var}(Y \mid X)] + \operatorname{Var}(\mathbb{E}[Y \mid X])$ |
| Jensen | $\varphi(\mathbb{E}[X \mid \mathcal{G}]) \le \mathbb{E}[\varphi(X) \mid \mathcal{G}]$ |
| Bayes, densities | $\Pi(B \mid x) = \int_B f(x \mid \theta)\,\Pi(d\theta) / m(x)$ |

Note:
Five statements, each with the hypothesis that makes it true: integrability for the definition, nested sigma-algebras for the tower property, finite variance for the decomposition, convexity for Jensen, and a dominating measure for Bayes' formula. When one of those hypotheses fails, the counterexamples from earlier today show what goes wrong.

### What comes next {#whats-next}

- Today conditioned on events and $\sigma$-algebras
- Most questions concern a **number** attached to the outcome
- Next chapter: **random variables**, the measurable maps whose $\sigma(X)$ we conditioned on
- Later: posteriors with no closed form, approximated by sampling

Note:
Events are a clumsy thing to calculate with, and the next chapter makes random variables the main object. Every sigma of X we used today becomes routine there. Looking further ahead, a realistic posterior is exactly this kind of conditional distribution, usually without a closed form, and the research material picks up sampling methods that approximate it.
