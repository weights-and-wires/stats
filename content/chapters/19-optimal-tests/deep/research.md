---
tier: research
minutes: 26
sources:
  - title: "Donoho and Jin (2004), Higher criticism for detecting sparse heterogeneous mixtures"
    url: "https://arxiv.org/abs/math/0410072"
  - title: "Kunisky, Wein, and Bandeira (2019), Notes on computational hardness of hypothesis testing: predictions using the low-degree likelihood ratio"
    url: "https://arxiv.org/abs/1907.11636"
  - title: "Wasserman, Ramdas, and Balakrishnan (2020), Universal inference"
    url: "https://arxiv.org/abs/1912.11436"
  - title: "Ramdas, Grünwald, Vovk, and Shafer (2023), Game-theoretic statistics and safe anytime-valid inference"
    url: "https://arxiv.org/abs/2210.01948"
  - title: "Dong, Roth, and Su (2022), Gaussian differential privacy"
    url: "https://arxiv.org/abs/1905.02383"
  - title: "Ren and colleagues (2019), Likelihood ratios for out-of-distribution detection"
    url: "https://arxiv.org/abs/1906.02845"
  - title: "Li, Ruan, Wang, Long, and Su (2024), A statistical framework of watermarks for large language models"
    url: "https://arxiv.org/abs/2404.01245"
---

## The second-moment method, worked on sparse detection

The core tier said minimax lower bounds reduce detection to a two-point or
mixture testing problem and bound a divergence. This section carries out one
such argument in full, because the same three steps recur in almost every
detection-boundary paper.

**The problem.** Observe $X \sim N(\theta, \mathrm{Id}_d)$. Under $H_0$,
$\theta = 0$. Under $H_1$, $\theta$ has exactly $s$ non-zero coordinates, each
equal to $\pm\rho$. The question is how large $\rho$ must be, as a function
of $d$ and $s$, for some test to have small total error.

**Step 1: replace the composite alternative by a mixture.** Put a prior $\pi$
on the alternative: the support $S$ uniform over $s$-subsets and the signs
$\varepsilon_j$ independent and uniform on $\{-1,+1\}$. Write
$\bar P = \int P_\theta\,d\pi(\theta)$. For any test $\phi$,

$$\mathbb E_0[\phi] + \sup_{\theta \in H_1}\mathbb E_\theta[1-\phi] \;\ge\; \mathbb E_0[\phi] + \bar{\mathbb E}[1-\phi] \;\ge\; 1 - \mathrm{TV}(P_0, \bar P)$$

The second inequality is Le Cam's: the Neyman-Pearson lemma applied to the
simple pair $(P_0, \bar P)$ with equal weights gives the minimum total error
exactly as $1 - \mathrm{TV}$.

**Step 2: bound total variation by the chi-square divergence.** Cauchy-Schwarz
gives $\mathrm{TV}(P_0,\bar P) \le \tfrac12\sqrt{\chi^2(\bar P\,\|\,P_0)}$, and
the chi-square divergence of a mixture has a closed form through the
Ingster-Suslina identity. For Gaussian shifts,
$\int (dP_\theta/dP_0)(dP_{\theta'}/dP_0)\,dP_0 = e^{\langle\theta,\theta'\rangle}$,
so

$$1 + \chi^2(\bar P\,\|\,P_0) = \mathbb E_{\theta,\theta' \sim \pi}\bigl[e^{\langle\theta,\theta'\rangle}\bigr]$$

with $\theta, \theta'$ independent draws from the prior.

**Step 3: compute the overlap.** Here
$\langle\theta,\theta'\rangle = \rho^2\sum_{j \in S\cap S'}\varepsilon_j\varepsilon'_j$.
Averaging over the signs first gives $\cosh(\rho^2)^{H}$ with
$H = |S \cap S'|$, which is hypergeometric. Hoeffding's comparison of
sampling with and without replacement bounds the moment generating function
of $H$ by that of $\text{Bin}(s, s/d)$:

