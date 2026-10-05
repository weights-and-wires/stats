---
title: What statistics answers
subtitle: What can you learn about a whole population from a handful of it?
notes: |
  Welcome. Today's question sits under every survey, poll, and A/B test you have ever read: how can a small group tell you about a large one you never measure? By the end you will be able to say what a sample can claim, how far off it is likely to be, and when a big sample is still a bad one.
---

# Introduction

A question you meet at work every week, usually without naming it.

Note:
We start with a concrete question from a school, then name the general problem, then lay out the route through the session.

### The principal's question {#principals-question book=s-the-idea video=principal-question}

- A school has 1,200 students
- The principal asks: how many hours a week does the average student spend on sport?
- Option one: ask all 1,200, which takes weeks
- Option two: ask 50, which takes an afternoon

> [!QUESTION] Isn't asking only 50 cheating?
> No, provided you pick them the right way. This session is about what "the right way" means and what it buys you.

Note:
Put the scenario up and let the room react. Most people's instinct is that 50 out of 1,200 is too few to say anything. Hold that instinct; we will test it with numbers. The same trade-off shows up at work as a customer survey, a quality check on a batch, or a pilot before a roll-out. Next, the general version of the question.

### What statistics answers {#what-statistics-answers book=s-the-idea}

- A drug trial measures 80 patients
- What anyone cares about is the millions who might take it
- The 80 are the only evidence; the millions are the only target

> [!KEY]
> Statistics is the discipline of saying something defensible about a group you cannot see, using a group you can.

Note:
This is the chapter's framing. Stress that statistics is not a bag of averaging formulas; it is an argument about when a part licenses a claim about a whole, and how wrong that claim might be. You already know how to compute an average and a percentage. Everything in this session builds on those two skills and nothing more. Here is where we are heading.

### Roadmap {#roadmap}

The session climbs in four steps:

1. **Populations and samples:** the four words everything rests on
2. **Two ways to miss:** luck of the draw against a tilted method
3. **Measuring the error:** the standard error and a worked example
4. **Summary:** what to keep and where the next chapter goes

Note:
Walk through the four steps briefly. The first gives us vocabulary, the second gives the most important practical warning in the chapter, and the third gives the one formula you will use for the rest of the course. Let's start with the vocabulary.

# Populations and samples

Four words that conversation uses loosely and statistics uses precisely.

Note:
These four words come up in every chapter after this one, so it is worth getting them exactly right. Two describe groups; two describe numbers.

### Population and sample {#population-and-sample book=s-the-idea video=principal-question}

```mermaid
flowchart LR
  P["Population: all 1,200 students"] -->|draw 50| S["Sample: the 50 you ask"]
  S --> T["Statistic: their average"]
  T -->|a guess at| M["Parameter: the school average"]
```

- **Population:** the whole group you want to know about; fixed
- **Sample:** the part you measure; changes with every draw

Note:
The population is all 1,200 students, and it has one real average sitting there whether anyone measures it or not. The sample is the 50 you ask, and a different 50 gives different numbers. Follow the arrows: we compute something from the sample and use it as a guess about the population. The next slide names those two numbers.

### Parameter and statistic {#parameter-and-statistic book=s-the-idea video=parameter-and-statistic}

- **Parameter:** a number describing the population, such as the average over all 1,200; one value, unknown
- **Statistic:** a number computed from the sample, such as the average of your 50; known exactly, changes with the sample

> [!QUESTION] Why not measure everyone? Isn't a census always better?
> Not always. A census is slow and costly, and rushed measurement adds errors that never shrink. A careful sample of 2,000 can beat a sloppy count of a million.

Note:
Say the one-line summary of the whole subject: you use a statistic you know to say something about a parameter you do not. The census question comes up every time. India's census runs once a decade and asks a short list of questions; between censuses, detailed knowledge about jobs and spending comes from random sample surveys. Better-trained interviewers on a smaller sample often give better data. Next, what makes a sample trustworthy.

### A random sample {#random-sample book=s-the-idea video=random-sample}

- Draw 50 names from a hat holding all 1,200
- Every student has the same chance of being picked
- The draw is a chance mechanism you do not control

