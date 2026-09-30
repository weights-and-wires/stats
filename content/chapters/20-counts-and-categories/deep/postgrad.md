---
tier: postgrad
minutes: 30
sources:
  - title: "Penn State STAT 504 Analysis of Discrete Data, lesson 5: three-way tables and types of independence"
    url: "https://online.stat.psu.edu/stat504/Lesson05.html"
  - title: "Penn State STAT 504 Analysis of Discrete Data, lesson 10: log-linear models"
    url: "https://online.stat.psu.edu/stat504/Lesson10.html"
  - title: "Chernoff and Lehmann (1954), The use of maximum likelihood estimates in chi-square tests for goodness of fit"
    url: "https://doi.org/10.1214/aoms/1177728726"
  - title: "Morris (1975), Central limit theorems for multinomial sums"
    url: "https://doi.org/10.1214/aos/1176343009"
  - title: "Lehmann and Romano, Testing Statistical Hypotheses, 4th edition, chapter 4 (unbiasedness and Neyman structure)"
    url: "https://link.springer.com/book/10.1007/978-3-030-70578-7"
  - title: "Diaconis and Sturmfels (1998), Algebraic algorithms for sampling from conditional distributions"
    url: "https://doi.org/10.1214/aos/1030563990"
---

## The multinomial trio, with every line of algebra

The core tier said Pearson's $X^2$ is the score test and pointed to Casella and
Berger for "the full algebra". Here it is, together with the Wald statistic,
which completes the trio and turns out to be a third classical statistic.

Parametrise by $p = (p_1,\dots,p_{k-1})^\top$ with $p_k = 1 - \mathbf 1^\top p$,
write $D = \operatorname{diag}(p_1,\dots,p_{k-1})$, and let
$d_i = O_i - np_i$ for $i = 1,\dots,k$, so that $\sum_{i=1}^k d_i = 0$.

**Information and its inverse.** From
$\ell = \sum_{i<k} O_i\log p_i + O_k\log p_k$, the information is
$I(p) = n\bigl(D^{-1} + p_k^{-1}\mathbf 1\mathbf 1^\top\bigr)$. The claimed
inverse is $n^{-1}(D - pp^\top)$. Check it using $D^{-1}p = \mathbf 1$,
$\mathbf 1^\top D = p^\top$, and $\mathbf 1^\top p = 1 - p_k$:

$$\bigl(D^{-1} + p_k^{-1}\mathbf 1\mathbf 1^\top\bigr)(D - pp^\top) = \mathrm{Id} - \mathbf 1p^\top + p_k^{-1}\mathbf 1p^\top - p_k^{-1}(1-p_k)\mathbf 1p^\top = \mathrm{Id}$$

**Score statistic.** The score is $U_j = O_j/p_j - O_k/p_k$. Substituting
$O_i = np_i + d_i$, the constants $n$ cancel and $U_j = d_j/p_j - d_k/p_k$.
Then $U^\top I^{-1}U = n^{-1}\bigl[U^\top DU - (p^\top U)^2\bigr]$, and the two
pieces are

$$p^\top U = \sum_{j<k} d_j - \frac{d_k}{p_k}(1-p_k) = -\frac{d_k}{p_k}, \qquad U^\top DU = \sum_{j<k}\frac{d_j^2}{p_j} + \frac{d_k^2}{p_k} + \frac{d_k^2}{p_k^2}$$

using $\sum_{j<k}d_j = -d_k$ in both. Subtracting $(p^\top U)^2 = d_k^2/p_k^2$
leaves $\sum_{i=1}^k d_i^2/p_i$, and dividing by $n$ gives Pearson's $X^2$
exactly.

**Wald statistic.** Evaluate the information at $\hat p = O/n$ instead, and put
$e_i = \hat p_i - p_{0i}$. Then

$$W = (\hat p - p_0)^\top I(\hat p)(\hat p - p_0) = n\left[\sum_{i<k}\frac{e_i^2}{\hat p_i} + \frac{(\sum_{i<k}e_i)^2}{\hat p_k}\right] = n\sum_{i=1}^k\frac{e_i^2}{\hat p_i} = \sum_{i=1}^k\frac{(O_i - E_i)^2}{O_i}$$

That is Neyman's modified chi-square, with the observed count in the
denominator. So the multinomial trio is Pearson's $X^2$ (score), $G^2$
(likelihood ratio), and Neyman's statistic (Wald). All three are
$n$ times a divergence between $\hat p$ and $p_0$: the chi-square divergence
$\sum(\hat p_i - p_{0i})^2/p_{0i}$, twice the Kullback-Leibler divergence, and
the reverse chi-square divergence. Neyman's statistic is undefined when a cell
is empty, which is the multinomial form of the Wald test's weakness at the
edge of the parameter space.

