---
title: Confidence intervals
subtitle: Reporting a guess together with how wrong it might be
notes: |
  Today's question is one you meet every time you put a number in a report: how do you say how far that number might be from the truth? By the end you'll be able to build a confidence interval for an average and for a percentage, and, more importantly, say what the 95% on it really means.
---

# Introduction

How do you report a guess together with how wrong it might be?

Note:
We start with a problem from working life, connect it to what you already know, and then lay out the road ahead.

### The courier's question {#courier-question book=s-the-idea video=point-estimate}

- A courier company wants the average delivery time across the city
- Timing every delivery would take months
- So it times a sample and averages that
- The average alone is half the story
- The other half: how far might it sit from the true average?

> [!KEY]
> A confidence interval is the tool that answers the second half.

Note:
Picture yourself as the operations manager. Someone hands you "38 minutes" and you have to plan staffing on it. The first thing you'd ask is how much to trust that figure. A confidence interval is the honest answer to that question, and this whole session builds it up from one sample of deliveries.

### What you already know {#already-know}

- A **point estimate** is one number from a sample: $\bar x$ or $\hat p$
- A different sample gives a different number
- Averages of $n$ values wobble less than single values
- The wobble of an average is its **standard error**, $\sigma/\sqrt n$

> [!QUESTION] Isn't the sample average already the best guess?
> Yes, as a single number. A confidence interval keeps that guess and adds how far it might be off.

Note:
The last few chapters gave you good single-number estimates and ways to compare them. What they don't give the person reading your report is any sense of how wrong the number might be. Keep the standard error in mind: it's the engine of everything that follows today.

### Roadmap {#roadmap}

The session runs in four steps.

```mermaid
flowchart LR
  A["The idea: what 95% means"] --> B["The formulas: mean, t, proportion"]
  B --> C["Worked example and mistakes"]
  C --> D["Summary: which formula when"]
```

Note:
First we pin down the idea and its meaning, because that's where most people go wrong. Then we collect the four formulas you'll use at work. Then we run the courier example end to end, including what happens with a smaller budget, and close that section with five common mistakes. We finish with a decision guide you can keep on your desk.

# The idea

From one number to a range, and what the confidence level promises.

Note:
This section is about meaning, not arithmetic. If you remember one thing from today, make it the meaning of 95% confidence, which we reach in the third slide of this section.

## From a point to a range

### One number hides the wobble {#point-estimate book=s-the-idea video=point-estimate}

- The courier times 49 deliveries: average 38 minutes
- That 38 is the best single guess at the true average
- Another 49 deliveries would give a different average
- On its own, 38 says nothing about how much to trust it

> [!QUESTION] Why not time every delivery?
> Cost and time. Sampling is the whole point; the interval is the price of honesty about it.

Note:
Stress that the sample average is a random quantity: it depends on which deliveries happened to be timed. That wobble is what we need to report, and the next slide shows how.

### Report a range, with a confidence level {#a-range book=s-the-idea video=a-range}

- Report a range around the estimate: about 36 to 40 minutes
- Attach a **confidence level**, such as 95%
- The level describes how the range was built
- A wide range: the data pinned the average down loosely
- A narrow range, at the same level: pinned down tightly

> [!TIP]
> Narrower usually means a bigger or less variable sample.

Note:
Two things travel together: the range and the level. The level is a statement about the recipe, not about this particular range, and we'll make that precise on the next slide. Width is information too: it tells the reader how much the data actually settled.

## What 95% means

### What 95% describes: the method {#coverage book=s-the-idea video=coverage}

Repeat the study many times. About 95% of the intervals catch the true average.

```demo
{ "id": "confidence-coverage", "caption": "Draw many samples, build an interval from each one, and watch how many actually cover the true average." }
```

Note:
Run the demo live if you can. Each horizontal line is one study: a fresh sample of deliveries and its interval. Most lines cross the true value; a few miss. In the long run about 95% catch it, and that long-run success rate is the whole meaning of 95% confidence.

### The reading that is wrong {#wrong-reading book=s-the-idea video=wrong-reading}

**Wrong:** "There is a 95% chance the true average lies between 36 and 40."

- The true average is fixed, not random
- Your interval contains it or misses it
- What was random: which interval you got

> [!QUESTION] So what can I say about my one interval?
> It came from a method that succeeds about 95% of the time. You trust it because you trust the method.

Note:
This is the most common mistake in reporting, made by analysts and journalists alike. Once you've computed 36 to 40, there's no chance left: the truth is inside or it isn't. A useful analogy is a free-throw shooter who scores 95% of the time; once the ball has left the hand, this shot either went in or it didn't.

# The formulas

Four formulas, all built on the standard error.

Note:
Next we turn the idea into arithmetic. Every formula in this section has the same shape: estimate, plus or minus a cut-off value times a standard error.

## The mean

### Where 1.96 comes from {#where-196 book=d-where-1-96-and-the-square-root-come-from}

