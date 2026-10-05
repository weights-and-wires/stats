---
title: Random variables, as measurable maps
subtitle: Laws, Radon-Nikodym densities, the Lebesgue decomposition, and Skorokhod
notes: |
  The undergraduate level patched a mass function and a density together whenever a distribution mixed both. Today we replace the patch with one object, the law of a measurable map, and ask what kinds of laws there really are.
---

# Introduction

What the two recipes are secretly instances of.

Note:
Start from the gap the undergraduate level left open, then lay out the four results that close it.

### Is "discrete plus continuous" the whole story? {#hook video=what-is-missing book=s-what-you-already-know}

- The rainfall patch, $F = p_0 + (1 - p_0)G$, was a guess that worked
- No reason yet to believe jumps and slopes are the only ingredients
- No account of what a density *is* without a reference measure
- At work: fractal return models and generative models hit both gaps

> [!KEY]
> Mass functions and densities are one object, against two reference measures.

Note:
The undergraduate tier handled rainfall by gluing a jump to a smooth curve. That works, but it raises two questions a careful listener should ask. Are jumps and slopes the only two ingredients? And what is a density, formally, when nothing tells you what to differentiate against? This session answers both, and the answers matter in practice: some fractal models of returns have a third ingredient, and generative models live on the density question.

### What you already know {#already-know book=s-what-you-already-know}

- A random variable is a function on outcomes; $F(x) = P(X \le x)$
- $F$ is non-decreasing, right-continuous, with limits 0 and 1
- Discrete: $\sum_x p(x) = 1$; continuous: $\int f = 1$ and $P(X = x) = 0$
- The cdf method gives the law of $g(X)$
- A mixed law combines a jump with continuous growth

Note:
A quick recap of the undergraduate tier. Everything on this slide stays true; we are going to explain it from one definition rather than add to it. Keep the properties of F in mind, because the first section shows why F carries the entire law, and the last section reuses the inverse of F.

### The road ahead {#roadmap}

1. **Measurable maps:** the law, and why $F$ determines it
2. **Radon-Nikodym densities:** one definition for $p$ and $f$
3. **The Lebesgue decomposition:** three kinds of law, not two
4. **Skorokhod representation:** coupling through one uniform
5. **Where the conditions bite**, then the **summary**

Note:
Here is the route. We define a random variable as a measurable map and its law as a pushforward measure. Then densities become Radon-Nikodym derivatives, which unifies the two recipes. The Lebesgue decomposition shows a third kind of law, with the Cantor distribution as the example. Skorokhod's theorem closes the session by reusing the inverse cdf.

# Random variables as measurable maps

The law, and the function that pins it down.

Note:
This section fixes the probability space, defines the law of X, and proves that the distribution function determines that law.

### A measurable map {#measurable-map video=measurable-map book=s-the-random-variable-as-a-measurable-map}

Fix a probability space $(\Omega, \mathcal{F}, P)$. A random variable is $X : \Omega \to \mathbb{R}$ with

$$X^{-1}(B) \in \mathcal{F} \quad \text{for every Borel set } B$$

- Measurability makes $P(X \in B)$ a well-defined number for every $B$

> [!QUESTION] Will I ever meet a function that isn't measurable?
> Rarely. Continuous maps, and sums, products, limits, and compositions of measurable maps, stay measurable.

Note:
The definition asks one thing: the preimage of every Borel set is an event. That is exactly what you need for the probability of X landing in B to make sense. In applied work the condition is almost never the obstacle, because measurability survives every operation you build models from. Its role is in proofs, where it guarantees the objects you write down exist.

### The law is a pushforward {#law book=s-the-random-variable-as-a-measurable-map}

$$P_X(B) = P\big(X^{-1}(B)\big), \qquad P_X = P \circ X^{-1}$$

```mermaid
flowchart LR
  O["(Ω, 𝓕, P)"] --> X["Measurable map X"]
  X --> R["(ℝ, 𝓑, P_X)"]
  R --> F["F(x) = P_X of the half-line up to x"]
```

- Once $P_X$ is in hand, $\Omega$ drops out of every calculation

Note:
X carries the measure P forward onto the real line. The result, the law of X, is a measure on the Borel sets. Stress the last bullet: every statement about X's distribution is a statement about this measure, and the original probability space becomes scaffolding. The distribution function is the law evaluated on one family of sets, the half-lines. The next slide shows why that one family is enough.

### F determines the law {#f-determines video=f-determines book=s-the-random-variable-as-a-measurable-map}

