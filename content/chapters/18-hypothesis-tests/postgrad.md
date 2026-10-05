---
tier: postgrad
minutes: 22
sources:
  - "Casella & Berger §8.1–8.3"
  - "Marden §15.1–15.3"
questions:
  - q: "Define a randomised test formally, and give a reason a discrete sample space might force you to use one."
    a: "A test is a function $\\phi: \\mathcal{X} \\to [0,1]$, where $\\phi(x)$ is the probability of rejecting $H_0$ given data $x$; a nonrandomised test is the special case where $\\phi$ only takes the values 0 and 1. In a discrete sample space, the set of achievable values of $P_{\\theta_0}(\\text{reject})$ over nonrandomised rejection regions is itself discrete, so no such region may hit a target size such as $\\alpha = 0.05$ exactly. Randomising at one boundary outcome, rejecting with some probability $\\gamma$ strictly between 0 and 1 when the data lands there, fills in the gaps and lets the test achieve any size in $[0,1]$."
  - q: "What is a similar test, and why does the concept matter for a composite null hypothesis with a nuisance parameter?"
    a: "A test is similar on the boundary of $\\Theta_0$ if its power function equals $\\alpha$ at every point of that boundary, rather than merely being bounded above by $\\alpha$. When $\\Theta_0$ contains a nuisance parameter, an unrestricted search for a powerful test can be derailed by a test whose size varies across the nuisance parameter's range and only meets $\\alpha$ in the worst case, wasting power everywhere else. Restricting attention to similar tests, often built from a statistic whose distribution does not depend on the nuisance parameter given a sufficient statistic for it, keeps the size exactly on target throughout $\\Theta_0$ and is the standard route to a uniformly most powerful test when one exists."
  - q: "Explain what it means for a p-value to be super-uniform under a discrete null, and why this matters for combining or comparing p-values."
    a: "Under a continuous null, the p-value $P$ satisfies $P_\\theta(P \\le u) = u$ exactly for every $u \\in [0,1]$. Under a discrete null, $P$ instead satisfies $P_\\theta(P \\le u) \\le u$, a stochastic inequality rather than an equality, because the p-value can only take finitely many values and typically jumps past $u$ rather than landing on it. A procedure that assumes exact uniformity, such as a naive combination rule that adds p-values expecting them to behave like independent uniforms, is conservative rather than exact for discrete data, and can understate the evidence rather than overstate it."
  - q: "State, in one sentence each, what Fisher's evidential reading of a p-value claims and what a Neyman-Pearson fixed-alpha test guarantees, and say why the two are not simply the same statement in different words."
    a: "Fisher's reading treats the p-value itself as a continuous measure of the strength of evidence a specific dataset offers against a specific null hypothesis, assessed after the data arrive and without reference to a pre-specified alternative. The Neyman-Pearson guarantee is about the long-run behaviour of a procedure fixed before the data arrive: a rule with rejection region $R$ will falsely reject a true null no more than $\\alpha$ of the time, across repeated applications of that same rule. The two disagree over whether a p-value of 0.048 on one dataset is meaningfully different evidence from a p-value of 0.052 on another; the fixed-alpha framework says no, both fall on the same side of the line the rule draws, while the evidential reading says the two numbers say different things, which is exactly the reading a rigid accept-reject rule was built to avoid needing."
---

The undergraduate tier built a test as a rejection region carved out of a
known sampling distribution, one problem at a time. That picture works as
long as the sample space is rich enough that any target size $\alpha$ is
achievable by choosing where to draw the region's boundary. It breaks the
moment the sample space is discrete, where the achievable sizes form a
finite set that need not contain 0.05 at all. This tier replaces the
rejection region with an object general enough to survive that failure, and
uses the generalisation to ask what a test even is, stripped down to the one
function that describes everything about its behaviour.

## What you already know

- A rejection region $R \subseteq \mathcal{X}$ defines a test: reject when
  $X \in R$.