$$1 + \chi^2 \;\le\; \Bigl(1 + \frac sd\bigl(\cosh\rho^2 - 1\bigr)\Bigr)^s \;\le\; \exp\Bigl(\frac{s^2}{d}\bigl(\cosh\rho^2 - 1\bigr)\Bigr)$$

So if $(s^2/d)(\cosh\rho^2 - 1) \to 0$, every test has total error tending to
1. Two regimes follow.

- *Dense, $s \gg \sqrt d$.* The bound forces $\rho$ small, and
  $\cosh\rho^2 - 1 \approx \rho^4/2$, so detection is impossible when
  $s\rho^2 \ll \sqrt d$. The test $\sum_j (X_j^2 - 1)$ has null standard
  deviation $\sqrt{2d}$ and alternative mean $s\rho^2$, so it succeeds when
  $s\rho^2 \gg \sqrt d$. The boundary is $s\rho^2 \asymp \sqrt d$, sharp up to
  constants.
- *Sparse, $s = d^{1-b}$ with $b \in (1/2,1)$.* Here
  $\cosh\rho^2 - 1 \approx e^{\rho^2}/2$, and the bound gives impossibility
  for $\rho^2 < (2b-1)\log d$ up to lower-order terms. In the notation
  $\rho = \sqrt{2r\log d}$ this is $r < b - \tfrac12$, which matches the sharp
  Ingster-Donoho-Jin boundary exactly for $b \le 3/4$. Their model has
  positive signals rather than random signs, but in this regime the boundary
  is the same. For $b > 3/4$ the plain second moment is loose. The overlap is
  not the problem, since $H$ has mean $s^2/d \to 0$ and the bound is carried by
  the event $H = 1$. The problem is the data: under $P_0$, the second moment
  $\mathbb E_0[L^2]$ is carried by observations near $2\rho$, far above
  $\sqrt{2\log d}$, values the alternative almost never produces. The sharp
  constant there, $r = (1-\sqrt{1-b})^2$, needs the second moment of a
  likelihood ratio truncated to the event $\max_j X_j \le \sqrt{2\log d}$,
  which is Ingster's argument.

The technique is worth the space because it is the template. A lower bound
is a choice of prior, an identity for the second moment, and an estimate of an
overlap random variable. A matching upper bound is a test whose mean
separation beats its null standard deviation. A paper is a sharp boundary
when both constants agree.

## E-values as a Neyman-Pearson problem for growth

The core tier described the growth-rate-optimal e-value as the sequential
analogue of the Neyman-Pearson test. The analogy is a theorem with a
two-line proof, and it shows precisely what changes.

**Neyman-Pearson** maximises $\mathbb E_Q[\phi]$ subject to
$\mathbb E_P[\phi] \le \alpha$ and $0 \le \phi \le 1$. **Growth-rate
optimality** maximises $\mathbb E_Q[\log E]$ over e-variables, which are
$E \ge 0$ with $\mathbb E_P[E] \le 1$. For simple $P$ and $Q$ with densities
$p$ and $q$, the answer is $E^* = q/p$. For any e-variable $E$, Jensen's
inequality gives

$$\mathbb E_Q[\log E] - \mathbb E_Q\Bigl[\log\frac qp\Bigr] = \mathbb E_Q\Bigl[\log\frac{Ep}{q}\Bigr] \le \log\mathbb E_Q\Bigl[\frac{Ep}{q}\Bigr] \le \log\mathbb E_P[E] \le 0$$

The optimal growth rate is $\mathrm{KL}(Q\,\|\,P)$. The same likelihood ratio
appears in both problems. Neyman-Pearson thresholds it at a quantile that
depends on $\alpha$. The growth problem uses it as a bet with no threshold at
all, which is why it composes over time. The running product
$M_t = \prod_{i \le t} q(X_i)/p(X_i)$ is a non-negative martingale under $P$
with mean 1, and Ville's inequality,
$P(\exists t: M_t \ge 1/\alpha) \le \alpha$, makes "reject when $M_t$ first
reaches $1/\alpha$" valid at every stopping time.

