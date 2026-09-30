---
tier: research
minutes: 27
sources:
  - title: "Chernozhukov and colleagues, Double/debiased machine learning for treatment and structural parameters (2018)"
    url: "https://arxiv.org/abs/1608.00060"
  - title: "Kennedy, Semiparametric doubly robust targeted double machine learning: a review (2022)"
    url: "https://arxiv.org/abs/2203.06469"
  - title: "Nie and Wager, Quasi-oracle estimation of heterogeneous treatment effects (2021)"
    url: "https://arxiv.org/abs/1712.04912"
  - title: "Kennedy, Balakrishnan, Robins, and Wasserman, Minimax rates for heterogeneous causal effect estimation (2022)"
    url: "https://arxiv.org/abs/2203.00837"
  - title: "Aronow and Samii, Estimating average causal effects under general interference (2017)"
    url: "https://arxiv.org/abs/1305.6156"
  - title: "Hudgens and Halloran, Toward causal inference with interference (2008)"
    url: "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2600548/"
  - title: "Vig and colleagues, Causal mediation analysis for interpreting neural NLP: the case of gender bias (2020)"
    url: "https://arxiv.org/abs/2004.12265"
  - title: "Heimersheim and Nanda, How to use and interpret activation patching (2024)"
    url: "https://arxiv.org/abs/2404.15255"
  - title: "Méloux, Maniu, Portet, and Peyrard, Everything, everywhere, all at once: is mechanistic interpretability identifiable? (2025)"
    url: "https://arxiv.org/abs/2502.20914"
  - title: "Khan and Tamer, Irregular identification, support conditions, and inverse weight estimation (2010)"
    url: "https://www.econometricsociety.org/publications/econometrica/2010/11/01/irregular-identification-support-conditions-and-inverse-weight"
  - title: "Ma and Wang, Robust inference using inverse probability weighting (2020)"
    url: "https://arxiv.org/abs/1810.11397"
---

The core tier named four open areas: double machine learning, heterogeneous
effects and policies, interference, and causal claims about neural
networks. This page works the central technique of each through a complete
instance, maps what each line of work established, and states the open
problems as mathematical questions. The machine learning connection is
written out as interventions on a computation, with a numerical example of
the metric problem the core tier described in words.

## Worked technique: orthogonal scores and the product of errors

Take the target $\psi = \mathbb{E}[Y(1)] = \mathbb{E}[\mu_1(X)]$ under
ignorability and overlap, with nuisances $\mu_1(x) = \mathbb{E}[Y \mid T =
1, X = x]$ and $e(x) = P(T = 1 \mid X = x)$. The plug-in estimate
$\frac1n\sum_i\hat\mu_1(X_i)$ has bias $\mathbb{E}[\hat\mu_1 - \mu_1]$, first
order in the regression error. A flexible regression converging at
$n^{-1/4}$ leaves bias of order $n^{-1/4}$, which swamps the $n^{-1/2}$
sampling error and ruins any confidence interval.

The augmented inverse-probability-weighted score is

$$\varphi(O; \mu_1, e) = \mu_1(X) + \frac{T\,(Y - \mu_1(X))}{e(X)}$$

Hold estimated nuisances $(\hat\mu_1, \hat e)$ fixed, as if fitted on
independent data. Since
$\mathbb{E}[T(Y - \hat\mu_1(X)) \mid X] = e(X)(\mu_1(X) - \hat\mu_1(X))$,

$$\mathbb{E}[\varphi(O; \hat\mu_1, \hat e)] - \psi = \mathbb{E}\left[(\hat\mu_1 - \mu_1)\left(1 - \frac{e}{\hat e}\right)\right] = \mathbb{E}\left[\frac{(\hat\mu_1(X) - \mu_1(X))(\hat e(X) - e(X))}{\hat e(X)}\right]$$

