---
tier: undergrad
minutes: 20
sources:
  - title: "Wasserman, CMU 36-705 Intermediate Statistics, lecture 18 (false discovery rate)"
    url: "https://www.stat.cmu.edu/~larry/=stat705/Lecture18.pdf"
  - title: "Pirinen, University of Helsinki, High-dimensional statistics, notes on the false discovery rate"
    url: "https://www.mv.helsinki.fi/home/mjxpirin/HDS_course/material/HDS2_FDR.pdf"
  - title: "Gelman and Loken, The garden of forking paths"
    url: "http://www.stat.columbia.edu/~gelman/research/unpublished/p_hacking.pdf"
  - title: "Wang (2022), Elementary proofs of several results on false discovery rate"
    url: "https://arxiv.org/abs/2201.09350"
---

The core tier proved Bonferroni and stated the rest: Holm's procedure, Šidák's
threshold, and the Benjamini-Hochberg rule arrived as algorithms with a
promise attached. This page supplies the arguments. It proves Holm's
guarantee in full and shows the general principle it comes from. It builds an
example on which Bonferroni is exactly tight, so no rule can beat it without
an assumption, and the same example breaks Šidák. It derives the
Benjamini-Hochberg line $kq/m$ from a plain estimate of the false discovery
proportion, so the formula stops looking arbitrary. It then computes
adjusted p-values by hand, runs a simulation you can copy, and puts numbers
on the forking-paths problem.

Throughout, $m$ hypotheses are tested, $I_0$ is the set of true nulls, and
$m_0 = |I_0|$. A p-value $p_i$ for a true null is **valid** when
$P(p_i \le t) \le t$ for every $t \in [0,1]$. The uniform p-value of the core
tier is the case of equality.

## Holm's guarantee, proved, and the principle behind it

State Holm's procedure precisely first. Sort the p-values,
$p_{(1)} \le \dots \le p_{(m)}$. Compare $p_{(1)}$ with $\alpha/m$, then
$p_{(2)}$ with $\alpha/(m-1)$, and in general $p_{(j)}$ with
$\alpha/(m-j+1)$. Reject hypotheses in order for as long as each p-value
clears its own threshold, and stop at the first one that fails. Everything
from that point on is retained, even a later p-value that happens to sit
below its own threshold.

**Theorem.** For valid p-values under any dependence, Holm's procedure has
$\text{FWER} \le \alpha$.

*Proof.* Suppose $m_0 \ge 1$, since otherwise no false rejection is
possible. Among the true nulls, let $i^*$ be the one with the smallest
p-value, and let $j^*$ be its position in the sorted list. The hypotheses in
positions $1,\dots,j^*-1$ all have smaller p-values than every true null, so
they are all false nulls. There are only $m - m_0$ false nulls, so
$j^* - 1 \le m - m_0$, which rearranges to

$$m - j^* + 1 \ge m_0$$

Holm makes a false rejection only if it reaches position $j^*$ and rejects
there, since $i^*$ is the first true null in the list and the procedure
cannot skip it. Rejection at position $j^*$ requires

$$p_{i^*} \le \frac{\alpha}{m - j^* + 1} \le \frac{\alpha}{m_0}$$

So a false rejection forces $\min_{i \in I_0} p_i \le \alpha/m_0$. By Boole's
inequality,

$$\text{FWER} \le P\left(\bigcup_{i \in I_0} \{p_i \le \alpha/m_0\}\right) \le \sum_{i \in I_0} \frac{\alpha}{m_0} = \alpha$$

No step used independence. $\square$

The proof shows where Holm's extra power comes from. Bonferroni divides
$\alpha$ by $m$ because it does not know $m_0$. Holm divides by $m - j + 1$,
the number of hypotheses not yet rejected, which is a data-driven upper bound
on $m_0$ at the moment the first true null is reached.

