---
tier: undergrad
minutes: 24
sources:
  - "Montgomery, Design and Analysis of Experiments, ch. 1, 4, 5, 6"
  - "Gupta & Kapoor, Fundamentals of Applied Statistics, Design of Experiments"
  - "Wackerly ch. 12"
questions:
  - q: >-
      State Fisher's three principles of design and say what each one buys
      the analysis.
    a: >-
      Replication applies each treatment to several units, which gives an
      estimate of the error variance $\sigma^2$ and shrinks the variance of a
      treatment mean to $\sigma^2/r$. Randomisation assigns treatments to
      units by a chance device, which makes the error terms behave as
      independent of the treatments and makes the F test valid even for
      influences nobody measured. Local control groups similar units into
      blocks and compares treatments within blocks, which removes the
      between-block variation from the error and so makes the error mean
      square smaller. Replication and randomisation make the analysis valid;
      local control makes it efficient.
  - q: >-
      In a randomised block design with $t = 4$ treatments and $r = 3$
      blocks, why does the error carry 6 degrees of freedom rather than the 8
      a completely randomised design with 12 units would have?
    a: >-
      The total has $rt - 1 = 11$ degrees of freedom. Treatments take
      $t - 1 = 3$ and blocks take $r - 1 = 2$, leaving
      $(r-1)(t-1) = 6$ for error. A completely randomised design has no block
      term, so its error keeps $12 - 4 = 8$. Blocking spends 2 degrees of
      freedom to remove block-to-block variation, which pays off whenever the
      blocks differ by much more than the plots within them.
  - q: >-
      Why does a Latin square need as many replicates as treatments, and what
      does it cost in error degrees of freedom?
    a: >-
      Each treatment must appear exactly once in every row and once in every
      column. With $t$ treatments and $t$ rows, each row holds every
      treatment once, so the square has $t$ rows, $t$ columns, and $t^2$
      plots, and each treatment is replicated $t$ times. Rows, columns, and
      treatments each take $t - 1$ degrees of freedom, so error keeps
      $t^2 - 1 - 3(t-1) = (t-1)(t-2)$. For $t = 3$ that is only 2, which is
      why Latin squares smaller than $4 \times 4$ are rarely used alone.
  - q: >-
      After you fill a missing plot with its least-squares estimate, what two
      corrections does the analysis need?
    a: >-
      The estimate is not data, so subtract one degree of freedom from error
      and from the total. The treatment sum of squares computed from the
      filled table is also too large, so subtract the bias before forming the
      F ratio; in a randomised block design the bias is
      $[B - (t-1)x]^2/[t(t-1)]$, with $B$ the observed total of the block
      holding the missing plot. The error sum of squares from the filled
      table is already correct.
  - q: >-
      In a $2^2$ factorial, what does a non-zero AB interaction mean in terms
      of the effect of A?
    a: >-
      The interaction is half the difference between the effect of A at the
      high level of B and the effect of A at the low level of B. A non-zero
      value means the change in response from raising A depends on where B
      is set. A one-factor-at-a-time experiment that varies A with B fixed at
      one level measures only one of the two effects, and it can't tell you
      the other.
---

[Analysis of variance](/book/22a-analysis-of-variance) split a table of
yields without asking where it came from. The same twelve plots can give a
useless experiment or a sharp one, depending only on which fertiliser goes
where. You build the three classical layouts, recover from a lost plot, and
measure several factors and their interactions at once.

## What you already know

- One-way ANOVA splits the total sum of squares into between-group and
  within-group parts, tested by an $F$ ratio of mean squares.
- Two-way ANOVA adds a second factor and, with replication, an interaction.
- Random assignment makes treatment independent of everything about the
  units, measured or not ([Causal questions](/book/26-causal-questions)).
- A contrast $\sum c_i \bar y_i$ with $\sum c_i = 0$ compares treatment means.

## Fisher's three principles

Every design in this chapter combines Fisher's three principles:

- **Replication.** Apply each treatment to $r$ units. This estimates
  $\sigma^2$ and makes a treatment mean's variance $\sigma^2/r$.
- **Randomisation.** Assign treatments by a chance device. The errors are
  then independent of the treatments, so the F test is valid even against
  influences nobody measured.
- **Local control.** Group alike units into blocks, and compare treatments
  within each block. Between-block variation then leaves the error.

Replication and randomisation make the analysis valid. Local control makes
it efficient.

## The completely randomised design

The completely randomised design (CRD) assigns $t$ treatments to $N$ units
entirely at random, with $r_i$ units on treatment $i$. Its model is
one-way ANOVA:

$$y_{ij} = \mu + \tau_i + \varepsilon_{ij}, \qquad \textstyle\sum_i r_i\tau_i = 0, \qquad \varepsilon_{ij} \sim N(0, \sigma^2)$$

Use a CRD when units are homogeneous, such as pots. It allows unequal replication and keeps the most error degrees of freedom,
$N - t$. On a heterogeneous field, all the soil variation lands in error.

## The randomised block design

