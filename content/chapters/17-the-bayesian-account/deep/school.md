---
tier: school
minutes: 16
sources:
  - title: "NCERT Mathematics Part II, class 12, chapter 13 (Probability), section on Bayes' theorem"
    url: "https://ncert.nic.in/textbook/pdf/lemh207.pdf"
  - title: "MIT OCW 18.05, Reading 11: Bayesian updating with discrete priors"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class11-prep_pdf"
  - title: "MIT OCW 18.05, Reading 12a: Bayesian updating with odds"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class12-prep-a_pdf/"
  - title: "Johnson, Ott, and Dogucu, Bayes Rules!, chapter 2"
    url: "https://www.bayesrulesbook.com/chapter-2"
---

The core tier worked one coin with three candidate biases. This page explains
why the update table has the shape it has, so you could rebuild it without
the formula in front of you. It then works two more examples with
real-looking numbers, one of which splits the data into two batches, gives
you a problem to try before you read the answer, and takes apart the
confusions that trip up almost everyone meeting this idea for the first time.

## Why multiply, and why divide

Bayes' theorem in the core tier multiplies each prior by a likelihood and then
divides by a total. There is a way to see both steps with counting alone.

Go back to the core coin: candidate biases $0.3$, $0.5$, and $0.7$, with prior
probabilities $25\%$, $50\%$, and $25\%$. Imagine a bag holding $100{,}000$
coins mixed in exactly those proportions: $25{,}000$ coins with bias $0.3$,
$50{,}000$ with bias $0.5$, and $25{,}000$ with bias $0.7$. You pull one coin
out without looking, toss it ten times, and see eight heads. Which kind of coin
is it likely to be?

Toss every coin in the bag ten times and count how many of each kind show
exactly eight heads. A coin with bias $0.7$ does so with probability $0.23347$,
so about

$$25{,}000 \times 0.23347 \approx 5{,}837$$

of those coins show eight heads. The same calculation gives about $2{,}198$ of
the fair coins and about $36$ of the $0.3$ coins. That is the
**multiplication**: the number of coins of each kind (the prior) times the
fraction of that kind producing your data (the likelihood).

Next, throw away every coin that did not show eight heads, because your coin
did. About $36 + 2{,}198 + 5{,}837 = 8{,}071$ coins remain, and your coin is one
of them. The fraction of the survivors with bias $0.7$ is

$$\frac{5{,}837}{8{,}071} \approx 72.3\%$$

which is the posterior from the core tier. That is the **division**: you keep
only the worlds that agree with what you saw, and ask what share of them has
each candidate. The denominator in Bayes' theorem is the total number of
survivors, written as a probability.

This picture explains two facts that otherwise look like tricks.

**The binomial coefficient does not matter.** Every likelihood in the table
carries the same factor $\binom{10}{8} = 45$. Multiplying every row by 45 and
then dividing by a total that also carries 45 leaves the posterior unchanged.
You can drop any factor that is the same for every candidate.

**Only ratios matter, which gives the odds form.** Compare the two leading
candidates directly. Their prior odds are $25 : 50$, or $0.5$. The ratio of
their likelihoods is

$$\frac{P(\text{data} \mid 0.7)}{P(\text{data} \mid 0.5)} = \left(\frac{0.7}{0.5}\right)^{8}\left(\frac{0.3}{0.5}\right)^{2} \approx 5.31$$

and the posterior odds are the prior odds times that ratio:
$0.5 \times 5.31 \approx 2.66$. Check it against the table:
$72.3\% / 27.2\% \approx 2.66$. The ratio of likelihoods is called the
**likelihood ratio** or the **Bayes factor**, and this one line is Bayes'
theorem for two candidates:

$$\text{posterior odds} = \text{prior odds} \times \text{likelihood ratio}$$

If you have met Bayes' theorem in your class 12 textbook as a formula about
events $E_1, E_2, E_3$ that split the sample space, this is the same theorem.
The candidates play the part of the $E_i$, and "eight heads" plays the part of
the event $A$ that you observed.

## A second example: defective bulbs, in one batch or two

A shop buys LED bulbs from a supplier. From past orders, the owner believes
the supplier's defect rate $\theta$ is one of three values, with these prior
probabilities:

| Defect rate $\theta$ | 2% | 5% | 10% |
|---|---|---|---|
| Prior | 0.30 | 0.50 | 0.20 |

She tests $n = 50$ bulbs from a fresh delivery and finds $x = 4$ defective.

**Step 1. Likelihoods.** Using
$P(\text{data} \mid \theta) = \binom{50}{4}\theta^{4}(1-\theta)^{46}$:

