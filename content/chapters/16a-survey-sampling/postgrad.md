---
tier: postgrad
minutes: 24
sources:
  - "Särndal, Swensson & Wretman, Model Assisted Survey Sampling, ch. 2–3, 6–7, 15"
  - "Cochran, Sampling Techniques, ch. 9A"
  - "Lohr, Sampling: Design and Analysis, ch. 6, 8, 11"
  - "Deville & Särndal (1992), Calibration estimators in survey sampling, JASA 87"
questions:
  - q: "State the condition under which the Horvitz–Thompson estimator is unbiased for the population total, and explain why no assumption about the $y_i$ is needed."
    a: "It is unbiased whenever every unit has a positive inclusion probability, $\\pi_i > 0$ for all $i$ in the population. Write $\\hat T_{HT} = \\sum_{i=1}^N I_iy_i/\\pi_i$ with $I_i$ the inclusion indicator. The $y_i$ are fixed constants and $\\mathbb{E}_p[I_i] = \\pi_i$, so linearity gives $\\mathbb{E}_p[\\hat T_{HT}] = \\sum_i y_i = T$. The only random objects are the indicators, whose law you chose, so the argument holds for every possible list of values."
  - q: "Why does the Sen–Yates–Grundy form of the variance need a fixed sample size, and what makes its estimator nonnegative?"
    a: "The SYG form rewrites $\\sum_i\\sum_j \\Delta_{ij}\\check y_i\\check y_j$ as $-\\tfrac{1}{2}\\sum_{i\\neq j}\\Delta_{ij}(\\check y_i - \\check y_j)^2$, with $\\check y_i = y_i/\\pi_i$. The rewrite uses $\\sum_j \\Delta_{ij} = 0$ for every $i$, which holds because $\\sum_j \\pi_{ij} = n\\pi_i$ when every sample has size $n$. The estimator weights each squared difference by $(\\pi_i\\pi_j - \\pi_{ij})/\\pi_{ij}$, so it is nonnegative for every sample when $\\pi_{ij} \\le \\pi_i\\pi_j$ for all pairs."
  - q: "What does it mean for the GREG estimator to be model-assisted rather than model-based?"
    a: "GREG uses a working regression of $y$ on auxiliary variables to choose weights, but its design-based properties do not depend on the model being true. It is approximately design-unbiased and design-consistent under any population, with approximate variance equal to the Horvitz–Thompson variance of the population residuals $E_i = y_i - \\mathbf{x}_i^\\top\\mathbf{B}$. A good model makes the residuals small and the estimator precise. A bad model costs precision, never validity."
  - q: "What does Basu's elephant example show about the Horvitz–Thompson estimator?"
    a: "A circus owner gives one typical elephant inclusion probability $99/100$ and the other 49 each $1/4900$, then draws one elephant. The HT estimate is $(100/99)y$ if the typical elephant is drawn and $4900y$ otherwise. It is exactly unbiased and absurd in either case. Unbiasedness over the design says nothing useful when the $\\pi_i$ bear no relation to the $y_i$, and HT variance is small only when $\\pi_i$ is roughly proportional to $y_i$."
  - q: "How does weighting-class adjustment correct for nonresponse, and what assumption makes it work?"
    a: "Within each weighting class $c$, estimate the response propensity by the weighted response rate $\\hat\\phi_c = \\sum_{\\text{resp}} d_i / \\sum_{s} d_i$ and multiply each respondent's design weight $d_i = 1/\\pi_i$ by $1/\\hat\\phi_c$. This treats response as a second phase of sampling with known structure. It removes the bias when every unit in a class responds with the same probability, independently of $y$, which is a missing-at-random assumption within classes. If response depends on $y$ within a class, a bias of order $\\operatorname{Cov}(\\phi_i, y_i)/\\bar\\phi$ remains."
---

The undergraduate tier derived a variance formula for each design in turn:
simple random, stratified, systematic, cluster, two-stage. Each derivation
used the same trick, inclusion indicators with known moments, and the
postgraduate question is what that trick proves in general. If the
population values are fixed and only the selection is random, how much can be
said about any design at all? The answer is one estimator, one variance
formula, and a clean account of where auxiliary information and models enter
without becoming assumptions.

## What you already know