- Half-lines form a $\pi$-system: $(-\infty, x] \cap (-\infty, y] = (-\infty, \min(x, y)]$
- They generate $\mathcal{B}$
- $\{B : P(B) = Q(B)\}$ is a $\lambda$-system
- Dynkin's $\pi$-$\lambda$ theorem: agreement on the half-lines gives agreement on $\mathcal{B}$

> [!KEY]
> One real function, $F$, carries the whole measure $P_X$.

Note:
Here is the argument in four lines. The half-lines are closed under intersection and generate the Borel sets. The sets where two measures agree form a lambda-system: closed under proper differences and increasing unions. Dynkin's theorem says a lambda-system containing a pi-system contains the sigma-field it generates. So two laws with the same F are the same law. That is why the subject can be organised around one function of one real variable.

### Why the generator must be a π-system {#pi-system book=d-why-f-determines-the-law-and-why-the-generating-class-must-be-a-system}

On $\Omega = \{1, 2, 3, 4\}$: $P$ uniform; $Q$ puts $1/2$ on each of 2 and 3.

- $\{\{1, 2\}, \{1, 3\}\}$ generates every subset
- Both give each generating set probability $1/2$
- Yet $P(\{1\}) = 1/4 \ne 0 = Q(\{1\})$

> [!QUESTION] Isn't agreeing on a generating class enough?
> No. The missing intersection $\{1\}$ is exactly where they disagree.

Note:
This counterexample shows the hypothesis is doing real work. The two sets generate the full power set, because their intersection is the singleton 1 and the rest follow by differences and complements. Both measures agree on the two generators, yet differ on the singleton. A lambda-system is not closed under intersection, so agreement does not propagate to the sets you never checked.

# Densities as Radon-Nikodym derivatives

One definition behind $p$ and $f$.

Note:
This section shows that a mass function and a density are the same construction with different reference measures.

### Dominating measures and the theorem {#radon-nikodym video=radon-nikodym book=s-densities-as-radon-nikodym-derivatives}

$P_X \ll \mu$ means $\mu(A) = 0 \implies P_X(A) = 0$. Then Radon-Nikodym gives $f = dP_X/d\mu$, unique up to $\mu$-null sets, with

$$P_X(A) = \int_A f \, d\mu \qquad \text{for every measurable } A$$

> [!QUESTION] So what does $f(x)$ at one point mean?
> On its own, nothing. Changing $f$ on a $\mu$-null set gives the same law.

Note:
Absolute continuity says the reference measure sees every set the law can charge. Under that condition, the Radon-Nikodym theorem hands you a density, unique up to sets the reference measure ignores. Stress the consequence in the callout. A density is an equivalence class, so its value at a single point is not meaningful against Lebesgue measure. Only integrals of it are.

### Two reference measures, one object {#two-measures book=s-densities-as-radon-nikodym-derivatives}

| Choice of $\mu$ | $f = dP_X/d\mu$ is | $\int_A f\,d\mu$ is |
|---|---|---|
| Lebesgue measure | the ordinary density | $\int_A f(x)\,dx$ |
| Counting measure on a countable set | the mass function | $\sum_{x \in A} f(x)$ |
| Lebesgue $+\ \delta_0$ | $p_0$ at 0, $(1 - p_0)g$ on $(0, \infty)$ | rainfall probabilities |

> [!QUESTION] Does the rainfall law have a density, then?
> Yes, against Lebesgue measure plus a point mass at 0.

Note:
The first two rows are the two recipes from earlier levels. Integrating against counting measure is summation, so the mass function is a Radon-Nikodym derivative too. The third row is our own illustration of the payoff: the mixed rainfall law, which had no single recipe, has an honest density once the reference measure includes a point mass at zero. One theorem replaces two recipes and a patch.

### The density depends on μ; likelihood ratios don't {#reference-measure book=d-dominating-measures-and-what-they-mean-for-statistical-models}

Bernoulli($p$) against counting measure on $\{0, 1\}$: $p^x(1-p)^{1-x}$. Against $\nu = (\delta_0 + \delta_1)/2$: $2p^x(1-p)^{1-x}$.

- Chain rule: $dP/d\nu = (dP/d\mu)(d\mu/d\nu)$
- The factor $d\mu/d\nu$ is free of $p$, so it cancels in $f_{\theta_1}/f_{\theta_0}$

> [!QUESTION] Which one is "the" likelihood?
> Either. Likelihoods are defined up to a factor free of the parameter.

