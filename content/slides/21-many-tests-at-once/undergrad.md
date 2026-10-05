---
title: Many tests at once
subtitle: Family-wise error, the false discovery rate, and the procedures that control them
notes: |
  Every test so far controlled its own error rate. Today we name the error rate of a whole batch of tests, prove which procedures control it, and meet a second target built for batches where many effects are real.
---

# Introduction

Eight features, three procedures, three different answers.

Note:
We open with a hiring problem. The same eight p-values give three, four, or six discoveries, depending on which procedure you trust. By the end you will know why, and which to pick.

### Eight features, one decision {#hook video=worked-bonferroni-holm book=s-a-worked-example}

- A hiring team tests eight resume-screening features against job performance
- Sorted p-values: 0.001, 0.004, 0.012, 0.018, 0.04, 0.06, 0.20, 0.50
- Which features should the team keep?

> [!QUESTION] Why not keep every p-value under 0.05?
> That keeps the 5% promise for each test, not for the batch. With eight independent true nulls, the chance of some false alarm is 34%.

Note:
Put the eight numbers on the board and leave them there, because we return to them in the worked-example section. Ask the room which features they would keep. Most will say the five below 0.05. The school tier showed why that is risky: twenty independent tests of true nulls give a 64% chance of at least one false alarm. Today we make that precise and fix it three different ways.

### What you already know {#recap video=recap book=s-what-you-already-know}

- A level-$\alpha$ test rejects a true null with probability at most $\alpha$
- Under a simple true null with a continuous statistic, the p-value is uniform on $[0,1]$
- Independent events multiply: $P(A \cap B) = P(A)P(B)$
- **Boole's inequality**, for any events: $P(\bigcup_i A_i) \le \sum_i P(A_i)$

> [!KEY]
> Boole's inequality needs no independence. Most of today's guarantees rest on it.

Note:
These four facts are the toolkit. The uniform p-value is what makes a threshold of t reject a true null with probability t. Independence lets us multiply, which gives exact answers but only under an assumption. Boole's inequality gives a bound that holds for any events at all, correlated or not. Watch for which of the two each procedure leans on, because that decides when it breaks.

### The road ahead {#roadmap}

The talk climbs in five steps.

```mermaid
flowchart LR
  A["Family-wise error"] --> B["False discovery rate"]
  B --> C["Worked example"]
  C --> D["Choosing, and what breaks"]
  D --> E["Summary"]
```

Note:
First we name the batch error rate, the family-wise error rate, and prove three procedures that control it: Bonferroni, Šidák, and Holm. Then we change the question to the false discovery rate and meet Benjamini-Hochberg. Then all of them meet the hiring team's eight p-values. We finish with how to choose, the quieter forms of multiplicity like p-hacking, and the assumptions each method needs.

# The family-wise error rate

One false rejection anywhere in the batch.

Note:
This section defines the first batch error rate and proves that three procedures control it. The thread to follow is which proofs need independence and which do not.

## The target

### Defining the family-wise error rate {#fwer video=fwer book=s-the-family-wise-error-rate}

Test $H_1, \dots, H_m$, of which $m_0$ are true. A **false rejection** rejects a true $H_i$.

$$\text{FWER} = P(\text{at least one true } H_i \text{ is rejected})$$

- Uncorrected, independent, all nulls true: $\text{FWER} = 1 - (1-\alpha)^m$
- That is the school tier's formula, given its proper name

> [!QUESTION] Why "family"?
> The family is the set of tests you judge together. Defining it honestly is half the job.

Note:
The definition is a single probability: the chance that any true null in the family gets rejected. The school tier's formula, one minus one minus alpha to the m, is exactly this quantity when every test runs at alpha with no correction and every null is true. The family is a choice. It should contain every test whose result could have been reported, not only the ones that were.

### Uncorrected FWER climbs towards one {#fwer-curve video=fwer book=s-the-family-wise-error-rate}

$1 - 0.95^m$ for $m$ independent tests of true nulls at $\alpha = 0.05$.

```mermaid
xychart-beta
  title "Uncorrected family-wise error rate"
  x-axis "Number of tests m" [1, 2, 5, 10, 14, 20, 30, 50, 100]
  y-axis "FWER" 0 --> 1
  line [0.05, 0.098, 0.226, 0.401, 0.512, 0.642, 0.785, 0.923, 0.994]
```

