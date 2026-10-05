---
title: Causal questions, with potential outcomes
subtitle: When does a difference in group means equal the effect of an intervention?
notes: |
  The school tier argued that random assignment licenses a causal comparison. Today we write down what a causal effect is, prove when a difference in means recovers it, and see exactly what goes wrong when it doesn't.
---

# Introduction

From "the coin makes the groups alike" to a proof.

Note:
This section frames the question with a scenario from work, recalls the tools we need, and lays out the route.

### A number nobody has written down {#hook}

- A coding bootcamp's graduates earn more than people who didn't enrol
- Applicants with prior programming experience enrol more **and** earn more anyway
- How much of the gap is the bootcamp?
- To answer, we need "the bootcamp's effect on this person" as a number

> [!KEY]
> Today's question: when does a difference in group means equal the average effect of intervening?

Note:
Open with the bootcamp, because it is the worked example we finish on and because every training or marketing team faces the same question. The school tier never defined the effect for one person; it relied on the scenario. This tier gives that definition, and one formal object explains both why individual effects are unknowable and why the average is learnable.

### What you already know {#already-know book=s-what-you-already-know}

- Linearity: $\mathbb{E}[aX + bY] = a\mathbb{E}[X] + b\mathbb{E}[Y]$, with no independence needed
- Independence $X \perp T$: knowing one says nothing about the other's distribution
- Correlation is silent on which variable, if either, causes the other
- Least squares fits a line whether or not the relationship is causal
- Bias does not shrink as the sample grows

Note:
Five facts carry the whole talk. Stress the last two. The previous chapter chose models for prediction, and a least-squares fit predicts happily whether or not it is causal. And bias, unlike noise, survives any sample size, which is why the confounded comparisons we meet today cannot be rescued with more data.

### The road ahead {#roadmap}

The talk climbs from a definition to a full adjustment workflow.

```mermaid
flowchart LR
  A["Potential outcomes"] --> B["What randomisation buys"]
  B --> C["Confounding and adjustment"]
  C --> D["Design and assumptions"]
  D --> E["Bootcamp example"]
  E --> F["Summary"]
```

Note:
We define potential outcomes and the fundamental problem. We prove the randomisation identity. We split a confounded comparison into an effect and a bias, then remove the bias with ignorability, stratification, and regression, and meet the collider trap. We look at better experimental designs and at the assumptions behind everything. Then we work the bootcamp.

# Potential outcomes

Note:
This section introduces the single formal object of the chapter: two outcomes per unit, only one ever observed.

### Two outcomes per unit {#two-outcomes video=two-outcomes book=s-potential-outcomes-and-the-fundamental-problem}

Fix a unit, such as a patient, and a binary treatment $T \in \{0, 1\}$.

- $Y(1)$: the outcome the unit would show under treatment
- $Y(0)$: the outcome it would show without treatment
- Both exist before anyone assigns a treatment

The **individual treatment effect** is $Y(1) - Y(0)$.

Note:
Insist that both potential outcomes are fixed properties of the unit, like height, before the treatment decision is made. The treatment choice only decides which one we get to see. The individual effect is their difference, and it can differ from unit to unit. Next, what the data actually record.

### What the data show {#one-observed video=one-observed book=s-potential-outcomes-and-the-fundamental-problem}

$$Y = T\,Y(1) + (1 - T)\,Y(0)$$

- A treated unit shows $Y(1)$; an untreated unit shows $Y(0)$
- This is **consistency**
- It rules out hidden versions of the treatment and one unit's outcome depending on another's treatment (**SUTVA**)

> [!QUESTION] Is SUTVA ever violated at work?
> Often. In a marketplace test, treated sellers can take sales from control sellers, so control outcomes depend on who was treated.

Note:
The formula looks like bookkeeping, but it is an assumption doing real work. It says there is one treatment, not several versions, and that my outcome depends only on my treatment. Marketplace and social-network experiments break the second part constantly. When that happens, potential outcomes are no longer two numbers per unit, and everything after this slide needs rethinking.

### The fundamental problem {#fundamental-problem book=s-potential-outcomes-and-the-fundamental-problem}

For any one unit, exactly one of $Y(1)$ and $Y(0)$ is ever observable.

| Unit | $T$ | $Y(1)$ | $Y(0)$ |
|---|---|---|---|
| 1 | 1 | seen | ? |
| 2 | 0 | ? | seen |
| 3 | 1 | seen | ? |

