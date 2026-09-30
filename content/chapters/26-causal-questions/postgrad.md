---
tier: postgrad
minutes: 24
sources:
  - "Pearl ch. 3"
  - "Imbens & Rubin ch. 1, ch. 12"
  - "Angrist & Pischke ch. 4, ch. 5"
questions:
  - q: "State the backdoor criterion, and explain why a set $Z$ satisfying it justifies the adjustment formula for $P(Y \\mid do(X=x))$."
    a: "$Z$ satisfies the backdoor criterion relative to $(X, Y)$ if no member of $Z$ is a descendant of $X$, and $Z$ blocks every path between $X$ and $Y$ that starts with an arrow into $X$. The intervention $do(X=x)$ deletes every arrow into $X$, so the only paths left between $X$ and $Y$ after intervening are the ones that do not start with an arrow into $X$: exactly the ones $Z$ does not need to block, because they are already gone or already point away from $X$. Conditioning on $Z$ in the observed data blocks the remaining backdoor paths, which makes the observed conditional distribution given $X$ and $Z$ equal the interventional one, giving $P(Y \\mid do(X=x)) = \\sum_z P(Y \\mid X=x, Z=z) P(Z=z)$."
  - q: "State the four assumptions behind the local average treatment effect, and say precisely what population the estimate describes."
    a: "Relevance: the instrument $Z$ is associated with treatment uptake $T$. Exclusion: $Z$ affects $Y$ only through $T$, with no direct effect. Independence, or as-good-as-random assignment: $Z$ is independent of the potential outcomes and potential treatments. Monotonicity: no unit is a defier, meaning no unit takes the opposite of what its instrument value would push it towards. Under these four, the Wald estimator identifies the average treatment effect only among compliers, the units whose treatment status is determined by the instrument, and it says nothing directly about always-takers, never-takers, or the population average."
  - q: "State the frontdoor criterion using the classic smoking, tar, and cancer example, and explain why it identifies an effect that backdoor adjustment cannot."
    a: "Suppose an unmeasured genotype confounds smoking and cancer directly, but smoking affects cancer only through tar deposits, and the genotype has no direct effect on tar. The frontdoor criterion needs a mediator $M$, here tar, such that $M$ intercepts every directed path from $X$ to $Y$, no unblocked backdoor path runs from $X$ to $M$, and $X$ blocks every backdoor path from $M$ to $Y$. Backdoor adjustment fails because the confounder is unmeasured and cannot be conditioned on. Frontdoor adjustment works around this by using the mediator twice: once to get the confounder-free effect of $X$ on $M$, and once, conditioning on $X$, to get the confounder-free effect of $M$ on $Y$, then chaining the two."
  - q: "Explain why conditioning on a collider can bias an estimate that would otherwise be unbiased, using the language of d-separation."
    a: "A collider on a path is a variable with two arrowheads pointing into it from that path. An unconditioned collider blocks the path it sits on, by definition of d-separation, so the path contributes no association between the variables at its ends. Conditioning on the collider, or on any descendant of it, unblocks that path, because fixing the collider's value (or a proxy for it) makes information about one of its causes informative about the other. Two variables that were d-separated, and therefore independent, become d-connected once you condition on their common effect, which is exactly how conditioning on a collider manufactures an association that carried no causal content."
---

The undergraduate tier gave you ignorability given covariates $X$ and asked
you to find $X$ by inspecting the scenario: name the confounders, avoid the
colliders, check positivity. That works on a handful of variables and breaks
down once the causal structure connecting treatment, outcome, and everything
else has enough variables that no one can hold all their relationships in
mind. It also has nothing to offer when ignorability fails outright, which
happens whenever a confounder exists that nobody measured. This tier answers
both problems: it turns the causal structure into an object you can compute
with, and it develops strategies that do not need every confounder observed.

## What you already know

- The average treatment effect $\tau = \mathbb{E}[Y(1)] - \mathbb{E}[Y(0)]$
  and the identity $\tau = \mathbb{E}[Y \mid T=1] - \mathbb{E}[Y \mid T=0]$
  under $T \perp (Y(1), Y(0))$.
- Ignorability given covariates, $(Y(1), Y(0)) \perp T \mid X$, and the
  propensity score $e(X) = P(T=1 \mid X)$.
- The naive comparison decomposes into a causal term and a selection-bias
  term when ignorability fails.
- Conditional independence, written $A \perp B \mid C$, and how conditioning
  can create or destroy dependence between two variables.
