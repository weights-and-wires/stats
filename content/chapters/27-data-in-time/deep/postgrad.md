---
tier: postgrad
minutes: 33
sources:
  - title: "Mikusheva, MIT 14.384 Time Series Analysis (Fall 2013), lecture notes"
    url: "https://ocw.mit.edu/courses/14-384-time-series-analysis-fall-2013/pages/lecture-notes/"
  - title: "Phillips and Solo (1992), Asymptotics for linear processes, Annals of Statistics 20(2)"
    url: "https://doi.org/10.1214/aos/1176348666"
  - title: "Andrews (1991), Heteroskedasticity and autocorrelation consistent covariance matrix estimation, Econometrica 59(3)"
    url: "https://doi.org/10.2307/2938229"
  - title: "Kiefer and Vogelsang (2005), A new asymptotic theory for heteroskedasticity-autocorrelation robust tests, Econometric Theory 21(6)"
    url: "https://doi.org/10.1017/S0266466605050565"
  - title: "Wald (1945), Sequential tests of statistical hypotheses, Annals of Mathematical Statistics 16(2)"
    url: "https://doi.org/10.1214/aoms/1177731118"
  - title: "Wald and Wolfowitz (1948), Optimum character of the sequential probability ratio test, Annals of Mathematical Statistics 19(3)"
    url: "https://doi.org/10.1214/aoms/1177730197"
  - title: "Lorden (1971), Procedures for reacting to a change in distribution, Annals of Mathematical Statistics 42(6)"
    url: "https://doi.org/10.1214/aoms/1177693055"
  - title: "Moustakides (1986), Optimal stopping times for detecting changes in distributions, Annals of Statistics 14(4)"
    url: "https://doi.org/10.1214/aos/1176350164"
---

The core tier stated the Wold decomposition, the ergodic theorem, a mixing
central limit theorem, the Dickey-Fuller limit, and the optimality of the
sequential probability ratio test, and for each gave the one step that
carries the proof. This page supplies the proofs, or the complete proof of a
representative special case where the general one runs to pages. Each
section ends with the counterexample that shows which hypothesis the proof
used.

## Wold's theorem, proved

Work with a mean-zero weakly stationary process in $L^2(\Omega, \mathcal F, P)$.
Let $H_t$ be the closed linear span of $\{X_s : s \le t\}$, let
$H_{-\infty} = \bigcap_t H_t$, and let $P_t$ be orthogonal projection onto
$H_t$. The map $X_s \mapsto X_{s+1}$ preserves inner products, because
$\langle X_{s+1}, X_{r+1}\rangle = \gamma_{s-r} = \langle X_s, X_r\rangle$, so
it extends to a unitary operator $U$ on the closed span of the whole process,
with $U H_{t-1} = H_t$. That operator is where stationarity does all its
work.

Define the one-step innovation $\varepsilon_t = X_t - P_{t-1}X_t$ and
$\sigma^2 = \mathbb{E}[\varepsilon_t^2]$. Since $U\varepsilon_{t-1} = \varepsilon_t$,
$\sigma^2$ does not depend on $t$.

**Theorem (Wold).** If $\sigma^2 > 0$, then
$X_t = \sum_{j \ge 0}\psi_j\varepsilon_{t-j} + V_t$, where $\psi_0 = 1$,
$\sum_j \psi_j^2 < \infty$, the $\varepsilon_t$ are white noise with variance
$\sigma^2$, $\mathbb{E}[\varepsilon_s V_t] = 0$ for all $s, t$, and
$V_t \in H_{-\infty}$.

*Proof.* The argument takes four steps.

1. **The innovations are orthogonal.** By construction $\varepsilon_t \in H_t$
   and $\varepsilon_t \perp H_{t-1}$. For $s < t$, $\varepsilon_s \in H_s \subseteq H_{t-1}$,
   so $\varepsilon_s \perp \varepsilon_t$.