The randomised block design (RBD) groups the units into $r$ blocks of $t$
alike units, and randomises the $t$ treatments separately within each block.
Its model adds a block effect:

$$y_{ij} = \mu + \tau_i + \beta_j + \varepsilon_{ij}, \qquad i = 1,\dots,t, \quad j = 1,\dots,r$$

With treatment totals $T_i$, block totals $B_j$, grand total $G$, and
$\text{CF} = G^2/(rt)$, the sums of squares are as follows:

$$\text{SSTr} = \frac{\sum_i T_i^2}{r} - \text{CF}, \qquad \text{SSB} = \frac{\sum_j B_j^2}{t} - \text{CF}$$

The error sum of squares is $\text{SSE} = \text{SST} - \text{SSTr} - \text{SSB}$
with $(r-1)(t-1)$ degrees of freedom. Test treatments with
$F = \text{MSTr}/\text{MSE}$ on $(t-1, (r-1)(t-1))$ degrees of freedom.

Take four fertilisers, A to D, in three fields as blocks. The following
table gives yields in kilograms per plot:

| Field | A | B | C | D | $B_j$ |
|---|---|---|---|---|---|
| 1 | 20 | 24 | 27 | 21 | 92 |
| 2 | 17 | 22 | 23 | 18 | 80 |
| 3 | 23 | 26 | 31 | 24 | 104 |
| $T_i$ | 60 | 72 | 81 | 63 | 276 |

With $\text{CF} = 276^2/12 = 6348$, the following ANOVA table results:

| Source | SS | df | MS | F |
|---|---|---|---|---|
| Fertilisers | 90 | 3 | 30 | 45.0 |
| Fields | 72 | 2 | 36 | 54.0 |
| Error | 4 | 6 | 0.667 | |
| Total | 166 | 11 | | |

Since $F_{3,6,0.05} = 4.76$, the fertilisers differ ($p = 0.0002$).
Analyse the same twelve numbers as a CRD and the field variation joins the
error: $\text{SSE} = 76$ on 8 degrees of freedom,
$\text{MSE} = 9.5$, $F = 3.16$, and $p = 0.086$. Blocking removed the soil
from the comparison.

## The Latin square design

When units vary in two directions, such as slope and moisture, a Latin
square controls both. Lay out $t^2$ plots in $t$
rows and $t$ columns, with each treatment once in every row and every
column. Randomise by permuting a square's rows, columns, and labels. The
model is as follows:

$$y_{ijk} = \mu + \rho_i + \gamma_j + \tau_k + \varepsilon_{ijk}$$

Rows, columns, and treatments each take $t - 1$ degrees of freedom, with sums
of squares from their totals as in the RBD. Error keeps $(t-1)(t-2)$ degrees of freedom, so a $3 \times 3$
square leaves only 2.

## Efficiency of a design

To measure what blocking gained, estimate the error mean square the same
plots would have given without blocks: block variation joins the error, and
treatment degrees of freedom count as pure error. The efficiency of an RBD relative to a CRD is then

$$E_{\text{RBD:CRD}} = \frac{(r-1)\,\text{MSB} + r(t-1)\,\text{MSE}}{(rt-1)\,\text{MSE}}$$

For the fertilisers, $E = (2 \times 36 + 3 \times 3 \times 0.667)/(11 \times 0.667) = 10.6$.
A CRD would need about ten times the plots. A Latin square with mean squares
$\text{MSR}$, $\text{MSC}$, and $\text{MSE}$ gives two ratios:

$$E_{\text{LSD:RBD}} = \frac{\text{MSC} + (t-1)\,\text{MSE}}{t\,\text{MSE}}, \qquad E_{\text{LSD:CRD}} = \frac{\text{MSR} + \text{MSC} + (t-1)\,\text{MSE}}{(t+1)\,\text{MSE}}$$

The first treats rows as the blocks of an RBD.

## Missing plots

Fill a lost plot with the value $x$ that minimises the error sum of
squares. For an RBD, with $B$, $T$, and $G$ the observed totals of its block,
its treatment, and the table, the estimate is

$$x = \frac{rB + tT - G}{(r-1)(t-1)}$$

For a Latin square, with $R$, $C$, and $T$ the observed totals of its row,
column, and treatment, the estimate is

$$x = \frac{t(R + C + T) - 2G}{(t-1)(t-2)}$$

Analyse the filled table, then make two corrections. Subtract one degree of
freedom from error and total. Then subtract a bias from the treatment sum
of squares: $[B - (t-1)x]^2/[t(t-1)]$ in an RBD, and
$[G - R - C - (t-1)T]^2/[(t-1)(t-2)]^2$ in a Latin square.

Suppose fertiliser C's plot in field 2 is lost. The observed totals are
$B = 57$, $T = 58$, and $G = 253$, so
$x = (3 \times 57 + 4 \times 58 - 253)/6 = 25$. The filled table gives
$\text{SSTr} = 107$ and $\text{SSE} = 2$ on 5 degrees of freedom. The bias
is $(57 - 75)^2/12 = 27$, so the corrected treatment sum of squares is 80.
Least squares on the 11 real plots gives the same two numbers.