$$P(\text{data} \mid 0.02) \approx 0.01455 \qquad P(\text{data} \mid 0.05) \approx 0.13598 \qquad P(\text{data} \mid 0.10) \approx 0.18090$$

**Step 2. Prior times likelihood.**

$$0.30 \times 0.01455 = 0.00437 \qquad 0.50 \times 0.13598 = 0.06799 \qquad 0.20 \times 0.18090 = 0.03618$$

**Step 3. Divide by the total.** The total is $0.10853$, so the posterior is
about $4.0\%$, $62.6\%$, and $33.3\%$ (the three round to $99.9\%$).

**Step 4. Posterior mean.**

$$\mathbb{E}[\theta \mid \text{data}] \approx 0.02(0.040) + 0.05(0.626) + 0.10(0.333) \approx 0.065$$

Read the result carefully, because it has a feature the coin example did not.
The candidate that explains the data best is $10\%$: it has the largest
likelihood. Yet $5\%$ is still the most probable candidate afterwards. The
likelihood for $10\%$ is only about $1.33$ times that for $5\%$, and the prior
favoured $5\%$ by a factor of $2.5$, so the prior wins this contest. The
posterior mean of $6.5\%$ sits between the prior mean ($5.1\%$) and the sample
proportion ($4/50 = 8\%$). The set $\{5\%, 10\%\}$ holds $96\%$ of the
posterior, so it is a 95% credible set, while $2\%$ has been all but ruled out.

**The same answer in two batches.** Suppose the owner had checked the bulbs in
two boxes of 25. The first box held 1 defective. Updating the prior with
$\binom{25}{1}\theta(1-\theta)^{24}$ gives a posterior of about $29.4\%$,
$58.0\%$, and $12.7\%$. She then treats that posterior as her prior for the
second box, which held 3 defectives, and updates with
$\binom{25}{3}\theta^{3}(1-\theta)^{22}$. The result is again $4.0\%$, $62.6\%$,
and $33.3\%$, exactly the one-batch answer.

This is not a coincidence. Each update multiplies by a likelihood, and
multiplication does not care about order or grouping. Two consequences
follow. Yesterday's posterior is the right prior for today's data, so
learning can run continuously as data arrives. And the method gives the same
answer however the data were split into batches, so long as the bulbs are
independent given $\theta$.

## A third example: a positive medical test

This is the application you are most likely to meet outside a classroom. A
disease affects $1\%$ of people who come for screening. The screening test
catches $95\%$ of people who have the disease (its sensitivity), and it
wrongly flags $10\%$ of people who do not (so its specificity is $90\%$). A
patient tests positive. How likely is it that they have the disease?

Here the unknown has only two candidate values, "disease" and "no disease",
and the prior is not anyone's opinion. It is the measured base rate, $1\%$.

**Counting.** Picture $10{,}000$ patients. About $100$ have the disease, and
$95$ of them test positive. About $9{,}900$ do not, and $990$ of them test
positive anyway. Of the $1{,}085$ positives, $95$ have the disease:

$$P(\text{disease} \mid \text{positive}) = \frac{95}{1{,}085} \approx 8.8\%$$

**Odds.** The prior odds of disease are $1 : 99$. The likelihood ratio of a
positive result is $0.95 / 0.10 = 9.5$. The posterior odds are
$9.5 : 99 \approx 0.096$, which is a probability of
$0.096 / 1.096 \approx 8.8\%$, the same answer by a shorter road.

**A second positive.** The doctor orders a second, independent test of the
same accuracy, and it is also positive. The posterior from the first test
becomes the prior for the second. In odds, multiply by $9.5$ again:

$$\frac{1}{99} \times 9.5 \times 9.5 = \frac{90.25}{99} \approx 0.912$$

which is a probability of $0.912 / 1.912 \approx 47.7\%$. Two positives take
the patient from $1\%$ to nearly even odds. This is why screening programmes
follow a positive screen with a confirmatory test, and why a single positive
from a test that sounds accurate still leaves disease unlikely when the
disease is rare. The step assumes the two tests make their mistakes
independently. Repeating the same test on the same sample can repeat the same
error, and then the second multiplication by $9.5$ is not justified.

## Try it yourself

Work this before reading the answer below it.

A teacher gives a student ten four-option multiple-choice questions on a
topic. From the teacher's experience, a student who knows the topic answers
each question correctly with probability $0.8$, and a student who is
guessing answers correctly with probability $0.25$. Before the quiz, the
teacher thinks there is a $60\%$ chance this student knows the topic. The
student gets 7 of the 10 right.

1. What is the posterior probability that the student knows the topic?
2. What is the probability that the student answers the next question
   correctly?