## Estimated parameters: the projection theorem and Chernoff-Lehmann

The core tier stated $df = k - 1 - m$ and the Chernoff-Lehmann correction.
Both come out of one projection argument.

Let $p(\theta)$, $\theta \in \mathbb R^m$, be a smooth model for the cell
probabilities with $m < k-1$. Put $A = D_{\!k}^{-1/2}\,\partial p/\partial\theta^\top$,
a $k \times m$ matrix of full rank $m$, where
$D_{\!k} = \operatorname{diag}(p_1,\dots,p_k)$. Let $Y^0$ be the standardised
count vector at the true $\theta$, so $Y^0 \xrightarrow{d} N(0, \mathrm{Id} - \sqrt p\sqrt p^\top)$.

**Two facts.** First, $\sqrt p^\top A = \sum_i \partial p_i/\partial\theta = 0$,
because the probabilities sum to 1 for every $\theta$. So the columns of $A$
are orthogonal to $\sqrt p$. Second, the grouped-data score for $\theta$ is
$\sum_i (O_i/p_i)\,\partial p_i/\partial\theta = \sqrt n\,A^\top Y^0$, and the
grouped information per trial is $A^\top A$.

**Theorem.** If $\hat\theta$ is the maximum likelihood estimate from the
grouped counts, then $X^2(\hat\theta) \xrightarrow{d} \chi^2_{k-1-m}$.

*Proof.* The usual expansion gives
$\sqrt n(\hat\theta - \theta) = (A^\top A)^{-1}A^\top Y^0 + o_p(1)$. Expanding
$p(\hat\theta)$ in the numerator, and replacing the denominators
$np_i(\hat\theta)$ by $np_i(\theta)$ at a cost of $o_p(1)$ by consistency,

$$Y(\hat\theta) = Y^0 - A\sqrt n(\hat\theta - \theta) + o_p(1) = (\mathrm{Id} - H)Y^0 + o_p(1), \qquad H = A(A^\top A)^{-1}A^\top$$

Its limiting covariance is
$(\mathrm{Id} - H)(\mathrm{Id} - \sqrt p\sqrt p^\top)(\mathrm{Id} - H)$. Since
$H\sqrt p = 0$, this is $\mathrm{Id} - \sqrt p\sqrt p^\top - H$: the projection
onto the orthogonal complement of $\sqrt p$ and the $m$ columns of $A$, of rank
$k - 1 - m$. The lemma from the undergraduate tier finishes the proof.

**Chernoff-Lehmann.** If $\hat\theta$ is instead the maximum likelihood estimate
from the raw data, with per-observation information $J \succeq A^\top A$, the
estimate is more efficient than the grouped one and tracks the grouped score
less closely. Subtracting $A\sqrt n(\hat\theta - \theta)$ then removes less
than the full projection onto the columns of $A$, and the limit is

$$\chi^2_{k-1-m} + \sum_{j=1}^m \lambda_jZ_j^2, \qquad \lambda_j \in [0,1)$$

with independent standard normal $Z_j$. The $\lambda_j$ are one minus the
eigenvalues of $J^{-1}A^\top A$, the fraction of the raw-data information the
grouping keeps. For the undergraduate tier's breakdown data, with
$\hat\lambda = 1.41$ and cells $0, 1, 2, 3, \ge 4$, the grouping keeps 98.4% of
the Poisson information, so $\lambda_1 = 0.016$. A simulation of 100,000
datasets gives a null mean of 3.009 for $X^2$ against the predicted
$3 + 0.016$, and a size of 0.049 using the $\chi^2_3$ cutoff. The correction is
negligible there. It is large when grouping is coarse, as in testing
normality with a handful of bins and $\bar x$ and $S$ from the raw data.

## The power-divergence family and local power

Cressie and Read placed Pearson's, Neyman's, and the likelihood ratio statistic
in one family indexed by $\lambda \in \mathbb R$:

$$2nI^\lambda = \frac{2}{\lambda(\lambda+1)}\sum_{i=1}^k O_i\left[\left(\frac{O_i}{E_i}\right)^\lambda - 1\right]$$

