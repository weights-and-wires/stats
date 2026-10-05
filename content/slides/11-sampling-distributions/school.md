---
title: Sampling distributions
subtitle: How much an average moves from one sample to the next
notes: |
  Today's question sounds abstract but sits under every report you have ever read: if a number comes from random data, how much would it change if you collected the data again? By the end you will be able to put a probability on an average, and you will know which of four distributions to reach for and when.
---

# Introduction

A number computed from a sample is itself random. This section sets up the question and the plan.

Note:
We start with a factory floor, because it makes the abstract question concrete. Then we connect it to what you already know and lay out the route for the session.

### The tea factory {#tea-factory book=s-the-idea video=factory}

- A machine fills tea bags marked 500 g
- One bag's weight is normal, centred on 500 g
- Each hour an inspector weighs 25 bags and averages them
- The average bounces: 499.8 g one hour, 500.6 g the next

> [!KEY]
> The bounce in the average follows a pattern you can describe exactly.

Note:
Picture any process where you check a sample rather than everything: a call centre timing a handful of calls, a lab testing a few units from a batch. The inspector's average changes every hour even though the machine has not changed. The whole session is about that bounce. If we can describe it, we can tell an ordinary bounce from a warning sign. Keep this factory in mind; every example today comes back to it.

### The question, and what you already know {#the-question book=s-the-idea}

**The question.** If a statistic is computed from random data, what is the statistic's own distribution?

- Last chapter: a statistic, such as $\bar X$, is a function of random variables
- So $\bar X$ is a random variable too
- It has a distribution; today we find its shape

> [!QUESTION] Why should a manager care about the distribution of an average?
> Every decision based on an average needs to know how far it could wander by chance.

Note:
The previous chapter, on several variables at once, told us that a statistic is a function of many random variables, so it must have a distribution. It said nothing about what that distribution looks like. Today we fill that gap. Stress the manager question: a dashboard number without its typical wobble invites people to react to noise. That is the practical payoff of everything that follows.

### The route for today {#roadmap}

```mermaid
flowchart LR
  A["One sample vs every sample"] --> B["Centre and spread of x̄"]
  B --> C["Putting a probability on x̄"]
  C --> D["σ unknown: the t-distribution"]
  D --> E["Spread: chi-square and F"]
  E --> F["Summary"]
```

Note:
Here is the plan. First we build the idea of a sampling distribution, partly by hand. Then we find its centre and spread and use them to put a probability on an average. After that we deal with the realistic case where the true spread is unknown, which brings in the t-distribution, and we meet the chi-square and F distributions for questions about spread. We finish with a summary and a guide to which tool fits which question.

# The idea of a sampling distribution

The average of a sample has a distribution of its own, with a known centre and a known spread.

Note:
This section builds the central idea. We imagine every possible sample, build one sampling distribution completely by hand, and then read off the two facts that make sampling work.

## Every possible sample

### One sample, or every sample? {#every-sample book=s-the-idea video=every-sample}

- The inspector draws one sample of 25 bags
- Imagine every sample of 25 the factory could produce
- Work out $\bar X$ for each one
- That population of averages has its own distribution

> [!KEY]
> The **sampling distribution** of $\bar X$ is the distribution of $\bar X$ across every sample you could have drawn.

Note:
This is the definition to get right. We never see the sampling distribution directly, because we only ever draw one sample. It is still a fact about the averaging process, in the same way a coin's probability of heads is a fact even if you toss it once. Make sure the audience separates the one average they hold from the whole collection of averages they could have got. Next, we make this concrete with a population small enough to list every sample.

### Building one by hand {#by-hand book=d-building-a-sampling-distribution-by-hand}

Four houses with 0, 1, 2, and 5 children; $\mu = 2$, $\sigma^2 = 3.5$. Draw $n = 2$ with replacement: 16 equally likely samples.

```mermaid
xychart-beta
  title "Sampling distribution of x̄, n = 2"
  x-axis "value of x̄" [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 5]
  y-axis "number of samples" 0 --> 4
  bar [1, 2, 3, 2, 1, 2, 2, 2, 1]
```

Note:
This lane of four houses is the whole population. A survey worker picks a house, notes the number, puts it back, and picks again, so the two picks are independent. There are four times four, sixteen, ordered samples. Each bar counts how many of them give that sample mean. This bar chart is the sampling distribution, complete, with nothing left out. Divide each count by sixteen to get probabilities. On the next slide we check the two facts against it.

### Checking the two facts on the lane {#check-facts book=d-building-a-sampling-distribution-by-hand}