2. **The coefficients are square-summable.** The family
   $\{\varepsilon_{t-j}/\sigma\}_{j \ge 0}$ is orthonormal. Put
   $\psi_j = \langle X_t, \varepsilon_{t-j}\rangle/\sigma^2$, which does not
   depend on $t$ because $U$ is unitary. Bessel's inequality gives
   $\sigma^2\sum_j\psi_j^2 \le \lVert X_t\rVert^2 = \gamma_0$. So
   $U_t = \sum_j \psi_j\varepsilon_{t-j}$ converges in $L^2$, and it is the
   projection of $X_t$ onto the closed span of $\{\varepsilon_s : s \le t\}$.
   Also $\psi_0 = \langle \varepsilon_t + P_{t-1}X_t, \varepsilon_t\rangle/\sigma^2 = 1$.
3. **The remainder is orthogonal to every innovation.** Put
   $V_t = X_t - U_t \in H_t$. It is orthogonal to $\varepsilon_s$ for
   $s \le t$ because $U_t$ is a projection onto their span. It is orthogonal
   to $\varepsilon_s$ for $s > t$ because $V_t \in H_t \subseteq H_{s-1}$.
4. **The remainder lies in the remote past.** Since $X_t = P_{t-1}X_t + \varepsilon_t$,
   $H_t = H_{t-1} \oplus \operatorname{span}\{\varepsilon_t\}$. The
   remainder satisfies $V_t \in H_t$ and $V_t \perp \varepsilon_t$, so $V_t \in H_{t-1}$. Then
   $V_t \perp \varepsilon_{t-1}$ gives $V_t \in H_{t-2}$, and induction gives
   $V_t \in H_{t-k}$ for every $k$, so $V_t \in H_{-\infty}$. $\square$

One further projection argument, in Brockwell and Davis §5.7, shows that
$H_{-\infty}$ is spanned by the $V_s$ with $s$ arbitrarily far back, so
$\{V_t\}$ is predictable without error from its own remote past. The process
is purely non-deterministic exactly when $H_{-\infty} = \{0\}$, that is, when
$V_t \equiv 0$. So the decomposition covers every stationary process with
$\sigma^2 > 0$, and purely non-deterministic processes are the special case
with no deterministic part.

Three examples mark the edges of the theorem.

- **A stationary process can be entirely deterministic.** Let
  $X_t = A\cos\lambda t + B\sin\lambda t$ with $A, B$ uncorrelated, mean 0,
  variance $s^2$, and $0 < \lambda < \pi$. Then $\gamma_k = s^2\cos\lambda k$,
  so the process is weakly stationary. The identity
  $\cos(a+b) + \cos(a-b) = 2\cos a\cos b$, and its sine analogue, give
  $X_t = 2\cos\lambda\,X_{t-1} - X_{t-2}$ exactly. So $\sigma^2 = 0$, the Wold
  sum is empty, and $X_t = V_t$. Its spectral distribution has jumps of
  $s^2/2$ at $\pm\lambda$ and no density.
- **A spectral density does not guarantee unpredictability.** The
  Kolmogorov-Szegő formula, with the normalisation
  $\gamma_k = \int_{-\pi}^{\pi}e^{ik\lambda}f(\lambda)\,d\lambda$, reads
  $\sigma^2 = 2\pi\exp\{(2\pi)^{-1}\int_{-\pi}^{\pi}\log f(\lambda)\,d\lambda\}$.
  A band-limited process, whose density vanishes on an interval, has
  $\int\log f = -\infty$ and so $\sigma^2 = 0$. It is deterministic despite
  having a density.
- **The Wold shocks are uncorrelated, not independent.** Let $e_t$ be i.i.d.
  $N(0,1)$ and $X_t = e_te_{t-1}$. Every autocovariance at a non-zero lag is 0,
  so $X_t$ is its own Wold representation. Its squares are correlated, though:
  $\operatorname{Cov}(X_t^2, X_{t+1}^2) = \mathbb{E}[e^4] - 1 = 2$. The
  consequence bites in practice. The product $X_tX_{t+1}$ is a martingale
  difference with variance $\mathbb{E}[e^4] = 3$, so
  $\sqrt n\,\hat\rho_1 \xrightarrow{d} N(0, 3)$, not $N(0,1)$. The usual
  band $\pm 1.96/\sqrt n$ is crossed with probability
  $2\{1 - \Phi(1.96/\sqrt 3)\} = 0.258$, not 0.05. A simulation with
  $n = 2000$ and 4,000 replications gives 0.256.