The bias is a product of the two errors. If $\hat e \ge \epsilon > 0$,
Cauchy-Schwarz bounds it by $\epsilon^{-1}\lVert\hat\mu_1 - \mu_1\rVert_2
\lVert\hat e - e\rVert_2$, so two nuisances each converging at $o(n^{-1/4})$
give bias $o(n^{-1/2})$. It is also **doubly robust**: the bias is zero if
either nuisance is exact. The first-order insensitivity is **Neyman
orthogonality**. For a score $\varphi(O; \eta)$ with target $\psi$, it
requires $\frac{d}{dr}\mathbb{E}[\varphi(O; \eta + r(\eta' - \eta))]\big\rvert_{r=0}
= 0$ in every direction $\eta'$, and a product-form remainder has this
property.

**Why cross-fitting.** Split the sample into folds, fit $\hat\eta$ off-fold,
evaluate $\varphi$ on-fold, and average. Writing $P_n$ for the on-fold
empirical measure,

$$\hat\psi - \psi = (P_n - P)\varphi_\eta + (P_n - P)(\varphi_{\hat\eta} - \varphi_\eta) + P(\varphi_{\hat\eta} - \varphi_\eta)$$

The first term is the CLT term. The third is the product remainder above.
The second is the danger: with $\hat\eta$ fitted on the same data, it is an
empirical process term that needs a Donsker condition, which random
forests or neural networks need not satisfy. With $\hat\eta$ from an
independent fold, the term has conditional mean zero and conditional
variance $\lVert\varphi_{\hat\eta} - \varphi_\eta\rVert_2^2/n_k$ given the
off-fold data, so Chebyshev's inequality makes it $o_p(n^{-1/2})$ as soon as
$\lVert\varphi_{\hat\eta} - \varphi_\eta\rVert_2 \xrightarrow{p} 0$. No
complexity condition on the learner is needed.

**A second instance.** In the partially linear model $Y = \theta T + g(X) +
U$ with $\mathbb{E}[U \mid X, T] = 0$, write $\ell(X) = \mathbb{E}[Y \mid X]$
and $m(X) = \mathbb{E}[T \mid X]$. The naive score $(Y - \theta T -
g(X))T$ has derivative $-\mathbb{E}[h(X)T]$ in the direction $h$ of $g$,
which is nonzero, so an error in $\hat g$ biases $\hat\theta$ at first
order. The residual-on-residual score
$(Y - \ell(X) - \theta(T - m(X)))(T - m(X))$ has derivative
$-\mathbb{E}[h(X)(T - m(X))] = 0$ in $\ell$, and in the direction $h$ of $m$
its derivative is $\theta\,\mathbb{E}[h(X)(T - m(X))] - \mathbb{E}[U h(X)]
= 0$, because $Y - \ell(X) - \theta(T - m(X)) = U$. Regressing the residual
of $Y$ on the residual of $T$, with both residuals from cross-fitted
learners, is double machine learning for this model.

The efficient influence function for the average treatment effect is the
two-arm version of $\varphi$, and its variance, the semiparametric
efficiency bound, is

$$\mathbb{E}\left[\frac{\sigma_1^2(X)}{e(X)} + \frac{\sigma_0^2(X)}{1 - e(X)} + (\tau(X) - \tau)^2\right]$$

where $\sigma_t^2(x) = \operatorname{Var}(Y(t) \mid X = x)$. It is finite
only if $1/e(X)$ and $1/(1 - e(X))$ are integrable against the conditional
variances, which is where weak overlap enters the open problems below.

## Worked technique: a loss whose minimiser is the effect function

For heterogeneous effects the target is the function $\tau(x) =
\mathbb{E}[Y(1) - Y(0) \mid X = x]$. Let $m(x) = \mathbb{E}[Y \mid X = x] =
\mu_0(x) + e(x)\tau(x)$. Under ignorability,

$$Y - m(X) = (T - e(X))\,\tau(X) + \varepsilon, \qquad \mathbb{E}[\varepsilon \mid X, T] = 0$$

with $\varepsilon = Y - \mu_T(X)$. This is Robinson's decomposition. For any
candidate $\tau'$, the **R-loss** is

$$L(\tau') = \mathbb{E}\left[\left((Y - m(X)) - (T - e(X))\,\tau'(X)\right)^2\right] = \mathbb{E}[\varepsilon^2] + \mathbb{E}\left[e(X)(1 - e(X))\,(\tau(X) - \tau'(X))^2\right]$$

The cross term vanishes because $\mathbb{E}[\varepsilon \mid X, T] = 0$, and
$\mathbb{E}[(T - e(X))^2 \mid X] = e(X)(1 - e(X))$. So $L$ is minimised
exactly at $\tau$ wherever overlap holds, and its excess is a weighted
$L_2$ distance to $\tau$. Nie and Wager replace $m$ and $e$ by cross-fitted
estimates and minimise the empirical R-loss over a function class. Because
the loss inherits orthogonality from the residualisation, nuisance errors
enter only through products, and when both nuisances converge faster than
$n^{-1/4}$ the estimator achieves the rate of an oracle that knew $m$ and
$e$.

Kennedy, Balakrishnan, Robins, and Wasserman derive the minimax rate for
$\tau$ in Hölder classes. It has an elbow: above a threshold of nuisance
smoothness, the rate is that of nonparametric regression for $\tau$ alone;
below it, the rate is slower and interpolates towards the rate for
estimating a functional. The effect function is a hybrid of a regression
and a functional, and its difficulty depends on both.

Turning $\hat\tau$ into a decision is a second estimation problem. A policy
$\pi: \mathcal{X} \to \{0, 1\}$ has value $V(\pi) = \mathbb{E}[Y(\pi(X))]$,
and Athey and Wager maximise a doubly robust estimate of $V$ over a class
$\Pi$ of finite VC dimension $d$, proving regret of order
$\sqrt{d/n}$ against the best policy in $\Pi$. Overlap enters the constant.

## Worked technique: what a difference in means estimates under interference

Let each unit $i$ have neighbours $\mathcal{N}(i)$ and a linear-in-means
outcome

$$Y_i = \alpha + \tau T_i + \gamma\,\bar T_{\mathcal{N}(i)} + \varepsilon_i$$

where $\bar T_{\mathcal{N}(i)}$ is the treated share among $i$'s
neighbours. The policy question is usually the **global treatment effect**,
treating everyone against treating no one, which is $\tau + \gamma$.

Under independent Bernoulli$(p)$ assignment, a unit's own treatment is
independent of its neighbours', so $\mathbb{E}[\bar T_{\mathcal{N}(i)} \mid
T_i = 1] = \mathbb{E}[\bar T_{\mathcal{N}(i)} \mid T_i = 0] = p$, and the
difference in means converges to $\tau$. It estimates the direct effect,
not the global one, and misses $\gamma$. In a two-sided marketplace where
treated sellers take buyers from untreated ones, $\gamma < 0$, and the
experiment overstates what a full launch would deliver.

Cluster randomisation assigns whole groups together. If a fraction $\rho$
of each unit's neighbours lies outside its cluster and those clusters are
assigned independently, then $\mathbb{E}[\bar T_{\mathcal{N}(i)} \mid
\text{cluster treated}] - \mathbb{E}[\bar T_{\mathcal{N}(i)} \mid
\text{cluster control}] = 1 - \rho$, and the difference in means tends to
$\tau + (1 - \rho)\gamma$. The bias $-\rho\gamma$ shrinks with larger
clusters, and the variance grows because there are fewer of them. That
trade-off is the design problem. Hudgens and Halloran define direct,
indirect, total, and overall effects under two-stage randomisation, and
Aronow and Samii give Horvitz-Thompson estimators for any **exposure
mapping**, a known function of the assignment vector that determines each
unit's outcome.

## Interventions inside a network, written out

A trained model is a deterministic structural causal model. Fix a site,
say one attention head's output $h = g(x)$, and write the model's output as
$f(x, h)$, where $f$ also reads $x$ along paths that bypass the site. The
"units" are prompts, and the population is a distribution over pairs of a
clean prompt $x$ and a corrupted prompt $x'$ that differ in the feature
under study. Let $M$ be a scalar metric of the output, such as the
difference in logits between the right and wrong answers.

The following contrasts are the mediation quantities of Pearl, in the form
Vig and colleagues adapted to language models.

- **Total effect:** $M(f(x, g(x))) - M(f(x', g(x')))$.
- **Denoising, or restoring,** the site: $M(f(x', g(x))) - M(f(x',
  g(x')))$. This is the natural indirect effect of moving from $x'$ to $x$
  through the site, with the bypass paths held at $x'$. A large value says
  the site's clean activation is enough to restore the behaviour.
- **Noising, or corrupting,** the site: $M(f(x, g(x))) - M(f(x, g(x')))$.
  This is the indirect effect with the bypass paths held at $x$. A large
  value says the behaviour needs the site.

Heimersheim and Nanda frame the two as tests of sufficiency and necessity.
Each is the total effect minus a direct effect, but not the same one:
denoising leaves out $M(f(x, g(x))) - M(f(x', g(x)))$, the direct effect with
the site held at its clean value, and noising leaves out
$M(f(x, g(x'))) - M(f(x', g(x')))$, the direct effect with the site held at
its corrupted value. In a nonlinear network those two direct effects
differ, so denoising and noising need not agree, and their sum need not
equal the total effect.

**The metric changes the answer.** Suppose the logit difference is $-2$ on
the corrupted prompt and $8$ on the clean one, and two heads $A$ and $B$
each contribute half the gap additively in logits, so restoring either
alone moves the logit difference to $3$. In logit units each head restores
50 per cent. Switch to the probability of the right answer, which equals
$\sigma$ of the logit difference when the right and wrong answers are the
only two candidates. It is
$\sigma(-2) = 0.119$ corrupted, $\sigma(8) = 0.9997$ clean, and
$\sigma(3) = 0.953$ with one head restored, so each head restores
$(0.953 - 0.119)/(0.9997 - 0.119) \approx 95$ per cent. The probability
metric saturates, reports each head as nearly sufficient, and its
"percentages" sum to 189. Two papers reporting different metrics on the
same model are estimating different causal contrasts, which is the
substance of Zhang and Nanda's warning.

**Ablations are different interventions.** Zero ablation is $do(h = 0)$.
Mean ablation is $do(h = \mathbb{E}_D[g(X)])$. Resample ablation is $do(h =
g(X^\ast))$ with $X^\ast$ drawn independently from the data distribution, a
stochastic intervention. Only the last keeps $h$ within the marginal
distribution the downstream layers were trained on, though not within its
joint distribution with the other activations, so the first two
confound "the model needs this information" with "the model breaks on an
activation it never sees". Causal abstraction makes the target precise: a
high-level causal model with variables $Z_1, \dots, Z_k$ is implemented by
the network under an alignment of each $Z_j$ to a subspace of activations,
if interchange interventions, which set a subspace to its value on another
input, change the output exactly as the high-level model's counterfactuals
predict.

## A map of the literature

The following lines of work fix the floor each open problem stands on.

- **Identification.** Rubin's potential outcomes, Robins's g-formula for
  time-varying treatments, and Pearl's do-calculus, made complete by
  Shpitser and Pearl.
- **Efficiency and double robustness.** Robins, Rotnitzky, and Zhao
  introduced augmented weighting. Hahn computed the efficiency bound above.
  Targeted maximum likelihood and double machine learning are two routes to
  estimators attaining it with flexible nuisances. Kennedy's review unifies
  them through the influence function.
- **Heterogeneity and policy.** Causal forests gave pointwise intervals.
  Meta-learners, the S-, T-, X-, R-, and DR-learners, reduce effect
  estimation to regression steps. Minimax theory for $\tau$ is due to
  Kennedy and coauthors. Policy learning with regret bounds is due to Athey
  and Wager.
- **Interference.** Hudgens and Halloran's two-stage designs, Aronow and
  Samii's exposure mappings, and a line of platform-experiment work treating
  interference as a decision problem.
- **Sensitivity.** Rosenbaum's $\Gamma$ for matched designs and the
  assumption-free bounding factor of Ding and VanderWeele.
- **Interpretability.** Vig and colleagues brought mediation analysis to
  language models, Meng and colleagues localised facts by causal tracing,
  Wang and colleagues and Conmy and colleagues found and automated circuit
  discovery, Geiger and colleagues supplied causal abstraction, and Méloux
  and colleagues showed that explanations found this way need not be
  unique.

## Open problems, stated precisely

**Inference under weak overlap.** When $\mathbb{E}[\sigma_1^2(X)/e(X)] =
\infty$, the efficiency bound is infinite and, as
[Khan and Tamer](https://www.econometricsociety.org/publications/econometrica/2010/11/01/irregular-identification-support-conditions-and-inverse-weight)
show, no estimator of the average effect is $\sqrt n$-consistent. The attainable rate depends on how much
mass $e(X)$ puts near zero. Trimming units with $e(X) < c$ restores
regularity but changes the estimand to an effect on a subpopulation defined
by the propensity model. [Ma and Wang](https://arxiv.org/abs/1810.11397)
give resampling-based inference for the inverse-weighting estimator that
adapts to how close the weights come to zero, across a range of trimming
thresholds, and corrects the trimming bias. What remains open is the same
guarantee for doubly robust estimators with machine-learned nuisances, and
whether any interval valid uniformly over a class of propensity tails has
length matching the minimax rate for each tail.

**Adaptive estimation of the effect function.** The estimator that attains
the Kennedy-Balakrishnan-Robins-Wasserman rate takes the smoothness of
$\tau$ and of the nuisances as inputs and uses higher-order influence
function corrections. The question is whether a single estimator attains
the minimax rate simultaneously over a range of smoothness levels, and
whether the widely used R- and DR-learners with generic machine learning
nuisances do so under conditions checkable from data.

**Global effects without a known network.** The linear-in-means analysis
needs $\mathcal{N}(i)$. Platform experiments rarely know it. The question
is to characterise which designs, for example staggered rollouts across
several periods, identify $\tau + \gamma$ under interference whose graph is
unknown but whose strength is bounded, and at what rate in the number of
units and periods.

**When is a circuit identified?** Méloux and colleagues exhibit small
networks where several circuits reproduce a behaviour and one circuit
admits several high-level interpretations under the criteria in use. In
causal-abstraction terms, the question is an identification problem: given
the family of interchange interventions an experimenter can perform and a
metric $M$, under what conditions is the high-level model, together with
its alignment, unique up to relabelling? The answer would say which
patching experiments license a claim that a model "uses" a feature, in the
same way the backdoor criterion says which regressions license a causal
claim.

## Further reading

- Chernozhukov and colleagues,
  [Double/debiased machine learning for treatment and structural parameters](https://arxiv.org/abs/1608.00060)
  (2018). Neyman orthogonality, cross-fitting, and the partially linear
  model worked in full.
- Kennedy,
  [Semiparametric doubly robust targeted double machine learning: a review](https://arxiv.org/abs/2203.06469)
  (2022). The influence-function view that unifies the product-remainder
  argument across estimands.
- Nie and Wager,
  [Quasi-oracle estimation of heterogeneous treatment effects](https://arxiv.org/abs/1712.04912)
  (2021). The R-loss and its oracle guarantee.
- Aronow and Samii,
  [Estimating average causal effects under general interference](https://arxiv.org/abs/1305.6156)
  (2017). Exposure mappings and design-based estimators when units affect
  one another.
- Heimersheim and Nanda,
  [How to use and interpret activation patching](https://arxiv.org/abs/2404.15255)
  (2024). Noising, denoising, and metric choice, written for practitioners.
- Méloux, Maniu, Portet, and Peyrard,
  [Is mechanistic interpretability identifiable?](https://arxiv.org/abs/2502.20914)
  (2025). Non-identifiability of circuit explanations on networks small
  enough to enumerate.
