---
tier: postgrad
minutes: 26
sources:
  - title: "Lehmann and Romano, Testing Statistical Hypotheses, 4th edition, chapters 3, 4, 6, and 8"
    url: "https://link.springer.com/book/10.1007/978-3-030-70578-7"
  - title: "Bahadur and Savage (1956), The nonexistence of certain statistical procedures in nonparametric problems"
    url: "https://doi.org/10.1214/aoms/1177728077"
  - title: "Cox (1958), Some problems connected with statistical inference"
    url: "https://doi.org/10.1214/aoms/1177706618"
  - title: "Benjamin and coauthors (2018), Redefine statistical significance"
    url: "https://doi.org/10.1038/s41562-017-0189-z"
  - title: "Wasserman, CMU 36-705 Intermediate Statistics, lecture notes on testing"
    url: "https://www.stat.cmu.edu/~larry/=stat705/"
  - title: "Stanford STATS 300A, Theory of Statistics"
    url: "https://web.stanford.edu/class/stats300a/"
---

The core tier defined a test as a function, stated super-uniformity of
discrete $p$-values, named the unbiased, similar, and invariant restrictions,
and set out the Fisher and Neyman-Pearson positions. This page proves the
statements and puts numbers on the positions. It proves four lemmas about
$p$-values, works a randomised test and shows why the popular mid-$p$
compromise is not a valid $p$-value. It proves that unbiasedness forces
similarity and that completeness forces Neyman structure, derives the $t$
test from a symmetry, and proves the Bahadur-Savage theorem, which says no
test of a mean has power above its size anywhere over the distributions with
finite variance.
It ends with three calculations where the evidential and decision readings
of a test visibly disagree.

## Four lemmas about p-values, with proofs

A $p$-value is **valid** for $\Theta_0$ if $P_\theta(p(X) \le u) \le u$ for
every $u \in [0,1]$ and every $\theta \in \Theta_0$. This is the
super-uniformity of the core tier, and it is the only property the decision
rule "reject when $p \le \alpha$" needs.

