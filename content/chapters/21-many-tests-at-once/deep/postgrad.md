---
tier: postgrad
minutes: 28
sources:
  - title: "Benjamini and Yekutieli (2001), The control of the false discovery rate in multiple testing under dependency"
    url: "https://doi.org/10.1214/aos/1013699998"
  - title: "Blanchard and Roquain (2008), Two simple sufficient conditions for FDR control"
    url: "https://arxiv.org/abs/0802.1406"
  - title: "Wang (2022), Elementary proofs of several results on false discovery rate"
    url: "https://arxiv.org/abs/2201.09350"
  - title: "Guo and Rao (2008), On control of the false discovery rate under no assumption of dependency"
    url: "https://doi.org/10.1016/j.jspi.2007.11.004"
  - title: "Storey (2003), The positive false discovery rate: a Bayesian interpretation and the q-value"
    url: "https://doi.org/10.1214/aos/1074290335"
  - title: "Barber and Candès (2015), Controlling the false discovery rate via knockoffs"
    url: "https://arxiv.org/abs/1404.5609"
  - title: "Lee, Sun, Sun, and Taylor (2016), Exact post-selection inference, with application to the lasso"
    url: "https://arxiv.org/abs/1311.6238"
  - title: "Lei (2026), How much can Gaussian dependence inflate the Benjamini-Hochberg procedure's FDR?"
    url: "https://arxiv.org/abs/2607.14812"
  - title: "Candès, Stanford Stats 300C Theory of Statistics, course page"
    url: "https://candes.su.domains/teaching/stats300c/"
---

The core tier sketched the Benjamini-Hochberg proof in one paragraph, named
positive regression dependence and the Benjamini-Yekutieli correction without
proving either, and stated that Storey's adaptive procedure, the polyhedral
lemma, and the knockoff filter deliver exact guarantees. This page proves all
six results.
One device carries most of the work: a leave-one-out lemma that turns the
step-up rule into a comparison between a single p-value and a threshold
built from the others. Where a hypothesis matters, an example shows what
fails without it.

## The leave-one-out lemma and the exact BH identity

Let $p = (p_1, \dots, p_m)$ be random p-values on a common probability space,
with $I_0$ the set of true nulls and $m_0 = |I_0|$. Call $p_i$ **valid**
(super-uniform) if $P(p_i \le t) \le t$ for all $t \in [0,1]$. Fix thresholds
$0 \le t_1 \le t_2 \le \dots \le t_m \le 1$ and write
$N(t) = \#\{j : p_j \le t\}$. The **step-up procedure** with these thresholds
rejects every $H_j$ with $p_j \le t_R$, where

$$R = \max\{k \in \{1,\dots,m\} : N(t_k) \ge k\}$$

and $R = 0$ if no such $k$ exists. BH is the case $t_k = qk/m$. On the event
$R = k$, the rejection set is exactly $\{j : p_j \le t_k\}$. Moreover $R$ is
a coordinatewise nonincreasing function of $p$: raising any p-value can only
lower $N(t)$ for every $t$.

For each $i$, let $p^{(i)}$ be $p$ with $p_i$ replaced by $0$, and let $R_i$
be the number of rejections the same procedure makes on $p^{(i)}$. Then $R_i$
is a function of $p_{-i} = (p_j)_{j \ne i}$ alone, and $R_i \ge 1$, since
$N^{(i)}(t_1) \ge 1$.

**Lemma 1 (leave-one-out).** $H_i$ is rejected if and only if
$p_i \le t_{R_i}$, and on that event $R = R_i$.

*Proof.* Write $N^{(i)}$ for the counting function of $p^{(i)}$. Then
$N \le N^{(i)}$ pointwise, so $R \le R_i$. Also $N(t) = N^{(i)}(t)$ for every
$t \ge p_i$.

Suppose $p_i \le t_{R_i}$. Then $N(t_{R_i}) = N^{(i)}(t_{R_i}) \ge R_i$, so
$R \ge R_i$, hence $R = R_i$ and $p_i \le t_R$, so $H_i$ is rejected.

Conversely, suppose $H_i$ is rejected, so $R \ge 1$ and $p_i \le t_R$. Since
$R \le R_i$ and the thresholds are nondecreasing, $p_i \le t_R \le t_{R_i}$.
The first part then gives $R = R_i$. $\square$