**What misspecification costs.** Test $N(0,1)$ against $N(\delta,1)$ and bet
with the ratio for $\delta_b$ while the truth is $\delta_t$. The growth rate is

$$\mathbb E_{\delta_t}\bigl[\delta_bX - \delta_b^2/2\bigr] = \delta_b\delta_t - \tfrac12\delta_b^2$$

which is maximised at $\delta_b = \delta_t$ with value $\delta_t^2/2$, the
Kullback-Leibler divergence, and is zero at $\delta_b = 2\delta_t$. A
simulation at $\alpha = 0.05$ and $\delta_b = 0.5$ makes the numbers
concrete:

- With $\delta_t = 0.5$, the process crosses 20 after a median of 21 and a
  mean of 26.6 observations. Wald's approximation $\log(20)/0.125 \approx 24$
  ignores overshoot. It crosses by $n = 25$ in 62% of runs. The fixed-$n$
  Neyman-Pearson test at $n = 25$ has power 0.80, so anytime validity costs
  about 18 points of power at that horizon, and buys the right to stop
  early.
- With $\delta_t = 0.25$ the drift is exactly zero. Only 35% of runs cross by
  $n = 50$, and the mean stopping time among those that cross by $n = 2000$ is
  about 220.
- Under $H_0$, 3.6% of runs ever cross within 5000 steps, inside Ville's 5%.

Mixing over $\delta_b$ with a prior repairs the zero-drift failure at a
logarithmic cost in growth, which is the method-of-mixtures line of
confidence sequences.

**Universal inference.** The same Markov-inequality logic gives a test that
needs none of Wilks' conditions. Split the data into $D_0$ and $D_1$, fit any
estimate $\hat\theta_1$ on $D_1$, and let $\hat\theta_0$ maximise the null
likelihood on $D_0$. Then

$$U = \frac{L_{D_0}(\hat\theta_1)}{L_{D_0}(\hat\theta_0)} \le \frac{L_{D_0}(\hat\theta_1)}{L_{D_0}(\theta_0)}$$

for the true null $\theta_0$, and the right side has expectation 1 given
$D_1$. So $P(U \ge 1/\alpha) \le \alpha$ at every sample size, for mixtures,
boundaries, and non-identified parameters alike: the three failures the
postgraduate tier catalogued. The price is power, since the threshold
$1/\alpha$ is far above the $\chi^2$ quantile. How much power, and in which
models it is close to optimal, is an active question.

## Privacy and membership inference as trade-off curves

The core tier said membership inference is a calibrated likelihood ratio
test. The deeper connection is that differential privacy is defined through
the Neyman-Pearson lemma.

For distributions $P$ and $Q$, the trade-off function is
$T(P,Q)(\alpha) = \inf\{\mathbb E_Q[1-\phi] : \mathbb E_P[\phi] \le \alpha\}$,
the smallest type II error at level $\alpha$. By the lemma it is attained by
the likelihood ratio test. A mechanism is $f$-differentially private when,
for every pair of datasets differing in one record, the trade-off between
their output distributions is at least $f$. Distinguishing "this record was in
the training set" from "it was not" is exactly that test. So $f$-privacy is a
guarantee that no membership inference attack, however clever, beats the
Neyman-Pearson curve $f$.

For $\mu$-Gaussian privacy, $f = G_\mu$ with $G_\mu = T(N(0,1), N(\mu,1))$.
The most powerful test rejects above $z_\alpha$, so

$$G_\mu(\alpha) = \Phi(z_\alpha - \mu), \qquad \text{true-positive rate} \le 1 - \Phi(z_\alpha - \mu)$$

