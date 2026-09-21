---
tier: undergrad
minutes: 19
sources:
  - "Imbens & Rubin ch. 1–3"
  - "Wackerly ch. 15"
questions:
  - q: "Show that $\\mathbb{E}[Y \\mid T=1] - \\mathbb{E}[Y \\mid T=0]$ equals the average treatment effect $\\tau$ when treatment is randomly assigned, and say precisely where randomisation enters the argument."
    a: "Write $\\mathbb{E}[Y \\mid T=1] = \\mathbb{E}[Y(1) \\mid T=1]$ using consistency, since the treated group's observed outcome is $Y(1)$. Random assignment means $T$ is independent of the pair $(Y(1), Y(0))$, so $\\mathbb{E}[Y(1) \\mid T=1] = \\mathbb{E}[Y(1)]$: conditioning on $T$ changes nothing once $T$ carries no information about $Y(1)$. The same argument gives $\\mathbb{E}[Y \\mid T=0] = \\mathbb{E}[Y(0)]$. Subtracting gives $\\mathbb{E}[Y(1)] - \\mathbb{E}[Y(0)] = \\tau$. Independence is the only place the argument uses randomisation; without it, the first substitution fails."
  - q: "Define confounding using potential outcomes, and derive the bias in the naive comparison when it is present."
    a: "Confounding is dependence between $T$ and the pair $(Y(1), Y(0))$: knowing a unit's treatment tells you something about the outcomes it would show under either treatment. Without independence, $\\mathbb{E}[Y \\mid T=1] - \\mathbb{E}[Y \\mid T=0] = \\mathbb{E}[Y(1) \\mid T=1] - \\mathbb{E}[Y(0) \\mid T=0]$. Add and subtract $\\mathbb{E}[Y(0) \\mid T=1]$: this equals $\\{\\mathbb{E}[Y(1) \\mid T=1] - \\mathbb{E}[Y(0) \\mid T=1]\\} + \\{\\mathbb{E}[Y(0) \\mid T=1] - \\mathbb{E}[Y(0) \\mid T=0]\\}$. The first brace is the average treatment effect on the treated. The second is the bias: the gap, among untreated potential outcomes, between the group that got treated and the group that did not, which is exactly the sorting confounding introduces."
  - q: "Why can adjusting for a variable make a causal estimate worse instead of better?"
    a: "Adjustment only removes bias when the variable is a confounder, something that affects both treatment and outcome through a path other than the treatment itself. A collider is a variable caused by both the treatment and the outcome, or by a mediator and the outcome. Conditioning on a collider induces an association between its two causes even when none exists between them, because fixing the collider's value makes information about one cause carry information about the other. Adjusting for a symptom that is itself partly a side effect of the drug and partly a sign of disease severity is a common way to introduce exactly this kind of bias where there was none."
  - q: "What does positivity require, and why does a comparison become impossible without it?"
    a: "Positivity requires $0 < e(X) < 1$ for every value of the covariates $X$ that occurs in the population, where $e(X) = P(T=1 \\mid X)$ is the propensity score. If some stratum of $X$ always receives treatment or never does, there is no comparable untreated, or treated, unit at that value of $X$ to estimate the counterfactual from. Ignorability tells you which variables would fix confounding if you could compare within each level of $X$; positivity is what guarantees that comparison exists to be made."
---

The school tier told you that random assignment makes a treatment group and
a control group alike on average, and that this is what licenses comparing
their outcomes. It never wrote down what "the drug's effect on this patient"
means as a number, because doing so needs more structure than a scenario can
carry. This tier supplies that structure, and the single formal object it
introduces explains, in one move, why you can never observe a causal effect
directly and why an average of it is still learnable.

## What you already know

- Expectation is linear, with no assumption about independence:
  $\mathbb{E}[aX + bY] = a\mathbb{E}[X] + b\mathbb{E}[Y]$.
- Two random variables $X$ and $T$ are independent, written $X \perp T$, when
  knowing one gives no information about the distribution of the other.
- Correlation measures linear association between two variables and is
  silent on which, if either, causes the other.
- A least-squares regression line minimises the sum of squared residuals and
  can be fitted whether or not the relationship it describes is causal.
- An estimator is unbiased for a quantity when its expectation equals that
  quantity, and bias does not shrink as the sample grows.

## Potential outcomes and the fundamental problem

Fix a unit, such as a patient, and a binary treatment $T \in \{0, 1\}$.
Attach to the unit two **potential outcomes**: $Y(1)$, the outcome it would
show under treatment, and $Y(0)$, the outcome it would show without it. Both
exist as quantities before you know which treatment the unit receives. The
**individual treatment effect** is $Y(1) - Y(0)$.

