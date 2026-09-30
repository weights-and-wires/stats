---
tier: research
minutes: 24
sources:
  - title: "Ramdas, Grünwald, Vovk, and Shafer (2023), Game-theoretic statistics and safe anytime-valid inference"
    url: "https://arxiv.org/abs/2210.01948"
  - title: "Ramdas and Wang (2025), Hypothesis testing with e-values"
    url: "https://arxiv.org/abs/2410.23614"
  - title: "Grünwald, de Heide, and Koolen, Safe testing"
    url: "https://arxiv.org/abs/1906.07801"
  - title: "Du, Torroba Hennigen, Pimentel, Meister, Eisner, and Cotterell (2023), A measure-theoretic characterization of tight language models"
    url: "https://arxiv.org/abs/2212.10502"
  - title: "Meister, Pimentel, Wiher, and Cotterell (2022), Locally typical sampling"
    url: "https://arxiv.org/abs/2202.00666"
  - title: "Ramdas, Ruf, Larsson, and Koolen (2021), Testing exchangeability: fork-convexity, supermartingales, and e-processes"
    url: "https://arxiv.org/abs/2102.00630"
  - title: "Seidenfeld and Wasserman (1993), Dilation for sets of probabilities"
    url: "https://doi.org/10.1214/aos/1176349267"
  - title: "Stanford Encyclopedia of Philosophy, Imprecise probabilities"
    url: "https://plato.stanford.edu/entries/imprecise-probabilities/"
---

## Ville's inequality, proved and put to work

The core tier named Ville's inequality as the engine under anytime-valid
inference. The proof is three lines, and the lines show exactly which
property of the measure it uses.

**Statement.** Let $(M_n)_{n \ge 0}$ be a nonnegative supermartingale with
$M_0 = 1$. For every $c > 0$,

$$P\Big(\sup_{n \ge 0} M_n \ge c\Big) \le \frac{1}{c}$$

**Proof.** Let $\tau = \inf\{n : M_n \ge c\}$. For fixed $N$, the stopped
time $\tau \wedge N$ is bounded, so optional stopping for supermartingales
gives $\mathbb{E}[M_{\tau \wedge N}] \le M_0 = 1$. On $\{\tau \le N\}$ the
stopped value is at least $c$, and elsewhere it is nonnegative, so
$c \, P(\tau \le N) \le 1$. The events $\{\tau \le N\}$ increase to
$\{\tau < \infty\} = \{\sup_n M_n \ge c\}$, and continuity from below finishes
the proof. $\blacksquare$

Two features matter for research. The bound is Markov's inequality applied at
a stopping time, and continuity of the measure, which is countable additivity,
is what lets "for every $N$" become "at any time". And nothing in the proof
used a sample size, a rejection region, or a stopping rule chosen in advance.

**A worked instance.** Test whether a coin is fair by betting. Start with
wealth $K_0 = 1$. Before each toss $X_i \in \{0, 1\}$, stake a fraction
$\lambda$ of current wealth on heads at fair odds, so

$$K_n = \prod_{i=1}^{n} \big(1 + \lambda (2X_i - 1)\big)$$

Under the null $p = 1/2$ each factor has mean 1, so $(K_n)$ is a nonnegative
martingale. Rejecting the first time $K_n \ge 1/\alpha$ has type I error at most
$\alpha$ under any monitoring, by Ville. Take $\alpha = 0.05$, so the threshold
is 20. If the true bias is $p = 0.6$ and $\lambda = 0.2$, the expected log
growth per toss is

$$g = 0.6 \log 1.2 + 0.4 \log 0.8 \approx 0.0201$$

so the log-wealth needs about $\log 20 / 0.0201 \approx 149$ tosses to reach
the threshold. A simulation with 4,000 paths agrees: the first crossing has
mean about 152 and median 117. Under the null, 4.5% of paths crossed 20 within
3,000 tosses, below the 5% guarantee.