## Birkhoff's theorem from the maximal ergodic lemma

The measure-theoretic setting is where "stationary" becomes a single object.
A strictly stationary process is a probability measure on
$(\mathbb{R}^{\mathbb Z}, \mathcal B^{\mathbb Z})$, built from consistent
finite-dimensional laws by Kolmogorov's extension theorem, that is invariant
under the shift $T$. A set $A$ is invariant if $T^{-1}A = A$. The invariant
sets form a $\sigma$-field $\mathcal I$, and the process is ergodic when every
set in $\mathcal I$ has probability 0 or 1.

**Theorem (Birkhoff).** If $T$ preserves $P$ and $f \in L^1$, then
$n^{-1}\sum_{i=0}^{n-1} f\circ T^i \to \mathbb{E}[f \mid \mathcal I]$ almost
surely. If $T$ is ergodic, the limit is $\mathbb{E}[f]$.

**Lemma (maximal ergodic lemma).** Let $S_k = \sum_{i=0}^{k-1}f\circ T^i$ and
$M_n = \max(0, S_1, \dots, S_n)$. Then $\int_{\{M_n > 0\}} f\,dP \ge 0$.

*Proof of the lemma (Garsia).* For $1 \le k \le n$, $M_n\circ T \ge S_k\circ T$,
so $f + M_n\circ T \ge f + S_k\circ T = S_{k+1}$. For $k = 0$,
$f + M_n\circ T \ge f = S_1$ because $M_n \ge 0$. Hence
$f \ge \max(S_1, \dots, S_n) - M_n\circ T$. On $\{M_n > 0\}$ the maximum
equals $M_n$, so

$$\int_{\{M_n>0\}} f \ge \int_{\{M_n>0\}}(M_n - M_n\circ T) \ge \int M_n - \int M_n \circ T = 0$$

The middle step uses $M_n = 0$ off the set and $M_n\circ T \ge 0$. The last
uses that $T$ preserves $P$. $\square$

*Proof of the theorem.* Let $\bar f = \limsup_n S_n/n$ and
$\underline f = \liminf_n S_n/n$. Both are invariant, because
$S_n\circ T = S_{n+1} - f$. For rationals $a < b$, the set
$E = \{\underline f < a < b < \bar f\}$ is invariant. Apply the lemma to
$g = (f - b)\mathbf 1_E$. Off $E$ every partial sum of $g$ is 0. On $E$,
$\bar f > b$ forces some partial sum of $g$ to be positive. So
$\{\max_{k\le n} S_k(g) > 0\} \uparrow E$, and dominated convergence turns
the lemma into $\int_E (f - b) \ge 0$. The same argument applied to
$(a - f)\mathbf 1_E$ gives $\int_E(a - f) \ge 0$. Adding the two,
$(a - b)P(E) \ge 0$, so $P(E) = 0$. A countable union over rational pairs
shows $\underline f = \bar f$ almost surely. The limit is finite almost
surely, because Fatou's lemma and measure preservation give
$\mathbb{E}|\lim S_n/n| \le \liminf\mathbb{E}|S_n/n| \le \mathbb{E}|f|$. For bounded
$f$, dominated convergence and invariance give $\int_A \lim S_n/n = \int_A f$
for every $A \in \mathcal I$, which identifies the limit as
$\mathbb{E}[f\mid\mathcal I]$. For general $f \in L^1$, truncate at level $M$ to
get a bounded $f_M$. Measure preservation gives
$\lVert S_n(f - f_M)/n\rVert_1 \le \lVert f - f_M\rVert_1$, which is small
uniformly in $n$, and the bounded case passes to the limit. $\square$

The proof never used independence. It used only that the shift preserves the
law, and ergodicity entered only at the last line, to make
$\mathbb{E}[f\mid\mathcal I]$ a constant.

The deterministic cosine process from the previous section shows why
ergodicity has to hold for every $f$, not only for $f(x) = x_0$. Take $A$ and
$B$ independent $N(0,1)$. Then $n^{-1}\sum X_t \to 0$, which looks like a law
of large numbers. But $n^{-1}\sum X_t^2 \to (A^2 + B^2)/2$, a random limit,
because $\cos^2$ and $\sin^2$ average to one half and the cross term averages
to 0. The amplitude $A^2 + B^2$ is invariant and non-trivial, so the process is
not ergodic. For Gaussian processes the general rule, due to Maruyama, is that
a stationary Gaussian process is ergodic exactly when its spectral measure has
no atoms. The cosine process has two.