At $\mu = 1$ the bound on an attack's true-positive rate is 0.26 at a
false-positive rate of 0.05, 0.092 at 0.01, and 0.018 at 0.001. This is the
precise reason Carlini and colleagues insist on the low false-positive
regime: the privacy guarantee constrains the whole curve, and average accuracy
reads one point on it. For $(\varepsilon, 0)$-privacy the curve gives
$\text{TPR} \le e^\varepsilon\,\text{FPR}$, so at $\varepsilon = 1$ and a
false-positive rate of 0.01 no attack exceeds 0.027.

The attack side is the Neyman-Pearson test with estimated densities.
[LiRA](https://arxiv.org/abs/2112.03570) fits
Gaussians to a model's confidence on an example across shadow models trained
with and without it, and scores
$\log\phi_{\mu_{\rm in},\sigma_{\rm in}}(c) - \log\phi_{\mu_{\rm out},\sigma_{\rm out}}(c)$.
With unequal variances this is quadratic in the confidence $c$, so the
optimal region is not a threshold on $c$, which is the undergraduate Cauchy
lesson in a different form. Auditing turns the logic around. A measured
(FPR, TPR) pair from an attack is a point that must lie above the trade-off
curve, so it lower-bounds the privacy parameter the training algorithm
actually achieved.

Two more systems are Neyman-Pearson tests once the null is written down:

- *Watermark detection.* Under the null of unwatermarked text, each of $T$
  scored tokens is green with probability $\gamma$, so the green count is
  approximately $\text{Bin}(T,\gamma)$, and by Karlin-Rubin the one-sided
  count test is uniformly most powerful against any increase. With
  $T = 200$, $\gamma = 0.25$, and 80 green tokens,
  $z = (80-50)/\sqrt{200 \cdot 0.25 \cdot 0.75} = 4.90$. For sampling-based
  watermarks the alternative is not a single binomial. Li and colleagues
  derive the optimal score function by treating detection as a minimax test
  over a class of next-token distributions.
- *Out-of-distribution detection.* Thresholding a generative model's
  likelihood $p_\theta(x)$ is a test with no alternative in it, and
  [Nalisnick and colleagues](https://arxiv.org/abs/1810.09136) showed that it can rank out-of-distribution images above
  in-distribution ones. Ren and colleagues' fix divides by a background model's
  likelihood, turning the score into a likelihood ratio. That is the school
  tier's motor example at scale: rarity under the null is not evidence without
  a rival story.

## A map of the literature

The following lines of work each settled a specific question, listed so you
can place a paper you are reading.

- **Classical optimality.** Neyman and Pearson (1933) for simple hypotheses;
  Karlin and Rubin (1956) for monotone likelihood ratio; Lehmann's programme of
  unbiasedness and invariance, collected in Lehmann and Romano. Settled:
  finite-sample optimality in one-parameter and exponential-family problems.
- **Asymptotic optimality.** Wald (1943) for the asymptotic trio; Le Cam's
  local asymptotic normality, which reduces every regular testing problem
  locally to a Gaussian shift and so defines asymptotically most powerful
  tests. Settled: the $n^{-1/2}$ theory, in which the trio are equivalent.
- **Minimax detection.** Ingster's programme for nonparametric and sparse
  alternatives; Donoho and Jin's higher criticism, which attains the sparse
  boundary adaptively without knowing $b$; Ingster, Tsybakov, and Verzelen
  for sparse regression. Settled: sharp boundaries for sparse means and
  several structured variants.
- **Computational limits.** [Berthet and Rigollet (2013)](https://arxiv.org/abs/1304.0828)
  for sparse principal component detection by reduction from planted clique;
  [Brennan and Bresler's reductions](https://arxiv.org/abs/2005.08099); the low-degree framework surveyed by Kunisky, Wein, and
  Bandeira, which predicts hardness when the norm of the likelihood ratio
  projected onto degree-$D$ polynomials stays bounded. Settled: conditional
  gaps for many problems. Open: the right unconditional statement.
- **Sequential and e-value testing.** Wald's sequential probability ratio
  test (1945), Ville's inequality, Shafer and Vovk's game-theoretic
  probability, Grünwald, de Heide, and Koolen's safe testing, and the survey
  by Ramdas, Grünwald, Vovk, and Shafer.
  [Larsson, Ramdas, and Ruf (2024)](https://arxiv.org/abs/2402.18810) prove that a growth-optimal e-variable, the numeraire, exists for any
  composite null against a simple alternative. Settled: validity under
  optional stopping and existence of the optimum.

## Open problems, stated precisely

**The low-degree conjecture.** Let $L_n = d\bar P_n/dP_{0,n}$ and let
$L_n^{\le D}$ be its projection in $L^2(P_{0,n})$ onto polynomials of degree
at most $D$. The conjecture says that for suitably symmetric, noise-robust
problems, $\lVert L_n^{\le D}\rVert = O(1)$ for $D = (\log n)^{1+\epsilon}$
implies that no polynomial-time test succeeds.
[Holmgren and Wein's counterexamples](https://arxiv.org/abs/2004.08454) show some robustness hypothesis is necessary. The open
problem is to identify the class of problems for which the conjecture is
true, and to prove it for any natural class.

**Sharp constants beyond sparse means.** For detecting a planted submatrix, a
community in a graph, or a change in a high-dimensional stream, the
information-theoretic boundary is often known only up to constants. The
second-moment method above gives the constant when the overlap variable
concentrates, and fails when rare events dominate: large overlaps in some
problems, extreme observations in others. A general theory of which
truncation recovers the sharp constant is missing.

**Power of anytime-valid tests.** The numeraire exists, but for nonparametric
composite nulls, such as all distributions with mean zero on $[0,1]$, the
growth-optimal e-process is often not computable in closed form. How close
practical betting strategies come to it at finite $n$, and what the right
power criterion is when the alternative is also composite, are unresolved.
The same question applies to universal inference: in which models does
splitting cost only a constant factor in sample size relative to the
likelihood ratio test?

**Tight privacy auditing.** An audit gives one empirical point above the
trade-off curve. Steinke, Nasr, and Jagielski (2023) audit with a single
training run by inserting many canaries at once. The open question is how
close any audit with bounded compute can get to the true $f$, since the
Neyman-Pearson curve that defines $f$ is a worst case over dataset pairs the
auditor cannot enumerate.

**Out-of-distribution detection without an alternative.** Against the
alternative "any other distribution", no single region is most powerful
against every alternative, so no uniformly most powerful test exists. What an optimal detector should mean, minimax over
which class of shifts, and whether that class can be learned from data, has
no agreed answer.

## Further reading

- Kunisky, Wein, and Bandeira, [Notes on computational hardness of hypothesis testing](https://arxiv.org/abs/1907.11636)
  (2019). The low-degree likelihood ratio from first principles, with the
  second-moment computations above done for spiked models.
- Donoho and Jin, [Higher criticism for detecting sparse heterogeneous mixtures](https://arxiv.org/abs/math/0410072)
  (2004). The sparse detection boundary and an adaptive test that attains it.
- Ramdas, Grünwald, Vovk, and Shafer, [Game-theoretic statistics and safe anytime-valid inference](https://arxiv.org/abs/2210.01948)
  (2023). A survey of e-values, test martingales, and Ville's inequality,
  shorter than the Ramdas and Wang monograph.
- Wasserman, Ramdas, and Balakrishnan, [Universal inference](https://arxiv.org/abs/1912.11436)
  (2020). The split likelihood ratio test, valid without regularity
  conditions.
- Dong, Roth, and Su, [Gaussian differential privacy](https://arxiv.org/abs/1905.02383)
  (2022). Privacy defined by Neyman-Pearson trade-off curves, with the
  central limit theorem for composition.
- Steinke, Nasr, and Jagielski, [Privacy auditing with one (1) training run](https://arxiv.org/abs/2305.08846)
  (2023). Membership tests as privacy lower bounds, at practical cost.