Note:
Change the reference measure and the density changes by a factor. That sounds alarming for statistics, which is built on densities. It is harmless because the factor does not involve the parameter, so it cancels in every likelihood ratio. This is why the likelihood chapter can speak of the likelihood up to a constant.

# The Lebesgue decomposition

Three kinds of law, not two.

Note:
This section replaces the rainfall guess with a theorem, then builds the third kind of law explicitly.

## Three parts

### The theorem {#decomposition video=decomposition book=s-the-lebesgue-decomposition}

Every probability measure on $(\mathbb{R}, \mathcal{B})$ decomposes uniquely as

$$P_X = a\,P_{\text{disc}} + b\,P_{\text{ac}} + c\,P_{\text{sc}}, \qquad a + b + c = 1$$

- **Atomic:** concentrated on a countable set; a mass function
- **Absolutely continuous:** an ordinary Lebesgue density
- **Singular continuous:** no atoms, yet on a Lebesgue-null set, so no density

Note:
Here is the theorem that replaces the guess. Every law splits uniquely into three parts. The first two are familiar. The third is new to this audience: it puts zero probability on every point, like a continuous law, but it lives on a set Lebesgue measure cannot see, so it has no density either. The proof goes in two steps: strip off the atoms, then split the rest with the Lebesgue decomposition theorem, a corollary of Radon-Nikodym.

### Classifying a law {#classify book=s-the-lebesgue-decomposition}

```mermaid
flowchart TD
  P["A law on ℝ"] --> Q1{"Any atoms?"}
  Q1 -- yes --> A["Atomic part: jumps of F"]
  Q1 -- "rest" --> Q2{"Lebesgue density?"}
  Q2 -- yes --> B["Absolutely continuous part"]
  Q2 -- "rest" --> C["Singular continuous part"]
```

> [!WARNING]
> A continuous $F$ rules out atoms, not the singular part.

Note:
Read the diagram as a procedure. First remove the atoms; they are the jumps of F, and there are at most countably many. What remains has a continuous distribution function. Of that, the part with a Lebesgue density is absolutely continuous, and whatever is left is singular. The warning is the common slip: continuity of F does not give you a density.

## The Cantor distribution

### Building it from coin flips {#cantor-set video=cantor-set book=s-the-lebesgue-decomposition}

$$X = \sum_{i=1}^{\infty} D_i\, 3^{-i}, \qquad D_i \in \{0, 2\} \text{ with equal probability, independent}$$

- Each flip picks the left or right third; the middle third is never used
- After $n$ steps, $X$ lies in $2^n$ intervals of total length $(2/3)^n \to 0$
- No atoms: $P(X = x) \le 2^{-n}$ for every $n$

Note:
Flip a fair coin for each base-three digit, choosing 0 or 2, never 1. The first flip puts X in the left or right third of the unit interval, the second in a third of that, and so on. After n steps the remaining set has length two-thirds to the n, which goes to zero. So X lives on the Cantor set, a Lebesgue-null set, yet no single point has positive probability.

### The Cantor function {#cantor-function video=cantor-function book=s-the-lebesgue-decomposition}

Continuous, rising from 0 to 1, and flat on every removed interval.

```mermaid
xychart-beta
  title "Cantor function, the devil's staircase"
  x-axis "x" [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1]
  y-axis "F(x)" 0 --> 1
  line [0, 0.125, 0.2, 0.25, 0.25, 0.333, 0.4, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.6, 0.667, 0.75, 0.75, 0.8, 0.875, 1]
```

Note:
This is the distribution function of the Cantor law, often called the devil's staircase. It sits at one half across the whole middle third, at one quarter and three quarters on the next removed intervals, and so on at every scale. The plotted points are sampled at steps of 0.05, so the fine structure is smoothed. It never jumps, so there are no atoms, and it is flat almost everywhere.

### No density, full stop {#no-density video=no-density book=s-distributions-with-no-density-at-all}

- If $P_X(A) = \int_A f\,d\lambda$, then $P_X(C) = 0$, since $\lambda(C) = 0$
- But $P_X(C) = 1$: contradiction
- Differentiating $F$ gives $F'(x) = 0$ almost everywhere

> [!QUESTION] Can't I take $F'$ as the density anyway?
> It integrates to the zero measure, which contradicts $F$ rising from 0 to 1.

Note:
The proof is two lines. A density against Lebesgue measure would give the Cantor set probability zero, because the set has length zero, yet X lands there with probability one. The undergraduate trick fails silently: the derivative exists almost everywhere and equals zero, so treating it as the density would erase the whole law. No error message warns you.