- SRSWOR gives $\operatorname{Var}(\bar y) = (1-f)S_U^2/n$, and stratification gives $\sum_h W_h^2(1-f_h)S_h^2/n_h$.
- Ratio and regression estimators reduce variance when $y$ is correlated with a known auxiliary $x$.
- The design-based view of [What statistics answers](/book/01-what-statistics-answers) holds the $y_i$ fixed and puts all randomness in the inclusion indicators.
- The delta method linearises a smooth function of means to first order.
- Generalised least squares minimises $\sum_i (y_i - \mathbf{x}_i^\top\beta)^2/c_i$.

## The design as the probability space

Let $U = \{1, \dots, N\}$ be a labelled population with fixed values $y_i$.
A **sampling design** is a probability distribution $p(\cdot)$ on subsets
$s \subseteq U$. Everything probabilistic is with respect to $p$, written
$\mathbb{E}_p$ and $\operatorname{Var}_p$. The design enters inference only
through two families of numbers:

$$\pi_i = \sum_{s \ni i} p(s), \qquad \pi_{ij} = \sum_{s \ni i, j} p(s)$$

the first- and second-order inclusion probabilities, with $\pi_{ii} = \pi_i$.
Write $\Delta_{ij} = \pi_{ij} - \pi_i\pi_j$, which is
$\operatorname{Cov}_p(I_i, I_j)$. Two identities follow from
$\sum_i I_i = n(s)$. For every design, $\sum_i \pi_i = \mathbb{E}_p[n(s)]$.
For a fixed-size design, $\sum_{j} \pi_{ij} = n\pi_i$, so $\sum_j \Delta_{ij} = 0$.

## The Horvitz–Thompson estimator

**Theorem (Horvitz and Thompson, 1952).** If $\pi_i > 0$ for every $i \in U$,
then

$$\hat T_{HT} = \sum_{i \in s} \frac{y_i}{\pi_i}$$

is unbiased for $T = \sum_{i \in U} y_i$, with variance
$\operatorname{Var}_p(\hat T_{HT}) = \sum_{i}\sum_{j} \Delta_{ij}\,\check y_i\check y_j$,
where $\check y_i = y_i/\pi_i$.

The proof is linearity applied to $\sum_i I_i\check y_i$, and the variance is
the covariance expansion of the same sum. If some $\pi_i = 0$, the estimator
targets the total over the units with positive probability, and no design
argument reaches the rest.

**Theorem (Sen, 1953; Yates and Grundy, 1953).** For a fixed-size design,

$$\operatorname{Var}_p(\hat T_{HT}) = -\frac{1}{2}\sum_{i \ne j} \Delta_{ij}\,(\check y_i - \check y_j)^2$$

and, if every $\pi_{ij} > 0$, an unbiased estimator is
$\hat V_{SYG} = \frac{1}{2}\sum_{i \ne j \in s} \frac{\pi_i\pi_j - \pi_{ij}}{\pi_{ij}}(\check y_i - \check y_j)^2$.

The step that carries it is $\sum_j \Delta_{ij} = 0$. Expanding the square
reproduces the Horvitz–Thompson form exactly. The estimator is unbiased
because each term $g(i, j)$ in a double sum over $s$ estimates
$\sum_{i,j} g(i,j)$ once divided by $\pi_{ij}$. Two consequences matter in
practice. The variance is zero when $\check y_i$ is constant, that is, when
$\pi_i \propto y_i$. The estimator is nonnegative for every sample when
$\pi_{ij} \le \pi_i\pi_j$, which designs such as Sampford's satisfy.

For SRSWOR, $\pi_i = n/N$ and $\pi_{ij} = n(n-1)/[N(N-1)]$, and the theorem
returns $N^2(1-f)S_U^2/n$. Stratified and cluster formulas follow the same
way from their own $\pi_{ij}$.

**Theorem (Godambe, 1955; Basu, 1971).** For a design that is not a census,
no design-unbiased estimator of $T$ has uniformly minimum variance. For any
fixed $y^\ast$, the difference estimator
$T^\ast + \sum_{i \in s}(y_i - y_i^\ast)/\pi_i$ is unbiased with zero
variance at $y^\ast$. A uniformly best estimator would then have zero
variance everywhere, which no estimator that misses a unit can have.
Godambe proved the same within the linear class $\sum_{i \in s}w_{si}y_i$
for every design except unicluster ones, whose possible samples are
pairwise disjoint, such as systematic sampling. Horvitz–Thompson is
admissible, but the choice among admissible estimators needs something
beyond the design: auxiliary information, or a model.

