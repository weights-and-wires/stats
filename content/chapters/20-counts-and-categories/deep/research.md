---
tier: research
minutes: 25
sources:
  - title: "Paninski (2008), A coincidence-based test for uniformity given very sparsely sampled discrete data"
    url: "https://www.stat.columbia.edu/~liam/research/pubs/sparse-unif-test.pdf"
  - title: "Valiant and Valiant (2017), An automatic inequality prover and instance optimal identity testing"
    url: "https://eccc.weizmann.ac.il/report/2013/111"
  - title: "Chan, Diakonikolas, Valiant, and Valiant (2014), Optimal algorithms for testing closeness of discrete distributions"
    url: "https://arxiv.org/abs/1308.3946"
  - title: "Balakrishnan and Wasserman (2019), Hypothesis testing for densities and high-dimensional multinomials: sharp local minimax rates"
    url: "https://arxiv.org/abs/1706.10003"
  - title: "Kim, Balakrishnan, and Wasserman (2022), Minimax optimality of permutation tests"
    url: "https://arxiv.org/abs/2003.13208"
  - title: "Canonne (2020), A survey on distribution testing: your data is big, but is it blue?"
    url: "https://eccc.weizmann.ac.il/report/2015/063"
  - title: "Lee, Huang, Hassani, and Dobriban (2022), T-Cal: an optimal test for the calibration of predictive models"
    url: "https://arxiv.org/abs/2203.01850"
---

## The collision statistic and the square-root rate

The core tier said the classical chi-square theory needs $k$ fixed and that a
minimax perspective replaces it. This section works the central example of
that replacement, uniformity testing, from statistic to rate.

**The problem.** Observe $n$ draws from a distribution $q$ on $k$ categories.
Test $H_0: q = u$, the uniform distribution, against
$H_1: \lVert q - u\rVert_1 \ge \varepsilon$. The question is how $n$ must grow
with $k$ for some test to have small error. Classical theory asks for every
expected count $n/k$ to be large, so $n \gg k$. The answer is
$n \asymp \sqrt k/\varepsilon^2$, far fewer: a regime in which most categories
are never observed at all.

**Poissonisation.** Draw $n' \sim \text{Poisson}(n)$ samples instead of $n$.
Then the counts $N_i \sim \text{Poisson}(nq_i)$ are independent, which makes
every moment a sum over cells. The cost is a constant factor in sample size,
because $n'$ concentrates around $n$.

**The statistic.** Let

$$T = \sum_{i=1}^k\Bigl[\bigl(N_i - n/k\bigr)^2 - N_i\Bigr]$$

For $N \sim \text{Poisson}(\lambda)$ and a constant $c$,
$\mathbb E[(N-c)^2 - N] = (\lambda - c)^2$ and
$\operatorname{Var}[(N-c)^2 - N] = 2\lambda^2 + 4\lambda(\lambda-c)^2$. The
subtracted $N_i$ removes the Poisson variance from the mean, so
$\mathbb E[T] = n^2\lVert q-u\rVert_2^2$ exactly, which is zero under the null.
Write $\Delta = \lVert q - u\rVert_2^2$.

**Separation.** Under $H_0$, $\operatorname{Var}(T) = 2n^2/k$. Under $H_1$,
Cauchy-Schwarz gives $\lVert q-u\rVert_2^2 \ge \lVert q-u\rVert_1^2/k$, so
$\Delta \ge \varepsilon^2/k$, and the alternative variance is

$$2n^2\Bigl(\frac1k + \Delta\Bigr) + 4n^3\sum_i q_i\Bigl(q_i - \frac1k\Bigr)^2 \;\le\; 2n^2\Bigl(\frac1k + \Delta\Bigr) + 4n^3\sqrt{\frac1k + \Delta}\;\Delta$$

Chebyshev's inequality with a threshold at $n^2\Delta/2$ succeeds once the
squared mean gap $n^4\Delta^2$ dominates each variance term. The binding term
is the null one: $n^4\Delta^2 \gg n^2/k$ needs $n \gg 1/(\Delta\sqrt k)$, which
with $\Delta \ge \varepsilon^2/k$ is $n \gg \sqrt k/\varepsilon^2$. The other
terms give weaker or equal conditions.

**The lower bound.** Paninski's construction pairs the categories and moves
mass $\pm\varepsilon/k$ within each pair, with independent random signs. The
chi-square divergence between the Poissonised mixture and the null factorises
over pairs, and each pair contributes a factor
$1 + O(n^2\varepsilon^4/k^2)$. The product is close to 1 unless
$n^2\varepsilon^4/k \gtrsim 1$, which is $n \gtrsim \sqrt k/\varepsilon^2$. That
is the second-moment method of the previous chapter's research deep dive,
with pairs in place of a sparse support.

