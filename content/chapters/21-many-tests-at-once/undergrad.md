---
tier: undergrad
minutes: 18
sources:
  - "Weiss ch. 9"
  - "Wackerly §10.6"
questions:
  - q: "Prove that the Bonferroni procedure controls the family-wise error rate at level alpha for any m tests, whether or not they are independent."
    a: "Reject $H_i$ when $p_i \\le \\alpha/m$. For each true null $H_i$, let $A_i$ be the event that $H_i$ is falsely rejected; since $H_i$ is true, $P(A_i) \\le \\alpha/m$ regardless of the other tests. Boole's inequality gives $\\text{FWER} = P(\\bigcup_i A_i) \\le \\sum_i P(A_i) \\le m_0 \\cdot (\\alpha/m) \\le \\alpha$, where the sum runs over the $m_0$ true nulls. Boole's inequality holds for any events, correlated or not, so no assumption about dependence between the tests enters the argument."
  - q: "Show that Holm's step-down procedure rejects at least every hypothesis that Bonferroni rejects, at the same alpha."
    a: "Bonferroni rejects exactly the hypotheses with $p_i \\le \\alpha/m$. Holm's first comparison is $p_{(1)} \\le \\alpha/m$, an identical bar, and every later comparison uses a threshold $\\alpha/(m-k+1)$ that only grows as $k$ increases, so it is never stricter than $\\alpha/m$. Any hypothesis with $p_i \\le \\alpha/m$ therefore clears its own, weakly looser, position in Holm's sequence, so Holm rejects a superset of what Bonferroni rejects."
  - q: "Apply the Benjamini-Hochberg procedure by hand to the ordered p-values 0.001, 0.004, 0.012, 0.018, 0.04, 0.06, 0.20, 0.50 at q = 0.10, and say which hypotheses you reject."
    a: "With $m = 8$, the thresholds $(k/8)(0.10)$ for $k = 1,\\dots,8$ are $0.0125, 0.025, 0.0375, 0.05, 0.0625, 0.075, 0.0875, 0.10$. Comparing each ordered p-value to its threshold, the condition $p_{(k)} \\le (k/8)(0.10)$ holds for every $k$ up to 6, since $0.06 \\le 0.075$, and fails from $k = 7$ onward. BH rejects the first six hypotheses, with p-values up to 0.06."
  - q: "Why does the false discovery rate let you reject more hypotheses than family-wise error control at the same nominal level, and when is that the wrong trade-off?"
    a: "The false discovery rate only bounds the expected fraction of your rejections that are false, so it tolerates more total rejections, and hence more actual false ones, as long as the proportion stays controlled, while family-wise error caps the chance of even a single false rejection across the whole family. It is the wrong trade-off whenever one false claim is costly regardless of how many true claims come with it, such as approving a drug for the wrong side effect or flagging an individual from one result among a large batch."
---

The school tier showed that running $m$ independent tests, each honest on its
own, produces a batch that is not honest at all: better than even odds of at
least one false alarm once $m$ reaches fourteen, and 64% by twenty. It gave you the Bonferroni fix,
dividing $\alpha$ by $m$, and asked you to trust the arithmetic. This tier
names the guarantee precisely, proves the fix works under conditions weaker
than independence, and adds a second target built for batches where several of
the tests are expected to be genuine.

## What you already know

- A test at level $\alpha$ rejects a true null with probability at most
  $\alpha$.
- A p-value is uniformly distributed on $[0,1]$ under a simple true null with a
  continuous test statistic.
- For independent events $A$ and $B$, $P(A \cap B) = P(A)P(B)$.
- For any events $A_1,\dots,A_m$, whether or not independent,
  $P(\bigcup_i A_i) \le \sum_i P(A_i)$, known as Boole's inequality.
- Rejecting a null hypothesis when it is true is a Type I error.

## The family-wise error rate

Suppose you test $m$ null hypotheses $H_1,\dots,H_m$, of which $m_0$ are
actually true. A **false rejection** is rejecting a true $H_i$. Define the
**family-wise error rate**:

$$\text{FWER} = P(\text{at least one true } H_i \text{ is rejected})$$