Note:
The picture is the reason the chapter exists. The family-wise error rate passes one half at fourteen tests and reaches 99% at a hundred. A genome scan with twenty thousand genes sits far to the right of this chart. Any procedure we build has to pull this curve down to alpha, whatever m is.

## Bonferroni and Šidák

### Bonferroni, proved in one line {#bonferroni video=bonferroni book=s-bonferroni-and-why-independence-is-not-required}

Reject $H_i$ when $p_i \le \alpha/m$. Let $A_i$ be the false rejection of true $H_i$, so $P(A_i) \le \alpha/m$.

$$\text{FWER} = P\Big(\bigcup_{i \in I_0} A_i\Big) \le \sum_{i \in I_0} P(A_i) \le m_0 \frac{\alpha}{m} \le \alpha$$

- Uses only Boole's inequality: holds under **any** dependence
- Cost: each test is harder to pass, so power drops

> [!QUESTION] If my tests are positively correlated, is Bonferroni wasteful?
> Yes, somewhat. With $p_1 = p_2$, its FWER is 0.025, half the target.

Note:
Here $I_0$ is the set of true nulls. Each true null fires with probability at most alpha over m, and Boole's inequality bounds the union by the sum. No step multiplies probabilities, so independence never enters. That is Bonferroni's whole appeal. The price is conservatism when tests move together: two identical tests at alpha over 2 have a family-wise error of only 0.025. Next we see that the bound cannot be improved in general.

### Bonferroni can be exactly tight {#bonferroni-tight book=d-an-example-on-which-bonferroni-is-exactly-tight}

Take two true nulls with $p_1 \sim \text{Uniform}(0,1)$ and $p_2 = 1 - p_1$. Both are uniform.

- For $c < 1/2$, the events $\{p_1 \le c\}$ and $\{p_2 \le c\}$ are disjoint
- So $\text{FWER} = 2c$, which is exactly 0.05 at $c = 0.025$

> [!KEY]
> No flat per-test threshold above $\alpha/m$ works for every joint distribution. Beating Bonferroni needs an assumption, or a data-driven threshold.

Note:
Boole's inequality is an equality when events are disjoint. This construction makes the two rejection events disjoint, so the bound is attained. The same trick with m shifted copies of one uniform works for any m. The lesson sets up the next two procedures. Šidák buys a larger threshold with an independence assumption. Holm buys power with a threshold that depends on the data.

### Šidák's sharper bound {#sidak video=sidak book=s-id-k-s-sharper-bound-under-independence}

Under independence, solve $1 - (1 - \alpha^*)^m = \alpha$:

$$\alpha^* = 1 - (1-\alpha)^{1/m} \ \ge\ \frac{\alpha}{m}$$

- For $\alpha = 0.05$, $m = 20$: 0.002561 against 0.0025
- The gain is tiny; the exact identity needs independence

> [!QUESTION] Does Šidák fail in practice?
> On the negatively dependent pair above, its $m = 2$ threshold 0.025321 gives FWER 0.050641, above 0.05.

Note:
Šidák sets the independent-tests formula equal to alpha and solves. Bernoulli's inequality shows the result is always at least alpha over m, so Šidák is never less powerful. But look at the numbers: the thresholds differ in the fourth significant figure. And the identity assumed the no-false-alarm events multiply. On the negatively dependent pair from the last slide, they do not, and Šidák overshoots, slightly but genuinely. Most practitioners take Bonferroni's robustness over Šidák's sliver of power.

## Holm's step-down procedure

### Holm: a threshold that relaxes {#holm video=holm book=s-holm-s-step-down-procedure}

Sort $p_{(1)} \le \dots \le p_{(m)}$. Compare $p_{(k)}$ with $\alpha/(m-k+1)$, starting at $k = 1$.

```mermaid
flowchart LR
  A["k = 1"] --> B{"p₍ₖ₎ ≤ α ÷ (m − k + 1)?"}
  B -- yes --> C["Reject H₍ₖ₎, k = k + 1"]
  C --> B
  B -- no --> D["Stop: retain H₍ₖ₎ and all after it"]
```

Note:
Holm walks down the sorted list. The first comparison is Bonferroni's own bar, alpha over m. Each rejection relaxes the next bar: alpha over m minus 1, then m minus 2, and so on. At the first failure Holm stops, and everything from there on is retained, even a later p-value that happens to sit under its own bar. Every bar is at least as loose as Bonferroni's, so Holm rejects a superset of what Bonferroni rejects.

### Why Holm keeps the guarantee {#holm-proof video=holm book=d-holm-s-guarantee-proved-and-the-principle-behind-it}