> [!QUESTION] Isn't stopping whoever walks past the gate random enough?
> No. That is haphazard, not random. You tend to stop people who look approachable and happen to be there at that hour.

Note:
Stress that random does not mean careless or haphazard. It means a deliberate chance mechanism: a lottery of names, random numbers, or a computer draw from a full list. Here is the surprising part: random selection makes your error predictable. You still don't know whether your 50 happen to be sporty, but you can work out how often a random 50 would land far from the truth. The next slide shows that with a population small enough to list every sample.

### Every possible sample, written out {#every-possible-sample book=d-every-possible-sample-written-out}

Four students play 2, 4, 6, and 8 hours, so $\mu = 5$. Draw two at random:

| Pair | $\bar x$ | Miss |
|---|---|---|
| 2, 4 | 3 | 2 |
| 2, 6 | 4 | 1 |
| 2, 8 | 5 | 0 |
| 4, 6 | 5 | 0 |
| 4, 8 | 6 | 1 |
| 6, 8 | 7 | 2 |

- The six means average to 5, exactly $\mu$
- A miss of 2 has chance $2/6 = 1/3$

Note:
This tiny example is the whole idea in miniature. No single sample is guaranteed to be right, but the method is right on average. And before drawing anything, you can say how likely a miss of 2 hours is: one in three. That is what "the error is predictable" means. You don't know which pair you'll get, but you know the full menu and how often each comes up. Let's picture it.

### The sample means pile up near the truth {#sample-means-chart book=d-every-possible-sample-written-out}

```mermaid
xychart-beta
  title "Sample means of the six equally likely pairs"
  x-axis "Sample mean x̄ (hours)" [3, 4, 5, 6, 7]
  y-axis "Probability" 0 --> 0.4
  bar [0.167, 0.167, 0.333, 0.167, 0.167]
```

- Individual values run from 2 to 8; sample means only from 3 to 7
- Averaging lets highs and lows cancel

Note:
The bars are the probabilities from the table: one in six for most means, one in three for the true value of 5. Point out that the averages are bunched more tightly than the individual students. That bunching is what the standard error will measure. For a school of 1,200 the list of samples is far too long to write out, so we need a formula that summarises it. Before the formula, though, we need to talk about the two ways an estimate goes wrong.

# Two ways to miss

Telling these two apart matters more than any formula in the chapter.

Note:
An estimate can miss the truth for two very different reasons. One shrinks with more data. The other does not, and it is the one that sinks real studies.

### Sampling error and bias {#sampling-error-and-bias book=s-the-idea video=two-errors}

```mermaid
flowchart TD
  M["Your estimate misses the truth"] --> A["Sampling error: luck of the draw"]
  M --> B["Bias: a tilted method"]
  A --> A2["Random, shrinks as n grows"]
  B --> B2["Systematic, does not shrink"]
```

Ask 50 students outside the sports field at 4 p.m. and your sample leans sporty. Asking 500 there does not help.

Note:
Sampling error is the ordinary luck of the draw: a random 50 never matches the school exactly, but the gap gets smaller as you ask more people. Bias is a tilt in how you chose the sample or took the measurement. Stress the last line: a bigger biased sample gives you a very precise estimate of the wrong number. Sampling error announces itself as noise; bias looks like a confident answer. The most famous example is a magazine poll from 1936.

### 2.4 million replies that got it wrong {#literary-digest book=d-a-third-worked-example-2-4-million-replies-that-got-it-wrong}

The 1936 US presidential election:

| Poll | Replies | Prediction | Result |
|---|---|---|---|
| *Literary Digest* | about 2.38 million | Landon about 57% | Landon about 37% |
| Gallup | about 50,000 | Roosevelt 55.7% | Roosevelt about 61% |

The *Digest*'s standard error was 0.03 points; its miss was 20 points.

> [!QUESTION] So does a bigger sample never help?
> It shrinks sampling error, not bias. This miss was over 600 standard errors.