At $\lambda = 1$ this is $\sum O_i^2/E_i - n = X^2$. As $\lambda \to 0$ it
tends to $G^2$. At $\lambda = -2$ it is Neyman's statistic. At
$\lambda = -\tfrac12$, using $\sum O_i = \sum E_i$, it is
$4\sum(\sqrt{O_i} - \sqrt{E_i})^2$, often called the Freeman-Tukey or
Hellinger statistic. Cressie and
Read recommended $\lambda = 2/3$ as a compromise between the members' behaviour
in small samples.

Every member has the same $\chi^2_{k-1-m}$ limit, for one reason. The
statistic is $2n\sum_i p_{0i}\,f_\lambda(\hat p_i/p_{0i})$ for a convex $f_\lambda$
with $f_\lambda(1) = 0$ and $f_\lambda''(1) = 1$, so a second-order expansion
about $\hat p = p_0$ gives $X^2$ for every $\lambda$.

**Geometry.** The Freeman-Tukey member is
$4n\sum_i(\sqrt{\hat p_i} - \sqrt{p_{0i}})^2$, which is $4n$ times the squared
Euclidean distance between the images of $\hat p$ and $p_0$ under the
square-root map onto the unit sphere. This is $8nH^2(\hat p, p_0)$, with the
squared Hellinger distance defined as $H^2(p,q) = \tfrac12\sum_i(\sqrt{p_i}-\sqrt{q_i})^2$, and to leading order it equals $X^2$. The factor
4 is what the expansion $(\hat p - p_0)^2/p_0 \approx 4(\sqrt{\hat p} - \sqrt{p_0})^2$
supplies, and it is easy to lose.

**Local power.** Under $p_n = p_0 + h/\sqrt n$ with $\sum h_i = 0$, every member
converges to a noncentral $\chi^2_{k-1}$ with noncentrality
$\sum_i h_i^2/p_{0i}$, which is $n$ times the chi-square divergence between
$p_n$ and $p_0$. This makes sample-size planning a one-line calculation.
Suppose a die lands on six with probability 0.2 and on each other face with
probability 0.16. The noncentrality per roll is
$6\bigl[(1/30)^2 + 5(1/150)^2\bigr] = 0.008$, and power 0.80 at $\alpha = 0.05$
on 5 degrees of freedom needs noncentrality 12.83, so about 1604 rolls. A
one-sided binomial test of "six has probability $1/6$" needs about 812. The
omnibus test pays for its five degrees of freedom with twice the data, because
four of them point in directions the alternative does not move.

## Conditioning on margins: why it is optimal, and what it costs

The core tier derived the hypergeometric by a sufficiency argument and
described the debate over conditioning as unresolved. There is a theorem
that settles one side of it.

**Setup.** Let $X \sim \text{Bin}(R_1, \pi_1)$ and $Y \sim \text{Bin}(R_2,\pi_2)$
be independent: the design with row totals fixed. Put
$\psi = \log\{\pi_1/(1-\pi_1)\} - \log\{\pi_2/(1-\pi_2)\}$, the log odds ratio,
and $\eta = \log\{\pi_2/(1-\pi_2)\}$. The joint mass function is

$$\binom{R_1}{x}\binom{R_2}{y}\exp\bigl\{\psi x + \eta(x+y) - c(\psi,\eta)\bigr\}$$

a two-parameter exponential family with sufficient statistic $(X, T)$,
$T = X + Y$. Conditioning on $T = t$ removes $\eta$:

$$P_\psi(X = a \mid T = t) = \frac{\binom{R_1}{a}\binom{R_2}{t-a}e^{\psi a}}{\sum_u\binom{R_1}{u}\binom{R_2}{t-u}e^{\psi u}}$$

This is Fisher's noncentral hypergeometric distribution. At $\psi = 0$ it is
the central hypergeometric of the core tier.

**Theorem (Neyman structure).** For $H_0: \psi \le 0$ against $H_1: \psi > 0$,
the randomised test that rejects for large $X$ conditionally on $T$, with
conditional size exactly $\alpha$ for every $t$, is uniformly most powerful
unbiased.

*Proof sketch.* Any unbiased test has power exactly $\alpha$ on the boundary
$\psi = 0$, by continuity. There $T$ is sufficient and complete for $\eta$,
because $\{\text{law of }T : \eta \in \mathbb R\}$ is a full-rank exponential
family. Completeness forces $\mathbb E_0[\phi \mid T] = \alpha$ almost surely:
the test has Neyman structure. So the competition reduces to tests with
conditional size $\alpha$ given each $t$. Given $T = t$, the conditional family
is one-parameter exponential in $\psi$ with statistic $X$, and Karlin-Rubin
gives the one-sided conditional test as best for each $t$. Averaging over $t$
preserves the inequality for every $(\psi,\eta)$ in the alternative.

