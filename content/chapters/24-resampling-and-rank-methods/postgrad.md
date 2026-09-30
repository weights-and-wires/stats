---
tier: postgrad
minutes: 24
sources:
  - "Marden ch. 17"
  - "Casella & Berger §10.1.4"
questions:
  - q: "State the functional delta method's role in justifying the bootstrap, and name the condition on the functional that the argument needs."
    a: "Write $\\theta = T(F)$ and $\\hat\\theta = T(\\hat F_n)$. If $T$ is Hadamard differentiable at $F$ with derivative $T'_F$, then $\\sqrt n (T(\\hat F_n) - T(F))$ converges in distribution to $T'_F(\\mathbb{G}_F)$, where $\\mathbb{G}_F$ is the Gaussian process arising as the limit of $\\sqrt n(\\hat F_n - F)$. The same argument, applied conditionally on the data, shows $\\sqrt n(T(\\hat F_n^*) - T(\\hat F_n))$ converges to the same limit in probability. The bootstrap distribution and the true sampling distribution share a limit because the same differentiable map is applied to two empirical processes with the same limiting Gaussian behaviour. Hadamard differentiability of $T$ at $F$ is the condition the argument needs, and it is exactly what fails for the maximum."
  - q: "Explain why the studentised bootstrap and BCa intervals are second-order accurate while the percentile interval is only first-order accurate."
    a: "An Edgeworth expansion writes the distribution function of a standardised statistic as the normal distribution function plus correction terms of order $n^{-1/2}$, $n^{-1}$, and so on, with the leading correction driven by the statistic's skewness. The percentile interval implicitly assumes this leading correction is negligible, so each endpoint, used as a one-sided bound, has coverage error of order $n^{-1/2}$. Studentising the statistic before bootstrapping, or applying the BCa bias and acceleration corrections, cancels the leading term, leaving one-sided coverage error of order $n^{-1}$. In an equal-tailed two-sided interval the leading terms cancel between the tails for all three methods, so the difference shows in each tail separately. The gain comes from matching one more term of the expansion, not from a different resampling scheme."
  - q: "Give the theorem that makes a randomisation test's level exact, and identify the object it conditions on."
    a: "Under the sharp null of no unit-level effect, the vector of observed values is exchangeable under the group of relabellings of the treatment assignment, and conditional on the multiset of observed values, each of the $n!/(n_1! n_2!)$ assignments consistent with that multiset is equally likely. The p-value computed as the proportion of assignments giving a statistic at least as extreme as the one observed therefore satisfies $P_{H_0}(p \\le \\alpha) \\le \\alpha$ exactly, for every finite $n$, with no appeal to a limit. The conditioning is on the unordered set of values actually observed, which is sufficient for the null model of pure exchangeability."
  - q: "State the Hodges-Lehmann result on the asymptotic relative efficiency of the Wilcoxon rank-sum test, and say what happens away from its worst case."
    a: "Under normality, the ARE of the Wilcoxon rank-sum test relative to the two-sample $t$ test is $3/\\pi \\approx 0.955$. Hodges and Lehmann showed that across every continuous distribution with a density, this ARE is bounded below by $108/125 = 0.864$, with the bound attained by a parabolic density, $f(x) \\propto 1 - x^2$ on $[-1, 1]$; at the uniform distribution the ARE is exactly 1. So the rank test can never lose more than 13.6% of the $t$ test's efficiency. Away from that worst case, the ARE can grow without bound as the tails of the distribution get heavier, since a single extreme observation can move the $t$ test's statistic arbitrarily far while it moves a rank by at most one place."
---

The undergraduate tier used the plug-in principle, exact permutation levels,
and rank tests as working tools, each justified by an appeal to what feels
reasonable. This tier replaces each appeal with a theorem: a condition on
the functional being bootstrapped, an exact statement about what a
randomisation test conditions on, and a number for what a rank test costs
you in the worst case.

## What you already know

