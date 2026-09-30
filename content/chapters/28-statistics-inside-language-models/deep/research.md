---
tier: research
minutes: 22
sources:
  - title: "Bachmann and Nagarajan (2024), The pitfalls of next-token prediction"
    url: "https://arxiv.org/abs/2403.06963"
  - title: "Ross, Gordon, and Bagnell (2011), A reduction of imitation learning and structured prediction to no-regret online learning"
    url: "https://arxiv.org/abs/1011.0686"
  - title: "Ross and Bagnell (2010), Efficient reductions for imitation learning"
    url: "https://proceedings.mlr.press/v9/ross10a.html"
  - title: "Zhao, Piech, and Xia (2016), Learning mixtures of Plackett-Luce models"
    url: "https://arxiv.org/abs/1603.07323"
  - title: "Beirami and colleagues (2024), Theoretical guarantees on the best-of-n alignment policy"
    url: "https://arxiv.org/abs/2401.01879"
  - title: "Siththaranjan, Laidlaw, and Hadfield-Menell (2023), Distributional preference learning: understanding and accounting for hidden context in RLHF"
    url: "https://arxiv.org/abs/2312.08358"
  - title: "Agarwal and colleagues (2023), On-policy distillation of language models: learning from self-generated mistakes"
    url: "https://arxiv.org/abs/2306.13649"
  - title: "Zrnic and Fithian (2024), A flexible defense against the winner's curse"
    url: "https://arxiv.org/abs/2411.18569"
  - title: "Miller (2024), Adding error bars to evals: a statistical approach to language model evaluations"
    url: "https://arxiv.org/abs/2411.00640"
---

The core tier listed the open problems and the mental moves. This page works
three proof techniques on concrete instances: the chain rule for KL
divergence, which shows exactly what a training loss certifies; exponential
tilting, which gives the KL cost of best-of-$n$ in closed form; and the
social-choice reading of Bradley-Terry, which shows what a preference fit
aggregates. It then lists classical answers the field has not adopted, maps
the literature, and restates the open problems at the level of a theorem
someone would have to prove.

## The chain rule for KL, and how little a training loss certifies

Let $P$ be the data distribution over sequences $x_{1:T}$ and $Q_\theta$ the
model's. Take $T$ fixed. Text of varying length fits the same frame once an
end-of-sequence token is part of the vocabulary and every sequence is padded
after it. The chain rule for KL divergence, which follows from the
autoregressive factorisation and linearity of expectation, gives

$$\mathrm{KL}(P\,\Vert\,Q_\theta) = \sum_{t=1}^T\mathbb{E}_{x_{<t}\sim P}\Big[\mathrm{KL}\big(P(\cdot\mid x_{<t})\,\Vert\,Q_\theta(\cdot\mid x_{<t})\big)\Big] = T(\bar H_\times - \bar H)$$

Here $\bar H_\times$ is the average teacher-forced cross-entropy per token and
$\bar H$ the average conditional entropy of the data. So teacher-forced
training does control a sequence-level quantity, the forward KL on whole
sequences, exactly. The exposure-bias worry is not that the training loss
ignores sequences. It is that this control is too weak to use, for three
reasons.

**The bound scales with length.** For any rollout-quality score
$f \in [0, 1]$, $|\mathbb{E}_Pf - \mathbb{E}_{Q_\theta}f| \le d_{TV}(P, Q_\theta) \le \sqrt{\mathrm{KL}/2}$
by Pinsker's inequality. Write the per-token excess loss as
$\delta = \bar H_\times - \bar H$. With $T = 1000$ and $\delta = 0.01$ nats, the
sequence KL is 10 and Pinsker gives $\sqrt 5 = 2.24$, which is vacuous. The
Bretagnolle-Huber inequality $d_{TV} \le \sqrt{1 - e^{-\mathrm{KL}}}$ never
exceeds 1, but here it gives 0.99998, which says nothing. A non-vacuous
Pinsker bound needs $T\delta < 2$, or $\delta < 0.002$ nats per token at
this length.

**The excess is not observable.** Only $\bar H_\times$ is measured. The
entropy $\bar H$ of text is unknown, so $\delta$ cannot be computed from
held-out loss. Scaling-law fits estimate it as the irreducible term $E$,
which inherits every fitting problem the undergraduate tier described.