## Sampling with probability proportional to size

If a size measure $x_i > 0$ is known for every unit and $y$ is roughly
proportional to $x$, the Sen–Yates–Grundy form says to make $\pi_i$
proportional to $x_i$.

**With replacement.** Draw $n$ units independently with probabilities
$p_i = x_i/T_x$. The **Hansen–Hurwitz** estimator and its variance are
$\hat T_{HH} = n^{-1}\sum_{k=1}^n y_{i_k}/p_{i_k}$ and
$\operatorname{Var}(\hat T_{HH}) = n^{-1}\sum_i p_i(y_i/p_i - T)^2$. Being a
mean of $n$ i.i.d. terms, it has the unbiased variance estimator
$\frac{1}{n(n-1)}\sum_k (y_{i_k}/p_{i_k} - \hat T_{HH})^2$.

**Without replacement.** A $\pi$ps design has $\pi_i = nx_i/T_x$, which
requires $nx_i \le T_x$; units that would exceed 1 go into a take-all
stratum. Many designs achieve these $\pi_i$, and they differ in $\pi_{ij}$.
Sampford's design gives tractable $\pi_{ij}$ satisfying the SYG
nonnegativity condition. Systematic $\pi$ps is simple but can set
$\pi_{ij} = 0$ for some pairs. The Rao–Hartley–Cochran random-group method
avoids second-order probabilities altogether. Under Sampford's design, HT has
variance no larger than Hansen–Hurwitz on the same $p_i$, because without
replacement no draw is wasted on a repeat.

## A small design you can enumerate

Take $N = 4$ units with $y = (11, 19, 32, 38)$, so $T = 100$, and size
measure $x = (1, 2, 3, 4)$. Use a fixed-size design with $n = 2$ and
$\pi_i = 2x_i/10 = (0.2, 0.4, 0.6, 0.8)$, with the following pair
probabilities:

| Sample | $\{1,2\}$ | $\{1,3\}$ | $\{1,4\}$ | $\{2,3\}$ | $\{2,4\}$ | $\{3,4\}$ |
|---|---|---|---|---|---|---|
| $p(s)$ | 0.02 | 0.08 | 0.10 | 0.10 | 0.28 | 0.42 |
| $\hat T_{HT}$ | 102.5 | 108.3 | 102.5 | 100.8 | 95.0 | 100.8 |
| $\hat V_{SYG}$ | 168.8 | 1.4 | 33.8 | 47.6 | 0.0 | 4.9 |

The $\hat T_{HT}$ values average to exactly 100 under $p$. The variance is
13.67, and the $\hat V_{SYG}$ values also average to 13.67. Every
$\pi_{ij} \le \pi_i\pi_j$, so no estimate is negative. For comparison,
$N\bar y$ under SRSWOR with $n = 2$ has variance 600, and Hansen–Hurwitz with
$p_i = x_i/10$ has 19.17. Matching $\pi_i$ to $y_i$ cut the variance by a
factor of 44.

## Model-assisted estimation and calibration

Suppose a vector $\mathbf{x}_i$ is known for every unit, or at least its
population total $\mathbf{T}_x$ is. Fit a working model
$y_i = \mathbf{x}_i^\top\beta + \varepsilon_i$ with
$\operatorname{Var}(\varepsilon_i) \propto c_i$, using design-weighted least
squares:

$$\hat{\mathbf{B}} = \Bigl(\sum_{i \in s}\frac{\mathbf{x}_i\mathbf{x}_i^\top}{c_i\pi_i}\Bigr)^{-1}\sum_{i \in s}\frac{\mathbf{x}_iy_i}{c_i\pi_i}, \qquad \hat T_{GREG} = \hat T_{HT} + (\mathbf{T}_x - \hat{\mathbf{T}}_{x,HT})^\top\hat{\mathbf{B}}$$

The **generalised regression estimator** corrects the HT estimate by the
amount the sample misses the known auxiliary totals. It is a weighted sum
$\sum_{i \in s} w_iy_i$ whose weights satisfy the **calibration equations**
$\sum_{i \in s} w_i\mathbf{x}_i = \mathbf{T}_x$.

**Theorem (Särndal, Swensson and Wretman, ch. 6).** Under regularity
conditions on a sequence of populations and designs, $\hat T_{GREG}$ is
design-consistent, with bias negligible against its standard error. For a
fixed-size design its approximate variance is