The school tier's arithmetic, $1-(1-\alpha)^m$, is exactly the FWER of running
$m$ independent tests, each at level $\alpha$ with no correction, when all $m$
nulls happen to be true. Left uncorrected, FWER climbs toward 1 as $m$ grows.

## Bonferroni, and why independence is not required

Test each $H_i$ at level $\alpha/m$: reject $H_i$ when $p_i \le \alpha/m$. For
each true null, $P(\text{false rejection}) \le \alpha/m$ regardless of what the
other tests do, and Boole's inequality bounds the union of these events by the
sum of their probabilities. The resulting bound, $\text{FWER} \le \alpha$,
needs no assumption about how the tests relate to one another, because Boole's
inequality holds for correlated events too. That is Bonferroni's whole appeal:
it costs power, because dividing by $m$ makes each test harder to pass, but it
asks nothing about dependence in return.

## Šidák's sharper bound under independence

When the $m$ tests are genuinely independent, a slightly less strict per-test
level is defensible. Solving $1-(1-\alpha^*)^m = \alpha$ for the per-test level
gives

$$\alpha^* = 1-(1-\alpha)^{1/m}$$

For small $\alpha/m$, $\alpha^*$ sits only fractionally above $\alpha/m$, so
Šidák and Bonferroni thresholds are close in practice, with Šidák always at
least as large and hence at least as powerful. The gain is small and the price
is real: the exact identity behind $\alpha^*$ relies on independence, and no
longer controls FWER at $\alpha$ once the tests are correlated in the wrong
direction.

## Holm's step-down procedure

Bonferroni compares every p-value to the same threshold $\alpha/m$. Holm's
procedure compares each one to a threshold that relaxes as smaller p-values
get accounted for, while keeping the same guarantee.

Order the p-values $p_{(1)} \le p_{(2)} \le \dots \le p_{(m)}$, with hypotheses
relabelled to match. Walking down the list, find the smallest index $k$ at which

$$p_{(k)} > \frac{\alpha}{m-k+1}$$

and reject the hypotheses before it, $H_{(1)},\dots,H_{(k-1)}$; reject everything if no such $k$ exists. Each rejected
hypothesis clears a bar of $\alpha/m$, then $\alpha/(m-1)$, then
$\alpha/(m-2)$, and so on, each one never stricter than Bonferroni's flat
$\alpha/m$ and often looser. Holm's proof chains the same union-bound argument
as Bonferroni, step by step, so it needs no independence assumption either,
and it rejects a superset of what Bonferroni rejects at the same $\alpha$.

## The false discovery rate and Benjamini-Hochberg

FWER answers "what is the chance of any false rejection at all." A different
question suits a large batch where real effects are expected among the noise:
"of the hypotheses rejected, what fraction were false rejections." Let $R$ be
the number of rejected hypotheses and $V$ the number among them that were
truly null. The **false discovery rate** is

$$\text{FDR} = \mathbb{E}\left[\frac{V}{\max(R,1)}\right]$$

The **Benjamini-Hochberg** procedure controls FDR at level $q$: order
$p_{(1)} \le \dots \le p_{(m)}$, find the largest $k$ such that

$$p_{(k)} \le \frac{k}{m}q$$

and reject $H_{(1)},\dots,H_{(k)}$. Under independence, or the weaker
dependence condition the next tier states precisely, this controls
$\text{FDR} \le (m_0/m)q \le q$.

```demo
{ "id": "multiple-testing", "caption": "Run a batch of tests against a mix of true and false nulls, and watch how many discoveries Bonferroni keeps compared with Benjamini-Hochberg at the same level." }
```

## When you want family-wise error and when you want false discovery rate

Choose FWER when a single false claim is expensive wherever it lands: a drug
application tested against several safety endpoints, a legal claim resting on
one flagged comparison. Choose FDR when a large batch is expected to contain a
meaningful share of real effects, and a controlled, known fraction of the
reported ones being wrong is tolerable: a genome scan, an online experiment
screening dozens of page variants for a handful worth pursuing further. FDR
buys power exactly where FWER's zero-tolerance stance would bury genuine
effects under a threshold built for a single wrong answer.