> [!QUESTION] Why not give one patient both treatments, one after the other?
> The second measurement is on a changed patient at a later time. You swap the problem for an assumption about no carryover.

Note:
This is the fundamental problem of causal inference. Half of every row is missing, forever, however much data you collect on that unit. So the individual effect is, in general, unknowable. What survives is a population average, because averages can be estimated from different units. That is the next section.

# What randomisation buys

Note:
This section defines the average treatment effect and proves, in three lines, that random assignment makes a difference in means equal to it.

### The average treatment effect {#ate video=randomisation book=s-the-average-treatment-effect-and-what-randomisation-buys-you}

$$\tau = \mathbb{E}[Y(1)] - \mathbb{E}[Y(0)]$$

The natural estimate from data is the difference in group means:

$$\mathbb{E}[Y \mid T = 1] - \mathbb{E}[Y \mid T = 0]$$

The question: when are these equal?

Note:
The first line averages a quantity no single unit reveals. The second uses only what we see: the treated group's mean and the control group's mean. In general these are different objects, because the treated group may not be a fair sample of the population's $Y(1)$ values. The proof on the next slide shows the one condition that makes them equal.

### The proof, step by step {#ate-proof book=s-the-average-treatment-effect-and-what-randomisation-buys-you}

- **Consistency:** $\mathbb{E}[Y \mid T=1] = \mathbb{E}[Y(1) \mid T=1]$
- **Independence** $T \perp (Y(1), Y(0))$: conditioning on $T$ changes nothing, so $\mathbb{E}[Y(1) \mid T=1] = \mathbb{E}[Y(1)]$
- The same for controls: $\mathbb{E}[Y \mid T=0] = \mathbb{E}[Y(0)]$
- Subtract:

$$\mathbb{E}[Y(1)] - \mathbb{E}[Y(0)] = \mathbb{E}[Y \mid T=1] - \mathbb{E}[Y \mid T=0]$$

Note:
Walk through slowly, and point at the exact line where randomisation enters: the second bullet. Consistency turns observed outcomes into potential outcomes. Independence lets us drop the conditioning. Everything else is subtraction. This is the identity the school tier used without deriving.

### Why a coin flip delivers independence {#coin-independence book=s-the-average-treatment-effect-and-what-randomisation-buys-you}

- The flip is generated with no reference to any property of the unit
- Potential outcomes are properties of the unit
- So $T \perp (Y(1), Y(0))$ holds by construction

> [!QUESTION] Does this need a large sample?
> No. The difference in means is unbiased for $\tau$ at any size. A large sample buys precision, not unbiasedness.

> [!WARNING]
> Lose the independence, and the first substitution fails.

Note:
This is why randomised trials anchor evidence in medicine and why A/B tests anchor it in product work. The independence is not assumed; the design creates it. In the lecture simulation, coin-flip assignment gives estimates piling up around the true effect of 2, while letting healthier patients be treated more often piles them up around 4, however often you repeat it. Next, what happens without a coin.

# Confounding and adjustment

Note:
This section defines confounding in potential-outcome terms, splits the naive comparison into an effect and a bias, and shows how to remove the bias, and how to add it by accident.

## Selection bias

### Confounding, defined {#confounding video=bias-split book=s-confounding-ignorability-and-the-propensity-score}

**Confounding**: $T$ is not independent of $(Y(1), Y(0))$.

- The treated units differ in their potential outcomes from the untreated ones
- The difference comes from how treatment was assigned
- Bootcamp: experienced applicants enrol more **and** have a higher $Y(0)$

Note:
Restate the school idea in the new language. A confounder is no longer a word in a story; it is a dependence between who gets treated and what their outcomes would have been. In the bootcamp, enrolment tells you something about a person's salary without the bootcamp, which is exactly the dependence the proof needed to rule out.

### Effect plus bias {#bias-split book=s-confounding-ignorability-and-the-propensity-score}

Add and subtract $\mathbb{E}[Y(0) \mid T=1]$, an outcome nobody observed:

$$\underbrace{\mathbb{E}[Y(1) \mid T=1] - \mathbb{E}[Y(0) \mid T=1]}_{\text{effect on the treated}} + \underbrace{\mathbb{E}[Y(0) \mid T=1] - \mathbb{E}[Y(0) \mid T=0]}_{\text{selection bias}}$$

This sum is the naive difference in means.

> [!QUESTION] Can the bias be negative?
> Yes. If the treated would have done worse anyway, such as the sickest patients getting the drug, the naive gap understates the effect.

