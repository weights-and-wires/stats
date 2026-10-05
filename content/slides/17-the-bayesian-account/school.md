---
title: The Bayesian account
subtitle: What changes when the parameter itself has a distribution?
notes: |
  Today we learn how to update a belief with data, and how to say exactly how much the data should change your mind. We'll do it with one coin, three candidate values, and arithmetic you can check on a calculator.
---

# Introduction

From "the procedure works 95% of the time" to "given this data, here is what I believe".

Note:
This section sets up the problem. We'll start from a sentence people at work want to say, see why the last chapter couldn't give it to them, and lay out the route for the session.

### The sentence your manager wants {#hook}

- A trial reports a 95% confidence interval for a treatment effect
- Your manager asks: "So there's a 95% chance the effect is in this range?"
- Strictly, no: the 95% describes the method
- This chapter gives you a way to make that sentence true

> [!QUESTION] Why can't a confidence interval say that?
> The true value is fixed. This interval either holds it or doesn't.

Note:
Open with a moment everyone in the room has lived through. Someone reads an interval and wants a plain probability about the unknown, and the honest frequentist answer is an awkward "not quite". Stress that the frequentist method isn't wrong; it answers a different question. The Bayesian approach answers the question the manager asked, and the price is that you must state what you believed before the data. Next, what you already know that makes this easy.

### What you already know {#already-know}

- **Bayes' theorem for events:** a base rate plus a test result gives a diagnosis
- **Confidence intervals:** 95% describes how often the procedure catches the truth
- **The binomial count:** the chance of $x$ heads in $n$ tosses

> [!KEY]
> The one extra step: treat the unknown quantity itself as something you hold beliefs about, and apply Bayes' theorem to it.

Note:
Remind the audience they have every tool they need. Bayes' theorem is the same rule they used for medical tests in the probability chapters. The confidence-interval chapter showed what a frequentist 95% means. The binomial formula gives the likelihood. The only fresh idea is what we apply Bayes' theorem to: the coin's bias rather than an event. Then show the roadmap.

### The question and the road ahead {#roadmap}

**What changes when the parameter itself has a distribution?**

```mermaid
flowchart LR
  A["Prior, likelihood, posterior"] --> B["The update, step by step"]
  B --> C["Reading the posterior"]
  C --> D["Summary"]
```

Note:
Here is the chapter's question and the route. First we name the three parts every Bayesian problem has. Then we run one full update by hand on a coin. Then we learn to read the answer: a best guess, a range, and the mistakes people make. We finish with the formulas to keep and what comes next.

# Prior, likelihood, posterior

Three named parts, and naming them is most of the work.

Note:
This section introduces the vocabulary. Once the audience can say prior, likelihood, and posterior and point at each one in a problem, the arithmetic that follows is short.

### A coin you're unsure about {#coin video=coin book=s-the-idea}

- Someone hands you a coin and says "be careful with this one"
- Before tossing, you think it's probably fair, but you aren't sure
- You toss it 10 times and get **8 heads**
- The unknown: $\theta$, the true probability of heads

How much should 8 heads out of 10 change your belief about $\theta$?

Note:
Tell the story slowly, because the whole session uses it. The coin might be bent, and you have a belief before you see a single toss. Then the data arrive: eight heads in ten. Ask the room what they would then believe about the bias. Most people will say "more than a half", and some will say 0.8. The rest of the session makes that gut feeling precise. Next, the three parts.

### Three parts of every Bayesian question {#three-parts video=three-parts book=s-the-idea}

```mermaid
flowchart LR
  P["Prior: belief before data"] --> M["Multiply and rescale"]
  L["Likelihood: how probable the data is under each θ"] --> M
  M --> Q["Posterior: belief after data"]
```

> [!QUESTION] Isn't the prior a subjective guess?
> Sometimes it's judgement, sometimes a measured base rate. Either way you state it openly, so others can check it or try their own.

Note:
Point at each box. The prior is what you believe about theta before the data. The likelihood asks, for each possible theta, how probable the data you saw would be. The posterior combines the two. Expect the objection about subjectivity early, and answer it head on: the prior is written down, so it can be criticised, and with enough data it stops mattering. Next, we make the prior concrete.

### Start with a handful of candidates {#candidates video=candidates book=s-the-idea}

Allow only three values for the bias, and give each a prior probability.

