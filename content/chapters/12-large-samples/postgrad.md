---
tier: postgrad
minutes: 25
sources:
  - "Casella & Berger §5.5"
  - "Marden ch. 8–9"
questions:
  - q: "State Kolmogorov's strong law of large numbers and explain why it needs a weaker moment condition than the weak law's Chebyshev proof."
    a: "For $X_1, X_2, \\dots$ i.i.d., Kolmogorov's strong law says $\\bar X_n \\to \\mu$ almost surely if and only if $\\mathbb{E}|X_1| < \\infty$, with $\\mu = \\mathbb{E}[X_1]$. The undergraduate tier's proof of the weak law applied Chebyshev's inequality, which needs a finite variance to be a finite bound at all. Kolmogorov's proof instead truncates the variables and controls the truncated sum with Kolmogorov's maximal inequality and Kronecker's lemma, an argument that never uses a second moment. The stronger almost-sure conclusion, remarkably, needs a weaker hypothesis than the weaker in-probability conclusion did under the Chebyshev argument; the gap was in that specific proof, not in what is true."
  - q: "Explain the Lindeberg condition and why it rules out one term dominating a sum."
    a: "For independent, mean-zero $X_{n,1}, \\dots, X_{n,n}$ with variances $\\sigma_{n,i}^2$ summing to $s_n^2$, the Lindeberg condition requires $s_n^{-2}\\sum_i \\mathbb{E}[X_{n,i}^2 \\mathbb{1}\\{|X_{n,i}| > \\varepsilon s_n\\}] \\to 0$ for every $\\varepsilon > 0$. This is a statement that each term's contribution to the total variance, restricted to the event that the term is large relative to the whole sum's scale, becomes negligible. If a single $X_{n,1}$ carried, say, 90% of $s_n^2$ on its own, that term's contribution to the Lindeberg sum would not vanish, because a fixed fraction of its variance sits on values comparable to $s_n$. The condition is exactly what is needed to guarantee no individual term can single-handedly determine the limiting shape."
  - q: "State the Berry-Esseen bound and explain what it adds beyond the central limit theorem's statement."
    a: "For i.i.d. $X_1, \\dots, X_n$ with $\\mathbb{E}|X_1-\\mu|^3 = \\rho < \\infty$, $\\sup_x |P(\\sqrt n(\\bar X_n - \\mu)/\\sigma \\le x) - \\Phi(x)| \\le C\\rho/(\\sigma^3\\sqrt n)$ for a universal constant $C$. The central limit theorem only says this supremum goes to 0; Berry-Esseen gives an explicit, non-asymptotic rate, $O(n^{-1/2})$, with a constant that grows with the population's third absolute moment. It turns the undergraduate tier's informal caveat, that skewed populations need larger $n$, into an actual number: $\\rho$ measures the skewness, and it appears directly in the bound."
  - q: "Why is a nonparametric restriction, such as requiring finite variance, still a real assumption rather than an assumption-free default?"
    a: "Restricting the model to distributions with $\\sigma^2 < \\infty$ excludes anything with tails behaving like a power law with exponent at most 2, such as a Cauchy or certain Pareto distributions. That restriction can fail in practice, for instance with some financial return series or heavy-tailed network traffic measurements, and when it fails the weak law's and central limit theorem's conclusions do not merely weaken, they become false, since the properly normalised limit is a stable law rather than a normal one. Calling a model nonparametric describes the dimension of $\\Theta$, not the absence of conditions on it."
---

The undergraduate tier proved two theorems under conveniences that made the
proofs tractable: a moment-generating function assumed to exist near 0, and
observations assumed identical as well as independent. Both proofs are
correct, but neither traces the boundary of what is actually true. This
tier replaces the working proofs with the general theory, states the
sharpest common versions of both theorems, and gives you a rate.

## What you already know

- $\bar X_n \xrightarrow{p} \mu$ for i.i.d. data with finite mean and
  variance, by Chebyshev's inequality applied to $\bar X_n$.
- $\sqrt n(\bar X_n - \mu)/\sigma \xrightarrow{d} N(0,1)$, proved for
  variables whose moment-generating function exists near 0.
- Convergence in probability and in distribution, and that the first implies
  the second but not conversely.
- Slutsky's theorem, and the delta method for a transformation $g$ with
  $g'(\theta) \ne 0$.
- A characteristic function $\varphi_X(t) = \mathbb{E}[e^{itX}]$ exists for
  every distribution, unlike a moment-generating function.

## Modes of convergence

Four notions of "the sequence $X_n$ approaches $X$" are in circulation, and
they are not equivalent.

$X_n \to X$ **almost surely** if $P(\lim_{n\to\infty} X_n = X) = 1$: the set
of outcomes on which the ordinary sequence of real numbers $X_n(\omega)$
fails to converge has probability 0.

$X_n \to X$ **in probability** if for every $\varepsilon > 0$,
$P(|X_n - X| > \varepsilon) \to 0$, as defined at the undergraduate tier.

$X_n \to X$ **in $L^p$**, for $p \ge 1$, if $\mathbb{E}|X_n - X|^p \to 0$.

