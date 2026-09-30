---
tier: research
minutes: 22
sources:
  - title: "Angelopoulos and Bates (2021), A gentle introduction to conformal prediction and distribution-free uncertainty quantification"
    url: "https://arxiv.org/abs/2107.07511"
  - title: "Barber, Candès, Ramdas, and Tibshirani (2019), The limits of distribution-free conditional predictive inference"
    url: "https://arxiv.org/abs/1903.04684"
  - title: "Barber, Candès, Ramdas, and Tibshirani (2019), Predictive inference with the jackknife+"
    url: "https://arxiv.org/abs/1905.02928"
  - title: "Gibbs, Cherian, and Candès (2023), Conformal prediction with conditional guarantees"
    url: "https://arxiv.org/abs/2305.12616"
  - title: "Chernozhukov, Chetverikov, and Kato (2014), Central limit theorems and bootstrap in high dimensions"
    url: "https://arxiv.org/abs/1412.3661"
  - title: "Chernozhukov, Chetverikov, and Koike (2020), Nearly optimal central limit theorem and bootstrap approximations in high dimensions"
    url: "https://arxiv.org/abs/2012.09513"
  - title: "Chernozhukov, Chetverikov, Kato, and Koike (2022), Improved central limit theorem and bootstrap approximations in high dimensions"
    url: "https://arxiv.org/abs/1912.10529"
  - title: "Fang, Koike, Liu, and Zhao (2023), High-dimensional central limit theorems by Stein's method in the degenerate case"
    url: "https://arxiv.org/abs/2305.17365"
  - title: "El Karoui and Purdom (2016), Can we trust the bootstrap in high-dimension?"
    url: "https://arxiv.org/abs/1608.00696"
  - title: "Candès, Fan, Janson, and Lv (2016), Panning for gold: model-X knockoffs for high-dimensional controlled variable selection"
    url: "https://arxiv.org/abs/1610.02351"
  - title: "Hooker, Mentch, and Zhou (2019), Unrestricted permutation forces extrapolation"
    url: "https://arxiv.org/abs/1905.03151"
  - title: "Lakshminarayanan, Pritzel, and Blundell (2016), Simple and scalable predictive uncertainty estimation using deep ensembles"
    url: "https://arxiv.org/abs/1612.01474"
---

The core tier described conformal prediction, the high-dimensional multiplier
bootstrap, and resampling in model evaluation at the level of what each one
does. This page works through how each one is proved and computed. It proves
the quantile lemma that every conformal guarantee rests on and shows it is the
permutation test's counting argument. It takes apart the smooth-max
interpolation behind high-dimensional Gaussian approximation and runs the
multiplier bootstrap on a thousand correlated means. It maps the literature by
result, sharpens the open problems, and works three machine learning uses of
resampling through with numbers.

## The quantile lemma behind conformal prediction, proved

**Lemma.** Let $V_1, \dots, V_{n+1}$ be exchangeable real random variables,
let $\alpha \in (0, 1)$ with $k = \lceil(n+1)(1-\alpha)\rceil \le n$, and let
$\hat q$ be the $k$-th smallest of $V_1, \dots, V_n$. Then
$P(V_{n+1} \le \hat q) \ge 1 - \alpha$. If ties occur with probability zero,
also $P(V_{n+1} \le \hat q) \le 1 - \alpha + 1/(n+1)$.

*Proof.* First, $V_{n+1} \le \hat q$ holds exactly when at most $k - 1$ of
$V_1, \dots, V_n$ are strictly less than $V_{n+1}$. If $V_{n+1} \le \hat q$,
any $V_i < V_{n+1}$ is below the $k$-th smallest, so there are at most $k - 1$
of them. Conversely, if at most $k - 1$ lie strictly below $V_{n+1}$, the $k$-th
smallest is at least $V_{n+1}$.

For each $j \le n+1$, let $A_j$ be the event that at most $k - 1$ of the other
$n$ variables are strictly less than $V_j$. Exchangeability gives
$P(A_j) = P(A_{n+1})$ for every $j$. On every outcome, at least $k$ indices
satisfy $A_j$: order the $n + 1$ values, breaking ties arbitrarily, and each of
the first $k$ has at most $k - 1$ values strictly below it. So

