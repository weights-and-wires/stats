---
tier: postgrad
minutes: 22
sources:
  - "Marden ch. 16"
questions:
  - q: "State identifiability's cousin here: what does positive regression dependency on a subset (PRDS) buy Benjamini-Hochberg that independence already gave it, and what does it cost to assume?"
    a: "Independence lets the original Benjamini-Hochberg proof go through directly; PRDS is a weaker, more realistic condition on the joint distribution of the true-null p-values under which the same unmodified procedure still satisfies $\\text{FDR} \\le (m_0/m)q$. It is satisfied by multivariate normal test statistics with nonnegative pairwise correlations, so many real correlated testing problems qualify without needing exact independence. The cost is that PRDS is still an assumption about the dependence structure, not a fact you can read off the data, and it can fail once some correlations are negative."
  - q: "Why does the Benjamini-Yekutieli correction divide by $c(m) \\approx \\ln m$, and what does that division cost?"
    a: "Benjamini and Yekutieli's procedure replaces the target $q$ with $q/c(m)$, where $c(m) = \\sum_{i=1}^m 1/i$, to control the false discovery rate under any dependence structure between the p-values, not only independence or PRDS. Because $c(m)$ grows like $\\ln m$, the effective rejection threshold shrinks by roughly a factor of $\\ln m$ compared with plain Benjamini-Hochberg, which is the price paid for a guarantee that holds no matter how the tests are correlated."
  - q: "In the two-groups model, what is the local false discovery rate, and how does it relate to Benjamini-Hochberg's guarantee?"
    a: "Writing the mixture density of test statistics as $f(z) = \\pi_0 f_0(z) + (1-\\pi_0) f_1(z)$, the local false discovery rate is $\\text{fdr}(z) = \\pi_0 f_0(z)/f(z)$, the posterior probability under this model that an observation at $z$ came from the null component. Benjamini-Hochberg's tail-area false discovery rate at a threshold equals the average of the local false discovery rate over the rejected tail, weighted by the mixture density, so the frequentist step-up procedure and Efron's Bayesian local quantity are two views of the same two-group model, one integrating a posterior probability, the other achieving a comparable bound without ever fitting the mixture."
  - q: "Why does the polyhedral lemma's exact post-selection inference for the lasso stop applying once the penalty is chosen by cross-validation?"
    a: "The lemma of Lee, Sun, Sun, and Taylor (2016) shows that the event defining a fixed active set and sign pattern, for a fixed penalty $\\lambda$, is a polyhedron $\\{y : \\Gamma y \\le b\\}$, which makes a selected coefficient's conditional distribution an exact truncated normal. Choosing $\\lambda$ by cross-validation uses the data a second time, so the selection event becomes a more complicated function of $y$ than a single polyhedron, and the truncated-normal calculation built for a fixed $\\lambda$ no longer describes the true conditional distribution."
---

The undergraduate tier gave you Benjamini-Hochberg as an algorithm to trust:
sort the p-values, compare each to a rising line, reject up to the crossing
point. It stated the false discovery rate guarantee without proving it, and
left "independence, or a weaker condition" unexplained. This tier proves the
guarantee, names the weaker condition precisely, and pushes the
multiple-testing idea into two places the algorithm alone cannot reach: what a
false discovery rate means as a posterior probability, and what happens once
the hypothesis under test was chosen using the same data that will test it.

## What you already know

- The Benjamini-Hochberg procedure rejects $H_{(1)},\dots,H_{(k)}$ for the
  largest $k$ with $p_{(k)} \le (k/m)q$.
- $\text{FDR} = \mathbb{E}[V/\max(R,1)]$, for $V$ false rejections among $R$
  total rejections.
- A p-value is uniformly distributed on $[0,1]$ under a true simple null.
- Boole's inequality underlies Bonferroni's and Holm's family-wise error
  control regardless of dependence.
- A martingale is a process whose conditional expected next value equals its
  current value given the past.

## The Benjamini-Hochberg theorem

**Theorem.** Let $p_1,\dots,p_m$ be p-values for $m$ null hypotheses, $m_0$ of
them true, with each true one exactly $\text{Uniform}(0,1)$ and independent of
the rest. Applying Benjamini-Hochberg at level $q$ gives

$$\text{FDR} = \mathbb{E}\left[\frac{V}{\max(R,1)}\right] \le \frac{m_0}{m}q \le q$$