Sample averages pile up in a bell around $\mu$, with spread $\sigma/\sqrt n$. 95% of the bell lies within 1.96 spreads of the centre.

```mermaid
xychart-beta
  title "Standard normal curve, 95% inside ±1.96"
  x-axis "z" ["-3", "-2.5", "-2", "-1.5", "-1", "-0.5", "0", "0.5", "1", "1.5", "2", "2.5", "3"]
  y-axis "density" 0 --> 0.45
  line [0.004, 0.018, 0.054, 0.130, 0.242, 0.352, 0.399, 0.352, 0.242, 0.130, 0.054, 0.018, 0.004]
```

Note:
If the average lands within 1.96 standard errors of the truth, then the truth is within 1.96 standard errors of the average: distance doesn't care which end you measure from. That flip is the entire trick. The interval catches the truth exactly when the sample average landed in the middle 95% of the bell.

### The interval for a mean {#mean-formula book=s-the-formulas-you-need video=mean-formula}

When $\sigma$ is known, or $n$ is large enough for $s$ to stand in:

$$\bar x \pm z_{\alpha/2}\frac{\sigma}{\sqrt n}$$

| Confidence level | $z_{\alpha/2}$ |
|---|---|
| 90% | 1.645 |
| 95% | 1.960 |
| 99% | 2.576 |

> [!QUESTION] Why not always use 99%?
> You can, but the interval gets wider. Only more data buys both more confidence and a narrower range.

Note:
Read the formula aloud: start at the sample mean, step out a number of standard errors each way. For 95%, alpha is 0.05 and the cut-off is 1.96, which leaves 2.5% in each tail. Higher confidence means a bigger cut-off and a wider interval; there's no free lunch.

## Small samples and proportions

### When σ is unknown and n is small: use t {#t-formula book=s-the-formulas-you-need video=small-sample}

$$\bar x \pm t_{n-1,\alpha/2}\frac{s}{\sqrt n}$$

```mermaid
xychart-beta
  title "95% cut-off: t shrinks towards z = 1.96"
  x-axis "sample size n" ["5", "10", "30", "100"]
  y-axis "cut-off value" 0 --> 3
  bar [2.776, 2.262, 2.045, 1.984]
```

Note:
When you estimate sigma with s from a small sample, s itself might come out too small by luck. The t-distribution has heavier tails to allow for that, so its cut-off is bigger than 1.96. The chart shows the gap closing: by 100 observations, 1.984 is close enough to 1.96 that the difference stops mattering.

### The interval for a proportion {#proportion book=s-the-formulas-you-need video=proportion}

$$\hat p \pm z_{\alpha/2}\sqrt{\frac{\hat p(1-\hat p)}{n}}$$

**Example.** 120 of 200 voters support a policy.

- $\hat p = 120/200 = 0.6$
- Standard error: $\sqrt{0.6 \times 0.4/200} \approx 0.035$
- Margin: $1.96 \times 0.035 \approx 0.068$
- Interval: about 0.53 to 0.67

> [!QUESTION] How do I use this at work?
> Survey results, conversion rates, defect rates: any "percentage of yes" from a random sample.

Note:
Same shape again: estimate plus or minus cut-off times standard error. The only change is the standard error, which for a proportion comes from p hat times one minus p hat. So you'd report that between roughly 53% and 67% of voters support the policy, with 95% confidence in the method.

# A worked example

The courier company, end to end.

Note:
Let's put everything together on the courier data, then stretch it two ways: a tighter target and a smaller budget.

## Forty-nine deliveries

### Steps 1 to 3: build the interval {#worked-example book=s-a-worked-example video=worked-example}

Data: $n = 49$, $\bar x = 38$ minutes, $s = 7$ minutes.

**Step 1. Standard error.** $s/\sqrt n = 7/\sqrt{49} = 7/7 = 1$ minute.

**Step 2. The 95% interval.**

$$38 \pm 1.96 \times 1 = 38 \pm 1.96$$

**Step 3. The range.** From 36.04 to 39.96 minutes.

Note:
Forty-nine is large enough to let s stand in for sigma, so we use z. The numbers were chosen so the standard error comes out to exactly one minute, which makes the arithmetic transparent. The margin of error is 1.96 minutes either side of 38.

### Reading the result {#reading-result book=s-a-worked-example}

**What the company can report:** average delivery time is estimated at 38 minutes, roughly 36.0 to 40.0, from a method that captures the true average in about 95% of repeated samples.

> [!QUESTION] Do 95% of deliveries take between 36 and 40 minutes?
> No. The interval is about the *average*. Single deliveries vary with spread about 7 minutes, so many fall outside it.

Note:
Practise saying the report sentence; it's the one you'd put in an email. The question on screen is a very common slip: the interval is for the average, not for individual deliveries. Individual deliveries are spread out with a standard deviation of 7 minutes, far wider than this range.

## Changing the budget

