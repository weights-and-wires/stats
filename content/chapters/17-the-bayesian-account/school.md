---
tier: school
minutes: 12
sources:
  - "12.pdf ch. 8"
  - "Weiss ch. 4"
questions:
  - q: "A weather forecaster believes there is a 70% chance it will rain tomorrow before checking the radar. After checking the radar, she revises this to 40%. Which number is the prior and which is the posterior?"
    a: "The 70% is the prior: her belief before looking at the new evidence. The 40% is the posterior: her belief after combining that prior with what the radar showed. The radar reading is the data, and updating from 70% to 40% is exactly what Bayes' theorem does with a belief and a piece of evidence."
  - q: "In the worked coin example, why did the posterior probability end up closer to 0.7 than to the prior mean of 0.5, even though 0.5 started out as the most likely candidate?"
    a: "The coin landed heads 8 times out of 10, which is far more likely under a bias of 0.7 than under a bias of 0.5. The likelihood for 0.7 was so much larger than the likelihood for 0.5 that it outweighed the prior's preference for 0.5. The posterior balances both pieces of information, and here the data's pull was stronger than the prior's."
  - q: "Why can two people who see the same data end up with different posterior beliefs?"
    a: "Because they can start with different priors. The posterior is built from the prior and the likelihood together, and the likelihood is the same for anyone looking at the same data. If their prior beliefs about the candidate values differ, their posteriors differ too, even though nothing about the data itself has changed. This is a genuine feature of the method, not an error, and it is why stating your prior is part of the analysis."
  - q: "What is wrong with picking a prior that assigns exactly 0% probability to the true value of the parameter?"
    a: "Bayes' theorem builds the posterior by multiplying the prior by the likelihood. Multiplying zero by any likelihood, however large, still gives zero. A candidate value that starts with 0% prior probability keeps 0% posterior probability no matter how strongly the data supports it, so a dogmatic prior can permanently rule out the truth."
---

Suppose you think a coin might be unfair before you have tossed it even once.
Maybe it looks slightly bent, or maybe someone handed it to you and told you to
be careful. You have a belief about the coin's bias before any evidence comes
in. Then you toss it ten times, and it comes up heads eight of those times.
Your belief should change, and this chapter is about exactly how much it
should change, and why.

## The idea

Every question in this chapter has three parts, and giving them names is most
of the work.

The **prior** is what you believe about the unknown quantity before you see
the data. For the coin, the unknown quantity is $\theta$, the true probability
the coin lands heads. Your prior might say: "I think $\theta$ is probably
close to 0.5, a fair coin, but I am not certain."

The **likelihood** is how probable the data you actually observed would be,
under each candidate value of the unknown quantity. If $\theta$ were really
0.9, getting 8 heads out of 10 tosses would be fairly likely. If $\theta$ were
really 0.1, it would be almost unthinkable.

The **posterior** is your updated belief, after combining the prior with the
likelihood. It answers the question you actually care about: given what you
believed before, and given the data you have seen, what should you believe?

### Working with a handful of candidates

The full version of this idea lets $\theta$ be any value between 0 and 1, and
turns the arithmetic into an integral. Before you get there, work it with a
short list of candidate values, which turns the same idea into a table.

Suppose you allow only three candidate values for the coin's true bias: 0.3,
0.5, and 0.7. Before tossing, you think the coin is probably close to fair, so
you write down a prior probability for each candidate: 25% for 0.3, 50% for
0.5, and 25% for 0.7. These three numbers add to 100%, because one of the
three candidates has to be the truth, as far as your model is concerned.

Now you toss the coin 10 times and see 8 heads. For each candidate value of
$\theta$, you can calculate exactly how likely 8 heads out of 10 tosses would
be. A coin with $\theta = 0.7$ makes 8 heads far more probable than a coin with
$\theta = 0.3$ does. Bayes' theorem says: multiply each prior by its matching
likelihood, then rescale the three results so they add up to 100% again. That
rescaled set of numbers is the posterior.

### Why the posterior is a compromise

The posterior probability for each candidate depends on two things pulling
against each other: how plausible that candidate seemed before you had any
data, and how well that candidate explains the data you actually got. A
candidate that started plausible but explains the data poorly loses posterior
weight. A candidate that started implausible but explains the data extremely
well can still gain a lot of weight, if the data speaks loudly enough.

As you collect more data, the likelihood term grows more extreme, because ten
more tosses tell you ten times as much as the first ten did. Given enough
tosses, the likelihood eventually dominates the prior no matter where the
prior started, and the posterior settles near whatever value actually
generated the data. With only ten tosses, the prior still has a real say in
the answer, which is exactly what the worked example below shows.

### Reading a range off the posterior

Once you have posterior probabilities for every candidate, you can read off a
**credible interval**: a range of candidate values that together hold most of
the posterior probability, commonly 95%. This is a direct probability
statement about $\theta$ itself, given the data.