Let $i^*$ be the true null with the smallest p-value, at position $j^*$.

- Positions before $j^*$ are all false nulls, so $j^* - 1 \le m - m_0$
- Rejecting $i^*$ needs $p_{i^*} \le \alpha/(m - j^* + 1) \le \alpha/m_0$

$$\text{FWER} \le P\Big(\bigcup_{i \in I_0}\{p_i \le \alpha/m_0\}\Big) \le m_0 \cdot \frac{\alpha}{m_0} = \alpha$$

> [!QUESTION] Where does the extra power come from?
> Bonferroni divides by $m$ because it doesn't know $m_0$. Holm divides by the count still unrejected, a data-driven upper bound on $m_0$.

Note:
The proof is Boole's inequality again, applied with a smarter denominator. Holm can only make a false rejection by reaching the first true null in the sorted list. Everything ahead of it is a false null, which bounds its position, which bounds its threshold by alpha over m zero. No independence was used. Holm is one case of the closed testing principle, which builds a procedure from level-alpha tests of every intersection of hypotheses.

# The false discovery rate

A different question for large batches.

Note:
Family-wise control insists on zero false rejections with high probability. In a genome scan that bar is so high it buries real effects. This section changes the question.

### From "any error" to "what fraction" {#fdr video=fdr book=s-the-false-discovery-rate-and-benjamini-hochberg}

Let $R$ be the number of rejections and $V$ the number of them that are true nulls.

$$\text{FDR} = \mathbb{E}\left[\frac{V}{\max(R,1)}\right]$$

- FWER: the chance of any false rejection
- FDR: the expected share of rejections that are false
- The $\max(R, 1)$ makes the ratio 0 when nothing is rejected

> [!QUESTION] Is FDR the chance a given discovery is false?
> No. It is an average over the whole list. The postgraduate tier gives the per-result version.

Note:
The false discovery rate tolerates some false rejections, as long as they are a controlled share of the list. If you report a hundred genes at an FDR of 10%, you expect about ten of them to be false leads, and you accept that in exchange for finding many more real ones. The max with one handles the case of no rejections, where the proportion is defined as zero.

### The Benjamini-Hochberg procedure {#benjamini-hochberg video=benjamini-hochberg book=s-the-false-discovery-rate-and-benjamini-hochberg}

Sort the p-values. Find the **largest** $k$ with

$$p_{(k)} \le \frac{k}{m}q$$

and reject $H_{(1)}, \dots, H_{(k)}$.

- Under independence, or a positive-dependence condition: $\text{FDR} \le (m_0/m)q \le q$
- Steps **up**: it looks for the last success, not the first failure

> [!QUESTION] Can BH reject a p-value above its own line?
> Yes. With $m = 2$, $q = 0.05$, p-values 0.04 and 0.045, BH rejects both. Holm rejects neither.

Note:
Compare BH with Holm. Holm walks down and stops at the first failure. BH searches for the last p-value under a rising line, and rejects everything up to it. That is why 0.04, above its own line of 0.025, still gets rejected: 0.045 sits under its line of 0.05. The guarantee is stated here without proof, and it needs independence or the positive-dependence condition the postgraduate tier names.

### Where the line comes from {#bh-line book=d-where-the-benjamini-hochberg-line-comes-from}

Reject all $p_i \le t$. Each true null falls below $t$ with probability at most $t$, so $\mathbb{E}[V(t)] \le mt$.

$$\widehat{\text{FDP}}(t) = \frac{mt}{\max(R(t),1)}$$

- Pick the most generous $t$ with $\widehat{\text{FDP}}(t) \le q$
- At $t = p_{(k)}$: $m p_{(k)}/k \le q$, which is the BH line
- The $m$ stands in for the unknown $m_0$, hence the bound $(m_0/m)q$

Note:
This slide stops the BH line from looking arbitrary. Estimate the false discovery proportion at a threshold t by the most pessimistic expected count of false rejections, m times t, over the number of rejections. Then reject as much as you can while that estimate stays below q. Checking only at observed p-values turns the condition into p sub k at most k over m times q. Replacing m with an estimate of m zero recovers power, which the postgraduate tier proves valid.

### See it run {#demo video=benjamini-hochberg book=s-the-false-discovery-rate-and-benjamini-hochberg}

Watch how many discoveries each procedure keeps at the same level.