$$(n+1)\,P(A_{n+1}) = \mathbb{E}\sum_{j=1}^{n+1}\mathbf{1}_{A_j} \ge k \ge (n+1)(1-\alpha)$$

With no ties, exactly $k$ indices satisfy $A_j$, which gives
$P(A_{n+1}) = k/(n+1) < 1 - \alpha + 1/(n+1)$. $\square$

This is the undergraduate tier's proof that a permutation p-value is valid,
with "the observed assignment is one uniform draw among exchangeable ones"
replaced by "the test point's score is one of $n + 1$ exchangeable scores." In
split conformal prediction, a model $\hat\mu$ is trained on separate data, the
scores are residuals $V_i = |Y_i - \hat\mu(X_i)|$ on a calibration set, and the
prediction set for a fresh $x$ is $\{y : |y - \hat\mu(x)| \le \hat q\}$. The
lemma applies because the calibration pairs and the test pair are exchangeable
and $\hat\mu$ does not depend on them.

**A worked instance.** With $n = 19$ calibration points and $\alpha = 0.1$,
$k = \lceil 20 \times 0.9\rceil = 18$, so the interval uses the 18th smallest of
19 residuals, and for continuous scores its coverage is exactly
$18/20 = 0.90$. With $\alpha = 0.05$ and $n = 18$, $k = \lceil 19 \times 0.95\rceil = 19 > n$,
so $\hat q = \infty$: fewer than $1/\alpha - 1$ calibration points cannot
support a finite 95% set.

**What "exactly 0.90" means.** The guarantee averages over the calibration
draw. Conditionally on the calibration set, the coverage is $F(\hat q)$, where
$F$ is the score distribution, and for continuous $F$ that is the $k$-th order
statistic of $n$ uniforms, distributed as $\text{Beta}(k, n + 1 - k)$. At
$n = 19$ and $k = 18$ this is $\text{Beta}(18, 2)$, with mean 0.90 and standard
deviation 0.065. One calibration set in twelve gives an interval whose true
coverage is below 0.80. At $n = 99$ and $\alpha = 0.05$, the law is
$\text{Beta}(95, 5)$, with standard deviation 0.022, and the chance of coverage
below 0.90 is 0.025. Calibration set size buys concentration of the coverage,
not its average, which is exact at every $n$.

## Gaussian approximation for maxima: the smooth max and the interpolation

Let $X_1, \dots, X_n$ be independent centred vectors in $\mathbb{R}^p$, let
$S = n^{-1/2}\sum X_i$, and let $Y$ be Gaussian with the same covariance. The
question is how close $P(\max_j S_j \le t)$ is to $P(\max_j Y_j \le t)$ when $p$
may exceed $n$. A classical multivariate central limit theorem gives no useful
bound once $p$ is comparable to $n$. The Chernozhukov-Chetverikov-Kato argument
gets dependence on $\log p$ alone, in four steps.

1. **Smooth the maximum.** Replace $\max_j x_j$ by
   $F_\beta(\mathbf{x}) = \beta^{-1}\ln\sum_{j=1}^p e^{\beta x_j}$. Then
   $0 \le F_\beta(\mathbf{x}) - \max_j x_j \le \ln p/\beta$. The gradient of
   $F_\beta$ is the vector of softmax weights, which sum to one, and the sums
   of absolute second and third derivatives are bounded by constant multiples
   of $\beta$ and $\beta^2$, with no factor of $p$. That dimension-free
   control of derivatives is the heart of the method.
2. **Interpolate.** Compose with a smooth approximation $g$ to an indicator,
   with derivatives of order $\psi^{-1}, \psi^{-2}, \psi^{-3}$, and set
   $Z(s) = \sqrt s\,S + \sqrt{1-s}\,Y$ for $s \in [0, 1]$. Differentiate
   $\mathbb{E}\,g(F_\beta(Z(s)))$ in $s$. Stein's identity handles the Gaussian
   part, and a third-order Taylor expansion handles each summand of $S$. The
   second-moment terms cancel because the covariances match, leaving a bound of
   order $(\psi^{-3} + \beta\psi^{-2} + \beta^2\psi^{-1})\,\mathbb{E}\max_{i,j}|X_{ij}|^3/\sqrt n$.
