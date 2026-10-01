---
tier: postgrad
minutes: 30
sources:
  - title: "Durrett, Probability: Theory and Examples, 5th edition, sections 1.4 to 1.6, 3.3, and 4.6"
    url: "https://services.math.duke.edu/~rtd/PTE/PTE5_011119.pdf"
  - title: "Norris, Probability and Measure, Cambridge Part II lecture notes, chapters 3, 4, 6, and 7"
    url: "https://www.statslab.cam.ac.uk/~james/Lectures/pm.pdf"
  - title: "Tao, An Introduction to Measure Theory, sections 1.3 to 1.5"
    url: "https://terrytao.files.wordpress.com/2012/12/gsm-126-tao5-measure-book.pdf"
  - title: "MIT 18.175 Theory of Probability (Spring 2014), lecture notes"
    url: "https://ocw.mit.edu/courses/18-175-theory-of-probability-spring-2014/"
---

## The convergence theorems, proved from the definition

The core tier stated monotone convergence, Fatou, and dominated
convergence, and gave the one idea behind each. The proofs are short
enough to give in full, and each one uses exactly the previous one, which
is the best way to remember what each hypothesis is for. Throughout,
$\mathbb{E}$ on non-negative variables is the supremum over dominated
simple functions, as in the core tier. It is monotone: $0 \le X \le Y$
implies $\mathbb{E}[X] \le \mathbb{E}[Y]$.

**Monotone convergence.** Let $0 \le X_n \uparrow X$ pointwise.
Monotonicity gives $\lim_n \mathbb{E}[X_n] \le \mathbb{E}[X]$, so only the
reverse inequality needs proof. Fix a simple $s = \sum_i a_i
\mathbf{1}_{A_i}$ with $0 \le s \le X$, and fix $c \in (0, 1)$. Let
$E_n = \{X_n \ge c\,s\}$. The sets $E_n$ increase, and their union is
$\Omega$: where $s = 0$ every $n$ works, and where $s > 0$ we have
$X > c\,s$, so $X_n \ge c\,s$ eventually. Then

$$\mathbb{E}[X_n] \ge \mathbb{E}[X_n \mathbf{1}_{E_n}] \ge c\,\mathbb{E}[s\,\mathbf{1}_{E_n}] = c \sum_i a_i\,P(A_i \cap E_n) \to c\,\mathbb{E}[s]$$

by continuity of $P$ from below. Let $c \uparrow 1$ and take the supremum
over $s$. $\square$

The constant $c < 1$ is the whole trick. It turns the non-strict
$X \ge s$ into a strict inequality on $\{s > 0\}$, which is what makes
$E_n$ exhaust $\Omega$.

**Fatou's lemma.** For $X_n \ge 0$, set $Y_n = \inf_{k \ge n} X_k$. Then
$Y_n \uparrow \liminf_n X_n$, and $Y_n \le X_k$ for every $k \ge n$, so
$\mathbb{E}[Y_n] \le \inf_{k \ge n}\mathbb{E}[X_k]$. Monotone convergence
applied to $Y_n$ gives
$\mathbb{E}[\liminf X_n] = \lim_n \mathbb{E}[Y_n] \le \liminf_n
\mathbb{E}[X_n]$. $\square$

**Dominated convergence.** Let $X_n \to X$ almost surely with
$|X_n| \le Y$ and $\mathbb{E}[Y] < \infty$. Both $Y + X_n$ and $Y - X_n$
are non-negative. Fatou applied to each gives

$$\mathbb{E}[Y] + \mathbb{E}[X] \le \mathbb{E}[Y] + \liminf_n \mathbb{E}[X_n], \qquad \mathbb{E}[Y] - \mathbb{E}[X] \le \mathbb{E}[Y] - \limsup_n \mathbb{E}[X_n]$$

Cancelling the finite $\mathbb{E}[Y]$ gives
$\limsup_n \mathbb{E}[X_n] \le \mathbb{E}[X] \le \liminf_n
\mathbb{E}[X_n]$. $\square$

Integrability of $Y$ is used only to cancel $\mathbb{E}[Y]$. With
$\mathbb{E}[Y] = \infty$, both displayed inequalities read
$\infty \le \infty$ and say nothing.