## A central limit theorem for linear processes

The core tier stated a central limit theorem under $\alpha$-mixing. The
classical proof uses Bernstein blocks: split the sum into long blocks
separated by short gaps, use the mixing coefficients to show the long blocks
are almost independent, and show the gaps contribute nothing. For the linear
processes that Wold's theorem produces, there is a proof that fits in a
paragraph, due to Phillips and Solo.

**Theorem.** Let $X_t = \mu + \sum_{j\ge0}\psi_j\varepsilon_{t-j}$ with
$\varepsilon_t$ i.i.d. with mean 0 and variance $\sigma^2$, and
$\sum_j j|\psi_j| < \infty$. Write $\psi(1) = \sum_j\psi_j$. Then

$$\sqrt n(\bar X_n - \mu) \xrightarrow{d} N\big(0, \sigma^2\psi(1)^2\big), \qquad \sigma^2\psi(1)^2 = \sum_{k=-\infty}^{\infty}\gamma_k = \sigma_{LR}^2$$

*Proof (Beveridge-Nelson decomposition).* Write the filter as a polynomial in
the lag operator $L$. Since $L^j - 1 = -(1-L)(1 + L + \cdots + L^{j-1})$,

$$\psi(L) = \psi(1) - (1 - L)\tilde\psi(L), \qquad \tilde\psi_k = \sum_{j > k}\psi_j$$

The condition $\sum_j j|\psi_j| < \infty$ is sufficient for
$\sum_k|\tilde\psi_k| \le \sum_k\sum_{j>k}|\psi_j| = \sum_j j|\psi_j|$ to be
finite. The telescoping step needs less, only $\sum_k\tilde\psi_k^2 < \infty$.
So $\tilde e_t = \tilde\psi(L)\varepsilon_t$ is a stationary process with
finite variance, and

$$X_t - \mu = \psi(1)\varepsilon_t - (\tilde e_t - \tilde e_{t-1})$$

Sum over $t = 1, \dots, n$. The second term telescopes:
$\sum_t (X_t - \mu) = \psi(1)\sum_t\varepsilon_t - (\tilde e_n - \tilde e_0)$.
Divide by $\sqrt n$. The i.i.d. central limit theorem handles the first term.
The second has bounded variance, so dividing it by $\sqrt n$ sends it to 0 in
$L^2$, and Slutsky's lemma finishes. The identity
$\sum_k\gamma_k = \sigma^2\sum_k\sum_j\psi_j\psi_{j+|k|} = \sigma^2\psi(1)^2$
follows by rearranging an absolutely convergent double sum. $\square$

For an AR(1), $\psi_j = \phi^j$ and $\psi(1) = 1/(1-\phi)$, so
$\sigma_{LR}^2 = \sigma^2/(1-\phi)^2$. That equals
$\gamma_0(1+\phi)/(1-\phi)$, the undergraduate tier's inflation factor times
the marginal variance. The i.i.d. assumption on $\varepsilon_t$ can be relaxed
to stationary ergodic martingale differences, using the martingale central
limit theorem in place of the i.i.d. one.

The condition $\sum_j j|\psi_j| < \infty$ is what this proof uses. The
conclusion holds under the weaker $\sum_j|\psi_j| < \infty$, by a truncation
argument (Brockwell and Davis, Theorem 7.1.2). Two cases mark the edges.

- **The degenerate case.** If $\psi(1) = 0$, the theorem still holds, and its
  limit $N(0, 0)$ is a point mass. For $X_t = \varepsilon_t - \varepsilon_{t-1}$,
  which satisfies every condition, the sum telescopes to
  $\varepsilon_n - \varepsilon_0$. So $\sqrt n\,\bar X_n \to 0$, the right
  scaling is $n$, and $n\bar X_n = \varepsilon_n - \varepsilon_0$ has a
  non-degenerate distribution. This is the over-differenced series from the
  undergraduate tier, and its long-run variance is 0.
