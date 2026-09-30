---
tier: postgrad
minutes: 21
sources:
  - "Casella & Berger §10.3"
  - "Marden §16.1, ch. 17"
questions:
  - q: "In what precise sense is Pearson's X² the score test for the multinomial model?"
    a: "Parametrising the multinomial by $p_1,\\dots,p_{k-1}$ with $p_k = 1 - \\sum_{i<k} p_i$, the score vector at $p_0$ is $U_j = O_j/p_{0j} - O_k/p_{0k}$, and the Fisher information matrix has a closed-form inverse equal to the sampling covariance of $\\hat p = O/n$. Substituting that inverse into the score statistic $U^\\top I^{-1} U$ collapses, after algebra, to exactly $\\sum_i (O_i - np_{0i})^2/(np_{0i})$. Pearson's statistic is not merely similar to the score test in this model; it is the score test, expressed without the delta-method machinery that produces it in other models."
  - q: "Why are the likelihood ratio statistic G² and Pearson's X² asymptotically equivalent but not identical at finite n?"
    a: "Writing $O_i = E_i(1+\\delta_i)$ with $\\delta_i \\to_p 0$, a Taylor expansion of $2E_i(1+\\delta_i)\\ln(1+\\delta_i)$ around $\\delta_i = 0$ gives $2E_i\\delta_i + E_i\\delta_i^2 + O(\\delta_i^3)$. Summing over categories, the linear terms cancel because $\\sum O_i = \\sum E_i = n$, leaving $G^2 = X^2 + O_p(n^{-1/2})$. The two statistics share the same first-order limit, $\\chi^2_{k-1-m}$, but the discarded higher-order terms differ, so at finite $n$, and especially with small expected counts, they can give different p-values from the same table."
  - q: "Why does conditioning on both margins of a 2×2 table produce a hypergeometric distribution for the (1,1) cell?"
    a: "Under independence, the row and column margins are jointly sufficient for the two marginal probabilities that are nuisance parameters for the question of association. Conditioning on a sufficient statistic removes its dependence on the nuisance parameters entirely, and the conditional distribution of the (1,1) cell count given both margins fixed depends only on the odds ratio, equal to 1 under the null. Counting the tables consistent with the fixed margins gives the hypergeometric probability mass function directly, which is why the resulting test needs no large-sample approximation."
  - q: "Why can a table with hundreds of categories break the asymptotic argument behind Pearson's statistic even when the total sample size n is large?"
    a: "The multivariate central limit theorem behind $X^2 \\xrightarrow{d} \\chi^2_{k-1}$ holds $k$ fixed and sends $n \\to \\infty$. When $k$ grows alongside $n$, so that each expected count $np_i$ stays small even as $n$ grows, the individual terms in the sum no longer average out the way the fixed-$k$ argument requires, and the statistic's null distribution can depart from chi-square in both its centre and its tail. This sparse-table regime is a genuinely different asymptotic problem, not a slower version of the same one."
---

The undergraduate tier derived $X^2 \xrightarrow{d} \chi^2_{k-1}$ from the
multivariate central limit theorem and treated the likelihood ratio
statistic, Fisher's exact test, and the choice between sampling designs as
separate facts about the multinomial model. This tier shows they are one
fact viewed from different angles: $X^2$ is the score test for this model,
$G^2$ is its likelihood ratio twin, and the hypergeometric distribution
behind Fisher's test is what a sufficiency argument forces once you condition
on a table's margins.

## What you already know

- The score test statistic is $U(\theta_0)^\top I(\theta_0)^{-1} U(\theta_0)$,
  where $U$ is the score and $I$ the Fisher information, and it is
  asymptotically $\chi^2$ under the null with degrees of freedom equal to the
  dimension of $\theta$.
- The likelihood ratio statistic is
  $-2\ln\bigl(L(\theta_0)/L(\hat\theta)\bigr)$, asymptotically $\chi^2$ under
  the same regularity conditions as the score test.
- A statistic $T$ is sufficient for $\theta$ when the conditional
  distribution of the data given $T$ does not depend on $\theta$.