$X_n \to X$ **in distribution** if $F_n(x) \to F(x)$ at every continuity
point of $F$.

The implications run in one direction: almost sure convergence implies
convergence in probability, which implies convergence in distribution;
$L^p$ convergence also implies convergence in probability, via Markov's
inequality applied to $|X_n - X|^p$. None of the reverse implications hold
in general.

**Probability does not imply almost sure.** On the sample space $[0,1]$
with Lebesgue measure, define $X_n = \mathbb{1}_{A_n}$ where the sets $A_n$
are intervals of shrinking length that sweep repeatedly across $[0,1]$: for
instance $A_1 = [0,1]$, $A_2 = [0,\tfrac12]$, $A_3 = [\tfrac12,1]$,
$A_4 = [0,\tfrac13]$, and so on, with lengths tending to 0. Then
$P(|X_n| > \varepsilon) \to 0$, so $X_n \xrightarrow{p} 0$. But for every
$\omega \in [0,1]$, infinitely many $A_n$ contain $\omega$ and infinitely
many do not, so $X_n(\omega)$ does not converge at all: almost sure
convergence fails everywhere.

**Probability does not imply $L^1$.** Let $X_n$ take the value $n$ with
probability $1/n$ and 0 otherwise. Then $P(|X_n| > \varepsilon) \le 1/n \to
0$, so $X_n \xrightarrow{p} 0$, but $\mathbb{E}|X_n| = n \cdot (1/n) = 1$
for every $n$, which does not go to 0.

One implication is worth naming on its own, because it is used constantly:
if $X_n \xrightarrow{d} c$ for a constant $c$, then $X_n \xrightarrow{p} c$.
Convergence in distribution to a genuinely random limit carries no such
promotion, which is exactly the content of the undergraduate tier's
counterexample with $X_n = -X$.

## Kolmogorov's strong law of large numbers

**Theorem.** For i.i.d. $X_1, X_2, \dots$, $\bar X_n \to \mu$ almost surely
for some finite $\mu$ if and only if $\mathbb{E}|X_1| < \infty$, in which
case $\mu = \mathbb{E}[X_1]$.

The proof does not go through Chebyshev, which needs a second moment. It
truncates each $X_i$ at a growing threshold, controls the truncated series
using Kolmogorov's maximal inequality, an extension of Chebyshev's
inequality to the maximum of partial sums, and then invokes Kronecker's
lemma to transfer convergence of a certain series to convergence of the
Cesàro averages $\bar X_n$. The conclusion is both stronger, almost sure
rather than in-probability, and requires a weaker hypothesis, a finite mean
rather than a finite variance, than the undergraduate tier's argument. That
combination is possible because Chebyshev's inequality was never the
tightest tool available; it was the most elementary one.

## The Lindeberg-Feller central limit theorem

The undergraduate tier's proof needed identically distributed terms and a
moment-generating function. Neither restriction is necessary.

**Setup.** For each $n$, let $X_{n,1}, \dots, X_{n,n}$ be independent
random variables (not required to be identically distributed, and allowed
to change with $n$) with $\mathbb{E}[X_{n,i}] = 0$ and
$\operatorname{Var}(X_{n,i}) = \sigma_{n,i}^2$. Write
$s_n^2 = \sum_{i=1}^n \sigma_{n,i}^2$.

**Lindeberg condition.** For every $\varepsilon > 0$,

$$\frac{1}{s_n^2}\sum_{i=1}^{n} \mathbb{E}\Bigl[X_{n,i}^2 \, \mathbb{1}\{|X_{n,i}| > \varepsilon s_n\}\Bigr] \to 0$$

**Theorem.** Under the Lindeberg condition,
$s_n^{-1}\sum_{i=1}^n X_{n,i} \xrightarrow{d} N(0,1)$.

The condition says that each term's variance, restricted to the event where
that term is large relative to the overall scale $s_n$, contributes a
vanishing share of the total variance. It fails exactly when one term can
dominate: if $\sigma_{n,1}^2/s_n^2$ stays bounded away from 0 while
$X_{n,1}$ has a fixed non-normal distribution, that one term determines the
limit and the sum is not asymptotically normal at all. The classical i.i.d.
central limit theorem is the special case $X_{n,i} = (X_i - \mu)/\sigma$ for
every $n$, where the Lindeberg condition follows from finite variance alone
via dominated convergence, with no need for a moment-generating function.
The proof of the general theorem goes through characteristic functions,
which exist for every distribution with no moment condition at all, sidestepping the
undergraduate proof's dependence on an object that not every distribution
has.

## Continuous mapping and a gap it closes

**Theorem.** If $X_n \xrightarrow{d} X$ and $g$ is continuous on a set that
carries probability 1 under $X$'s law, then $g(X_n) \xrightarrow{d} g(X)$.
The same statement holds for convergence in probability with $g$ continuous
everywhere.