**Lemma 1 (from nested rejection regions).** Let $\{R_\alpha\}_{\alpha \in [0,1]}$
be rejection regions with $R_\alpha \subseteq R_{\alpha'}$ whenever
$\alpha \le \alpha'$, each of level $\alpha$ on $\Theta_0$. Then
$p(x) = \inf\{\alpha : x \in R_\alpha\}$ is valid.

*Proof.* If $p(x) \le u$, then for every $v > u$ there is some $\alpha < v$
with $x \in R_\alpha \subseteq R_v$. So
$P_\theta(p(X) \le u) \le P_\theta(X \in R_v) \le v$ for every $v > u$. Let
$v \downarrow u$. $\square$

**Lemma 2 (tail $p$-values, any distribution).** For a statistic $T$ with
large values favouring $H_1$, let $G_\theta(t) = P_\theta(T \ge t)$ and
$p(x) = \sup_{\theta \in \Theta_0} G_\theta(T(x))$. Then $p$ is valid, with no
continuity assumption.

*Proof.* Fix $\theta \in \Theta_0$ and write $G = G_\theta$. Since
$p(X) \ge G(T(X))$, it is enough to show $P(G(T) \le u) \le u$. $G$ is
non-increasing and left-continuous, so $\{t : G(t) \le u\}$ is either
$[t^\ast, \infty)$ or $(t^\ast, \infty)$. In the first case the event is
$\{T \ge t^\ast\}$, with probability $G(t^\ast) \le u$. In the second it is
$\{T > t^\ast\}$, with probability $\lim_{t \downarrow t^\ast}G(t) \le u$.
$\square$

**Lemma 3 (randomisation makes a discrete $p$-value exact).** Under a simple
null, let $T$ be discrete and $U \sim \text{Uniform}(0,1)$ independent of $X$.
Then $p_U = P(T > t) + U\,P(T = t)$, evaluated at $t = T(X)$, is exactly
$\text{Uniform}(0,1)$.

*Proof.* Order the atoms $t_1 > t_2 > \cdots$ with probabilities $q_k$, and put
$c_k = \sum_{j<k}q_j$. On $\{T = t_k\}$, $p_U = c_k + Uq_k$ is uniform on
$[c_k, c_k + q_k]$. These intervals tile $[0,1]$, and each is chosen with
probability equal to its length, so the mixture is uniform. $\square$

**Lemma 4 (combining).** If $p_1,\dots,p_k$ are independent and valid, then
Fisher's statistic $F = -2\sum_i \log p_i$ satisfies
$P(F \ge c) \le P(\chi^2_{2k} \ge c)$ for every $c$.

*Proof.* Validity says $p_i$ is stochastically larger than a uniform, so there
is a coupling with $p_i \ge U_i$ for independent uniforms $U_i$. Then
$-2\log p_i \le -2\log U_i$, each $-2\log U_i \sim \chi^2_2$, and summing gives
$F \le \sum_i(-2\log U_i) \sim \chi^2_{2k}$. $\square$

Independence is used twice in Lemma 4, once for the coupling and once for the
chi-square sum. Under arbitrary dependence, Fisher's method can be badly
anti-conservative, and a combination valid under any dependence has to pay
for it. The research tier's e-values are built to combine by averaging with
no such cost.

## Randomisation worked through, and why mid-p fails

Let $X \sim \text{Binomial}(10, p)$ and test $H_0: p = 0.5$ against
$H_1: p > 0.5$ at $\alpha = 0.05$. The upper tails are
$P(X \ge 9) = 11/1024 \approx 0.0107$ and $P(X \ge 8) = 56/1024 \approx 0.0547$.
No nonrandomised region has size $0.05$. Using the core tier's construction,
$k^\ast = 8$ and

$$\gamma = \frac{0.05 - 11/1024}{45/1024} \approx 0.893$$

so the test rejects when $X \ge 9$ and rejects with probability $0.893$ when
$X = 8$. Its size is exactly $0.05$, and its power at $p = 0.7$ is $0.358$. The
best upper-tail nonrandomised test of level $0.05$, which rejects only when
$X \ge 9$,
has power $0.149$ there. Randomisation more than doubles the power at this
alternative. It is the same test as "reject when $p_U \le 0.05$", with $p_U$
the randomised $p$-value of Lemma 3: at $X = 8$, $p_U = 0.0107 + 0.0439\,U$,
which is at most $0.05$ exactly when $U \le 0.893$.

Applied work avoids a coin flip in the final decision, and a common
compromise is the **mid-$p$-value**, $P(T > t) + \tfrac12 P(T = t)$, the
average of $p_U$ over $U$. Under $H_0$ its mean is exactly $\tfrac12$, as for
a uniform, but it is not valid. At $X = 8$ the mid-$p$-value is
$0.0107 + 0.0220 = 0.0327$, and

$$P_{0.5}\big(\text{mid-}p \le 0.0327\big) = P_{0.5}(X \ge 8) = 0.0547 > 0.0327$$

so the rule "reject when mid-$p \le u$" exceeds its nominal size at
$u = 0.0327$. The failure also shows at the conventional level: "reject when
mid-$p \le 0.05$" rejects whenever $X \ge 8$, and its size is $0.0547$.
Mid-$p$ trades the guarantee for less conservatism, which can
be a sensible trade, but it is a trade.

## Unbiased implies similar, and complete implies Neyman structure

Let $\omega$ be the common boundary of $\Theta_0$ and $\Theta_1$: the points
that are limits of sequences in both.

**Lemma 5.** If $\phi$ is unbiased at level $\alpha$ and its power function
$\beta_\phi$ is continuous, then $\beta_\phi(\theta) = \alpha$ for every
$\theta \in \omega$.

*Proof.* A point of $\omega$ is a limit of points in $\Theta_0$, where
$\beta_\phi \le \alpha$, and of points in $\Theta_1$, where
$\beta_\phi \ge \alpha$. Continuity carries both inequalities to the limit.
$\square$

This is why the similar tests are worth studying. If all power functions are
continuous, the unbiased tests are a subclass of the tests similar on
$\omega$. A test that is uniformly most powerful among similar tests, and has
level $\alpha$, is at least as powerful as the similar test $\phi \equiv \alpha$,
so it is unbiased. It is then uniformly most powerful unbiased, because it
wins over a larger class than required.

**Theorem (Neyman structure).** Let $T$ be sufficient for
$\{P_\theta : \theta \in \omega\}$. A test has Neyman structure if
$\mathbb{E}[\phi(X) \mid T] = \alpha$ almost surely for every $\theta \in \omega$.
Neyman structure implies similarity, and if $T$ is boundedly complete on
$\omega$, every similar test has Neyman structure.

*Proof.* The first claim follows by taking expectations. For the second, the
function $g(T) = \mathbb{E}[\phi(X) \mid T] - \alpha$ does not depend on
$\theta$, because $T$ is sufficient, and it is bounded, because
$0 \le \phi \le 1$. Similarity says $\mathbb{E}_\theta\,g(T) = 0$ for every
$\theta \in \omega$, and bounded completeness forces $g(T) = 0$ almost surely.
$\square$

The payoff is that the search for a best similar test splits into separate
problems, one for each value of $T$, in which the nuisance parameter has
disappeared. The standard instance compares two Poisson rates. Let
$X \sim \text{Poisson}(\lambda_1)$ and $Y \sim \text{Poisson}(\lambda_2)$ be
independent, and test $H_0: \lambda_1 \le \lambda_2$. On the boundary
$\lambda_1 = \lambda_2 = \lambda$, the total $S = X + Y$ is sufficient and
complete, and given $S = s$, $X \sim \text{Binomial}(s, 1/2)$. Every similar
test is therefore a conditional binomial test. With $X = 12$ and $Y = 3$ in two
cohorts of equal size, the conditional $p$-value is

$$P(X \ge 12 \mid S = 15) = \frac{\binom{15}{12} + \binom{15}{13} + \binom{15}{14} + \binom{15}{15}}{2^{15}} = \frac{576}{32768} \approx 0.0176$$

Conditioning on the total was Fisher's instinct, and Neyman structure is its
justification. Applying the one-parameter theory of
[optimal tests](/book/19-optimal-tests) to the conditional binomial problem
gives a test that is uniformly most powerful unbiased (Lehmann and Romano,
chapter 4), and the chapter
[counts and categories](/book/20-counts-and-categories) meets the same device
as Fisher's exact test.

## Invariance: the t test as the answer to a symmetry

Let $X_1,\dots,X_n$ be i.i.d. $N(\mu,\sigma^2)$ and test $H_0: \mu \le 0$
against $H_1: \mu > 0$. By sufficiency, reduce to $(\bar X, S)$. The group of
rescalings $x \mapsto cx$, $c > 0$, acts by $(\bar x, s) \mapsto (c\bar x, cs)$
on the data and $(\mu,\sigma) \mapsto (c\mu, c\sigma)$ on the parameter. It
maps $\{\mu \le 0\}$ to itself and $\{\mu > 0\}$ to itself, so a change of
measurement units leaves the problem unchanged. An invariant test should give
the same answer in centimetres and in inches.

**The maximal invariant.** $M(\bar x, s) = \bar x/s$ is invariant, since
$c\bar x/(cs) = \bar x/s$. It is maximal: if $\bar x/s = \bar x'/s'$, then
$c = s'/s$ maps $(\bar x, s)$ to $(\bar x', s')$. Every invariant test is
therefore a function of $\bar x/s$, equivalently of $T = \sqrt n\,\bar x/s$.

**The reduced problem.** The distribution of a maximal invariant depends on the
parameter only through the parameter's own maximal invariant, here
$\mu/\sigma$. Concretely, $T$ has a noncentral $t$ distribution with
noncentrality $\sqrt n\,\mu/\sigma$. The two-parameter composite problem has
become a one-parameter problem about $\lambda = \sqrt n\,\mu/\sigma$, with
$H_0: \lambda \le 0$. The noncentral $t$ family has monotone likelihood ratio in
$\lambda$, so by the Karlin-Rubin theorem of [optimal tests](/book/19-optimal-tests)
the best invariant test rejects for large $T$. The one-sided $t$ test is the
uniformly most powerful invariant test.

**What invariance costs.** Restricting to invariant tests could in principle
throw away a better non-invariant test. The Hunt-Stein theorem says it does
not in the worst case: when the group is amenable, as the scale and
translation groups are, the best invariant test is maximin among all level-$\alpha$
tests. For groups that are not amenable, such as the full linear group
acting on multivariate data, the conclusion can fail. Lehmann and Romano,
chapter 8, give the theorem and discuss where it breaks down.

## No useful test of a mean is uniformly valid: Bahadur and Savage

The $t$ test is justified for non-normal data by the central limit theorem.
That justification is pointwise: for each fixed distribution, the size
tends to $\alpha$. The following theorem shows it cannot be uniform.

**Theorem (Bahadur and Savage, 1956).** Let $\mathcal{F}$ be the distributions
on $\mathbb{R}$ with finite variance, and test $H_0: \mathbb{E}_F X = 0$
against $H_1: \mathbb{E}_F X \ne 0$ from $n$ i.i.d. observations. For any test
$\phi$ and any $F$ in $H_1$,

$$\mathbb{E}_F\,\phi \le \sup_{G \in H_0}\mathbb{E}_G\,\phi$$

so no test has power above its size anywhere.

*Proof.* Let $F$ have mean $\mu_1 \ne 0$. For $\varepsilon \in (0,1)$, choose
$y$ with $(1-\varepsilon)\mu_1 + \varepsilon y = 0$ and put
$G_\varepsilon = (1-\varepsilon)F + \varepsilon\delta_y$. It has mean zero and
finite variance, so $G_\varepsilon \in H_0$. Generate a sample from
$G_\varepsilon$ by drawing from $F$ and replacing each point by $y$
independently with probability $\varepsilon$. The two samples differ only if
some replacement happens, so the total variation distance between $F^n$ and
$G_\varepsilon^n$ is at most $1 - (1-\varepsilon)^n \le n\varepsilon$. Since
$0 \le \phi \le 1$, $\mathbb{E}_F\phi \le \mathbb{E}_{G_\varepsilon}\phi + n\varepsilon$.
Let $\varepsilon \to 0$. $\square$

**The theorem in numbers.** Take $F = N(0.5, 1)$, $n = 50$, and
$\varepsilon = 0.001$, so $y = -499.5$. Then $G_\varepsilon$ is a null
distribution, with mean exactly 0 and variance about $251$. With probability
$0.999^{50} \approx 0.951$ a sample of 50 from $G_\varepsilon$ contains no
draw at $y$ and looks like a sample from $N(0.5,1)$. In 200,000 simulated
samples from $G_\varepsilon$, the two-sided $5\%$ $t$ test rejected $88.9\%$ of
the time, close to its power of $93.4\%$ at $F$. Over the class of
finite-variance distributions, the size of the $t$ test is essentially 1.

The same argument shows that no confidence interval for a mean can have
guaranteed coverage over $\mathcal{F}$ and bounded length. Uniform validity
needs a restriction on the class. Bounded support is one, and exact tests and
confidence sequences exist under it, a thread the research tier picks up. A
uniform bound on a standardised higher moment, such as
$\mathbb{E}|X-\mu|^{2+\eta}/\sigma^{2+\eta}$ for some $\eta > 0$, is another, and
under it the $t$ test is uniformly asymptotically valid (Romano, 2004).

## Fisher against Neyman, in three calculations

**Cox's two instruments.** A fair coin decides whether a measurement is made
with a precise instrument, $X \sim N(\theta, 1)$, or an imprecise one,
$X \sim N(\theta, 10^2)$, and you know which was used. Test $H_0: \theta = 0$
against $H_1: \theta = 5$ at level $0.05$. The Neyman-Pearson most powerful
test thresholds the likelihood ratio at one common constant across both
instruments. Solving for the constant that gives overall size $0.05$ yields
conditional sizes of $0.0046$ on the precise instrument and $0.0954$ on the
imprecise one, with overall power $0.601$. The test with size $0.05$ on each
instrument separately has overall power $0.563$.

The unconditional test is more powerful on average, and it tells a scientist
who used the imprecise instrument that her false-alarm rate is $5\%$ when,
for the measurement she actually made, it is $9.5\%$. The split also depends
on the alternative. Against $\theta = 1$, the most powerful test puts almost
all of its size on the precise instrument, with conditional sizes $0.100$ and
$0.000$. Fisher's position, and Cox's, is that the relevant reference set is
the instrument used, because which instrument was chosen carries no
information about $\theta$. This is the conditionality principle, and it is
the sharpest form of the disagreement: a decision rule optimised over the
whole experiment can be irrelevant to the experiment that happened.

**What a $p$-value of $0.05$ is worth as evidence.** Under a precise null, $P$
is uniform. Suppose alternatives make $P$ stochastically smaller, and model
its density under $H_1$ by the $\text{Beta}(\xi,1)$ family $\xi p^{\xi-1}$ for
$0 < \xi < 1$. The
Bayes factor for $H_0$ is $1/(\xi p^{\xi-1})$. Maximising $\xi p^{\xi-1}$ over
$\xi$ sets the derivative of $\log\xi + (\xi-1)\log p$ to zero, which gives
$\xi = -1/\log p$. That value lies in $(0,1)$ when $p < 1/e$, and it gives

$$B_{01}(p) \ \ge\ -e\,p\log p$$

This is the calibration of Sellke, Bayarri, and Berger (2001). It is the
minimum over the $\text{Beta}(\xi,1)$ family, and they extend it to a broader
class of alternatives defined by a hazard-rate condition. It is not a
bound over all decreasing densities: the density $1/p_0$ on $[0,p_0]$ has
Bayes factor $p_0$ at $p = p_0$, which is smaller. At $p = 0.05$ the bound is
$0.407$, so with even prior odds the posterior probability of $H_0$ is at
least $0.29$ for any alternative in the family. At
$p = 0.005$ the bound is $0.072$ and the probability is at least $0.067$.
This calculation is the core of the proposal by Benjamin and coauthors (2018)
to move the default threshold for claims of discovery to $0.005$.

**Lindley's paradox.** Hold $z = 1.96$ fixed, so $p = 0.05$ two-sided, with
$\bar X \sim N(\theta, 1/n)$, $H_0: \theta = 0$, and $\theta \sim N(0,1)$
under $H_1$. The marginal of $\bar X$ is $N(0, 1/n)$ under $H_0$ and
$N(0, 1 + 1/n)$ under $H_1$, and their ratio at $\bar x = z/\sqrt n$ is

$$B_{01} = \sqrt{1+n}\,\exp\left(-\frac{z^2}{2}\cdot\frac{n}{1+n}\right)$$

It equals $0.58$ at $n = 10$, $1.50$ at $n = 100$, $4.64$ at $n = 1{,}000$, and
$46$ at $n = 100{,}000$, so with even prior odds the posterior probability of
$H_0$ rises from $0.37$ to $0.98$. The same $p$-value that rejects at every
sample size favours the null ever more strongly as $n$ grows. A fixed $\alpha$
across sample sizes is the source. As $n$ grows, a $p$-value of $0.05$
corresponds to an ever smaller estimated effect, and a precise null predicts
a small effect better than a diffuse alternative does. The Neyman-Pearson
repair is to let $\alpha$ fall with $n$, balancing it against $\beta$. The
Fisherian repair is to stop reading $p$ as evidence without the sample size
beside it.

## Further reading

- [Lehmann and Romano, Testing Statistical Hypotheses](https://link.springer.com/book/10.1007/978-3-030-70578-7).
  Chapter 3 treats randomised tests and $p$-values, chapter 4 unbiasedness
  and Neyman structure, chapter 6 invariance, and chapter 8 the Hunt-Stein
  theorem, all at the level of this page.
- [Bahadur and Savage (1956)](https://doi.org/10.1214/aoms/1177728077). The
  original nonexistence theorem, for tests and for confidence intervals, in a
  short paper whose argument is the one given above.
- [Cox (1958)](https://doi.org/10.1214/aoms/1177706618). The two-instrument
  example and the case for conditioning on ancillary information, set out by
  the statistician who made it famous.
- [Benjamin and coauthors (2018), Redefine statistical significance](https://doi.org/10.1038/s41562-017-0189-z).
  The proposal to use $0.005$ for claims of discovery, resting on the Bayes factor
  bounds derived in the last section.
- [Wasserman, CMU 36-705 notes](https://www.stat.cmu.edu/~larry/=stat705/).
  Graduate lecture notes on testing, including $p$-values, the likelihood
  ratio test, and the nonparametric limits of testing.
