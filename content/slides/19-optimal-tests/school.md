---
title: Optimal tests
subtitle: Among all tests with the same error rate, which one is the most powerful?
notes: |
  Last time you learnt how to run one test. Today you learn how to tell a good test from a better one, when both make false alarms equally often.
---

# Introduction

Same false-alarm rate, different tests.

Note:
We open with a puzzle from a farm trial. Two careful people follow the same rules and still build different tests, and one of them is better.

### Two agronomists, one fertiliser {#two-rules video=two-rules book=s-the-idea}

- A new fertiliser should raise yield above 100 kg per plot
- Both agronomists allow false alarms at most 5% of the time
- Agronomist one rejects "no effect" if yield moves **either way**
- Agronomist two rejects only if yield is **unusually high**
- Same data, same 5%, two different rules

> [!QUESTION] If both hold 5%, does the choice matter?
> Yes. One rule catches a real increase noticeably more often.

Note:
Set the scene slowly. Both agronomists are honest and both cap false alarms at 5%. The first wants to catch anything unusual, good or bad. The second knows the chemistry rules out a drop. Ask the room which rule they would pick, and hold the answer. By the end of the talk you will put a number on how much better the second rule is.

### What you already know {#already-know book=s-the-idea}

From the previous chapter you can already:

- State a null hypothesis, such as "mean yield is 100 kg"
- Fix a false-alarm rate α, usually 0.05, before collecting data
- Compute a test statistic and reject when it is extreme

What it never asked: is my rejection rule the **best** rule at that α?

Note:
Remind the audience of the testing machinery from last time. Everything there was about controlling false alarms. Nothing was about choosing between rules that all control false alarms equally well. That gap is today's subject, and the next slide lays out the route through it.

### The road ahead {#roadmap}

The talk climbs in four steps.

```mermaid
flowchart LR
  A["Power: a second number"] --> B["One side or two, and pitfalls"]
  B --> C["Likelihood ratio"]
  C --> D["Summary"]
```

Note:
Here is the plan. First we name the missing number, power. Then we compare one-sided and two-sided rules with real numbers, and list the mistakes people make with them. Then we meet the idea behind the best test, the likelihood ratio. We close with a summary you can take back to work.

# Power: the missing number

A test has two rates, and you have only met one of them.

Note:
This section introduces power, the rate at which a test catches a real effect. It is the number that lets us compare tests fairly.

### Two different rates {#power video=power book=s-the-idea}

| Rate | When it applies | Who sets it |
|---|---|---|
| False-alarm rate α | The null is true | You, in advance |
| Power | The null is false | The rule and the true effect |

> [!QUESTION] Why not lower α to 1% and feel safer?
> Power drops with it. A rule that never rejects has α = 0 and power 0. Fix α, then compare power.

Note:
Stress that these are two separate numbers. You choose α before you see data, and it only applies when nothing has changed. Power applies when something has changed, and it depends on the rule, the sample size, and the size of the real effect. A test that never rejects is perfectly safe and perfectly useless, so α alone cannot rank tests. Next we see power as an area on a picture.

### Power as a picture {#power-picture video=power book=s-the-idea}

The sample mean's density with no effect (mean 100) and with a real lift (mean 104), standard error 2 kg.

```mermaid
xychart-beta
  title "Null mean 100 vs true mean 104"
  x-axis "Sample mean, kg" [94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110]
  y-axis "Density" 0 --> 0.22
  line [0.002, 0.009, 0.027, 0.065, 0.121, 0.176, 0.199, 0.176, 0.121, 0.065, 0.027, 0.009, 0.002, 0.0, 0.0, 0.0, 0.0]
  line [0.0, 0.0, 0.0, 0.0, 0.002, 0.009, 0.027, 0.065, 0.121, 0.176, 0.199, 0.176, 0.121, 0.065, 0.027, 0.009, 0.002]
```

Note:
The left curve is what the sample mean looks like if the fertiliser does nothing. The right curve is what it looks like if the fertiliser really lifts yield to 104. A rule draws a cut-off. The area of the left curve past the cut-off is the false-alarm rate. The area of the right curve past the same cut-off is the power. Moving the cut-off trades one against the other.