$$\operatorname{AV}(\hat T_{GREG}) = -\frac{1}{2}\sum_{i \ne j}\Delta_{ij}\Bigl(\frac{E_i}{\pi_i} - \frac{E_j}{\pi_j}\Bigr)^2, \qquad E_i = y_i - \mathbf{x}_i^\top\mathbf{B}$$

where $\mathbf{B}$ is the census version of $\hat{\mathbf{B}}$. Linearisation
carries the proof: $\hat{\mathbf{B}} - \mathbf{B} = O_p(n^{-1/2})$ multiplies
another $O_p(n^{-1/2})$ term. None of this needs the model to be true. That
is what model-assisted means. The ratio estimator is GREG with $x$ scalar and
$c_i = x_i$. Post-stratification is GREG with stratum indicators.

**Theorem (Deville and Särndal, 1992).** Choose weights $w_i$ close to the
design weights $d_i = 1/\pi_i$ in the distance
$\sum_{i \in s}c_i(w_i - d_i)^2/d_i$, subject to the calibration
equations. The solution is the GREG weight. Other distances, such as the
raking distance, give weights asymptotically equivalent to GREG and can keep
weights positive.

## Design effects and nonresponse weighting

Kish's **design effect** compares an estimator's variance with that of SRSWOR
of the same size, $\text{deff} = \operatorname{Var}_p(\hat\theta)/\operatorname{Var}_{\text{srs}}(\hat\theta)$,
and $n/\text{deff}$ is the effective sample size. Clustering contributes about
$1 + (\bar M - 1)\rho$. Unequal weights unrelated to $y$ contribute
$1 + \text{CV}_w^2$, the relative variance of the weights.

Nonresponse adds a second phase. Let unit $i$ respond with propensity
$\phi_i > 0$, independently across units. If $\phi_i$ were known, the
estimator $\sum_{\text{resp}} y_i/(\pi_i\phi_i)$ would be unbiased by the same
linearity argument. In practice you estimate $\phi_i$ by the weighted
response rate inside a weighting class, or by a logistic model in
$\mathbf{x}_i$. Bias vanishes when $\phi_i$ depends only on what the classes or
the model capture. Otherwise the respondent mean has bias about
$\operatorname{Cov}_U(\phi_i, y_i)/\bar\phi$, and calibrating the respondent
weights to known totals reduces it only as far as $\mathbf{x}$ predicts $y$ or
$\phi$.

## Where the conditions bite

**Positivity.** Basu's elephant (1971) is the standard warning. A circus
owner with 50 elephants gives one typical elephant, Sambo, inclusion
probability $99/100$ and each of the rest $1/4900$, then weighs one. HT
returns $(100/99)y_{\text{Sambo}}$ or $4900y_{\text{Jumbo}}$: unbiased, and
useless. HT is efficient only when $\pi_i$ tracks $y_i$. When $\pi_i$ is
unrelated to $y_i$, the Hájek ratio $\sum_s y_i/\pi_i \,/\, \sum_s 1/\pi_i$
is usually better, despite its $O(1/n)$ bias.

**Second-order probabilities.** Systematic samples have $\pi_{ij} = 0$ for
most pairs, so no unbiased variance estimator exists. Designs violating
$\pi_{ij} \le \pi_i\pi_j$ can produce negative SYG estimates.

**Asymptotics.** A finite population has no $n \to \infty$. Normality of
$\hat T_{HT}$ needs a sequence of nested populations with $N - n \to \infty$
and a Lindeberg-type condition on the $y_i$ (Hájek, 1960, for SRSWOR). A few
huge units, as in business surveys, break it.

**Informative nonresponse.** No weighting removes bias when response depends
on $y$ after conditioning on everything observed. The design-based guarantee
holds for the selection you controlled and stops at the response you did not.

## Stepping up

This chapter has no research tier of its own, and the research tier of
[What statistics answers](/book/01-what-statistics-answers) picks up its
thread. It asks what remains of design-based inference when there is no
design: online panels, scraped data, and administrative records whose
inclusion mechanism is unknown. Meng's data-defect decomposition shows that a
huge biased sample can carry the information of a tiny random one, and the
open problems there concern estimating the defect without a probability
sample to anchor it. The same inclusion probabilities reappear in machine
learning as importance weights, in evaluating models on actively sampled test
sets and in off-policy evaluation.
