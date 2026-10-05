---
title: Causal questions, as graphs
subtitle: Turning causal structure into something you can compute with
notes: |
  The undergraduate tier found confounders by inspecting a story. Today we replace inspection with a graph and an algorithm, and then ask what to do when the confounder that matters was never measured.
---

# Introduction

Two problems the potential-outcomes toolkit leaves open.

Note:
This section states the two gaps this tier fills, recalls the results we build on, and lays out the route.

### Where hand inspection stops {#hook}

- Ignorability given $X$ needs the right $X$, found by naming confounders and avoiding colliders
- That works for a handful of variables, and fails once the structure is too large to hold in mind
- It offers nothing when a confounder was **never measured**

> [!KEY]
> Today's question: how do you decide mechanically what to adjust for, and what do you do when no adjustment can work?

Note:
A pricing team with forty candidate covariates cannot reason about every path by intuition, and the undergraduate tier gave no algorithm. Worse, many real problems have an unmeasured confounder, such as motivation or health awareness, and ignorability then fails outright. This tier answers both problems: graphs for the first, and identification strategies that don't need every confounder for the second.

### What you already know {#already-know book=s-what-you-already-know}

- $\tau = \mathbb{E}[Y(1)] - \mathbb{E}[Y(0)]$ equals the difference in means under $T \perp (Y(1), Y(0))$
- Ignorability $(Y(1), Y(0)) \perp T \mid X$ and the propensity score $e(X)$
- The naive comparison splits into a causal term and selection bias
- Conditioning can create or destroy dependence: $A \perp B \mid C$
- The OLS coefficient on $T$ is causal only under further assumptions

Note:
These five results carry over unchanged. Stress the fourth, because conditioning creating dependence is the collider phenomenon, and today it gets a precise graphical rule. Every formula we derive will reduce to the undergraduate stratified estimator in the simple case, so nothing learned there is thrown away.

### The road ahead {#roadmap}

The talk moves from a model of causation to strategies that survive missing confounders.

```mermaid
flowchart LR
  A["Graphs and interventions"] --> B["d-separation and adjustment"]
  B --> C["When no adjustment set exists"]
  C --> D["Two languages and their limits"]
  D --> E["Summary"]
```

Note:
We define structural causal models and the do-operator. We read independence off a graph and derive the backdoor and frontdoor formulas. We turn to instruments, difference-in-differences, and regression discontinuity for when no adjustment set exists. We finish by reconciling graphs with potential outcomes and listing where each strategy breaks.

# Graphs and interventions

Note:
This section defines the object we compute with, a structural causal model, and the operation that defines a causal effect, intervention.

### Structural causal models {#scm video=scm book=s-structural-causal-models-and-the-do-operator}

- Endogenous variables $V_1, \dots, V_k$; exogenous noise $U$ with a joint distribution
- Structural equations $V_i = f_i(\operatorname{pa}(V_i), U_i)$
- The equations induce a directed graph, assumed acyclic

```mermaid
flowchart LR
  Z --> X
  Z --> Y
  X --> Y
```

Note:
Here is the smallest interesting model. Z depends only on its noise, X depends on Z, and Y depends on X and Z. Every argument of a structural equation becomes an incoming arrow. The equations are mechanisms, not regressions: each says how a variable is produced, and changing one leaves the others intact. That modularity is what makes intervention well defined.

### Intervening is not conditioning {#do-operator video=do-operator book=s-structural-causal-models-and-the-do-operator}

- $do(X = x)$ replaces the equation for $X$ with the constant $x$
- $P(\cdot \mid X = x)$: the subpopulation where $X$ happened to equal $x$
- $P(\cdot \mid do(X = x))$: set $X = x$ for everyone, severing arrows into $X$
- They coincide when $X$ shares no common cause with the variable of interest

> [!QUESTION] Isn't a well-specified regression the same thing as do?
> No. A regression estimates $\mathbb{E}[Y \mid X]$. Whether that equals the interventional mean depends on the graph.

