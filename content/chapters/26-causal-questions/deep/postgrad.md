---
tier: postgrad
minutes: 30
sources:
  - title: "Pearl, Causal inference in statistics: an overview (2009)"
    url: "https://ftp.cs.ucla.edu/pub/stat_ser/r350.pdf"
  - title: "Shpitser and Pearl, Complete identification methods for the causal hierarchy (2008)"
    url: "https://www.jmlr.org/papers/v9/shpitser08a.html"
  - title: "Ding, A First Course in Causal Inference (2023), chapters 17, 19, and 21"
    url: "https://arxiv.org/abs/2305.18793"
  - title: "Ding and VanderWeele, Sensitivity analysis without assumptions (2016)"
    url: "https://arxiv.org/abs/1507.03984"
  - title: "Hernán and Robins, Causal Inference: What If, chapters 6 to 8 and 16"
    url: "https://miguelhernan.org/whatifbook"
---

The core tier stated the backdoor and frontdoor criteria, the local average
treatment effect, and the correspondence between graphs and potential
outcomes, each with the step that carries it. This page gives the full
arguments. It derives the adjustment formula from the structural equations,
builds the frontdoor formula from three applications of the do-calculus and
checks it on a model where the answer is known, proves the LATE theorem and
breaks it with defiers, shows a staggered difference-in-differences
regression putting a negative weight on an effect, exhibits a graph where
no formula can work, and derives the two standard sensitivity analyses for an unmeasured confounder.

## The adjustment formula from the truncated factorisation

Take a structural causal model on variables $V_1, \dots, V_k$ with
independent exogenous noises. Its observational distribution factorises
along the graph,

$$P(v) = \prod_{i=1}^k P(v_i \mid \operatorname{pa}_i)$$

because each $V_i$ is a function of its parents and its own noise, and the
noises are independent. The intervention $do(X = x)$ replaces the equation
for $X$ by the constant $x$ and leaves the others alone. So the
post-intervention distribution keeps every factor except $X$'s:

$$P(v \mid do(X = x)) = \prod_{i: V_i \ne X} P(v_i \mid \operatorname{pa}_i)\Big\rvert_{X = x} = \frac{P(v)}{P(x \mid \operatorname{pa}_X)}\Big\rvert_{X = x}$$

for $v$ consistent with $X = x$, and zero otherwise. This is the **truncated
factorisation**, and it needs $P(x \mid \operatorname{pa}_X) > 0$.

**Lemma.** If the parents of $X$ are observed, $Z = \operatorname{pa}_X$ is a
valid adjustment set.

*Proof.* Let $W$ be everything other than $X$, $Y$, and $Z$. Summing the
truncated factorisation over $W$ and $Z$,

$$P(y \mid do(x)) = \sum_{z}\sum_{w}\frac{P(x, y, z, w)}{P(x \mid z)} = \sum_z\frac{P(x, y, z)}{P(x \mid z)} = \sum_z P(y \mid x, z)\,P(z)$$

using $P(x, y, z) = P(y \mid x, z)P(x \mid z)P(z)$ in the last step. $\square$

For a general backdoor set $Z$, the same formula follows from two rules of
the do-calculus stated in the fifth section. First, $P(z \mid do(x)) = P(z)$,
because in the graph with arrows into $X$ removed, any path from $X$ to a
non-descendant must pass through a collider, which the empty set leaves
blocked. Second, $P(y \mid do(x), z) = P(y \mid x, z)$, because in the graph
with arrows out of $X$ removed, every remaining path from $X$ to $Y$ starts
with an arrow into $X$, and $Z$ blocks all of these by assumption.
Conditioning on $Z$ inside $P(y \mid do(x)) = \sum_z P(y \mid do(x),
z)P(z \mid do(x))$ and substituting gives the formula.

**A measure-theoretic point.** The expression $P(y \mid x, z)$ is a
conditional distribution, defined only up to sets of $(x, z)$ of
probability zero. The adjustment formula evaluates it at a fixed $x$ for
every $z$ in the support of $Z$. If some $z$ has $P(X = x \mid Z = z) = 0$,
the value there is arbitrary, and different versions give different
answers. Positivity is exactly the condition that makes the formula
independent of the version chosen. For continuous $X$ the problem is worse,
since $\{X = x\}$ is always null, and you need a regular conditional
distribution with enough continuity in $x$ to single out a version.