**The change-of-variables formula, by the standard machine.** The
undergraduate tier proved $\mathbb{E}[g(X)] = \int g\,dP_X$ with a
tail-sum trick. Measure theory proves it by a four-step pattern worth
naming, since half of the subject's proofs follow it. For
$g = \mathbf{1}_B$ the identity reads $P(X \in B) = P_X(B)$, the
definition of $P_X$. Linearity extends it to simple $g$. Monotone
convergence extends it to non-negative Borel $g$, approximated from
below by simple functions. Splitting $g = g^+ - g^-$ extends it to every
$g$ with $\mathbb{E}|g(X)| < \infty$. When $P_X$ has a density $f$ with
respect to $\mu$, the same machine gives $\int g\,dP_X = \int g f\,d\mu$,
and the sum and integral formulas of the lower tiers are the cases where
$\mu$ is counting measure and Lebesgue measure.

## Uniform integrability and Vitali's theorem, proved

The core tier said that, given convergence in probability, uniform
integrability is necessary and sufficient for $\mathbb{E}|X_n - X| \to 0$.
Here is the theorem that makes the claim precise, with a proof.

**Theorem (Vitali).** Let $X_n \xrightarrow{p} X$. If $\{X_n\}$ is
uniformly integrable, then $X \in L^1$ and $\mathbb{E}|X_n - X| \to 0$.
Conversely, if every $X_n$ and $X$ are in $L^1$ and
$\mathbb{E}|X_n - X| \to 0$, then $\{X_n\}$ is uniformly integrable.

*Proof of the forward direction.* Uniform integrability gives
$L^1$-boundedness: choose $M$ with
$\sup_n \mathbb{E}[|X_n|\mathbf{1}\{|X_n| > M\}] \le 1$, and then
$\mathbb{E}|X_n| \le M + 1$. Along a subsequence $X_{n_k} \to X$ almost
surely, so Fatou gives
$\mathbb{E}|X| \le \liminf_k \mathbb{E}|X_{n_k}| \le M + 1$. Let
$\varphi_M(x) = \max(-M, \min(M, x))$, the truncation at level $M$. The
triangle inequality splits

$$\mathbb{E}|X_n - X| \le \mathbb{E}|X_n - \varphi_M(X_n)| + \mathbb{E}|\varphi_M(X_n) - \varphi_M(X)| + \mathbb{E}|\varphi_M(X) - X|$$

The first term is at most $\mathbb{E}[|X_n|\mathbf{1}\{|X_n| > M\}]$,
small uniformly in $n$ for large $M$. The third is at most
$\mathbb{E}[|X|\mathbf{1}\{|X| > M\}]$, small for large $M$ by dominated
convergence, since $X \in L^1$. For the middle term, $\varphi_M$ is
1-Lipschitz and bounded by $M$, so for any $\varepsilon > 0$ it is at most
$\varepsilon + 2M\,P(|X_n - X| > \varepsilon)$, which tends to
$\varepsilon$. Choose $M$, then $\varepsilon$, then $n$. $\square$

The converse is a similar $\varepsilon/3$ argument, using the fact that a
single integrable variable is uniformly integrable, which is the second
exercise at the end of this page.

**A working criterion.** Checking the definition directly is rare. The
usual route is a moment bound. If $\sup_n \mathbb{E}|X_n|^p < \infty$ for
some $p > 1$, then on $\{|X_n| > M\}$ we have
$|X_n| \le |X_n|^p/M^{p-1}$, so

$$\sup_n \mathbb{E}\bigl[|X_n|\mathbf{1}\{|X_n| > M\}\bigr] \le \frac{\sup_n \mathbb{E}|X_n|^p}{M^{p-1}} \to 0$$

More generally, the de la Vallée-Poussin criterion replaces $|x|^p$ by any
$G$ with $G(x)/x \to \infty$. The criterion fails at $p = 1$, and the
spike $X_n = n\mathbf{1}_{(0, 1/n)}$ on $((0, 1), \lambda)$ shows why:
$\mathbb{E}|X_n| = 1$ for all $n$, yet
$\mathbb{E}[X_n\mathbf{1}\{X_n > M\}] = 1$ whenever $n > M$.