**Pearson was right all along, for the uniform null.** Under multinomial
sampling with $\sum N_i = n$, the identity $\sum_i N_i^2 = (n/k)X^2 + n^2/k$
makes $T$ an affine function of Pearson's $X^2$. So Pearson's statistic is
itself a sample-optimal uniformity test. What fails in the sparse regime is
the chi-square reference distribution, not the statistic. A simulation with
$k = 10{,}000$, $n = 1700$ (an expected count of 0.17 per cell), and an
alternative moving half the cells up by 50% and half down gives power 0.88
for both $X^2$ and $T$. A normal cutoff at $k - 1 + 1.645\sqrt{2(k-1)}$ holds
the size at 0.050. The postgraduate tier's exact variance formula explains
why: for the uniform null the correction term is negative and small.

## Non-uniform nulls, and what Valiant and Valiant proved

For a non-uniform null $p$, the same exact variance formula,
$\operatorname{Var}(X^2) = 2(k-1) + n^{-1}(\sum_i p_i^{-1} - k^2 - 2k + 2)$,
shows the damage. Cells with tiny $p_i$ dominate $\sum_i 1/p_i$.

**A worked case.** Take a Zipf null on $k = 10{,}000$ categories,
$p_i \propto 1/i$, and $n = 3000$. The smallest expected count is 0.03. The
formula gives a null standard deviation of 387 for $X^2$, against 141 for
$\chi^2_{k-1}$. So the chi-square cutoff has an actual size of about 0.27.
Worse, even with a cutoff calibrated by simulation, $X^2$ has almost no
power. Multiply the probabilities of the 2000 most probable cells alternately
by 1.3 and 0.7, starting with the largest, and renormalise. That gives an
$\ell_1$ distance of 0.25. Then $X^2$ rejects 4% of the time, below its own
size, while the statistic

$$T_w = \sum_{i=1}^k\frac{(N_i - np_i)^2 - N_i}{\max(p_i, 1/k)}$$

rejects 94% of the time at the same calibrated level. With factors of
1.2 and 0.8, an $\ell_1$ distance of 0.17, the figures are 4% and 43%. The
only change is the weight. Pearson divides by $p_i$, so one stray observation
in a cell with $np_i = 0.03$ adds about 31 to the statistic, which is noise
from a cell the alternative never touched. Capping the weight at $k$ stops
rare cells from drowning the signal in common ones. A statistic of this
truncated form is one of the two modifications of the chi-square test that
Balakrishnan and Wasserman analyse.

**Instance optimality.** Valiant and Valiant characterised the sample size for
testing identity to any fixed $p$, up to constant factors. It is governed by
the $\ell_{2/3}$ quasi-norm of $p$ after removing the largest atom and a tail
of total mass of order $\varepsilon$, divided by $\varepsilon^2$. For the
uniform distribution this recovers $\sqrt k/\varepsilon^2$. For a very skewed
$p$ it can be far smaller, because only the bulk of $p$ matters. Their
statistic weights cells by $p_i^{-2/3}$, between Pearson's $p_i^{-1}$ and no
weight at all. The analysis of their tester needs a family of inequalities
between norms, which they establish with a linear-programming procedure, the
"automatic inequality prover" of the title.

**Closeness.** When both distributions are unknown and you have samples from
each, the rate changes. Chan, Diakonikolas, Valiant, and Valiant proved it is
$\Theta\bigl(\max\{k^{2/3}\varepsilon^{-4/3},\, k^{1/2}\varepsilon^{-2}\}\bigr)$.
The $k^{2/3}$ term appears because rare categories seen once in one sample
and not in the other carry little information about which distribution
is heavier there. This is the rate that matters for comparing a model's outputs
to human data, where neither distribution is known.

## Exact inference at scale: permutations and conditional tables

The core tier described exact inference for large sparse tables as a live
computational problem. Two lines of work have changed what is possible.

**Permutation tests are valid by symmetry, and they can be minimax optimal.**
For independence in a two-way table built from $n$ paired labels
$(A_t, B_t)$, permuting the $B$ labels across units leaves the null
distribution invariant. So the rank of the observed statistic among its
permuted values is uniform under $H_0$, at every $n$ and with no expected-count
condition. This is Fisher's exact test generalised. Its reference set is the
set of all tables with the observed margins, sampled uniformly by label
permutation, which gives each table its multivariate hypergeometric
probability. Kim, Balakrishnan, and Wasserman proved that permutation tests
built on suitable U-statistics attain the minimax rates for two-sample and
independence testing of multinomials. The permutation calibration costs
nothing in rate, which removes the statistical reason to prefer an
asymptotic reference distribution in sparse problems. Computation cost
remains.