- The empirical distribution function $\hat F_n$ converges to $F$ uniformly,
  almost surely, by the Glivenko-Cantelli theorem.
- $\sqrt n(\hat F_n(x) - F(x))$ converges in distribution to a Gaussian
  process, the Brownian bridge composed with $F$, by Donsker's theorem.
- The delta method: if $\sqrt n(\hat\theta - \theta) \xrightarrow{d} Z$ and
  $g$ is differentiable at $\theta$, then
  $\sqrt n(g(\hat\theta) - g(\theta)) \xrightarrow{d} g'(\theta) Z$.
- A test has exact level $\alpha$ when $P_{H_0}(\text{reject}) = \alpha$ for
  every finite sample size, not merely in the limit.
- Pitman asymptotic relative efficiency compares two tests by the ratio of
  sample sizes each needs to match the other's power against a sequence of
  local alternatives.

## The bootstrap as a functional of the empirical measure

Write a parameter of interest as a functional of the population distribution,
$\theta = T(F)$, and its estimator as the same functional applied to the
empirical distribution, $\hat\theta = T(\hat F_n)$. The **plug-in principle**
from the previous tier is this substitution, made precise: nothing else about
$\theta$ changes, only which distribution the functional is evaluated at.

**Theorem (functional delta method for the bootstrap).** Suppose $T$ is
Hadamard differentiable at $F$, tangentially to a suitable subspace, with
derivative $T'_F$. Then

$$\sqrt n\left(T(\hat F_n) - T(F)\right) \xrightarrow{d} T'_F(\mathbb{G}_F)$$

where $\mathbb{G}_F$ is the Gaussian limit of $\sqrt n(\hat F_n - F)$ given by
Donsker's theorem. Conditionally on the data,

$$\sqrt n\left(T(\hat F_n^*) - T(\hat F_n)\right) \xrightarrow{d} T'_F(\mathbb{G}_F)$$

in probability, the same limit.

The proof carries a single idea. $\hat F_n^*$ is built from $\hat F_n$ by the
same resampling operation that $\hat F_n$ used to be built from $F$, so the
same empirical process, applied one derivative-map $T'_F$ later, produces
the same limit twice: once for the real sample against the population, once
for the resample against the sample. Consistency of the bootstrap is
nothing more than this diagram commuting. It fails exactly where $T'_F$
fails to exist, which is why the maximum, a functional with no Hadamard
derivative at a distribution with bounded support, is the standard
counterexample rather than an edge case.

## Second-order accuracy

A percentile interval treats the bootstrap distribution of $\hat\theta^*$ as
if it already were the sampling distribution of $\hat\theta$, without
correcting for how that distribution is shaped. An **Edgeworth expansion**
of the distribution function of a standardised statistic
$Z_n = \sqrt n(\hat\theta - \theta)/\sigma$ writes

$$P(Z_n \le z) = \Phi(z) + \frac{p_1(z)}{\sqrt n}\phi(z) + \frac{p_2(z)}{n}\phi(z) + O(n^{-3/2})$$

where $p_1$ is an even polynomial built from the statistic's skewness. A
one-sided percentile bound inherits the $n^{-1/2}$ term uncorrected, giving
coverage $1 - \alpha + O(n^{-1/2})$: **first-order accuracy**. In an
equal-tailed two-sided interval the two tails' $n^{-1/2}$ errors cancel,
because $p_1$ is even, so even the percentile interval's two-sided error is
$O(n^{-1})$.

Studentising the statistic before resampling, using $(\hat\theta^* -
\hat\theta)/\hat{\operatorname{se}}^*$ in place of $\hat\theta^* -
\hat\theta$, or applying the bias-correction and acceleration adjustments of
the **BCa** interval, cancels the $p_1$ term in each tail. What remains is
one-sided coverage $1 - \alpha + O(n^{-1})$: **second-order accuracy**. Neither
method changes how the resampling is done; both change which pivot the
resampling is applied to, and that choice is what the extra order of
accuracy is bought with. This is Marden's and Casella and Berger's account
of why a practitioner should reach for bootstrap-$t$ or BCa over the plain
percentile method whenever the extra computation is affordable.