3. **Anti-concentrate.** Nazarov's inequality bounds
   $P(t \le \max_j Y_j \le t + \varepsilon)$ by a constant times
   $\varepsilon\sqrt{\ln p}$ when the coordinate variances are bounded below.
   This converts the smoothed comparison into a bound on the difference of
   distribution functions.
4. **Balance.** Choose $\beta$ of order $\ln p/\varepsilon$ so the smoothing
   error is $\varepsilon$, choose $\psi$ of order $\varepsilon$, and optimise
   $\varepsilon$. Every $p$ that appears does so through $\ln p$.

The **multiplier bootstrap** replaces the unknown covariance with the sample
one. Draw independent $e_i \sim N(0, 1)$ and form
$S^e = n^{-1/2}\sum_i e_i(X_i - \bar X)$. Conditionally on the data, $S^e$ is
Gaussian with the sample covariance, and a Gaussian comparison inequality
bounds the effect of that substitution by a power of
$\max_{j,k}|\hat\Sigma_{jk} - \Sigma_{jk}|\ln^2 p$.

**A worked instance.** Take $n = 200$ observations of $p = 1000$ coordinates,
each coordinate a sum of a shared centred exponential factor and its own
centred exponential, so the coordinates are skewed with pairwise correlation
0.5. For simultaneous 95% intervals on all 1,000 means, you need the 95%
quantile of $\max_j|\sqrt n\bar X_j|/\sigma_j$. The following comparison shows
the candidates, computed by simulation:

- The true quantile, from 10,000 fresh datasets, is 3.82.
- Bonferroni uses $z_{0.05/2000} \approx 4.06$, which ignores the correlation
  and gives simultaneous coverage of 97.4%.
- The multiplier bootstrap, with 2,000 multiplier draws, was run on 30
  independent datasets. Its quantile averaged 3.74, with a standard deviation
  of 0.07 and a range from 3.57 to 3.87. Its simultaneous coverage, averaged
  over the 30 datasets, was 93.7%.

The bootstrap recovers the correlation from the data and removes most of
Bonferroni's excess conservatism, and the gain grows with the correlation. It
also errs on the other side here, slightly anti-conservative, because a
Gaussian multiplier reproduces the covariance and nothing else. The
coordinates are skewed and $n = 200$ is small, so the maximum of the true sums
has a heavier upper tail than the Gaussian maximum. That is the third-moment
term of step 2 at work, and it shrinks only as $n$ grows. Multipliers with a
nonzero third moment, or the empirical bootstrap, carry some of the skewness
and are the usual response.

## A map of the literature

The following list groups the main lines of work by what each established:

- **Classical resampling.** Efron (1979) introduces the bootstrap. Singh (1981)
  and Hall's 1992 monograph establish its second-order correctness through
  Edgeworth expansions. Bickel and Freedman (1981) prove consistency and give
  the uniform-maximum counterexample. Künsch (1989) and Politis and Romano
  (1994) extend resampling to dependent data and to minimal assumptions.
- **Permutation tests beyond the sharp null.** Hoeffding (1952) gives the
  asymptotics of permutation distributions. Chung and Romano (2013) show that
  permuting a studentised statistic gives tests that are exact under
  exchangeability and asymptotically valid under the weaker null.
- **Conformal prediction.** Vovk, Gammerman, and Shafer (2005) develop the
  framework. Lei and colleagues (2018) bring it to regression with finite-sample
  guarantees. Barber, Candès, Ramdas, and Tibshirani (2021, in two papers)
  prove that exact distribution-free conditional coverage forces sets of infinite expected
  length at non-atoms of the covariate distribution, and they introduce the
  jackknife+, which trades split conformal's data loss for a guarantee of
  $1 - 2\alpha$. Tibshirani and colleagues (2019) handle known covariate shift
  by weighting. Gibbs, Cherian, and Candès (2023) obtain exact coverage over
  every shift in a chosen finite-dimensional class.