- Ordinary least squares estimates $\mathbb{E}[Y \mid T, X]$ under a linear
  model, and the fitted coefficient on $T$ is a causal effect only under
  further assumptions.

## Structural causal models and the do-operator

A **structural causal model** consists of a set of endogenous variables
$V = \{V_1, \dots, V_k\}$, a set of exogenous variables $U$ with a joint
distribution, and structural equations $V_i = f_i(\operatorname{pa}(V_i), U_i)$
assigning each endogenous variable as a function of its direct causes,
$\operatorname{pa}(V_i)$, and its own exogenous noise. The equations, read as
a system, induce a directed graph with an edge from every argument of $f_i$
into $V_i$; assume the graph is acyclic.

An **intervention** $do(X=x)$ replaces the structural equation for $X$ with
the constant $x$, leaving every other equation untouched, and induces a new
distribution over the remaining variables, written $P(\cdot \mid do(X=x))$.
This is not the same object as the observational conditional
$P(\cdot \mid X=x)$: conditioning restricts attention to a subpopulation
where $X$ happened to equal $x$, while intervening sets $X$ to $x$ for
everyone and severs the arrows that used to determine it. The two coincide
exactly when $X$ has no common cause with the variable of interest.

## d-separation, backdoor, and frontdoor

**d-separation** is the graphical criterion for conditional independence
implied by a structural causal model. A path between two nodes is blocked by
a conditioning set $Z$ if it contains a chain or a fork whose middle node is
in $Z$, or a collider whose middle node, and every descendant of it, is
outside $Z$. Two variables are d-separated given $Z$ when every path between
them is blocked, and this holds if and only if the model implies they are
conditionally independent given $Z$.

The **backdoor criterion** says $Z$ is a valid adjustment set for the effect
of $X$ on $Y$ when no member of $Z$ descends from $X$, and $Z$ blocks every
path into $X$ that starts with an arrow pointing at $X$. A set satisfying it
gives the adjustment formula

$$P(Y \mid do(X=x)) = \sum_z P(Y \mid X=x, Z=z) P(Z=z)$$

which reduces to the undergraduate tier's stratified estimator once $Y$ and
$Z$ are read as the outcome and the covariates. Ignorability given $X$, in
potential-outcomes language, is the same claim as $X$ satisfying the backdoor
criterion in a graph that correctly encodes the causal structure.

The **frontdoor criterion** identifies an effect through a mediator when the
confounder itself cannot be measured. It needs a variable $M$ such that every
directed path from $X$ to $Y$ passes through $M$, no unblocked backdoor path
runs from $X$ to $M$, and $X$ blocks every backdoor path from $M$ to $Y$.
When it holds,