**An application: the mean absolute error of a sample mean.** Let
$X_1, X_2, \dots$ be independent with mean $\mu$ and variance
$\sigma^2 \in (0, \infty)$, and set $W_n = \sqrt{n}(\bar X_n - \mu)$. The
central limit theorem gives $W_n \xrightarrow{d} \sigma Z$. Does
$\mathbb{E}|W_n| \to \sigma\,\mathbb{E}|Z| = \sigma\sqrt{2/\pi}$? The
theorem needs convergence in probability, and the central limit theorem
gives only convergence in distribution. The Skorokhod representation from
the previous chapter's postgraduate tier closes the gap. Couple
$W_n' \stackrel{d}{=} W_n$ with $W_n' \to \sigma Z'$ almost surely.
Uniform integrability depends only on the laws, and
$\sup_n \mathbb{E}[W_n^2] = \sigma^2 < \infty$ gives it by the criterion
with $p = 2$. Vitali then gives $\mathbb{E}|W_n| = \mathbb{E}|W_n'| \to
\sigma\sqrt{2/\pi} \approx 0.798\,\sigma$. Without a second moment, this
argument has nothing to stand on.

## Hölder, Minkowski, and the log-convexity of moments

The core tier stated Hölder's and Minkowski's inequalities. Both follow
from one numerical fact.

**Young's inequality.** For $a, b \ge 0$ and conjugate exponents
$1/p + 1/q = 1$ with $p > 1$, $ab \le a^p/p + b^q/q$. For $a, b > 0$ this
is concavity of the logarithm:
$\log(a^p/p + b^q/q) \ge \tfrac1p\log a^p + \tfrac1q\log b^q = \log(ab)$.

**Hölder.** If $\|X\|_p$ or $\|Y\|_q$ is zero, the corresponding variable
is zero almost surely and there is nothing to prove. Otherwise set
$U = |X|/\|X\|_p$ and $V = |Y|/\|Y\|_q$. Young gives
$\mathbb{E}[UV] \le \mathbb{E}[U^p]/p + \mathbb{E}[V^q]/q = 1/p + 1/q =
1$, which is $\mathbb{E}|XY| \le \|X\|_p\|Y\|_q$. Equality in Young holds
exactly when $a^p = b^q$, so equality in Hölder needs $|X|^p$ and $|Y|^q$
proportional.

**Minkowski.** Let $p \ge 1$. The case $p = 1$ is the triangle inequality
for $|\cdot|$, so take $p > 1$. First,
$|X + Y|^p \le 2^{p-1}(|X|^p + |Y|^p)$ by convexity, so $X + Y \in L^p$.
If $\mathbb{E}|X + Y|^p = 0$ there is nothing to prove. Otherwise write
$|X + Y|^p \le |X|\,|X + Y|^{p-1} + |Y|\,|X + Y|^{p-1}$ and apply Hölder
to each term with the exponents $p$ and $q = p/(p-1)$. Since
$\bigl\||X + Y|^{p-1}\bigr\|_q = (\mathbb{E}|X + Y|^p)^{(p-1)/p}$,

$$\mathbb{E}|X + Y|^p \le \bigl(\|X\|_p + \|Y\|_p\bigr)\,\bigl(\mathbb{E}|X + Y|^p\bigr)^{(p-1)/p}$$

Divide by the last factor, which is positive and, by the first step,
finite.

**Log-convexity.** For $0 < p_0 < p_1$ and $p = (1 - \theta)p_0 +
\theta p_1$ with $\theta \in (0, 1)$, Hölder with exponents
$1/(1 - \theta)$ and $1/\theta$ applied to
$|X|^{(1-\theta)p_0} \cdot |X|^{\theta p_1}$ gives

$$\mathbb{E}|X|^p \le \bigl(\mathbb{E}|X|^{p_0}\bigr)^{1-\theta}\bigl(\mathbb{E}|X|^{p_1}\bigr)^{\theta}$$

So $p \mapsto \log \mathbb{E}|X|^p$ is convex. One consequence is the
interpolation bound $\mathbb{E}|X|^2 \le (\mathbb{E}|X|)^{1/2}
(\mathbb{E}|X|^3)^{1/2}$, which controls a second moment by the first
and third. Log-convexity also gives Lyapunov's inequality.
The convex function $p \mapsto \log \mathbb{E}|X|^p$ vanishes at $p = 0$,
so its chord slope from the origin, $\tfrac1p \log \mathbb{E}|X|^p =
\log \|X\|_p$, increases with $p$. That is the monotonicity of
$\|X\|_p$ noted in the core tier.

**The nesting needs finite total mass.** On $([1, \infty), \lambda)$, the
function $1/x$ has $\int_1^\infty x^{-2}\,dx = 1$ but
$\int_1^\infty x^{-1}\,dx = \infty$, so it is in $L^2$ and not in $L^1$.
On $((0, 1), \lambda)$, the function $x^{-1/2}$ is in $L^1$ and not in
$L^2$. Only the second behaviour is possible on a probability space.