The step that carries the proof is a leave-one-out device. Fix a true null $H_i$ and let $R_i$ be the number of hypotheses Benjamini-Hochberg rejects when $p_i$ is replaced by $0$ and the other $m-1$ p-values are left alone. A short combinatorial argument shows that the procedure rejects $H_i$ exactly when $p_i \le R_iq/m$, and that it then makes exactly $R_i$ rejections: the rejection rule applied to the full sorted list reduces to comparing $p_i$ against a threshold built entirely from everyone else's p-values. Since $p_i$ is uniform on $[0,1]$ and independent of $R_i$, conditioning on the other p-values bounds the expected contribution of $H_i$ to $V/R$ by $\mathbb{E}[(R_iq/m)/R_i] = q/m$. Summing this bound over the $m_0$ true nulls gives the theorem. The complete argument, including the combinatorial identity for
the rejection rule, is in Marden §16.

The independence assumption can be relaxed. **Positive regression dependency
on a subset (PRDS)** holds, loosely, when conditioning on one true null's
p-value being small cannot make another true null's p-value more likely to be
large; multivariate normal test statistics with nonnegative pairwise
correlations satisfy it. Benjamini and Yekutieli (2001) prove that plain
Benjamini-Hochberg still controls $\text{FDR} \le (m_0/m)q$ under PRDS, with no
change to the procedure itself.

Under **arbitrary dependence**, PRDS can fail, and so can the plain procedure.
Benjamini and Yekutieli's correction replaces $q$ with $q/c(m)$, where
$c(m) = \sum_{i=1}^m 1/i \approx \ln m + \gamma$ for the Euler-Mascheroni
constant $\gamma$, and rejects $H_{(1)},\dots,H_{(k)}$ for the largest $k$ with
$p_{(k)} \le \big(k/(mc(m))\big)q$. This controls $\text{FDR} \le q$ under any
dependence structure among the p-values, at the cost of an effective threshold
roughly $\ln m$ times smaller than plain Benjamini-Hochberg's: the price of a
guarantee that asks nothing about how the tests correlate.

## The false discovery rate as an empirical Bayes quantity

Write the test statistics as $z_1,\dots,z_m$ (say, z-scores), drawn from a
mixture

$$f(z) = \pi_0 f_0(z) + (1-\pi_0) f_1(z)$$

where $\pi_0 = m_0/m$ is the proportion of true nulls, $f_0$ is the known null
density, and $f_1$ is an unknown non-null density. The **local false discovery
rate**

$$\text{fdr}(z) = \frac{\pi_0 f_0(z)}{f(z)}$$

is the posterior probability, under this two-groups model, that an observation
at $z$ came from the null component. Estimating $f$ nonparametrically from the
observed $z_i$ and plugging in an estimate of $\pi_0$ gives an estimated local
false discovery rate for any $z$.

Benjamini-Hochberg's tail-area false discovery rate at a threshold $z_0$,
$\text{Fdr}(z_0) = \pi_0 F_0(z_0)/F(z_0)$ using survival functions, equals the average of $\text{fdr}(z)$ over the rejected tail $z \ge z_0$, weighted by the mixture density: $\text{Fdr}(z_0) = \mathbb{E}_f[\text{fdr}(Z) \mid Z \ge z_0]$. Local fdr
and the tail-area quantity Benjamini-Hochberg controls are two views of the
same mixture model: one integrates a posterior probability over the tail, the
other, a step-up rule on ordered p-values, achieves a comparable bound without
ever fitting $f$ (Efron, 2007).

**Storey's estimate of $\pi_0$.** For a tuning constant $\lambda \in (0,1)$,
commonly $0.5$,