# One side or two

Note:
This section puts numbers on the two agronomists' rules. We treat the 5% as a budget and see where each rule spends it.

## Spending the budget

### The false-alarm budget {#budget video=budget book=s-the-idea}

```mermaid
flowchart TD
  B["5% false-alarm budget"] --> T["Two-sided: 2.5% low, 2.5% high"]
  B --> O["One-sided: all 5% high"]
  T --> T2["Cut-off 103.92 kg"]
  O --> O2["Cut-off 103.29 kg"]
```

A drop cannot happen, so the low half of the two-sided budget is wasted.

Note:
Think of the 5% as money. The two-sided agronomist splits it, half watching for a drop and half for a rise. The chemistry says a drop is impossible, so half the money buys nothing. The one-sided agronomist spends it all on the side where the effect can appear. That lowers the bar for rejecting, from 103.92 to 103.29. The next slides show where those numbers come from.

### The formulas you need {#formulas video=formulas book=s-the-formulas-you-need}

$$Z = \frac{\bar x - \mu_0}{\sigma/\sqrt{n}}$$

- **One-sided:** reject when $Z > z_\alpha$; for $\alpha = 0.05$, $z_\alpha = 1.645$
- **Two-sided:** reject when $|Z| > z_{\alpha/2}$; for $\alpha = 0.05$, $z_{\alpha/2} = 1.96$

$$\text{Power} = P(\text{reject } H_0 \mid \text{true mean is } \mu_1)$$

Note:
Here $\bar x$ is the sample mean, $\mu_0$ is the null value, $\sigma$ is the known population standard deviation, and $n$ is the sample size, so Z counts standard errors from the null. The one-sided cut-off 1.645 is smaller than the two-sided 1.96, so it is easier to pass. That is the whole advantage in one number. Power is the chance of rejecting, computed as if the alternative mean were true.

## The worked example

### One-sided rule: about 64% power {#one-sided-power video=one-sided-power book=s-a-worked-example}

Setup: $\sigma = 10$ kg, $n = 25$ plots, so the standard error is $10/5 = 2$ kg. Suppose the truth is $\mu_1 = 104$.

Cut-off: $100 + 1.645 \times 2 = 103.29$.

$$Z = \frac{103.29 - 104}{2} = -0.355, \qquad \text{Power} = P(Z > -0.355) \approx 0.64$$

> [!TIP]
> Compute the standard error first. Every cut-off is "null value plus so many standard errors".

Note:
Read the setup aloud: ten kilograms of spread, twenty-five plots, a standard error of two. We pretend we know the fertiliser lifts yield by four kilograms. The one-sided cut-off is 103.29, about a third of a standard error below the true centre. So 64% of samples clear it: the rule catches the real improvement about 64 times in 100.

### Two-sided rule: about 52% power {#two-sided-power video=two-sided-power book=s-a-worked-example}

Cut-off: $100 + 1.96 \times 2 = 103.92$. If the truth is 104:

$$Z = \frac{103.92 - 104}{2} = -0.04, \qquad \text{Power} = P(Z > -0.04) \approx 0.52$$

The lower tail adds almost nothing when the truth is 104.

> [!KEY]
> Same 5% false alarms, 12 percentage points more power for the one-sided rule.

Note:
The two-sided cut-off is 103.92, almost on top of the true mean, so only about half the samples clear it. Both rules hold the same 5% false-alarm rate. Knowing the direction in advance, and building that knowledge into the test, is worth twelve points of power here, at no cost.

### Power at every true mean {#power-curves video=power-curves book=d-power-changes-with-the-size-of-the-effect}

```mermaid
xychart-beta
  title "Power curves, one-sided vs two-sided"
  x-axis "True mean yield, kg" [96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110]
  y-axis "Probability of rejecting" 0 --> 1
  line [0.0, 0.001, 0.004, 0.016, 0.05, 0.126, 0.259, 0.442, 0.639, 0.804, 0.912, 0.968, 0.991, 0.998, 1.0]
  line [0.516, 0.323, 0.17, 0.079, 0.05, 0.079, 0.17, 0.323, 0.516, 0.705, 0.851, 0.938, 0.979, 0.994, 0.999]
```