## Characteristic functions beyond the statement

The core tier stated uniqueness and Lévy's continuity theorem. This
section proves uniqueness, settles the Cauchy sample mean promised on the
undergraduate tier, and gives the counterexamples that show where each
hypothesis matters.

**Basic properties.** $\varphi_X(0) = 1$ and $|\varphi_X| \le 1$.
$\varphi_X$ is uniformly continuous, because
$|\varphi_X(t + h) - \varphi_X(t)| \le \mathbb{E}|e^{ihX} - 1|$, which does
not depend on $t$ and tends to zero by bounded convergence. If
$\mathbb{E}|X|^k < \infty$, dominated convergence applied to difference
quotients, with $|e^{ihx} - 1| \le |hx|$ as the dominating bound, gives
$\varphi_X^{(k)}(0) = i^k\,\mathbb{E}[X^k]$.

**Uniqueness, via Gaussian smoothing.** Let $Z \sim N(0, 1)$ be independent
of $X$, and let $\sigma > 0$. The only input is the Gaussian's own Fourier
transform, $\int e^{isu}\phi(u)\,du = e^{-s^2/2}$, which by scaling gives
$\frac{1}{2\pi}\int e^{itv}e^{-\sigma^2 t^2/2}\,dt = \sigma^{-1}\phi(v/\sigma)$.
Fubini's theorem applies because the integrand is bounded by the
integrable $e^{-\sigma^2 t^2/2}$, so

$$\frac{1}{2\pi}\int_{-\infty}^{\infty} e^{-itx}\varphi_X(t)\,e^{-\sigma^2 t^2/2}\,dt = \mathbb{E}\left[\frac{1}{2\pi}\int_{-\infty}^{\infty} e^{it(X - x)}e^{-\sigma^2 t^2/2}\,dt\right] = \mathbb{E}\left[\frac{1}{\sigma}\,\phi\!\left(\frac{x - X}{\sigma}\right)\right]$$

By the previous chapter's convolution lemma, the right-hand side is the
density of $X + \sigma Z$. The left-hand side is computed from
$\varphi_X$ alone. So $\varphi_X$ determines the law of $X + \sigma Z$ for
every $\sigma > 0$. As $\sigma \to 0$, $X + \sigma Z \to X$ almost surely,
hence in distribution, so $\varphi_X$ determines the law of $X$. The
convolution lemma is doing the work: smoothing by independent noise makes
a density exist, and the density is where an inversion formula can act.

With uniqueness in hand, one quick consequence: $\varphi_{-X}(t) =
\overline{\varphi_X(t)}$, so $\varphi_X$ is real exactly when
$X \stackrel{d}{=} -X$.

**The Cauchy sample mean.** The standard Cauchy law has
$\varphi(t) = e^{-|t|}$. For $\bar X_n$ of $n$ independent copies,

$$\varphi_{\bar X_n}(t) = \varphi(t/n)^n = e^{-n|t|/n} = e^{-|t|}$$

By uniqueness, $\bar X_n$ is standard Cauchy for every $n$. Averaging
gains nothing at all.

**Lévy's theorem needs continuity of the limit at zero.** Let
$X_n \sim N(0, n)$. Then $\varphi_{X_n}(t) = e^{-nt^2/2}$, which tends to 1
at $t = 0$ and to 0 elsewhere. The limit exists everywhere and is not
continuous at 0, and indeed $X_n$ has no limit in distribution:
$P(|X_n| \le M) \to 0$ for every $M$, so the mass escapes to infinity. In
the proof of Lévy's theorem, continuity of the limit at zero is what
supplies tightness, and this sequence is not tight.

**A differentiable characteristic function without a mean.** The converse
of the derivative property fails at $k = 1$. Let $X$ be symmetric with
$P(|X| > x) = e/(x \log x)$ for $x \ge e$, and $P(|X| \le e) = 0$. Then
$\mathbb{E}|X| = e + \int_e^\infty e/(x\log x)\,dx = \infty$, since
$\log\log x$ diverges. Yet $\varphi$ is differentiable at 0. It is real
by symmetry, and using $1 - \cos u \le \min(2, u^2/2)$ with the split at
$|X| = 1/t$,

$$0 \le 1 - \varphi(t) \le \frac{t^2}{2}\,\mathbb{E}\bigl[X^2\mathbf{1}\{|X| \le 1/t\}\bigr] + 2P(|X| > 1/t)$$

