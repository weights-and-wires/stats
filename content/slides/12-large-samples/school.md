---
title: Large samples
subtitle: Why averages of messy data behave so well
notes: |
  Today's question sounds almost too good to be true: why does nearly
  everything become normal once the sample is big enough? By the end you will
  know which part of that claim is true, which part is a myth, and how to put
  a number on it.
---

# Introduction

Skewed data, bell-shaped answers.

Note:
We start with a problem from working life, say what the chapter promises,
and connect it to what you saw last time.

### The battery advert {#battery-advert video=battery book=s-the-idea}

- A phone maker tests battery life on 100 random units
- Battery life across all units is **not** bell-shaped
- Most cluster near a typical life; a few fail early, a few run long
- The statistician still uses the normal curve for the advertised range

> [!KEY]
> This chapter explains why that is not a mistake.

Note:
Picture yourself in the meeting where the advert's battery claim gets
signed off. Someone points out that battery lifetimes are lopsided, so why
is the report full of normal curves? That objection sounds right, and the
whole chapter is the answer to it. Stress that nobody is pretending the
batteries are normal. Next, let's pin down exactly what question we are
answering.

### The question, and where we start {#question}

**Why does nearly everything become normal when the sample is big enough?**

- Last chapter: exact distributions for $\bar X$ and $S^2$
- Those results assume a **normal population**
- Real populations are skewed: incomes, service times, claim sizes
- Yet the same normal-curve tools keep working on them

> [!QUESTION] So was the last chapter wasted?
> No. It gave exact answers for normal data. This chapter explains why similar answers hold approximately for almost any data.

Note:
Remind the room what they already have: the sampling distributions of the
mean and variance, built on a normal population. The catch is that almost
no real population is normal. The surprise is that analysts keep using
the same tools anyway and get sensible answers. Today explains why that
works and when it stops working. Here is the route we take.

### Roadmap {#roadmap}

The chapter has two facts, then applies them.

```mermaid
flowchart LR
  A["Averages settle down"] --> B["Averages take a bell shape"]
  B --> C["Counts: the binomial"]
  C --> D["Putting it to work"]
  D --> E["Summary"]
```

Note:
Two separate facts do all the work, and confusing them is the commonest
mistake. The first is about a number: the average homes in on the truth.
The second is about a shape: the average's spread looks like a bell. Then
we apply the second fact to counts, work a full example, and close with
the pitfalls. Let's start with the first fact.

# Averages settle down

The law of large numbers.

Note:
The first fact matches intuition, so it is a good place to start. Watch
for the one population where it fails.

### The law of large numbers {#lln video=averages-settle book=s-the-idea}

Larger random samples give sample means closer to the true mean $\mu$.
Holds for any population with a finite average.

```demo
{ "id": "lln-running-mean", "caption": "Watch the running mean settle, then switch the population to Cauchy and watch it refuse to." }
```

Note:
Run the demo live. Draw observations one at a time and the running mean
wanders early, then settles onto the true mean and stays. One battery
tells you little, but the average of ten thousand is almost certainly
close to the true average. Then switch to the Cauchy population. It has no
finite average to settle towards, so the line keeps jumping however long
you wait. That exception matters later. Next, a common misreading of this
law.

### Not the law of averages {#gamblers-fallacy book=d-why-the-law-of-large-numbers-is-not-the-law-of-averages}

A fair coin shows 10 heads in a row. Then you toss 990 more.

- The coin has no memory: each toss is still 50:50
- Expected heads in the next 990: 495
- Expected proportion after 1000: $(10 + 495)/1000 = 0.505$
- After 10,000 tosses: $0.5005$

> [!QUESTION] After 10 heads, isn't tails due?
> No. The streak is diluted by later tosses, not cancelled. The proportion settles; the coin never compensates.

Note:
This is the gambler's fallacy, and professionals fall for it too, for
example expecting a bad quarter to be followed by a good one. The law of
large numbers works by dilution. The ten extra heads stay, on average,
but they become a smaller share of a growing pile. A casino relies on the
same arithmetic: one customer's streak is a few points in a huge total.
That is the first fact. The second fact is the surprising one.

# Averages take a bell shape

The central limit theorem.

Note:
The second fact is about the shape of the average's distribution, not
about where it lands. This is the part that makes skewed data usable.

## The central limit theorem

### The surprising part {#clt-idea video=bell-shape book=s-the-idea}

Repeat the sampling many times and look at all the means.