- **A failure of absolute summability.** For a fractionally integrated
  process with $\psi_j \sim c\,j^{d-1}$ and $0 < d < 1/2$, the coefficients
  are square-summable, so the process is stationary, but $\sum_j|\psi_j|$
  diverges. Then $\operatorname{Var}(\sum_{t\le n}X_t)$ grows like $n^{1+2d}$,
  the long-run variance is infinite, and the right normalisation is
  $n^{1/2+d}$, not $\sqrt n$.

## Estimating the long-run variance without a negative answer

The core tier said that truncating $\hat\gamma_0 + 2\sum_{k\le L}\hat\gamma_k$
can return a negative number and that the Bartlett weights cannot. Here is
the proof, and a four-point example.

**Lemma 1.** Let $\hat\gamma_k = n^{-1}\sum_{t=1}^{n-k}\tilde x_t\tilde x_{t+k}$
with $\tilde x_t = x_t - \bar x$. For every $m$, the matrix
$\hat\Gamma_m = [\hat\gamma_{|i-j|}]_{i,j=1}^m$ is positive semi-definite.

*Proof.* Let $Y$ be the $m \times (n + m - 1)$ matrix whose $i$-th row is
$i - 1$ zeros, then $\tilde x_1, \dots, \tilde x_n$, then zeros. The
$(i,j)$ entry of $YY^\top$ sums the products of two shifted copies of the
series over their overlap, which is $n\hat\gamma_{|i-j|}$. So
$\hat\Gamma_m = n^{-1}YY^\top \succeq 0$. $\square$

The divisor $n$, rather than $n - k$, is what makes this work. With $n - k$
the matrix need not be positive semi-definite.

**Lemma 2.** The Bartlett estimator
$\hat\sigma^2_{NW} = \hat\gamma_0 + 2\sum_{k=1}^L(1 - k/(L+1))\hat\gamma_k$ is
non-negative.

*Proof.* Let $\mathbf 1$ be the vector of $L + 1$ ones. Counting the entries of
$\hat\Gamma_{L+1}$ on each diagonal,
$\mathbf 1^\top\hat\Gamma_{L+1}\mathbf 1 = (L+1)\hat\gamma_0 + 2\sum_{k=1}^L(L+1-k)\hat\gamma_k$.
So $\hat\sigma^2_{NW} = \mathbf 1^\top\hat\Gamma_{L+1}\mathbf 1/(L+1) \ge 0$ by
Lemma 1. $\square$

The Bartlett weights are the autocorrelation of a box of width $L+1$. The
estimator is the sample variance of a moving sum, rescaled, and a variance
cannot be negative. The truncated estimator has no such representation.

For a counterexample, take $x = (1, -1, 1, -1)$, whose mean is 0. Then
$\hat\gamma_0 = 1$, $\hat\gamma_1 = -3/4$, $\hat\gamma_2 = 1/2$, and
$\hat\gamma_3 = -1/4$. With $L = 1$, the truncated estimator is
$1 - 3/2 = -1/2$, while Bartlett gives $1 - 3/4 = 1/4$.

Positivity is not consistency. The Bartlett estimator's bias is roughly
$-(L+1)^{-1}\sum_k|k|\gamma_k$ and its variance grows like $L/n$. Balancing the
two gives Andrews' optimal bandwidth rate $L \propto n^{1/3}$ for this kernel.
In finite samples the resulting $t$-tests still over-reject under strong
dependence. The fixed-$b$ asymptotics of Kiefer and Vogelsang hold $L/n = b$
fixed. They accept a non-standard limit for the $t$-statistic in exchange for
a size much closer to nominal.