So conditioning is not an ad hoc device. Within unbiased tests it is forced,
and the conditional test is optimal. The debate is about two other things.

**Discreteness.** The theorem's test randomises. The test people use does not,
and its conditional size given $t$ is at most $\alpha$ and often far below.
With $R_1 = R_2 = 10$ and nominal $\alpha = 0.05$, the non-randomised one-sided
Fisher test has an unconditional size that never exceeds about 0.021, whatever the
common $\pi$. It is conservative by more than half its nominal level.

**Unconditional alternatives.** Barnard's test orders tables by a statistic
and computes $\sup_\pi P_\pi(\text{statistic} \ge \text{observed})$ over the
nuisance parameter, without conditioning. It is not unbiased in the
theorem's sense, so the theorem does not rank it, and it often has more power
than the non-randomised Fisher test. For the undergraduate tier's pilot table,
with 4 of 5 treated and 1 of 6 controls recovering, the one-sided Fisher
$p$-value is 0.067, Barnard's is 0.034, and the mid-$p$ value, which counts
half the probability of the observed table, is 0.035. The mid-$p$ value is the
expected value of the randomised $p$-value, and it lands close to Barnard's.

For tables beyond $2 \times 2$, the conditional reference set is every table
with the observed margins. Diaconis and Sturmfels showed how to walk on that
set with a Markov chain whose moves come from a Markov basis, a generating set
of a polynomial ideal. This turned exact conditional inference for
log-linear models into computational algebra.

## Three-way tables, collapsibility, and Simpson's paradox

Log-linear models earn their place with three variables. Write $A$, $B$,
and $C$ for three categorical variables with cells $(i,j,k)$. The hierarchy
of models is named by its highest-order terms:

- $[A][B][C]$: mutual independence.
- $[AB][C]$: $C$ independent of $(A,B)$ jointly.
- $[AC][BC]$: $A$ and $B$ conditionally independent given $C$.
- $[AB][AC][BC]$: homogeneous association, where the $AB$ odds ratios are equal
  across levels of $C$.
- $[ABC]$: the saturated model.

**Birch's theorem.** For a hierarchical log-linear model under Poisson or
multinomial sampling, the maximum likelihood fitted values are the unique
table in the model whose margins match the observed margins for each term in
the generating class. For decomposable models this gives closed forms. For
$[AC][BC]$ it is $\hat E_{ijk} = n_{i+k}n_{+jk}/n_{++k}$, which is the
independence fit $R_iC_j/n$ done separately within each level of $C$. Its
residual degrees of freedom are $(I-1)(J-1)K$. The homogeneous association
model has no closed form, and iterative proportional fitting, which rescales
to match each margin in turn, converges to Birch's solution.

**A worked reversal.** The following table gives a treatment ($A$), recovery
($B$), and severity ($C$), for 800 patients.

| Severity | Group | Recovered | Not recovered | Recovery rate |
|---|---|---|---|---|
| Mild | Treatment | 45 | 5 | 0.90 |
| Mild | Control | 340 | 60 | 0.85 |
| Severe | Treatment | 150 | 150 | 0.50 |
| Severe | Control | 20 | 30 | 0.40 |

Within each severity level the treatment does better, with odds ratios 1.59
and 1.50. The Mantel-Haenszel common odds ratio is 1.53. Collapse over
severity, and the treatment recovers 195 of 350 (0.557) against the control's
360 of 450 (0.80), a marginal odds ratio of 0.31. The direction reverses. The
cause is that the treatment went mostly to severe cases, which recover less
often whatever they receive.

**Collapsibility.** The marginal $AB$ odds ratio equals the common conditional
one when $C$ is conditionally independent of $A$ given $B$, or of $B$ given
$A$. Neither holds here, because severity is strongly tied to both treatment
and recovery. So a
two-way analysis of the collapsed table answers a question nobody asked.
Deciding which variable to condition on is a causal question, not a
statistical one. [Causal questions](/book/26-causal-questions) returns to it.

As a test, the Cochran-Mantel-Haenszel statistic for conditional independence
of $A$ and $B$ given $C$ is 2.61 on one degree of freedom ($p = 0.11$). The
$G^2$ statistic for $[AC][BC]$ is 2.71 on two degrees of freedom ($p = 0.26$).
The Mantel-Haenszel test uses one degree of freedom because it targets a
common odds ratio. $G^2$ spreads its power over any pattern of conditional
association, which is the omnibus-versus-targeted trade from the previous
section in another setting.