## Randomisation tests as exact conditional tests

The permutation test's exactness, stated loosely at the previous tier, is a
theorem about conditioning.

**Theorem.** Under the sharp null hypothesis that treatment assignment has
no effect on any unit's response, the vector of $n$ observed responses is
exchangeable with respect to the group $G$ of relabellings of the
assignment. Conditional on the sufficient statistic for this null model,
the unordered multiset of the $n$ observed values, every assignment in $G$
consistent with the observed multiset is equally likely. The permutation
p-value, computed as the proportion of assignments in $G$ giving a test
statistic at least as extreme as the one observed, satisfies

$$P_{H_0}(p \le \alpha) \le \alpha \qquad \text{for every } n, \text{ exactly}$$

The step carrying the proof is the conditioning: once you fix which $n$
values were observed at all, the null model of pure exchangeability says
nothing distinguishes one assignment of those values to groups from
another, and a uniform distribution over a finite set gives exact tail
probabilities by counting alone.

## Efficiency of rank tests

The **Pitman asymptotic relative efficiency (ARE)** of test 2 relative to
test 1 is $\lim_{n\to\infty} n_1/n_2$, where $n_1$ and $n_2$ are the sample
sizes each test needs to achieve the same power against the same sequence
of local alternatives shrinking toward the null at rate $n^{-1/2}$. An ARE
below 1 means test 2 needs more observations than test 1 for the same
power.

Under a normal population, the ARE of the Wilcoxon rank-sum test relative
to the two-sample $t$ test is $3/\pi \approx 0.955$: the rank test costs
under 5% in efficiency when the data really is normal, the case built for
the $t$ test. The Hodges-Lehmann theorem extends this across every
continuous distribution with a density: the ARE of Wilcoxon relative to $t$
is bounded below by $108/125 = 0.864$, with equality at a parabolic density
rather than at the uniform, where the ARE is exactly 1, and it is
unbounded above as the population's tails grow heavier. A rank test can
lose at most 13.6% of the $t$ test's efficiency and has no upper limit on
how much it can gain.

## Where the conditions bite

**The bootstrap's consistency needs a smooth functional, and non-smoothness
is not rare.** Beyond the maximum, any functional with a kink at $F$, such
as a quantile at a point where the density is zero, breaks the Hadamard
differentiability the theorem needs. Bickel and Freedman's 1981 analysis of
the sample maximum is the canonical demonstration that the bootstrap
distribution converges to the wrong limit here, not merely slowly to the
right one.

**Independence across the resample assumes independence in the original
sample, and dependent data violates it directly.** Resampling individual
points from a time series destroys the autocorrelation structure that
determines the true sampling variance, typically understating it. The block
bootstrap, which resamples contiguous blocks of the series rather than
individual points, repairs this at the cost of a block-length choice that
itself trades bias against variance.

**A permutation test's exactness is a statement about the sharp null, not
about the null of equal means.** Two populations can have identical means
but different variances, which violates exchangeability even though the
means agree. A permutation test built around a difference-in-means statistic
can then have an actual Type I error rate that departs from its nominal
level, which is the same Behrens-Fisher difficulty that complicates the
two-sample $t$ test, arising here for a different reason.

## Stepping up

This tier treated the model $\{P_\theta\}$ that generated the data as
either fully known (through $F$) or entirely set aside (through
exchangeability). The research tier asks what happens to distribution-free
guarantees once the calibration data and the test data are exchangeable
only approximately, which is the question behind conformal prediction; what a
bootstrap can still deliver when the dimension of the problem grows with
the sample size, where the classical central limit theorem no longer
applies; and where these ideas surface in evaluating machine learning
systems, where a permutation test or a bootstrap interval is often the only
tool available because no likelihood is on offer.