You observe one of the two. Write the **observed outcome** as
$Y = TY(1) + (1-T)Y(0)$, which says the data show $Y(1)$ for a treated unit
and $Y(0)$ for an untreated one, and nothing else — an assumption called
**consistency**, and it is doing real work: it rules out a treatment having
more than one version, and it rules out one unit's outcome depending on
another unit's treatment, together known as the stable unit treatment value
assumption, or SUTVA.

This is the **fundamental problem of causal inference**: for any one unit,
exactly one of $Y(1)$ and $Y(0)$ is observable, ever, no matter how much data
you collect on that unit. The individual treatment effect is, in general,
unknowable. What is knowable is a population average.

## The average treatment effect and what randomisation buys you

The **average treatment effect** is $\tau = \mathbb{E}[Y(1)] - \mathbb{E}[Y(0)]$,
an average over the population of a quantity no single unit reveals. The
natural estimator from data is the difference in group means,
$\mathbb{E}[Y \mid T=1] - \mathbb{E}[Y \mid T=0]$, and the question is when
this equals $\tau$.

Using consistency, $\mathbb{E}[Y \mid T=1] = \mathbb{E}[Y(1) \mid T=1]$. If
treatment is assigned independently of the potential outcomes,
$T \perp (Y(1), Y(0))$, then conditioning on $T$ changes nothing about the
distribution of $Y(1)$, so $\mathbb{E}[Y(1) \mid T=1] = \mathbb{E}[Y(1)]$. The
matching argument for the control group gives
$\mathbb{E}[Y \mid T=0] = \mathbb{E}[Y(0)]$. Subtracting:

$$\mathbb{E}[Y(1)] - \mathbb{E}[Y(0)] = \mathbb{E}[Y \mid T=1] - \mathbb{E}[Y \mid T=0]$$

This is the identity the school tier used without deriving. Randomisation is
the only ingredient the proof needs beyond consistency, and $T \perp (Y(1), Y(0))$
is exactly what a coin flip achieves: the flip is generated independently of
any property of the unit, potential outcomes included.

## Confounding, ignorability, and the propensity score

**Confounding** is what you get when $T$ is not independent of
$(Y(1), Y(0))$: the units that received treatment differ, in their potential
outcomes, from the units that did not, for reasons connected to how treatment
was assigned. Splitting the naive comparison shows exactly where this bites.
Adding and subtracting $\mathbb{E}[Y(0) \mid T=1]$ gives

$$\mathbb{E}[Y \mid T=1] - \mathbb{E}[Y \mid T=0] = \underbrace{\left(\mathbb{E}[Y(1) \mid T=1] - \mathbb{E}[Y(0) \mid T=1]\right)}_{\text{effect on the treated}} + \underbrace{\left(\mathbb{E}[Y(0) \mid T=1] - \mathbb{E}[Y(0) \mid T=0]\right)}_{\text{selection bias}}$$

The first term is a genuine causal quantity, the average effect among the
treated. The second is bias: it compares what the treated units' outcomes
would have been without treatment to what the control units' outcomes
actually were without treatment, and it is zero exactly when treatment
assignment does not sort units by their untreated potential outcome.

Full independence is often too strong to assume, particularly once you have
observed covariates $X$ that plausibly drove both treatment and outcome. The
weaker and more usable assumption is **ignorability**, or
**unconfoundedness**: $(Y(1), Y(0)) \perp T \mid X$. Given the covariates,
treatment behaves as if randomly assigned. Every argument above goes through
with an added conditioning on $X$, so $\mathbb{E}[Y \mid T=1, X] -
\mathbb{E}[Y \mid T=0, X]$ recovers the conditional average treatment effect
at that value of $X$, and averaging over the distribution of $X$ recovers
$\tau$.

The **propensity score** $e(X) = P(T=1 \mid X)$ compresses the covariates
into a single number: the chance of treatment given what you observed about
the unit. Rosenbaum and Rubin (1983) show that if ignorability holds given
$X$, it holds given $e(X)$ alone — adjusting for the propensity score removes
as much confounding bias as adjusting for the whole of $X$, which matters
once $X$ has enough dimensions that stratifying on it directly leaves too few
units per stratum to compare.

## Adjustment: stratification, regression, and colliders

**Stratification** splits the data into groups sharing a value, or a narrow
range, of $X$, estimates the treatment effect within each group, and
combines the group-level estimates, typically weighting by each group's
share of the population. This is the same weighted-average machinery the
school tier used to explain the kidney-stone reversal, run in the other
direction: instead of letting a confounder distort a combined number, you
compute the number within each level of the confounder and combine
afterwards.

