---
tier: research
minutes: 20
sources:
  - title: "Wang and Ramdas (2022), False discovery rate control with e-values"
    url: "https://arxiv.org/abs/2009.02824"
  - title: "Ramdas and Wang (2025), Hypothesis testing with e-values"
    url: "https://arxiv.org/abs/2410.23614"
  - title: "Ignatiadis, Wang, and Ramdas, Asymptotic and compound e-values: multiple testing and empirical Bayes"
    url: "https://arxiv.org/abs/2409.19812"
  - title: "Javanmard and Montanari (2018), Online rules for control of false discovery rate and false discovery exceedance"
    url: "https://arxiv.org/abs/1603.09000"
  - title: "Dwork, Feldman, Hardt, Pitassi, Reingold, and Roth (2015), Generalization in adaptive data analysis and holdout reuse"
    url: "https://arxiv.org/abs/1506.02629"
  - title: "Blum and Hardt (2015), The Ladder: a reliable leaderboard for machine learning competitions"
    url: "https://arxiv.org/abs/1502.04585"
  - title: "Steinke and Ullman (2015), Interactive fingerprinting codes and the hardness of preventing false discovery"
    url: "https://arxiv.org/abs/1410.1228"
  - title: "Roelofs and colleagues (2019), A meta-analysis of overfitting in machine learning"
    url: "https://papers.nips.cc/paper/9117-a-meta-analysis-of-overfitting-in-machine-learning"
  - title: "Dobriban (2026), The Benjamini-Hochberg procedure can fail to control the FDR for correlated two-sided Gaussian tests"
    url: "https://arxiv.org/abs/2607.12208"
  - title: "Lei (2026), How much can Gaussian dependence inflate the Benjamini-Hochberg procedure's FDR?"
    url: "https://arxiv.org/abs/2607.14812"
  - title: "Bassily and colleagues (2016), Algorithmic stability for adaptive data analysis"
    url: "https://arxiv.org/abs/1511.02513"
---

The core tier named the open fronts: false discovery rate control under
unknown dependence, selection-aware inference, the winner's curse on public
leaderboards, and the empirical record of the replication crisis. This page
works through the proof techniques those fronts rely on, each with a small
instance you can check by hand. It covers the one-line e-BH argument and its
real power cost, the four-line proof that an online rule controls the false
discovery rate, and the arithmetic that separates non-adaptive from adaptive
reuse of a test set. It then maps the literature by what each line of work
established and states the open problems at the level of a theorem you could
try to prove.

## The e-BH argument, and what it costs

An **e-value** for $H_i$ is a random variable $e_i \ge 0$ with
$\mathbb{E}[e_i] \le 1$ when $H_i$ is true. Markov's inequality makes it a
test: $P(e_i \ge 1/\alpha) \le \alpha$. The **e-BH** procedure at level $q$
sorts the e-values in decreasing order, $e_{[1]} \ge \dots \ge e_{[m]}$, and
rejects the $R$ largest, where

$$R = \max\left\{k : e_{[k]} \ge \frac{m}{qk}\right\}$$

**The whole proof.** Every rejected $i$ has $e_i \ge m/(qR)$, which
rearranges to $1/R \le q e_i/m$. So, pointwise,

$$\frac{V}{\max(R,1)} = \sum_{i \in I_0} \frac{\mathbf{1}\{i \text{ rejected}\}}{\max(R,1)} \le \sum_{i \in I_0} \frac{q\, e_i}{m}$$

Taking expectations gives $\text{FDR} \le (m_0/m)q$. No step conditioned on
anything, so the dependence between the $e_i$ never entered. Compare the
postgraduate deep dive, where the p-value proof needed either the law of
$p_i$ given $p_{-i}$ or the harmonic-number bound. Wang and Ramdas call the
pointwise inequality **self-consistency**. It is the whole reason e-values
compose: any rule whose rejections all satisfy $e_i \ge m/(qR)$ inherits the
guarantee.