Note:
The Digest mailed about 10 million ballots, drew heavily on telephone directories and car registrations, and got 2.38 million back. In 1936 owning a car or phone went with being better off, which went with voting Landon. People who mailed ballots back also leaned Landon. Historians still argue over which cause mattered more, but both are bias. Gallup missed too, by about 5 points, so the lesson is not that small is good. The standard error only measures luck. Next, how we measure that luck.

# Measuring the error

The formulas you need, then one worked example from start to finish.

Note:
Next we put symbols on the ideas. There are four formulas, and only the last one is new in spirit.

## The formulas

### Means and proportions {#means-and-proportions book=s-the-formulas-you-need video=formulas}

Write $N$ for the population size and $n$ for the sample size.

$$\mu = \frac{1}{N}\sum_{i=1}^{N} x_i \qquad \bar x = \frac{1}{n}\sum_{i=1}^{n} x_i$$

- $\mu$ is a parameter; $\bar x$ is a statistic that estimates it
- For yes-or-no answers, the sample proportion is $\hat p = x/n$, where $x$ counts the yes answers

Note:
The population mean and sample mean are the same recipe: add up and divide by the count. The difference is which group you add up. Capital N and Greek letters go with the population; small n and the bar go with the sample. For a yes-or-no question, the proportion of yes answers plays the role of the mean. The next formula answers the question everyone actually cares about: how far off is my average likely to be?

### The standard error {#standard-error book=s-the-formulas-you-need video=standard-error}

$$\operatorname{SE}(\bar x) = \frac{\sigma}{\sqrt{n}}$$

- $\sigma$ is the population standard deviation, a parameter
- $\operatorname{SE}$ measures how much $\bar x$ moves from sample to sample

> [!QUESTION] I don't know $\sigma$. What do I put in?
> The sample standard deviation $s$. It estimates $\sigma$, and the next level of this course shows why the swap works.

Note:
The standard error is the typical distance between a sample average and the truth, across all the samples you might have drawn. It is what the bunching in our four-student chart was showing. In practice sigma is unknown, so you use the spread of your own sample in its place. Stress the square root in the denominator. The next slide shows what it does.

### Precision grows with the square root {#square-root-law book=s-the-formulas-you-need video=standard-error}

```mermaid
xychart-beta
  title "Standard error when s = 2.8 hours"
  x-axis "Sample size n" [10, 25, 50, 100, 196, 400, 800]
  y-axis "SE in hours" 0 --> 1
  line [0.885, 0.56, 0.396, 0.28, 0.2, 0.14, 0.099]
```

Four times the sample gives half the error, not a quarter.

> [!QUESTION] Why do big polls stop at a few thousand people?
> Past that point each extra person buys very little precision.

Note:
Trace the curve: 50 students give about 0.4 hours, 196 give 0.2, and 800 give about 0.1. Each halving of the error costs four times the effort. That is why national surveys rarely go beyond a few thousand people. It is also why you should be suspicious of anyone who answers a bias problem by collecting more data. Let's run the school example through the formulas.

## A worked example

### Steps 1 and 2: mean and standard error {#worked-steps-1-2 book=s-a-worked-example video=worked-example}

You draw 50 students at random. Their hours sum to 310, and their standard deviation is $s = 2.8$ hours.

$$\bar x = \frac{310}{50} = 6.2 \text{ hours}$$

$$\operatorname{SE}(\bar x) \approx \frac{2.8}{\sqrt{50}} = \frac{2.8}{7.07} = 0.40 \text{ hours}$$

Note:
Step one is the sample mean: 310 over 50 is 6.2 hours. Step two estimates the standard error. We don't know sigma, so we put in the sample's 2.8 hours. The square root of 50 is about 7.07, which gives 0.40 hours. Pause on what these two numbers mean before computing anything else.

### Steps 3 and 4: read it, then plan {#worked-steps-3-4 book=s-a-worked-example video=halve-the-error}

- **Read it:** a typical sample of 50 lands about 0.4 hours from the truth
- "Near 6.2, give or take under an hour" is defensible; "exactly 6.2" is not
- **Plan:** for an error of 0.2, solve $2.8/\sqrt{n} = 0.2$, so $\sqrt{n} = 14$ and $n = 196$