```mermaid
xychart-beta
  title "Prior belief about the coin's bias"
  x-axis "Candidate θ" [0.3, 0.5, 0.7]
  y-axis "Prior probability" 0 --> 0.6
  bar [0.25, 0.5, 0.25]
```

The three priors add to 100%: one candidate must be the truth.

Note:
Real biases can be any value between zero and one, but a short list turns the idea into a table you can check by hand. We say "probably fair" by putting half the belief on 0.5 and a quarter on each neighbour. Stress that the bars sum to one, because the model says one of these three is the truth. The undergraduate tier replaces this list with a smooth curve. Next, the formula that updates these bars.

# The update, step by step

One formula, then four steps of arithmetic.

Note:
This section runs the update. We write Bayes' theorem for a list of candidates, then work the coin example in four steps, and finish with a picture that explains why the formula has the shape it has.

## The formula

### Bayes' theorem for a list of candidates {#bayes-list video=bayes-for-a-list book=s-the-formulas-you-need}

$$P(\theta_i \mid \text{data}) = \frac{P(\text{data} \mid \theta_i)\, P(\theta_i)}{\sum_j P(\text{data} \mid \theta_j)\, P(\theta_j)}$$

For $x$ heads in $n$ tosses, the likelihood is the binomial probability:

$$P(\text{data} \mid \theta) = \binom{n}{x}\theta^x(1-\theta)^{n-x}$$

- Top: likelihood times prior, for one candidate
- Bottom: the same product added over every candidate

Note:
Read the top line aloud: likelihood times prior. The bottom line is the same product summed over all candidates, and its only job is to rescale so the posterior adds to one. The second formula is the binomial probability the audience already knows; it supplies the likelihood for each candidate theta. Next, we put numbers in.

## The worked example

### Step 1: how well does each candidate explain 8 heads? {#step-likelihood video=likelihood book=s-a-worked-example}

With $n = 10$, $x = 8$: $P(\text{data}\mid\theta) = 45\,\theta^8(1-\theta)^2$.

```mermaid
xychart-beta
  title "Likelihood of 8 heads in 10"
  x-axis "Candidate θ" [0.3, 0.5, 0.7]
  y-axis "P(data given θ)" 0 --> 0.25
  bar [0.00145, 0.04395, 0.23347]
```

> [!WARNING]
> A likelihood isn't the posterior: $P(\text{data}\mid 0.7) \approx 0.23$ is not the chance the bias is 0.7.

Note:
Compute the likelihood for each candidate. Under a bias of 0.3, eight heads is almost unthinkable, about 0.0015. Under a fair coin it's about 0.044. Under 0.7 it's about 0.233, five times larger than the fair coin. Stress that these three numbers don't add to one, and they don't need to: they're probabilities of the data, not of theta. Next, we combine them with the prior.

### Steps 2 and 3: multiply, then rescale {#step-update video=update book=s-a-worked-example}

| $\theta$ | Prior | Likelihood | Prior × likelihood | Posterior |
|---|---|---|---|---|
| 0.3 | 0.25 | 0.00145 | 0.000362 | 0.4% |
| 0.5 | 0.50 | 0.04395 | 0.02197 | 27.2% |
| 0.7 | 0.25 | 0.23347 | 0.05837 | 72.3% |
| Total | 1 | | 0.08070 | 100% |

Each posterior is its product divided by the total, 0.08070.

Note:
Walk across one row at a time. Multiply the prior by the likelihood, add the products to get 0.0807, then divide each product by that total. The candidate 0.7 started with only a quarter of the belief and ends with almost three quarters. The fair coin keeps about 27 percent, and 0.3 is all but ruled out. Next, the same result as a picture.

### Before and after, side by side {#before-after book=s-a-worked-example}

Bars show the posterior; the line shows the prior.

```mermaid
xychart-beta
  title "Prior and posterior for the coin's bias"
  x-axis "Candidate θ" [0.3, 0.5, 0.7]
  y-axis "Probability" 0 --> 0.8
  bar [0.004, 0.272, 0.723]
  line [0.25, 0.5, 0.25]
```

> [!QUESTION] Why did 0.7 overtake 0.5 when the prior favoured 0.5?
> Its likelihood is about 5.3 times larger. The prior favoured 0.5 only 2 to 1, so the data won.