Note:
The first brace is a genuine causal quantity, the average effect among those treated. The second compares what the treated would have earned without treatment with what the controls did earn. It is zero exactly when assignment doesn't sort units by their untreated outcome. Its sign depends on who gets sorted where, so a naive estimate can mislead in either direction.

## Ignorability and the propensity score

### Ignorability {#ignorability video=ignorability book=s-confounding-ignorability-and-the-propensity-score}

Full independence is often too strong. The usable assumption:

$$(Y(1), Y(0)) \perp T \mid X$$

- Given covariates $X$, treatment behaves as if randomly assigned
- Every step of the proof goes through with $X$ in the conditioning
- Within $X$: the conditional effect; average over $X$: $\tau$

Note:
Ignorability, also called unconfoundedness, says the covariates we observed capture everything that drove both treatment and outcome. Within each level of prior experience, enrolment is as good as a coin flip. Rerun the earlier proof inside each stratum and you get the stratum's effect. Average those over the distribution of $X$ and you have $\tau$.

### The propensity score {#propensity book=s-confounding-ignorability-and-the-propensity-score}

$$e(X) = P(T = 1 \mid X)$$

- Compresses the covariates into one number: the chance of treatment
- Rosenbaum and Rubin (1983): ignorability given $X$ implies ignorability given $e(X)$
- Adjusting for $e(X)$ removes as much confounding bias as adjusting for all of $X$

> [!QUESTION] Why not stratify on $X$ directly?
> With many covariates, each stratum holds too few units to compare. One score avoids that.

Note:
In the bootcamp, the propensity is 0.2 for applicants with no experience and 0.8 for those with some. With one binary covariate, the score adds nothing. With twenty covariates, stratifying on all of them leaves empty cells, and the theorem says one number is enough. It does nothing for a confounder missing from $X$.

### Positivity {#positivity book=s-assumptions-and-when-they-fail}

$$0 < e(X) < 1 \quad \text{for every } X \text{ that occurs}$$

- Every stratum needs both treated and untreated units
- A stratum that is always treated has no comparison to draw on
- Ignorability says which comparison to make; positivity guarantees it exists

> [!WARNING]
> Near-violations hurt too: a propensity of 0.99 makes each control in that stratum count a hundred times.

Note:
Pair positivity with ignorability. If every experienced applicant enrolled, there would be no experienced non-enrollee to tell us what they would have earned, and no formula recovers that. The data could still estimate the effect among the inexperienced, but not the population average. Near-violations are more common than exact ones and show up as huge weights.

## Adjustment

### Stratification {#stratification video=regression book=s-adjustment-stratification-regression-and-colliders}

- Split the data by a value, or narrow range, of $X$
- Estimate the treatment effect within each group
- Combine, weighting each group by its share of the population

> [!TIP]
> This is the school tier's weighted average run in reverse: compute within each level of the confounder, then combine.

Note:
The kidney-stone reversal happened because each treatment averaged its subgroups with its own weights. Stratification fixes that by comparing like with like and then combining with one set of weights for both groups. Under ignorability, it recovers the average effect. It needs enough units in every stratum, which is where the propensity score helps.

### Regression adjustment {#regression book=s-adjustment-stratification-regression-and-colliders}

$$\mathbb{E}[Y \mid T, X] = \beta_0 + \beta_1 T + \beta_2^\top X$$

- Read $\hat\beta_1$ as the treatment effect
- Valid under ignorability **and** a correctly specified model
- In the lecture's illustration: raw gap about 4.2, $\hat\beta_1 \approx 2.0$, true effect 2

> [!QUESTION] If effects differ across strata, what does $\hat\beta_1$ estimate?
> A variance-weighted average: strata where nearly everyone, or no one, is treated count for little.

Note:
Conditioning on $X$ inside the regression does the same job as stratifying. The catch is the model. With stratum effects of 2 and 10 and an average effect of 6, the regression reports about 4.12, because it weights strata by the variance of treatment within them. When effects are constant, everything agrees.

### The collider trap {#collider video=collider book=s-adjustment-stratification-regression-and-colliders}

A **collider** is caused by two variables in the system.

```mermaid
flowchart LR
  D["Drug"] --> S["Symptom"]
  V["Disease severity"] --> S
  V --> Y["Outcome"]
```

Conditioning on the symptom links drug and severity, creating bias.