Note:
In the small model, conditioning on X picks units whose Z values tend to produce that X, so part of the observed X–Y association flows through Z. Intervening cuts the Z to X arrow and keeps only the direct path. This distinction is the formal version of "a model that predicts well can be useless for deciding", which opened the chapter.

### The truncated factorisation {#truncated book=d-the-adjustment-formula-from-the-truncated-factorisation}

With independent noises, $P(v) = \prod_i P(v_i \mid \operatorname{pa}_i)$. Intervening deletes one factor:

$$P(v \mid do(X = x)) = \prod_{i:\,V_i \ne X} P(v_i \mid \operatorname{pa}_i)\Big\rvert_{X = x}$$

If the parents of $X$ are observed, summing out gives

$$P(y \mid do(x)) = \sum_z P(y \mid x, z)\,P(z), \qquad Z = \operatorname{pa}_X$$

Note:
This derivation shows where the adjustment formula comes from. Each variable contributes one factor given its parents. The intervention removes X's own factor and leaves the rest. Summing over everything except X, Y, and X's parents gives the adjustment formula with the parents as the set. It needs $P(x \mid \operatorname{pa}_X) > 0$: positivity again.

# d-separation and adjustment

Note:
This section reads conditional independence off a graph and turns it into two criteria for when an effect is identified from observational data.

## d-separation

### Three kinds of path {#three-paths video=d-separation book=s-d-separation-backdoor-and-frontdoor}

The following table shows when a path between $A$ and $B$ carries association.

| Path | Shape | Middle node not conditioned | Middle node conditioned |
|---|---|---|---|
| Chain | $A \to M \to B$ | Open | Blocked |
| Fork | $A \leftarrow M \rightarrow B$ | Open | Blocked |
| Collider | $A \rightarrow M \leftarrow B$ | Blocked | Open |

For a collider, conditioning on any descendant of $M$ also opens the path.

Note:
Memorise this table and you have d-separation. Chains and forks carry association until you condition on the middle; colliders are the reverse. The descendant clause matters in practice: conditioning on a proxy measured after a collider, such as a test result caused by a symptom, opens the path as surely as conditioning on the symptom.

### d-separation {#d-separation book=s-d-separation-backdoor-and-frontdoor}

- A path is **blocked** by $Z$ if a chain or fork on it has its middle node in $Z$, or a collider on it has neither itself nor a descendant in $Z$
- $A$ and $B$ are **d-separated** given $Z$ when every path is blocked
- d-separated if and only if the model implies $A \perp B \mid Z$

> [!QUESTION] Why does conditioning on a collider create association?
> Fixing a common effect makes one cause informative about the other.

Note:
The criterion is local per path and global over paths: one open path is enough for dependence. The equivalence on the last bullet is what makes graphs useful, because a statistical statement about independence becomes a check you can run by hand or by software. Next, we use it to decide what to adjust for.

## The backdoor criterion

### The backdoor criterion {#backdoor video=backdoor book=s-d-separation-backdoor-and-frontdoor}

$Z$ is a valid adjustment set for the effect of $X$ on $Y$ when:

1. No member of $Z$ is a descendant of $X$
2. $Z$ blocks every path between $X$ and $Y$ that starts with an arrow into $X$

$$P(Y \mid do(X=x)) = \sum_z P(Y \mid X=x, Z=z)\,P(Z=z)$$

Note:
The intervention deletes every arrow into X, so the paths that start with an arrow into X are exactly the ones that carry non-causal association. Conditioning on Z blocks those in the observed data. The first clause forbids adjusting for mediators and for colliders downstream of X. Read Y as the outcome and Z as covariates, and this is the undergraduate stratified estimator.

### Backdoor and ignorability are one claim {#backdoor-ignorability book=s-d-separation-backdoor-and-frontdoor}

- Ignorability given $X$ in potential-outcomes notation
- $X$ satisfying the backdoor criterion in a correct graph
- Same claim, two notations