### Step 4: halving the margin takes four times the data {#sample-size book=s-the-formulas-you-need video=sample-size}

$$n = \left(\frac{z_{\alpha/2}\,\sigma}{E}\right)^2 = \left(\frac{1.96 \times 7}{0.5}\right)^2 \approx 753$$

```mermaid
xychart-beta
  title "z margin (1.96 × 7/√n) shrinks with √n"
  x-axis "sample size n" ["10", "25", "49", "100", "200", "400", "753"]
  y-axis "margin, minutes" 0 --> 5
  line [4.34, 2.74, 1.96, 1.37, 0.97, 0.69, 0.50]
```

Note:
Suppose the company wants a margin of half a minute instead of 1.96. Rearranging the formula gives about 753 deliveries. That's a margin cut by about four, for about sixteen times the sample. The chart uses the z cut-off throughout; at ten deliveries the honest t margin is bigger still, as the next slide shows. The square-root law is the most useful planning fact here: precision is expensive.

### Step 5: only ten deliveries {#small-sample book=s-a-worked-example video=small-sample}

Same $s = 7$, but $n = 10$ and $\sigma$ unknown, so use $t_{9,\,0.025} = 2.262$.

$$2.262 \times \frac{7}{\sqrt{10}} \approx 2.262 \times 2.214 \approx 5.0 \text{ minutes}$$

- Interval: roughly 33.0 to 43.0 minutes
- Much wider than 36.0 to 40.0 from 49 deliveries

> [!QUESTION] What if I used 1.96 here anyway?
> The interval looks tighter, but it would catch the truth less often than the 95% it claims.

Note:
With nine degrees of freedom, the t cut-off is 2.262 instead of 1.96. Combined with the bigger standard error from only ten deliveries, the margin balloons to about five minutes. Ten deliveries pin the average down far less precisely than forty-nine, and the interval says so honestly.

## Common mistakes

### Three mistakes about meaning and method {#mistakes book=s-common-mistakes video=mistakes}

- **"95% chance for this interval."** The 95% describes how often the method succeeds
- **Using $z$ with a small sample and unknown $\sigma$.** Use $t_{n-1,\alpha/2}$, which is wider
- **Mixing up $s$ and $s/\sqrt n$.** $s$ is the spread of single deliveries; $s/\sqrt n$ is the spread of the average

Note:
These three come up in every class and in plenty of published reports. The third is subtle: the standard deviation describes individual deliveries, while the standard error describes how much the average would change from sample to sample. The standard error is always the smaller of the two.

### Two mistakes about trusting the sample {#mistakes-sample book=s-common-mistakes}

- **"Narrower means a better sample."** It usually means only bigger or less variable
- **"The interval fixes a biased sample."** It covers only the luck of the draw

> [!WARNING]
> If the company timed only quiet afternoons, no interval width repairs that.

> [!QUESTION] So what does the interval guard against?
> Random sampling error only. Bias from how you collected the data needs fixing at collection time.

Note:
The last two mistakes are about what an interval cannot do. A narrow interval from a badly drawn sample is confidently wrong. Always ask how the sample was collected before you look at the width.

# Summary

Note:
Let's pull the session together into three slides: the ideas, the decision guide, and where this leads.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- A point estimate hides how far it might be from the truth
- A confidence interval: estimate ± cut-off × standard error
- 95% describes the method, not one interval
- Small sample, unknown $\sigma$: use $t$ with $n-1$ degrees of freedom
- Halving the margin needs four times the sample
- No interval repairs a biased sample

Note:
If you keep only one line, keep the third: the 95% belongs to the method. Everything else is arithmetic you can look up. The square-root law is the one to remember for planning budgets.

### Which formula when {#which-formula}

Pick the interval by what you are estimating and what you know.

```mermaid
flowchart TD
  A{"Mean or proportion?"} -->|Proportion| P["p̂ ± z √(p̂(1−p̂)/n)"]
  A -->|Mean| B{"σ known, or n large?"}
  B -->|Yes| Z["x̄ ± z σ/√n"]
  B -->|"No: small n, σ unknown"| T["x̄ ± t s/√n"]
```

Note:
This is the desk reference. First ask whether you're estimating an average or a percentage. For an average, ask whether you know sigma or have a large sample; if not, switch to t. Every branch ends in the same shape: estimate, plus or minus cut-off times standard error.

### What's next {#whats-next book=s-stepping-up}

- The awkward part of a confidence statement: the parameter is held fixed
- The interval is the random object, which feels the wrong way round
- The next chapter gives the parameter itself a distribution
- That yields a direct probability for the parameter, given the data

> [!QUESTION] Is there a way to say "95% chance the average is in here"?
> Yes, with a different framework and an extra ingredient. That's the next chapter.

Note:
Many of you will have felt uneasy that we can't say "95% chance the truth is inside". That unease is reasonable. The next chapter, the Bayesian account, treats the parameter as uncertain and gives exactly that kind of statement, at the cost of a prior belief.