Note:
Let the picture do the work. The prior line peaks at 0.5; the posterior bars peak at 0.7. The question on the slide is the one someone always asks, and the answer is a contest between two ratios: the prior gave 0.5 a two-to-one edge, the data gave 0.7 a five-to-one edge. The bigger ratio wins. Next, one number that summarises the posterior.

### Step 4: the posterior mean {#step-mean video=compromise book=s-the-formulas-you-need}

$$\mathbb{E}[\theta \mid \text{data}] = \sum_i \theta_i\, P(\theta_i \mid \text{data})$$

$$(0.3)(0.004) + (0.5)(0.272) + (0.7)(0.723) \approx 0.64$$

- Prior's guess: 0.5
- Data alone: $8/10 = 0.8$
- Posterior mean: 0.64, a compromise between the two

Note:
Weight each candidate by its posterior probability and add. The answer, about 0.64, sits between the prior's 0.5 and the raw proportion of 0.8. That's the compromise this whole chapter is about: the prior pulls the estimate toward what you believed, and the data pull it toward what you saw. Next, why the formula multiplies and divides at all.

### Why multiply, and why divide? {#why-multiply book=d-why-multiply-and-why-divide}

Picture a bag of 100,000 coins mixed in the prior's proportions. Toss every coin 10 times; keep those showing 8 heads.

```mermaid
flowchart LR
  B["100,000 coins"] --> A["25,000 of bias 0.7"] --> A8["about 5,837 show 8 heads"]
  B --> F["50,000 fair"] --> F8["about 2,197 show 8 heads"]
  B --> C["25,000 of bias 0.3"] --> C8["about 36 show 8 heads"]
```

Share of survivors with bias 0.7: $5{,}837 / 8{,}070 \approx 72.3\%$.

Note:
This counting picture removes the mystery. Multiplying is counting how many coins of each kind produce your data. Dividing is throwing away every coin that didn't match and asking what share of the survivors is each kind. The 72.3 percent matches the table exactly. It also explains why the 45 in the binomial formula doesn't matter: every row carries it, so it cancels. Next, how to read the posterior.

# Reading the posterior

How the compromise shifts, what range to report, and where it is used.

Note:
We have a posterior. This section asks how it behaves as data accumulate, how to read a range off it, how that range differs from a confidence interval, and what goes wrong in practice.

### More data, less prior {#more-data video=more-data book=s-the-idea}

Two people start from different priors and see the same tosses.

| Data | Fair-leaning prior: $P(0.7)$ | Sceptic (60% on 0.3): $P(0.7)$ |
|---|---|---|
| Before tossing | 25% | 10% |
| 8 heads in 10 | 72.3% | 62.4% |
| 40 heads in 50 | 99.95% | 99.93% |

> [!KEY]
> With enough data, the likelihood outweighs any prior that leaves room for the truth.

Note:
Here is the second person, a sceptic who puts 60 percent on 0.3, 30 on 0.5, and 10 on 0.7. After ten tosses the two still disagree noticeably. After fifty tosses at the same rate, both put more than 99.9 percent on 0.7. With only ten tosses the prior still has a real say; with plenty of data it fades. Stress the condition in the key box, which comes back under mistakes. Next, a range rather than a point.

### A credible interval {#credible video=credible book=s-the-idea}

A **credible interval** is a range of candidates that together hold most of the posterior probability, commonly 95%.

- $P(0.5) + P(0.7) \approx 27.2\% + 72.3\% = 99.6\%$
- So $\{0.5, 0.7\}$ is a 95% credible set
- Most likely bias: 0.7; but 0.5 isn't ruled out
- With few candidates, report the probability the set holds: here 99.6%

Note:
Reading a range off the posterior is a matter of adding probabilities. The two candidates 0.5 and 0.7 hold 99.6 percent, so together they form a 95 percent credible set. With only three candidates you can't hit 95 percent exactly, so say what the set actually holds. The conclusion in words: more likely than not the bias is 0.7, but a fair coin remains possible. Next, how this differs from last chapter's interval.

### Credible interval or confidence interval? {#credible-vs-confidence book=s-the-idea}

| | Confidence interval | Credible interval |
|---|---|---|
| What is random? | The interval | The parameter $\theta$ |
| What 95% describes | The procedure, across repeats | This $\theta$, given this data |
| Needs a prior? | No | Yes |

> [!QUESTION] So which one should I report?
> The credible interval answers "how likely is the value in this range?" A confidence interval's guarantee doesn't depend on a prior.