**Remark.** The threshold must be built from $R_i$, not from a count of the
other p-values below $p_i$. Comparing $p_i$ with $(R_{-i}(p_i)+1)q/m$, where
$R_{-i}(t)$ counts the other p-values at or below $t$, is sufficient for
rejection but not necessary: with $m = 2$, $q = 0.1$, and p-values
$(0.06, 0.09)$, BH rejects both, since $0.09 \le 0.1$, yet
$0.06 > (0 + 1)(0.1)/2$. Here $R_1 = 2$, and $0.06 \le 2(0.1)/2$, as Lemma 1
requires.

**Theorem 1 (BH under independence).** Suppose each null p-value $p_i$,
$i \in I_0$, is independent of $p_{-i}$. Then BH at level $q$ satisfies

$$\text{FDR} = \sum_{i \in I_0} \mathbb{E}\left[\frac{P(p_i \le qR_i/m \mid p_{-i})}{R_i}\right] \le \frac{m_0}{m}q$$

with equality when every null p-value is exactly uniform.

*Proof.* Write $V = \sum_{i \in I_0} \mathbf{1}\{H_i \text{ rejected}\}$. By
Lemma 1, on the event that $H_i$ is rejected, $R = R_i \ge 1$, so

$$\frac{V}{\max(R,1)} = \sum_{i \in I_0} \frac{\mathbf{1}\{p_i \le qR_i/m\}}{R_i}$$

Take expectations and condition on $p_{-i}$. Since $R_i$ is
$p_{-i}$-measurable and $p_i$ is independent of $p_{-i}$, the conditional
probability of $\{p_i \le qR_i/m\}$ is at most $qR_i/m$, with equality under
exact uniformity. Dividing by $R_i$ leaves $q/m$ for each true null, and
summing over $I_0$ gives $m_0 q/m$. $\square$

Only the independence of each null from the rest was used. The alternatives
may depend on each other in any way. The exact identity also says BH wastes
the factor $m_0/m$, which is the opening Storey's estimator exploits below.

A simulation with $m = 20$, $m_0 = 15$, alternatives $z \sim N(2.5, 1)$, and
$q = 0.1$ gives an estimated FDR of $0.075$ over $10^5$ runs, with a Monte
Carlo standard error of about $0.0006$, against the exact value $0.075$.

**Corollary (Simes).** Under the global null, $m_0 = m$, every rejection is
false, so $\text{FDR} = P(R \ge 1)$. Theorem 1 then says that for independent
uniform p-values,

$$P\left(p_{(k)} \le \frac{kq}{m} \text{ for some } k\right) = q$$

exactly. This is Simes' test of the global null, and the identity is its
exact size. The direct proof by induction on $m$ is fiddly. Here it falls out
of the leave-one-out lemma in two lines.

Two technical points are worth making explicit. First, Lemma 1 assumed
nothing about continuity, so ties and discrete p-values are handled: the
step-up rule rejects every $p_j \le t_R$, and super-uniformity is all the
theorem needs. Second, "condition on $p_{-i}$" means integrating against a
regular conditional distribution of $p_i$ given $p_{-i}$. Under independence
that is the marginal law of $p_i$, which is why the proof is one line. Under
dependence it is not, and every later section is a way of controlling what
that conditional law can do.

## Positive regression dependence: a telescoping proof

Call $D \subseteq [0,1]^m$ **increasing** if $x \in D$ and $y \ge x$
coordinatewise imply $y \in D$. The vector $p$ is **PRDS on $I_0$** if for
every increasing $D$ and every $i \in I_0$, the map
$t \mapsto P(p \in D \mid p_i = t)$ is nondecreasing. Benjamini and Yekutieli
stated the condition this way. The proof below needs only its consequence
for the events $\{p_i \le t\}$: if $g(s) = P(p \in D \mid p_i = s)$ is
nondecreasing, then $P(p \in D \mid p_i \le t)$ is an average of $g$ over the
lower set $\{p_i \le t\}$, which is nondecreasing in $t$.

**Theorem 2.** If $p$ is PRDS on $I_0$ and the null p-values are valid, BH
at level $q$ has $\text{FDR} \le (m_0/m)q$.

*Proof.* Fix $i \in I_0$ and write $t_k = qk/m$. On $\{R = k\}$, $H_i$ is
rejected exactly when $p_i \le t_k$, so