```demo
{ "id": "multiple-testing", "caption": "Run a batch of tests against a mix of true and false nulls, and watch how many discoveries Bonferroni keeps compared with Benjamini-Hochberg at the same level." }
```

Note:
Run the demo live. Start with all nulls true and show that both procedures rarely reject anything. Then add real effects and watch BH keep many more discoveries than Bonferroni, at the cost of a few false ones mixed in. Ask the audience which list they would rather hand to a lab with a fixed follow-up budget.

### A simulation of all three {#simulation book=d-a-simulation-and-the-arithmetic-of-forking-paths}

The following averages come from 100 one-sided tests, 80 true nulls and 20 with mean 3, at level 0.10, over 5000 runs.

| Procedure | FWER | FDR | True finds out of 20 |
|---|---|---|---|
| Bonferroni | 0.08 | at most 0.08 | 9.3 |
| Holm | 0.09 | at most 0.09 | 9.5 |
| Benjamini-Hochberg | 0.76 | 0.081 | 16.3 |

> [!KEY]
> BH almost always makes a false rejection, yet its FDR matches $(m_0/m)q = 0.08$.

Note:
This table shows how far apart the targets are in practice. Bonferroni and Holm keep the family-wise error under 0.10 and find about nine of the twenty real effects. BH makes at least one false rejection 76% of the time, which would fail family-wise control badly, yet only 8% of its list is false on average, exactly as the theory says. In exchange it finds about sixteen real effects. The FDR column for Bonferroni and Holm follows from a general fact: the false discovery rate never exceeds the family-wise error rate.

# Worked example

The hiring team's eight p-values, three ways.

Note:
We return to the eight p-values from the opening, with alpha and q both set to 0.10, and run each procedure by hand.

### Bonferroni on the eight features {#worked-bonferroni video=worked-bonferroni-holm book=s-a-worked-example}

Sorted p-values: $0.001, 0.004, 0.012, 0.018, 0.04, 0.06, 0.20, 0.50$, with $\alpha = 0.10$.

$$\frac{\alpha}{m} = \frac{0.10}{8} = 0.0125$$

- 0.001, 0.004, 0.012 clear the bar
- 0.018 does not
- **Bonferroni keeps three features**

Note:
Bonferroni is a single flat bar. Eight tests at a family-wise level of 0.10 gives 0.0125 per test. Three p-values clear it. The fourth, 0.018, misses by a little. Remember that number, because Holm is about to rescue it.

### Holm on the eight features {#worked-holm video=worked-bonferroni-holm book=s-a-worked-example}

Holm thresholds $\alpha/(m-k+1)$ for $k = 1, \dots, 8$:

$$0.0125,\ 0.0143,\ 0.0167,\ 0.02,\ 0.025,\ 0.0333,\ 0.05,\ 0.10$$

- 0.001, 0.004, 0.012 pass
- $0.018 \le 0.02$ passes
- $0.04 > 0.025$ fails: stop
- **Holm keeps four features**, at the same guarantee

Note:
Walk the list. The first three pass as they did under Bonferroni. At position four the bar has relaxed to 0.10 over 5, which is 0.02, and 0.018 clears it. At position five the bar is 0.025 and 0.04 fails, so Holm stops and retains everything from there. One more discovery than Bonferroni, with exactly the same family-wise guarantee.

### Benjamini-Hochberg on the eight features {#worked-bh video=worked-benjamini-hochberg book=s-a-worked-example}

Sorted p-values against the BH line $(k/8)(0.10)$ and Holm's thresholds, for $k = 1$ to $6$.

```mermaid
xychart-beta
  title "Sorted p-values against two lines"
  x-axis "Rank k" [1, 2, 3, 4, 5, 6]
  y-axis "Value" 0 --> 0.08
  bar [0.001, 0.004, 0.012, 0.018, 0.04, 0.06]
  line [0.0125, 0.025, 0.0375, 0.05, 0.0625, 0.075]
  line [0.0125, 0.0143, 0.0167, 0.02, 0.025, 0.0333]
```

All six bars sit under the BH line; at $k = 7$, $0.20 > 0.0875$. **BH keeps six.**

Note:
The bars are the sorted p-values. The upper line is BH's rising line, k over 8 times 0.10. The lower line is Holm's thresholds. Holm's line is crossed at rank five, where 0.04 exceeds 0.025. The BH line stays above the bars through rank six, since 0.06 is at most 0.075. At rank seven, off the chart, 0.20 is far above 0.0875. So BH rejects the first six.