Note:
This table is the bridge back to the opening slide. A confidence interval treats theta as fixed and the interval as random; its 95 percent is about the method. A credible interval treats theta as random; its 95 percent is about theta, given the data in front of you. Neither is wrong. They answer different questions, and each has a cost: the credible interval needs a stated prior. Next, the application you're most likely to meet.

### At work: a positive medical test {#medical book=d-a-third-example-a-positive-medical-test}

Disease rate 1%; test catches 95% of cases; flags 10% of healthy people.

```mermaid
flowchart LR
  T["10,000 patients"] --> D["100 have the disease"] --> DP["95 test positive"]
  T --> H["9,900 healthy"] --> HP["990 test positive"]
```

$P(\text{disease} \mid \text{positive}) = 95 / 1{,}085 \approx 8.8\%$. A second independent positive raises it to about 47.7%.

Note:
The same multiply-and-rescale logic, with two candidates: disease or no disease. Here the prior isn't anyone's opinion; it's the measured base rate. Of 1,085 positives, only 95 are sick, so a positive result means under 9 percent. A second independent positive multiplies the odds by 9.5 again and takes the patient to nearly even odds. That is why screening is followed by a confirmatory test. Next, the mistakes to avoid.

### Common mistakes {#mistakes video=mistakes book=s-common-mistakes}

- Treating the posterior mean as a fact
- Reporting a posterior without the prior that produced it
- Giving a candidate 0% prior out of laziness
- Calling a confidence interval "a 95% probability the parameter lies here"
- Leaving the true value off your list of candidates

> [!QUESTION] How small should an "unlikely" prior be?
> Small but not zero. A 0% prior times any likelihood stays 0%.

Note:
Go through the five mistakes briskly. The first two are about honesty: the posterior mean is a summary, and the prior must be reported. The third and fifth are about the list of candidates: if the truth is missing or has zero prior, no amount of data recovers it. The fourth is the confidence-interval slip from the opening. The zero prior is the one mistake no amount of data repairs, because multiplying by zero gives zero. Next, the summary.

# Summary

What to keep, what to compute, and where this goes next.

Note:
Three slides to close: the ideas, the formulas, and the step up to the next tier and the next chapter.

### Key ideas {#key-ideas video=where-next}

- **Prior:** what you believe before the data
- **Likelihood:** how probable the data is under each candidate
- **Posterior:** likelihood times prior, rescaled to add to 1
- The posterior is a compromise; with enough data, the likelihood dominates
- A credible interval is a probability statement about $\theta$ itself
- Always report the prior, and never give a possible value zero

Note:
Read these back as the story of the session. Name the three parts, multiply and rescale, and read off a best guess and a range. The compromise between prior and data is the heart of it. The last bullet bundles the two habits that keep the method honest. Next, the formulas on one slide.

### Formulas to remember {#formulas book=s-the-formulas-you-need}

$$P(\theta_i \mid \text{data}) = \frac{P(\text{data} \mid \theta_i)\, P(\theta_i)}{\sum_j P(\text{data} \mid \theta_j)\, P(\theta_j)}$$

$$\mathbb{E}[\theta \mid \text{data}] = \sum_i \theta_i\, P(\theta_i \mid \text{data})$$

- Coin likelihood: $\binom{n}{x}\theta^x(1-\theta)^{n-x}$
- Worked coin: posterior 0.4%, 27.2%, 72.3%; mean about 0.64

Note:
Two formulas and one likelihood carry the whole tier. Bayes' theorem for a list updates the beliefs, and the posterior mean compresses them into one number. Keep the worked coin numbers as a check: if your table reproduces 72.3 percent for 0.7, your method is right. Next, where this leads.

### What's next {#whats-next video=where-next book=s-stepping-up}

```mermaid
flowchart LR
  A["Three candidates, a table"] --> B["Any θ from 0 to 1, a density"]
  B --> C["Conjugate families: exact updates"]
  A --> D["Next chapter: hypothesis tests"]
```

- Next tier: the sum becomes an integral over every possible $\theta$
- Next chapter: estimation answers "how much"; tests ask "is anything there at all?"

Note:
Real biases aren't limited to three values. The next tier replaces the table with a curve over every value from zero to one, and shows prior-and-data pairs where the update stays exact arithmetic. The next chapter changes the question: instead of estimating how large an effect is, it asks whether there is any effect at all. Close by inviting questions.
