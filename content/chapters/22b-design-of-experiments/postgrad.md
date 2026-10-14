---
tier: postgrad
minutes: 28
sources:
  - "Wu & Hamada, Experiments, ch. 3, 4, 5, 10"
  - "Montgomery, Design and Analysis of Experiments, ch. 4, 7, 8, 11, 14"
  - "Dean & Voss, Design and Analysis of Experiments, ch. 11, 15, 19"
  - "Pukelsheim, Optimal Design of Experiments, ch. 9"
questions:
  - q: >-
      Derive the two parameter relations of a BIBD with parameters
      $(v, b, r, k, \lambda)$.
    a: >-
      Count plots two ways: $b$ blocks of $k$ plots and $v$ treatments each
      on $r$ plots, so $bk = vr$. Fix treatment 1 and count pairs
      (treatment 1, other treatment) that share a block. Treatment 1 lies in
      $r$ blocks, and each holds $k - 1$ other treatments, giving
      $r(k-1)$. Each of the other $v - 1$ treatments meets treatment 1 in
      exactly $\lambda$ blocks, giving $\lambda(v-1)$. So
      $\lambda(v-1) = r(k-1)$.
  - q: >-
      A $2^5$ factorial is run in 4 blocks of 8, confounding ABC and CDE.
      Which effects are lost to blocks, and why?
    a: >-
      With $2^p = 4$ blocks you confound $2^p - 1 = 3$ effects: the two
      chosen and their generalised interaction. The product
      $ABC \cdot CDE = ABC^2DE = ABDE$, since squared letters drop. So ABC,
      CDE, and ABDE are confounded with blocks, and every main effect and
      two-factor interaction stays estimable within blocks.
  - q: >-
      Find the defining relation and resolution of the $2^{6-2}$ design with
      generators $E = ABC$ and $F = BCD$.
    a: >-
      The generators give words ABCE and BCDF, and their product
      $ABCE \cdot BCDF = ADEF$. The defining relation is
      $I = ABCE = BCDF = ADEF$. The shortest word has four letters, so the
      design has resolution IV. Main effects are aliased only with
      three-factor and higher interactions, and some two-factor interactions
      are aliased with each other, such as $AB = CE$.
  - q: >-
      In a split-plot design, why is the whole-plot factor tested against a
      different error term from the subplot factor?
    a: >-
      The whole-plot factor is randomised to whole plots, so two of its
      levels differ by whole-plot variation as well as subplot noise. The
      expected whole-plot error mean square is $\sigma^2 + b\sigma_\delta^2$,
      which matches the treatment mean square for A under $H_0$. Subplot
      comparisons happen within a whole plot, where $\delta$ cancels, so they
      use the subplot error with expectation $\sigma^2$. Testing A against
      the subplot error ignores $\sigma_\delta^2$ and gives an anticonservative
      test.
  - q: >-
      State the Kiefer-Wolfowitz equivalence theorem, and check it for the
      design with weight 1/3 at each of $-1, 0, 1$ for quadratic regression
      on $[-1, 1]$.
    a: >-
      For an approximate design $\xi$ with information matrix $M(\xi)$ for a
      $p$-parameter model, three statements are equivalent: $\xi$ maximises
      $\det M(\xi)$; $\xi$ minimises $\max_x d(x, \xi)$, where
      $d(x, \xi) = f(x)^\top M(\xi)^{-1} f(x)$; and $\max_x d(x, \xi) = p$.
      For $f(x) = (1, x, x^2)$ and the three-point design, $d(x, \xi)$ is a
      quartic in $x$ whose maximum over $[-1, 1]$ is 3, reached at the three
      support points. Since $p = 3$, the design is D-optimal.
---

The undergraduate tier gave each design its own recipe of sums of squares.
That works while every block holds every treatment and every factor runs at
every level. It fails when blocks are too small, when $2^k$ runs are too
many, or when one factor is too expensive to reset on every unit. This tier
writes every design as a linear model and reads its properties from one
matrix. Balanced incomplete blocks, confounding, fractions, split plots,
response surfaces, and optimal designs then become choices about that
matrix.

## What you already know

- Cochran's theorem: orthogonal projections of a normal vector give
  independent chi-square sums of squares
  ([The linear model](/book/22-the-linear-model)).
- A linear function $\boldsymbol\ell^\top\boldsymbol\beta$ is estimable if
  and only if $\boldsymbol\ell$ lies in the row space of $X$.
- The randomised block and Latin square analyses, missing plots, and Yates'
  algorithm for $2^k$ factorials.
- In a mixed model, a random factor's expected mean square decides which
  mean square serves as the F denominator.

## Designs as linear models

Take $v$ treatments in $b$ blocks, with $r_i$ replicates of treatment $i$,
block sizes $k_j$, and incidence matrix $N$ ($n_{ij}$ plots of treatment
$i$ in block $j$). The model is
$\mathbf y = \mu\mathbf 1 + X\boldsymbol\tau + Z\boldsymbol\beta + \boldsymbol\varepsilon$.
Eliminate the blocks by projecting onto the orthogonal complement of the
column space of $Z$. The reduced normal equations are
$C\hat{\boldsymbol\tau} = \mathbf Q$, with