$$P(Y \mid do(X=x)) = \sum_m P(M=m \mid X=x) \sum_{x'} P(Y \mid X=x', M=m) P(X=x')$$

The classic illustration has smoking as $X$, tar deposits as the mediator
$M$, cancer as $Y$, and an unmeasured genotype confounding smoking and cancer
directly. Backdoor adjustment cannot condition on an unmeasured confounder;
frontdoor adjustment routes around it through the mediator instead.

## Instrumental variables and the local average treatment effect

When no adjustment set exists, because a confounder is unmeasured and no
mediator satisfies the frontdoor criterion either, an **instrument** offers a
different route. $Z$ is a valid instrument for the effect of $T$ on $Y$ under
four conditions: **relevance**, $Z$ associated with $T$; **exclusion**, $Z$
affects $Y$ only through $T$; **independence**, $Z$ is as good as randomly
assigned, independent of the potential outcomes and potential treatments;
and **monotonicity**, no unit is a defier, taking the opposite of the
treatment its instrument value would push it towards.

Classify units by how their treatment responds to the instrument: compliers
take treatment when and only when pushed to by $Z$, always-takers and
never-takers take the same treatment regardless of $Z$, and defiers, ruled
out by monotonicity, do the opposite. Imbens and Angrist (1994) show that
under the four assumptions, the Wald estimator

$$\hat\tau_{\text{LATE}} = \frac{\operatorname{Cov}(Y, Z)}{\operatorname{Cov}(T, Z)}$$

identifies the **local average treatment effect**: the average effect among
compliers alone. It is local because always-takers and never-takers
contribute no variation in $T$ that $Z$ can explain, so the estimator carries
no information about them.

## Quasi-experimental designs

Two further strategies substitute a natural source of as-good-as-random
variation for an instrument.

**Difference-in-differences** compares a treated group and a control group
before and after treatment begins:

$$\hat\tau_{\text{DiD}} = \left(\bar Y_{\text{treated, post}} - \bar Y_{\text{treated, pre}}\right) - \left(\bar Y_{\text{control, post}} - \bar Y_{\text{control, pre}}\right)$$

It identifies the average treatment effect on the treated under the
**parallel trends** assumption: absent treatment, the two groups' outcomes
would have moved by the same amount between the two periods. Card and
Krueger (1994) is the standard illustration, comparing fast-food employment
in New Jersey, which raised its minimum wage, against neighbouring
Pennsylvania, which did not, over the same months.

**Regression discontinuity** exploits treatment assigned by whether a
running variable $R$ crosses a cutoff $c$. The sharp design identifies the
effect exactly at the cutoff,

$$\tau_{\text{RD}} = \lim_{r \downarrow c} \mathbb{E}[Y \mid R = r] - \lim_{r \uparrow c} \mathbb{E}[Y \mid R = r]$$

valid under continuity of both potential-outcome regression functions in
$R$ at $c$: nothing else about the units changes discontinuously at the
cutoff, so any jump in the observed outcome is attributable to treatment.

## Two languages, one object

Consistency in potential-outcomes language, $Y = Y(T)$, and the do-operator's
treatment of $do(X=x)$ as setting $X$ for everyone, express the same
commitment: that an intervention corresponds to a well-defined outcome, with
no hidden versions of the treatment. Positivity, $0 < e(X) < 1$, has no
counterpart in the graph: a directed acyclic graph records which variables
may affect which, not whether every stratum of $X$ contains both treated
and untreated units, and a structural equation for $T$ with its own noise
can still assign a stratum to treatment with probability one. The graphical
formulas need positivity all the same, because the adjustment formula
evaluates $P(Y \mid T = t, X = x)$, which is undefined wherever
$P(T = t \mid X = x) = 0$. Ignorability given $X$ and
$X$ satisfying the backdoor criterion are the same claim stated in two
notations, and the frontdoor criterion has no standard potential-outcomes
formulation at all, because it is a genuinely graphical idea: it identifies
an effect through the structure of the mediating paths rather than through an
independence assumption you could write directly on potential outcomes.
Practitioners move between the two languages depending on the question:
graphs make visible which variables to adjust for, and potential outcomes
state an estimand and an assignment mechanism directly, without committing to
a graph over every variable in the system.

## Where the conditions bite

**The backdoor criterion is silent about confounders nobody drew.** A graph
that omits an unmeasured common cause of $X$ and $Y$ looks identifiable when
it is not. The criterion is only as good as the graph, and the graph is an
assumption, not a fact you can read off the data.

**Monotonicity is a substantive claim, not a technicality.** With two-sided
noncompliance, some units might do the opposite of their instrument's push.
If defiers exist, the Wald estimator no longer identifies an average effect
over any well-defined subpopulation, and the ratio of covariances can take a
value with no causal interpretation at all.

**Parallel trends cannot be checked in the period that matters.** It is a
claim about the post-treatment counterfactual, which is never observed for
the treated group, and pre-treatment trend similarity is suggestive rather
than dispositive. The standard two-way fixed effects regression that
implements difference-in-differences with several treatment cohorts also
carries a subtler failure: it implicitly uses already-treated units as
controls for later-treated ones, and Goodman-Bacon (2021) shows this biases
the estimate whenever treatment effects change over time, even when parallel
trends holds exactly in every pair of periods taken alone.

**Regression discontinuity fails when units manipulate the running
variable.** If people can influence which side of the cutoff they land on,
knowing the cutoff is coming, the groups immediately above and below it are
no longer comparable, and the continuity assumption breaks along with them.

## Stepping up

Every method here assumes the identification problem is solved and asks only
how to estimate the resulting quantity from finite data, typically by
plugging in sample means or a parametric regression. The research tier takes
up what happens when the nuisance functions inside these estimators, the
propensity score or the outcome regression, are fitted with flexible machine
learning models instead: naive plug-in estimates inherit the machine
learning model's bias and slow convergence, and a research programme around
Neyman orthogonality and cross-fitting exists to prevent that. It also asks
what happens when the treatment effect varies across units and the goal
shifts from estimating an average to learning who should be treated, and it
follows the same causal vocabulary — an intervention, a counterfactual, an
adjustment set — into interpretability research, where it is used to ask
whether a specific part of a trained model is responsible for a specific
behaviour.