Note:
The symptom is partly a side effect of the drug and partly a sign of severity. Drug and severity are independent. Keep only patients with a high symptom, and they become negatively related: if the drug didn't cause the symptom, the disease must be severe. So adjusting for a collider, by stratifying, regressing, or restricting the sample, manufactures bias where there was none.

### Adjust for which variables? {#which-variables book=s-adjustment-stratification-regression-and-colliders}

| Third variable $Z$ | Shape | Adjust? |
|---|---|---|
| Confounder | $T \leftarrow Z \rightarrow Y$ | Yes, removes bias |
| Mediator | $T \rightarrow Z \rightarrow Y$ | No, if you want the total effect |
| Collider | $T \rightarrow Z \leftarrow Y$ | No, creates bias |

> [!WARNING]
> "Control for everything you measured" is bad advice.

Note:
This table is the practical summary of the section. Confounders get adjusted for. Mediators carry part of the effect, so holding them fixed removes part of what you wanted to measure. Colliders sit downstream of both and open a false path when you condition on them. Deciding which is which needs knowledge of the system, not the data alone.

# Design and assumptions

Note:
This section covers two ways to do better than a single coin flip, then lists the assumptions behind everything so far and how each one fails.

### Blocking and factorial designs {#blocking video=blocking book=s-blocking-and-factorial-designs}

- **Blocking:** group similar units, such as by age, and randomise separately within each block
- Comparisons happen within blocks, so between-block variation drops out
- **Factorial design:** vary two or more treatments at once, one combination per unit
- One dataset estimates each main effect and their interaction

> [!QUESTION] Why block if randomisation already balances everything?
> On average it does. Blocking guarantees balance on the blocked variable and sharpens the estimate.

Note:
Blocking is to an experiment what stratified sampling is to a survey: it removes a known source of variation before the analysis starts. A factorial design is efficient when you have several levers, such as price and message in one marketing test, and it tells you whether they interact. Wackerly's design chapter has the full analysis.

### Assumptions that fail silently {#assumptions-one video=assumptions book=s-assumptions-and-when-they-fail}

- **Consistency and no interference:** a vaccine trial where vaccinated people protect unvaccinated ones breaks it
- **Ignorability:** untestable from the data, because it concerns an outcome you never observe
- An unmeasured cause of both treatment and outcome breaks it silently

> [!QUESTION] Can a balance check prove ignorability?
> No. Balance on measured covariates says nothing about the unmeasured ones.

Note:
These two are the dangerous ones because the data cannot reveal their failure. In the vaccine case, each person's untreated outcome depends on how many others were vaccinated, so it isn't a single number. For ignorability, all you can do is argue from knowledge of the assignment process and run sensitivity analyses. Positivity and functional form, by contrast, leave visible traces: extreme propensity scores, or a regression estimate that disagrees with a stratified one. Now let's put it all together on the bootcamp.

# Worked example: the bootcamp

Note:
This section works the tier's example from the raw table to an adjusted estimate, and checks it with a second method.

### The data {#bootcamp-data video=bootcamp-naive book=s-a-worked-example}

Mean starting salary, in thousands. Prior experience is the confounder.

| Prior experience | Enrolled | Not enrolled | Difference |
|---|---|---|---|
| None (40 enrolled, 160 not) | 52 | 48 | 4 |
| Some (160 enrolled, 40 not) | 70 | 62 | 8 |

Note:
Read the counts first. Inexperienced applicants mostly stay away; experienced ones mostly enrol. And experienced applicants earn more either way: 62 against 48 without the bootcamp. That is the confounding pattern in one table. Within each row, the bootcamp's effect is 4 and 8.

### The naive comparison {#bootcamp-naive book=s-a-worked-example}

Pool everyone, ignoring experience:

$$\bar y_{\text{enrolled}} = \frac{40(52) + 160(70)}{200} = 66.4, \qquad \bar y_{\text{not}} = \frac{160(48) + 40(62)}{200} = 50.8$$

Naive difference: $66.4 - 50.8 = 15.6$.

> [!QUESTION] Where does the extra come from?
> The enrolled group is mostly experienced and the non-enrolled mostly not. The gap mixes the bootcamp with experience.

Note:
The pooled number is larger than either row's effect, which is the warning sign. In potential-outcome terms, the selection-bias term is large and positive: the enrolled would have earned more even without the bootcamp. A marketing deck would quote 15.6. Our job is to strip out the part that belongs to experience.