Both curves pass 0.05 at 100. Above 100 the one-sided curve is higher.

Note:
Power is not one number; it has a value at every possible truth. The one-sided curve is the one that is near zero on the left. Both curves meet at 0.05 at the null value, which is what the same false-alarm rate means. For every increase the one-sided curve sits higher. At 98, though, the one-sided rule rejects only 0.4% of the time. It is blind in the direction it gave up.

### Try it: power under your control {#power-demo book=d-power-changes-with-the-size-of-the-effect}

Move the sliders and watch power change while α stays fixed.

```demo
{ "id": "power-and-p", "caption": "Move the effect size slider and watch the power change while the false-alarm rate stays fixed." }
```

Note:
Use the demo live if you can. Increase the effect size and the alternative curve slides right, so more of it clears the cut-off. Increase the sample size and both curves narrow, which also raises power. Change α and watch power rise along with the false-alarm rate. That last move is the trap we return to under pitfalls.

### What the one-sided test saves {#sample-size book=d-how-many-plots-does-the-one-sided-test-save}

Target: 80% power to detect a 4 kg increase, $\sigma = 10$, $\alpha = 0.05$.

| Rule | Formula for $\sqrt n$ | Plots needed | Power at that $n$ |
|---|---|---|---|
| One-sided | $(1.645 + 0.842) \times 10 / 4 = 6.22$ | 39 | 0.803 |
| Two-sided | $(1.96 + 0.842) \times 10 / 4 = 7.005$ | 50 | 0.807 |

The two-sided design needs 11 more plots, about 28% more land.

Note:
This is how power is used at work: to plan a study before it runs. The usual target is 80%. The 0.842 is the z-value with 80% above it. The one-sided design needs 39 plots, the two-sided design 50. In a clinical trial those extra units are patients, so getting the power calculation right is an ethical matter as well as a statistical one.

## Pitfalls

### Common mistakes {#mistakes video=mistakes book=s-common-mistakes}

- **Two-sided is not automatically safer**
- **Never choose the direction after seeing the data**
- **One win is not every win:** power depends on the truth
- **Raising α is not a better test**
- **Sample size and effect size matter too**

> [!QUESTION] Why not pick the side the data lean towards?
> Then you watch both sides and report one. At 1.645, false alarms become 10%.

Note:
Go through these one at a time. Many teams default to two-sided tests as if they were more rigorous; they are only more cautious about a direction you already ruled out. Choosing the side after peeking doubles the real false-alarm rate. The power curves showed the one-sided rule losing badly below 100. Raising α is the demo trap. And sample size is often the bigger lever.

### Mix-ups worth untangling {#mix-ups book=d-mix-ups-worth-untangling}

- α is not the chance the null is true after a rejection
- "No significant difference" from a low-power study says almost nothing
- Power belongs to a rule before the data, not to a result after it

> [!QUESTION] My trial found nothing. Does that prove no effect?
> Not if power was low. A trial with 30% power misses a real benefit 70% of the time.

Note:
These three come up in every review meeting. A 5% false-alarm rate does not mean a 5% chance the null is true after you reject; that needs Bayes' rule and a prior. A non-significant result from a small study is weak evidence of nothing. And once data are in, plugging the observed effect into a power formula only restates the p-value.

# The likelihood ratio

Why is the one-sided rule the right shape? Because of a ratio.

Note:
So far we compared two rules we already had. This section gives the idea that tells you how to build the best rule in the first place.

### Two stories about the same data {#two-stories video=two-stories book=s-the-idea}

How much more probable is the sample mean if the truth is 104 than if it is 100?

```mermaid
xychart-beta
  title "Likelihood ratio, 104 vs 100"
  x-axis "Observed sample mean, kg" [100, 102, 104, 106]
  y-axis "Ratio" 0 --> 60
  bar [0.14, 1.0, 7.39, 54.6]
```