**Conditional sampling beyond permutations.** For log-linear models other than
independence, the reference set is the set of tables sharing a model's
sufficient margins, and there is no label permutation that samples it.
Diaconis and Sturmfels built Markov chains on that set from a Markov basis, a
set of moves that connects every pair of tables with the same margins. Two
obstacles remain. Markov bases for large tables can be enormous. And
counting tables with given margins is #P-complete even with two rows, a
result of [Dyer, Kannan, and Mount (1997)](<https://doi.org/10.1002/(SICI)1098-2418(199707)10:4%3C487::AID-RSA4%3E3.0.CO;2-Q>).
Exact algorithms such as Mehta and Patel's network algorithm handle moderate
tables, and larger ones are sampled.

## The machine learning connection, worked through

The core tier named three bridges. Here each is worked far enough to compute
with.

**Comparing two classifiers on one test set.** Two classifiers are scored on
the same 1000 items. The following table cross-classifies their correctness.

| | B correct | B wrong |
|---|---|---|
| A correct | 780 | 48 |
| A wrong | 27 | 145 |

The accuracies are 0.828 and 0.807. Under $H_0$ of equal accuracy, the
concordant cells carry no information. Conditional on the $48 + 27 = 75$
discordant items, the number where A alone is right is
$\text{Bin}(75, 1/2)$, which is the same conditioning move as Fisher's test.
McNemar's statistic is $(48-27)^2/75 = 5.88$, with $p = 0.015$ from
$\chi^2_1$ and $p = 0.020$ exactly. Treating the two accuracy columns as
independent samples gives $X^2 = 1.48$ and $p = 0.22$. For a fixed pair of
trained models, positively correlated errors make the unpaired test
conservative here, because the variance of the difference is
$\bigl[p_A(1-p_A) + p_B(1-p_B) - 2\operatorname{Cov}\bigr]/n$ and the unpaired
test drops the covariance. Dietterich's simulations found the opposite
failure. When two classifiers err on different items, their errors are
negatively associated, the dropped covariance is negative, and the unpaired
test rejects far too often. In both settings it answers the wrong question.

**Calibration as a binned goodness-of-fit problem.** Group $n$ predictions
into bins $B_1,\dots,B_G$ by confidence, and in bin $g$ compare the observed
count of positives $O_g$ with the predicted count $E_g = \sum_{t\in B_g}\hat p_t$.
The Hosmer-Lemeshow statistic
$\sum_g (O_g - E_g)^2/\bigl[E_g(1-\bar p_g)\bigr]$ is Pearson's statistic for
this table. It is referred to $\chi^2_{G-2}$ when the model was fitted to the
same data, and to $\chi^2_G$ for a fixed model scored on held-out data.
Expected calibration error drops the denominator and takes absolute values.
That makes it biased away from zero. For one bin of 100 predictions at
confidence 0.8 from a perfectly calibrated model,
$\mathbb E|\bar y - 0.8| = 0.032$, so a perfectly calibrated model with ten such
bins reports an expected calibration error near 0.03, comparable to the
miscalibration gaps some papers report. T-Cal replaces it with a debiased
estimate of the $\ell_2$ calibration error, by the same subtract-the-variance
move as the collision statistic above, and proves the resulting test minimax
optimal over Hölder-smooth miscalibration.

**Goodness of fit for a model's discrete outputs.** Checking whether a
language model's answers to a four-option question follow a target
distribution is a classical Pearson problem, because $k = 4$. Checking a
next-token distribution over a vocabulary of 50,000 against a reference is not.
Identity testing at $\ell_1$ distance 0.1 needs on the order of
$\sqrt{50{,}000}/0.1^2 \approx 22{,}000$ samples up to constants, where
Pearson's rule of five per cell would ask for at least 250,000. Comparing two
unknown next-token distributions, a model's against human text, is a closeness
problem, with the larger $k^{2/3}\varepsilon^{-4/3}$ rate. Over whole strings,
$k$ is astronomically large and no assumption-free test is feasible. That is
why MAUVE and its relatives compare distributions after embedding and
quantising, which is a choice of categories made to fit the sample size.

## A map of the literature

The following lines of work each settled a specific question.

- **Classical asymptotics.** Pearson (1900) for the statistic; Fisher's
  degrees-of-freedom correction for estimated parameters; Cochran's rules for
  expected counts; Chernoff and Lehmann (1954) for raw-data estimates.
  Settled: the fixed-$k$ theory.
- **Growing $k$.** Holst (1972) and Morris (1975) proved normal limits for $X^2$ and
  $G^2$ when $k$ grows with $n$; Koehler and Larntz compared their accuracy in
  sparse tables by simulation; Cressie and Read (1984) unified the statistics
  in the power-divergence family. Settled: normal approximations under
  conditions that exclude many sparse cases.
- **Property testing.** Goldreich and Ron's collision tester, Batu and
  colleagues' closeness tester, Paninski's uniformity lower bound, Valiant and
  Valiant's instance-optimal identity testing, Chan and colleagues' closeness
  rates, and Diakonikolas and Kane's reduction to $\ell_2$ identity testing,
  which settles independence testing in any dimension. Canonne's survey maps
  it. Settled: sample complexity, up to constants, for most single-property
  problems.
- **Statistical minimax testing.** Balakrishnan and Wasserman's review and
  their local minimax rates for multinomials and densities; Kim, Balakrishnan,
  and Wasserman on permutation tests. Settled: that practical calibrated tests
  attain the property-testing rates.
- **Exact conditional inference.** Mehta and Patel's network algorithm,
  Diaconis and Sturmfels' Markov bases, and sequential importance sampling for
  tables with fixed margins. Settled: exact inference for moderate tables.

## Open problems, stated precisely

**Local minimax rates for composite nulls.** For identity testing, the rate
is known instance by instance. For independence in an $r \times c$ table, the
worst-case rate over all marginals is known, but the rate as a function of the
particular marginals, the analogue of Valiant and Valiant's
$\ell_{2/3}$ characterisation, is not in general. The difficulty is that the
null is a set, so the least favourable null point depends on the alternative.

**Provably fast samplers for conditional reference sets.** For a two-way
table under independence, shuffling labels samples the conditional law
exactly, so that case is solved. Beyond it, two problems stay open. The first
is to give a polynomial-time algorithm that samples an $I \times J \times K$
table from its conditional law under the no-three-way-interaction model, given
its three two-way margins, within total variation $\delta$ and for general
margins, or to prove that none exists under a standard complexity assumption.
No permutation works there, and Markov bases for that model can be huge. The
second is uniform sampling and approximate counting of $r \times c$ tables with
general margins. Dyer, Kannan, and Mount gave polynomial-time methods for a
constant number of rows and for large margins, and not for the sparse,
many-category tables that large-scale inference produces.

**Anytime-valid tests for tables.** Turner, Ly, and Grünwald constructed
e-variables for $2 \times 2$ and $k$-sample tests that allow optional stopping.
The growth-optimal e-process for an $r \times c$ independence test with $k$
growing, and its power relative to the fixed-$n$ minimax rate, are open. The
question matters because online experiments with many arms produce exactly
these tables and are monitored continuously.

**Calibration testing for many classes.** T-Cal's guarantee needs smooth
conditional probabilities and addresses a scalar confidence. For multiclass
calibration with $k$ classes, the natural object is a map from the simplex to
itself. The minimax rate for testing it, and whether it degrades with $k$ as
fast as nonparametric rates in dimension $k-1$ suggest, is unresolved.

**Structured closeness testing for generative models.** The closeness rate
$k^{2/3}\varepsilon^{-4/3}$ makes assumption-free comparison of string
distributions hopeless. Which structural assumptions, such as bounded-order
Markov dependence or low-dimensional embeddings, give feasible rates, and
whether the embeddings used in practice preserve the distances that matter,
has no theory yet.

## Further reading

- Canonne, [A survey on distribution testing](https://eccc.weizmann.ac.il/report/2015/063)
  (2020). The property-testing view of identity, closeness, and independence,
  with proofs of the collision and lower-bound arguments.
- Valiant and Valiant, [Instance-optimal identity testing](https://eccc.weizmann.ac.il/report/2013/111)
  (2017). The $\ell_{2/3}$ characterisation and the tester that attains it.
- Balakrishnan and Wasserman, [Sharp local minimax rates for multinomials and densities](https://arxiv.org/abs/1706.10003)
  (2019). The statistician's version of instance optimality, with modified
  chi-square tests.
- Kim, Balakrishnan, and Wasserman, [Minimax optimality of permutation tests](https://arxiv.org/abs/2003.13208)
  (2022). Why exact permutation calibration loses nothing in rate.
- Diakonikolas and Kane, [A new approach for testing properties of discrete distributions](https://arxiv.org/abs/1601.05557)
  (2016). Reduction to $\ell_2$ identity testing, settling independence
  testing in any dimension.
- Lee, Huang, Hassani, and Dobriban, [T-Cal](https://arxiv.org/abs/2203.01850)
  (2022). Calibration testing with a debiased statistic and a minimax
  guarantee.