### Three procedures, three answers {#three-answers book=s-a-worked-example}

The same eight numbers give the following results.

| Procedure | Controls | Kept |
|---|---|---|
| Bonferroni | FWER $\le 0.10$, any dependence | 3 |
| Holm | FWER $\le 0.10$, any dependence | 4 |
| Benjamini-Hochberg | FDR $\le 0.10$, independence or positive dependence | 6 |

> [!QUESTION] So which answer is right?
> All three. They answer different questions. Choose by the cost of one false discovery.

Note:
None of the three is wrong. Bonferroni and Holm guarantee the same thing, and Holm is uniformly better at it, so there is little reason to prefer plain Bonferroni when you have a sorted list. BH guarantees something weaker and finds more. The team's choice depends on whether a single bad feature in the screen is costly, or whether a modest, known share of false ones is an acceptable price.

### Adjusted p-values, as software reports them {#adjusted book=d-adjusted-p-values-worked-by-hand}

An adjusted p-value is the smallest level at which the procedure rejects that hypothesis.

$$\tilde p^{\,\text{Holm}}_{(j)} = \min\Big\{1,\ \max_{i \le j}(m-i+1)p_{(i)}\Big\}, \qquad \tilde p^{\,\text{BH}}_{(j)} = \min\Big\{1,\ \min_{i \ge j}\frac{m\,p_{(i)}}{i}\Big\}$$

- Bonferroni: $\min\{1, m\,p_{(j)}\}$
- Compare each adjusted value with $\alpha$ or $q$ directly

> [!WARNING]
> An adjusted p-value is not the probability the hypothesis is null. It depends on all the other p-values.

Note:
Most software never shows thresholds. It shows adjusted p-values that you compare against your level. The running maximum in Holm enforces step-down: nothing is rejected unless every smaller p-value was. The running minimum in BH enforces step-up. In a ten-protein screen at 0.05, for example, Bonferroni keeps two proteins, Holm three, and BH five. The BH adjusted value is often called a q-value.

# Choosing, and what breaks

Note:
We have the tools. This section is about judgement: which error rate a problem calls for, how multiplicity sneaks in without labelled tests, and what each method assumes.

### FWER or FDR? {#which-rate video=which-rate book=s-when-you-want-family-wise-error-and-when-you-want-false-discovery-rate}

| Choose | When | Examples |
|---|---|---|
| FWER | One false claim is costly wherever it lands | Drug safety endpoints, a legal claim |
| FDR | Many real effects expected; a known share of false leads is tolerable | Genome scan, screening dozens of page variants |

> [!QUESTION] Can I switch to FDR after seeing that FWER found nothing?
> No. That choice is itself another fork. Choose the target before you look.

Note:
The decision turns on the cost of one false discovery. If a single wrong claim does real damage, such as approving a drug for the wrong reason, control the family-wise error. If you are screening for candidates that will be checked again, a known share of false leads is cheap, and FDR buys a lot of power. Choosing the target after seeing results reintroduces the very multiplicity you were trying to control.

### p-hacking and the garden of forking paths {#forking-paths video=forking-paths book=s-p-hacking-the-garden-of-forking-paths-and-preregistration}

One dataset, many defensible choices:

- Which outliers to exclude
- Which covariates to control for
- Which subgroup to report

Each choice acts as another test of roughly the same hypothesis.

> [!KEY]
> **Preregistration** fixes the path before the data arrive, which sets the hidden $m$ to one.

Note:
Multiplicity does not need twenty labelled tests. Trying several analysis choices and reporting the one that crosses 0.05 is p-hacking. The garden of forking paths is the subtler point: an honest analyst is drawn toward whichever path the data make attractive, without ever trying the others on purpose. Preregistration closes this off, though a vague preregistration leaves nearly as much room as none.

### Forking paths, quantified {#forking-numbers book=d-a-simulation-and-the-arithmetic-of-forking-paths}

The true Type I error rate of a nominal 5% two-sided test, under some common habits.

```mermaid
xychart-beta
  title "Actual false-positive rate, in per cent"
  x-axis ["One planned test", "Two looks", "Two outcomes and average", "Three looks"]
  y-axis "Per cent" 0 --> 12
  bar [5.0, 7.7, 9.7, 10.7]
```

Note:
These numbers come from simulation. Testing at twenty observations and, if that fails, again at thirty, raises the error rate from 5% to 7.7%, because the two statistics are correlated at 0.816. Looking at ten, twenty, and thirty gives about 10.7%. Measuring two outcomes correlated at 0.5 and testing each one and their average gives about 9.7%. Each habit is small and defensible. Stacked, they reproduce the uncorrected batch, with m hidden inside the analysis.