- An exponential family has density
  $p(x\mid\eta) = h(x)\exp(\eta^\top T(x) - A(\eta))$ for natural parameter
  $\eta$ and sufficient statistic $T$.
- $\chi^2_{k-1}$ arises as the squared length of a standard normal vector
  restricted to a hyperplane of dimension $k-1$.

## Pearson's statistic as a score test

**Theorem.** For the multinomial model with cell probabilities
$p = (p_1,\dots,p_{k-1})$, testing $H_0: p = p_0$ against the unrestricted
alternative, the score test statistic at $p_0$ equals Pearson's
$X^2 = \sum_i (O_i - np_{0i})^2/(np_{0i})$.

Parametrise by the first $k-1$ cells, with $p_k = 1 - \sum_{i<k}p_i$. The
score is $U_j = O_j/p_{0j} - O_k/p_{0k}$, and the Fisher information matrix
has entries $I_{jj} = n(1/p_{0j} + 1/p_{0k})$, $I_{jl} = n/p_{0k}$ for
$j \neq l$. The one step that carries the proof: this matrix has a
closed-form inverse, $I(p_0)^{-1} = \frac1n\bigl(\operatorname{diag}(p_0) -
p_0p_0^\top\bigr)$, restricted to the first $k-1$ coordinates, which is
exactly the sampling covariance of $\hat p = O/n$ under $p_0$. Substituting
this inverse into $U^\top I^{-1} U$ and simplifying the resulting sum
reproduces $X^2$ term for term. See Casella and Berger §10.3 for the full
algebra.

The identification matters beyond bookkeeping: Pearson's statistic inherits
every general property of score tests, including its local optimality against
alternatives close to $p_0$, without needing a separate derivation for the
multinomial case.

## The likelihood ratio statistic and its finite-sample gap from X²

The **likelihood ratio statistic** for the same hypothesis is

$$G^2 = 2\sum_{i=1}^{k} O_i \ln\left(\frac{O_i}{E_i}\right)$$

**Theorem.** Under $H_0$, as $n \to \infty$ with $k$ fixed,
$G^2 - X^2 \to 0$ in probability, so both converge to $\chi^2_{k-1-m}$.

Write $O_i = E_i(1 + \delta_i)$, where $\delta_i = (O_i - E_i)/E_i \to_p 0$.
Expanding $2E_i(1+\delta_i)\ln(1+\delta_i)$ to second order in $\delta_i$ and
summing, the first-order terms cancel because $\sum_i O_i = \sum_i E_i = n$,
leaving $G^2 = X^2 + O_p(n^{-1/2})$. The two statistics are asymptotically
interchangeable at first order, but the discarded terms are not negligible
in small or sparse tables, which is where the two can disagree in practice
and where the choice between them stops being a matter of taste.

## The multinomial as an exponential family, and the simplex

Writing the multinomial density in terms of log-odds relative to category
$k$, $\eta_i = \ln(p_i/p_k)$ for $i = 1,\dots,k-1$, gives

$$p(O \mid \eta) \propto \exp\left(\sum_{i=1}^{k-1} \eta_i O_i - nA(\eta)\right)$$

a full-rank $(k-1)$-parameter exponential family with sufficient statistic
$(O_1,\dots,O_{k-1})$. The parameter space is the open simplex in
$\mathbb{R}^{k-1}$. The square-root map $p \mapsto (\sqrt{p_1},\dots,
\sqrt{p_k})$ carries this simplex onto a patch of the unit sphere in
$\mathbb{R}^k$, and to leading order Pearson's statistic is $4n$ times the
squared Euclidean distance between the observed and hypothesised points
under that map. The exponential-family structure is also what makes fitting
a Poisson log-linear model to a table reproduce the same test: the deviance
of that generalized linear model equals $G^2$ exactly.

## Conditional inference and the hypergeometric distribution

For a $2\times2$ table with row totals $R_1, R_2$ and column totals
$C_1, C_2$ fixed, conditioning on both margins leaves a single free count,
the $(1,1)$ cell, and its conditional distribution under independence is
hypergeometric:

$$P(O_{11} = a \mid \text{margins}) =
\frac{\binom{R_1}{a}\binom{R_2}{C_1-a}}{\binom{n}{C_1}}$$

The margins are jointly sufficient for the marginal probabilities under
independence, which are nuisance parameters for the question of association;
conditioning on a sufficient statistic removes the nuisance parameters
exactly, with no approximation. Summing this exact distribution over tables
at least as extreme as the one observed is Fisher's exact test.

Conditioning on both margins is not the only defensible choice, and which
margins should be held fixed depends on which ones the sampling design
actually fixed. Fisher argued that both margins are ancillary to the
hypothesis of interest for a $2\times2$ table sampled without either margin
controlled in advance, which licenses conditioning on both. Critics, going
back to disputes between Fisher, Pearson, and Barnard over how to treat
tables where only one margin is fixed by design, have argued that an
unconditional test can be more powerful precisely because it does not throw
away information the conditioning discards. Both positions remain defensible
for different sampling designs, and the choice is a modelling decision, not
a computational one.

## Log-linear models

Treating each cell count $O_{ij}$ as Poisson with
$\ln\mathbb{E}[O_{ij}] = u + u_i + u_j + u_{ij}$ generalizes every test in
this chapter. Setting the interaction term $u_{ij} = 0$ reproduces the
independence model, with fitted values $\hat E_{ij} = R_iC_j/n$ and residual
deviance equal to $G^2$. Extending to a third categorical variable adds
higher-order interaction terms to the same linear predictor, turning a
two-way independence test into a hierarchy of models for three-way and
higher tables, fit and compared the way any generalized linear model is.

## Where the conditions bite

**Fixed-$k$ asymptotics do not survive growing $k$.** The score-test and
likelihood-ratio derivations above hold $k$ fixed and send $n \to \infty$.
When the number of categories grows with the sample size, so that expected
counts stay small no matter how large $n$ gets, the central limit argument
behind both $X^2$ and $G^2$ no longer applies, and their null distributions
can depart from $\chi^2$. This sparse regime is the subject of the research
tier.

**The degrees-of-freedom correction for estimated parameters needs the right
estimator.** The rule $df = k-1-m$ holds when the $m$ parameters are
estimated by maximum likelihood on the grouped multinomial counts, or by
minimum chi-square. Estimating them from the raw, ungrouped data before
grouping, a common shortcut, shifts the limiting null distribution of $X^2$
to lie stochastically between $\chi^2_{k-1-m}$ and $\chi^2_{k-1}$ rather than
equalling either one exactly, a result due to Chernoff and Lehmann.

**Conditioning is a choice, not a derivation from first principles.** Fisher's
exact test is exact relative to the reference set fixed by conditioning on
both margins. A different, equally defensible reference set, appropriate to
a design where only one margin was fixed in advance, gives a different exact
test with different power, and no theorem selects one reference set as
correct independent of the design.

**Cochran's rule of thumb is a heuristic, not a bound.** The guideline that
no more than 20% of cells should have an expected count below 5, and none
below 1, is not derived from the central limit argument's actual error rate;
it can be too lax for very skewed tables and too strict for tables close to
uniform. Mehta and Patel's network algorithm extends Fisher's exact
computation from $2\times2$ tables to general $r\times c$ tables, giving an
exact fallback wherever the heuristic's judgement is in doubt.

## Stepping up

This tier fixed the number of categories and let the sample size grow. The
research tier asks what happens when that assumption is the one under
strain: testing multinomials whose category count scales with, or exceeds,
the sample size, where the classical chi-square limit fails outright and a
different theory of testing is needed. It also follows the exact,
conditioning-based reasoning behind Fisher's test into machine learning,
where a confusion matrix comparing two classifiers on the same test items,
or a reliability diagram binning predictions by confidence, is a contingency
table asking for exactly this chapter's tools, applied at a scale this
chapter's asymptotics were never built for.