## Sparse tables and other failures of the limit

The core tier said the chi-square limit fails when $k$ grows with $n$. What
replaces it starts from two exact moments.

**Exact moments.** Under $H_0$, for every $n$ and $k$,

$$\mathbb E[X^2] = k - 1, \qquad \operatorname{Var}(X^2) = 2(k-1) + \frac1n\left(\sum_{i=1}^k\frac{1}{p_i} - k^2 - 2k + 2\right)$$

The mean is immediate from $\mathbb E(O_i - np_i)^2 = np_i(1-p_i)$. The variance
needs the fourth moments of the multinomial. Enumerating every table for
$n = 9$ and $p = (0.1, 0.2, 0.3, 0.4)$ reproduces the formula's value of 5.870
exactly.

The formula shows where the trouble is. By Cauchy-Schwarz,
$\sum_i 1/p_i \ge k^2$, with equality only for the uniform null. For the uniform
null the correction is $-2(k-1)/n$ and the chi-square reference has the right
mean and nearly the right variance even with one expected count per cell. A
null with a few tiny $p_i$ has $\sum_i 1/p_i$ far above $k^2$, and the variance
of $X^2$ is inflated by cells expected to be almost empty. This is the
undergraduate simulation's skewed null, explained by an identity.

**The normal limit.** Morris (1975) proved that when $k \to \infty$ with the
expected counts $np_i$ bounded below and the variance condition controlled,
$(X^2 - (k-1))/\sqrt{\operatorname{Var}(X^2)} \xrightarrow{d} N(0,1)$. The
same holds for $G^2$, but with a different centring. For the uniform null
with $n = k$, each cell is close to Poisson with mean 1, and
$\mathbb E[G^2] \approx 2k\,\mathbb E[O\log O] = 1.147k$. A simulation at
$k = 500$ gives a mean of 573 for $G^2$ against 499 for $X^2$. Referring $G^2$
to $\chi^2_{499}$, whose standard deviation is about 32, rejects about four
true nulls in five: 78% of 20,000 simulated tables. In sparse tables $X^2$ can be rescued by the normal approximation,
and $G^2$ needs its own centring.

Three more failures add to the core tier's list:

- **Structural zeros.** A cell that is impossible by design, such as
  "pregnant" and "male", has $p_{ij} = 0$ under every model. It must be removed
  from the table and from the degrees of freedom. Treating it as a sampling
  zero gives expected counts that cannot occur and the wrong reference
  distribution.
- **Clustered sampling.** Survey data sampled by household or school have
  correlated units, so $\operatorname{Var}(O_i)$ exceeds $np_i(1-p_i)$ and
  $X^2$ is inflated by the design effect. The Rao-Scott correction divides
  $X^2$ by an estimate of the mean eigenvalue of the design-effect matrix.
- **Data-dependent cells.** Choosing bin boundaries from the data changes
  the null distribution again. Bins at the data's own quantiles fix every
  count at $n/k$ and leave nothing to test. The useful case is boundaries at
  quantiles of the fitted distribution, such as $\hat\mu + \hat\sigma c_j$ when
  testing normality. With parameters estimated from the raw data, the limit
  then takes the Chernoff-Lehmann form with its own $\lambda_j$, not
  $\chi^2_{k-1-m}$.

## Further reading

- [Penn State STAT 504, lesson 5](https://online.stat.psu.edu/stat504/Lesson05.html)
  and [lesson 10](https://online.stat.psu.edu/stat504/Lesson10.html) work
  through three-way tables, collapsibility, and log-linear model fitting with
  real data and software.
- Chernoff and Lehmann, [The use of maximum likelihood estimates in chi-square tests for goodness of fit](https://doi.org/10.1214/aoms/1177728726)
  (1954). The original paper behind the raw-data correction, short and
  readable after the projection proof above.
- Morris, [Central limit theorems for multinomial sums](https://doi.org/10.1214/aos/1176343009)
  (1975). The normal limit for $X^2$ and $G^2$ when the number of cells grows.
- Lehmann and Romano, [Testing Statistical Hypotheses](https://link.springer.com/book/10.1007/978-3-030-70578-7),
  chapter 4. Neyman structure, completeness, and the UMPU property of the
  conditional tests for $2 \times 2$ tables.
- Diaconis and Sturmfels, [Algebraic algorithms for sampling from conditional distributions](https://doi.org/10.1214/aos/1030563990)
  (1998). Markov bases and exact conditional tests for general tables.