$$\text{FDR}_i := \mathbb{E}\left[\frac{\mathbf{1}\{H_i \text{ rejected}\}}{\max(R,1)}\right] = \sum_{k=1}^m \frac{1}{k}P(p_i \le t_k)\, P(R = k \mid p_i \le t_k) \le \frac{q}{m}\sum_{k=1}^m P(R = k \mid p_i \le t_k)$$

using $P(p_i \le t_k) \le t_k = qk/m$. Because $R$ is nonincreasing in $p$,
each set $D_k = \{R \le k\}$ is increasing. PRDS then gives
$P(D_{k-1} \mid p_i \le t_k) \ge P(D_{k-1} \mid p_i \le t_{k-1})$. Write
$a_k = P(D_k \mid p_i \le t_k)$. Then

$$P(R = k \mid p_i \le t_k) = a_k - P(D_{k-1} \mid p_i \le t_k) \le a_k - a_{k-1} \quad (k \ge 2)$$

For $k = 1$, $P(D_0 \mid p_i \le t_1) = 0$, because $p_i \le q/m$ forces at
least one rejection. The sum telescopes:

$$\sum_{k=1}^m P(R = k \mid p_i \le t_k) \le a_1 + \sum_{k=2}^m (a_k - a_{k-1}) = a_m = 1$$

So $\text{FDR}_i \le q/m$, and summing over $I_0$ finishes the proof.
$\square$

**Where PRDS holds.** One-sided p-values $p_j = 1 - \Phi(Z_j)$ from a
Gaussian vector $Z$ whose null coordinates have nonnegative correlations
with every coordinate are PRDS. Benjamini and Yekutieli proved this, and it
covers many one-sided comparisons against a shared control.