- **High-dimensional bootstrap.** Chernozhukov, Chetverikov, and Kato (2013,
  2017) prove Gaussian and bootstrap approximations for maxima with $\ln p$
  dependence. Chernozhukov, Chetverikov, and Koike (2020) reach a bound of order
  $(B_n^2\ln^3 p/n)^{1/2}\ln n$ over rectangles, sharp in $p$ and nearly sharp
  in $n$ for non-degenerate covariance. Fang and Koike (2020) obtain rates
  optimal up to $\ln n$ for log-concave designs by Stein's method.
- **Failure in proportional regimes.** El Karoui and Purdom (2016) show that
  residual bootstrap intervals for a regression coefficient become
  anti-conservative, and pairs bootstrap intervals conservative, as $p/n$
  grows, and that the jackknife overestimates variance there.
- **Resampling as a test of conditional independence.** Candès, Fan, Janson,
  and Lv (2018) introduce model-X knockoffs and the conditional randomisation
  test. When the law of $X_j$ given the other covariates is known, redrawing
  $X_j$ from it gives an exact test of $Y \perp X_j \mid X_{-j}$ for any model
  and any statistic. It is the permutation test with the uniform distribution
  over relabellings replaced by a known conditional law.

## Open problems at a finer grain

**The rate in the high-dimensional central limit theorem.** The
Chernozhukov-Chetverikov-Koike bound is sharp in $\ln p$ and in the envelope
$B_n$ and within a $\ln n$ factor of optimal in $n$, but it assumes the
limiting correlation matrix is non-degenerate. Chernozhukov, Chetverikov,
Kato, and Koike (2022) improved the earlier bounds with an iterative randomised
Lindeberg method, but for a general, possibly degenerate, correlation matrix
the best known rate is of order $n^{-1/4}$ up to logarithmic factors. Fang, Koike, Liu, and Zhao (2023)
recover $n^{-1/2}$ up to $\ln n$ in the degenerate case when every three
coordinates have a correlation matrix with smallest eigenvalue bounded away
from zero. Whether $n^{-1/2}$ is attainable for a general degenerate
correlation matrix, or whether some lower bound separates the two cases, is
open. Near-degenerate correlations are the rule in the applications, such as
many overlapping test statistics or a fine grid of confidence bands.

**A resampling scheme that works when $p/n \to \kappa$.** El Karoui and Purdom
show that the standard bootstrap schemes fail for single regression
coefficients in the proportional regime, and that the corrections they
construct depend on the data-generating model. Whether any resampling scheme is
consistent for coordinates of M-estimators across a nonparametric class of
designs and error laws when $p/n \to \kappa > 0$, or whether a lower bound
rules this out, is open. The proportional-regime logistic theory of the
previous chapter's research tier is the parametric version of the same
question.

**The price of approximate conditional coverage.** Exact conditional coverage
is impossible without assumptions, and Gibbs, Cherian, and Candès obtain exact
coverage over any finite-dimensional class of reweightings. Between the two
lies a trade-off between the richness of the class and the length of the sets,
and the optimal trade-off, a lower bound on length as a function of the class's
complexity matched by a procedure, is not characterised.

**Exchangeability after the data have chosen the procedure.** Full conformal
prediction refits the model with every candidate label, and it stays exact.
Split conformal spends data to avoid the refits. Most practice sits between:
the score function, the model, or the calibration subset is tuned on data that
overlap the calibration set. The jackknife+ gives one guaranteed middle ground
at $1 - 2\alpha$. How much coverage is lost under a general data-dependent
choice of score, stated as a bound in terms of the stability of that choice, is
largely unresolved.

## Evaluation, importance, and uncertainty, worked through

**Comparing two models on one benchmark.** Two models answer the same 1,000
questions. Both are right on 740, only model A on 60, only model B on 40, and
neither on 160. The accuracies are 0.80 and 0.78. Write $D_i \in \{1, -1, 0\}$ for
the per-question difference. The paired standard error of the difference is

$$\sqrt{\frac{\operatorname{Var}(D_i)}{n}} = \sqrt{\frac{0.10 - 0.02^2}{1000}} \approx 0.0100$$