The spectral view gives the classic counterexample for this whole area. The
long-run variance is $2\pi f(0)$, so estimating it is estimating a spectral
density at one frequency. The raw estimator of $f$ is the periodogram,
$I(\lambda) = (2\pi n)^{-1}|\sum_t x_te^{-i\lambda t}|^2$, which is the
Fourier transform of all $n - 1$ sample autocovariances with no downweighting.
It is asymptotically unbiased, $\mathbb{E}I(\lambda) \to f(\lambda)$, but not
consistent. For $0 < \lambda < \pi$, $I(\lambda)/f(\lambda)$ converges in
distribution to a standard exponential, so $\operatorname{Var}I(\lambda) \to f(\lambda)^2$,
which does not shrink with $n$. A simulation of an AR(1) with $\phi = 0.6$ at
$\lambda = \pi/4$ gives a variance ratio $\operatorname{Var}I/f^2$ of 1.09 at
$n = 256$ and 0.98 at $n = 4096$. More data adds more frequencies but does not
sharpen any one of them. Every consistent spectral estimator smooths, either by
averaging the periodogram over neighbouring frequencies or, equivalently, by
downweighting high lags. The Bartlett estimator is the periodogram smoothed
by the Fejér kernel, which is non-negative, and that is Lemma 2 in the
frequency domain.

## The Dickey-Fuller limit, derived

Let $X_t = X_{t-1} + \varepsilon_t$ with $X_0 = 0$ and $\varepsilon_t$ i.i.d.
$(0, \sigma^2)$. The least-squares estimator without intercept is
$\hat\phi = \sum X_{t-1}X_t/\sum X_{t-1}^2$, so

$$\hat\phi - 1 = \frac{\sum_{t=1}^n X_{t-1}\varepsilon_t}{\sum_{t=1}^n X_{t-1}^2}$$

**Theorem.** $n(\hat\phi - 1) \xrightarrow{d} \dfrac{W(1)^2 - 1}{2\int_0^1 W(r)^2\,dr}$,
where $W$ is standard Brownian motion.

*Proof.* The argument handles the numerator, then the denominator, then
their joint limit.

1. **Numerator.** Square the recursion:
   $X_t^2 = X_{t-1}^2 + 2X_{t-1}\varepsilon_t + \varepsilon_t^2$. Summing,
   $\sum X_{t-1}\varepsilon_t = \frac12(X_n^2 - \sum\varepsilon_t^2)$. Divide
   by $n\sigma^2$. The central limit theorem gives $X_n/(\sigma\sqrt n) \xrightarrow{d} W(1)$,
   and the law of large numbers gives $n^{-1}\sum\varepsilon_t^2 \to \sigma^2$.
   So the numerator over $n\sigma^2$ tends to $\frac12(W(1)^2 - 1)$.
2. **Denominator.** Define the step function
   $W_n(r) = X_{\lfloor nr\rfloor}/(\sigma\sqrt n)$ on $[0,1]$. On
   $[(t-1)/n, t/n)$ it equals $X_{t-1}/(\sigma\sqrt n)$, so exactly
   $n^{-2}\sigma^{-2}\sum_t X_{t-1}^2 = \int_0^1 W_n(r)^2\,dr$.
   Donsker's theorem gives $W_n \Rightarrow W$ in $D[0,1]$ with the
   Skorokhod topology. The map $w \mapsto \int_0^1 w^2$ is continuous there,
   so the continuous mapping theorem gives convergence to $\int_0^1 W^2$.
3. **Jointly.** Both limits are functionals of the same partial-sum process,
   since $W_n(1) = X_n/(\sigma\sqrt n)$, plus a term that converges in
   probability to a constant. So they converge jointly, and the ratio of the
   numerator over $n\sigma^2$ to the denominator over $n^2\sigma^2$ is
   $n(\hat\phi - 1)$. $\square$

The rate is $n$, not $\sqrt n$. This is superconsistency: a random walk's
variance grows with $t$, so the regressor carries information at rate $n^2$.
The limit is not centred and not symmetric. Since the denominator is positive,
$P(\hat\phi < 1) \to P(W(1)^2 < 1) = P(\chi^2_1 < 1) = 0.683$. A simulation
with $n = 500$ and 20,000 replications gives a mean of $n(\hat\phi-1)$ of
$-1.77$, a 5% quantile of $-8.0$, $P(\hat\phi < 1)$ of about 0.68, and a 5% quantile
of the $t$-statistic of $-1.95$, against $-1.645$ from the normal table. With
an intercept in the regression, the Brownian motion is replaced by its
demeaned version, and the 5% critical value of the $t$-statistic moves to
about $-2.86$.