```mermaid
flowchart LR
  P["Skewed population"] --> S["Draw a sample of n"]
  S --> M["Compute x̄"]
  M --> R["Repeat thousands of times"]
  R --> B["The x̄ values form a bell centred on μ"]
```

Note:
Take any population with a finite average and a finite typical spread:
skewed, lumpy, or two-humped. Draw a sample, compute its mean, and repeat.
The pile of means forms a normal curve centred on the population mean,
and its spread shrinks as the sample grows. Stress that the bell belongs
to the means, not to the population. Let's see a bell form from something
completely flat.

### A bell from flat dice {#dice book=d-watching-the-bell-shape-form-with-dice}

One die is flat. Here are the totals of **three** dice, out of 216 outcomes.

```mermaid
xychart-beta
  title "Ways to make each total with three dice"
  x-axis "Total" [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]
  y-axis "Count" 0 --> 30
  bar [1, 3, 6, 10, 15, 21, 25, 27, 27, 25, 21, 15, 10, 6, 3, 1]
```

> [!QUESTION] Where does the bell come from?
> Counting. Middle totals can be made many ways, extremes only one way.

Note:
A single die gives each face probability one sixth, so its graph is flat.
Add three dice and the counts already form a recognisable bell. Check one
against the normal curve: the exact chance of 15 or more is 20 out of
216, about 0.093, and the normal curve with a continuity correction gives
about 0.088. A symmetric population needs very few observations. A
lopsided one needs more, as the next slide shows.

### A skewed population needs more {#skewed video=growing-n book=s-the-idea}

Means of 5 values from a skewed population, $\mu = 10$, $\sigma = 10$.
First line: the exact shape. Second line: the normal curve.

```mermaid
xychart-beta
  title "Distribution of x̄ for n = 5"
  x-axis "x̄" [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24]
  y-axis "Density" 0 --> 0.11
  line [0, 0.008, 0.045, 0.084, 0.098, 0.088, 0.067, 0.046, 0.029, 0.017, 0.009, 0.005, 0.003]
  line [0.007, 0.018, 0.036, 0.060, 0.081, 0.089, 0.081, 0.060, 0.036, 0.018, 0.007, 0.002, 0.001]
```

Note:
This population is the helpline example: calls average 10 minutes, with
standard deviation 10, and a long right tail. With five calls the true
shape of the mean still leans: it peaks left of 10 and trails off to the
right. The normal curve is symmetric, so it misses that lean. By thirty
calls the two curves nearly agree. Which raises the obvious question: how
large is large enough?

### How large is large enough? {#how-large video=how-large book=s-the-idea}

No single number: it depends on how lopsided the population is.

- Rule of thumb: $n \ge 30$ for mildly skewed populations
- Long tails, such as incomes or insurance claims: hundreds
- Symmetric populations, such as dice: very few

> [!QUESTION] So is 30 a safe cutoff?
> No. It is a starting point, not a guarantee. A more skewed population needs a bigger sample.

Note:
People love a magic number, and thirty is the one they remember. It
works well for mild skew. For a long-tailed population, such as household
income, the mean can still be visibly skewed at thirty. The lopsidedness
of the mean shrinks only like one over root n, so very skewed data need a
lot of observations. Let's check that with actual numbers.

### Checked with numbers {#checked book=d-how-large-is-large-enough-checked-with-numbers}

Exact against normal tail probabilities for the helpline mean:

| $n$ | $P(\bar X > 13)$ exact | normal | $P(\bar X < 7)$ exact | normal |
|---|---|---|---|---|
| 5 | 0.224 | 0.251 | 0.275 | 0.251 |
| 30 | 0.059 | 0.050 | 0.037 | 0.050 |
| 100 | 0.0028 | 0.0013 | 0.0004 | 0.0013 |

> [!WARNING]
> Far in a tail, the normal answer can be off twofold at $n = 100$.

Note:
Read the table row by row. The normal curve gives both tails the same
answer because it is symmetric, but the truth is still lopsided at thirty:
the upper tail is heavier. Absolute errors shrink, to about one
percentage point at thirty, which is often fine. But at a hundred the
normal curve says 0.0013 where the truth is 0.0028. If a decision rests on
a one-in-a-thousand risk, do not lean on the theorem alone. Next, the
theorem as a formula.

## The formula

### The central limit theorem as a formula {#formula video=formulas book=s-the-formulas-you-need}

For large $n$, whatever the population's shape:

$$\bar X \approx N\!\left(\mu, \frac{\sigma^2}{n}\right)$$

