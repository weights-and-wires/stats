---
tier: postgrad
minutes: 30
sources:
  - title: "Lehmann and Romano, Testing Statistical Hypotheses, 4th edition, chapters 3, 4, 6, 8, and 12"
    url: "https://link.springer.com/book/10.1007/978-3-030-70578-7"
  - title: "Keener, Theoretical Statistics: Topics for a Core Course, chapters 12, 13, and 17"
    url: "https://link.springer.com/book/10.1007/978-0-387-93839-4"
  - title: "Fithian, Berkeley Stat 210A Theoretical Statistics, lecture notes on Neyman-Pearson, UMP, and UMPU tests"
    url: "https://www.stat.berkeley.edu/~wfithian/courses/stat210a/"
  - title: "van der Vaart, Asymptotic Statistics, chapters 15 and 16"
    url: "https://www.cambridge.org/core/books/asymptotic-statistics/A3C7DAD3F7E66A1FA60E9C8FE132EE1D"
  - title: "Chernoff (1954), On the distribution of the likelihood ratio"
    url: "https://doi.org/10.1214/aoms/1177728725"
  - title: "Liu and Shao (2004), Asymptotics for the likelihood ratio test in a two-component normal mixture model"
    url: "https://doi.org/10.1016/S0378-3758(03)00138-1"
---

## The Neyman-Pearson lemma, all three parts

The core tier stated existence and essential uniqueness of the most powerful
test and proved neither. Here is the full statement with proofs. Let $P_0$
and $P_1$ be probability measures on $(\mathcal X, \mathcal A)$. Both are
dominated by $\mu = P_0 + P_1$, so densities $p_j = dP_j/d\mu$ exist without
any assumption. A test is a measurable $\phi: \mathcal X \to [0,1]$, read as
the probability of rejecting at $x$, and $\mathbb E_j[\phi] = \int \phi\, p_j\, d\mu$.

**Theorem (Neyman-Pearson).** Fix $\alpha \in (0,1)$.

1. *Existence.* There are $k \in [0,\infty)$ and $\gamma \in [0,1]$ such that
   the test $\phi^* = \mathbf 1\{p_1 > kp_0\} + \gamma\,\mathbf 1\{p_1 = kp_0\}$
   has $\mathbb E_0[\phi^*] = \alpha$.
2. *Sufficiency.* Any test that equals 1 on $\{p_1 > kp_0\}$, equals 0 on
   $\{p_1 < kp_0\}$, and has $\mathbb E_0[\phi] = \alpha$ is most powerful at
   level $\alpha$.