## p-hacking, the garden of forking paths, and preregistration

Multiple testing does not require twenty labelled tests laid out side by side
to bite. A single researcher analysing one dataset faces dozens of small,
defensible choices — which outliers to exclude, which covariates to control
for, which subgroup to report — and each choice functions as another test of
roughly the same hypothesis. Trying several of these choices and reporting the
one that crosses $p < 0.05$, called **p-hacking**, produces the same inflated
false-positive rate as the school tier's uncorrected batch, even when no
single step looks dishonest. The **garden of forking paths** names the further
observation that this can happen without anyone deliberately trying every
path, because an analyst is drawn, honestly, toward the path the data happen
to make attractive. **Preregistration** — publicly committing to the
hypothesis, the sample size, and the analysis before collecting data — closes
off this multiplicity by fixing which single path counts, though a vague
preregistration leaves nearly as much room to manoeuvre as none at all.

## Assumptions and when they fail

- **Bonferroni and Holm need no dependence assumption.** Boole's inequality
  holds for any events, so both procedures control FWER under arbitrary
  correlation between test statistics, at the cost of conservatism when tests
  are positively correlated: you pay for independence you did not need to
  assume.
- **Šidák needs independence, or a specific positive-dependence structure.**
  Under negative dependence between test statistics, the exact identity
  $1-(1-\alpha^*)^m = \alpha$ no longer bounds the true FWER, which can exceed
  the nominal level.
- **Benjamini-Hochberg needs independence, or the positive regression
  dependency condition the next tier states.** Under general negative
  dependence, plain BH's FDR guarantee can fail, and a modification pays for
  that generality with a stricter threshold.
- **P-values must be honestly computed under the true null.** Every procedure
  here inherits its guarantee from a p-value being uniform under its own null.
  A misspecified test, or a null distribution estimated from the same data it
  is tested against, breaks that premise before multiple testing even enters
  the picture.

## A worked example

A hiring team tests eight resume-screening features for a link to on-the-job
performance, obtaining these p-values in increasing order: $0.001, 0.004,
0.012, 0.018, 0.04, 0.06, 0.20, 0.50$. The team sets $\alpha = q = 0.10$.

**Bonferroni.** Threshold $\alpha/m = 0.10/8 = 0.0125$ for every feature.
Comparing: $0.001$, $0.004$, and $0.012$ clear the bar; $0.018$ does not.
Bonferroni keeps three features.

**Holm.** Thresholds $\alpha/(m-k+1)$ for $k = 1,\dots,8$ are $0.0125,
0.0143, 0.0167, 0.02, 0.025, 0.0333, 0.05, 0.10$. Walking down the sorted
p-values, $0.001$, $0.004$, $0.012$, and $0.018$ each clear their own
threshold, since $0.018 \le 0.02$; $0.04$ fails against $0.025$. Holm stops
there and keeps four features, one more than Bonferroni, at the same
guarantee.

**Benjamini-Hochberg.** Thresholds $(k/8)(0.10)$ for $k = 1,\dots,8$ are
$0.0125, 0.025, 0.0375, 0.05, 0.0625, 0.075, 0.0875, 0.10$. The condition
$p_{(k)} \le (k/8)(0.10)$ holds for every $k$ up to 6, since $0.06 \le 0.075$,
and fails from $k = 7$ on. BH keeps six features.

Three procedures applied to the same eight numbers give three, four, and six
discoveries. None of the three is wrong: they answer different questions, and
the team's choice depends on whether a single false discovery among the eight
would be costly, or whether a modest, known fraction of false ones is an
acceptable price for finding more real ones.

## Stepping up

This tier proved Bonferroni and Holm work under any dependence, and stated,
without proving, that Benjamini-Hochberg needs independence or a positive
dependence condition. The postgraduate tier names that condition precisely,
proves why Benjamini-Hochberg controls the false discovery rate, and gives the
fix, due to Benjamini and Yekutieli, for when no such condition holds. It also
reframes the false discovery rate as an empirical Bayes quantity, giving a
posterior probability that any single result is a false discovery, and
extends the multiple-testing idea to the harder problem of testing a
hypothesis chosen using the same data that will test it.