- Mean of the 16 sample means: $32/16 = 2$, equal to $\mu$
- Variance of the 16 sample means: $28/16 = 1.75$
- Formula: $\sigma^2/n = 3.5/2 = 1.75$, an exact match

> [!QUESTION] The population is lopsided. Do the facts still hold?
> Yes. The centre and spread formulas need only independent random draws. The normal shape is the part that needs a normal population.

Note:
Walk through the arithmetic slowly; the audience can verify it themselves. The mean of all sixteen sample means lands exactly on two. The variance lands exactly on 1.75, which is sigma squared over n. Point back at the chart: the shape is still lopsided, with the single sample of five and five alone at the right. So centre and spread follow the formulas for any population, while the normal shape is a separate matter that needs a normal population. That distinction comes back at the end of the session.

## Centre and spread

### Fact one: same centre. Fact two: narrower {#two-facts book=s-the-idea video=centre-and-spread}

```mermaid
xychart-beta
  title "One bag vs average of 25 bags"
  x-axis "weight in g" [494, 495, 496, 497, 498, 499, 500, 501, 502, 503, 504, 505, 506]
  y-axis "density" 0 --> 0.45
  line [0.039, 0.048, 0.058, 0.067, 0.074, 0.078, 0.080, 0.078, 0.074, 0.067, 0.058, 0.048, 0.039]
  line [0.000, 0.000, 0.000, 0.004, 0.054, 0.242, 0.399, 0.242, 0.054, 0.004, 0.000, 0.000, 0.000]
```

Flat curve: one bag, $\sigma = 5$. Tall curve: average of 25, spread $1$.

Note:
Back to tea, with sigma equal to five grams. Two facts hold when the bag weights are normal. First, the average is centred exactly where a single bag is centred, on five hundred grams; averaging does not move the centre. Second, the average is far narrower, by a factor of root n, here root twenty-five, which is five. A single bag at 508 grams is unremarkable. An average of 25 bags at 508 grams would be alarming. That narrowing is why we trust an average more than any one reading.

### See it happen {#demo-clt book=s-the-idea}

```demo
{ "id": "clt-sampler", "caption": "Draw repeated samples and watch the sampling distribution of the mean settle in narrower than the population itself." }
```

> [!QUESTION] What if the bag weights are not normal?
> The centre and spread facts still hold. The exact normal shape does not; the next chapter deals with that.

Note:
Run the demo live if you can. Draw samples, and watch the histogram of sample means build up. Point out that it sits on the same centre as the population and is visibly narrower. Then increase the sample size and watch it narrow further. Someone will ask about non-normal populations; the honest answer is that today's exact results assume normal data, and the reason things still work for other data is the subject of the next chapter.

### Why root n, and not n? {#why-root-n book=d-why-the-spread-shrinks-by-the-square-root-of-n video=bigger-samples}

- Variances of independent readings add: the total has variance $n\sigma^2$
- So the total's spread is $\sigma\sqrt{n}$; highs and lows partly cancel
- Divide the total by $n$:

$$\operatorname{SE}(\bar X) = \frac{\sigma\sqrt{n}}{n} = \frac{\sigma}{\sqrt{n}}$$

> [!QUESTION] If I double my sample, do I halve my error?
> No. Halving the standard error needs four times the data. A poll of 1000 has a standard error near 1.6 points; 0.8 points needs about 4000.

Note:
A natural first guess is that averaging n readings cuts the error by n. It cuts it only by root n. The reason is cancellation: independent errors partly cancel, but not perfectly. If every error pointed the same way, averaging would not help at all. Stress the budget consequence, because professionals feel it: precision gets expensive fast. That is why real surveys stop at the sample sizes they do. Next, we turn these facts into probabilities.

# Putting a probability on an average

The centre and the standard error let you standardise $\bar X$ and read probabilities from the normal table.

Note:
We put the two facts to work. This section gives the formulas, works the tea example end to end, and shows how a factory uses the same idea every hour.

## The formulas

### Centre, standard error, and Z {#formulas book=s-the-formulas-you-need video=standardise}

The centre of the sampling distribution is $\mathbb{E}[\bar X] = \mu$. Its standard deviation is the **standard error**:

$$\operatorname{SE}(\bar X) = \frac{\sigma}{\sqrt{n}}$$

For a normal population, $\bar X$ is normal, so standardise it:

$$Z = \frac{\bar X - \mu}{\sigma/\sqrt{n}} \sim N(0,1)$$

Note:
These are the formulas to carry out of the room. The standard error is the standard deviation of the sampling distribution, not of the data. Because the average is itself normal when the population is normal, we standardise it the way we would standardise a single reading: subtract the centre and divide by the spread. The only change is that the spread is sigma over root n, not sigma. That one change is where most mistakes happen, so we will flag it again shortly.