$$Z = \frac{\bar X - \mu}{\sigma/\sqrt{n}}, \qquad P(\bar X \le x) \approx \Phi\!\left(\frac{x - \mu}{\sigma/\sqrt{n}}\right)$$

- $\sigma/\sqrt n$ is the standard error
- Totals work too: mean $n\mu$, standard deviation $\sigma\sqrt n$

> [!QUESTION] What if I only know $s$, not $\sigma$?
> Substitute $s$, and say the answer is approximate.

Note:
This is the slide to copy down. The mean of a large sample behaves like a
normal variable with mean mu and standard error sigma over root n. You
standardise it in the usual way and read the normal table. The same idea
covers totals: sixteen people in a lift with mean weight 70 kilograms
have a total weight with mean 1120 and standard deviation 48. In practice
sigma is unknown, so you plug in s and acknowledge the approximation.
The theorem applies to counts as well, which is our next section.

# Counts: the normal approximation to the binomial

A count is a sum of yes or no outcomes.

Note:
Many business numbers are counts: defects, sign-ups, passengers who turn
up. The central limit theorem covers them too, with one adjustment.

### A binomial count is a sum {#binomial-formula video=binomial book=s-the-formulas-you-need}

$X$ counts successes in $n$ trials with success probability $p$.
Mean $np$, variance $np(1-p)$.

$$P(X \le k) \approx \Phi\!\left(\frac{k + 0.5 - np}{\sqrt{np(1-p)}}\right)$$

- Workable once $np \ge 5$ and $n(1-p) \ge 5$
- The $+0.5$ is the **continuity correction**

> [!QUESTION] Why add 0.5?
> The count jumps in whole numbers. The value $k$ covers $k - 0.5$ to $k + 0.5$ on a smooth scale.

Note:
Each trial adds a zero or a one, so the count is a sum, and sums become
normal for large n. The mean and variance come from the binomial
chapter. The only extra piece is the half. A smooth curve has no idea that
the count lives on whole numbers, so you widen each whole number into a
strip one unit wide. Let's see the size of that effect on a coin.

### The correction on a coin {#coin video=binomial book=s-the-formulas-you-need}

100 fair flips: mean 50, standard deviation 5. Find $P(X \le 45)$.

```mermaid
xychart-beta
  title "Binomial(100, 0.5)"
  x-axis "Heads" [40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60]
  y-axis "P(X = k)" 0 --> 0.09
  bar [0.011, 0.016, 0.022, 0.030, 0.039, 0.048, 0.058, 0.067, 0.074, 0.078, 0.080, 0.078, 0.074, 0.067, 0.058, 0.048, 0.039, 0.030, 0.022, 0.016, 0.011]
```

- Exact: 0.184. Up to 45.5: 0.184. Up to 45: 0.159.

Note:
The bars follow a bell closely. The bar for 45 covers everything from
44.5 to 45.5, so read the normal curve up to 45.5. That gives 0.184,
matching the exact answer to three decimals. Stopping at 45 gives 0.159,
which cuts off half of the bar and understates the probability. Airlines
make this calculation every day, so let's look at one.

### Overbooking a flight {#airline book=d-sums-as-well-as-means-two-worked-examples}

215 tickets, 200 seats, each passenger turns up with probability 0.9.

- Mean $193.5$, standard deviation $\sqrt{19.35} \approx 4.399$
- "More than 200" means $X \ge 201$, so use 200.5

$$P(X \ge 201) \approx P\!\left(Z > \frac{200.5 - 193.5}{4.399}\right) = P(Z > 1.59) \approx 0.056$$

- Exact binomial: about 0.050. Without the correction: about 0.070.

Note:
The airline sells more tickets than seats because some passengers never
show. The number who turn up is binomial. The continuity correction turns
201 or more into above 200.5, and the normal curve gives about 5.6
percent. The exact answer is 5.0 percent, while skipping the correction
gives 7.0 percent, which is much further off. The calculation assumes
passengers decide independently; a family travelling together breaks
that. Next, a full worked example.

# Putting it to work

One complete calculation, then the traps.

Note:
We run the whole recipe on one problem, then list the mistakes that
come up again and again.

### Will the average order top \$48? {#worked-example video=worked-example book=s-a-worked-example}

Profit per order is right-skewed, with mean \$42 and standard deviation \$30 ($\mu = 42$, $\sigma = 30$). A manager samples $n = 100$ orders.

**Step 1.** Standard error:

$$\operatorname{SE}(\bar X) = \frac{30}{\sqrt{100}} = 3$$