**An average hides a single large term.** The identity sums per-position
KLs. A task whose correctness hinges on a few decisive tokens can have a
small average and a large contribution at exactly those positions.
Bachmann and Nagarajan's path-star task is of this kind. Under teacher
forcing, the model predicts each later node of the path from the previous
node of the revealed answer, which is easy. The one hard decision, the first
step, is not learned, and at generation time everything after it depends on
it.

The imitation-learning literature quantifies the compounding. **Proposition
([Ross and Bagnell, 2010](https://proceedings.mlr.press/v9/ross10a.html)).** Let an expert policy be deterministic. Suppose the
learner's probability of deviating from it at step $t$, measured on the
expert's own state distribution, is $\epsilon_t$, and write
$\bar\epsilon = T^{-1}\sum_t\epsilon_t$. With per-step costs in $[0,1]$, the
learner's expected total cost exceeds the expert's by at most $T^2\bar\epsilon$.

*Proof.* Until its first deviation, the learner's trajectory coincides with
the expert's, so the probability that its first deviation occurs at step $t$
is at most $\epsilon_t$. After a deviation, it can incur at most one unit of
extra cost at each of the remaining steps, at most $T$ in all. Summing over
$t$, the extra cost is at most $T\sum_t\epsilon_t = T^2\bar\epsilon$. $\square$

The bound is tight in the worst case, and a sequence-prediction example due
to Kääriäinen, cited in the DAgger paper, attains the quadratic order. The
quadratic dependence is the formal content of "errors compound". The fix in
that literature is to train on the learner's own state distribution, which
DAgger does. Its guarantee is $J(\hat\pi) \le J(\pi^*) + uT\epsilon_N + O(1)$,
linear in $T$, when the expert can recover from any learner mistake at a
bounded extra cost $u$. Without that recoverability constant the linear rate
is not guaranteed. The language model version is
on-policy distillation, in which the student generates and the teacher scores
the student's own prefixes. Agarwal and coauthors make exactly this
connection.

## Exponential tilting, worked on best-of-n

The postgraduate tier proved that the KL-regularised optimum is an
exponential tilt, $\pi^* \propto \pi_{\mathrm{ref}}e^{r/\beta}$. Best-of-$n$
sampling is a different tilt, by the reward's rank rather than its value,
and the same style of calculation gives its KL cost.

Let $Y_1, \dots, Y_n$ be i.i.d. from $\pi_{\mathrm{ref}}$, and let the policy
output the one with the highest reward. Suppose the reward $r(Y)$ has a
continuous distribution function $F$ under $\pi_{\mathrm{ref}}$. Then
$U = F(r(Y))$ is uniform, and the selected $U$ is the maximum of $n$
uniforms, with density $nu^{n-1}$. So the best-of-$n$ density relative to the
reference is $n F(r(y))^{n-1}$, and

$$\mathrm{KL}(\pi_{\mathrm{bon}}\,\Vert\,\pi_{\mathrm{ref}}) = \mathbb{E}\big[\log(nU_{\max}^{n-1})\big] = \log n + (n-1)\,\mathbb{E}[\log U_{\max}] = \log n - \frac{n-1}{n}$$

using $\mathbb{E}[\log U_{\max}] = \int_0^1 nu^{n-1}\log u\,du = -1/n$. For
$n = 4$ this is $0.636$ nats, and a Monte Carlo average over a million draws
gives $0.636$. Its win rate against a fresh reference sample is
$P(\text{max of } n \text{ exceeds one more draw}) = n/(n+1)$, which is 0.8 at
$n = 4$.

The continuity assumption carries the proof. With ties or a discrete reward,
the formula is only an upper bound, which is Beirami and coauthors' result.
For two equally likely outputs with distinct rewards and $n = 2$, the policy
picks the better one with probability $3/4$. Its KL is
$\tfrac14\log\tfrac12 + \tfrac34\log\tfrac32 = 0.131$, against the formula's
$\log 2 - \tfrac12 = 0.193$. For three equally likely outputs and $n = 4$, the
exact value is 0.555 against 0.636. The general lesson for proofs in this
area is to reduce a selection rule to a statement about a uniform variable
through the probability integral transform, then check that the transform is
exact, which it is only for continuous distributions.

## What a Bradley-Terry fit aggregates

Suppose annotators differ in a way the data does not record. Siththaranjan,
Laidlaw, and Hadfield-Menell prove that fitting a single scalar utility to
such pooled comparisons ranks alternatives by their Borda count, the average
probability of beating a randomly chosen other alternative. That is a voting
rule, and it can disagree with every other reasonable aggregate.

A worked instance shows the disagreement. Three responses $a, b, c$ are
compared equally often. Group 1, 51% of annotators, always ranks
$a \succ b \succ c$. Group 2, 49%, always ranks $b \succ c \succ a$. The pooled
pairwise probabilities are $P(a \succ b) = 0.51$, $P(a \succ c) = 0.51$, and
$P(b \succ c) = 1$.

- **Majority rule** says $a$ beats both others, so $a$ is the Condorcet
  winner and the first choice of a majority.
- **Borda count** gives $a$ a score of $0.51 + 0.51 = 1.02$, $b$ a score of
  $0.49 + 1 = 1.49$, and $c$ a score of $0.49$. It ranks $b$ first.
- **Bradley-Terry maximum likelihood** on these probabilities, with $u_a = 0$,
  gives $u_b = 0.71$ and $u_c = -0.80$. It ranks $b \succ a \succ c$, the
  Borda order.

The comparison graph is strongly connected, since $c$ sometimes beats $a$, so
the MLE exists by the Zermelo-Ford condition, and it is not an artefact of
divergence. A reward model trained on this data would steer a policy toward
$b$, the response the majority ranks second. Siththaranjan and coauthors draw
a further consequence from the social-choice reading: annotators have an
incentive to misreport to move the Borda outcome. Their fix estimates a
distribution of utilities per response, so the disagreement is reported
instead of averaged away.

## Classical answers the field has not adopted

Several of the problems the core tier called open have partial answers in
survey sampling or classical inference that evaluation practice mostly does
not use.

**Allocating an evaluation budget.** This is two-stage sampling. With
between-question variance $\sigma_b^2$, within-question sampling variance
$\sigma_w^2$, a cost $c_1$ per question, and a cost $c_2$ per sample, the
variance $(\sigma_b^2 + \sigma_w^2/K)/n$ under the budget $n(c_1 + Kc_2) = C$
is minimised at

$$K^* = \sqrt{\frac{c_1\sigma_w^2}{c_2\sigma_b^2}}$$

This is Cochran's classical result. With the undergraduate tier's values
$\sigma_b^2 = 0.15$ and $\sigma_w^2 = 0.08$, $K^* = 0.73$ when a question
costs as much as a sample, so one sample per question is optimal. When long
prompts make a question ten times as costly, $K^* = 2.3$. The open part, as
Miller's paper and the core tier note, is the decision problem: the budget
that minimises the error rate of a ranking between models, and the extra
dimension of prompt paraphrases.

**Selection bias on leaderboards.** Reporting the best of many private
variants is inference after selection. Zrnic and Fithian give valid intervals
for the selected winner's true performance. Shrinking the reported scores
toward a common mean, the empirical Bayes idea from the postgraduate tier of
[The Bayesian account](/book/17-the-bayesian-account), would also reduce the winner's curse, at the cost of the ranking
margins leaderboards advertise.

**Uncertainty in scaling exponents.** A fitted exponent is a nonlinear
least-squares estimate. Its standard error follows from the delta method or
a bootstrap over training runs, and a compute-optimal exponent
$\beta/(\alpha + \beta)$ is a ratio whose delta-method variance involves the
covariance of $\hat\alpha$ and $\hat\beta$. Published scaling laws rarely
report either.

## A map of the literature

The following list groups the work by the classical object each line
revived, and says what each established:

- **Likelihood and its limits.** Kaplan and coauthors and Hoffmann and
  coauthors established loss as a predictable function of scale. Pearce and
  Song, and Besiroglu and coauthors, showed how much the fitted exponents
  depend on fitting choices. Bachmann and Nagarajan, and Ross, Gordon, and
  Bagnell before them, separated likelihood fit from rollout quality.
- **Preferences.** Christiano and coauthors, then Ouyang and coauthors, made
  Bradley-Terry reward models the basis of fine-tuning. Rafailov and
  coauthors removed the explicit reward. Azar and coauthors showed when the
  logistic link overfits. Siththaranjan and coauthors identified the
  aggregation rule, and Chiang and coauthors run the same likelihood as a
  public leaderboard.
- **Sampling.** Holtzman and coauthors diagnosed tail sampling and introduced
  nucleus sampling. Leviathan, Kalman, and Matias, and Chen and coauthors,
  independently proved the speculative sampling identity. Beirami and
  coauthors corrected the analysis of best-of-$n$.
- **Evaluation as estimation.** Miller introduced clustered and paired
  standard errors. The reproducibility study of Hochlehnert and coauthors
  measured seed variance on small reasoning benchmarks. Singh and coauthors
  documented selection on a public leaderboard.
- **Calibration and uncertainty.** Guo and coauthors documented
  miscalibration in deep networks. Kadavath and coauthors showed that large
  pretrained models are well calibrated on multiple-choice questions.
  Conformal methods from Quach and coauthors, and from Mohri and Hashimoto,
  attach distribution-free guarantees to generated output.
- **Detection.** Kirchenbauer and coauthors framed watermark detection as a
  binomial test, Kuditipudi and coauthors built watermarks that leave the
  sampling distribution unchanged, and Fernandez and coauthors supplied exact
  tests at very small false-positive rates.

## Open problems, stated precisely

The core tier's open questions become the following statements.

**A rollout bound that is not vacuous.** Find a functional $\Phi$ of
per-position teacher-forced losses, computable or estimable from held-out
data, and a class of tasks, such that
$|\mathbb{E}_P f - \mathbb{E}_{Q_\theta}f| \le \Phi$ for all rollout scores
$f$ in the class. $\Phi$ must stay below 1 for realistic $T$ and per-token
excess. The chain-rule argument shows that a bound through total variation on
whole sequences cannot do this. Any useful bound must exploit the structure
of $f$, for example that correctness depends on a few positions.

**Identification of heterogeneous preferences.** Under a mixture of $m$
Bradley-Terry models with unobserved group labels, determine the minimal
design under which the mixture is identified. This means how many
comparisons each annotator must make, and over which pairs. Give the rate at
which the component utilities can be estimated. The question is not
untouched. [Zhao, Piech, and Xia (2016)](https://arxiv.org/abs/1603.07323)
characterise identifiability of mixtures of Plackett-Luce models, the ranking
model that reduces to Bradley-Terry on pairs, as a function of the numbers of alternatives and
components when full rankings are observed. The open part is the design that
preference data has: one or a few pairwise votes per annotator, which reveal
little more than the pooled pairwise probabilities that the Borda result is
about, together with estimation rates under that design.

**Unbiased and low-variance group baselines.** For a group of $G$ samples
with binary rewards, characterise the family of baselines that are unbiased
for $\nabla J$ after $s$ reused gradient steps, and find the minimum-variance
member as a function of $G$, $s$, and the per-prompt success probability.
The leave-one-out baseline is unbiased at $s = 1$. Whether it is also
minimum-variance there depends on the score norms, because the optimal
baseline of the postgraduate Going deeper page weights rewards by
$\lVert g\rVert^2$. No such characterisation is known to us for $s > 1$,
where [the off-policy analysis of GRPO](https://arxiv.org/abs/2509.24203)
shows the reuse changes the estimator's nature.

**Ranking under a fixed evaluation budget.** For models with question-level
correctness vectors, choose $n$, $K$, and the number of prompt paraphrases to
minimise the probability of misordering two models whose true accuracies
differ by $\Delta$, subject to a cost constraint. Two-stage sampling solves
the single-score version. The paired, multi-model version, with paraphrase
variance that is correlated across models, is open.

This is the book's last page of depth. The objects it relied on, likelihood,
divergence, the sampling distribution, the exponential family, the paired
design, and the guarantee that holds whatever the model, are the ones every
chapter built. The open problems above are statements about those objects,
applied to a model nobody had in mind when they were invented.

## Further reading

- [Ross, Gordon, and Bagnell (2011)](https://arxiv.org/abs/1011.0686) give the
  compounding-error bound and the DAgger reduction that removes it.
- [Agarwal and coauthors (2023)](https://arxiv.org/abs/2306.13649) carry the
  on-policy idea into language model distillation.
- [Beirami and coauthors (2024)](https://arxiv.org/abs/2401.01879) prove that
  the best-of-$n$ KL formula is an upper bound and study its tightness.
- [Siththaranjan, Laidlaw, and Hadfield-Menell (2023)](https://arxiv.org/abs/2312.08358)
  prove the Borda-count result and propose distributional preference
  learning.
- [Zrnic and Fithian (2024)](https://arxiv.org/abs/2411.18569) give valid
  inference for a selected winner, the tool leaderboards need.
- [Miller (2024)](https://arxiv.org/abs/2411.00640) sets out evaluation as
  estimation, with the clustered and paired standard errors this page builds
  on.