- The size of a test with simple null $\theta_0$ is $P_{\theta_0}(X \in R)$;
  with composite null $\Theta_0$ it is $\sup_{\theta \in \Theta_0}
  P_\theta(X \in R)$.
- The power function reports the rejection probability at every $\theta$,
  and equals the size on $\Theta_0$.
- A $p$-value under a continuous null is $\text{Uniform}(0,1)$, by the
  probability integral transform.
- The likelihood $L(\theta \mid x)$ is the density or mass function of the
  data, viewed as a function of $\theta$ for fixed $x$.

## A test as a function

Generalise a rejection region to a **test function**
$\phi: \mathcal{X} \to [0,1]$, where $\phi(x)$ is the probability of
rejecting $H_0$ given the observed data $x$. A **nonrandomised test** is one
with $\phi(x) \in \{0,1\}$ for every $x$, recovering the rejection-region
picture as $R = \{x : \phi(x) = 1\}$. A **randomised test** takes values
strictly between 0 and 1 somewhere, meaning that on observing that data you
flip an independent coin with that bias to decide.

Every property of a test is a property of its **power function**,

$$\beta(\theta) = \mathbb{E}_\theta[\phi(X)]$$

The size is $\sup_{\theta \in \Theta_0} \beta(\theta)$, the level is any
upper bound you claim for the size, and the power against a specific
$\theta_1 \in \Theta_1$ is $\beta(\theta_1)$. Two tests with identical power
functions are, for every purpose this framework cares about, the same test.

## Randomised tests and exact size

In a discrete sample space, restricting to nonrandomised tests can make an
exact target size unreachable. The standard example is a test of
$H_0: p = p_0$ for a $\text{Binomial}(n, p)$ count $X$: the function
$k \mapsto P_{p_0}(X \ge k)$ takes only finitely many values as $k$ ranges
over $0,\dots,n$, and a target such as $\alpha = 0.05$ typically falls
strictly between two consecutive achievable values.

The fix is to randomise at the boundary. Fix the largest $k^\ast$ with
$P_{p_0}(X \ge k^\ast) \ge \alpha$, reject outright when $X > k^\ast$, never
reject when $X < k^\ast$, and reject with probability

$$\gamma = \frac{\alpha - P_{p_0}(X > k^\ast)}{P_{p_0}(X = k^\ast)}$$

when $X = k^\ast$ exactly. This test has size exactly $\alpha$ by
construction: the size is $P_{p_0}(X > k^\ast) + \gamma\, P_{p_0}(X = k^\ast)
= \alpha$ by the choice of $\gamma$. Randomisation is a mathematical device
for hitting an exact target, not a recommendation to flip coins in applied
work, where reporting an exact $p$-value and a conservative nonrandomised
decision is the practical substitute.

## Restricting the class: unbiased, similar, and invariant tests

Searching for the most powerful test over every function
$\phi: \mathcal{X} \to [0,1]$ with the right size is, for most problems,
too large a search: no single test is most powerful against every
alternative simultaneously, so the field restricts the class of tests
under consideration and asks for the best test within the restriction.

A test is **unbiased** if $\beta(\theta) \ge \alpha$ for every
$\theta \in \Theta_1$: it is at least as likely to reject when the
alternative holds as when the null does. Ruling out biased tests removes
the pathological case of a test that is less likely to reject under some
alternative than under the null, purely because such a test happened to
satisfy the size constraint.

A test is **similar** on the boundary of $\Theta_0$ if $\beta(\theta) =
\alpha$ exactly for every $\theta$ on that boundary, rather than merely
$\beta(\theta) \le \alpha$. Similarity matters for a composite null carrying
a nuisance parameter: conditioning on a statistic sufficient for the
nuisance parameter, when one exists, often produces a test whose
conditional distribution does not depend on the nuisance parameter at all,
which is the standard route to constructing a similar test and, from there,
a uniformly most powerful one.