**Step 2.** $n = 100$ is comfortably large, so $\bar X \approx N(42, 3^2)$.

**Step 3.** Standardise:

$$Z = \frac{48 - 42}{3} = 2, \qquad P(\bar X > 48) \approx P(Z > 2) \approx 0.0228$$

**Step 4.** About a 2.3% chance. An average above \$48 would be a genuine surprise.

Note:
Walk through each step slowly. The standard error is thirty over ten,
three dollars. With a hundred orders the theorem lets you treat the
sample mean as normal, centred at 42 with spread 3. Forty-eight is two
standard errors above the centre, and the normal table gives about 0.0228.
Stress the punchline: a single order looks nothing like a bell, yet the
statement about the average is defensible. Next, the traps.

### Common mistakes {#mistakes video=mistakes book=s-common-mistakes}

- Treating $n \ge 30$ as a strict cutoff
- Thinking the **population** becomes normal; only $\bar X$ does
- Skipping the continuity correction for counts
- Using the theorem when there is no finite typical spread
- Plugging in $s$ for $\sigma$ without saying it is approximate

> [!QUESTION] Does a huge volunteer survey beat a small random one?
> No. The theorem tightens the spread around whatever the sample estimates. It cannot fix bias from who chose to answer.

Note:
Go through the five quickly; each was on an earlier slide. Spend your
time on the question. A pop-up survey of a hundred thousand volunteers
gives a very narrow band around the wrong number. A random sample of a
hundred gives a wider but honest band around the right one. The theorem
assumes random sampling; it says nothing about who opted in. Let's
summarise.

# Summary

What to keep, and where it leads.

Note:
Four slides: the ideas, the formulas, a decision guide, and what comes
next.

### Key ideas {#key-ideas video=where-next book=s-stepping-up}

- **Averages settle down:** $\bar X$ homes in on $\mu$ (law of large numbers)
- **Averages take a bell shape:** centred on $\mu$, spread $\sigma/\sqrt n$ (central limit theorem)
- Both need a finite average; the bell also needs a finite spread
- More skew needs a bigger sample
- The bell describes $\bar X$, never the individual values

Note:
If people remember one thing, it should be that there are two facts. One
says where the average lands; the other says what shape its uncertainty
takes. The second fact is what lets a normal-curve tool work on skewed
data. Both fail for a population like the Cauchy. Here are the formulas
to keep.

### Formulas to remember {#formulas-summary book=s-the-formulas-you-need}

The following table collects the three formulas from this chapter.

| Quantity | Approximate distribution |
|---|---|
| Sample mean $\bar X$ | $N(\mu, \sigma^2/n)$ |
| Total $X_1 + \cdots + X_n$ | $N(n\mu, n\sigma^2)$ |
| Binomial count $X$ | $N(np, np(1-p))$, with $\pm 0.5$ |

> [!TIP]
> Standardise with $Z = (\text{value} - \text{mean})/\text{standard deviation}$, then read $\Phi$.

Note:
Every calculation in this chapter followed the same pattern: find the
mean and the standard deviation of the quantity, standardise, and read
the normal table. The only difference between rows is which mean and
which standard deviation. For counts, remember the half. Next, when to
reach for these tools at all.

### Can I use the normal curve? {#which-tool}

The following guide summarises when the approximation is safe.

```mermaid
flowchart TD
  A["Is the sample random?"] -->|No| X["Fix the sampling first"]
  A -->|Yes| B["Finite average and spread?"]
  B -->|No| Y["Normal curve fails"]
  B -->|Yes| C["Is n large for this much skew?"]
  C -->|No| Z["Get more data or use exact methods"]
  C -->|Yes| D["Use the normal curve"]
```

Note:
Run through the questions in order. Random sampling comes first, because
no sample size fixes bias. Then check for a finite average and spread,
which rules out Cauchy-like data. Then ask whether the sample is large for
how skewed the population is. Only then use the normal curve. Finally,
where this leads.

### What's next {#whats-next book=s-stepping-up}

- You know how a sample mean behaves for large $n$
- Next chapter, **What makes an estimator good**: which statistic should you use as a guess at all?
- That question starts estimation
- Undergraduate tier: proofs of both facts, and why $\sqrt n$

> [!KEY]
> Averaging, not the population, makes the bell.

Note:
We know how a statistic behaves when the sample is large. That
lets us ask the question estimation is built on: which statistic should
we use as a guess in the first place? If you want the reasons behind
today's rules, the undergraduate tier proves both facts. Thank the room
and take questions.