**Where it fails.** Two-sided p-values $2(1 - \Phi(|Z_j|))$ from correlated
Gaussians are not covered, because $|Z_j|$ is not monotone in $Z_j$. For two
decades the working conjecture was that BH still controls FDR there.
[Dobriban (2026)](https://arxiv.org/abs/2607.12208) gives a factor-model
counterexample with FDR above $0.0104$ at nominal $0.01$ for large $m$.
[Lei (2026)](https://arxiv.org/abs/2607.14812) then showed the inflation is
not bounded by any constant. For small $q$, some two-sided Gaussian model has
FDR at least of order $q\sqrt{\log(1/q)}$, so $\text{FDR}/q$ is unbounded as
$q \to 0$, and an upper bound of the same order holds for one-common-factor
models. Lei also gives a one-sided construction with the correlation matrix
otherwise unrestricted. That is consistent with Theorem 2: any such model
must fall outside PRDS.

## Arbitrary dependence: where the harmonic number comes from

**Lemma 2.** Let $U$ be valid, let $V$ be any random variable with values in
$\{1, \dots, m\}$, possibly dependent on $U$, and let $c \in [0, 1/m]$. Then

$$\mathbb{E}\left[\frac{\mathbf{1}\{U \le cV\}}{V}\right] \le c\,H_m, \qquad H_m = \sum_{j=1}^m \frac{1}{j}$$

*Proof.* For $V = k$, write
$\frac{1}{k} = \sum_{j=k}^{m} \left(\frac{1}{j} - \frac{1}{j+1}\right) + \frac{1}{m+1}$.
For $j \ge k$ we have $\mathbf{1}\{U \le ck\} \le \mathbf{1}\{U \le cj\}$, so

$$\frac{\mathbf{1}\{U \le cV\}}{V} \le \sum_{j=1}^{m} \left(\frac{1}{j} - \frac{1}{j+1}\right)\mathbf{1}\{U \le cj\} + \frac{\mathbf{1}\{U \le cm\}}{m+1}$$

The right side no longer involves $V$. Taking expectations with
$P(U \le cj) \le cj$,

$$\mathbb{E}\left[\frac{\mathbf{1}\{U \le cV\}}{V}\right] \le c\sum_{j=1}^m \frac{j}{j(j+1)} + \frac{cm}{m+1} = c\left(H_{m+1} - 1 + \frac{m}{m+1}\right) = c\,H_m$$

$\square$

**Theorem 3 (Benjamini-Yekutieli).** Under any dependence, BH at level $q$
has $\text{FDR} \le (m_0/m)\,q\,H_m$. Running BH at level $q/H_m$ therefore
controls FDR at $(m_0/m)q \le q$.

*Proof.* For $i \in I_0$, rejection implies $p_i \le qR/m$ with $R \ge 1$.
Set $V = \max(R, 1)$, which takes values in $\{1, \dots, m\}$ everywhere.
Then $\mathbf 1\{H_i \text{ rejected}\}/\max(R,1) \le \mathbf 1\{p_i \le qV/m\}/V$.
Apply Lemma 2 with $U = p_i$ and $c = q/m$, then sum over $I_0$. $\square$

**The bound is attained.** Guo and Rao (2008) show the bound cannot be
improved: some joint distribution of valid p-values attains it. For $m = m_0 = 2$ a construction fits in a line. Let $p_1$
be uniform, $q < 2/3$, and define $p_2 = T(p_1)$, where $T$ swaps the
intervals $[0, q/2]$ and $[1 - q/2, 1]$ by $x \mapsto 1 - x$ and fixes
everything else. $T$ preserves Lebesgue measure, so $p_2$ is uniform. BH at
$m = 2$ rejects something when $\min p_j \le q/2$ or $\max p_j \le q$. The
three events

$$\{p_1 \le q/2\}, \qquad \{p_1 \ge 1 - q/2\} = \{p_2 \le q/2\}, \qquad \{q/2 < p_1 \le q\} = \{q/2 < p_1, p_2 \le q\}$$

are disjoint, each has probability $q/2$, and each leads to a rejection. All
nulls are true, so FDR is the probability of any rejection:
$3q/2 = qH_2$. A simulation at $q = 0.1$ returns $0.152$. The construction
works by making the p-values avoid each other where BH's first threshold
bites and coincide where its second does. That is the dependence the
harmonic factor pays for.

For $m = 1000$, $H_m \approx 7.49$, so the worst case costs a factor of
about $7.5$ in the threshold. Whether a real correlation structure comes
close to this worst case is exactly what is not known in advance, and the
research tier's e-values offer a different way out.

## Adaptive procedures and the two-groups reading

**Storey's bias, derived.** For $\lambda \in (0,1)$,

$$\mathbb{E}\big[\#\{i : p_i > \lambda\}\big] \ge \sum_{i \in I_0} P(p_i > \lambda) = m_0(1-\lambda)$$

when the null p-values are uniform. So
$\hat\pi_0(\lambda) = \#\{p_i > \lambda\}/(m(1-\lambda))$ has mean at least
$\pi_0$. The bias is the contribution of alternatives with $p_i > \lambda$,
which is small when the alternatives are strong.

Plugging $\hat\pi_0$ into BH is not exact in finite samples as it stands.
Storey, Taylor, and Siegmund make two changes: add one to the count, and
never reject above $\lambda$. Define

$$\hat\pi_0^{+} = \frac{1 + \#\{j : p_j > \lambda\}}{m(1-\lambda)}, \qquad t_k = \min\left\{\lambda,\ \frac{qk}{m\hat\pi_0^{+}}\right\}$$

and run the step-up procedure with these thresholds.

**Theorem 4.** If the p-values are independent and the null ones uniform,
this adaptive procedure has $\text{FDR} \le q$.

*Proof.* Fix $i \in I_0$. On $\{p_i \le \lambda\}$, $\hat\pi_0^{+}$ equals
$\hat\pi_0^{(i)} = (1 + \#\{j \ne i : p_j > \lambda\})/(m(1-\lambda))$, which
depends on $p_{-i}$ only. Setting $p_i = 0$ leaves it unchanged. Given
$p_{-i}$, the thresholds are therefore fixed and nondecreasing on the only
event where $H_i$ can be rejected, and Lemma 1 applies:

$$\text{FDR}_i = \mathbb{E}\left[\frac{P(p_i \le t_{R_i} \mid p_{-i})}{R_i}\right] \le \mathbb{E}\left[\frac{q}{m\,\hat\pi_0^{(i)}}\right] = q(1-\lambda)\,\mathbb{E}\left[\frac{1}{1 + \#\{j \ne i : p_j > \lambda\}}\right]$$

Drop the non-null $j$ from the count, which can only increase the ratio. The
remaining count $B$ is binomial with $m_0 - 1$ trials and success
probability $s = 1 - \lambda$. The identity

$$\mathbb{E}\left[\frac{1}{1+B}\right] = \frac{1 - (1-s)^{m_0}}{m_0\, s} \le \frac{1}{m_0(1-\lambda)}$$

follows from $\binom{n}{b}\frac{1}{b+1} = \frac{1}{n+1}\binom{n+1}{b+1}$.
So $\text{FDR}_i \le q/m_0$, and summing over the $m_0$ nulls gives $q$.
$\square$

The "plus one" and the cap at $\lambda$ are what the proof uses, and both
cost almost nothing when $m$ is large.

**Tail area against local.** In the two-groups model of the core tier,
$\text{Fdr}(z_0) = \pi_0 S_0(z_0)/S(z_0)$, where $S_0$ and $S$ are the null
and mixture survival functions. Writing
$\pi_0 S_0(z_0) = \int_{z_0}^\infty \pi_0 f_0(z)\,dz = \int_{z_0}^\infty \text{fdr}(z) f(z)\,dz$
divides through by $S(z_0)$ and yields the core tier's identity

$$\text{Fdr}(z_0) = \mathbb{E}_f\big[\text{fdr}(Z) \mid Z \ge z_0\big]$$

in one line. Storey (2003) adds the Bayesian
reading: under independence in the two-groups model, the positive false
discovery rate of the region $\{Z \ge z_0\}$ is $P(H = 0 \mid Z \ge z_0)$.

The averaging hides the edge of the region. Take $\pi_0 = 0.9$,
$f_0 = N(0,1)$, and $f_1 = N(2.5, 1)$. Then
$\text{Fdr}(2) = 0.228$ while $\text{fdr}(2) = 0.580$. A list cut at $z = 2$
is about 23% false overall, but a result sitting at the cut-off is more
likely null than not. At $z_0 = 3$ the figures are $0.038$ and $0.102$. When
individual results will be acted on one at a time, the local quantity is the
one to report.

## The polyhedral lemma and the truncated normal, proved

The core tier stated that, conditional on a polyhedral selection event, a
linear contrast of a Gaussian response is truncated normal. The proof is
short and uses only the independence of uncorrelated Gaussian coordinates.

Let $\mathbf y \sim N(\boldsymbol\mu, \Sigma)$ with $\Sigma$ known, let the
selection event be $E = \{\Gamma\mathbf y \le \mathbf b\}$, and fix a
contrast $\boldsymbol\eta$ chosen as a function of the event, as the lasso's
active set chooses which coefficient to test. Define

$$\mathbf c = \frac{\Sigma\boldsymbol\eta}{\boldsymbol\eta^\top\Sigma\boldsymbol\eta}, \qquad \mathbf z = (I - \mathbf c\boldsymbol\eta^\top)\mathbf y$$

so that $\mathbf y = \mathbf c\,(\boldsymbol\eta^\top\mathbf y) + \mathbf z$.

**Lemma 3 (polyhedral lemma).** $\mathbf z$ is independent of
$\boldsymbol\eta^\top\mathbf y$, and $E = \{V^-(\mathbf z) \le \boldsymbol\eta^\top\mathbf y \le V^+(\mathbf z),\ V^0(\mathbf z) \ge 0\}$,
where, with $\boldsymbol\alpha = \Gamma\mathbf c$,

$$V^-(\mathbf z) = \max_{j:\,\alpha_j < 0}\frac{b_j - (\Gamma\mathbf z)_j}{\alpha_j}, \qquad V^+(\mathbf z) = \min_{j:\,\alpha_j > 0}\frac{b_j - (\Gamma\mathbf z)_j}{\alpha_j}, \qquad V^0(\mathbf z) = \min_{j:\,\alpha_j = 0}\big(b_j - (\Gamma\mathbf z)_j\big)$$

*Proof.* The pair $(\mathbf z, \boldsymbol\eta^\top\mathbf y)$ is jointly
Gaussian with cross-covariance
$(I - \mathbf c\boldsymbol\eta^\top)\Sigma\boldsymbol\eta = \Sigma\boldsymbol\eta - \mathbf c\,\boldsymbol\eta^\top\Sigma\boldsymbol\eta = \mathbf 0$,
so the two are independent. Substituting the decomposition, row $j$ of
$\Gamma\mathbf y \le \mathbf b$ reads
$\alpha_j(\boldsymbol\eta^\top\mathbf y) \le b_j - (\Gamma\mathbf z)_j$.
Dividing by $\alpha_j$ gives an upper bound when $\alpha_j > 0$, a lower
bound when $\alpha_j < 0$, and a condition on $\mathbf z$ alone when
$\alpha_j = 0$. Intersecting over $j$ gives the display. $\square$

**Corollary (truncated normal pivot).** Write
$\tau^2 = \boldsymbol\eta^\top\Sigma\boldsymbol\eta$ and let
$F^{[a,b]}_{\theta,\tau^2}$ be the distribution function of
$N(\theta, \tau^2)$ truncated to $[a, b]$. Conditional on $E$ and $\mathbf z$,
the only constraint on $\boldsymbol\eta^\top\mathbf y$ is the interval
$[V^-, V^+]$, and $\boldsymbol\eta^\top\mathbf y$ is independent of
$\mathbf z$, so it is $N(\boldsymbol\eta^\top\boldsymbol\mu, \tau^2)$
truncated to that interval. The probability integral transform then makes

$$F^{[V^-, V^+]}_{\boldsymbol\eta^\top\boldsymbol\mu,\ \tau^2}\big(\boldsymbol\eta^\top\mathbf y\big) \sim \text{Uniform}(0,1)$$

conditionally on $E$ and $\mathbf z$. A law that is uniform given every value
of $\mathbf z$ is uniform given $E$ alone. Inverting this pivot in
$\boldsymbol\eta^\top\boldsymbol\mu$ gives a p-value and a confidence interval
with exact coverage conditional on the selection. The truncation interval
depends on $\mathbf z$, the part of the data orthogonal to the contrast, and
that is why the lemma needs $\Sigma$ known.

**A two-variable instance.** Let $\mathbf y = (y_1, y_2) \sim N(\boldsymbol\mu, I_2)$
and report the larger coordinate. Suppose $y_1 = 2.1$ and $y_2 = 1.7$, so the
event is $\{y_1 \ge y_2\}$, that is, $\Gamma = (-1, 1)$ and $b = 0$. Take
$\boldsymbol\eta = (1, 0)$. Then $\mathbf c = (1, 0)$, $\mathbf z = (0, y_2)$,
and $\alpha = -1$, so $V^- = y_2 = 1.7$ and $V^+ = \infty$. Given the
selection, $y_1$ is $N(\mu_1, 1)$ truncated to $[1.7, \infty)$. The one-sided
p-value for $\mu_1 = 0$ is

$$\frac{1 - \Phi(2.1)}{1 - \Phi(1.7)} = \frac{0.0179}{0.0446} = 0.40$$

against a naive $0.018$. Inverting the pivot gives the selective 95%
interval $(-7.21, 3.84)$ for $\mu_1$, against the naive $2.1 \pm 1.96$. The
winner beat the runner-up by only $0.4$, so the selection event is barely
informative about which mean is larger. The interval is wide for exactly
that reason. This is the cost of conditioning that the research tier weighs
against data splitting. A simulation with $\boldsymbol\mu = (0.5, 0)$ and
$2 \times 10^6$ draws confirms that the pivot is uniform on the selected
draws, with each fifth of $[0,1]$ receiving between $19.9\%$ and $20.1\%$ of
them.

For the lasso at fixed $\lambda$, the Karush-Kuhn-Tucker conditions for the
active set $A$ and signs $s$ are finitely many linear inequalities in
$\mathbf y$, which is where $\Gamma$ and $\mathbf b$ come from (Lee, Sun, Sun,
and Taylor, 2016). Nothing in the proof above used their particular form.

## The knockoff+ guarantee: a coin-flip argument

The core tier stated the knockoff filter's finite-sample guarantee. Its proof
is short once the right object is isolated. Let $W_1, \dots, W_p$ be the
knockoff statistics and $\mathcal{N}$ the null variables. The construction
delivers the **flip-sign property**: conditional on $(|W_j|)_{j}$ and on the
non-null signs, the signs of $(W_j)_{j \in \mathcal{N}}$ are independent fair
coins. Model-X knockoffs deliver this for any $n$ and $p$ when the joint law
of $X$ is known. Fixed-design knockoffs deliver it in the Gaussian linear
model with $n \ge 2p$, or with $p \le n < 2p$ after augmenting $\mathbf y$
with rows drawn using an estimate of $\sigma$.

For $t > 0$ write $V^{+}(t) = \#\{j \in \mathcal{N} : W_j \ge t\}$ and
$V^{-}(t) = \#\{j \in \mathcal{N} : W_j \le -t\}$. The knockoff+ threshold
$\tau$ is the smallest $t$ with
$(1 + \#\{j : W_j \le -t\})/\max(\#\{j : W_j \ge t\}, 1) \le q$. Then

$$\text{FDP} = \frac{V^{+}(\tau)}{\max(\#\{W_j \ge \tau\}, 1)} = \frac{1 + \#\{W_j \le -\tau\}}{\max(\#\{W_j \ge \tau\},1)} \cdot \frac{V^{+}(\tau)}{1 + \#\{W_j \le -\tau\}} \le q \cdot \frac{V^{+}(\tau)}{1 + V^{-}(\tau)}$$

using $\#\{W_j \le -\tau\} \ge V^{-}(\tau)$. It remains to show
$\mathbb{E}[V^{+}(\tau)/(1 + V^{-}(\tau))] \le 1$.

At a fixed $t$, condition on the magnitudes. The $n_t$ nulls with
$|W_j| \ge t$ split into $V^{+}(t) \sim \text{Bin}(n_t, 1/2)$ and
$V^{-}(t) = n_t - V^{+}(t)$. Using
$\binom{n}{x}\frac{x}{n - x + 1} = \binom{n}{x-1}$,

$$\mathbb{E}\left[\frac{X}{1 + n - X}\right] = 2^{-n}\sum_{x=1}^{n}\binom{n}{x-1} = 1 - 2^{-n} \le 1, \qquad X \sim \text{Bin}(n, 1/2)$$

The threshold $\tau$ is data-dependent, so a fixed-$t$ bound is not enough.
Order the nulls by $|W_j|$ and reveal their signs from the smallest
magnitude upward. The process $M(t) = V^{+}(t)/(1 + V^{-}(t))$, run as $t$
increases through the magnitudes, is a supermartingale for this filtration.
Given $V^{+} = a$ and $V^{-} = b$ at one step, the signs still unrevealed are
exchangeable, so the next null removed is positive with probability
$a/(a+b)$. If $b \ge 1$, the expected next value is

$$\frac{a}{a+b}\cdot\frac{a-1}{1+b} + \frac{b}{a+b}\cdot\frac{a}{b} = \frac{a}{a+b}\cdot\frac{a + b}{1+b} = \frac{a}{1+b}$$

and if $b = 0$ it is $a - 1 < a$. The knockoff+ threshold is a
stopping time for the same filtration, because deciding whether $\tau \le t$
needs only the signs of the variables with $|W_j| < t$ and the counts above
$t$. Optional stopping gives $\mathbb{E}[M(\tau)] \le \mathbb{E}[M(0)] \le 1$,
using the binomial identity at $t = 0$. The full argument is Barber and
Candès (2015, section 5).

**What the "+1" buys.** Without it, the same argument bounds only the
modified quantity $\mathbb{E}[V/(R + q^{-1})]$, not the FDR. The one extra
count in the numerator is what turns $V^{+}/V^{-}$, which has no useful mean
when $V^{-}$ can be zero, into $V^{+}/(1 + V^{-})$, whose mean is at most one.
The same "plus one" appeared in Storey's estimator above, for the same
reason.

## Further reading

- [Wang (2022), Elementary proofs of several results on false discovery rate](https://arxiv.org/abs/2201.09350).
  Short, self-contained proofs of the BH, PRDS, and Benjamini-Yekutieli
  results, in the spirit of this page.
- [Blanchard and Roquain (2008), Two simple sufficient conditions for FDR control](https://arxiv.org/abs/0802.1406).
  Reduces every step-up proof to "self-consistency" plus "dependency
  control", the abstraction behind Lemmas 1 and 2.
- [Benjamini and Yekutieli (2001)](https://doi.org/10.1214/aos/1013699998).
  The original PRDS theorem, the harmonic correction, and the proof that
  one-sided Gaussian tests with nonnegative correlations qualify.
- [Lee, Sun, Sun, and Taylor (2016), Exact post-selection inference](https://arxiv.org/abs/1311.6238).
  The polyhedral lemma and the truncated-normal pivot, applied to the lasso
  at a fixed penalty.
- [Barber and Candès (2015), Controlling the false discovery rate via knockoffs](https://arxiv.org/abs/1404.5609).
  The knockoff construction and the supermartingale proof sketched above.
- [Candès, Stats 300C Theory of Statistics](https://candes.su.domains/teaching/stats300c/).
  A graduate course on multiple testing and selective inference, with
  lecture notes covering these proofs and their extensions.