## Wald's inequalities, Wald's identity, and the run length of CUSUM

Let $Z_i = \log\{f_1(X_i)/f_0(X_i)\}$ for i.i.d. $X_i$, let $S_n = \sum_{i\le n}Z_i$,
and let the SPRT stop at $\tau = \inf\{n : S_n \notin (\log B, \log A)\}$.
Write $\alpha', \beta'$ for its actual error rates.

**Lemma 1 (termination).** If $P(Z_1 = 0) < 1$, then $P(\tau > n) \le c\rho^n$
for some $\rho < 1$. *Proof.* A non-degenerate $Z$ has positive probability
of being bounded away from 0 in one direction, so for some $m$ a block of
$m$ consecutive increments carries $S$ across the whole interval with
probability $\delta > 0$. Disjoint blocks are independent, so
$P(\tau > km) \le (1-\delta)^k$. $\square$ In particular $\mathbb{E}\tau < \infty$.

**Lemma 2 (Wald's inequalities).** $\alpha' \le (1-\beta')/A$ and
$\beta' \le B(1-\alpha')$. *Proof.* On $\{\tau = n\}$ the likelihood ratio is
$e^{S_n}$, so changing measure gives

$$\alpha' = \sum_n \int_{\{\tau=n,\,S_n \ge \log A\}}\prod_{i\le n}f_0 = \sum_n\int_{\{\tau=n,\,S_n\ge\log A\}}e^{-S_n}\prod_{i \le n}f_1 \le \frac{1-\beta'}{A}$$

The second inequality is symmetric. $\square$ Choosing $A = (1-\beta)/\alpha$
and $B = \beta/(1-\alpha)$, cross-multiplying, and adding the two inequalities
gives $\alpha' + \beta' \le \alpha + \beta$. The boundaries are therefore
conservative in total, although one error rate alone can exceed its target
slightly.