### Singular laws are not exotic {#not-exotic book=d-singular-distributions-constructed-and-proved}

- Biased binary digits give a singular law with a **strictly increasing** cdf
- Two singular laws can sum to Uniform(0, 1)
- If $X$ has a density and $Y$ is independent, $X + Y$ has density $z \mapsto \mathbb{E}[f_X(z - Y)]$

> [!QUESTION] Does this happen outside a textbook?
> Yes. Some fractal and multifractal models of financial returns have singular components.

Note:
Three facts remove the impression that singular laws are a curiosity. A singular cdf can be strictly increasing, with no flat stretches you could spot by eye. Singularity is not preserved under sums. And adding independent noise with a density always produces a density, which is why Gaussian smoothing is a standard proof device and why diffusion models add noise first.

# Skorokhod representation

Coupling a whole sequence through one uniform draw.

Note:
The last result reuses the inverse cdf from the undergraduate level to turn convergence in distribution into almost-sure convergence.

### The problem {#skorokhod-problem book=s-skorokhod-representation}

- $X_n \xrightarrow{d} X$ is a statement about laws: $P_{X_n} \to P_X$
- It says nothing about $X_n$ and $X$ sharing a probability space
- Pathwise arguments, such as $g(X_n) \to g(X)$ almost surely, have no target

> [!QUESTION] Why not argue with distributions directly?
> You can, but pathwise proofs are often one line, and the coupling makes them legal.

Note:
Convergence in distribution only compares laws. The variables might live on different probability spaces, so a statement like "X n converges to X for almost every outcome" does not even parse. That blocks the simplest kind of argument, applying a function path by path. Skorokhod's theorem builds copies that do live together and do converge pathwise.

### The generalised inverse {#generalised-inverse video=generalised-inverse book=s-skorokhod-representation}

$F^{-1}(u) = \inf\{x : F(x) \ge u\}$. Example: density 0.3 on $[0, 1)$, atom 0.3 at 1, flat on $[1, 2]$, density 0.4 on $(2, 3]$.

```mermaid
xychart-beta
  title "Generalised inverse of a mixed F"
  x-axis "u" [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
  y-axis "F⁻¹(u)" 0 --> 3
  line [0.333, 0.667, 1, 1, 1, 1, 2.25, 2.5, 2.75]
```

Note:
To couple through one uniform, you need an inverse that survives jumps and flat stretches. The infimum definition does both. Across the jump of F, from 0.3 to 0.6, the inverse stays at 1. Where F is flat, from 1 to 2, the inverse skips the whole interval and jumps from 1 to 2 as u passes 0.6. The plotted line joins sampled points, so the jump appears as a steep segment.

### The theorem on the line {#skorokhod video=skorokhod book=s-skorokhod-representation}

If $X_n \xrightarrow{d} X$, there are $Y_n \stackrel{d}{=} X_n$ and $Y \stackrel{d}{=} X$ on one space with $Y_n \to Y$ almost surely.

$$U \sim \text{Uniform}(0, 1), \qquad Y_n = F_n^{-1}(U), \quad Y = F^{-1}(U)$$

- $F_n \to F$ at continuity points gives $F_n^{-1}(u) \to F^{-1}(u)$ wherever $F^{-1}$ is continuous
- $F^{-1}$ is monotone, so $U$ avoids its countably many jumps

Note:
On the real line the construction is the inverse transform run on a shared uniform. Each Y n has the right law by the probability integral transform. Convergence of the distribution functions at continuity points gives convergence of the inverses at continuity points of the limit inverse. A monotone function has at most countably many jumps, and a uniform draw misses them with probability one.

### Example: a grid converging to a uniform {#skorokhod-example book=d-the-quantile-coupling-skorokhod-on-the-line-proved}

$X_n$ uniform on $\{1/n, 2/n, \dots, 1\}$, so $X_n \xrightarrow{d}$ Uniform(0, 1).

$$Y_n = F_n^{-1}(U) = \frac{\lceil nU \rceil}{n}, \qquad |Y_n - U| \le \frac{1}{n}$$

> [!TIP]
> The coupling makes the continuous mapping theorem one line: $g(Y_n) \to g(Y)$ almost surely.

Note:
Here is the construction on a case you can check by hand. F n reaches k over n exactly at k over n, so the smallest grid point with F n at least u is the ceiling of n u, over n. Every Y n is within one over n of the same U, so the sequence converges for every draw. With that coupling, the continuous mapping theorem follows from pathwise continuity of g.

# Where the conditions bite

Each assumption can fail without an error message.