## A worked example

### Will the average of 25 bags exceed 502 g? {#worked-example book=s-a-worked-example video=worked-example}

With $\mu = 500$ g, $\sigma = 5$ g, $n = 25$:

$$\operatorname{SE}(\bar X) = \frac{5}{\sqrt{25}} = 1 \text{ g}, \qquad Z = \frac{502 - 500}{1} = 2$$

- From the normal table, $P(Z > 2) \approx 0.0228$
- About 2.3% of samples of 25 average above 502 g

> [!QUESTION] Is 2.3% a reason to stop the machine?
> Not on its own. It is unusual enough to justify a second look at the machine.

Note:
Step one: the standard error is five over root twenty-five, one gram. Step two: 502 grams is two standard errors above the centre, so Z equals two. Step three: the table gives about 0.0228. Step four, the interpretation: if the machine is running to specification, only about 2.3 percent of samples would average this high. Such a sample is not impossible, so we would check the machine rather than shut it down. The next slide shows how factories formalise exactly this judgement.

### The same idea on the factory floor {#control-chart book=d-more-worked-examples-including-a-factory-control-chart}

Five packets an hour: $\operatorname{SE} = 5/\sqrt{5} \approx 2.236$ g. Limits at three standard errors:

$$500 \pm 3 \times 2.236 = 493.29 \text{ g to } 506.71 \text{ g}$$

- Machine fine: a false alarm about once in 370 samples
- Mean drifts to 504 g: each sample crosses the limit with probability about 0.113

> [!QUESTION] Why not draw the limits at 500 ± 3 × 5?
> Those limits use one packet's spread. They would almost never alarm, even for a machine gone badly wrong.

Note:
This is a Shewhart control chart, the sampling distribution put to daily use. Each hour a worker plots the average of five packets against two limits set three standard errors from the target. When the machine is fine, an average lands outside with probability about 0.0027, roughly one false alarm in 370 samples. If the mean drifts to 504 grams, each hourly sample catches it with probability about 0.113, so the chart flags the drift in about nine hours on average. The limits use sigma over root n, which is the whole point.

# Beyond the mean

When $\sigma$ is unknown, or the question is about spread, three more distributions take over.

Note:
So far we assumed we knew sigma. In practice we rarely do. This section shows what changes when sigma is estimated, and introduces the distributions for questions about spread.

## When σ is unknown

### Replace σ by S, and Z becomes T {#t-statistic book=s-the-formulas-you-need video=unknown-sigma}

$$T = \frac{\bar X - \mu}{S/\sqrt{n}} \sim t_{n-1}$$

- $S$ is the sample standard deviation, an estimate with its own error
- $n - 1$ is the **degrees of freedom**
- Three numbers with mean 6: if two are 4 and 7, the third must be 7

> [!QUESTION] Why n − 1 and not n?
> Computing $S$ around $\bar X$ uses up one piece of information. Only $n - 1$ deviations are free to vary.

Note:
With sigma unknown we put the sample standard deviation S in its place, and the statistic is called T. It follows a t-distribution with n minus one degrees of freedom. The three-number example makes the idea tangible: once the mean is fixed, the last deviation is forced, so only n minus one are free. Computing S from the same sample that gave x bar spends one of those pieces of information. Using n instead of n minus one shifts every probability you read off a table.

### The t-curve has heavier tails {#t-tails book=d-degrees-of-freedom-and-the-wider-t-curve}

```mermaid
xychart-beta
  title "Normal vs t with 2 df"
  x-axis "value" [-4, -3, -2, -1, 0, 1, 2, 3, 4]
  y-axis "density" 0 --> 0.45
  line [0.000, 0.004, 0.054, 0.242, 0.399, 0.242, 0.054, 0.004, 0.000]
  line [0.013, 0.027, 0.068, 0.192, 0.354, 0.192, 0.068, 0.027, 0.013]
```

Upper 2.5% point: 4.303 at 2 df, 2.262 at 9, 2.042 at 30, 1.960 for the normal.

Note:
The taller, narrower curve is the standard normal; the flatter one with fatter tails is t with two degrees of freedom. Because S is itself a guess, T wanders further than Z, and the t-curve builds that in. With nine degrees of freedom, from a sample of ten, you must go 2.262 standard errors out to reach the same tail area that 1.96 gives for the normal. By thirty degrees of freedom the two are close, because S has become a steady estimate of sigma.

### Questions about spread: chi-square and F {#spread book=s-the-idea video=spread}

Not every question is about a mean. Two more distributions handle spread:

- **Chi-square:** how the sample variance $S^2$ behaves next to the true $\sigma^2$, once scaled
- **F:** the ratio of two sample variances, for comparing two groups
- Both assume normal data, like the $t$-distribution

> [!QUESTION] Is my machine more variable than its 5 g specification?
> That is a question about spread, so it uses the chi-square distribution, built from $S^2$ and $\sigma^2$.

Note:
The chi-square distribution describes how the sample variance behaves relative to the population variance, once scaled correctly. Reach for it when the question is whether output is more variable than a specification allows. The F-distribution compares two variances, so use it when the question is whether two production lines are equally variable. Today we only name these two; the undergraduate tier shows where they come from.

### Five common traps {#mistakes book=s-common-mistakes video=mistakes}

- Using one bag's $\sigma = 5$ g as the average's spread; it is $1$ g for $n = 25$
- Assuming $\bar X$ is exactly normal whatever the population looks like
- Using $Z$ when only $S$ is known; use $T$
- Believing a bigger sample moves the centre; it only narrows the spread
- Mixing up $n$ and $n - 1$ degrees of freedom

> [!WARNING]
> Standard deviation describes individuals. Standard error describes averages.

Note:
These five come up again and again, so read them as a checklist. The first is the most costly: confusing the spread of one item with the spread of an average makes ordinary results look shocking. The second matters because the exact normal shape needs a normal population. The third and fifth are about the t-distribution. The fourth is a misunderstanding about what more data buys: precision around mu, never a different mu. With those traps flagged, we can summarise.

# Summary

The key results, the formulas, a guide to choosing a distribution, and where the course goes next.

Note:
Let us pull the session together in four slides: the ideas, the formulas, the decision guide, and the bridge to the next chapter.

### Key ideas {#key-ideas book=s-stepping-up video=where-next}

- A statistic such as $\bar X$ has its own distribution: the sampling distribution
- It is centred on $\mu$, the same centre as one observation
- Its spread, the standard error, is $\sigma/\sqrt{n}$
- For a normal population, $\bar X$ is exactly normal
- Unknown $\sigma$ brings in $t$; questions about spread bring in chi-square and F

Note:
If the audience remembers one picture, make it the two curves on the tea slide: same centre, much narrower. Everything else follows from it. The standard error is the honest measure of how far an average wanders by chance. The exact normal shape relies on normal data. And three more distributions handle the cases where sigma is estimated or the question is about spread.

### Formulas to remember {#formulas-to-remember book=s-the-formulas-you-need}

| Quantity | Formula |
|---|---|
| Centre of $\bar X$ | $\mathbb{E}[\bar X] = \mu$ |
| Standard error | $\sigma/\sqrt{n}$ |
| $\sigma$ known | $Z = (\bar X - \mu)/(\sigma/\sqrt{n}) \sim N(0,1)$ |
| $\sigma$ unknown | $T = (\bar X - \mu)/(S/\sqrt{n}) \sim t_{n-1}$ |

> [!TIP]
> To halve the standard error, multiply the sample size by four.

Note:
Here are the four formulas on one slide. The first two hold for any population with independent draws. The Z and T statements need a normal population. The tip is the one people use most at work when planning a study: precision scales with the square root of the sample size, so halving the error costs four times the data.

### Which distribution when {#which-when}

```mermaid
flowchart LR
  A["Question about a mean?"] -->|yes| B["Is σ known?"]
  B -->|yes| Z["Normal, Z"]
  B -->|no| T["t with n − 1 df"]
  A -->|no| C["One spread or two?"]
  C -->|one| X["Chi-square"]
  C -->|two| F["F"]
```

Note:
This decision guide is worth photographing. Start by asking whether the question is about a mean or about spread. For a mean, the only further question is whether sigma is known: if yes, use Z with the normal; if not, use T with n minus one degrees of freedom. For spread, one sample against a specification uses chi-square, and two samples compared with each other use F.

### What comes next {#whats-next book=s-stepping-up}

- Every exact result today assumed a **normal population**
- Real data are often skewed: waiting times, incomes, claim sizes
- So why do these tools still work so often?
- Next chapter, **Large samples**: a theorem about large samples explains it

> [!QUESTION] Can I use all this on my skewed business data today?
> The centre and standard error, yes. The exact shapes rely on normal data; the next chapter explains when they still hold approximately.

Note:
Close with the open question. Everything exact today leaned on normal data. Most business data are not normal, yet these tools are used everywhere. The reason they survive is a theorem about large samples, which is the subject of the next chapter. Invite questions, and if time allows, rerun the demo with a skewed population as a preview.