**The closed testing principle.** Holm is one instance of a general recipe
due to Marcus, Peritz, and Gabriel. For every non-empty subset $J$ of the
hypotheses, form the intersection hypothesis $H_J$: every $H_i$ with
$i \in J$ is true. Choose any level-$\alpha$ test of each $H_J$, called a
local test. Then reject an individual $H_i$ exactly when every $H_J$ with
$i \in J$ is rejected by its local test.

The proof that this controls FWER takes two sentences. If some true $H_i$ is
rejected, then every intersection containing $i$ was rejected, including
$H_{I_0}$, which contains $i$ because $i \in I_0$. But $H_{I_0}$ is true, so
its local test rejects with probability at most $\alpha$, and therefore
$\text{FWER} \le \alpha$.

Take the local test of $H_J$ to be Bonferroni within $J$: reject $H_J$ when
$\min_{j \in J} p_j \le \alpha/|J|$. A short check shows that closed testing
with these local tests rejects exactly what Holm rejects. For $H_{(1)}$, the
hardest intersection to reject is the full set, which asks
$p_{(1)} \le \alpha/m$. For $H_{(2)}$, once $H_{(1)}$ is out, the hardest set
containing $H_{(2)}$ but not $H_{(1)}$ has $m-1$ members, which asks
$p_{(2)} \le \alpha/(m-1)$, and so on. Closed testing needs $2^m - 1$ local
tests in general. Holm is the shortcut that needs only $m$ comparisons.
Other local tests give other procedures. Any level-$\alpha$ test of an
intersection will do, including the $F$ test of a group of coefficients in
[the linear model](/book/22-the-linear-model), which is the natural local test
when the hypotheses are statements about several regression coefficients.

## An example on which Bonferroni is exactly tight

Boole's inequality is an equality when the events are disjoint. So the
Bonferroni bound is attained whenever the rejection events of the true nulls
cannot happen together. Here is a concrete joint distribution with that
property.

Take $m = 2$ true nulls, let $p_1$ be uniform on $[0,1]$, and set
$p_2 = 1 - p_1$. Then $p_2$ is also uniform, so both p-values are valid. For
any threshold $c < 1/2$, the events $\{p_1 \le c\}$ and $\{p_2 \le c\}$ are
disjoint, since both would need $p_1 \le c$ and $p_1 \ge 1 - c$. Hence

$$\text{FWER} = P(p_1 \le c) + P(p_2 \le c) = 2c$$

With Bonferroni's $c = \alpha/2 = 0.025$, the FWER is exactly $0.05$.

The same idea works for any $m$. Let $U$ be uniform on $[0,1]$ and set
$p_i = (U + (i-1)/m) \bmod 1$ for $i = 1, \dots, m$. Each $p_i$ is uniform,
because shifting a uniform variable around the circle leaves it uniform. For
$c \le 1/m$ the events $\{p_i \le c\}$ are disjoint, since they ask $U$ to
lie in $m$ non-overlapping arcs of length $c$. Hence $\text{FWER} = mc$,
which equals $\alpha$ at $c = \alpha/m$ and exceeds it for any larger $c$. No
per-test threshold larger than $\alpha/m$ can control FWER at $\alpha$ for
every joint distribution, because this one would break it. Any improvement on
Bonferroni has to buy its power with an assumption about dependence, or, like
Holm, with a data-driven threshold that still reduces to $\alpha/m$ for the
first comparison.

**Šidák breaks on the same example.** Šidák's threshold for $m = 2$ is
$c = 1 - (1-\alpha)^{1/2} = 1 - \sqrt{0.95} = 0.025321$. On the negatively
dependent pair above,

$$\text{FWER} = 2c = 0.050641 > 0.05$$

The excess is small, but it is a genuine failure. Šidák's derivation assumed
$P(\text{no false alarm}) = (1-c)^m$, which holds under independence. Here
the two "no false alarm" events are negatively associated, so the true
probability of no false alarm, $1 - 2c$, is smaller than $(1-c)^2$.