For small $t > 0$ the second term is $2e\,t/\log(1/t)$. For the first,
$\mathbb{E}[X^2\mathbf{1}\{|X| \le A\}] \le \int_0^A 2x\,P(|X| > x)\,dx =
e^2 + 2e\int_e^A dx/\log x$, which is of order $A/\log A$. With $A = 1/t$
the first term is also of order $t/\log(1/t)$. So
$(1 - \varphi(t))/t \to 0$, and $\varphi'(0) = 0$. The tail is Durrett's
Exercise 2.2.5, symmetrised.

The example matters because of a theorem of E. J. G. Pitman (1956),
worked in Durrett's Exercise 3.3.14: $\bar X_n$ converges in probability
to some constant if and only if $\varphi$ is differentiable at 0, and the
constant is then $-i\varphi'(0)$. So this law satisfies the weak law of
large numbers, $\bar X_n \xrightarrow{p} 0$, with no mean to converge to,
and differentiability at 0 is strictly weaker than
$\mathbb{E}|X| < \infty$. Feller's criterion states the same boundary in
terms of the tail: the weak law holds with limit $a$ exactly when
$x\,P(|X| > x) \to 0$ and $\mathbb{E}[X\mathbf{1}\{|X| \le x\}] \to a$ as
$x \to \infty$.

## The moment problem: two proofs of indeterminacy

The core tier cited Heyde's lognormal family. The proof is a single change
of variables, and a second construction, a discrete law with the same
moments, is more striking still. Both appear in Durrett's §3.3.5.

**Heyde's family.** Let $f_0$ be the standard lognormal density, the law of
$e^Z$, so $\mathbb{E}[X^k] = \mathbb{E}[e^{kZ}] = e^{k^2/2}$. For
$|a| \le 1$, set $f_a(x) = f_0(x)\bigl(1 + a\sin(2\pi\log x)\bigr)$, which
is non-negative. It suffices to show
$\int_0^\infty x^k f_0(x)\sin(2\pi\log x)\,dx = 0$ for every integer
$k \ge 0$. Substitute $x = e^y$:

$$\int_{-\infty}^{\infty} e^{ky}\phi(y)\sin(2\pi y)\,dy = e^{k^2/2}\int_{-\infty}^{\infty}\phi(y - k)\sin(2\pi y)\,dy = e^{k^2/2}\,\mathbb{E}\bigl[\sin(2\pi(Z + k))\bigr]$$

using $e^{ky}\phi(y) = e^{k^2/2}\phi(y - k)$. Because $k$ is an integer,
$\sin(2\pi(Z + k)) = \sin(2\pi Z)$, an odd function of a symmetric
variable, with expectation 0. The case $k = 0$ shows $f_a$ integrates to
1. Every $f_a$ has the lognormal's moments.

**A discrete law with the same moments.** Let $Y$ take the value $e^n$ for
$n \in \mathbb{Z}$ with probability $e^{-n^2/2}/c$, where
$c = \sum_n e^{-n^2/2}$. For an integer $k$,

$$\mathbb{E}[Y^k] = \frac{1}{c}\sum_{n \in \mathbb{Z}} e^{kn - n^2/2} = \frac{e^{k^2/2}}{c}\sum_{n \in \mathbb{Z}} e^{-(n - k)^2/2} = e^{k^2/2}$$

since shifting the summation index by the integer $k$ does not change the
sum. So a purely atomic law, supported on a discrete set, has exactly the
moments of the absolutely continuous lognormal. The moment sequence cannot
even detect which part of the Lebesgue decomposition a law belongs to.

**Why a finite moment generating function forces determinacy.** If
$M_X(t) < \infty$ for $|t| < t_0$, then $\mathbb{E}[e^{t|X|}] < \infty$ in
the same range, and the moments satisfy $\mathbb{E}|X|^k \le k!\,
t^{-k}\mathbb{E}[e^{t|X|}]$. That growth makes the Taylor series of
$\varphi_X$ converge on a disc of fixed radius around every real point.
So $\varphi_X$ is determined on all of $\mathbb{R}$ by its derivatives at
0, which are the moments, and uniqueness finishes the argument. The
lognormal's moments $e^{k^2/2}$ grow too fast for this, as the failed
Carleman condition in the core tier also records.