The unpaired formula $\sqrt{0.8 \times 0.2/1000 + 0.78 \times 0.22/1000} \approx 0.0182$
nearly doubles it, because it ignores that the two models succeed and fail on
largely the same questions. A paired bootstrap, resampling questions and
recomputing the difference, gives a standard error of 0.0100 and a 95%
percentile interval of $(0.001, 0.040)$. The normal-theory $z = 0.02/0.0100 = 2.00$
has two-sided p-value 0.045.

The exact answer is different. Swapping the two models' answers on a question
leaves the joint law unchanged under the null of equal performance, so a
permutation test flips the signs of the $D_i$. Only the 100 discordant
questions matter, and under the null the count won by A is
$\text{Binomial}(100, \frac12)$. The two-sided probability of 60 or more, or 40
or fewer, is 0.057. This is McNemar's exact test. The bootstrap interval that
excludes zero and the exact test that does not reject disagree at the margin.
The gap comes mostly from discreteness: the exact test works with 101 possible
counts, and a continuity-corrected normal approximation,
$z = (|60 - 50| - 0.5)/5 = 1.9$, reproduces the exact p-value of 0.057, while a
bootstrap interval carries no continuity correction. At the margin, report the
exact test. When benchmark questions come in clusters, such as several
questions about one passage, the resampling unit must be the cluster, which is
the correction [Miller (2024)](https://arxiv.org/abs/2411.00640) derives.

**Permutation importance, and where it extrapolates.** For a fitted model $f$
and loss $L$, the permutation importance of feature $j$ is the increase in
expected loss when $X_j$ is replaced by an independent copy with the same
marginal law. Suppose $Y = X_1 + \varepsilon$ with $\operatorname{Var}X_1 = 1$,
and $X_2$ is an almost exact copy of $X_1$. The model $f(\mathbf{x}) = x_1$ has
permutation importance $\mathbb{E}(X_1 - X_1')^2 = 2$ for $X_1$ under squared
loss, and zero for $X_2$. The equally accurate model $g(\mathbf{x}) = x_2$
reverses the two. The score describes the model, not the data. The permuted
points also have $x_1$ and $x_2$ far apart, a combination that never occurs in
the data, so the model is being evaluated where it was never trained, which is
the failure Hooker, Mentch, and Zhou analyse. Drawing $X_j$ from its
conditional law given the other features instead keeps the points on the data
distribution. With a known conditional law, the same resampling becomes the
conditional randomisation test, with an exact p-value for conditional
independence.

**Ensembles as resampling.** Bagging fits a model to each of $B$ bootstrap
resamples and averages them, and the spread of the fits is a bootstrap estimate
of the fitted function's variability. Deep ensembles keep the averaging and
change the source of randomness: Lakshminarayanan, Pritzel, and Blundell report
that training each network on the full data from a different random
initialisation worked better than training on bootstrap resamples. The spread
of such an ensemble measures variability over the optimisation's randomness,
which is a different quantity from the sampling variability the bootstrap
targets. Treating one as the other is an assumption to state, not a theorem.

## Further reading

- [Angelopoulos and Bates, A gentle introduction to conformal prediction](https://arxiv.org/abs/2107.07511).
  The quantile lemma, split conformal, and conditional-coverage diagnostics,
  with code. The fastest route from this page to practice.
- [Barber, Candès, Ramdas, and Tibshirani, The limits of distribution-free conditional predictive inference](https://arxiv.org/abs/1903.04684).
  The impossibility result for conditional coverage and the relaxations that
  escape it.
- [Chernozhukov, Chetverikov, and Kato, Central limit theorems and bootstrap in high dimensions](https://arxiv.org/abs/1412.3661).
  The smooth-max interpolation argument in full, for hyperrectangles, with the
  multiplier and empirical bootstrap.
- [El Karoui and Purdom, Can we trust the bootstrap in high-dimension?](https://arxiv.org/abs/1608.00696)
  The failure of the standard bootstrap schemes for regression when $p/n$ is
  not small, and the model-dependent corrections.
- [Candès, Fan, Janson, and Lv, Panning for gold](https://arxiv.org/abs/1610.02351).
  Model-X knockoffs and the conditional randomisation test, where
  exchangeability arguments meet variable selection.