3. *Necessity.* If $\phi'$ is most powerful at level $\alpha$, then
   $\phi' = \phi^*$ $\mu$-almost everywhere on $\{p_1 \neq kp_0\}$, and
   $\mathbb E_0[\phi'] = \alpha$ whenever $k > 0$.

*Proof of existence.* Put $\Lambda = p_1/p_0$, with $\Lambda = \infty$ where
$p_0 = 0$. Under $P_0$, $\Lambda$ is finite almost surely. The function
$G(t) = P_0(\Lambda > t)$ is non-increasing and right-continuous, with
$G(t) \to 0$ as $t \to \infty$ and $G(0^-) = P_0(\Lambda \ge 0) = 1$. So there
is a $k$ with $G(k) \le \alpha \le G(k^-)$, where
$G(k^-) - G(k) = P_0(\Lambda = k)$. If that atom is zero, take $\gamma = 0$.
Otherwise take $\gamma = (\alpha - G(k))/P_0(\Lambda = k)$, which lies in
$[0,1]$. Then $\mathbb E_0[\phi^*] = G(k) + \gamma P_0(\Lambda = k) = \alpha$.

*Proof of sufficiency.* Let $\phi$ have the stated form and let $\psi$ be any
test with $\mathbb E_0[\psi] \le \alpha$. Pointwise,
$(\phi - \psi)(p_1 - kp_0) \ge 0$: where $p_1 > kp_0$, $\phi = 1 \ge \psi$;
where $p_1 < kp_0$, $\phi = 0 \le \psi$; elsewhere the second factor is zero.
Integrating,

$$\mathbb E_1[\phi] - \mathbb E_1[\psi] \;\ge\; k\bigl(\mathbb E_0[\phi] - \mathbb E_0[\psi]\bigr) = k\bigl(\alpha - \mathbb E_0[\psi]\bigr) \;\ge\; 0$$

*Proof of necessity.* Let $\phi'$ be most powerful at level $\alpha$. The
integrand $(\phi^* - \phi')(p_1 - kp_0)$ is non-negative, and its integral is

$$\bigl(\mathbb E_1[\phi^*] - \mathbb E_1[\phi']\bigr) - k\bigl(\alpha - \mathbb E_0[\phi']\bigr) = 0 - k\bigl(\alpha - \mathbb E_0[\phi']\bigr) \le 0$$

A non-negative function with a non-positive integral is zero $\mu$-almost
everywhere. So $\phi' = \phi^*$ almost everywhere off the boundary set, and
the integral being zero forces $\mathbb E_0[\phi'] = \alpha$ when $k > 0$.

The boundary set is where the tests may differ, and it matters in discrete
models. If several sample points share the value $\Lambda = k$, any
allocation of rejection probability across them with the right total is
equally most powerful. Uniqueness genuinely fails there, and nothing is lost.

**Corollary.** If $\phi^*$ is most powerful at level $\alpha \in (0,1)$, then
$\mathbb E_1[\phi^*] \ge \alpha$, with equality only if $P_0 = P_1$.

*Proof.* The constant test $\phi \equiv \alpha$ has level $\alpha$ and power
$\alpha$, so the most powerful test does at least as well. If the power
equals $\alpha$, the constant test is itself most powerful, so by necessity
it equals $\phi^*$ almost everywhere off $\{p_1 = kp_0\}$. But $\phi^*$ takes
only the values 0 and 1 there, and $\alpha$ is neither. So
$\mu(p_1 \neq kp_0) = 0$, which means $p_1 = kp_0$ almost everywhere.
Integrating both sides gives $k = 1$ and $P_0 = P_1$.

This corollary looks modest, and the next section builds on it.

## Monotone power and Karlin-Rubin, proved

The core tier waved at "a short additional argument" showing the power of a
Karlin-Rubin test is non-decreasing. Here it is, and it is the corollary
above.

Say $\{p_\theta : \theta \in \Theta \subseteq \mathbb R\}$ has a monotone
likelihood ratio in $T$ if for every $\theta < \theta'$ there is a
non-decreasing $h_{\theta,\theta'}$ with
$p_{\theta'}(x)/p_\theta(x) = h_{\theta,\theta'}(T(x))$ on the set where the
two densities are not both zero.

**Lemma.** Under monotone likelihood ratio in $T$, the test
$\phi = \mathbf 1\{T > c\} + \gamma\mathbf 1\{T = c\}$ has a non-decreasing
power function $\beta(\theta) = \mathbb E_\theta[\phi]$.

*Proof.* Fix $\theta < \theta'$ and set $k = h_{\theta,\theta'}(c)$. Because
$h$ is non-decreasing, $h(T) > k$ forces $T > c$, and $h(T) < k$ forces
$T < c$. So $\phi = 1$ on $\{p_{\theta'} > kp_\theta\}$ and $\phi = 0$ on
$\{p_{\theta'} < kp_\theta\}$. By sufficiency, $\phi$ is most powerful for
$\theta$ against $\theta'$ at its own size $\beta(\theta)$. When
$0 < \beta(\theta) < 1$ the corollary gives $\beta(\theta') \ge \beta(\theta)$.
When $\beta(\theta) = 0$ the inequality is immediate, and when
$\beta(\theta) = 1$ the most powerful test at size 1 has power 1.

Because $h$ need not be strictly increasing, the argument uses only the
one-way implications $h(T) > k \Rightarrow T > c$ and
$h(T) < k \Rightarrow T < c$. The events $\{T > c\}$ and $\{h(T) > k\}$ can
differ, and the proof needs $\phi$ to have the Neyman-Pearson form only on the
sets where $h(T) \neq k$.

**Theorem (Karlin-Rubin).** Under monotone likelihood ratio in $T$, the test
$\phi$ above with $\mathbb E_{\theta_0}[\phi] = \alpha$ is uniformly most
powerful at level $\alpha$ for $H_0: \theta \le \theta_0$ against
$H_1: \theta > \theta_0$. It also minimises $\beta(\theta)$ for every
$\theta < \theta_0$ among tests with $\mathbb E_{\theta_0}[\psi] = \alpha$.

*Proof.* Level: $\beta(\theta) \le \beta(\theta_0) = \alpha$ on the null by
the lemma. Power: any level-$\alpha$ test $\psi$ for the composite null has
$\mathbb E_{\theta_0}[\psi] \le \alpha$, and for each $\theta_1 > \theta_0$,
$\phi$ has the Neyman-Pearson form for $(\theta_0,\theta_1)$, so
$\beta_\phi(\theta_1) \ge \beta_\psi(\theta_1)$. For the last claim apply the
lemma's argument to $1 - \phi$, which has the Neyman-Pearson form for testing
$\theta_0$ against $\theta < \theta_0$ at size $1-\alpha$.

The last claim says the price of a one-sided test is paid in full on the
wrong side: it has the smallest possible rejection probability there. That
is the school tier's power of 0.004 at a mean of 98 kilograms, restated as
a theorem.

## Two-sided problems and the generalised lemma

The core tier said the uniformly most powerful unbiased test is pinned down by
$\beta'(\theta_0) = 0$. The machinery that turns that condition into a test
is the Neyman-Pearson lemma with several constraints.

**Generalised Neyman-Pearson lemma.** Let $f_1,\dots,f_{m+1}$ be
$\mu$-integrable. Suppose $\phi^*$ equals 1 where
$f_{m+1} > \sum_{i=1}^m k_if_i$, equals 0 where $f_{m+1} < \sum_i k_if_i$, and
satisfies $\int\phi^* f_i\,d\mu = c_i$ for $i = 1,\dots,m$. Then $\phi^*$
maximises $\int\phi f_{m+1}\,d\mu$ over all tests satisfying the same $m$
equality constraints.

*Proof.* Pointwise $(\phi^* - \phi)(f_{m+1} - \sum_i k_if_i) \ge 0$ by the
same case split as before. Integrate, and the constraint terms cancel
because both tests satisfy them exactly. No sign condition on the $k_i$ is
needed, because the constraints are equalities.

**Application.** Take a one-parameter exponential family
$p_\theta(x) = h(x)\exp\{\theta T(x) - A(\theta)\}$ with $\theta_0$ interior
to the natural parameter space. Power functions are differentiable under the
integral sign there, with

$$\beta'(\theta) = \mathbb E_\theta\bigl[\phi(X)\,(T(X) - A'(\theta))\bigr]$$

An unbiased test has $\beta \ge \alpha$ on the alternative and
$\beta(\theta_0) \le \alpha$, so by continuity $\beta(\theta_0) = \alpha$ and
$\theta_0$ is a minimum, giving $\beta'(\theta_0) = 0$. With
$A'(\theta_0) = \mathbb E_{\theta_0}[T]$, the two conditions read

$$\mathbb E_{\theta_0}[\phi] = \alpha, \qquad \mathbb E_{\theta_0}[\phi\,T] = \alpha\,\mathbb E_{\theta_0}[T]$$

The generalised lemma gives sufficiency only, so the construction runs from
the region to the lemma. First pick $c_1 < c_2$, with randomisation at the
endpoints in the discrete case, so that the test rejecting on
$\{T < c_1\} \cup \{T > c_2\}$ meets both constraints. Such cutoffs exist
(Lehmann and Romano, chapter 4), and they do not involve any alternative. Then
fix $\theta_1 \ne \theta_0$ and let $k_1' + k_2't$ be the chord of the convex
function $e^{(\theta_1-\theta_0)t}$ through $t = c_1$ and $t = c_2$. A convex
function lies above its chord outside $[c_1, c_2]$ and below it inside, so
the region is exactly $\{e^{(\theta_1-\theta_0)T} > k_1' + k_2'T\}$. That is
$\{p_{\theta_1} > (k_1 + k_2T)p_{\theta_0}\}$ for suitable $k_1, k_2$, and the
generalised lemma says the test maximises $\mathbb E_{\theta_1}[\phi]$ among
tests meeting the constraints. The same cutoffs work for every
$\theta_1 \ne \theta_0$. Every unbiased test meets them, and this
test is itself unbiased because the constant test $\phi \equiv \alpha$ meets
them too, so its power is at least $\alpha$ everywhere. The test is therefore
uniformly most powerful unbiased.

**A worked case where equal tails are wrong.** Let $X_1,\dots,X_{10}$ be i.i.d.
$N(0,\sigma^2)$ and test $\sigma^2 = \sigma_0^2$ against $\sigma^2 \ne \sigma_0^2$.
The statistic $T = \sum X_i^2/\sigma_0^2$ is $\chi^2_{10}$ under $H_0$. Write
$f_n$ and $F_n$ for the $\chi^2_n$ density and distribution function. A direct
calculation from the density gives the identity $t f_n(t) = n f_{n+2}(t)$.
The second constraint then becomes a statement about $\chi^2_{12}$:

$$F_{10}(c_2) - F_{10}(c_1) = 1-\alpha, \qquad F_{12}(c_2) - F_{12}(c_1) = 1-\alpha$$

Equivalently, $c_1^{5}e^{-c_1/2} = c_2^{5}e^{-c_2/2}$: the density of $T$
times $T$ is equal at the two cutoffs. Solving numerically at
$\alpha = 0.05$ gives $c_1 = 3.516$ and $c_2 = 21.729$. The equal-tailed
cutoffs are $3.247$ and $20.483$. The equal-tailed test is biased. With
$\sigma^2 = 0.95\,\sigma_0^2$, the power is $0.0477$, which is below $0.05$.
The unbiased test rejects with probability $0.0514$ there. The two tests
share a size and differ in shape, and only one of them never favours the
null when the null is false.

## Invariance and the t test

The core tier named invariance as a second route to optimality without an
example. The one-sided $t$ test is the standard one. Let $X_1,\dots,X_n$ be
i.i.d. $N(\mu,\sigma^2)$ with both unknown, and test $H_0: \mu \le 0$ against
$H_1: \mu > 0$. No uniformly most powerful test exists, because the best
test against a particular $(\mu_1,\sigma_1)$ depends on $\sigma_1$.

The problem is unchanged by scaling, $x \mapsto cx$ for $c > 0$. The scaling
maps the model to itself, sends $(\mu,\sigma)$ to $(c\mu, c\sigma)$, and keeps
both hypotheses. A test is invariant if $\phi(cx) = \phi(x)$ for all $c > 0$.
Every invariant test is a function of a maximal invariant. After reducing by
sufficiency to $(\bar X, S)$, the ratio $t = \sqrt n\,\bar X/S$ is maximal
invariant, and its law is noncentral $t_{n-1}$ with noncentrality
$\delta = \sqrt n\,\mu/\sigma$. The reduced problem has a one-dimensional
parameter $\delta$ and the hypotheses $\delta \le 0$ and $\delta > 0$.

The noncentral $t$ family has a monotone likelihood ratio in $t$. Karlin-Rubin
then applies to the reduced problem, and the one-sided $t$ test is uniformly
most powerful among scale-invariant tests. The same test is also uniformly
most powerful unbiased, by the multiparameter version of the construction
above, which conditions on the sufficient statistic for the nuisance
parameter.

Invariance is a restriction, not a proof of good behaviour. The Hunt-Stein
theorem says that when the group is amenable, a uniformly most powerful
invariant test is also maximin, so nothing is lost in worst-case power by
restricting to invariant tests. Amenability is a real condition. Lehmann and
Romano's chapter 8, on the minimax principle, gives an example, due to
Stein, with a group that is not amenable, where a non-invariant test beats
every invariant one in the maximin sense.

## Wilks' theorem with nuisance parameters, proved

The undergraduate tier derived Wilks' theorem for one parameter. With a
nuisance parameter, the degrees of freedom come from a projection, and seeing
it explains every boundary and non-identifiability failure below.

Write $\theta = (\psi, \eta)$ with $\psi \in \mathbb R^r$ under test and
$\eta \in \mathbb R^{d-r}$ free, and test $H_0: \psi = \psi_0$. Assume i.i.d.
data, a true value $\theta_0 = (\psi_0,\eta_0)$ interior to $\Theta$, three
continuous derivatives of the log-density with the third dominated by an
integrable function near $\theta_0$, consistent maximum likelihood estimates
under both the full and the restricted model, and a positive definite
information matrix $I$, partitioned into blocks $I_{\psi\psi}$, $I_{\psi\eta}$,
$I_{\eta\eta}$.

Let $\Delta_n = n^{-1/2}\nabla\ell(\theta_0)$, which converges in distribution
to $N(0,I)$ by the central limit theorem. The standard expansions give

$$2\bigl[\ell(\hat\theta) - \ell(\theta_0)\bigr] = \Delta_n^\top I^{-1}\Delta_n + o_p(1), \qquad 2\bigl[\ell(\tilde\theta) - \ell(\theta_0)\bigr] = \Delta_{n,\eta}^\top I_{\eta\eta}^{-1}\Delta_{n,\eta} + o_p(1)$$

where $\hat\theta$ is the unrestricted estimate, $\tilde\theta = (\psi_0,\tilde\eta)$
is the restricted one, and $\Delta_{n,\eta}$ is the $\eta$ block of the score.
The second expansion is the first applied to the model with $\psi$ fixed.
Subtracting,

$$-2\log\lambda = \Delta_n^\top\bigl(I^{-1} - P\bigr)\Delta_n + o_p(1), \qquad P = \begin{bmatrix} 0 & 0 \\ 0 & I_{\eta\eta}^{-1}\end{bmatrix}$$

Put $Z = I^{-1/2}\Delta$ with $\Delta \sim N(0,I)$, so $Z \sim N(0, \mathrm{Id}_d)$.
The limit is $Z^\top A Z$ with $A = \mathrm{Id}_d - B$ and $B = I^{1/2}PI^{1/2}$.
Next, $PIP = P$ by direct multiplication, since the only non-zero block is
$I_{\eta\eta}^{-1}I_{\eta\eta}I_{\eta\eta}^{-1}$. So
$B^2 = I^{1/2}PIPI^{1/2} = B$, and $B$ is a symmetric projection with rank
$\operatorname{tr}(B) = \operatorname{tr}(PI) = d - r$. Then $A$ is a
projection of rank $r$, and a quadratic form in a standard normal vector with
a rank-$r$ projection is $\chi^2_r$. That proves
$-2\log\lambda \xrightarrow{d} \chi^2_r$.

**Local power.** Under the local alternatives $\theta_n = \theta_0 + h/\sqrt n$,
Le Cam's third lemma shifts the score limit to $N(Ih, I)$. The same quadratic
form then converges to a noncentral $\chi^2_r$ with noncentrality
$h_\psi^\top\bigl(I_{\psi\psi} - I_{\psi\eta}I_{\eta\eta}^{-1}I_{\eta\psi}\bigr)h_\psi$.
The matrix in the middle is the efficient information for $\psi$: the
information left after the nuisance parameter has taken its share. At
$r = 1$ and $\alpha = 0.05$, power 0.80 needs noncentrality 7.85, the square
of $1.96 + 0.84$. The Wald and score statistics have the same local limit, so
the trio cannot be separated at the $n^{-1/2}$ scale. They separate at fixed
alternatives, through their large-deviation rates, and at second order. The
likelihood ratio statistic has the useful second-order property that its null
mean is $r(1 + b/n) + O(n^{-2})$, and dividing by $1 + \hat b/n$, the Bartlett
correction, improves the chi-square approximation's error from order $n^{-1}$
to order $n^{-2}$.

## Counterexamples, condition by condition

The core tier gave the boundary case, the Cauchy family, and the Hauck-Donner
effect in words. Here each one is concrete, along with two more.

**Hauck-Donner, computed.** Take $X \sim \text{Bin}(50, p)$ and test $p = 0.5$
using the logit parameter $\eta = \log\{p/(1-p)\}$, as logistic-regression
software does. The Wald statistic is
$W = n\hat p(1-\hat p)\,\hat\eta^{\,2}$. Against it, the likelihood ratio and
score statistics for the same hypothesis are shown in the following table.

| $x$ | 30 | 35 | 40 | 45 | 48 | 49 |
|---|---|---|---|---|---|---|
| Wald | 1.97 | 7.54 | 15.37 | 21.73 | 19.39 | 14.84 |
| Likelihood ratio | 2.01 | 8.23 | 19.27 | 36.81 | 52.52 | 59.51 |
| Score | 2.00 | 8.00 | 18.00 | 32.00 | 42.32 | 46.08 |

The Wald statistic peaks at $x = 46$, where it is 21.95, and then falls,
because $\hat p(1-\hat p) \to 0$ faster than $\hat\eta^{\,2} \to \infty$. At
$x = 50$ it is not defined, and software that reports a tiny statistic there
fails to reject the strongest possible evidence. More evidence against the
null produces a smaller statistic. At $\alpha = 0.05$ the table alone does not
show a power loss, since $W > 3.84$ for every $x$ from 33 to 49. At a small
level the loss is plain. With the cutoff 19.5, about $\alpha = 10^{-5}$, the
upper rejection set is $x = 43,\dots,47$, and the power falls from 0.77 at
$p = 0.9$ to 0.46 at $p = 0.95$ and 0.01 at $p = 0.99$.

**No interior point.** The undergraduate tier's constrained normal mean gave
an equal mixture of $\chi^2_0$ and $\chi^2_1$. Chernoff (1954) found the
general rule: when the parameter spaces near $\theta_0$ look like cones, the
limit is the law of the squared distance from a $N(0, I^{-1})$ vector to the
null cone minus its squared distance to the full cone, both measured in the
$I$ metric. The
projection proof above is the special case in which both cones are linear
subspaces. For a $d$-dimensional parameter with a null at a vertex of an
orthant, the limit is a mixture of $\chi^2_0,\dots,\chi^2_d$ with binomial
weights when $I$ is diagonal.

**Non-identifiability under the null.** Test $N(0,1)$ against the mixture
$(1-\pi)N(0,1) + \pi N(\nu,1)$ with $\pi \in [0,1]$ and $\nu$ free. Under
$H_0: \pi = 0$, the parameter $\nu$ has no meaning, so the information matrix
is singular and the expansion has no fixed point to expand about. The
statistic becomes a supremum over $\nu$ of the squared positive part of a
Gaussian process, and with $\nu$ unrestricted it grows without bound, at the
slow rate of $\log\log n$. Hartigan conjectured the rate, Bickel and Chernoff
established it, and
[Liu and Shao (2004)](<https://doi.org/10.1016/S0378-3758(03)00138-1>) showed
that the statistic minus $\log\log n$ has a Gumbel-type limit. No chi-square
limit exists at all. Restricting $\nu$ to a
compact set gives a finite limit, but that limit depends on the set.

**No monotone likelihood ratio.** The undergraduate tier showed that the most
powerful Cauchy region against $\theta_1 = 1$ is an interval around 1.618 and
against $\theta_1 = 2$ an interval around 2.414. By necessity in the
Neyman-Pearson lemma, any uniformly most powerful test would have to agree
with both almost everywhere, which is impossible. This is the lemma's
uniqueness clause doing the work: it turns "the best regions differ" into
"no best test exists". The usual fallback is the locally most powerful test,
which maximises $\beta'(\theta_0)$ among level-$\alpha$ tests. By the same
Neyman-Pearson argument applied to the derivative of the power, it rejects for
large values of the score at $\theta_0$. For one Cauchy observation and
$\theta_0 = 0$ the score is $2x/(1+x^2)$, which is largest at $x = 1$ and tends
to zero in both tails. So even the locally best test rejects on a bounded
interval, around 1, and ignores very large observations.

**Equal tails are not unbiased.** The variance example above is the standard
counterexample. The equal-tailed rule meets every textbook recipe for a
two-sided test and has power below $\alpha$ at $\sigma^2 = 0.95\,\sigma_0^2$.

## Further reading

- Lehmann and Romano, [Testing Statistical Hypotheses](https://link.springer.com/book/10.1007/978-3-030-70578-7),
  chapters 3, 4, 6, and 8. The reference treatment of the Neyman-Pearson
  lemma, UMPU tests in exponential families, invariance, and, in chapter 8,
  the Hunt-Stein theorem and its limits.
- Keener, [Theoretical Statistics](https://link.springer.com/book/10.1007/978-0-387-93839-4),
  chapters 12, 13, and 17. Shorter proofs than Lehmann and Romano, with the
  large-sample theory of likelihood ratio tests in the same notation.
- Fithian's [Berkeley Stat 210A notes](https://www.stat.berkeley.edu/~wfithian/courses/stat210a/),
  lectures on the Neyman-Pearson lemma, UMP tests, and UMPU tests with
  nuisance parameters, following Keener's order.
- van der Vaart, [Asymptotic Statistics](https://www.cambridge.org/core/books/asymptotic-statistics/A3C7DAD3F7E66A1FA60E9C8FE132EE1D),
  chapters 15 and 16. Asymptotically most powerful tests, local power through
  contiguity, and likelihood ratio tests with cone-shaped parameter spaces.
- Chernoff, [On the distribution of the likelihood ratio](https://doi.org/10.1214/aoms/1177728725)
  (1954). The original boundary result, and still the cleanest statement of
  why the limit depends on the local shape of the hypotheses.
