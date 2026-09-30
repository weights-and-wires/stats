---
tier: school
minutes: 14
sources:
  - title: "OpenStax Introductory Statistics 2e, chapter 7: the central limit theorem"
    url: "https://openstax.org/books/introductory-statistics-2e/pages/7-introduction"
  - title: "Penn State STAT 414 Introduction to Probability Theory, online notes"
    url: "https://online.stat.psu.edu/stat414/"
  - title: "MIT OCW 18.05 Introduction to Probability and Statistics, Spring 2022"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/"
---

The core of this chapter stated two facts: averages settle down, and averages take a bell shape. This page lets you watch the bell shape form from something as plain as dice, clears up the most common misreading of the law of large numbers, applies the central limit theorem to totals as well as averages, and puts numbers on the question every student asks, which is how large "large" has to be.

## Watching the bell shape form with dice

A single fair die is about as far from bell-shaped as a distribution gets. Each face from 1 to 6 has probability $1/6$, so the graph is flat. Its mean is $\mu = 3.5$ and its variance is

$$\sigma^2 = \frac{(1^2 + 2^2 + \cdots + 6^2)}{6} - 3.5^2 = \frac{91}{6} - 12.25 = \frac{35}{12} \approx 2.917$$

Roll **two** dice and add them. The 36 equally likely outcomes give totals from 2 to 12, with counts 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1. The flat shape has already become a triangle, with a peak in the middle, because there are many ways to make 7 and only one way to make 2 or 12.

Roll **three** dice. There are $6^3 = 216$ outcomes, and the totals from 3 to 18 occur with the following counts:

| Total | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Count | 1 | 3 | 6 | 10 | 15 | 21 | 25 | 27 | 27 | 25 | 21 | 15 | 10 | 6 | 3 | 1 |

Sketch those counts and you get a recognisable bell, from only three observations of a flat distribution. Nothing about a die is bell-shaped. The bell comes from counting: middle totals can be made in many ways, and extreme totals in very few.

You can test the normal curve against the exact answer. What is the probability that three dice total 15 or more? Counting from the table, it is $(10 + 6 + 3 + 1)/216 = 20/216 \approx 0.0926$. The central limit theorem says the total is roughly normal with mean $3 \times 3.5 = 10.5$ and variance $3 \times 35/12 = 8.75$, so standard deviation about 2.958. With the continuity correction, "15 or more" becomes "above 14.5":

$$P(\text{total} \ge 15) \approx P\!\left(Z > \frac{14.5 - 10.5}{2.958}\right) = P(Z > 1.35) \approx 0.088$$

The normal answer is within half a percentage point of the exact one, with $n = 3$. A flat, symmetric population needs very few observations. A lopsided population needs far more, as the section on sample size later on this page shows.

## Why the law of large numbers is not the law of averages

A coin comes up heads ten times in a row. Many people feel that tails is "due" next, because the law of large numbers says the proportion of heads must come back to one half. This is the gambler's fallacy, and the law of large numbers says no such thing.

The coin has no memory. Each future toss is heads with probability $1/2$, whatever happened before. So how does the proportion come back to one half? It is diluted, not corrected. After the first 10 tosses, all heads, suppose you toss 990 more. On average those give 495 heads, so the expected proportion after 1000 tosses is

$$\frac{10 + 495}{1000} = 0.505$$

After 10,000 tosses it is $(10 + 4995)/10{,}000 = 0.5005$. The ten extra heads are never cancelled on average: the expected excess of heads over tails stays at 10 however long you toss. They become a smaller and smaller share of a growing pile instead. In fact the actual gap between heads and tails typically grows, roughly like the square root of the number of tosses, while the *proportion* of heads settles at one half.

The same point explains why a casino is happy with any single customer's lucky streak. Over millions of bets, the house's average gain per bet settles on its small built-in edge. One customer's run of wins is a few extra points in a very large total.

## Sums as well as means: two worked examples

The central limit theorem applies to the total $X_1 + \cdots + X_n$ as well as to the mean, because the total is $n$ times the mean. For the total, the formulas are

$$\text{mean} = n\mu, \qquad \text{standard deviation} = \sigma\sqrt n$$

The total's spread grows with $n$, but more slowly than its mean, because independent errors partly cancel, as [Sampling distributions](/book/11-sampling-distributions) explains.

**Example 1: a lift.** A lift in an office building carries at most 16 people and has a safe load of 1200 kg. Adult body weights in the building have mean 70 kg and standard deviation 12 kg. They are somewhat skewed, since a few people are much heavier than average. What is the probability that 16 randomly chosen people exceed the safe load?

The total weight has mean $16 \times 70 = 1120$ kg and standard deviation $12\sqrt{16} = 48$ kg. By the central limit theorem it is approximately normal, so

$$P(\text{total} > 1200) \approx P\!\left(Z > \frac{1200 - 1120}{48}\right) = P(Z > 1.67) \approx 0.048$$

About one full lift in 21 is overloaded. That is why real lifts carry a safety margin well above the rated load. The calculation assumes the 16 people are chosen independently. A group of colleagues from a weightlifting club riding together breaks that assumption, and the true probability is higher.