**Šidák is always at least as large as Bonferroni.** Bernoulli's inequality,
$(1-x)^m \ge 1 - mx$ for $0 \le x \le 1$, applied at $x = \alpha/m$ gives
$(1 - \alpha/m)^m \ge 1 - \alpha$. Taking $m$-th roots and rearranging,

$$1 - (1-\alpha)^{1/m} \ge \frac{\alpha}{m}$$

For $\alpha = 0.05$ and $m = 20$ the two are $0.002561$ and $0.0025$, which
is why the choice rarely matters in practice.

**The other extreme.** If $p_1 = p_2$, the tests are perfectly positively
dependent, and Bonferroni's FWER is $P(p_1 \le 0.025) = 0.025$, half its
target. Positive dependence makes Bonferroni conservative. Negative
dependence is what makes it tight.

## Where the Benjamini-Hochberg line comes from

The core tier gave the BH rule as "find the largest $k$ with
$p_{(k)} \le kq/m$". Here is a derivation that makes each piece of that
inequality mean something.

Fix a threshold $t$ and reject every hypothesis with $p_i \le t$. Let
$R(t) = \#\{i : p_i \le t\}$ be the number of rejections and $V(t)$ the
number of those that are true nulls. You do not observe $V(t)$, but you can
bound its mean. Each true null falls below $t$ with probability at most $t$,
so

$$\mathbb{E}[V(t)] \le m_0 t \le m t$$

A natural estimate of the false discovery proportion $V(t)/R(t)$ therefore
replaces the numerator by its upper bound:

$$\widehat{\text{FDP}}(t) = \frac{m t}{\max(R(t), 1)}$$

Choose the most generous threshold whose estimated FDP is at most $q$.
You only need to check thresholds at the observed p-values. If some $t$ is
acceptable with $R(t) = k$, then $p_{(k)} \le t$ gives the same $k$
rejections and an estimate $m\,p_{(k)}/k \le m t/k \le q$, so $p_{(k)}$ is
acceptable too. At $t = p_{(k)}$, with no ties, $R(t) = k$, and the
condition reads

$$\frac{m\, p_{(k)}}{k} \le q \quad \Longleftrightarrow \quad p_{(k)} \le \frac{k}{m} q$$

The largest $k$ satisfying this is the BH cut-off. So BH is the rule "reject
as much as you can while the estimated FDP stays at most $q$". The $m$ in the
line is the pessimistic stand-in for the unknown $m_0$. That is why the
guarantee reads $(m_0/m)q$ rather than $q$, and why an estimate of $m_0$ can
recover power, a step the postgraduate deep dive proves valid.

Check it on the core tier's eight p-values at $q = 0.10$. At
$t = p_{(6)} = 0.06$ there are 6 rejections, and
$\widehat{\text{FDP}} = 8 \times 0.06/6 = 0.08 \le 0.10$. At
$t = p_{(7)} = 0.20$ there are 7, and $8 \times 0.20/7 = 0.229 > 0.10$. The
largest acceptable threshold is $0.06$, and BH rejects six, as the core tier
found.

Under the global null, $m_0 = m$, every rejection is false, so the FDR is the
probability of rejecting anything, which is the FWER. For independent uniform
p-values BH's FDR is exactly $(m_0/m)q = q$ in that case, so BH controls FWER
at exactly $q$ when every null is true. This is weak control: it says nothing
once some nulls are false. The postgraduate deep dive proves the exact
identity, which is Simes' test of the global null.

**BH steps up, Holm steps down.** Holm walks from the smallest p-value and
stops at the first failure. BH looks for the last success, so a p-value
above its own line can still be rejected if a larger one lies below its
line. Take $m = 2$, $q = 0.05$, and p-values $0.04$ and $0.045$. The first is
above its line, $0.025$, but the second is below its line, $0.05$, so BH
rejects both. In the language above, $\widehat{\text{FDP}}(0.045) =
2 \times 0.045/2 = 0.045 \le 0.05$. Holm at $\alpha = 0.05$ rejects neither,
because $0.04 > 0.025$ stops it at the first step.