$$C = R - NK^{-1}N^\top, \qquad \mathbf Q = \mathbf T - NK^{-1}\mathbf B$$

where $R = \operatorname{diag}(r_i)$, $K = \operatorname{diag}(k_j)$, and
$\mathbf T$ and $\mathbf B$ are treatment and block totals. $C$ is the
information matrix for treatments: its rows sum to zero, so its rank is at
most $v - 1$.

**Theorem.** Every treatment contrast is estimable if and only if
$\operatorname{rank} C = v - 1$, which happens exactly when the design is
connected. The estimate of a contrast is $\boldsymbol\ell^\top C^-\mathbf Q$
with variance $\sigma^2\boldsymbol\ell^\top C^-\boldsymbol\ell$, for any
generalised inverse $C^-$. The proof is the estimability criterion applied
to the projected model. The design is orthogonal, so the treatment and
block sums of squares add, when $n_{ij} = r_i k_j/n$. A complete block
design satisfies this, and an incomplete one can't.

## Balanced incomplete block designs

A balanced incomplete block design (BIBD) puts $v$ treatments in $b$ blocks
of size $k < v$, with each treatment $r$ times and each pair together in
$\lambda$ blocks. Counting plots and pairs gives the following relations:

$$bk = vr, \qquad \lambda(v-1) = r(k-1)$$

Fisher's inequality adds $b \ge v$. The proof shows
$NN^\top = (r-\lambda)I + \lambda J$ is non-singular, so $N$ has rank $v$.
Since $NN^\top$ has that form, the information matrix is completely
symmetric:

$$C = \frac{\lambda v}{k}\Big(I - \frac{1}{v}J\Big), \qquad \hat\tau_i = \frac{k}{\lambda v}Q_i$$

The intra-block analysis follows. The adjusted treatment sum of squares is
$(k/\lambda v)\sum_i Q_i^2$ on $v - 1$ degrees of freedom, and error has
$bk - b - v + 1$. Every pair has
$\operatorname{Var}(\hat\tau_i - \hat\tau_j) = 2k\sigma^2/(\lambda v)$. A
complete block design with the same $r$ gives $2\sigma^2/r$, so the
efficiency factor is $E = \lambda v/(rk) < 1$. For the Fano plane design
$(7, 7, 3, 3, 1)$, $E = 7/9 \approx 0.78$, and error has 8 degrees of
freedom. The loss is the price of blocks that hold only three treatments.
Kiefer (1975) proved that a BIBD, where one exists, is universally optimal
among block designs with the same $v$, $b$, and $k$. A completely symmetric
$C$ with maximal trace beats every competitor on every criterion that is
convex, permutation-invariant, and non-increasing when $C$ is scaled up.

## Confounding in blocks

A $2^k$ factorial in $2^p$ blocks of $2^{k-p}$ runs sacrifices
$2^p - 1$ effects to blocks. Choose $p$ independent effects to confound, and
their generalised interactions, products with squared letters removed, are
confounded too. Treat each effect as a linear form
$L = \sum_j \alpha_j x_j \pmod 2$, with $x_j \in \{0, 1\}$. The principal
block holds the runs with $L = 0$ for every chosen effect, and the other
blocks are its cosets. Run a $2^5$ in four blocks confounding ABC and CDE,
and ABDE is lost as well, while every main effect and two-factor
interaction stays clear.

**Partial confounding** confounds different effects in different
replicates. An effect confounded in one of $m$ replicates is estimated from
the other $m - 1$, with relative information $(m-1)/m$. You keep some
information on every interaction instead of none on one.

## Fractional factorials and resolution

A $2^{k-p}$ fractional factorial runs $2^{k-p}$ of the $2^k$ combinations.
Write the full factorial in $k - p$ basic factors, and set each extra factor
by a generator, such as $E = ABC$. The generators' words and all their
products form the **defining relation**, a group of $2^p - 1$ words equal to
$I$. Multiply an effect by every word to find its aliases: the fraction
estimates only their sum.

The **resolution** is the length of the shortest word. At resolution III,
main effects are clear of one another but aliased with two-factor
interactions. At IV, main effects are clear of two-factor interactions,
which alias with one another. At V, both are clear of each other. With generators
$E = ABC$ and $F = BCD$, a $2^{6-2}$ has
$I = ABCE = BCDF = ADEF$. That is resolution IV in 16 runs, against 64 for
the full design. Among designs of maximal resolution, **minimum aberration**
picks the one with the fewest shortest words. Fractions rest on effect
sparsity and hierarchy: few effects are active, and low-order effects
dominate.

## Split-plot designs