> [!QUESTION] Then why bother with the graph?
> The graph shows **which** set satisfies the claim. Potential outcomes state the claim but give no search procedure.

> [!WARNING]
> The criterion is only as good as the graph. An unmeasured common cause that nobody drew makes an effect look identifiable.

Note:
Practitioners in economics and in epidemiology argue about which language to use, and this slide is the truce: on the core identification claim, they agree. The graph earns its keep as a search tool over many variables. Its weakness is that it is an assumption you write down, not something the data hand you.

### Pre-treatment does not mean safe {#m-graph book=d-when-graphs-and-independences-part-ways}

$Z$ is measured before treatment and correlated with both $X$ and $Y$, but it is a collider.

```mermaid
flowchart LR
  U1["U₁ unobserved"] --> X
  U1 --> Z
  U2["U₂ unobserved"] --> Z
  U2 --> Y
  X --> Y
```

Linear version: regressing on $X$ alone gives $\tau$; adding $Z$ gives $\tau - 0.2$.

Note:
This is the M-graph. Z looks exactly like a confounder: it comes first and correlates with treatment and outcome. But it sits as a collider on the only backdoor path, so the empty set is valid and adjusting for Z opens a path. With standard normal noise the bias is minus 0.2. The rule "adjust for every pre-treatment variable" fails here.

## The frontdoor criterion

### When the confounder is unmeasured {#frontdoor video=frontdoor book=s-d-separation-backdoor-and-frontdoor}

Smoking $X$, tar $M$, cancer $Y$, unmeasured genotype $U$.

```mermaid
flowchart LR
  U["Genotype, unmeasured"] --> X["Smoking"]
  U --> Y["Cancer"]
  X --> M["Tar"]
  M --> Y
```

Backdoor adjustment has nothing to condition on. The mediator offers a route around $U$.

Note:
The frontdoor criterion needs three things of M. It intercepts every directed path from X to Y. No unblocked backdoor path runs from X to M. And X blocks every backdoor path from M to Y. In the picture, U doesn't touch tar, and smoking reaches cancer only through tar. Those are both assumptions about missing arrows.

### The frontdoor formula {#frontdoor-formula book=s-d-separation-backdoor-and-frontdoor}