## Factorial experiments at two levels

A $2^k$ factorial runs every combination of $k$ factors at a low and a high
level. Name a run by the letters of its high factors, so a $2^2$ design has
runs $(1)$, $a$, $b$, and $ab$, and let each name also stand for the run's
total over $r$ replicates.

The main effect of A averages the change from raising A, and AB measures
how that change depends on B:

$$A = \frac{1}{2r}\big[(ab - b) + (a - (1))\big], \qquad AB = \frac{1}{2r}\big[(ab - b) - (a - (1))\big]$$

A one-factor-at-a-time experiment can't see AB. In a $2^k$ design with $r$
replicates, every effect has the form $\text{contrast}/(r\,2^{k-1})$, and its
sum of squares is $\text{contrast}^2/(r\,2^k)$ on one degree of freedom. The
sign of each run in a contrast is the product of the signs of the factors in
the effect's name.

## Yates' algorithm

Yates' algorithm finds all $2^k$ contrasts in $k$ passes. List the run
totals in standard order: $(1), a, b, ab, c, ac, bc, abc$. To
build the next column, write the sums of successive pairs in its top half
and the differences, second minus first, in its bottom half. After $k$
columns, the first entry is the grand total and the others are the contrasts
for $A, B, AB, C, AC, BC, ABC$ in the same standard order.

When a block can't hold all $2^k$ runs, split them by the sign of a
high-order interaction. For a $2^3$ in two blocks of four, put the runs
with a $+$ in the ABC contrast, $a, b, c, abc$, in one block and the rest
in the other. The ABC contrast then also measures the difference between
the blocks, so ABC is **confounded** with blocks and lost. Every other
effect stays clear.

## Assumptions and when they fail

- **Additivity of block and treatment.** If a fertiliser helps more on poor
  soil, that interaction sits in the error, inflates MSE, and costs power.
  Tukey's one-degree-of-freedom test checks for it.
- **Randomisation within each block.** A systematic layout can line up with
  a gradient inside the block.
- **Normal errors with constant variance.** The F tests are exact under
  this. Balanced designs tolerate mild non-normality well. Check residuals.
- **Independent plots.** Fertiliser washing into a neighbour breaks this.
- **Higher-order interactions negligible.** An unreplicated $2^k$ has no
  error degrees of freedom unless you pool high-order interactions into
  error, which is valid only when those interactions are truly zero.

## A worked example

A chemist studies yield (percent) in a $2^3$ factorial with temperature (A),
pressure (B), and catalyst (C), with $r = 2$ replicates. The following table
gives the replicates and run totals:

| Run | $(1)$ | $a$ | $b$ | $ab$ | $c$ | $ac$ | $bc$ | $abc$ |
|---|---|---|---|---|---|---|---|---|
| Replicates | 18, 20 | 27, 29 | 19, 19 | 28, 30 | 20, 22 | 35, 37 | 21, 23 | 36, 38 |
| Total | 38 | 56 | 38 | 58 | 42 | 72 | 44 | 74 |

The following table shows Yates' three passes, each effect as
$\text{contrast}/8$, and each sum of squares as $\text{contrast}^2/16$:

| Run | Total | (1) | (2) | (3) | Effect | Estimate | SS |
|---|---|---|---|---|---|---|---|
| $(1)$ | 38 | 94 | 190 | 422 | $I$ | | |
| $a$ | 56 | 96 | 232 | 98 | A | 12.25 | 600.25 |
| $b$ | 38 | 114 | 38 | 6 | B | 0.75 | 2.25 |
| $ab$ | 58 | 118 | 60 | 2 | AB | 0.25 | 0.25 |
| $c$ | 42 | 18 | 2 | 42 | C | 5.25 | 110.25 |
| $ac$ | 72 | 20 | 4 | 22 | AC | 2.75 | 30.25 |
| $bc$ | 44 | 30 | 2 | 2 | BC | 0.25 | 0.25 |
| $abc$ | 74 | 30 | 0 | -2 | ABC | -0.25 | 0.25 |

The replicate pairs give $\text{SSE} = 14$ on 8 degrees of freedom, so $\text{MSE} = 1.75$ and $F_{1,8,0.05} = 5.32$. Then
$F_A = 343$, $F_C = 63$, and $F_{AC} = 17.3$ are significant, and B and the
other interactions are not. Raising temperature adds 9.5 points with the
catalyst low and 15 points with it high, and $(15 - 9.5)/2 = 2.75$ is the
AC interaction. Set temperature and catalyst high, and pressure wherever it
is cheapest.

## Stepping up

This tier computed each design's sums of squares from its own recipe. The
postgraduate tier writes every design as one linear model and reads its
properties from the information matrix. That view handles what the recipes
can't: blocks too small to hold every treatment, $2^k$ factorials split
across blocks by confounding an interaction, and fractions that run
$2^{k-p}$ combinations at the price of aliasing effects together. It adds
split-plot designs with two error terms, response surfaces for finding an
optimum, and criteria that define the best design for a model.