When one factor is hard to change, such as oven temperature, apply it to
whole plots and randomise an easy factor to subplots within each. With $r$
blocks, $a$ whole-plot levels, and $b$ subplot levels, the model is

$$y_{ijk} = \mu + \rho_i + \alpha_j + \delta_{ij} + \beta_k + (\alpha\beta)_{jk} + \varepsilon_{ijk}$$

with $\delta_{ij} \sim N(0, \sigma_\delta^2)$ and
$\varepsilon_{ijk} \sim N(0, \sigma^2)$. The data split into two strata,
two orthogonal subspaces with their own variances. The whole-plot error has
$(r-1)(a-1)$ degrees of freedom and expected mean square
$\sigma^2 + b\sigma_\delta^2$, and it tests A. The subplot error has
$a(r-1)(b-1)$ degrees of freedom and expectation $\sigma^2$, and it tests
B and AB. Cochran's theorem applies stratum by stratum.

## Response surfaces

To find the settings that maximise a response, fit a first-order model in
coded units and move along the path of steepest ascent,
$\mathbf x \propto \hat{\mathbf b}$. When the first-order fit shows
curvature, fit a second-order model
$\hat y = b_0 + \mathbf x^\top\mathbf b + \mathbf x^\top B\mathbf x$. Its
stationary point is $\mathbf x_s = -\tfrac12 B^{-1}\mathbf b$. The
eigenvalues of $B$ classify it: all negative is a maximum, and mixed signs
are a saddle. The central composite design supplies the data: a $2^k$
factorial or fraction, $2k$ axial points at distance $\alpha$, and centre
points. It is rotatable, with prediction variance depending only on
$\lVert\mathbf x\rVert$, when $\alpha = F^{1/4}$ for $F$ factorial points:
$\alpha = 1.414$ for $k = 2$ and $1.682$ for $k = 3$.

## Optimal design

An approximate design $\xi$ is a probability measure on the design region,
with information matrix $M(\xi) = \int f(x)f(x)^\top\,d\xi(x)$ for a
$p$-parameter model. D-optimality maximises $\det M(\xi)$, which shrinks the
volume of the confidence ellipsoid. A-optimality minimises
$\operatorname{tr} M(\xi)^{-1}$, the average variance of the estimates.
E-optimality maximises the smallest eigenvalue of $M(\xi)$, which bounds
the worst variance of any normalised linear combination.

**Theorem (Kiefer and Wolfowitz, 1960).** With
$d(x, \xi) = f(x)^\top M(\xi)^{-1}f(x)$, the following are equivalent:
$\xi^*$ is D-optimal; $\xi^*$ minimises $\max_x d(x, \xi)$; and
$\max_x d(x, \xi^*) = p$. The step that carries the proof is that
$\log\det$ is concave, and its directional derivative at $\xi^*$ towards a
point mass at $x$ is $d(x, \xi^*) - p$.

For quadratic regression on $[-1, 1]$, weight $1/3$ at each of $-1$, $0$,
and $1$ gives $\det M = 4/27$ and $\max_x d = 3 = p$, so it is D-optimal.
Four equally spaced points have D-efficiency
$(\det M/\det M^*)^{1/3} = 0.905$. A $2^k$ factorial has
$X^\top X = nI$, which makes it D-, A-, and E-optimal for the first-order
model on the cube.

## Where the conditions bite

- **Ignored strata.** Analyse a split plot as a blocked factorial with one
  pooled error and A is tested against roughly $\sigma^2$ instead of
  $\sigma^2 + b\sigma_\delta^2$. Its F ratio is too large. With $r = 3$,
  $a = 2$, $b = 4$, and $\sigma_\delta = \sigma$, a nominal 5% test
  rejects a true null about 26% of the time in simulation.
- **Aliasing is exact.** A resolution III fraction reports $A + BC$ as
  "the effect of A". If BC is large, you attribute it to A, and no amount of
  replication separates them. A foldover, the fraction with every sign
  reversed, frees main effects from two-factor interactions.
- **Optimality is model-relative.** The three-point quadratic design can't
  detect a cubic term, because it has no degrees of freedom for lack of fit.
  For a nonlinear model, $M$ depends on the unknown $\boldsymbol\theta$, so
  a D-optimal design is only locally optimal.
- **Randomisation versus normal theory.** Under Fisher's sharp null with
  additive unit effects, randomisation makes the treatment and error mean
  squares agree in expectation. Neyman (1935) showed that under the weaker
  null of zero average effect, with effects that vary across units, the two
  expectations need not agree in a Latin square.

## Stepping up

This tier fixed the design before seeing data and judged it by its
information matrix. The research tier lets the design change while data
arrive. Sequential and adaptive designs update which treatment or setting
comes next, bandits trade the precision of an estimate for reward during
the experiment, and Bayesian optimisation picks each point to learn the
most about an optimum. Online platforms run thousands of experiments where
users interfere with one another and analysts look at results every day.
That breaks the fixed-sample assumptions this tier relied on, and the
research tier asks what replaces them.