3. How small would the teacher's prior have to be for "guessing" to remain
   the more likely explanation after this score?

**Answer.** Here is the working for each part.

1. The likelihoods are $\binom{10}{7}(0.8)^7(0.2)^3 \approx 0.2013$ for
   "knows" and $\binom{10}{7}(0.25)^7(0.75)^3 \approx 0.0031$ for "guessing".
   Multiplying by the priors gives $0.6 \times 0.2013 \approx 0.1208$ and
   $0.4 \times 0.0031 \approx 0.0012$. Dividing by their total, $0.1220$,
   gives a posterior of about $99.0\%$ that the student knows the topic.
2. Weight each candidate's chance of a correct answer by its posterior
   probability: $0.8 \times 0.990 + 0.25 \times 0.010 \approx 0.794$. This is
   the posterior mean formula from the core tier. The posterior mean of a
   success probability is your forecast for the next trial, which is the most
   useful thing it does.
3. The likelihood ratio is $0.2013 / 0.0031 \approx 65$. "Guessing" stays more
   likely only if the prior odds for "knows" are below $1/65$, that is, if the
   prior probability of knowing the topic is below about $1.5\%$. A score of
   7 out of 10 is strong evidence, and only a very sceptical teacher would
   still doubt it.

## The classic confusions, one at a time

**The likelihood is not the posterior.** In the coin example,
$P(\text{data} \mid 0.7) \approx 0.233$. That number is not the probability
that the bias is $0.7$; the posterior says $72.3\%$. The likelihood answers
"if the bias were $0.7$, how probable is this data?", and the posterior
answers "given this data, how probable is a bias of $0.7$?". The medical
example shows the stakes. A test that catches $95\%$ of cases does not give a
positive patient a $95\%$ chance of disease; here the chance was under $9\%$.
Swapping the two conditional probabilities is called the prosecutor's fallacy,
after the courtroom version of the same mistake.

**Likelihoods do not add to 1 across the candidates.** For the coin,
$0.00145 + 0.04395 + 0.23347 \approx 0.279$. A likelihood is a probability of
the data, so the values that add to 1 are those for a single candidate across
all possible data, zero heads through ten. Across candidates, the numbers only
need to be compared. This is why the division step is needed at all.

**The posterior mean need not be a candidate.** In the bulb example the
posterior mean is $6.5\%$, which is not on the list of three values. It is a
summary of the whole posterior, and a forecast, not a claim that the defect
rate is $6.5\%$. The most probable single candidate is $5\%$, and the one that
explains the data best is $10\%$. Three different numbers answer three
different questions.

**"The data will overwhelm the prior" has two conditions.** With enough data,
the posterior piles up on the truth, but only if the truth was on your list
and had a prior probability above zero. Suppose the supplier's true defect
rate were $7\%$, which is not one of the candidates. With thousands of bulbs,
the posterior would pile up on $5\%$, the listed value whose long-run
behaviour is closest to $7\%$, and it would do so with great confidence. More
data sharpens the answer to the question you asked. It cannot repair a list
of candidates that left the truth out.

**A credible set with few candidates holds "at least" its level.** With three
candidates you cannot build a set holding exactly $95\%$. The bulb example's
credible set holds $96\%$, the coin example's holds $99.6\%$. Report the
probability the set actually holds.

**A credible set is not a confidence interval with a nicer sentence.** The
$8.8\%$ for the patient is a statement about this patient, given the base rate
and the test result. A confidence interval never makes a statement of that
kind, because it treats the unknown as a fixed number rather than as a
quantity with a distribution. When the prior is a measured base rate, as it
is here, almost everyone agrees the Bayesian sentence is the right one to say.
The arguments start when the prior is someone's judgement rather than a
measured frequency, which is the subject of the tiers above this one.

## Further reading

- [NCERT Mathematics Part II, chapter 13](https://ncert.nic.in/textbook/pdf/lemh207.pdf).
  The Bayes' theorem section states the theorem for a partition of events,
  the form this page connects to the update table, with solved examples in
  the board's style.
- [MIT OCW 18.05, Reading 11](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class11-prep_pdf).
  Builds the Bayesian update table with columns for hypothesis, prior,
  likelihood, and posterior, which is the table used throughout this page.
- [MIT OCW 18.05, Reading 12a](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/resources/mit18_05_s22_class12-prep-a_pdf/).
  Posterior prediction and the odds form of Bayes' theorem, with the
  Bayes factor as the multiplier.
- [Bayes Rules!, chapter 2](https://www.bayesrulesbook.com/chapter-2).
  A free online textbook whose second chapter works discrete priors with
  data in several short stories, one step beyond this page.