**Lemma 3 (Wald's identity).** If $\mathbb{E}\tau < \infty$ and
$\mathbb{E}|Z| < \infty$, then $\mathbb{E}S_\tau = \mathbb{E}\tau\,\mathbb{E}Z$.
*Proof.* Write $S_\tau = \sum_{i\ge1}Z_i\mathbf 1\{\tau \ge i\}$. The event
$\{\tau \ge i\}$ depends only on $Z_1, \dots, Z_{i-1}$, so it is independent
of $Z_i$. Fubini's theorem applies because
$\sum_i\mathbb{E}|Z_i|\mathbf 1\{\tau\ge i\} = \mathbb{E}|Z|\,\mathbb{E}\tau < \infty$,
and it gives $\mathbb{E}Z\sum_i P(\tau\ge i) = \mathbb{E}Z\,\mathbb{E}\tau$. $\square$

The integrability of $\tau$ is essential. Let $S_n$ be a simple symmetric
random walk and $\tau$ its first visit to $+1$. Then $\tau < \infty$ almost
surely and $S_\tau = 1$, but $\mathbb{E}Z = 0$, so the identity would say
$1 = 0$. It fails because $\mathbb{E}\tau = \infty$.

Ignoring the overshoot of the boundary, Wald's identity gives the expected
sample size, $\mathbb{E}_0\tau \approx \{(1-\alpha)\log B + \alpha\log A\}/\mathbb{E}_0Z$,
where $\mathbb{E}_0 Z = -\mathrm{KL}(f_0\,\Vert\,f_1)$. Take $N(0,1)$ against
$N(1,1)$ with $\alpha = \beta = 0.05$. Then $A = 19$, $\log A = 2.944$,
$Z_i = X_i - 1/2$, and $\mathbb{E}_0Z = -1/2$, so the approximation gives
$\mathbb{E}_0\tau \approx 5.3$, and the same under $H_1$. A fixed-sample
$z$-test needs $n = (z_{0.05} + z_{0.05})^2 = 10.8$, so 11. A simulation with
40,000 runs gives $\mathbb{E}\tau = 6.9$ under each hypothesis, because the
overshoot is not negligible, and error rates of 0.029 each. The SPRT uses
about 37% fewer observations and has smaller errors. The Wald-Wolfowitz
theorem says that any test, sequential or fixed-sample, whose error rates are
no larger than the SPRT's has an expected sample size at least as large as the
SPRT's, under both $H_0$ and $H_1$. The proof shows that the SPRT is the
Bayes rule for a suitable prior and sampling cost, so a competitor with no
larger errors and a smaller expected sample size under either hypothesis
would have smaller Bayes risk, which is impossible.

**Lemma 4 (CUSUM is a maximum of SPRTs).** With $S^{c}_0 = 0$ and
$S^{c}_n = \max(0, S^{c}_{n-1} + Z_n)$,
$S^{c}_n = \max_{1\le k\le n+1}\sum_{i=k}^n Z_i$, where the empty sum is 0.
*Proof.* By induction,
$\max_{k \le n+1}\sum_{i=k}^n Z_i = \max(0, Z_n + \max_{k\le n}\sum_{i=k}^{n-1}Z_i) = \max(0, Z_n + S^{c}_{n-1})$. $\square$
So CUSUM is the log generalised likelihood ratio for a change at an unknown
time $k$. For a normal mean shift of size $\delta$,
$Z_i = \delta(X_i - \delta/2)$, which after scaling by $\delta$ is the core
tier's statistic with reference value $k = \delta/2$.

**Lemma 5 (Lorden's bound).** Let $N = \inf\{n : S^{c}_n \ge h\}$. Then
$\mathbb{E}_0 N \ge e^h$. *Proof.* Define the Shiryaev-Roberts statistic
$R_n = (R_{n-1} + 1)e^{Z_n}$ with $R_0 = 0$, so
$R_n = \sum_{k=1}^n\prod_{i=k}^n e^{Z_i}$. Because $\mathbb{E}_0 e^{Z} = 1$,
$\mathbb{E}_0[R_n \mid \mathcal F_{n-1}] = R_{n-1} + 1$, so $R_n - n$ is a
$P_0$-martingale. By Lemma 4, $e^{S^c_n} \le \max(1, R_n)$, so at time $N$,
$R_N \ge e^h$. If $P_0(N = \infty) > 0$ the bound is trivial. Otherwise optional
stopping at $n \wedge N$ and $R \ge 0$ give
$\mathbb{E}_0 N \ge \mathbb{E}_0[n\wedge N] = \mathbb{E}_0 R_{n\wedge N} \ge e^hP_0(N \le n) \to e^h$. $\square$

The bound is loose but of the right order. For the normal example with
$\delta = 1$, simulation gives an in-control average run length of 119 at
$h = 3$ and 342 at $h = 4$, against bounds of 20 and 55, and a detection
delay of about 6.4 and 8.4, against $h/\mathrm{KL} = 6$ and 8. Here the delay
is the mean stopping time when the change happens at time 1 and CUSUM starts
from $S^c_0 = 0$.
Lorden showed that, as the false-alarm run length $\gamma$ grows, no
procedure has a smaller worst-case delay than about $\log\gamma/\mathrm{KL}$,
and CUSUM attains it. Moustakides proved that CUSUM is exactly optimal for
Lorden's criterion at every $\gamma$, not only asymptotically.

## Further reading

- [Mikusheva's MIT 14.384 lecture notes](https://ocw.mit.edu/courses/14-384-time-series-analysis-fall-2013/pages/lecture-notes/)
  cover limit theorems under dependence, HAC estimation, the spectrum, and
  unit roots at this level, with proofs.
- [Phillips and Solo (1992)](https://doi.org/10.1214/aos/1176348666) develop
  the Beveridge-Nelson device into laws of large numbers, central limit
  theorems, and invariance principles for linear processes.
- [Wald (1945)](https://doi.org/10.1214/aoms/1177731118) introduces the SPRT,
  the inequalities for its boundaries, and the identity that gives its expected
  sample size.
- [Wald and Wolfowitz (1948)](https://doi.org/10.1214/aoms/1177730197) prove
  that the SPRT minimises the expected sample size under both hypotheses.
- [Lorden (1971)](https://doi.org/10.1214/aoms/1177693055) sets up the
  worst-case detection-delay criterion and proves CUSUM asymptotically optimal
  for it, and [Moustakides (1986)](https://doi.org/10.1214/aos/1176350164)
  proves exact optimality.