**Regression adjustment** fits $Y$ on $T$ and $X$ together, typically
$\mathbb{E}[Y \mid T, X] = \beta_0 + \beta_1 T + \beta_2^\top X$, and reads
$\hat\beta_1$ as the treatment effect. Under ignorability and a correctly
specified model, $\beta_1$ is the average treatment effect, because
conditioning on $X$ inside the regression is doing the same job stratifying
on $X$ does.

Both methods can make an estimate worse if you adjust for the wrong
variable. A **collider** is a variable caused by two other variables in your
system, treatment and outcome among them. Conditioning on a collider,
whether by stratifying on it, regressing on it, or restricting your sample by
it, opens a statistical path between its causes that did not exist before,
because fixing the collider's value ties information about one cause to
information about the other. A drug's side effect that is also a symptom of
the underlying disease is a common example: it sits downstream of both the
treatment and the disease severity that drives the outcome, and adjusting
for it manufactures bias rather than removing it.

## Blocking and factorial designs

When you can randomise, you can do better than a single coin flip across the
whole sample. **Blocking** groups units that resemble each other on a
variable expected to affect the outcome, then randomises treatment
separately within each block. Comparisons happen within a block, where the
units were already alike, removing between-block variation from the
estimate the same way stratified sampling removed between-stratum variation
from a sample mean.

A **factorial design** varies two or more treatments at once in a single
experiment, assigning every unit to one combination of levels, and estimates
each treatment's main effect and any interaction between treatments from one
dataset. Wackerly's chapter on the design of experiments works through the
full machinery for analysing a blocked or factorial design.

## Assumptions and when they fail

- **Consistency and no interference (SUTVA).** The observed outcome must
  equal the potential outcome under the treatment received, with no hidden
  versions of the treatment and no dependence on another unit's assignment.
  A vaccine trial where vaccinated people reduce transmission to unvaccinated
  people in the same trial violates no interference, because one unit's
  potential outcome then depends on another unit's treatment.
- **Ignorability.** This cannot be tested from the data you have, because it
  is a statement about the joint distribution of treatment and the potential
  outcome you never observe. An unmeasured cause of both treatment and
  outcome breaks it silently.
- **Positivity.** Every value of $X$ that occurs must have a positive chance
  of each treatment. A covariate stratum that deterministically receives one
  treatment has no comparable unit in the other arm, and no formula recovers
  an effect that has no comparison to draw on.
- **Correct functional form.** Regression adjustment inherits every
  assumption about the model's shape. A treatment effect that varies with
  $X$ in a way the fitted model cannot represent biases $\hat\beta_1$ even
  when ignorability holds exactly.

## A worked example

A coding bootcamp wants its effect on graduates' starting salary. Enrolment
is not random: applicants with prior programming experience are both more
likely to enrol and likely to earn more regardless of the bootcamp, so prior
experience is a confounder.

| Prior experience | Enrolled, mean salary | Not enrolled, mean salary | Difference |
|---|---|---|---|
| None ($n = 40$ enrolled, $n = 160$ not) | 52 | 48 | 4 |
| Some ($n = 160$ enrolled, $n = 40$ not) | 70 | 62 | 8 |

The **naive comparison** pools everyone regardless of experience:

$$\bar y_{\text{enrolled}} = \frac{40(52) + 160(70)}{200} = 66.4, \qquad \bar y_{\text{not}} = \frac{160(48) + 40(62)}{200} = 50.8$$

giving a difference of 15.6. But applicants with prior experience were both
more likely to enrol and starting from a higher baseline, so this number
mixes the bootcamp's effect with the confounder's.

**Stratified adjustment** computes the effect within each experience level,
4 and 8, then combines them using the weights the overall population would
have if experience were split evenly, $0.5$ and $0.5$:

$$\hat\tau_{\text{adjusted}} = 0.5(4) + 0.5(8) = 6$$

The adjusted estimate of 6 is well under half the naive estimate of 15.6.
Prior experience explains most of the raw gap, and the bootcamp's own
contribution is the smaller number that survives stratification.

## Stepping up

This tier decided what to adjust for by inspecting a scenario and naming its
confounders and colliders by hand, which stops scaling once the causal
structure among several variables gets complicated enough that no one can
hold it in their head. The postgraduate tier replaces that hand inspection
with a graph and an algorithm: a causal diagram makes every path between
treatment and outcome visible, and the backdoor and frontdoor criteria decide,
mechanically, which variables to adjust for and which to leave alone. It also
covers what to do when ignorability fails outright and no adjustment set
exists, using an instrument or a discontinuity as a substitute source of
as-good-as-random variation.