That is a different claim from a confidence interval. A confidence interval
comes from asking how the estimate would behave across many repeated
experiments, and its 95% describes how often the *procedure* catches the true
value, not how likely the true value is to be in this particular interval.
A credible interval's 95% is a statement about $\theta$, conditional on the
exact data in front of you, because $\theta$ was treated as a random quantity
with its own distribution from the very start.

## The formulas you need

Write $\theta$ for the unknown candidate value, and write "data" for what you
observed.

Bayes' theorem for a short list of candidates, where the sum in the
denominator runs over every candidate value $\theta_j$ on your list:

$$P(\theta_i \mid \text{data}) = \frac{P(\text{data} \mid \theta_i)\, P(\theta_i)}{\sum_j P(\text{data} \mid \theta_j)\, P(\theta_j)}$$

The likelihood of seeing $x$ heads in $n$ tosses of a coin with bias $\theta$,
where $\binom{n}{x}$ counts the number of ways to arrange $x$ heads among $n$
tosses:

$$P(\text{data} \mid \theta) = \binom{n}{x}\theta^x(1-\theta)^{n-x}$$

The posterior mean, a single number summarising the whole posterior, found by
weighting each candidate by its posterior probability:

$$\mathbb{E}[\theta \mid \text{data}] = \sum_i \theta_i\, P(\theta_i \mid \text{data})$$

## A worked example

Take the coin from the opening, with three candidate biases, $\theta = 0.3$,
$0.5$, and $0.7$, and prior probabilities $25\%$, $50\%$, and $25\%$. You toss
the coin 10 times and see 8 heads.

**Step 1. Compute the likelihood of each candidate.** Using
$P(\text{data}\mid\theta) = \binom{10}{8}\theta^8(1-\theta)^2 = 45\,\theta^8(1-\theta)^2$:

$$P(\text{data}\mid 0.3) = 45(0.3)^8(0.7)^2 \approx 0.00145$$

$$P(\text{data}\mid 0.5) = 45(0.5)^8(0.5)^2 \approx 0.04395$$

$$P(\text{data}\mid 0.7) = 45(0.7)^8(0.3)^2 \approx 0.23347$$

**Step 2. Multiply each likelihood by its prior.**

$$0.3: \; 0.25 \times 0.00145 = 0.000362 \qquad 0.5: \; 0.50 \times 0.04395 = 0.02197 \qquad 0.7: \; 0.25 \times 0.23347 = 0.05837$$

**Step 3. Add the three results and rescale so they sum to 1.** The sum is
$0.000362 + 0.02197 + 0.05837 = 0.08070$. Dividing each term by this sum gives
the posterior:

$$P(0.3 \mid \text{data}) \approx 0.4\% \qquad P(0.5 \mid \text{data}) \approx 27.2\% \qquad P(0.7 \mid \text{data}) \approx 72.3\%$$

**Step 4. Read off the posterior mean.**

$$\mathbb{E}[\theta \mid \text{data}] \approx (0.3)(0.004) + (0.5)(0.272) + (0.7)(0.723) \approx 0.64$$

**What it means.** The candidate $\theta = 0.7$ started with only a 25% prior
share, but 8 heads out of 10 tosses is so much more likely under $\theta = 0.7$
than under the other candidates that it ends up holding 72.3% of the
posterior. The candidates 0.5 and 0.7 together hold about 99.6% of the
posterior probability, so $\{0.5, 0.7\}$ is a 95% credible set: it is more
likely than not that the coin's true bias is 0.7, but 0.5 has not been ruled
out. The posterior mean of 0.64 sits between the prior's guess of 0.5 and the
data's own estimate of $8/10 = 0.8$, which is the compromise the earlier
section described.

## Common mistakes

- **Treating the posterior mean as a fact rather than a summary.** It is a
  single number that compresses a whole distribution of belief, not a
  measurement. Different priors give different posterior means from the same
  data.
- **Reporting a posterior without saying what prior produced it.** The prior
  is part of the calculation. Leaving it out is like reporting an average
  without saying how many numbers went into it.
- **Assigning zero prior probability to a candidate out of laziness.** A
  candidate with 0% prior probability keeps 0% posterior probability forever,
  regardless of how well the data supports it. Leave room for values you think
  are unlikely, not impossible.
- **Confusing a credible interval with a confidence interval.** Saying "there
  is a 95% probability the parameter lies in this range" is only correct for a
  credible interval. A confidence interval earns its 95% from repeated
  sampling, not from a probability statement about the parameter.
- **Forgetting that the posterior is only as good as the model behind it.** If
  the true bias is not one of your candidate values at all, no amount of data
  fixes that. The posterior can only redistribute belief among the candidates
  you allowed.

## Stepping up

This tier worked with three candidate values because a table is arithmetic
you can check by hand. Real problems rarely offer a short list of candidates:
the coin's bias could be any value between 0 and 1, and a doctor's treatment
effect could be any real number. The undergraduate tier replaces the table
with a probability density over every possible value, turns the sum in Bayes'
theorem into an integral, and shows a handful of prior-and-data pairings,
called conjugate families, where that integral has an exact answer instead of
needing to be approximated. The compromise between prior and data that showed
up as arithmetic here becomes a precise weighted average there.