## Adjusted p-values, worked by hand

Software rarely reports thresholds. It reports **adjusted p-values**: for each
hypothesis, the smallest level at which the procedure would reject it. You
then compare each adjusted value with $\alpha$ or $q$ directly. For the three
procedures, with $p_{(1)} \le \dots \le p_{(m)}$:

$$\tilde p^{\,\text{Bonf}}_{(j)} = \min\{1,\ m\,p_{(j)}\}$$

$$\tilde p^{\,\text{Holm}}_{(j)} = \min\Big\{1,\ \max_{i \le j} (m - i + 1)\,p_{(i)}\Big\}$$

$$\tilde p^{\,\text{BH}}_{(j)} = \min\Big\{1,\ \min_{i \ge j} \frac{m\,p_{(i)}}{i}\Big\}$$

The running maximum in Holm enforces its step-down rule: a hypothesis cannot
be rejected unless every smaller p-value was. The running minimum in BH
enforces step-up: a hypothesis is rejected whenever some larger p-value
passes. The BH adjusted value is often called a **q-value**, though Storey's
q-value, which the postgraduate tier meets, also folds in an estimate of the
null proportion.

A proteomics laboratory compares ten proteins between two conditions and
obtains these sorted p-values. The following table shows the three sets of
adjusted p-values, computed from the formulas above with $m = 10$.

| $j$ | $p_{(j)}$ | Bonferroni $10p$ | Holm $(11-j)p$, running max | $10p/j$ | BH, running min from the bottom |
|---|---|---|---|---|---|
| 1 | 0.0008 | 0.008 | 0.008 | 0.008 | 0.008 |
| 2 | 0.003 | 0.030 | 0.027 | 0.015 | 0.015 |
| 3 | 0.006 | 0.060 | 0.048 | 0.020 | 0.020 |
| 4 | 0.012 | 0.120 | 0.084 | 0.030 | 0.030 |
| 5 | 0.021 | 0.210 | 0.126 | 0.042 | 0.042 |
| 6 | 0.034 | 0.340 | 0.170 | 0.057 | 0.057 |
| 7 | 0.052 | 0.520 | 0.208 | 0.074 | 0.074 |
| 8 | 0.20 | 1 | 0.600 | 0.250 | 0.250 |
| 9 | 0.41 | 1 | 0.820 | 0.456 | 0.456 |
| 10 | 0.83 | 1 | 0.830 | 0.830 | 0.830 |

At level $0.05$, Bonferroni keeps two proteins, Holm keeps three, and BH
keeps five. Two checks are worth doing by hand. For Holm at $j = 3$, the
product is $8 \times 0.006 = 0.048$, which exceeds the earlier values $0.008$
and $0.027$, so the running maximum is $0.048$, below $0.05$. At $j = 4$ it is
$7 \times 0.012 = 0.084$, so the fourth protein fails and Holm stops. For BH,
the raw ratios $10p/j$ happen to increase down the column here, so the running
minimum changes nothing. On other data it matters: whenever a ratio is larger
than one further down, the running minimum pulls it down to the later value.

An adjusted p-value is not a probability that the hypothesis is null. It is
the level at which the procedure's decision flips, and it depends on the
other nine p-values as much as on this one.

## A simulation, and the arithmetic of forking paths

The guarantees are about long-run averages over repeated experiments, so a
simulation is the most direct check. The following code draws 100 one-sided
$z$-tests, 80 of them true nulls and 20 with mean 3. It then applies all three
procedures at level $0.10$ and averages the family-wise error, the false
discovery proportion, and the number of true discoveries over 5000
repetitions.