$$\hat\pi_0(\lambda) = \frac{\#\{i : p_i > \lambda\}}{m(1-\lambda)}$$

Because true alternative p-values concentrate near zero, almost all p-values
exceeding $\lambda$ come from true nulls, so counting them and rescaling by
$(1-\lambda)$ recovers $\pi_0$, up to a small conservative bias (Storey, 2002).
Plugging $\hat\pi_0$ into Benjamini-Hochberg in place of $1$, rejecting at $(k/m)(q/\hat\pi_0)$ rather than $(k/m)q$, is the adaptive procedure. It targets the slack in plain Benjamini-Hochberg's bound $(m_0/m)q$ and rejects at least as much whenever $\hat\pi_0 < 1$. Exact finite-sample control under independence needs two changes due to Storey, Taylor, and Siegmund (2004): add one to the count of p-values above $\lambda$, and never reject a p-value above $\lambda$. Without them, a small $\hat\pi_0$ arising by chance lets the procedure reject too much.

## Selective inference and the polyhedral lemma

Multiple testing corrects error across a family fixed before you look at the
data. A different multiplicity arises when the hypothesis reported, or the
model selected, was chosen by looking at the data first.

For the lasso at a fixed penalty $\lambda$,
$\hat\beta(\lambda) = \operatorname*{arg\,min}_\beta \tfrac{1}{2}\|y -
X\beta\|_2^2 + \lambda\|\beta\|_1$. Fix the active set $\hat A$ and sign vector
$\hat s$ that a given $y$ produces. Lee, Sun, Sun, and Taylor (2016) show that
the event $\{\hat A(y) = A,\ \hat s(y) = s\}$ is a polyhedron in $y$-space,

$$\{y : \Gamma y \le b\}$$

for a matrix $\Gamma$ and vector $b$ determined by $X$, $A$, and $s$: the
**polyhedral lemma**. Conditional on this event, and taking
$y \sim N(\mu, \sigma^2 I)$, any linear contrast $\eta^\top y$, including a
single coordinate of $\hat\beta$, follows a **truncated normal** distribution,
truncated to an interval computable from $\Gamma$, $b$, and $\eta$. Inverting
that truncated normal gives an exact p-value and confidence interval for the
selected coefficient, exact despite the coefficient under test having been
chosen by the same $y$ that tests it.

## Knockoffs

Selective inference conditions on the selection event to repair classical
inference. The **knockoff filter**, due to Barber and Candès (2015),
sidesteps conditioning by building multiplicity control into a symmetric
construction. For each variable $X_j$, construct a knockoff $\tilde X_j$ such
that swapping any subset of the pairs $(X_j, \tilde X_j)$ leaves the joint
distribution of $(X, \tilde X)$ unchanged, and $\tilde X$ carries no
information about $y$ beyond what $X$ already gives. Fitting a model on the
augmented design $[X, \tilde X]$ and computing a statistic $W_j$ per variable —
for the lasso, typically $W_j = |\hat\beta_j| - |\hat\beta_{\tilde\jmath}|$ —
gives a null variable's $W_j$ a sign that is, by exchangeability of $X_j$ and
$\tilde X_j$, an even coin flip, independent of the other signs. Selecting
$\{j : W_j \ge \tau\}$ for the data-dependent threshold

$$\tau = \min\left\{t > 0 : \frac{1 + \#\{j : W_j \le -t\}}{\#\{j : W_j \ge t\}} \le q\right\}$$

controls $\text{FDR} \le q$ in finite samples, with no asymptotic approximation. The original fixed-design knockoffs need the Gaussian linear model and $n \ge p$. The model-X knockoffs of Candès and colleagues (2018) drop both conditions, for any $n$ and $p$ and any law of $y$ given $X$, provided the joint distribution of the covariates is known: a guarantee neither Bonferroni, Holm, nor Benjamini-Hochberg offers once $p$ exceeds $n$.

## Where the conditions bite

**PRDS is an assumption, not a property you can read off a p-value list.**
Benjamini-Hochberg's exact bound $(m_0/m)q$ needs independence or PRDS, and
either can fail with a single negative correlation among test statistics in
the wrong place. When it fails, plain Benjamini-Hochberg's FDR can exceed $q$,
and only the Benjamini-Yekutieli correction is guaranteed, at the cost of the
$\ln m$ factor.

**The two-groups model assumes $f_0$ is correct.** Unmodelled correlation
between test statistics inflates their variance, so the observed null
distribution is wider than the theoretical one. Fitting the theoretical
$N(0,1)$ as $f_0$ then manufactures spurious discoveries; Efron's fix, an
empirical null estimated from the bulk of the data rather than assumed from
theory, matters most exactly where the naive fit is worst.

**The polyhedral lemma's exactness needs $\lambda$ fixed independent of the
data.** Choosing $\lambda$ by cross-validation, which almost every applied
lasso analysis does, uses the data twice, and the resulting selection event is
no longer the clean polyhedron the lemma describes. Extending exact
post-selection inference past a fixed, pre-specified $\lambda$ is a genuine
practical gap.

**The knockoff construction needs $X$'s joint distribution, or the linear
model's error structure, to be known well enough to build a valid
$\tilde X$.** A misspecified model for $X$ breaks the exchangeability the
entire guarantee rests on, silently, since nothing in the output signals that
the knockoffs were invalid.

## Stepping up

This tier treats the model, the dependence structure, and the selection
procedure as given quantities you reason about once. The research tier asks
what happens when none of them are given: false discovery rate control under
dependence so arbitrary that even Benjamini-Yekutieli's correction is the
wrong tool, replaced by e-values that combine safely across analyses with no
correction factor at all; the empirical question of whether decades of these
guarantees changed how much published science replicates; and the same
winner's-curse problem this tier solved for a single selected lasso
coefficient, reappearing at the scale of an entire public leaderboard choosing
among thousands of submitted models.
