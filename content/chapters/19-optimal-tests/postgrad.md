---
tier: postgrad
minutes: 25
sources:
  - "Casella & Berger §8.3"
  - "Marden ch. 21–22"
questions:
  - q: "State the Karlin-Rubin theorem, and explain what role the monotone likelihood ratio condition plays in the proof."
    a: "If a family has a monotone likelihood ratio in a statistic $T(X)$, then for testing $H_0: \\theta \\le \\theta_0$ against $H_1: \\theta > \\theta_0$, the test that rejects for large $T(X)$, with its cutoff fixed by size at $\\theta_0$, is uniformly most powerful. The monotone likelihood ratio condition guarantees that the Neyman-Pearson most powerful test for the simple pair $(\\theta_0, \\theta_1)$ has the same rejection region, $T(X) > c$, whatever $\\theta_1 > \\theta_0$ you choose, so a single test is simultaneously optimal against every alternative in $H_1$. Without the monotone likelihood ratio, the Neyman-Pearson-optimal region could change shape from one $\\theta_1$ to the next, and no single test could be optimal against all of them at once."
  - q: "Why can no test be uniformly most powerful for a two-sided alternative $H_1: \\theta \\neq \\theta_0$ in a one-parameter exponential family, even though its likelihood ratio is monotone?"
    a: "A test that is most powerful against alternatives with $\\theta > \\theta_0$ must reject for large values of $T(X)$, and such a test has power at or below $\\alpha$ against alternatives with $\\theta < \\theta_0$, since it almost never rejects there. A test built to be most powerful against $\\theta < \\theta_0$ has the mirrored problem on the other side. No single rejection region can simultaneously be the one that maximises power on both sides, so the class of level-$\\alpha$ tests has no uniformly most powerful member once the alternative runs in both directions. Restricting to unbiased tests, which cannot have power below $\\alpha$ anywhere in $H_1$, removes these lopsided competitors and restores a uniformly most powerful choice within the smaller class."
  - q: "Why is the Wald statistic not invariant to reparameterisation, while the likelihood ratio statistic is?"
    a: "The likelihood ratio statistic compares $\\sup_{\\Theta_0} L(\\theta)$ to $\\sup_\\Theta L(\\theta)$, and both suprema are values of the same likelihood function, unchanged by relabelling $\\theta$ with any one-to-one smooth reparameterisation. The Wald statistic instead measures a distance, $(\\hat\\theta - \\theta_0)^2 I(\\hat\\theta)$, in the specific coordinates $\\theta$ is written in, and a nonlinear reparameterisation $\\eta = g(\\theta)$ distorts that distance by the derivative $g'(\\theta)$ through the delta method, changing the numerical value of the statistic even though the hypothesis being tested is mathematically the same. Testing $\\theta = \\theta_0$ and testing $\\theta^3 = \\theta_0^3$ are the same hypothesis, but they generally give different Wald statistics."
  - q: "What goes wrong with Wilks' theorem when the null value of the parameter sits on the boundary of the parameter space, and give an instance where this happens?"
    a: "Wilks' theorem assumes the maximum likelihood estimator can move freely in every direction around the true parameter, which needs the true value to be an interior point of the parameter space. When $\\theta_0$ sits on the boundary, the unrestricted maximum likelihood estimate is pushed against that boundary about half the time, and $-2\\log\\lambda(X)$ no longer converges to a plain chi-square distribution; it converges instead to a mixture of chi-square distributions with different degrees of freedom, with positive mass at zero. This happens when testing whether a variance component in a mixed-effects model is zero, since a variance cannot go negative, and the boundary case has been studied directly for such models."
---

The undergraduate tier proved the Neyman-Pearson lemma for the case where
hitting size $\alpha$ exactly needs no extra trick, and it stated, without
proof, that a monotone likelihood ratio delivers a uniformly most powerful
test against a one-sided alternative while a two-sided alternative defeats the
whole programme. This tier makes both claims exact, shows precisely why the
two-sided case is unrepairable without narrowing the competition, and derives
the three statistics you fall back on once no single test can claim to be
best.

## What you already know

- The Neyman-Pearson lemma: for $H_0: \theta = \theta_0$ against
  $H_1: \theta = \theta_1$, the test rejecting for large
  $L(\theta_1 \mid x)/L(\theta_0 \mid x)$ is most powerful at its size, proved
  by a direct argument on rejection regions.
- A family has a monotone likelihood ratio in $T(X)$ when
  $L(\theta_2 \mid x)/L(\theta_1 \mid x)$ is non-decreasing in $T(x)$ for
  every $\theta_2 > \theta_1$.
- The generalised likelihood ratio statistic
  $\lambda(x) = \sup_{\Theta_0} L(\theta \mid x) / \sup_\Theta L(\theta \mid x)$,
  with $-2\log\lambda(X)$ converging to a chi-square distribution under
  Wilks' theorem.
- The power function $\beta(\theta) = \mathbb{E}_\theta[\phi(X)]$ describes a
  test completely.