Note:
Every test compares two stories: no effect, and a real effect. At a sample mean of 100 the no-effect story fits better, and the ratio is about 0.14. At 102, halfway, both stories fit equally, and the ratio is 1. At 104 the data are about seven times more probable under the real-effect story. The ratio grows as the sample mean grows, which is why the best rule rejects for a large sample mean.

### A factory microphone {#motor-table book=d-spending-a-false-alarm-budget-wisely}

Budget: 10% false stops of a healthy motor.

| Sound | Healthy | Worn | Ratio |
|---|---|---|---|
| Hum | 0.60 | 0.10 | 0.17 |
| Click | 0.20 | 0.15 | 0.75 |
| Rattle | 0.10 | 0.50 | 5.00 |
| Whine | 0.05 | 0.20 | 4.00 |
| Squeal | 0.05 | 0.05 | 1.00 |

Both rules cost 0.10. **Rarest sounds** (whine, squeal): power 0.25. **Best ratio** (rattle): power 0.50.

Note:
Here is a version small enough to check by hand. A rule is a list of sounds that trigger a stop. Both rules spend exactly 10%. Rule A sounds sensible, stopping on whatever a healthy motor rarely does, but it wastes half its budget on squeal, which is equally rare for both motors. Rule B buys in order of ratio and doubles the power. Someone will ask whether the rarest sound is the strongest evidence. It is not: evidence has to favour the rival story, not only surprise the null one. The undergraduate tier proves that buying in ratio order beats every list that costs no more. That result is the Neyman-Pearson lemma, and it is why the one-sided fertiliser rule is the best rule, not merely a good one.

# Summary

Note:
Let us pull the threads together: the ideas, the formulas, a decision guide, and where the next chapter goes.

### Key ideas {#key-ideas video=where-next book=s-stepping-up}

- Power is how often a test catches a real effect; α is how often it cries wolf
- Compare tests only at the same α
- With the direction known in advance, the one-sided test is more powerful
- The likelihood ratio compares two stories and picks the best rule

> [!KEY]
> Spend your false-alarm budget where the effect can appear.

Note:
Four ideas to keep. Power and α are different numbers. A fair comparison fixes α. Outside knowledge about direction buys power for free. And underneath it all, the best tests reject when the data favour the rival story most, which is what the likelihood ratio measures.

### Formulas to remember {#formulas-summary book=s-the-formulas-you-need}

$$Z = \frac{\bar x - \mu_0}{\sigma/\sqrt{n}}, \qquad \Lambda = \frac{P(\text{data} \mid \mu_1)}{P(\text{data} \mid \mu_0)}$$

| Rule at α = 0.05 | Reject when | Power at 104 in the example |
|---|---|---|
| One-sided | $Z > 1.645$ | 0.64 |
| Two-sided | $\lvert Z \rvert > 1.96$ | 0.52 |

Note:
Here is the cheat sheet. The z statistic, the likelihood ratio, and the two cut-offs. The power column reminds you of the worked example: same false alarms, 64 against 52.

### Which rule when? {#which-rule}

```mermaid
flowchart TD
  Q["Can the effect go only one way?"] -->|"Yes, known before the data"| O["One-sided test"]
  Q -->|"No, or unsure"| T["Two-sided test"]
  O --> P["Plan n for 80% power"]
  T --> P
```

Note:
A decision guide for work. If science or the business rules out one direction before you see data, use a one-sided test. If both directions matter, or you are unsure, use two-sided. Either way, plan the sample size for the power you need before you run anything.

### What comes next {#whats-next video=where-next book=s-stepping-up}

- The undergraduate tier proves the likelihood ratio rule is the most powerful possible
- All of today assumed a parameter you can slide up and down
- Next chapter: data that arrive as **counts in categories**

Note:
The undergraduate tier turns today's example into a proof. And everything today assumed a mean that slides smoothly. A great deal of real data arrives as counts in categories, such as survey answers or defect types, and that is where the next chapter picks up.
