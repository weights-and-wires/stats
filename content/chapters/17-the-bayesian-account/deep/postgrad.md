---
tier: postgrad
minutes: 32
sources:
  - title: "Lehmann and Casella, Theory of Point Estimation, 2nd edition, chapters 4 and 5"
    url: "https://link.springer.com/book/10.1007/b98854"
  - title: "James and Stein (1961), Estimation with quadratic loss"
    url: "https://projecteuclid.org/proceedings/berkeley-symposium-on-mathematical-statistics-and-probability/Proceedings-of-the-Fourth-Berkeley-Symposium-on-Mathematical-Statistics-and/Chapter/Estimation-with-Quadratic-Loss/bsmsp/1200512173"
  - title: "Stein (1956), Inadmissibility of the usual estimator for the mean of a multivariate normal distribution"
    url: "https://projecteuclid.org/ebooks/berkeley-symposium-on-mathematical-statistics-and-probability/Proceedings-of-the-Third-Berkeley-Symposium-on-Mathematical-Statistics-and/chapter/Inadmissibility-of-the-Usual-Estimator-for-the-Mean-of-a/bsmsp/1200501656"
  - title: "Stein (1981), Estimation of the mean of a multivariate normal distribution"
    url: "https://doi.org/10.1214/aos/1176345632"
  - title: "Brown (1971), Admissible estimators, recurrent diffusions, and insoluble boundary value problems"
    url: "https://doi.org/10.1214/aoms/1177693318"
  - title: "van der Vaart, Asymptotic Statistics, chapter 10"
    url: "https://www.cambridge.org/core/books/asymptotic-statistics/A3C7DAD3F7E66A1FA60E9C8FE132EE1D"
  - title: "Kleijn and van der Vaart (2012), The Bernstein-von Mises theorem under misspecification"
    url: "https://projecteuclid.org/journals/electronic-journal-of-statistics/volume-6/issue-none/The-Bernstein-Von-Mises-theorem-under-misspecification/10.1214/12-EJS675.full"
  - title: "Diaconis and Freedman (1986), On the consistency of Bayes estimates"
    url: "https://doi.org/10.1214/aos/1176349830"
  - title: "Stanford STATS 300A, Theory of Statistics"
    url: "https://web.stanford.edu/class/stats300a/"
---

The core tier stated the decision-theoretic results and gave the step that
carries each one. This page writes the proofs out. It proves four lemmas
about Bayes rules, including the one that says an unbiased estimator is
almost never Bayes and a finite-parameter complete class theorem. It proves Blyth's method and uses it to show exactly
where the admissibility of the sample mean breaks. It proves Stein's lemma
from first principles and computes the James-Stein risk in closed form. Then
it turns to asymptotics: Doob's consistency theorem, an outline of
Bernstein-von Mises with three failures computed, and a derivation of
Jeffreys' prior that ends in a coverage failure most people do not expect.

## Four lemmas about Bayes rules, with proofs

Throughout, $\Theta$ is a Polish space with its Borel sets, the family
$\{P_\theta\}$ is dominated by a $\sigma$-finite measure $\mu$ with densities
$p(x \mid \theta)$ jointly measurable in $(x,\theta)$, and the loss is
nonnegative. Under these conditions the posterior exists as a regular
conditional distribution of $\theta$ given $X$, and Bayes' formula gives a
version of it. That version is unique only up to sets of marginal probability
zero, a point that matters in the second lemma.

**Lemma 1 (Bayes rules are pointwise minimisers).** Let $m$ be the marginal
distribution of $X$. Suppose that for $m$-almost every $x$, the posterior
expected loss $a \mapsto \mathbb{E}[L(\theta,a) \mid X=x]$ attains its minimum
at $\delta^\pi(x)$, that $\delta^\pi$ is measurable, and that
$r(\pi,\delta^\pi) < \infty$. Then $\delta^\pi$ is Bayes.

*Proof.* The loss is nonnegative, so Tonelli's theorem allows the order of
integration to be exchanged for any rule $\delta$:

$$r(\pi,\delta) = \int \mathbb{E}\big[L(\theta,\delta(x)) \mid X=x\big]\,m(dx) \ \ge\ \int \mathbb{E}\big[L(\theta,\delta^\pi(x)) \mid X=x\big]\,m(dx) = r(\pi,\delta^\pi)$$

with the inequality holding pointwise in $x$. $\square$

The measurability hypothesis is not decoration. For squared error the
minimiser is the posterior mean, which is measurable automatically. For a
general loss one needs a measurable selection theorem, which needs conditions
on the action space, for example that it is compact or Polish with the loss
lower semicontinuous in $a$. The Polish assumption on $\Theta$ does a
different job: it is what makes the posterior exist as a regular conditional
distribution.

**Lemma 2 (two routes to admissibility).** Let $\delta$ be Bayes for $\pi$ with
$r(\pi,\delta) < \infty$.

1. If every other Bayes rule for $\pi$ equals $\delta$ with $P_\theta$-probability
   one for every $\theta$, then $\delta$ is admissible.
2. If $\pi$ gives positive mass to every nonempty open set and every rule with
   finite risk has a risk function continuous in $\theta$, then $\delta$ is
   admissible.

*Proof.* Suppose $\delta'$ dominates $\delta$: $R(\theta,\delta') \le R(\theta,\delta)$
for every $\theta$, with strict inequality at $\theta_1$. Integrating against
$\pi$ gives $r(\pi,\delta') \le r(\pi,\delta)$, so $\delta'$ is also Bayes. In
case 1, $\delta' = \delta$ almost surely under every $P_\theta$, so the two
risk functions are identical, which contradicts the strict inequality at
$\theta_1$. In case 2, continuity gives an open set $U \ni \theta_1$ and an
$\varepsilon > 0$ with $R(\theta,\delta') \le R(\theta,\delta) - \varepsilon$ on
$U$. Then $r(\pi,\delta') \le r(\pi,\delta) - \varepsilon\,\pi(U) < r(\pi,\delta)$,
which contradicts the Bayes property of $\delta$. $\square$

The wording of uniqueness in case 1 is where the measure theory bites. Two
Bayes rules are guaranteed to agree only $m$-almost everywhere. That is enough
when every $P_\theta$ is absolutely continuous with respect to $m$, which holds
when the densities are positive, but not in general. If some $P_{\theta_1}$
charges a set that $m$ does not, two Bayes rules can differ on it and have
different risk at $\theta_1$.

**Lemma 3 (an unbiased estimator is not Bayes).** Under squared error, suppose
$\delta$ is Bayes for a proper prior $\pi$, is unbiased for $\theta$, and
$\mathbb{E}[\theta^2] < \infty$. Then $r(\pi,\delta) = 0$.

*Proof.* Being Bayes, $\delta(X) = \mathbb{E}[\theta \mid X]$ almost surely.
Being unbiased, $\mathbb{E}[\delta(X) \mid \theta] = \theta$. Condition on
each in turn:

$$\mathbb{E}[\theta\,\delta(X)] = \mathbb{E}\big[\theta\,\mathbb{E}[\delta(X) \mid \theta]\big] = \mathbb{E}[\theta^2], \qquad \mathbb{E}[\theta\,\delta(X)] = \mathbb{E}\big[\delta(X)\,\mathbb{E}[\theta \mid X]\big] = \mathbb{E}[\delta(X)^2]$$

Then $r(\pi,\delta) = \mathbb{E}[\delta^2] - 2\mathbb{E}[\theta\delta] + \mathbb{E}[\theta^2] = 0$.
$\square$

In the normal model, $\bar X$ is unbiased with Bayes risk $\sigma^2/n > 0$
under every proper prior, so $\bar X$ is Bayes for no proper prior with a
finite second moment. Tweedie's formula removes that restriction. The
posterior mean is $\bar x + (\sigma^2/n)\,(\log m)'(\bar x)$, with $m$ the
marginal density of $\bar X$, so it equals $\bar x$ for every $\bar x$ only if
$m$ is constant, which no proper prior allows. $\bar X$ is the posterior mean
under the improper flat prior, and it is a limit of Bayes rules. Showing that
such a rule is admissible needs a different tool, which the next section
supplies.

**Lemma 4 (complete class, finite $\Theta$).** Let
$\Theta = \{\theta_1,\dots,\theta_k\}$ and allow randomised rules. Every
admissible rule is Bayes for some prior.

*Proof.* The risk set $S = \{(R(\theta_1,\delta),\dots,R(\theta_k,\delta))\}$,
taken over all randomised rules, is convex, because randomising between two
rules mixes their risk vectors. Let $\delta$ be admissible with risk vector
$r$, and let $Q = \{q : q_i < r_i \text{ for every } i\}$. $Q$ is convex and
disjoint from $S$, since a point of $S$ in $Q$ would be a rule strictly better
than $\delta$ at every $\theta_i$. The separating hyperplane theorem gives a
nonzero vector $\pi$ with $\pi^\top s \ge \pi^\top q$ for all $s \in S$ and
$q \in Q$. Each coordinate of $q$ can be sent to $-\infty$, so every
$\pi_i \ge 0$, and $\pi$ can be scaled to a probability vector. Letting
$q \to r$ gives $\pi^\top s \ge \pi^\top r$ for every $s \in S$, which says
$\delta$ minimises the Bayes risk under $\pi$. $\square$

The prior may put zero mass on some $\theta_i$, and then "Bayes" is a weak
property, which is why Lemma 2 needs uniqueness or full support for the
converse. For infinite $\Theta$ the same argument works only in the limit,
and Wald's complete class theorem, the version the core tier states, says
that admissible rules are limits of Bayes rules.

## Blyth's method, and why dimension two is the edge

**Theorem (Blyth).** Suppose every rule with finite risk has a continuous risk
function. Let $\pi_k$ be a sequence of measures on $\Theta$, not necessarily
finite, with Bayes rules $\delta_k$ of finite Bayes risk, and suppose
$r(\pi_k,\delta) < \infty$ for every $k$. If for every
nonempty open set $U$

$$\frac{r(\pi_k,\delta) - r(\pi_k,\delta_k)}{\pi_k(U)} \to 0$$

then $\delta$ is admissible.

*Proof.* If $\delta'$ dominates $\delta$ with strict inequality at $\theta_1$,
continuity gives $U$ and $\varepsilon$ as in Lemma 2, so
$r(\pi_k,\delta') \le r(\pi_k,\delta) - \varepsilon\,\pi_k(U)$. Since $\delta_k$
is Bayes, $r(\pi_k,\delta_k) \le r(\pi_k,\delta')$. Combining,
$r(\pi_k,\delta) - r(\pi_k,\delta_k) \ge \varepsilon\,\pi_k(U)$, and the ratio
stays above $\varepsilon$, which contradicts the hypothesis. $\square$

**Dimension one.** Let $X \sim N(\theta,1)$ and take $\pi_\tau$ with unnormalised
density $e^{-\theta^2/(2\tau^2)}$, of total mass $\sqrt{2\pi}\,\tau$. The Bayes
rule is $\delta_\tau(x) = \tau^2x/(1+\tau^2)$ with posterior variance
$\tau^2/(1+\tau^2)$, and the rule $X$ has risk 1. So

$$r(\pi_\tau, X) - r(\pi_\tau,\delta_\tau) = \sqrt{2\pi}\,\tau\left(1 - \frac{\tau^2}{1+\tau^2}\right) = \frac{\sqrt{2\pi}\,\tau}{1+\tau^2} \to 0$$

while $\pi_\tau(U)$ increases to the Lebesgue measure of $U$, which is positive.
The ratio tends to zero and $X$ is admissible.

**Dimension two.** Repeat with $X \sim N_2(\theta, I)$ and density
$e^{-\lVert\theta\rVert^2/(2\tau^2)}$, of total mass $2\pi\tau^2$. The
coordinatewise posterior variance is again $\tau^2/(1+\tau^2)$, so the risk
gap per unit of prior mass is $2/(1+\tau^2)$, and

$$r(\pi_\tau, X) - r(\pi_\tau,\delta_\tau) = \frac{2 \cdot 2\pi\tau^2}{1+\tau^2} \to 4\pi$$

This does not vanish, so the ratio tends to $4\pi/\text{area}(U)$ and Blyth's
method fails with this sequence. It does not fail because $X$ is inadmissible
in the plane. Stein (1956) showed $X$ is admissible for $p \le 2$ and
inadmissible for $p \ge 3$, and the proof for $p = 2$ needs a sequence of
priors that flattens out more slowly than the Gaussian sequence, with a
logarithmic profile (Lehmann and Casella, section 5.7). Brown (1971) found the underlying reason. For the
multivariate normal mean, a generalised Bayes estimator is admissible, under
regularity conditions, exactly when an associated diffusion is recurrent, and for the flat prior that
diffusion is Brownian motion. Brownian motion is recurrent in one and two
dimensions and transient from three on. The Stein threshold is the
continuous version of Pólya's theorem on random walks.

**The minimax companion.** If $\delta$ is Bayes for $\pi$ and
$R(\theta,\delta) \le r(\pi,\delta)$ for every $\theta$, then $\delta$ is
minimax, since for any $\delta'$,
$\sup_\theta R(\theta,\delta') \ge r(\pi,\delta') \ge r(\pi,\delta) \ge \sup_\theta R(\theta,\delta)$.
For $X \sim \text{Binomial}(n,\theta)$ the prior $\text{Beta}(\sqrt n/2, \sqrt n/2)$
gives $\delta(X) = (X + \sqrt n/2)/(n + \sqrt n)$. Its variance is
$n\theta(1-\theta)/(n+\sqrt n)^2$ and its bias is $\sqrt n(1/2-\theta)/(n+\sqrt n)$.
The sum of the variance and the squared bias is

$$R(\theta,\delta) = \frac{n\big[\theta(1-\theta) + (1/2-\theta)^2\big]}{(n+\sqrt n)^2} = \frac{1}{4(1+\sqrt n)^2}$$

which is constant, so $\delta$ is minimax. At $n = 16$ its risk is $0.0100$,
against a worst case of $1/64 \approx 0.0156$ for $X/n$. The price is paid near
the edges: $X/n$ has smaller risk whenever $\theta(1-\theta) < 0.16$, that is,
for $\theta < 0.2$ or $\theta > 0.8$.

## Stein's lemma and the James-Stein risk, in full

**Lemma (Stein).** Let $Z \sim N(0,1)$ and let $g$ be absolutely continuous
with $\mathbb{E}|g'(Z)| < \infty$. Then $\mathbb{E}[Z g(Z)] = \mathbb{E}[g'(Z)]$.

*Proof.* The standard normal density satisfies $\phi'(z) = -z\phi(z)$, so
$\phi(z) = \int_z^\infty t\phi(t)\,dt$ for $z > 0$ and
$\phi(z) = -\int_{-\infty}^z t\phi(t)\,dt$ for $z < 0$. On the positive half
line, substitute and exchange the order of integration, which Fubini's
theorem allows because $\mathbb{E}|g'(Z)| < \infty$:

$$\int_0^\infty g'(z)\phi(z)\,dz = \int_0^\infty t\phi(t)\int_0^t g'(z)\,dz\,dt = \int_0^\infty t\phi(t)\big(g(t)-g(0)\big)\,dt$$

The negative half line gives $\int_{-\infty}^0 t\phi(t)\big(g(t)-g(0)\big)\,dt$
in the same way. Adding the two, the $g(0)$ terms cancel because
$\int t\phi(t)\,dt = 0$, leaving $\int t\phi(t)g(t)\,dt = \mathbb{E}[Zg(Z)]$.
$\square$

This proof needs no assumption about $g$ at infinity: integrability of $g'$
does the work that a vanishing boundary term would otherwise do. For
$X \sim N_p(\theta,I)$ and $g:\mathbb{R}^p \to \mathbb{R}^p$, apply the lemma
to coordinate $i$ conditionally on the others, then sum over $i$, to get
$\mathbb{E}[(X-\theta)^\top g(X)] = \mathbb{E}[\nabla\cdot g(X)]$ whenever each
$g_i$ is absolutely continuous in $x_i$ for almost every value of the other
coordinates and $\mathbb{E}|\partial_i g_i(X)| < \infty$.

**The risk of the whole family.** Take $g(x) = -c\,x/\lVert x\rVert^2$. Since
$\partial_i(x_i/\lVert x\rVert^2) = 1/\lVert x\rVert^2 - 2x_i^2/\lVert x\rVert^4$,
summing over $i$ gives $\nabla\cdot(x/\lVert x\rVert^2) = (p-2)/\lVert x\rVert^2$.
The singularity at the origin is a single point, so each line parallel to a
coordinate axis misses it almost surely and the conditional argument goes
through. With $\lVert g(x)\rVert^2 = c^2/\lVert x\rVert^2$,

$$\mathbb{E}\lVert X + g(X) - \theta\rVert^2 = p - 2c(p-2)\,\mathbb{E}\big[\lVert X\rVert^{-2}\big] + c^2\,\mathbb{E}\big[\lVert X\rVert^{-2}\big] = p - \big(2c(p-2) - c^2\big)\,\mathbb{E}\big[\lVert X\rVert^{-2}\big]$$

The bracket is maximised at $c = p-2$, which gives the James-Stein risk
$p - (p-2)^2\,\mathbb{E}[\lVert X\rVert^{-2}]$, and every $c \in (0, 2(p-2))$
beats $X$. For $p \le 2$, the radial integral $\int_0 r^{-2}r^{p-1}\,dr$
diverges, so $\mathbb{E}[\lVert X\rVert^{-2}] = \infty$ and every member of the
family with $c \ne 0$ has infinite risk. There is no good choice of $c$ below
three dimensions, not only no improving one.

**Evaluating the expectation.** $\lVert X\rVert^2$ is noncentral chi-square
with $p$ degrees of freedom and noncentrality $\lambda = \lVert\theta\rVert^2$,
which is a Poisson mixture of central chi-squares: given
$K \sim \text{Poisson}(\lambda/2)$, it is $\chi^2_{p+2K}$. Since
$\mathbb{E}[1/\chi^2_m] = 1/(m-2)$,

$$R(\theta,\delta_{JS}) = p - (p-2)^2\,\mathbb{E}\left[\frac{1}{p-2+2K}\right]$$

At $\theta = 0$ the risk is $p - (p-2) = 2$ in every dimension. For $p = 10$,
the risk is $2.00$ at $\lambda = 0$, $2.74$ at $\lambda = 1$, $6.21$ at
$\lambda = 10$, and $9.40$ at $\lambda = 100$, always below 10 and tending to
10 as $\lambda \to \infty$. The gain is large only when $\lVert\theta\rVert^2$
is comparable to $p$ or smaller, which is when the prior $N(0,\tau^2 I)$ that
motivates the estimator is plausible.

**Positive part, and what is still wrong.** When $\lVert X\rVert^2 < p-2$ the
factor $1 - (p-2)/\lVert X\rVert^2$ is negative, and $\delta_{JS}$ flips the sign
of $X$. The positive-part estimator $\delta^+ = (1 - (p-2)/\lVert X\rVert^2)_+X$
dominates $\delta_{JS}$. A simulation with $p = 10$ and $\lambda = 10$ gives risk
$6.10$ against $6.20$. Yet $\delta^+$ is itself inadmissible. Brown's complete
class result says every admissible estimator of a normal mean is generalised
Bayes, hence real-analytic in $x$, and $\delta^+$ has a kink. Stein (1981)
turned the identity above into an unbiased estimate of risk, SURE, which is
how shrinkage and thresholding levels are tuned from data in practice.

## Doob's theorem and Freedman's warning

**Theorem (Doob).** Let $X_1, X_2, \dots$ be i.i.d. $P_\theta$ given $\theta$,
with $\theta \mapsto P_\theta$ injective and measurable on a Polish $\Theta$.
Then for $\pi$-almost every $\theta_0$, the posterior converges weakly to
$\delta_{\theta_0}$, $P_{\theta_0}^\infty$-almost surely.

*Proof sketch.* Work on the joint space of $(\theta, X_1, X_2, \dots)$. Because
the model is identifiable, $\theta$ can be recovered as a measurable function
of the infinite sequence: empirical frequencies of a countable
convergence-determining class of sets converge to their $P_\theta$
probabilities by the strong law, and a measurable inverse maps the limit back
to $\theta$. For bounded continuous $h$, the sequence
$\mathbb{E}[h(\theta) \mid X_1,\dots,X_n]$ is a bounded martingale, so it
converges almost surely to $\mathbb{E}[h(\theta) \mid X_1, X_2, \dots] = h(\theta)$.
Almost surely under the joint law means for $\pi$-almost every $\theta$,
almost surely under $P_\theta^\infty$. $\square$

The theorem is free of conditions on the prior, and its conclusion is weaker
than it looks.
It guarantees consistency on a set of prior probability one, and says nothing
about which set. A prior that gives zero mass to a neighbourhood of $\theta_0$
is consistent almost everywhere and inconsistent at $\theta_0$, and that
example is trivial. Freedman showed in the 1960s that for sampling on the
positive integers, priors of full support can be inconsistent, and that such
failures are typical in the topological sense rather than exceptional.
Diaconis and Freedman (1986) gave a natural-looking case: a symmetric location
model with a Dirichlet process prior on the error distribution, where the
posterior for the location can fail to settle at the true value.

The frequentist question fixes $\theta_0$ first, and needs conditions.
Schwartz's theorem supplies them. If every Kullback-Leibler neighbourhood of
$P_{\theta_0}$ has positive prior mass, and for each neighbourhood of
$\theta_0$ there exist tests of $\theta = \theta_0$ against its complement
whose Type I error tends to 0 and whose Type II error tends to 0 uniformly
over that complement, then the posterior is consistent at $\theta_0$. Such
uniformly consistent tests can always be upgraded to exponentially
consistent ones, which is the form the proof uses. Pointwise-consistent tests
are not enough. The research tier follows this route to rates of contraction.

## Bernstein-von Mises: an outline and three failures, computed

**The proof in three steps.** Write $h = \sqrt n(\theta-\theta_0)$.

1. *Local asymptotic normality.* In a regular model,
   $\ell_n(\theta_0 + h/\sqrt n) - \ell_n(\theta_0) = h^\top\Delta_n - \tfrac12 h^\top I(\theta_0)h + o_P(1)$,
   uniformly on compact sets of $h$, where $\Delta_n = n^{-1/2}\sum_i \nabla\log p(X_i \mid \theta_0) \xrightarrow{d} N(0,I(\theta_0))$.
2. *The prior is locally flat.* If $\pi$ is continuous and positive at
   $\theta_0$, then $\pi(\theta_0 + h/\sqrt n)/\pi(\theta_0) \to 1$ uniformly
   on compacts. On any compact set, the posterior density of $h$ is therefore
   proportional to $\exp(h^\top\Delta_n - \tfrac12 h^\top I h)$ up to a factor
   tending to 1, which is the kernel of $N(I^{-1}\Delta_n, I^{-1})$.
3. *The posterior does not escape to infinity.* Uniformly consistent tests of
   $\theta_0$ against $\{\lVert\theta-\theta_0\rVert > \varepsilon\}$, combined
   with local tests built from step 1, show the posterior mass outside
   $\{\lVert h\rVert \le M_n\}$ vanishes for any $M_n \to \infty$.

Since $\sqrt n(\hat\theta_n - \theta_0) = I^{-1}\Delta_n + o_P(1)$ for an
efficient estimator, the limit can be recentred at $\hat\theta_n$, which is the
core statement. Van der Vaart's Theorem 10.1 carries out the details.

**How fast the approximation improves.** For a uniform prior and binomial data
with $x/n = 0.3$, the total variation distance between the $\text{Beta}(1+x, 1+n-x)$
posterior and its normal approximation $N\big(x/n,\ (x/n)(1-x/n)/n\big)$ is
$0.057$ at $n = 20$, $0.017$ at $n = 200$, and $0.005$ at $n = 2000$. The
distance falls by about $\sqrt{10}$ for each tenfold increase in $n$, the
$n^{-1/2}$ rate of the skewness correction.

**Failure 1: the truth on the boundary.** Let $\Theta = [0,\infty)$,
$X_i \sim N(\theta,1)$, $\theta_0 = 0$, and any prior continuous and positive at
0. The posterior is close to $N(\bar x, 1/n)$ truncated to $[0,\infty)$. In the
$h$ scale the truncation point is $-\sqrt n\,\bar x$, which is $N(0,1)$ under
$\theta_0$ and does not go away. The limit is a randomly truncated normal, not
a normal.

**Failure 2: support depending on the parameter.** For
$X_i \sim \text{Uniform}(0,\theta)$, the posterior is proportional to
$\pi(\theta)\theta^{-n}$ on $[X_{(n)},\infty)$. Put $\theta = X_{(n)} + u/n$.
Then $\theta^{-n} \approx X_{(n)}^{-n}e^{-u/X_{(n)}}$, so the posterior of
$n(\theta - X_{(n)})$ tends to an exponential distribution with mean
$\theta_0$. The rate is $n$, not $\sqrt n$, and the shape is not normal. Local
asymptotic normality fails because the likelihood is not smooth in $\theta$.

**Failure 3: a misspecified likelihood.** Suppose you fit $N(\theta,1)$ when
the data have variance 4. Kleijn and van der Vaart (2012) show that in general
the posterior concentrates at the Kullback-Leibler projection $\theta^\ast$ and
is asymptotically $N(\theta^\ast, V^{-1}/n)$, with $V$ the negative expected
Hessian of the log-likelihood. The sampling distribution of the MLE is instead
$N(\theta^\ast, V^{-1}WV^{-1}/n)$, with $W$ the variance of the score. Here
$V = 1$ and $W = 4$, so the posterior variance is $1/n$ while the estimator's
variance is $4/n$. The frequentist coverage of the 95% credible interval is
$P(|Z| \le 1.96/2) = 2\Phi(0.98) - 1 \approx 0.673$, whatever the sample size.
More data make the interval narrower around the right centre, and it stays
wrong by the same factor.

## Jeffreys' prior: invariance proved, and a coverage failure

**Invariance.** Let $\theta = \theta(\phi)$ be a smooth bijection with Jacobian
matrix $J = \partial\theta/\partial\phi$. The score transforms as
$\nabla_\phi\ell = J^\top\nabla_\theta\ell$, so the information transforms as
$I_\phi(\phi) = J^\top I_\theta(\theta(\phi))J$, and

$$\sqrt{\det I_\phi(\phi)} = \sqrt{\det I_\theta(\theta(\phi))}\,\lvert\det J\rvert$$

The right side is exactly how a density on $\theta$ transforms into a density
on $\phi$. Computing the Jeffreys prior in either parameterisation and then
changing variables gives the same answer, which is the whole content of the
invariance claim.

**Three derivations.** The information gives the prior directly in three
standard models.

- *Binomial.* $I(\theta) = n/\{\theta(1-\theta)\}$, so
  $\pi_J(\theta) \propto \theta^{-1/2}(1-\theta)^{-1/2}$, the proper
  $\text{Beta}(1/2,1/2)$ prior. It sits between the uniform prior and
  Haldane's, and it gives a proper posterior for every $x$, including 0 and $n$.
- *Poisson.* $I(\theta) = 1/\theta$ per observation, so
  $\pi_J(\theta) \propto \theta^{-1/2}$, which is improper. The posterior
  $\text{Gamma}(s + 1/2,\ n)$ is proper for every total $s \ge 0$.
- *Normal, both parameters.* For $(\mu,\sigma)$,
  $I = \operatorname{diag}(1/\sigma^2, 2/\sigma^2)$ per observation, so the
  joint Jeffreys prior is $\pi_J \propto 1/\sigma^2$.

**The coverage failure.** Take the prior $\pi(\mu,\sigma) \propto \sigma^{-k}$
and write $S = \sum_i(x_i-\bar x)^2$. The posterior is proportional to
$\sigma^{-(n+k)}\exp\{-[S + n(\mu-\bar x)^2]/(2\sigma^2)\}$. Since
$\int_0^\infty \sigma^{-m}e^{-A/(2\sigma^2)}\,d\sigma \propto A^{-(m-1)/2}$,
integrating out $\sigma$ leaves

$$\pi(\mu \mid x) \propto \big[S + n(\mu - \bar x)^2\big]^{-(n+k-1)/2}$$

which is a $t$ distribution with $n+k-2$ degrees of freedom. With $k = 1$ it
is $t_{n-1}$ with scale $s/\sqrt n$, and the 95% credible interval is exactly
the $t$ confidence interval. With the joint Jeffreys prior, $k = 2$, it is
$t_n$ with scale $s\sqrt{n-1}/n$, a shorter interval. Its coverage is
$P\big(|T_{n-1}| \le t_{n,0.025}\sqrt{(n-1)/n}\big)$, which is $0.878$ at
$n = 3$, $0.917$ at $n = 5$, $0.936$ at $n = 10$, and $0.946$ at $n = 30$.

Jeffreys himself recommended treating location and scale separately and using
$1/\sigma$ here, and reference priors formalise that choice. The general
fact behind it is probability matching. In one dimension, Welch and Peers
(1963) showed that the Jeffreys prior is the prior whose one-sided credible
bounds have frequentist coverage $1 - \alpha + O(n^{-1})$, instead of the
$O(n^{-1/2})$ error of a generic smooth prior. With nuisance parameters, the
joint Jeffreys prior loses this property in general, and here the $1/\sigma$
prior keeps it exactly.
Combined with the core tier's point that the flat Jeffreys prior on a normal
mean in $p \ge 3$ dimensions gives an inadmissible rule, this shows the
invariance principle guarantees neither good coverage nor good risk. It
guarantees only that two analysts using different parameterisations will
agree.

## Further reading

- [Lehmann and Casella, Theory of Point Estimation](https://link.springer.com/book/10.1007/b98854).
  Chapter 4 proves the admissibility and minimax results used here, and
  chapter 5 treats Stein estimation, positive-part estimators, and Blyth's
  method in full generality.
- [Stein (1981)](https://doi.org/10.1214/aos/1176345632). Derives the
  identity proved above in its multivariate form and builds the unbiased risk
  estimate on it, with James and Stein (1961) as the starting point.
- [Brown (1971)](https://doi.org/10.1214/aoms/1177693318). The theorem linking
  admissibility of generalised Bayes estimators to recurrence of diffusions,
  which explains why two dimensions is the edge.
- [van der Vaart, Asymptotic Statistics](https://www.cambridge.org/core/books/asymptotic-statistics/A3C7DAD3F7E66A1FA60E9C8FE132EE1D).
  Chapter 10 proves Bernstein-von Mises from local asymptotic normality and
  the existence of consistent tests, the outline given here.
- [Kleijn and van der Vaart (2012)](https://projecteuclid.org/journals/electronic-journal-of-statistics/volume-6/issue-none/The-Bernstein-Von-Mises-theorem-under-misspecification/10.1214/12-EJS675.full).
  The misspecified version of Bernstein-von Mises, with the sandwich mismatch
  that makes credible sets miscalibrated.
- [Diaconis and Freedman (1986)](https://doi.org/10.1214/aos/1176349830). The
  inconsistency example and a discussion of what Doob's theorem does and does
  not promise.