**Example 2: an airline overbooks.** An airline sells 215 tickets for a flight with 200 seats, because it knows that each passenger turns up with probability 0.9, independently of the others. What is the probability that more passengers turn up than there are seats?

The number who turn up, $X$, is binomial with $n = 215$ and $p = 0.9$. Its mean is $np = 193.5$ and its standard deviation is $\sqrt{215 \times 0.9 \times 0.1} = \sqrt{19.35} \approx 4.399$. "More than 200" means $X \ge 201$, which the continuity correction turns into "above 200.5":

$$P(X \ge 201) \approx P\!\left(Z > \frac{200.5 - 193.5}{4.399}\right) = P(Z > 1.59) \approx 0.056$$

The exact binomial probability, from a computer, is about 0.050. Without the continuity correction you would have used 200 in place of 200.5 and got about 0.070, which is much further off. Airlines make this calculation for every flight, trading the cost of an empty seat against the cost of compensating a passenger who is turned away.

## How large is large enough, checked with numbers

The rule "$n \ge 30$" works for mildly skewed populations. Exponential waiting times are strongly skewed, so they make a good test. Suppose calls to a helpline last 10 minutes on average, with standard deviation also 10 minutes, and most calls are short while a few are very long. The following table compares the exact probabilities for the mean of $n$ calls with the normal curve's answers:

| $n$ | $P(\bar X > 13)$ exact | normal | $P(\bar X < 7)$ exact | normal |
|---|---|---|---|---|
| 5 | 0.224 | 0.251 | 0.275 | 0.251 |
| 30 | 0.059 | 0.050 | 0.037 | 0.050 |
| 100 | 0.0028 | 0.0013 | 0.0004 | 0.0013 |

Three lessons come out of this table:

- The normal curve is symmetric, so it gives both tails the same probability. The true distribution of $\bar X$ is still lopsided at $n = 30$: the upper tail is heavier than the normal curve says, and the lower tail is lighter.
- The absolute errors shrink as $n$ grows. At $n = 30$ they are about one percentage point, which is often acceptable.
- Far out in the tails, the *relative* error can stay large. At $n = 100$ the normal curve says 0.0013 where the truth is 0.0028, less than half. If your decision depends on a very small probability, such as a one-in-a-thousand safety risk, the central limit theorem alone is not enough.

A useful way to remember this: the lopsidedness of $\bar X$ shrinks in proportion to $1/\sqrt n$. To make a very skewed population's mean look symmetric, you need a lot of data. To make a symmetric population's mean look normal, as with the dice, you need very little.

## Try it yourself

Work each question before reading the answers after the list:

1. A fair coin is tossed 100 times. Use the normal approximation with continuity correction to find the probability of at least 60 heads.
2. A news channel polls 1000 randomly chosen voters, and about half support a candidate. Roughly how many percentage points either side of the reported figure does a 95% margin of error cover? What if the channel polls 4000 voters?
3. Two dice are rolled. Find the exact probability that their mean is at least 5, and compare it with the probability that a single die shows at least 5.
4. A coin shows heads on the first 20 tosses. Assuming the coin is fair, what is the expected proportion of heads after 2000 tosses in total?
5. For each of the following, say whether the central limit theorem helps: (a) predicting one customer's bill; (b) the average of 200 bills; (c) the average of 200 bills from customers who volunteered to share them.

**Answers.**

1. The count has mean 50 and standard deviation $\sqrt{100 \times 0.25} = 5$. Then $P(X \ge 60) \approx P(Z > (59.5 - 50)/5) = P(Z > 1.9) \approx 0.029$. The exact binomial answer is about 0.028.
2. The standard error of a proportion near one half is $\sqrt{0.25/1000} \approx 0.0158$, so the margin is $1.96 \times 0.0158 \approx 0.031$, about 3 points. With 4000 voters it halves to about 1.5 points, since four times the sample halves the standard error.
3. A mean of at least 5 needs a total of at least 10, which happens in $3 + 2 + 1 = 6$ of the 36 outcomes, a probability of $1/6$. A single die shows 5 or 6 with probability $1/3$. Averaging two dice halves the chance of an extreme value.
4. The remaining 1980 tosses give 990 heads on average, so the expected proportion is $(20 + 990)/2000 = 0.505$.
5. (a) No: the theorem is about averages and totals, not single values. (b) Yes: 200 is large for most bill distributions. (c) The shape of the sampling distribution is still close to normal, but it is centred on the wrong value, because volunteers are not a random sample. The theorem cannot fix a biased sample.

## Further reading

- [OpenStax Introductory Statistics, chapter 7](https://openstax.org/books/introductory-statistics-2e/pages/7-introduction). A free textbook chapter on the central limit theorem for means and for sums, with worked examples close to the lift and helpline problems here.
- [Penn State STAT 414 online notes](https://online.stat.psu.edu/stat414/). The lessons on the central limit theorem and the normal approximation to the binomial show the same comparisons of exact and approximate probabilities, one step further.
- [MIT OCW 18.05, Introduction to Probability and Statistics](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/). The class readings on the law of large numbers and the central limit theorem are short and include simulations you can reproduce.