### Stratified adjustment {#bootcamp-adjusted video=bootcamp-adjusted book=s-a-worked-example}

Experience is split evenly (200 and 200), so weights are 0.5 and 0.5:

$$\hat\tau_{\text{adjusted}} = 0.5(4) + 0.5(8) = 6$$

```mermaid
xychart-beta
  title "Bootcamp effect estimates, thousands"
  x-axis ["No experience", "Some experience", "Adjusted", "Naive"]
  y-axis "Salary difference" 0 --> 16
  bar [4, 8, 6, 15.6]
```

Note:
Compare like with like, then combine with the population's own weights. The adjusted estimate of 6 is well under half the naive 15.6. Prior experience explains most of the raw gap. The 6 is only as good as ignorability: if motivation also drove enrolment and salary, it is still in there.

### A check by inverse weighting {#bootcamp-ipw book=d-weighting-by-the-inverse-propensity}

$$\hat\tau_{\text{IPW}} = \frac1n\sum_i\left[\frac{T_iY_i}{e(X_i)} - \frac{(1-T_i)Y_i}{1 - e(X_i)}\right]$$

- Propensities: 0.2 with no experience, 0.8 with some
- Treated part: $(40 \cdot 52/0.2 + 160 \cdot 70/0.8)/400 = 61$
- Control part: $(160 \cdot 48/0.8 + 40 \cdot 62/0.2)/400 = 55$
- Estimate: $61 - 55 = 6$, the stratified answer

Note:
Each treated unit stands in for one over its propensity units: a treated person with a 20% chance of treatment represents five people. With a discrete covariate and estimated propensities, weighting and stratification are algebraically identical. Weighting earns its keep when there are too many strata to form.

# Summary

Note:
We close with the ideas, the formulas, a guide to choosing a method, and where the next tier and chapter go.

### Key ideas {#key-ideas video=where-next}

- Every unit has two potential outcomes, and you see only one
- Independence of $T$ and the potential outcomes makes the difference in means equal $\tau$
- Without it, the naive gap is the effect on the treated plus selection bias
- Ignorability given $X$, plus positivity, lets stratification, weighting, or regression recover $\tau$
- Adjust for confounders, never for colliders

Note:
If the room keeps one line, make it the second: it is the reason experiments work, stated as a theorem. The third line is the diagnostic for every observational number they will see. The last line is the most common practical error, and it's made by people who think more controls are always safer.

### Formulas to remember {#formulas-recap}

| Object | Formula |
|---|---|
| Observed outcome | $Y = TY(1) + (1-T)Y(0)$ |
| Average effect | $\tau = \mathbb{E}[Y(1)] - \mathbb{E}[Y(0)]$ |
| Ignorability | $(Y(1), Y(0)) \perp T \mid X$ |
| Propensity score | $e(X) = P(T=1 \mid X)$ |
| Positivity | $0 < e(X) < 1$ |

Note:
Five lines carry the chapter. The first links data to potential outcomes. The second is the target. The third and fifth are the two assumptions an observational analysis rests on, one untestable and one checkable. The fourth is the tool that makes adjustment work in many dimensions.

### Which method, when {#which-when}

A guide for a causal question at work.

```mermaid
flowchart TD
  Q["Can you randomise?"] -->|yes| R["Difference in means, block if you can"]
  Q -->|no| I["Is ignorability plausible given X?"]
  I -->|no| N["Next tier: instruments, discontinuities"]
  I -->|yes| P["Check positivity"]
  P --> F["Few strata: stratify"]
  P --> M["Many covariates: propensity weighting or regression"]
```

Note:
Randomise when you can, and block on known strong predictors. If you can't, ask whether the covariates plausibly capture everything driving treatment and outcome. If yes, check positivity, then pick stratification for a few strata or propensity methods and regression for many. If no, today's tools don't apply, and the postgraduate tier offers substitutes.

### What's next {#whats-next book=s-stepping-up}

- The next tier replaces hand inspection with a **causal graph** and the backdoor and frontdoor criteria
- It covers what to do when ignorability fails: **instruments** and **discontinuities**
- The next chapter, **Data in time**: causal reasoning assumed interchangeable observations, and observations that arrive in order are not

Note:
Today we named confounders and colliders by hand, which stops working once several variables interact. The postgraduate tier makes the structure a graph and turns adjustment into an algorithm. The next chapter breaks a different assumption: our units were exchangeable, but time series are not, and order brings dependence we have ignored so far.