> [!QUESTION] Is 0.4 the most I can be off?
> No. It is the typical distance. Larger misses happen, but they get rarer the larger they are.

Note:
Step three is the reading: the standard error is a typical distance, not a guarantee. Step four answers a planning question the principal might ask: how many students for half the error? The answer, 196, is four times 50, exactly as the square root predicts. The answer to give the principal is this: about 6.2 hours of sport a week, pinned down to within roughly half an hour by asking 50 students. Next, the mistakes that trip people up.

## Common mistakes

### Five mistakes to avoid {#common-mistakes book=s-common-mistakes video=mistakes}

- **Large is not good:** a self-selected 100,000 loses to a random 1,000
- **$s$ is not the SE:** $s/\sqrt{n}$ is the spread of averages
- **Statistic is not parameter:** write $\bar x = 6.2$, not $\mu = 6.2$
- **Define the population first**
- **Count the silent:** if 38 of 50 reply, your sample is 38

> [!QUESTION] Does a country need a bigger sample than a school?
> Barely. The SE contains $n$, not $N$.

Note:
Go through these quickly; each one is a real way that studies go wrong. Defining the population first means a sample from three schools cannot answer a question about this one. The last one is non-response, which is bias by another name, and it is what sank the Literary Digest. The country question surprises people. A spoonful of well-stirred soup tells you the saltiness whether the pot is one litre or a hundred: what matters is the stirring and the size of the spoon. The caveat is that the sample must be a small share of the population. That takes us to the summary.

# Summary

What to keep, and where the next chapter goes.

Note:
Four slides to close: the key ideas, the formulas, a quick decision guide, and a look ahead.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- The **population** is the group you care about; the **sample** is the part you measure
- A **statistic** you know, such as $\bar x$, estimates a **parameter** you don't, such as $\mu$
- A **random** sample makes sampling error predictable
- **Bias** comes from the method, and a bigger sample does not fix it

> [!KEY]
> A random sample trades certainty for predictable error.

Note:
Read the four bullets slowly. If the audience remembers only one thing, it should be the difference between sampling error and bias. Sampling error is the price of measuring a part, and the standard error tells you its size. Bias is a flaw in the method, and no formula from today detects it. Here are the formulas on one page.

### Formulas to remember {#formulas-to-remember book=s-the-formulas-you-need}

The following table collects the session's formulas:

| Quantity | Formula | Kind |
|---|---|---|
| Population mean | $\mu = \frac{1}{N}\sum x_i$ | Parameter |
| Sample mean | $\bar x = \frac{1}{n}\sum x_i$ | Statistic |
| Sample proportion | $\hat p = x/n$ | Statistic |
| Standard error | $\sigma/\sqrt{n}$, estimated by $s/\sqrt{n}$ | Spread of $\bar x$ |

Note:
This is the slide to photograph. The pattern is that Greek letters and capital N belong to the population, while hats, bars, and small n belong to the sample. The standard error is the only formula here that describes how wrong you might be, and it is the one the rest of the course leans on. Next, a quick way to diagnose a bad estimate.

### Noise or bias? {#noise-or-bias}

Ask these questions of any estimate you are handed:

```mermaid
flowchart TD
  Q1{"Was the sample drawn by a chance mechanism?"} -->|No| B["Expect bias; more data won't fix it"]
  Q1 -->|Yes| Q2{"Did most people respond?"}
  Q2 -->|No| B
  Q2 -->|Yes| S["Error is mostly luck; SE = s/√n sizes it"]
```

Note:
Use this as a checklist when a survey or dashboard number lands on your desk. First ask how the sample was chosen. Then ask who answered. Only when both answers are good does the standard error tell you the whole story about how far off the number might be. A reported margin of error covers sampling error only, never a bad list or missing replies. One last slide: where we go next.

### What's next {#whats-next book=s-stepping-up}

- A sample is useful once you compress it into a few numbers
- The next chapter, **Summarising one variable**, asks which numbers are worth keeping
- Averages, spreads, and what each one hides

Note:
Today we used the average and the standard deviation without asking whether they are the right summaries. The next chapter takes that question seriously: which few numbers capture a sample, and when do they mislead? Thank the room and open the floor for questions.