```python
import numpy as np
from scipy import stats
rng = np.random.default_rng(0)
m, m0, q, reps = 100, 80, 0.10, 5000
mu = np.r_[np.zeros(m0), np.full(m - m0, 3.0)]     # the last 20 nulls are false
k = np.arange(1, m + 1)
out = {"Bonferroni": [], "Holm": [], "BH": []}
for _ in range(reps):
    p = stats.norm.sf(rng.normal(mu))              # one-sided p-values
    ps = np.sort(p)
    fail = ps > q / (m - k + 1)                    # Holm stops at the first failure
    r = fail.argmax() if fail.any() else m         # number Holm rejects
    rules = {"Bonferroni": p <= q / m, "Holm": p < (ps[r] if r < m else 2),
             "BH": p <= ps[ps <= k * q / m].max(initial=-1)}
    for name, rej in rules.items():
        V, R = rej[:m0].sum(), rej.sum()
        out[name].append((V > 0, V / max(R, 1), R - V))
for name, rows in out.items():
    print(name, "FWER %.3f  FDR %.3f  true finds %.1f" % tuple(np.mean(rows, axis=0)))
```

A run gives family-wise error rates of about $0.08$ for Bonferroni and
$0.09$ for Holm, both under $0.10$, with about 9.3 and 9.5 true discoveries.
BH's family-wise error rate is about $0.76$, so it almost always makes at
least one false rejection, yet its false discovery rate is about $0.081$,
matching the theory's $(m_0/m)q = 0.08$. In exchange it finds about 16.3 of
the 20 real effects. The two targets differ this much in practice.

**Forking paths, quantified.** The core tier described p-hacking in words.
Exact numbers make the point harder to wave away. Suppose a researcher
collects 20 observations, runs a two-sided $z$-test at 5%, and, if it fails,
collects 10 more and tests all 30. Under the null the two statistics are
$Z_{20}$ and $Z_{30}$, jointly normal with correlation
$\sqrt{20/30} = 0.816$, because they share the first 20 observations. The
chance that at least one exceeds $1.96$ in absolute value is

$$P(|Z_{20}| > 1.96 \ \text{or}\ |Z_{30}| > 1.96) = 0.077$$

from the bivariate normal distribution, confirmed by simulation. One extra
look raises the error rate from 5% to 7.7%. Looking at 10, 20, and 30
observations raises it to about 10.7%. Measuring two outcomes correlated at
$0.5$ and testing each one and their average gives about 9.7%. Each choice is
small and defensible on its own. Stacked, they reproduce the uncorrected
batch of the school tier, with $m$ hidden inside the analysis rather than
written on the page.

Two corrections fit here. Sequential designs from clinical trials spend the
5% across planned looks in advance, which the research tier's anytime-valid
methods generalise. Preregistration fixes the path, which sets the hidden $m$
to one. For resampling-based FWER control that uses the actual dependence
between tests rather than a worst case, see the permutation methods in
[resampling and rank methods](/book/24-resampling-and-rank-methods). The
problem of choosing a model and testing it on the same data returns in
[model selection and regularisation](/book/25-model-selection-and-regularisation).

## Further reading

- [Wasserman, CMU 36-705 lecture 18](https://www.stat.cmu.edu/~larry/=stat705/Lecture18.pdf).
  Short, rigorous notes on the false discovery rate and the BH procedure,
  with its proof, at the level of *All of Statistics*.
- [Pirinen, notes on the false discovery rate](https://www.mv.helsinki.fi/home/mjxpirin/HDS_course/material/HDS2_FDR.pdf).
  A computational treatment of family-wise error against the false discovery
  rate, with simulated examples and R code.
- [Wang (2022), Elementary proofs of several results on false discovery rate](https://arxiv.org/abs/2201.09350).
  Short proofs of the BH guarantee under independence and positive
  dependence. The first sections need only probability at this tier's level.
- [Gelman and Loken, The garden of forking paths](http://www.stat.columbia.edu/~gelman/research/unpublished/p_hacking.pdf).
  Why multiplicity arises even when no one runs more than one test on
  purpose, with examples from published research.