A test is **invariant** under a group $G$ of transformations of the sample
space if $\phi(gx) = \phi(x)$ for every $g \in G$ and every $x$, where $G$
consists of transformations that leave the testing problem itself unchanged
(mapping $\Theta_0$ to itself and $\Theta_1$ to itself). Testing equality of
two variances, for instance, is naturally invariant to rescaling both
samples by the same positive constant, since that rescaling changes neither
hypothesis. Restricting to invariant tests is a way of building in a
symmetry the problem already has, rather than searching over a larger class
that only wastes power on directions the problem does not distinguish.

## p-values as random variables

Define the $p$-value as a function of the data,
$p(x) = \sup_{\theta \in \Theta_0} P_\theta(T(X) \ge T(x))$ for a test
statistic $T$ where large values favour $H_1$. Before the data is observed,
$P = p(X)$ is itself a random variable, and its distribution under $H_0$ is
what makes the "reject when $p < \alpha$" rule behave the way it does.

Under a continuous null, $P$ is exactly $\text{Uniform}(0,1)$, as the
undergraduate tier showed. Under a discrete null, $P$ is instead
**super-uniform**: $P_\theta(P \le u) \le u$ for every $u \in [0,1]$ and
every $\theta \in \Theta_0$, a one-sided inequality rather than an equality,
because a discrete test statistic cannot produce every value of $u$ exactly.
The inequality still guarantees that "reject when $p \le \alpha$" has size
at most $\alpha$, so the decision rule stays valid; what is lost is the
exact calibration that exact uniformity would give a procedure that
combines or compares several p-values against each other.

## Where the conditions bite

**The fixed-$n$, fixed-$\alpha$ guarantee is a statement about one specific
stopping rule.** The size calculation $P_{\theta_0}(\text{reject}) = \alpha$
assumes the sample size $n$ was fixed in advance and the test was applied
exactly once. A researcher who monitors a growing dataset and stops as soon
as the running $p$-value dips below 0.05, intending to stop earlier if
it does not, is running a different procedure than the one the size
calculation describes, even though every individual look uses the same
formula. Under the null, a $p$-value computed from partial data crosses any
fixed threshold infinitely often as $n \to \infty$ with probability one, so
"peek until significant" drives the true Type I error rate toward one no
matter how small $\alpha$ was set. The fixed-$\alpha$ framework does not
merely become approximate here; it stops describing the procedure being
run.

**Fisher and Neyman-Pearson answer different questions, and treating a
p-value as both at once is where confusion starts.** Fisher's use of a
p-value is evidential: a continuous measure of how incompatible one dataset
is with one null hypothesis, read off after seeing the data, without
reference to a pre-specified alternative or a fixed decision threshold. The
Neyman-Pearson construction is a pre-experiment decision procedure: fix
$\alpha$, choose a rejection region, ideally the most powerful one against a
stated alternative, and interpret the resulting guarantee as a statement
about the rule's long-run error rate, not about the strength of evidence in
any single application. Reporting "$p = 0.048$, significant" borrows
Fisher's number to answer a question phrased in Neyman-Pearson's terms: a
fixed-$\alpha$ rule is indifferent between $p = 0.048$ and $p = 0.0001$,
since both fall inside the same rejection region either way, while an evidential
reading treats them as different evidence. Modern practice runs both
readings through the same reported number without saying which one is being
claimed, which is why the same $p$-value gets criticised from both
directions at once: too crude a summary for the evidential question, and
already answered by the decision the fixed-$\alpha$ rule made.

## Stepping up

This tier's fixed-$\alpha$ picture assumes the sample size and the number of
looks at the data are fixed in advance, and the "where the conditions bite"
section named exactly the point where that assumption fails: monitoring and
stopping as data arrives. The research tier introduces e-values and test
martingales, an alternative foundation for evidence built to stay valid
under continuous monitoring and optional stopping, which is the direct
repair for that failure. It also follows the Fisher-Neyman tension into an
ongoing methodological argument over whether the vocabulary of
"statistical significance" should be used at all, and traces hypothesis
testing into machine learning, where a null of "this text is not
watermarked" or "this example was not in the training set" turns detection
problems into the same Neyman-Pearson machinery built here.