$$P(Y \mid do(X=x)) = \sum_m P(M=m \mid X=x) \sum_{x'} P(Y \mid X=x', M=m)\,P(X=x')$$

- **Inner step:** effect of $M$ on $Y$, by backdoor adjustment for $X$
- **Outer step:** effect of $X$ on $M$, unconfounded since $Y$ is a collider on the only backdoor path
- Chain the two

> [!QUESTION] Is there a potential-outcomes version?
> No standard one. Frontdoor works through the structure of mediating paths, not an independence you write on potential outcomes.

Note:
Read the formula from the inside out. The inner sum is backdoor adjustment for the effect of tar on cancer, using smoking as the adjustment set. The outer sum weights that by how smoking shifts tar, which needs no adjustment. The do-calculus assembles it in three steps: backdoor for M on Y, no adjustment for X on M, and the rule that fixing M makes setting X irrelevant.

### Checking it on a known model {#frontdoor-check book=d-the-frontdoor-formula-in-three-steps}

$U \sim \text{Bernoulli}(0.5)$, $P(X{=}1 \mid U) = 0.2 + 0.6U$, $P(M{=}1 \mid X) = 0.1 + 0.8X$, $P(Y{=}1 \mid M, U) = 0.1 + 0.5M + 0.3U$.

| Quantity | $X = 1$ | $X = 0$ | Contrast |
|---|---|---|---|
| Truth, $P(Y{=}1 \mid do(X))$ | 0.70 | 0.30 | 0.40 |
| Observational, $P(Y{=}1 \mid X)$ | 0.79 | 0.21 | 0.58 |
| Frontdoor, from $(X, M, Y)$ only | 0.70 | 0.30 | 0.40 |

Note:
The observational contrast of 0.58 is inflated by the genotype. The frontdoor formula, computed from the joint distribution of smoking, tar, and cancer alone with U marginalised out, returns the truth exactly. The formula is fragile in a specific way: if U also affects M, or X has a direct arrow to Y, it fails, and neither can be tested from the observed distribution.

# When no adjustment set exists

Note:
This section covers three strategies that substitute a source of as-good-as-random variation for the missing confounder: instruments, difference-in-differences, and regression discontinuity.

## Instrumental variables

### Four conditions for an instrument {#instrument video=instrument book=s-instrumental-variables-and-the-local-average-treatment-effect}

```mermaid
flowchart LR
  Z["Instrument Z"] --> T["Treatment T"]
  T --> Y["Outcome Y"]
  U["Unmeasured U"] --> T
  U --> Y
```

- **Relevance:** $Z$ moves $T$; **exclusion:** no path $Z \to Y$ except through $T$
- **Independence:** $Z$ as good as random; **monotonicity:** no defiers

Note:
A classic instrument is a randomised encouragement, such as an invitation to a programme, where people can still decline. Relevance is testable from the first stage. Exclusion and independence are not, and they are where instrument arguments are won or lost. Monotonicity says nobody does the opposite of what the instrument pushes them towards.

### Who the instrument moves {#compliance book=s-instrumental-variables-and-the-local-average-treatment-effect}

| Type | $T$ when $Z = 0$ | $T$ when $Z = 1$ |
|---|---|---|
| Complier | 0 | 1 |
| Always-taker | 1 | 1 |
| Never-taker | 0 | 0 |
| Defier (ruled out) | 1 | 0 |

> [!QUESTION] Can I tell which type a given person is?
> No. Each person shows one value of $Z$, so you see one column. Types are identified only as population shares.

Note:
This is the fundamental problem again, now for treatment uptake. Someone treated under Z equals 1 could be a complier or an always-taker. The point of the table is that only compliers' treatment varies with the instrument, so only their outcomes can carry information about the effect. That is why the next estimate is local.

### The local average treatment effect {#late video=late book=s-instrumental-variables-and-the-local-average-treatment-effect}

$$\hat\tau_{\text{LATE}} = \frac{\operatorname{Cov}(Y, Z)}{\operatorname{Cov}(T, Z)}$$

- Imbens and Angrist (1994): under the four conditions, this is the average effect **among compliers**
- Silent on always-takers, never-takers, and the population average
- Illustration: half are compliers with effect 2, so the ratio is $(0.5 \times 2)/0.5 = 2$

> [!WARNING]
> If defiers exist, the ratio need not describe any well-defined subpopulation.

Note:
The Wald ratio rescales the instrument's effect on the outcome by its effect on uptake. In this illustration, always-takers and never-takers have effects of 5 and 1, and the population average is 2.3, yet the estimate says 2, because only compliers move. Stress to the room that a LATE answers a policy question about people at the margin of the instrument, which may or may not be the question they have.

## Quasi-experimental designs

### Difference-in-differences {#did video=did book=s-quasi-experimental-designs}

$$\hat\tau_{\text{DiD}} = (\bar Y_{\text{treated, post}} - \bar Y_{\text{treated, pre}}) - (\bar Y_{\text{control, post}} - \bar Y_{\text{control, pre}})$$

Illustration: control 20 to 22; treated 24 to 29; parallel path to 26. Effect $5 - 2 = 3$.

```mermaid
xychart-beta
  title "Treated, counterfactual, control"
  x-axis ["Pre", "Post"]
  y-axis "Outcome" 18 --> 30
  line [24, 29]
  line [24, 26]
  line [20, 22]
```

Note:
The top line is the treated group, the middle line is where it would have gone under parallel trends, and the bottom line is the control. The gap at the post period between the top two lines is the effect on the treated. Card and Krueger compared fast-food employment in New Jersey, which raised its minimum wage, with neighbouring Pennsylvania, which did not.

### Parallel trends {#parallel-trends book=s-quasi-experimental-designs}

- Identifies the average effect **on the treated**
- Assumption: absent treatment, both groups would have moved by the same amount
- It concerns a post-treatment counterfactual that is never observed

> [!QUESTION] Doesn't a pre-period plot prove parallel trends?
> No. Similar pre-treatment trends are suggestive, not decisive. The assumption is about the period you can't see.

Note:
Pre-trend plots are standard and useful, but they test a neighbouring claim, not the one the estimate needs. A policy adopted because a region was about to diverge breaks parallel trends exactly when it matters. With staggered adoption there is a further problem in the standard regression, which we'll come to at the end.

### Regression discontinuity {#rd video=rd book=s-quasi-experimental-designs}

Treated when the running variable $R$ crosses a cutoff $c$:

$$\tau_{\text{RD}} = \lim_{r \downarrow c} \mathbb{E}[Y \mid R = r] - \lim_{r \uparrow c} \mathbb{E}[Y \mid R = r]$$

```mermaid
xychart-beta
  title "Illustration: a jump of 1.2 at c = 0"
  x-axis "R" ["-1.0", "-0.8", "-0.6", "-0.4", "-0.2", "0", "0.2", "0.4", "0.6", "0.8", "1.0"]
  y-axis "E[Y given R]" 0 --> 4.5
  bar [1.2, 1.36, 1.52, 1.68, 1.84, 3.2, 3.36, 3.52, 3.68, 3.84, 4.0]
```

Note:
Think of a scholarship given above an exam score, or a credit limit above a score threshold. The design compares units either side of the cutoff. It is valid when both potential-outcome regressions are continuous at c, so nothing else jumps there. The chart draws noise-free means. In a noisy simulation with the same true jump of 1.2, straight lines fitted within half a unit of the cutoff estimate 1.29. It identifies the effect at the cutoff only.

# Two languages and their limits

Note:
This section reconciles the graphical and potential-outcome languages, then lists, strategy by strategy, the place each one breaks.

### Two languages, one object {#two-languages video=two-languages book=s-two-languages-one-object}

| Idea | Potential outcomes | Graphs |
|---|---|---|
| Well-defined intervention | Consistency, $Y = Y(T)$ | $do(X = x)$ sets $X$ for everyone |
| No confounding given a set | Ignorability given $X$ | Backdoor criterion |
| Effect through a mediator | No standard form | Frontdoor criterion |
| Overlap | Positivity, $0 < e(X) < 1$ | No counterpart in the graph |

Note:
Read across each row. The first two rows say the languages agree on the core commitments. The third shows a genuinely graphical idea. The fourth is the subtle one and gets its own slide. Practitioners switch languages by task: graphs to decide what to adjust for, potential outcomes to state an estimand and assignment mechanism without drawing every variable.

### Positivity has no arrow {#positivity book=s-two-languages-one-object}

- A graph records which variables may affect which
- It does not record whether every stratum holds treated and untreated units
- An equation for $T$ with its own noise can still assign a stratum with probability one
- The adjustment formula evaluates $P(Y \mid T = t, X = x)$, undefined where $P(T = t \mid X = x) = 0$

> [!QUESTION] So can a graph analysis skip the overlap check?
> No. Positivity is still needed. You check it in the data, not in the graph.

Note:
This is the one place the graphical language can lull you. A clean backdoor set on paper does not guarantee the conditional distributions you need exist. Check propensity score overlap in the data, exactly as in the undergraduate tier, before trusting any adjustment formula.

### Where the conditions bite: graphs and instruments {#bite-one video=where-bite book=s-where-the-conditions-bite}

- **Backdoor:** silent about confounders nobody drew; the graph is an assumption, not a fact read from data
- **Monotonicity:** a substantive claim, not a technicality
- With two-sided noncompliance some units may defy the instrument
- Then the Wald ratio can take a value with no causal interpretation

Note:
Each strategy rests on an untestable structural claim, and this slide and the next name them. For graphs it is the absence of arrows. For instruments it is exclusion and monotonicity. When a stakeholder asks how confident you are in an estimate, the honest answer names which of these assumptions it rests on.

### Where the conditions bite: designs {#bite-two book=s-where-the-conditions-bite}

- **Parallel trends:** uncheckable in the period that matters
- **Staggered two-way fixed effects:** uses already-treated units as controls; Goodman-Bacon (2021) shows bias when effects change over time, even under parallel trends
- **Regression discontinuity:** fails when units can manipulate which side of the cutoff they land on

> [!QUESTION] How would I spot manipulation at a cutoff?
> Look for bunching: too many units right past the threshold suggests sorting, and comparability breaks.

Note:
The staggered-adoption problem catches many applied analyses, because the regression looks standard. With two cohorts treated in periods 2 and 3, the regression gives the first cohort's period-3 effect a weight of minus one half. Effects of 1, 4, and 1 in the three treated cells, all positive, give an estimate of minus 0.5. For discontinuities, a pile-up of units right above an eligibility threshold, such as incomes right under a benefit cutoff, is the classic sign that the groups either side are no longer comparable.

# Summary

Note:
We close with the key ideas, the formulas, a strategy guide, and what comes next.

### Key ideas {#key-ideas video=where-next}

- Intervening replaces a structural equation; conditioning restricts a population
- d-separation reads independence off a graph; colliders block until conditioned on
- The backdoor criterion picks an adjustment set; frontdoor routes through a mediator
- Instruments identify an effect for compliers; DiD for the treated; RD at the cutoff
- Every strategy rests on structural claims the data cannot test

Note:
Stress the fourth line: each quasi-experimental strategy answers a narrower question than the average treatment effect, and the population it describes must match the decision. The last line is the professional habit to take away: state the assumption your estimate rests on, every time.

### Formulas to remember {#formulas-recap}

| Strategy | Identifying formula |
|---|---|
| Backdoor | $\sum_z P(Y \mid x, z)P(z)$ |
| Frontdoor | $\sum_m P(m \mid x)\sum_{x'} P(Y \mid x', m)P(x')$ |
| Instrument | $\operatorname{Cov}(Y, Z) / \operatorname{Cov}(T, Z)$ |
| DiD | $\Delta\bar Y_{\text{treated}} - \Delta\bar Y_{\text{control}}$ |
| RD | jump in $\mathbb{E}[Y \mid R]$ at $c$ |

Note:
Five formulas, five estimands. Backdoor gives the population effect, frontdoor too under its stricter graph. The Wald ratio gives the compliers' effect, DiD the effect on the treated, and RD the effect at the cutoff. When reporting any of them, name the estimand along with the number.

### Which strategy, when {#which-when}

A guide when ignorability is in doubt.

```mermaid
flowchart TD
  G["Draw the causal graph"] --> B{"Backdoor set observed?"}
  B -->|yes| A["Adjust: stratify, weight, or regress"]
  B -->|no| F{"Mediator meets frontdoor?"}
  F -->|yes| FD["Frontdoor formula"]
  F -->|no| I{"Credible instrument?"}
  I -->|yes| L["LATE for compliers"]
  I -->|no| Q["Look for a policy change or cutoff: DiD or RD"]
```

Note:
Start by drawing the graph, because it forces the assumptions into the open. If a backdoor set is observed, adjust and check positivity. If not, look for a mediator meeting the frontdoor conditions, then for an instrument, then for a natural experiment. If none exists, say so: an honest "not identified" beats a confident wrong number.

### What's next {#whats-next book=s-stepping-up}

- The research tier: fit the propensity score or outcome model with machine learning, using Neyman orthogonality and cross-fitting
- Heterogeneous effects: from an average to learning who should be treated
- The next chapter, **Data in time**: causal reasoning assumed interchangeable observations, and observations that arrive in order are not

Note:
Every method today assumed the estimation step was easy once identification was settled. The research tier shows why plugging flexible models into these formulas goes wrong and how to fix it. The next chapter questions an assumption we leaned on throughout: exchangeable units. Observations in time are dependent, and that changes both estimation and causal claims.