Note:
Three conditions carried this session. Each one can fail quietly, so name them before the summary.

### Absolute continuity and the π-system {#conditions video=conditions book=s-where-the-conditions-bite}

- **Absolute continuity is an assumption.** Computing $F'$ and calling it the density drops any singular component
- **The generating class must be a $\pi$-system.** Checking agreement on a weaker class can miss real differences

> [!QUESTION] How would I notice a singular component in data?
> Not from $F'$ alone. Check whether $\int F'$ recovers $F$; a shortfall is the singular part or atoms.

Note:
The first condition bites in modelling. If a model has a singular piece, the derivative of F silently loses it. The callout gives a test you can run on a model's distribution function: integrate the derivative and compare with F. Any shortfall belongs to atoms or to a singular part. The second condition bites when comparing distributions: agreement on a class that is not closed under intersection proves nothing.

### Skorokhod needs separability {#polish book=s-where-the-conditions-bite}

- On $\mathbb{R}$ the coupling is explicit, through quantiles
- In general a Polish space is the usual setting; any separable metric space suffices
- Without that structure, weak convergence need not admit an almost-sure coupling

> [!QUESTION] Does this matter for function-valued data?
> Yes. Spaces of paths or curves need checking before you couple.

Note:
The quantile construction uses the order of the real line twice: to define the inverse and to compare values. A general space has no quantile function, so the general theorem is stated for a Polish space, or any separable metric space. Separability is what does the work, because it supplies the countable partitions the proof needs. For processes and curves, check the space before you lean on an almost-sure coupling.

# Summary

What to keep, and where it leads.

Note:
Collect the four results, the formulas behind them, and how to classify a law in practice.

### Key ideas {#key-ideas}

- A random variable is a measurable map; its law is the pushforward $P \circ X^{-1}$
- $F$ determines the law, because half-lines form a generating $\pi$-system
- Mass functions and densities are both Radon-Nikodym derivatives
- Every law is atomic plus absolutely continuous plus singular continuous
- Skorokhod couples $X_n \xrightarrow{d} X$ through one uniform

Note:
Here is what to keep. The law is the object; the probability space is scaffolding. F carries the whole law. A density is a Radon-Nikodym derivative, so the two recipes are one. There are three kinds of law, and the Cantor distribution shows the third is real. Skorokhod's theorem turns convergence in distribution into almost-sure convergence on a shared space.

### Results to remember {#formulas}

| Result | Statement |
|---|---|
| Law | $P_X(B) = P(X^{-1}(B))$ |
| Radon-Nikodym | $P_X(A) = \int_A f\,d\mu$ when $P_X \ll \mu$ |
| Lebesgue decomposition | $P_X = aP_{\text{disc}} + bP_{\text{ac}} + cP_{\text{sc}}$ |
| Generalised inverse | $F^{-1}(u) = \inf\{x : F(x) \ge u\}$ |
| Skorokhod on $\mathbb{R}$ | $Y_n = F_n^{-1}(U) \to F^{-1}(U)$ almost surely |

Note:
These five statements are the backbone of the session. Each comes with its condition: a dominating measure for Radon-Nikodym, a pi-system for uniqueness, continuity points for Skorokhod. When you quote one of these results in a proof, quote its condition with it.

### Which description fits {#which-description}

```mermaid
flowchart TD
  L["Law of X"] --> A{"Countable support?"}
  A -- yes --> PM["Density against counting measure"]
  A -- no --> B{"Absolutely continuous?"}
  B -- yes --> LD["Density against Lebesgue"]
  B -- no --> C["Mixed or singular: use F"]
  C --> D["Find a dominating μ, or work with F directly"]
```

Note:
Here is the practical decision. If the law sits on a countable set, use a mass function. If it is absolutely continuous, use an ordinary density. Otherwise, the distribution function always works, and you can often find a dominating measure, such as Lebesgue plus point masses, that restores a density. A singular continuous part has no density against Lebesgue measure, so work with F there.

### What comes next {#where-next video=where-next book=s-stepping-up}

- Next chapter: expectation, an integral of $X$ against its law
- Research tier: laws on manifolds and function spaces, with no canonical dominating measure
- Generative models reuse change of variables and the inverse transform
- Sampling discrete variables inside gradient training meets the differentiability question

Note:
Close by looking forward. The next chapter defines expectation, and in this framework it is an integral against the law you met today. The research tier drops the comfort of the real line, where Lebesgue and counting measure were always on hand. Generative modelling is where these ideas are most active, from normalising flows to the reparameterisation trick.