**A worked instance of the cost.** Take $m = 1000$ one-sided $z$-tests at
$q = 0.1$ and compare the threshold each method needs for its first
rejection.

- BH needs $p \le q/m = 10^{-4}$, that is, $z \ge 3.72$.
- Benjamini-Yekutieli divides by $H_{1000} = 7.49$ and needs $z \ge 4.20$.
- e-BH with the likelihood-ratio e-value $e = \exp(\delta z - \delta^2/2)$,
  valid under $N(0,1)$ for any $\delta$ fixed in advance, needs
  $e \ge m/q = 10^4$. The best fixed choice, $\delta = \sqrt{2\ln 10^4} = 4.29$,
  requires $z \ge 4.29$.

For ten rejections the three thresholds are $3.09$, $3.65$, and $3.76$,
the last keeping $\delta = 4.29$. Re-optimising $\delta$ for ten rejections
lowers it to $3.72$. So a
well-chosen e-value, used for robustness to dependence, costs slightly more
than the worst-case p-value correction in this example, not less. The reason
is visible in the tails. A p-value threshold $t$ corresponds to
$z^2/2 \approx \ln(1/t) - \ln(z\sqrt{2\pi})$, from the Mills ratio. A
likelihood-ratio e-value gives up that $\ln(z\sqrt{2\pi}) \approx 2.4$, and
Benjamini-Yekutieli pays $\ln H_m \approx 2.0$. Converting p-values into
e-values with a calibrator such as $e = \kappa p^{\kappa-1}$ is far worse: at
$p = 10^{-4}$ and $\kappa = 1/2$ it gives $e = 50$, nowhere near $10^4$.