**What determinacy buys.** If $\mathbb{E}[X_n^k] \to \mathbb{E}[X^k]$ for
every $k$ and the law of $X$ is moment-determinate, then
$X_n \xrightarrow{d} X$. Bounded second moments give tightness. Uniform
integrability of $X_n^k$, from bounded $2k$th moments, passes each moment
to every subsequential limit. Determinacy identifies the limit. This
method of moments proves the central limit theorem for some dependent
sequences and the semicircle law for random matrices, both settings where
characteristic functions are awkward.

## Three exercises, with proofs

These results are used later in the book and are standard qualifying
examination material.

**Exercise 1: tail sums and integrability.** Show
$\sum_{n \ge 1} P(|X| \ge n) \le \mathbb{E}|X| \le 1 + \sum_{n \ge 1}
P(|X| \ge n)$.

*Proof.* $\mathbb{E}|X| = \int_0^\infty P(|X| > x)\,dx =
\sum_{n \ge 1}\int_{n-1}^{n} P(|X| > x)\,dx$. On $[n-1, n)$,
$P(|X| \ge n) \le P(|X| > x) \le P(|X| \ge n - 1)$. Sum over $n$. $\square$

For independent, identically distributed $X_n$, the Borel-Cantelli lemmas
turn this into: $\mathbb{E}|X_1| < \infty$ if and only if
$P(|X_n| \ge n \text{ infinitely often}) = 0$. That equivalence is why the
strong law of large numbers in [Large samples](/book/12-large-samples)
needs exactly a finite mean.

**Exercise 2: one integrable variable is uniformly integrable.** Show that
if $X \in L^1$, then for every $\varepsilon > 0$ there is $\delta > 0$ with
$\mathbb{E}[|X|\mathbf{1}_A] < \varepsilon$ whenever $P(A) < \delta$.

*Proof.* By dominated convergence,
$\mathbb{E}[|X|\mathbf{1}\{|X| > M\}] \to 0$, so choose $M$ with this
below $\varepsilon/2$. Then
$\mathbb{E}[|X|\mathbf{1}_A] \le \mathbb{E}[|X|\mathbf{1}\{|X| > M\}] +
M\,P(A) < \varepsilon/2 + M\delta$. Take $\delta = \varepsilon/(2M)$.
$\square$

**Exercise 3: the Paley-Zygmund inequality.** For $X \ge 0$ with
$0 < \mathbb{E}[X^2] < \infty$ and $\theta \in [0, 1]$, show
$P(X > \theta\,\mathbb{E}[X]) \ge (1 - \theta)^2(\mathbb{E}[X])^2 /
\mathbb{E}[X^2]$.

*Proof.* Split $\mathbb{E}[X]$ at the event $A = \{X > \theta\,
\mathbb{E}[X]\}$. On $A^c$, $X \le \theta\,\mathbb{E}[X]$. On $A$, apply
Cauchy-Schwarz:

$$\mathbb{E}[X] = \mathbb{E}[X\mathbf{1}_{A^c}] + \mathbb{E}[X\mathbf{1}_A] \le \theta\,\mathbb{E}[X] + \sqrt{\mathbb{E}[X^2]\,P(A)}$$

Rearrange and square. $\square$

Markov and Chebyshev bound a tail from above. Paley-Zygmund bounds it from
below, and it is the standard tool for showing that a random quantity is
large with positive probability, which the second moment method of random
graph theory uses constantly.

## Further reading

- [Durrett, *Probability: Theory and Examples*](https://services.math.duke.edu/~rtd/PTE/PTE5_011119.pdf),
  sections 1.4 to 1.6, 3.3, and 4.6. The integral and its limit theorems,
  characteristic functions with inversion and the moment problem in
  §3.3.5, and uniform integrability, with many exercises.
- [Norris, *Probability and Measure*](https://www.statslab.cam.ac.uk/~james/Lectures/pm.pdf),
  chapters 3, 4, 6, and 7. A concise route through integration,
  $L^p$ inequalities, convergence in $L^1$ with uniform integrability, and
  Fourier transforms.
- [Tao, *An Introduction to Measure Theory*](https://terrytao.files.wordpress.com/2012/12/gsm-126-tao5-measure-book.pdf),
  sections 1.3 to 1.5. The Lebesgue integral, abstract integration, and a
  careful comparison of modes of convergence, including why each
  convergence theorem needs its hypothesis.
- [MIT 18.175 Theory of Probability](https://ocw.mit.edu/courses/18-175-theory-of-probability-spring-2014/).
  Graduate lecture notes following Durrett, useful for a second
  presentation of characteristic functions and weak convergence.