## The frontdoor formula in three steps

The frontdoor graph has $X \to M \to Y$ and an unobserved $U$ with
$X \leftarrow U \rightarrow Y$. The formula is assembled from three
identifiable pieces.

**Step 1.** $P(m \mid do(x)) = P(m \mid x)$. The only backdoor path from $X$
to $M$ is $X \leftarrow U \rightarrow Y \leftarrow M$, and $Y$ is a
collider on it, so it is blocked with nothing conditioned on.

**Step 2.** $P(y \mid do(m)) = \sum_{x'}P(y \mid m, x')P(x')$. The backdoor
path from $M$ to $Y$ is $M \leftarrow X \leftarrow U \rightarrow Y$. The set
$\{X\}$ blocks it and contains no descendant of $M$, so this is backdoor
adjustment with $Z = X$.

**Step 3.** $P(y \mid do(x)) = \sum_m P(m \mid do(x))\,P(y \mid do(m))$.
Condition on $M$ in the intervened model, then argue that once $M$ is fixed
by intervention, setting $X$ as well changes nothing, because every directed
path from $X$ to $Y$ runs through $M$. In do-calculus terms,
$P(y \mid do(x), m) = P(y \mid do(x), do(m))$ by the action-observation
exchange rule, and $P(y \mid do(x), do(m)) = P(y \mid do(m))$ by the
deletion-of-actions rule.

Substituting steps 1 and 2 into step 3 gives the core tier's formula.

**A check on a known model.** Let $U \sim \text{Bernoulli}(0.5)$,
$P(X = 1 \mid U) = 0.2 + 0.6U$, $P(M = 1 \mid X) = 0.1 + 0.8X$, and
$P(Y = 1 \mid M, U) = 0.1 + 0.5M + 0.3U$. Because the model is known, the
truth follows from the truncated factorisation:
$P(Y = 1 \mid do(X = 1)) = 0.9(0.75) + 0.1(0.25) = 0.70$, and
$P(Y = 1 \mid do(X = 0)) = 0.30$, a causal effect of $0.40$. The
observational contrast is $P(Y = 1 \mid X = 1) - P(Y = 1 \mid X = 0) =
0.79 - 0.21 = 0.58$, inflated by $U$. Computing the frontdoor formula from
the observational joint distribution of $(X, M, Y)$ alone, with $U$
marginalised out, returns 0.70 and 0.30 exactly.

The formula is fragile in one specific way. If $U$ also affects $M$, step 1
fails, and if $X$ has a direct arrow to $Y$, step 3 fails. Both are
assumptions about the absence of arrows, and neither can be tested from the
distribution of $(X, M, Y)$.

## When graphs and independences part ways

Two facts connect a graph to a distribution. **Soundness**: if $A$ and $B$
are d-separated by $C$, then $A \perp B \mid C$ in every distribution the
model generates. **Faithfulness**: the reverse, that every conditional
independence in the distribution comes from a d-separation. Soundness is a
theorem. Faithfulness is an assumption, and it can fail.

**A counterexample to faithfulness.** Take the linear model $X = U_X$,
$M = bX + U_M$, $Y = aX + cM + U_Y$ with independent standard normal noises.
$X$ and $Y$ are d-connected along both $X \to Y$ and $X \to M \to Y$. But
$\operatorname{Cov}(X, Y) = a + bc$, so choosing $a = -bc$ makes $X$ and
$Y$ independent: the direct effect cancels the indirect one exactly. The
parameter values where this happens have Lebesgue measure zero, which is
the usual defence of faithfulness. Near-cancellation is not measure zero,
and it is what a drug with a direct benefit and an offsetting side effect
looks like in data.

**A counterexample to "adjust for every pre-treatment variable".** In the
**M-graph** $X \leftarrow U_1 \rightarrow Z \leftarrow U_2 \rightarrow Y$,
with $X \to Y$ and $U_1$, $U_2$ unobserved, $Z$ is measured before
treatment and correlated with both $X$ and $Y$. It looks like a confounder.
It is a collider on the only backdoor path, so the empty set is a valid
adjustment set and $\{Z\}$ is not. Make it linear: $U_1$, $U_2$ and all
noises standard normal, $X = U_1 + \varepsilon_X$, $Z = U_1 + U_2 +
\varepsilon_Z$, $Y = \tau X + U_2 + \varepsilon_Y$. Then
$\operatorname{Var}(X) = 2$, $\operatorname{Var}(Z) = 3$,
$\operatorname{Cov}(X, Z) = 1$, $\operatorname{Cov}(Y, X) = 2\tau$, and
$\operatorname{Cov}(Y, Z) = \tau + 1$. The regression of $Y$ on $X$ alone
gives $\tau$. The regression on $(X, Z)$ gives

$$\frac15\begin{bmatrix} 3 & -1 \\ -1 & 2 \end{bmatrix}\begin{bmatrix} 2\tau \\ \tau + 1 \end{bmatrix} = \begin{bmatrix} \tau - 0.2 \\ 0.4 \end{bmatrix}$$

so adjusting for $Z$ biases the effect by $-0.2$.

**A counterexample to adjusting for a descendant of $X$.** In $X \to M \to
Y$ with no other arrows, the effect of $X$ on $Y$ is carried entirely by
$M$, and $X \perp Y \mid M$. Adjusting for the mediator reports an effect of
zero. The backdoor criterion's first clause exists to forbid this.

## Instruments and staggered adoption, proved and broken

Let $Z$ be a binary instrument, $T(z)$ the treatment a unit would take
under $Z = z$, and $Y(z, t)$ its potential outcome. Assume the following.

1. **Exclusion.** $Y(z, t) = Y(t)$ for both $z$.
2. **Independence.** $Z \perp (T(0), T(1), Y(0), Y(1))$.
3. **Monotonicity.** $T(1) \ge T(0)$ for every unit.
4. **Relevance.** $P(T(1) > T(0)) > 0$.

**Theorem (Imbens and Angrist).** Under these assumptions,

$$\frac{\mathbb{E}[Y \mid Z = 1] - \mathbb{E}[Y \mid Z = 0]}{\mathbb{E}[T \mid Z = 1] - \mathbb{E}[T \mid Z = 0]} = \mathbb{E}[Y(1) - Y(0) \mid T(1) > T(0)]$$

*Proof.* By exclusion, a unit's observed outcome under $Z = z$ is
$Y(T(z)) = Y(0) + T(z)(Y(1) - Y(0))$. By independence, conditioning on
$Z = z$ does not change the distribution of $(T(z), Y(0), Y(1))$, so

$$\mathbb{E}[Y \mid Z = 1] - \mathbb{E}[Y \mid Z = 0] = \mathbb{E}\left[(T(1) - T(0))(Y(1) - Y(0))\right]$$

The difference $T(1) - T(0)$ takes values in $\{-1, 0, 1\}$. Monotonicity
removes $-1$, so the right side is
$P(T(1) > T(0))\,\mathbb{E}[Y(1) - Y(0) \mid T(1) > T(0)]$. The same
argument with $Y$ replaced by $T$ gives the denominator
$\mathbb{E}[T(1) - T(0)] = P(T(1) > T(0))$, which relevance makes positive.
Dividing gives the result. $\square$

For binary $Z$ the ratio equals $\operatorname{Cov}(Y, Z)/\operatorname{Cov}(T, Z)$,
the core tier's Wald form. Each assumption is used exactly once, which is
what makes the counterexamples sharp.

**Defiers break it.** Without monotonicity, the numerator is
$\pi_c\tau_c - \pi_d\tau_d$ and the denominator is $\pi_c - \pi_d$, where
$\pi_c$, $\pi_d$ are the shares of compliers and defiers and $\tau_c$,
$\tau_d$ their average effects. Take $\pi_c = 0.3$, $\pi_d = 0.2$, and
suppose every complier gains 2 and every defier gains 5. Treatment helps
every unit in both groups, yet the Wald ratio is $(0.6 - 1.0)/(0.3 - 0.2) = -4$. The
estimand is not a weighted average of anyone's effect.

**Exclusion failure.** If $Z$ has a direct effect $\delta$ on $Y$ for
every unit, the numerator gains $\delta$ and the ratio gains
$\delta/(\pi_c - \pi_d)$. A weak instrument, with a small first stage,
magnifies a small exclusion violation into a large bias.

**Staggered difference-in-differences puts a negative weight on an
effect.** The core tier cited Goodman-Bacon's decomposition. Its smallest
instance needs two cohorts and three periods. Cohort $E$ is treated from
period 2 and cohort $L$ from period 3, there is no never-treated group, and
untreated outcomes follow parallel trends exactly. Write $\tau_{E2}$,
$\tau_{E3}$, $\tau_{L3}$ for the effects in the three treated cells. The
two-way fixed effects regression $Y_{it} = \alpha_i + \lambda_t + \beta
D_{it}$ has, by Frisch-Waugh-Lovell, $\hat\beta = \sum \tilde D_{it}Y_{it} /
\sum\tilde D_{it}D_{it}$ with $\tilde D$ the treatment indicator after
removing unit and period means. Here $\tilde D_E = (-\tfrac16, \tfrac13,
-\tfrac16)$ and $\tilde D_L = (\tfrac16, -\tfrac13, \tfrac16)$, so

$$\hat\beta = \tau_{E2} - \tfrac12\tau_{E3} + \tfrac12\tau_{L3}$$

The weights sum to one, and one of them is negative. The regression is the
average of two $2 \times 2$ comparisons: $E$ against the not-yet-treated $L$
from period 1 to 2, which gives $\tau_{E2}$, and $L$ against the
already-treated $E$ from period 2 to 3, which gives $\tau_{L3} - (\tau_{E3} -
\tau_{E2})$ because $E$'s growing effect is read as part of the control
trend. With $\tau_{E2} = 1$, $\tau_{E3} = 4$, and $\tau_{L3} = 1$, every
treated cell has a positive effect and $\hat\beta = -0.5$. Parallel trends
holds exactly. What fails is the implicit assumption of a constant effect.

## Identification beyond the two criteria

The backdoor and frontdoor criteria are sufficient, not necessary. The
general tool is Pearl's **do-calculus**, three rules for rewriting
interventional expressions. Write $G_{\overline{X}}$ for the graph with
arrows into $X$ deleted and $G_{\underline{X}}$ for arrows out of $X$
deleted.

- **Rule 1, observations.** $P(y \mid do(x), z, w) = P(y \mid do(x), w)$ if
  $Y \perp Z \mid X, W$ in $G_{\overline{X}}$.
- **Rule 2, exchange.** $P(y \mid do(x), do(z), w) = P(y \mid do(x), z, w)$
  if $Y \perp Z \mid X, W$ in $G_{\overline{X}\underline{Z}}$.
- **Rule 3, actions.** $P(y \mid do(x), do(z), w) = P(y \mid do(x), w)$ if
  $Y \perp Z \mid X, W$ in $G_{\overline{X}\,\overline{Z(W)}}$, where $Z(W)$
  is the set of $Z$-nodes that are not ancestors of any $W$-node in
  $G_{\overline{X}}$.

Here $\perp$ means d-separation. Shpitser and Pearl, and independently
Huang and Valtorta, proved these rules **complete**: an interventional
distribution is identifiable from the observational one in a given graph
if and only if a finite sequence of the rules reduces it to an expression
free of $do$. Their algorithm decides identifiability and returns the
formula when one exists.

**A graph with no formula.** Take $X \to Y$ together with an unobserved
$U$ pointing into both, the "bow". Here are two models on that graph, with
$U \sim \text{Bernoulli}(1/2)$. In the first, $X = U$ and $Y = U$. In the
second, $X = U$ and $Y = X$. Both generate the same observational
distribution: $X = Y$, each Bernoulli$(1/2)$. But under $do(X = 0)$, the
first gives $P(Y = 1) = 1/2$ and the second gives $P(Y = 1) = 0$. No
function of the observational distribution can equal both, so
$P(y \mid do(x))$ is not identifiable in this graph. Every
non-identifiability proof has this shape: two models, one observational
law, two interventional answers. The completeness theorem says that
whenever the do-calculus fails, such a pair exists.

## Sensitivity to an unmeasured confounder

When identification rests on ignorability, the honest question is how
strong an unmeasured confounder would have to be to change the conclusion.
Two answers are standard.

**Rosenbaum's bound for matched pairs.** Match each treated unit to a
control with the same observed covariates. Suppose an unmeasured confounder
can make the odds of treatment of the two units in a pair differ by at most a
factor $\Gamma \ge 1$. Under the sharp null of no effect, the pair's two
outcomes are fixed, and the chance that the treated unit is the one with
the higher outcome lies between $1/(1 + \Gamma)$ and $\Gamma/(1 + \Gamma)$.
So the number of pairs, out of $D$ with unequal outcomes, in which the
treated unit did better is stochastically bounded above by a
Binomial$(D, \Gamma/(1 + \Gamma))$ variable, and the largest possible
p-value of a sign test comes from that binomial.

Suppose 70 of $D = 100$ discordant pairs favour the treated unit. The
worst-case p-values are in the following table.

| $\Gamma$ | $\Gamma/(1 + \Gamma)$ | Worst-case p-value |
|---|---|---|
| 1 | 0.500 | 0.00004 |
| 1.5 | 0.600 | 0.025 |
| 2 | 0.667 | 0.28 |

The result stays significant at 5 per cent until $\Gamma \approx 1.60$. A
confounder that could make the odds of treatment of one unit in a pair 1.6
times those of its match could explain the finding. Whether such a confounder
is plausible is a question about the subject, not the data, and the
analysis turns it into a single number to argue about.

**The E-value.** For a risk ratio $\text{RR} > 1$ between treatment and
outcome, Ding and VanderWeele show that an unmeasured $U$ can shift the
observed risk ratio above the true one by at most the factor

$$B = \frac{\text{RR}_{EU}\,\text{RR}_{UD}}{\text{RR}_{EU} + \text{RR}_{UD} - 1}$$

where $\text{RR}_{EU}$ is the largest risk ratio relating treatment to $U$
and $\text{RR}_{UD}$ the largest relating $U$ to the outcome. To explain
the observed effect away entirely, $U$ needs $B \ge \text{RR}$. The
**E-value** is the smallest common value $E$ of the two strengths that
achieves this. Setting both to $E$, $B = E^2/(2E - 1)$, and solving
$E^2 - 2\,\text{RR}\,E + \text{RR} = 0$ gives two roots. The smaller,
$\text{RR} - \sqrt{\text{RR}(\text{RR} - 1)}$, is below 1, and the risk
ratios here are at least 1, so the E-value is the larger root,

$$E = \text{RR} + \sqrt{\text{RR}(\text{RR} - 1)}$$

An observed risk ratio of 2 has E-value $2 + \sqrt2 \approx 3.41$: to
explain it away, a confounder would need a risk ratio of at least 3.41 with
the treatment and at least 3.41 with the outcome. The
bound $B$ holds without assuming anything about $U$'s distribution, which
is its strength. It is a statement about the worst case, so it describes
what a confounder could do, not what one does.

## Further reading

- Pearl,
  [Causal inference in statistics: an overview](https://ftp.cs.ucla.edu/pub/stat_ser/r350.pdf)
  (2009). The truncated factorisation, d-separation, the do-calculus, and
  the frontdoor derivation, compactly and with the notation used here.
- Shpitser and Pearl,
  [Complete identification methods for the causal hierarchy](https://www.jmlr.org/papers/v9/shpitser08a.html)
  (2008). The completeness of the do-calculus and the algorithm that decides
  identifiability.
- Ding,
  [*A First Course in Causal Inference*](https://arxiv.org/abs/2305.18793)
  (2023). Chapter 21 proves the LATE theorem in this page's notation, and
  chapters 17 and 19 cover the E-value and Rosenbaum-style p-values with
  worked data.
- Ding and VanderWeele,
  [Sensitivity analysis without assumptions](https://arxiv.org/abs/1507.03984)
  (2016). The bounding factor behind the E-value, with its proof.
- Hernán and Robins,
  [*Causal Inference: What If*](https://miguelhernan.org/whatifbook),
  chapters 6 to 8 and 16. Causal diagrams, confounding, and selection bias,
  and instrumental variables with a careful account of what each assumption
  buys.