### Assumptions and when they fail {#assumptions video=assumptions book=s-assumptions-and-when-they-fail}

Each procedure needs the following.

| Procedure | Needs | Fails when |
|---|---|---|
| Bonferroni, Holm | Valid p-values only | Never on dependence; conservative under positive correlation |
| Šidák | Independence or specific positive dependence | Negative dependence |
| Benjamini-Hochberg | Independence or positive regression dependence | General negative dependence |
| All of them | Honest p-values under the true null | Misspecified test, or null estimated from the same data |

Note:
Read the last row first. Every procedure inherits its guarantee from each p-value being uniform under its own null. A misspecified test breaks that before multiple testing even enters. Bonferroni and Holm rest on Boole's inequality, so dependence never breaks them; it only makes them conservative. Šidák and BH need structure on the dependence. For BH under arbitrary dependence there is a modified procedure with a stricter threshold, which the postgraduate tier proves.

# Summary

Note:
We close with the ideas to keep, the formulas, a guide for choosing a procedure, and what the next tier and next chapter pick up.

### Key ideas {#key-ideas video=where-next}

- FWER is the chance of any false rejection; uncorrected, it climbs towards one
- Bonferroni and Holm control FWER under any dependence, through Boole's inequality
- Holm rejects everything Bonferroni does, and often more
- Šidák gains a sliver of power by assuming independence
- FDR is the expected share of rejections that are false
- Benjamini-Hochberg controls FDR at $(m_0/m)q$ under independence or positive dependence

Note:
Read these back as the arc of the talk. We named the batch error rate and watched it climb. Boole's inequality gave us Bonferroni and Holm with no assumption on dependence. Independence gave Šidák a tiny gain and a real risk. Then we changed the question to the false discovery rate, and BH answered it with a rising line that comes from a plain estimate of the false discovery proportion.

### Formulas to remember {#formulas-summary book=s-a-worked-example}

The following thresholds define the four procedures.

| Procedure | Reject $H_{(k)}$ when | Direction |
|---|---|---|
| Bonferroni | $p_{(k)} \le \alpha/m$ | Flat |
| Šidák | $p_{(k)} \le 1 - (1-\alpha)^{1/m}$ | Flat |
| Holm | $p_{(j)} \le \alpha/(m-j+1)$ for all $j \le k$ | Step down |
| Benjamini-Hochberg | $k \le$ largest $k'$ with $p_{(k')} \le (k'/m)q$ | Step up |

Note:
This table is the reference card. Bonferroni and Šidák compare every p-value with one flat bar. Holm walks down and stops at the first failure. BH finds the last p-value under its rising line and rejects everything up to it. Keep the hiring example in mind as a check: three, four, and six rejections at 0.10.

### Which procedure when {#which-tool}

A guide for a batch of p-values on your desk.

```mermaid
flowchart TD
  A["Is one false claim costly?"] --> B["Yes: control FWER"]
  A --> C["No, many real effects expected: control FDR"]
  B --> D["Use Holm; it beats Bonferroni at no cost"]
  C --> E["Independent or positively dependent tests?"]
  E --> F["Yes: Benjamini-Hochberg"]
  E --> G["Unsure: a stricter BH variant, next tier"]
```

Note:
Start with the cost of a single false claim. If it is high, control the family-wise error, and use Holm, since it dominates Bonferroni with the same guarantee. If you expect many real effects and can tolerate a known share of false leads, control FDR with BH, provided the dependence is benign. If you cannot vouch for the dependence, the postgraduate tier's Benjamini-Yekutieli correction pays a log factor for a guarantee under any dependence.

### What comes next {#whats-next video=where-next book=s-stepping-up}

- **Next tier:** a proof of the BH guarantee, the positive-dependence condition by name, the Benjamini-Yekutieli fix, FDR as an empirical Bayes posterior, and testing a hypothesis chosen from the same data
- **Next chapter:** testing one difference at a time is a poor way to describe a relationship; a model describes the whole thing at once

Note:
The postgraduate tier proves what we stated today: why BH controls the false discovery rate, under exactly which dependence, and what to do when that fails. It also reads FDR as a posterior probability and tackles selective inference. The next chapter changes direction: rather than many separate tests, one linear model that describes the whole relationship. Thank the audience and open the floor.