- Unbiased, similar, and invariant tests restrict the class of competitors
  when no single test dominates every other.

## Exact optimality with randomised tests

The undergraduate proof of the Neyman-Pearson lemma quietly assumed a
threshold $k$ exists that gives the likelihood ratio test size exactly
$\alpha$. For discrete data, the distribution of $\Lambda(X)$ under $\theta_0$
jumps between values, and no non-randomised threshold need land on $\alpha$
exactly.

The repair is a **randomised test**:

$$\phi^*(x) = \begin{cases} 1 & \Lambda(x) > k \\ \gamma & \Lambda(x) = k \\ 0 & \Lambda(x) < k \end{cases}$$

Choosing $k$ and $\gamma \in [0,1]$ so that $\mathbb{E}_{\theta_0}[\phi^*(X)] = \alpha$
exactly is always possible, because randomising on the boundary event lets the
achieved size move continuously between the sizes of the non-randomised tests
on either side of $k$. The Neyman-Pearson lemma then holds without
qualification: $\phi^*$ is most powerful among all tests, randomised or not,
of size at most $\alpha$, and it is **essentially unique**, meaning any other
most powerful level-$\alpha$ test agrees with $\phi^*$ except possibly on the
boundary set $\{\Lambda(x) = k\}$, where the two tests tie on power by
construction. This is the version of the lemma a discrete model, such as a
binomial or Poisson test, actually needs.

## Karlin-Rubin and uniformly most powerful one-sided tests

**Karlin-Rubin theorem.** If $\{f_\theta\}$ has a monotone likelihood ratio in
$T(X)$, the test that rejects $H_0: \theta \le \theta_0$ in favour of
$H_1: \theta > \theta_0$ when $T(X) > c$, with $c$ chosen so that
$P_{\theta_0}(T(X) > c) = \alpha$, is uniformly most powerful at level
$\alpha$.

Fix any $\theta_1 > \theta_0$. By Neyman-Pearson, the most powerful test of
the simple pair $(\theta_0, \theta_1)$ rejects for large
$L(\theta_1 \mid x)/L(\theta_0 \mid x)$, and the monotone likelihood ratio
condition says this is equivalent to rejecting for large $T(x)$, with the
cutoff pinned by the size constraint at $\theta_0$ alone. That cutoff does not
depend on $\theta_1$, so the identical region is separately most powerful
against every $\theta_1 > \theta_0$, which is the definition of uniformly most
powerful. A short additional argument, using the monotone likelihood ratio
again, shows the power function $\beta(\theta) = P_\theta(T(X) > c)$ is
non-decreasing in $\theta$, so the size is controlled over the whole composite
null $\theta \le \theta_0$, not only at $\theta_0$.

Every one-parameter exponential family with density
$f_\theta(x) = h(x)\exp\{\eta(\theta)T(x) - A(\theta)\}$ and $\eta(\theta)$
increasing has a monotone likelihood ratio in $T(x)$ automatically, since the
log-likelihood ratio $[\eta(\theta_2) - \eta(\theta_1)]T(x)$ is linear and
increasing in $T(x)$ whenever $\theta_2 > \theta_1$. Binomial, Poisson, and
normal-mean testing problems all inherit a uniformly most powerful one-sided
test this way, at no extra cost.

## Why two-sided alternatives have no uniformly most powerful test

No monotone likelihood ratio argument rescues $H_1: \theta \neq \theta_0$.
A test built to be most powerful against $\theta > \theta_0$ rejects for large
$T(X)$, by the argument above, and such a test has power at or below $\alpha$
against every alternative $\theta < \theta_0$, because it almost never rejects
on that side. A test built for $\theta < \theta_0$ has the mirrored defect.
Since the two candidate tests disagree in shape and each performs poorly on
the side the other favours, no single level-$\alpha$ test maximises power
simultaneously at every $\theta \neq \theta_0$, and a uniformly most powerful
test does not exist for the unrestricted class of level-$\alpha$ tests. The
argument needs the two one-sided tests to differ, which they do in every
one-parameter exponential family. Outside that family they can coincide:
for a uniform$(0,\theta)$ sample, rejecting when $X_{(n)} > \theta_0$ or
$X_{(n)} \le \theta_0\alpha^{1/n}$ is uniformly most powerful against
$\theta \neq \theta_0$.

The standard repair narrows the competition instead of abandoning
optimality. A test is **unbiased** at level $\alpha$ when
$\beta(\theta) \le \alpha$ for $\theta \in \Theta_0$ and
$\beta(\theta) \ge \alpha$ for $\theta \notin \Theta_0$: it never detects a
true alternative less often than it falsely flags the null. Restricting to
unbiased tests removes the lopsided one-sided tests from competition, and in a
one-parameter exponential family a **uniformly most powerful unbiased**
(UMPU) test exists for the two-sided problem. The extra condition that pins it
down is that the power function must have a stationary point at $\theta_0$,
$\beta'(\theta_0) = 0$, since an unbiased test's power function touches
$\alpha$ from above exactly at $\theta_0$. For a normal mean with known
variance, this condition happens to coincide with the familiar equal-tailed
test, $|Z| > z_{\alpha/2}$, because the problem is symmetric about $\theta_0$.
For asymmetric problems, such as testing a variance, the UMPU cutoffs are
generally not the equal-tail-probability values a naive two-sided
construction would reach for.