Two developments narrow the gap. Boosting replaces each $e_i$ by a larger
$b_i e_i$ whenever that keeps the self-consistency step valid under the known
marginal law. The compound e-value view of
[Ignatiadis, Wang, and Ramdas](https://arxiv.org/abs/2409.19812) shows that
the constraint $\mathbb{E}[e_i] \le 1$ for each $i$ can be relaxed to
$\sum_{i \in I_0}\mathbb{E}[e_i] \le m$, and that every FDR-controlling
procedure is e-BH applied to some compound e-values. That result turns power
questions about FDR procedures into optimisation over compound e-values.

## Online testing, proved in four lines

In online multiple testing the hypotheses arrive one at a time, and you must
decide on $H_t$ using only $p_t$ and past decisions. Foster and Stine's
[alpha-investing](https://ideas.repec.org/a/bla/jorssb/v70y2008i2p429-444.html)
(2008) treats $\alpha$ as wealth: each test spends some, and each rejection
earns some back. It controls a modified FDR,
$\mathbb{E}[V]/(\mathbb{E}[R] + \eta)$ for a constant $\eta > 0$.
[Javanmard and Montanari](https://arxiv.org/abs/1603.09000) proved FDR
control proper for a family of such rules. The simplest, **LOND**, is
instructive because its proof is short.

Fix nonnegative weights $\gamma_t$ with $\sum_t \gamma_t \le 1$, and let
$R(t)$ be the number of rejections among the first $t$ hypotheses. LOND
rejects $H_t$ when

$$p_t \le \alpha_t = q\,\gamma_t\,\big(R(t-1) + 1\big)$$

**Claim.** If each null $p_t$ is uniform and independent of
$p_1, \dots, p_{t-1}$, then for every horizon $T$, $\text{FDR}(T) \le q$.

*Proof.* If $H_t$ is rejected, then $R(T) \ge R(t-1) + 1$. So

$$\text{FDR}(T) \le \sum_{t \le T,\, t \in I_0} \mathbb{E}\left[\frac{\mathbf{1}\{p_t \le \alpha_t\}}{R(t-1)+1}\right] = \sum_{t \in I_0} \mathbb{E}\left[\frac{\alpha_t}{R(t-1)+1}\right] = q\sum_{t \in I_0}\gamma_t \le q$$

where the middle step conditions on the past, which fixes both $\alpha_t$
and $R(t-1)$, and uses the uniformity of $p_t$. $\square$

With $q = 0.1$ and $\gamma_t = 6/(\pi^2 t^2)$, the first threshold is
$\alpha_1 = 0.0608$. A stream $0.01, 0.3, 0.004, 0.5, 0.02$ rejects at
$t = 1$, since $0.01 \le 0.0608$. It keeps $t = 2$, since
$0.3 > 0.0304$. It rejects at $t = 3$, where one past rejection doubles the
budget to $\alpha_3 = 0.1 \cdot (6/9\pi^2) \cdot 2 = 0.0135$. At $t = 5$ it
keeps $0.02$ against $\alpha_5 = 0.0073$. The weights decay like $t^{-2}$,
so a long stream with few early discoveries starves. That weakness motivated
LORD, which spends from the time of the last rejection, and SAFFRON, which
adapts to the null proportion in the way Storey's estimator does offline.

## Adaptive reuse of a test set, quantified

A test set of $n$ labelled points estimates the accuracy of a classifier
$f$ by the empirical mean $\hat a(f)$. For $k$ classifiers fixed in advance,
Hoeffding's inequality and a union bound, which is Bonferroni by another
name, give

$$P\left(\max_{j \le k} |\hat a(f_j) - a(f_j)| > \sqrt{\frac{\ln(2k/\delta)}{2n}}\right) \le \delta$$

With $n = 10{,}000$, $k = 1000$, and $\delta = 0.05$, every estimate is within
$0.023$ of the truth at once. The dependence on $k$ is logarithmic, which is
why a fixed benchmark can rank thousands of pre-specified models.

The bound fails when $f_j$ is chosen after seeing $\hat a(f_1), \dots,
\hat a(f_{j-1})$. The simplest attack shows how badly, and it needs only one
adaptive query: the first $k$ submissions are fixed in advance, and only the
last depends on their scores. Let the labels be
random signs, so every classifier has true accuracy $1/2$. Submit $k$
uniformly random labellings, keep those whose test accuracy exceeds $1/2$,
and submit their majority vote. In a simulation with $n = 10{,}000$, the vote
scores $0.521$ on the test set for $k = 100$, $0.571$ for $k = 1000$, and
$0.639$ for $k = 4000$, all with true accuracy exactly $0.5$. The bias grows
like $\sqrt{k/n}$, which Blum and Hardt show is the right order for this
attack. No single submission was dishonest. The selection did the damage.

The literature has pinned down the rates:

- **Sample splitting.** Answering each query on fresh data needs about
  $k/\alpha^2$ samples for accuracy $\alpha$ on $k$ adaptive queries.
- **Differential privacy.** [Dwork and colleagues](https://arxiv.org/abs/1506.02629)
  showed that answering through a differentially private mechanism transfers
  generalisation to adaptively chosen queries. Later work by
  [Bassily and colleagues](https://arxiv.org/abs/1511.02513) brought the
  sample size to roughly $\sqrt{k}/\alpha^2$ up to logarithmic factors, for
  $k \ll n^2$, a quadratic saving.
- **Hardness.** [Steinke and Ullman](https://arxiv.org/abs/1410.1228) proved
  that no computationally efficient mechanism can answer order $n^2$
  adaptively chosen statistical queries from $n$ samples. So, for efficient
  mechanisms, the $\sqrt{k}$ scaling cannot be improved to $\log k$ in
  general.
- **Leaderboards.** A leaderboard only needs to report whether a submission
  beats the best so far. [Blum and Hardt's Ladder](https://arxiv.org/abs/1502.04585)
  reports a score only when it improves by a margin, and it achieves error
  $O\big((\log k / n)^{1/3}\big)$ against any adaptive analyst. The
  information-theoretic lower bound is $\Omega\big(\sqrt{\log k / n}\big)$.

The empirical record is more reassuring than the worst case.
[Roelofs and colleagues](https://papers.nips.cc/paper/9117-a-meta-analysis-of-overfitting-in-machine-learning)
compared public and private leaderboards across more than a hundred Kaggle
competitions and found little evidence of substantial adaptive overfitting.
[Recht and colleagues](https://arxiv.org/abs/1902.10811) rebuilt an ImageNet
test set and found accuracy drops of about 11 to 14 points, with model
gains on the old test set carrying over to the rebuilt one. They attributed
the drop to the rebuilt set holding slightly harder images, not to years of
adaptive reuse. Explaining
the gap between the $\sqrt{k/n}$ worst case and this benign practice is a
live problem. Candidate explanations include the similarity of submitted
models to each other, which shrinks the effective $k$.

## The winner's curse, computed

Suppose $k$ model variants have the same true accuracy $a$ and are scored on
a common benchmark of $n$ items, with approximately independent errors of
standard deviation $s = \sqrt{a(1-a)/n}$. The reported score is the maximum.
Its expected excess over $a$ is $s\,\mathbb{E}[\max_{j \le k} Z_j]$ for
independent standard normals $Z_j$. That expectation is $1.54$ for $k = 10$,
$2.25$ for $k = 50$, and $3.24$ for $k = 1000$, growing like $\sqrt{2\ln k}$.

With $a = 0.7$ and $n = 1000$, $s = 0.0145$. The best of 50 equally good
variants is expected to report about $0.733$, an inflation of $3.3$ points
that no individual evaluation caused. Real variants are positively
correlated, which lowers the inflation, and they differ in true accuracy,
which lowers it further. The disclosed score still has a positive bias
whenever more than one variant is tried and only the best is reported.

Three corrections exist, and they trade off in the way the postgraduate core
described for the lasso:

- **Splitting.** Select on one half, report on the other. The result is
  unbiased and costs half the benchmark.
- **Conditioning.** Report the distribution of the winner's score
  conditional on its having won. The truncated-normal machinery of the
  polyhedral lemma applies, with the selection event
  $\{\hat a_j \ge \hat a_l \text{ for all } l\}$.
- **Simultaneous inference.** Build intervals valid for all $k$ at once, so
  that selection cannot invalidate them. The zoom correction of
  [Zrnic and Fithian](https://arxiv.org/abs/2411.18569) adapts to how much
  selection bias is present and allows arbitrary dependence between
  candidates.

All three need $k$, and the unsolved part on public leaderboards is that
$k$ is private.

## A map of the literature, and the open problems stated precisely

The following list sorts the literature by what each line of work
established.

- **Family-wise error.** Bonferroni's inequality; Holm (1979) and closed
  testing (Marcus, Peritz, and Gabriel, 1976) for uniform improvements with
  no dependence assumption; Westfall and Young (1993) for resampling-based
  control that uses the actual dependence.
- **False discovery rate.** Benjamini and Hochberg (1995) for the target and
  the procedure; Benjamini and Yekutieli (2001) for PRDS and the harmonic
  correction; Storey (2002, 2003) and Efron (2001 onward) for the adaptive
  and empirical Bayes readings.
- **Selection.** Berk and colleagues (2013) for simultaneous post-selection
  inference, the polyhedral lemma of Lee and colleagues (2016) for exact
  conditional inference, and Barber and Candès (2015) and Candès and
  colleagues (2018) for knockoffs.
- **E-values.** Vovk and Wang (2021) for calibration and merging, Wang and
  Ramdas (2022) for e-BH, and the
  [Ramdas and Wang monograph](https://arxiv.org/abs/2410.23614) for the
  unified theory.
- **Online and adaptive.** Foster and Stine (2008), Javanmard and Montanari
  (2018), and the LORD and SAFFRON family for streams; Dwork and colleagues
  (2015) and Blum and Hardt (2015) for adaptive reuse.

The open problems below are stated so you could write down a theorem.

1. **The size of BH's failure for two-sided Gaussian tests.** Let
   $Z \sim N(\mu, \Sigma)$ with unit diagonal and two-sided p-values, and
   define $\rho_m(q) = \sup_{\Sigma, \mu} \text{FDR}_{\text{BH}}/q$ over all
   such models with $m$ tests. PRDS arguments do not apply.
   [Dobriban (2026)](https://arxiv.org/abs/2607.12208) proved
   $\text{FDR} > 0.0104$ at $q = 0.01$ for large $m$.
   [Lei (2026)](https://arxiv.org/abs/2607.14812) then showed that
   $\sup_m \rho_m(q)$ is at least of order $\sqrt{\log(1/q)}$, so no
   universal multiplicative bound exists as $q \to 0$, and proved a matching
   upper bound of order $q\sqrt{\log(1/q)}$ for one-common-factor models.
   What remains: is $\sup_m \rho_m(q)$ finite at each fixed $q$? What is the
   sharp constant, and does the order $\sqrt{\log(1/q)}$ hold beyond factor
   models? For which $m$ does BH still control FDR at $q$, given that the
   known counterexamples need many tests and the general bound only gives
   $\rho_m \le H_m$?
2. **Power-optimal FDR control under known dependence.** Given a known
   Gaussian covariance, characterise the procedure that maximises expected
   true discoveries subject to $\text{FDR} \le q$. By the compound e-value
   theorem it is e-BH on some compound e-values, so the question is which
   ones. The independent, exchangeable case connects to compound decision
   theory. The correlated case is open.
3. **Adaptive benchmarking with realistic analysts.** The worst-case rate
   for $k$ adaptive queries is $\sqrt{k}/\alpha^2$, but Kaggle-scale practice
   behaves nearly non-adaptively. Find a class of analysts, defined by a
   constraint such as bounded mutual information between the test set and
   the sequence of submitted models, under which reuse provably costs only
   $\log k$, and which real model development satisfies.
4. **Winner's curse with unknown $k$.** Give a reporting rule for a
   leaderboard that bounds the expected optimism of the top score when
   submitters may test any number of private variants. The rule should be
   incentive-compatible, in the sense that no submitter gains in expectation
   by hiding variants. As of 2026 this is open, and it is as much mechanism
   design as statistics.

The replication literature poses the empirical version of problem 4. The
Open Science Collaboration's 97% against 36% gap is the pattern that a
field-wide maximum over unreported analyses, combined with publication bias,
would produce. Whether preregistration shrinks
$k$ or only moves the search out of view is the question the core tier's
reform studies attack.

## Further reading

- [Ramdas and Wang (2025), Hypothesis testing with e-values](https://arxiv.org/abs/2410.23614).
  The monograph for e-values, e-BH, e-processes, and their game-theoretic
  roots, with complete proofs.
- [Ignatiadis, Wang, and Ramdas, Asymptotic and compound e-values](https://arxiv.org/abs/2409.19812).
  The equivalence between FDR procedures and e-BH on compound e-values, and
  its link to empirical Bayes.
- [Javanmard and Montanari (2018), Online rules for control of false discovery rate](https://arxiv.org/abs/1603.09000).
  LOND, LORD, and generalised alpha-investing, with FDR proofs under
  independence and conditions under dependence.
- [Dwork and colleagues (2015), Generalization in adaptive data analysis and holdout reuse](https://arxiv.org/abs/1506.02629).
  The reusable holdout, max-information, and the bridge from differential
  privacy to generalisation.
- [Blum and Hardt (2015), The Ladder](https://arxiv.org/abs/1502.04585).
  The boosting attack on leaderboards, the Ladder mechanism, and an
  information-theoretic lower bound.
- [Dobriban (2026), BH can fail for correlated two-sided Gaussian tests](https://arxiv.org/abs/2607.12208),
  read with Lei (2026), linked in open problem 1. The counterexample that
  settled a twenty-year conjecture, then the proof that the inflation has no
  universal bound as $q \to 0$.