The choice $\lambda = 0.2 = 2p - 1$ is the Kelly bet, and it maximises $g$.
The maximised growth rate is $\mathrm{KL}(\mathrm{Ber}(0.6) \,\|\,
\mathrm{Ber}(0.5)) \approx 0.0201$ nats. This identity, that the best
achievable log-growth against a simple null equals the Kullback-Leibler
divergence from the alternative to the null, is where the theory of
growth-rate optimal e-values starts. For a composite null and a simple
alternative the optimal bet is built from the reverse information projection
of the alternative onto the null, a construction worked out in
[Safe testing](https://arxiv.org/abs/1906.07801).

**Ville's converse and the game-theoretic foundation.** Ville proved in 1939
that, for infinite coin tossing, an event has probability zero exactly when
some nonnegative martingale starting at 1 tends to infinity on it. Shafer and
Vovk take this as a definition. The upper probability of an event is the
smallest starting capital from which some betting strategy, never going
negative, ends with at least 1 on the event. In the coin-tossing protocol with
fixed probabilities, the upper probability of a Borel event equals its
measure-theoretic probability. The
formulations part ways where measure theory is awkward: stopping times chosen
after seeing data, and protocols where nature's moves are not drawn from any
fixed distribution.

## Tightness of an autoregressive measure, worked through

The core tier asked whether a language model defines a probability measure on
finite strings. The argument is a direct application of the machinery from
the tier below, and it is short enough to give in full.

**The space.** Add an absorbing end symbol $\mathrm{EOS}$ to a finite
vocabulary $\Sigma$. Given conditional distributions $\bar p(\cdot \mid
x_{<t})$ on $\Sigma \cup \{\mathrm{EOS}\}$ for every prefix, the
Ionescu-Tulcea theorem (the extension theorem applied to cylinder sets)
produces a unique probability measure $P$ on infinite sequences over
$\Sigma \cup \{\mathrm{EOS}\}$. A sequence that hits $\mathrm{EOS}$ is
identified with the finite string before it. The model is **tight** when
$P(\text{never } \mathrm{EOS}) = 0$.

**The criterion.** Let $\tilde p(t) = P(\mathrm{EOS} \text{ at step } t \mid
\text{no } \mathrm{EOS} \text{ before } t)$. The chain rule and continuity
from above give

$$P(\text{never } \mathrm{EOS}) = \lim_{T \to \infty} \prod_{t=1}^{T} \big(1 - \tilde p(t)\big)$$

For numbers in $[0, 1)$, the infinite product is 0 if and only if
$\sum_t \tilde p(t) = \infty$. One direction uses $1 - x \le e^{-x}$. The
other uses $\log(1 - x) \ge -2x$ for $x \le 1/2$, which keeps the product
positive when the sum converges. So the model is tight exactly when some
$\tilde p(t) = 1$ or $\sum_t \tilde p(t) = \infty$. This is Theorem 4.7 of
[Du and colleagues](https://arxiv.org/abs/2212.10502), crediting Meister and
colleagues, and it is the same product-versus-sum argument as the second
Borel-Cantelli lemma.

**A worked instance.** If the end probability given survival decays like
$\tilde p(t) = 1/(t+1)$, the product telescopes to $1/(T+1) \to 0$ and the
model is tight, though slowly. If it decays like $\tilde p(t) = 1/(t+1)^2$,
then

$$\prod_{t=1}^{T} \Big(1 - \frac{1}{(t+1)^2}\Big) = \prod_{m=2}^{T+1} \frac{(m-1)(m+1)}{m^2} = \frac{1}{2} \cdot \frac{T+2}{T+1} \longrightarrow \frac{1}{2}$$

and half the probability leaks onto infinite sequences. A sampler run on this
model fails to stop with probability exactly $1/2$.

**Why Transformers are tight.** A sufficient condition is a uniform lower
bound: if $\bar p(\mathrm{EOS} \mid x_{<t}) \ge f(t)$ for every prefix, with
$\sum_t f(t) = \infty$, the model is tight. For a fixed-depth Transformer, the
inputs are token embeddings plus positional encodings, and with bounded
positional encodings they lie in one compact set whatever the length. Each
attention output is a convex combination of the value vectors, so it stays in
a ball fixed by the inputs, however long the context. Feed-forward layers,
residual connections, and layer norms are continuous maps on $\mathbb{R}^d$
and keep a compact set compact. So every hidden state lies in one compact set,
the logits are bounded, and the softmax gives $\mathrm{EOS}$ probability at
least a constant $c > 0$. A constant sums to infinity. An RNN with unbounded
activations can let its hidden-state norm grow, pushing the end probability
down fast enough to make the sum converge, and Du and colleagues show a
growth condition on that norm that restores tightness.

**Where the property breaks.** Two cases matter in practice. Truncating
decoders such as top-$k$ or nucleus sampling set small probabilities to zero,
and if $\mathrm{EOS}$ is among them at every step on a set of paths of
positive probability, the truncated measure can leak even when the model does not. And for a
next-token rule computed by an arbitrary program, tightness is undecidable. A
rule that at step $t$ emits $\mathrm{EOS}$ with probability 1 if a fixed Turing
machine $M$ has halted within $t$ steps, and a fixed token otherwise, is tight
if and only if $M$ halts. Any general tightness checker would solve the
halting problem, so a useful criterion must restrict the model class.

## Temperature at the token and at the sequence

Sampling temperature $T$ acts on each conditional:
$q_T(v \mid x_{<t}) = \bar p(v \mid x_{<t})^{1/T} / Z_t(x_{<t})$ with
$Z_t(x_{<t}) = \sum_{v} \bar p(v \mid x_{<t})^{1/T}$. Multiply along a string
$x$ of length $n$ and the sequence measure is

$$q_T(x) = \frac{p(x)^{1/T}}{\prod_{t=1}^{n} Z_t(x_{<t})}$$

The **globally tempered** measure $p(x)^{1/T} / \sum_y p(y)^{1/T}$ has a
single normaliser. Per-token tempering differs from it by the factor
$\prod_t Z_t(x_{<t})^{-1}$, which depends on the path. For $T < 1$ each
$Z_t \le 1$, with equality only when the conditional is deterministic, so
per-token tempering boosts strings that pass through high-entropy
conditionals relative to global tempering.

**A worked instance.** Take strings of length 2. The first token is $a$ with
probability 0.6 and $b$ with probability 0.4. After $a$ the second token is
$a_1$ or $a_2$ with probability $1/2$ each. After $b$ it is always $b_1$. The
three strings have probabilities 0.3, 0.3, and 0.4, so $bb_1$ is the global
mode. The following table compares the two temperings at $T = 1/2$:

| String | $p$ | Global, $T = 1/2$ | Per-token, $T = 1/2$ |
|---|---|---|---|
| $aa_1$ | 0.30 | 0.265 | 0.346 |
| $aa_2$ | 0.30 | 0.265 | 0.346 |
| $bb_1$ | 0.40 | 0.471 | 0.308 |

Global sharpening moves mass towards the mode. Per-token sharpening moves it
away, because the first step sees 0.6 against 0.4 and sharpens that, and the
split after $a$ stays at $1/2$ each, so nothing corrects the first step. As
$T \to 0$ the same contrast becomes greedy decoding against the true mode:
greedy picks $a$ first and never reaches $bb_1$. Every autoregressive decoder
that transforms conditionals one step at a time inherits this path-dependent
normaliser, and it is the measure-theoretic reason greedy and beam search
need not find the most probable string.

## Credal sets: lower probabilities and dilation

A credal set $\mathcal{C}$ is a closed convex set of probability measures on
one measurable space. It induces a **lower probability**
$\underline{P}(A) = \inf_{P \in \mathcal{C}} P(A)$ and an upper probability
$\overline{P}(A) = 1 - \underline{P}(A^c)$. A lower probability is not
additive. For disjoint $A, B$ it is superadditive,
$\underline{P}(A \cup B) \ge \underline{P}(A) + \underline{P}(B)$, because the
infimum of a sum is at least the sum of the infima. For a coin whose bias is
known only to lie in $[0.4, 0.6]$, $\underline{P}(H) + \underline{P}(T) = 0.8
< 1$, and the missing $0.2$ is the width of the ignorance.

The phenomenon that most separates credal reasoning from the single-measure
theory is **dilation**, studied by
[Seidenfeld and Wasserman](https://doi.org/10.1214/aos/1176349267). Let $X$
be a fair coin, and let $Y$ be a coin independent of $X$ whose bias $\theta$
is unknown in $[0, 1]$. Let $E = \{X = Y\}$. For every $\theta$,
$P(E) = \tfrac12 \theta + \tfrac12 (1 - \theta) = \tfrac12$, so the credal set
pins $P(E)$ at exactly $1/2$. Condition on $X$. Then $P(E \mid X = H) =
\theta$ and $P(E \mid X = T) = 1 - \theta$, both ranging over $[0, 1]$.
Whatever $X$ turns out to be, learning it widens your interval for $E$ from
a point to everything. In the single-measure theory the martingale property
of conditional probability constrains this: $P(E \mid X)$ averages back to
$P(E)$, so it cannot lie above $P(E)$ for every value of $X$, nor below it for
every value, and a single number has no width to grow. Under dilation the
upper probability rises and the lower probability falls whichever value $X$
takes. A credal set does not inherit the single-measure constraint, and any learning theory built on
credal sets has to decide which conditioning rule it uses and live with the
consequences.

## A map of the literature

The foundations split into lines of work that each settled something
specific, summarised as follows:

- **Measure-theoretic probability.** Kolmogorov's 1933 axioms, with
  Carathéodory's extension and the Ionescu-Tulcea and Kolmogorov extension
  theorems, settled existence and uniqueness of measures on sequence
  spaces. This is the floor every other line is compared against.
- **Finite additivity and coherence.** De Finetti's programme drops countable
  additivity and defines probability as a coherent betting rate, one that
  admits no sure loss. It gives a consistent theory of "uniform on the
  integers" and fails continuity, as the undergraduate deep tier showed with
  natural density.
- **Game-theoretic probability.** Ville's 1939 critique of von Mises's
  frequency theory introduced martingales as tests of randomness. Shafer and
  Vovk turned this into a full foundation, and
  [Ramdas and colleagues](https://arxiv.org/abs/2210.01948) connected it to
  e-values, e-processes, and confidence sequences for statistics, collected
  in the [e-values monograph](https://arxiv.org/abs/2410.23614).
- **Imprecise probability.** Walley's lower previsions and credal sets,
  surveyed in the
  [Stanford Encyclopedia entry](https://plato.stanford.edu/entries/imprecise-probabilities/),
  settled the coherence theory. Dilation and the choice of an updating rule
  remain the points of contention, and credal learning theory carries the
  framework into generalisation bounds.
- **Measures over strings.** Formal-language work on tight probabilistic
  grammars led to Du and colleagues' measure-theoretic account of neural
  language models. [Locally typical sampling](https://arxiv.org/abs/2202.00666)
  treats decoding as choosing a different measure on the same space, guided
  by information content.

## Open problems, stated precisely

**Growth-optimal e-processes beyond independent data.** For independent,
identically distributed data, a composite null, and a simple alternative, the
growth-rate optimal e-variable is characterised through the reverse
information projection. For dependent data with composite nulls, such as
testing a Markov order or a stationarity assumption, it is open which
e-processes achieve the optimal growth rate. Test martingales can fail
outright: [Ramdas, Ruf, Larsson, and Koolen](https://arxiv.org/abs/2102.00630)
prove that every nonnegative supermartingale under the exchangeable null for
binary data is nonincreasing, and so powerless, while an e-process that is not
a supermartingale still gives a consistent test. Which natural nulls admit
powerful e-processes, and at what growth rate, is unsettled. The difficulty is that the null's filtration-by-filtration
structure has to be controlled by one wealth process simultaneously.

**Decidable tightness for decoded measures.** Undecidability in general forces
the question onto model classes. For a fixed-depth Transformer composed with
a truncating decoder, such as top-$p$ with a fixed threshold, give a checkable
condition on the model under which the decoded measure is tight. The
difficulty is that truncation acts on the rank of $\mathrm{EOS}$, or on the
mass ranked above it, not on its probability, so the compactness argument
above does not transfer.

**The sequence-level effect of per-token temperature.** The path factor
$\prod_t Z_t(x_{<t})^{-1}$ is exact. What is missing is a bound on the
divergence between per-token and global tempering in terms of the entropy
profile of the model's conditionals, one that could predict when the two
agree. This is hard because the factor depends on the whole path, and
realistic models vary their conditional entropy sharply from token to token.

**Updating without dilation.** Which conditioning rules for credal sets avoid
dilation while keeping coherence, and what generalisation guarantees survive
under them? Seidenfeld and Wasserman give conditions for dilation under the
elementwise Bayes rule for several common classes of credal sets. A rule that avoids it gives up some property that
the elementwise rule keeps, and which trade is acceptable for learning is
unsettled.

## Further reading

- [Ramdas, Grünwald, Vovk, and Shafer, Game-theoretic statistics and safe anytime-valid inference](https://arxiv.org/abs/2210.01948).
  The survey to start from, with Ville's inequality, test martingales, and
  the betting interpretation worked out for statistical practice.
- [Grünwald, de Heide, and Koolen, Safe testing](https://arxiv.org/abs/1906.07801).
  Growth-rate optimality and the reverse information projection for
  composite nulls, with the Kelly-bet identity of the first section in
  general form.
- [Du and colleagues, A measure-theoretic characterization of tight language models](https://arxiv.org/abs/2212.10502).
  The construction of the sequence measure, the tightness criterion, and the
  proofs for n-gram models, Transformers, and RNNs.
- [Seidenfeld and Wasserman, Dilation for sets of probabilities](https://doi.org/10.1214/aos/1176349267).
  The paper that named and analysed dilation, with conditions under which it
  occurs for several common classes of credal sets.
- [Stanford Encyclopedia of Philosophy, Imprecise probabilities](https://plato.stanford.edu/entries/imprecise-probabilities/).
  A careful map of lower previsions, credal sets, and their updating rules,
  with the history and the main disputes.