A second way to narrow the class is **invariance**. When a group of
transformations leaves both $H_0$ and $H_1$ unchanged, restricting to tests
that are themselves invariant under that group reduces the problem to one
depending only on a maximal invariant statistic. This route produces a
uniformly most powerful invariant test in settings, such as the $F$ test for
comparing variances under location and scale changes, where no unrestricted
or unbiased optimum is known to exist.

## The asymptotic trio: likelihood ratio, Wald, and score

Once composite hypotheses in several dimensions rule out an exact optimum,
three related statistics, all built from the log-likelihood $\ell(\theta)$,
supply an approximate one. For $H_0: \theta = \theta_0$ against a general
alternative:

$$\text{LR} = -2\bigl[\ell(\theta_0) - \ell(\hat\theta)\bigr], \qquad \text{W} = (\hat\theta - \theta_0)^\top I(\hat\theta)(\hat\theta - \theta_0), \qquad \text{S} = \ell'(\theta_0)^\top I(\theta_0)^{-1}\ell'(\theta_0)$$

where $\hat\theta$ is the unrestricted maximum likelihood estimate and
$I(\theta)$ is the Fisher information. Expanding $\ell(\theta_0)$ in a Taylor
series around $\hat\theta$ shows that all three are, to leading order, the
same quadratic form evaluated with the same local curvature, so all three
converge to a chi-square distribution with $r$ degrees of freedom under
$H_0$, the same limit Wilks' theorem gives the likelihood ratio statistic
alone.

They differ in what they cost and in one crucial invariance property. The
likelihood ratio needs both the null-restricted and the full maximum
likelihood estimate, but it depends on $\theta$ only through $\ell(\theta)$,
so it is exactly invariant under any smooth one-to-one reparameterisation. The
Wald statistic needs only the unrestricted estimate and is cheap to compute
when the null model is awkward to fit, but it measures a distance in
whichever coordinates $\theta$ happens to be written in, and a nonlinear
reparameterisation distorts that distance through the delta method, so
testing $\theta = \theta_0$ and testing an equivalent nonlinear function of
$\theta$ can give different Wald statistics for the same hypothesis. The score
statistic needs only the null-restricted estimate, which makes it the cheap
option when the alternative model is the awkward one to fit, such as testing
whether extra covariates belong in a regression. Agreeing only in the limit,
the three can disagree at finite $n$, sometimes enough to reach different
conclusions at a stated $\alpha$.

## Where the conditions bite

Wilks' theorem needs $\theta_0$ in the interior of the parameter space,
identifiability, and a log-likelihood that is twice differentiable with a
non-singular information matrix. When $\theta_0$ sits on the **boundary** of
the parameter space, the unrestricted maximum likelihood estimate is pushed
against that boundary a substantial fraction of the time, and
$-2\log\lambda(X)$ no longer converges to a plain chi-square distribution. The
limit becomes a mixture of chi-square distributions with different degrees of
freedom, with an atom of probability at zero; for testing whether a single
variance component in a mixed-effects model is zero, simulation studies match
a distribution close to an equal mixture of a point mass at zero and a
chi-square with one degree of freedom, documented for such models by Pinheiro
and Bates (2000). A test that uses the ordinary chi-square critical value in
this setting rejects less often than its nominal $\alpha$ promises.

Karlin-Rubin needs a genuine monotone likelihood ratio, and not every family
has one: a Cauchy location family does not, and no uniformly most powerful
test exists there even for a one-sided alternative, because the
Neyman-Pearson-optimal region against different alternatives changes shape
rather than staying fixed. The usual fallback is the locally most powerful
test, which maximises the slope of the power function at $\theta_0$. The Wald
statistic carries its own regularity trap even inside a well-behaved model:
the **Hauck-Donner effect**, first documented by Hauck and Donner (1977) for
logistic regression, is the failure of the Wald test's power to keep
increasing as the true parameter moves further from the null, because the
estimated information $I(\hat\theta)$ shrinks towards zero as $\hat\theta$
diverges, faster than $(\hat\theta-\theta_0)^2$ grows, and can drag the Wald
statistic back down even as the evidence
against $H_0$ genuinely grows.

## Stepping up

Every optimal test in this tier assumes a parameter that can be compared with
inequalities: larger, smaller, or a smooth vector of coordinates. The research
tier asks what optimality means once that assumption is the first thing
dropped, whether by a computational budget that rules out the actual
most-powerful test, by an adversary choosing the true parameter to make
detection as hard as possible, or by an experimenter who peeks at data as it
arrives rather than fixing $n$ in advance. It also follows the likelihood
ratio directly into machine learning, where the same statistic underwrites
tests for whether a model memorised a specific training example and whether a
new input looks like the data a model was trained on at all.
