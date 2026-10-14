---
tier: research
minutes: 22
sources:
  - "Vovk, Gammerman, and Shafer (2022), Algorithmic learning in a random world, 2nd edition, https://doi.org/10.1007/978-3-031-06649-8"
  - "Lei, G'Sell, Rinaldo, Tibshirani, and Wasserman (2018), Distribution-free predictive inference for regression, https://arxiv.org/abs/1604.04173"
  - "Barber, Candès, Ramdas, and Tibshirani (2021), Predictive inference with the jackknife+, https://arxiv.org/abs/1905.02928"
  - "Romano, Patterson, and Candès (2019), Conformalized quantile regression, https://arxiv.org/abs/1905.03222"
  - "Tibshirani, Barber, Candès, and Ramdas (2019), Conformal prediction under covariate shift, https://arxiv.org/abs/1904.06019"
  - "Gibbs and Candès (2021), Adaptive conformal inference under distribution shift, https://arxiv.org/abs/2106.00170"
  - "Angelopoulos, Bates, Fisch, Lei, and Schuster (2022), Conformal risk control, https://arxiv.org/abs/2208.02814"
  - "Gibbs, Cherian, and Candès (2023), Conformal prediction with conditional guarantees, https://arxiv.org/abs/2305.12616"
questions:
  - q: 'Why does split conformal prediction cover with probability at least $1-\alpha$ for any model, and why is the coverage at most $1-\alpha+1/(n+1)$ when scores have no ties?'
    a: |
      The model is fitted on data separate from the $n$ calibration points, so it is a fixed function when the scores are computed, and the $n+1$ scores of the calibration points and the test point are exchangeable. The rank of the test score among all $n+1$ is then uniform on $\{1,\dots,n+1\}$ when there are no ties. The test point is covered exactly when its score is at most the $k$-th smallest calibration score, with $k = \lceil (1-\alpha)(n+1)\rceil$, which happens when its rank is at most $k$, an event of probability $k/(n+1)$. That number is at least $1-\alpha$ and less than $1-\alpha+1/(n+1)$ by the definition of the ceiling. Ties only push the rank down, so the lower bound survives them.
  - q: 'Why can''t any procedure give distribution-free conditional coverage $P(Y \in C(X) \mid X = x) \ge 1-\alpha$ with finite-length intervals?'
    a: |
      Conditional coverage at a point $x$ that has probability zero must hold for every distribution, including ones that differ from the true one only in a tiny neighbourhood of $x$ that a finite sample almost never visits. The procedure can't tell those distributions apart from the data, so it has to cover the label under all of them, and their conditional laws at $x$ can put mass arbitrarily far out. Vovk, Lei and Wasserman, and Barber and coauthors make this precise: at almost every non-atom $x$, such a set has infinite Lebesgue measure with probability at least $1-\alpha$. Every useful relaxation, such as Mondrian, localised, or function-class coverage, weakens the target from every $x$ to groups or weighted averages that a finite sample can estimate.
  - q: 'What does the adaptive conformal inference update guarantee, and what doesn''t it guarantee?'
    a: |
      The update $\alpha_{t+1} = \alpha_t + \gamma(\alpha - \mathrm{err}_t)$ lowers the working level after a miss and raises it after a cover. Summing the updates shows that the average miscoverage over $T$ steps differs from $\alpha$ by at most $(\max\{\alpha_1, 1-\alpha_1\} + \gamma)/(\gamma T)$, for any sequence of data, with no exchangeability. With $\alpha_1 = 0.1$, $\gamma = 0.005$, and $T = 10{,}000$, that bound is $0.0181$. It is a long-run frequency statement: it says nothing about coverage at a particular time, on a particular subgroup, or in a short window, and a large $\gamma$ buys fast reaction at the cost of erratic set sizes.
  - q: 'How does conformal risk control generalise split conformal, and what condition on the loss does it need?'
    a: |
      Split conformal controls the expected value of one loss, the miscoverage indicator $1\{Y \notin C_\lambda(X)\}$, as a function of a threshold $\lambda$. Conformal risk control allows any loss $L_i(\lambda)$ bounded above by $B$ and nonincreasing in $\lambda$, such as a false negative rate over the tokens or labels a set should contain. It picks the smallest $\lambda$ with $\frac{n}{n+1}\hat R_n(\lambda) + \frac{B}{n+1} \le \alpha$ and proves $\mathbb{E}[L_{n+1}(\hat\lambda)] \le \alpha$ under exchangeability. Monotonicity is what lets the rank-style argument go through; without it the authors' Learn then Test framework, which uses multiple testing over a grid of $\lambda$, takes over and gives a high-probability rather than an expected-value guarantee.
---