This licenses a step the undergraduate tier's proof of Slutsky's
consequence left implicit: $S_n^2 \xrightarrow{p} \sigma^2$ follows from the
weak law applied to $n^{-1}\sum X_i^2$ and to $\bar X_n^2$, and then
$S_n \xrightarrow{p} \sigma$ follows by applying continuous mapping with
$g(x) = \sqrt x$, continuous on $(0,\infty)$.

## The delta method when the derivative vanishes

If $g'(\theta) = 0$ but $g''(\theta) \ne 0$, the first-order delta method
degenerates to a variance of 0, which is not the right limit. A
second-order Taylor expansion gives

$$g(\hat\theta_n) - g(\theta) \approx \frac{1}{2}g''(\theta)(\hat\theta_n - \theta)^2$$

Squaring the central-limit statement
$\sqrt n(\hat\theta_n - \theta) \xrightarrow{d} N(0,\sigma^2)$ and applying
continuous mapping with $g(x) = x^2$ gives
$n(\hat\theta_n - \theta)^2 \xrightarrow{d} \sigma^2 \chi^2_1$, so

$$n\bigl(g(\hat\theta_n) - g(\theta)\bigr) \xrightarrow{d} \frac{g''(\theta)\sigma^2}{2}\chi^2_1$$

The change of normalising sequence is the point: $n\bigl(g(\hat\theta_n)-g(\theta)\bigr)$
has a non-degenerate limit, so $g(\hat\theta_n)-g(\theta)$ is $O_p(n^{-1})$.
That error shrinks faster than the usual $O_p(n^{-1/2})$, and the limit is a
scaled chi-square rather than a normal, hence skewed rather than symmetric.
Applying the first-order formula here would silently report a standard error
of 0 for a quantity that is not known with infinite precision; the right
normaliser is $n$, not $\sqrt n$.

## Berry-Esseen: a rate for the central limit theorem

**Theorem.** For i.i.d. $X_1, \dots, X_n$ with $\mathbb{E}|X_1-\mu|^3 = \rho < \infty$,

$$\sup_{x \in \mathbb{R}} \left| P\!\left(\frac{\sqrt n(\bar X_n - \mu)}{\sigma} \le x\right) - \Phi(x) \right| \le \frac{C\rho}{\sigma^3\sqrt n}$$

for a universal constant $C$ (the best known value is close to 0.4748, due
to Shevtsova). This converts the central limit theorem's qualitative claim
into a quantitative one: the approximation error is $O(n^{-1/2})$, and the
constant in front grows with $\rho/\sigma^3$, a standardised third moment
that measures skewness. This is the precise content behind the school and
undergraduate tiers' caveat that a more skewed population needs a larger
$n$.

## Where the conditions bite

**A single dominant term breaks the Lindeberg-Feller theorem.** Take
$X_{n,1} = \sqrt{n-1}\,R$, where $R$ is $\pm 1$ with probability $1/2$ each,
and $X_{n,2}, \dots, X_{n,n}$ i.i.d. with mean 0 and variance 1, all
independent. Then $s_n^2 = 2(n-1)$, but $X_{n,1}$'s variance is $n - 1$, a
fixed half of $s_n^2$ that never vanishes: the Lindeberg condition fails. The
standardised sum converges to $(R + Z)/\sqrt 2$ with $Z \sim N(0,1)$, a
two-humped mixture rather than a normal, because $X_{n,1}$'s own shape
survives the averaging. Had $X_{n,1}$ been normal, the limit would still be
normal: Lindeberg is sufficient, and only necessary once every term is
negligible.

**Infinite variance replaces the normal limit with a stable law.** If
$\sigma^2 = \infty$ but the tail of $X$ decays like $|x|^{-\alpha}$ for
$\alpha \in (0,2)$, no centring and scaling by $\sqrt n$ produces a normal
limit. The correct scaling is $n^{1/\alpha}$, and the limit is an
$\alpha$-stable distribution, of which the normal ($\alpha = 2$) is the
special case with finite variance. The Cauchy distribution
($\alpha = 1$) is the extreme case at the boundary of what "no averaging
helps at all" looks like, matching the undergraduate tier's example.

**A vanishing derivative silently invalidates the first-order delta
method.** Reporting the ordinary delta-method variance when $g'(\theta) = 0$
gives a standard error of 0, which reads as certainty about a quantity whose
error is $O_p(n^{-1})$: faster than $O_p(n^{-1/2})$, with a skewed limiting
distribution after scaling by $n$.

## Stepping up

Every result on this tier still starts from a single sequence of real- or
vector-valued observations, converging to a single fixed limit at a rate
this tier can name. Research pushes on both halves of that sentence. What
happens when the object of interest is not one number but a vector whose
dimension grows with $n$, so that "converges" has to hold uniformly over an
entire class of regions at once? What happens when there is no fixed $n$ to
take a limit at, because the data arrive one at a time and you want a
guarantee that holds at every stopping time you might choose? And what
replaces the central limit theorem's asymptotic normality when the object
being bounded is not a single average but the worst case over an entire
class of functions, as in a generalisation bound? The research tier follows
each of these threads, including into machine learning, where evaluation
scores, sequential experiments, and generalisation bounds all lean on some
version of this chapter's machinery.