What is settled about conformal prediction is the marginal guarantee:
under exchangeability, a rank argument gives finite-sample coverage around
any model at all. What is not settled is everything a user wants beyond it.
Coverage for each person rather than on average is impossible in full
generality, and how close you can get is open. Exchangeability fails under
drift, feedback, and adaptive data collection, and how much coverage
survives depends on quantities you usually can't estimate. Language model
outputs, which have no natural label space, are a stress test for both.

## What is settled

Write $Z_i = (X_i, Y_i)$ and let $S_i = s(X_i, Y_i)$ be a score, such as
$|Y_i - \hat\mu(X_i)|$, from a model fitted on separate data. If
$S_1, \dots, S_{n+1}$ are exchangeable and $\hat q$ is the $k$-th smallest
of $S_1,\dots,S_n$ with $k = \lceil (1-\alpha)(n+1) \rceil \le n$, then the
split conformal set $C(x) = \{y : s(x, y) \le \hat q\}$ satisfies

$$1-\alpha \;\le\; P\{Y_{n+1} \in C(X_{n+1})\} \;<\; 1-\alpha + \frac{1}{n+1},$$

the upper bound needing no ties. With $n = 19$ and $\alpha = 0.1$, the set
uses the 18th smallest score and covers with probability exactly $0.9$.
Given the calibration set, coverage is $\operatorname{Beta}(k, n+1-k)$, so
it concentrates at rate $n^{-1/2}$. Full conformal refits a symmetric
algorithm on the data augmented with each candidate $(x, y)$ and keeps the
$y$ whose score is not in the top $\alpha$ fraction, which costs one fit per
candidate but no held-out data. The jackknife+ of Barber and coauthors uses
leave-one-out fits and guarantees $1-2\alpha$ for any symmetric algorithm,
CV+ does the same with $K$ folds up to a small correction, and both give
close to $1-\alpha$ when the algorithm is stable. Conformalised quantile
regression scores $\max\{\hat q_{\alpha/2}(x) - y,\, y - \hat q_{1-\alpha/2}(x)\}$,
so the interval inherits the width a quantile regression learns and adapts
to heteroscedasticity. With known likelihood ratio $w = dP^{\text{test}}_X / dP_X$,
Tibshirani and coauthors replace the empirical quantile by a $w$-weighted
one with a point mass at $+\infty$ for the test point, and coverage holds
exactly under covariate shift.

## Open questions

**How much conditional coverage is achievable.** Distribution-free coverage
at every $x$ forces infinite sets, as
[The limits of distribution-free conditional predictive inference](https://arxiv.org/abs/1903.04684)
(2021) shows. Mondrian conformal calibrates within fixed groups, and
[localised conformal prediction](https://arxiv.org/abs/2106.08460) (2023)
weights calibration points by distance to $x$. Gibbs, Cherian, and Candès
recast conditional coverage as coverage under every shift $f$ in a class
$\mathcal F$, asking
$\mathbb{E}[f(X)(1\{Y \in C(X)\} - (1-\alpha))] \ge 0$ for nonnegative
$f \in \mathcal F$, and attain it exactly for finite-dimensional
$\mathcal F$. Choosing $\mathcal F$ from data without paying for the search,
and characterising the trade-off between the richness of $\mathcal F$ and
set size, are open.

**Training-conditional validity for methods that reuse data.** Split
conformal is valid with high probability over the calibration draw, but
[Bian and Barber](https://arxiv.org/abs/2205.03647) (2023) show that full
conformal and the jackknife+ can fail that guarantee with no further
assumption, and
[Liang and Barber](https://arxiv.org/abs/2311.04295) (2023) recover it under
algorithmic stability. Which stability notions hold for deep networks
trained by stochastic gradient descent, and whether they can be checked
from data, is unresolved.

**Shift whose size you can't estimate.**
[Conformal prediction beyond exchangeability](https://arxiv.org/abs/2202.13415)
(2023) bounds the coverage loss by
$\sum_i \tilde w_i\, d_{\mathrm{TV}}(Z, Z^{i})$, where $Z^i$ swaps the
$i$-th and test points, but the total variation terms are not identifiable
from one realisation of a drifting sequence. Weighted conformal needs the
likelihood ratio, and an estimated ratio carries no finite-sample
guarantee. A data-driven bound on the gap, or a test that detects when it
has grown, would turn a robustness statement into a usable one.

**Online coverage beyond long-run averages.** Adaptive conformal inference
updates a working level by $\alpha_{t+1} = \alpha_t + \gamma(\alpha - \mathrm{err}_t)$
and guarantees $|T^{-1}\sum_t \mathrm{err}_t - \alpha| \le (\max\{\alpha_1, 1-\alpha_1\}+\gamma)/(\gamma T)$
for any sequence. Gibbs and Candès's
[follow-up](https://arxiv.org/abs/2208.08401) (2022) tunes $\gamma$ to get
small regret on every window of fixed width, and
[conformal PID control](https://arxiv.org/abs/2307.16895) (2023) adds
error integration and a forecaster. None controls set size or coverage
within subgroups over time, and that combination is open.

**Calibration labels that are themselves noisy.** Conformal assumes the
calibration labels are the truth.
[Label noise robustness of conformal prediction](https://arxiv.org/abs/2209.14295)
(2022) shows coverage stays conservative for dispersive noise and can fail
otherwise. For language models, the labels are often a judge model's
verdicts, whose errors are neither dispersive nor independent of the
scores.

## How to think about this

Every conformal guarantee is a statement about a rank under a symmetry.
To extend one, find the group of permutations under which the data and the
procedure are still invariant, or the reweighting that restores invariance,
and count. Weighted conformal, Mondrian conformal, and conformal risk
control are each this move with a different symmetry, and Barber and
Tibshirani's [unifying view](https://arxiv.org/abs/2504.02292) (2025) makes
that explicit.

When symmetry fails, the proof technique becomes a coupling: compare the
real sequence to an exchangeable one and pay the total variation distance
between them. A good question names a departure, such as drift, feedback,
or a non-symmetric algorithm, and asks for a bound in terms of something
estimable.

A result is publishable when it gives a guarantee the field thought
impossible, proves a matching impossibility, or makes sets shorter without
weakening coverage. A method that reports better empirical coverage without
a theorem is not, because any split conformal wrapper already covers.

## In modern machine learning

The postgraduate tier of
[Statistics inside language models](/book/28-statistics-inside-language-models)
covers the basic transfer: sampling until a set of generations contains an
admissible answer, and backing off claims until a factuality guarantee
holds. Three further moves extend it.

**The label set became the choice set an agent acts on.**
[Kumar and coauthors](https://arxiv.org/abs/2305.18404) (2023) apply
classification conformal sets to a language model's multiple-choice
answers, and the classical object, a set of class labels, becomes a set of
candidate answers whose size measures uncertainty.
[KnowNo](https://arxiv.org/abs/2307.01928) (2023) uses the same set for a
robot planner and asks a human for help whenever the set holds more than
one action, so set size becomes a decision rule.

**Coverage became risk.**
[Conformal risk control](https://arxiv.org/abs/2208.02814) (2022) replaces
the miscoverage indicator by any bounded loss $L_i(\lambda)$ nonincreasing
in a threshold $\lambda$, picks the smallest $\lambda$ with
$\frac{n}{n+1}\hat R_n(\lambda) + \frac{B}{n+1} \le \alpha$, and guarantees
$\mathbb{E}[L_{n+1}(\hat\lambda)] \le \alpha$. The loss can be a token-level
false negative rate, which a coverage indicator can't express.

**Marginal factuality became conditional factuality.**
[Cherian, Gibbs, and Candès](https://arxiv.org/abs/2406.09714) (2024) carry
the function-class guarantee into claim filtering, so the factuality level
holds per topic rather than on average, and they relax the level where
holding it would delete most claims. The open question about choosing
$\mathcal F$ is the same question here.

## Where to start reading

- Angelopoulos and Bates,
  [A gentle introduction to conformal prediction and distribution-free uncertainty quantification](https://arxiv.org/abs/2107.07511)
  (2021). The fastest route to running code and the main variants.
- Angelopoulos, Barber, and Bates,
  [Theoretical foundations of conformal prediction](https://arxiv.org/abs/2411.11824)
  (2024). The proofs, from exchangeability through weighted and full
  conformal to conditional coverage.
- Vovk, Gammerman, and Shafer,
  [Algorithmic learning in a random world](https://doi.org/10.1007/978-3-031-06649-8)
  (2022). The origin of the field, including Mondrian and online validity.
- Lei, G'Sell, Rinaldo, Tibshirani, and Wasserman,
  [Distribution-free predictive inference for regression](https://arxiv.org/abs/1604.04173)
  (2018). Split and full conformal for regression, with their efficiency.
- Barber, Candès, Ramdas, and Tibshirani,
  [Predictive inference with the jackknife+](https://arxiv.org/abs/1905.02928)
  (2021). Why the plain jackknife fails and how one change fixes it.
- Romano, Patterson, and Candès,
  [Conformalized quantile regression](https://arxiv.org/abs/1905.03222)
  (2019). The standard adaptive interval for regression.
- Gibbs and Candès,
  [Adaptive conformal inference under distribution shift](https://arxiv.org/abs/2106.00170)
  (2021). The online update and its distribution-free long-run guarantee.
- Gibbs, Cherian, and Candès,
  [Conformal prediction with conditional guarantees](https://arxiv.org/abs/2305.12616)
  (2023). The function-class view of conditional coverage.
