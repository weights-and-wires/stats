---
tier: school
minutes: 10
sources:
  - "12.pdf ch. 7"
  - "Weiss ch. 1"
questions:
  - q: "Your school has 1,200 students. You measure the heights of 50 of them and get an average of 162 cm. Which number is the parameter and which is the statistic?"
    a: "The average height of all 1,200 students is the parameter. You never measured it, and it has one fixed value you do not know. The 162 cm you computed from 50 students is the statistic. It changes if you pick a different 50 students, which is exactly why it is a guess rather than an answer."
  - q: "A survey asks people at a cricket stadium whether they like cricket. Ninety-six per cent say yes. What is wrong with concluding that 96% of the city likes cricket?"
    a: "The sample is not representative of the city. People at a cricket stadium are there because they like cricket, so the sampling method itself favours a yes. This is bias, and it does not shrink when you interview more people at the stadium. A larger biased sample gives you a more precise estimate of the wrong number."
  - q: "You want to halve the standard error of your estimate of a population mean. By what factor must you multiply the sample size?"
    a: "By four. The standard error is $\\sigma/\\sqrt{n}$, so it falls with the square root of the sample size. Going from $n = 100$ to $n = 400$ halves it. This is why surveys stop at a few thousand people: past that point each extra person buys very little precision."
  - q: "Give one reason a census can be worse than a sample."
    a: "A census has to reach everybody, so it takes longer, costs more, and often has to accept lower-quality measurements to get through the work. A carefully measured sample of 2,000 people can beat a rushed count of a million, because the sample's error is random and shrinks predictably, while sloppy measurement produces bias that does not shrink at all."
---

Suppose your school principal asks how many hours a week the average student in
the school spends on sport. There are 1,200 students. You could ask all of
them, which takes weeks, or you could ask 50 of them, which takes an afternoon.
The second option feels like cheating. It is not, and this chapter is about why
not.

## The idea

Start with two words that get used loosely in conversation and precisely here.

The **population** is the whole group you want to know about. For the
principal's question, the population is all 1,200 students in the school. The
population is fixed. It has a real average number of sport hours, sitting there
whether anybody measures it or not.

The **sample** is the part of the population you actually measure. Your 50
students are a sample. The sample is not fixed: pick a different 50 and you get
a different set of numbers.

Now the two words that describe them.

A **parameter** is a number that describes the population. The average sport
hours across all 1,200 students is a parameter. There is exactly one value, and
you do not know it.

A **statistic** is a number computed from the sample. The average sport hours
across your 50 students is a statistic. You know it exactly, because you
computed it, and it is not the parameter.

The whole of statistics is the business of using a statistic you know to say
something about a parameter you do not.

### Why a sample can work

Here is the part that seems too good to be true. If you pick your 50 students
by a genuine chance mechanism, such as drawing 50 names from a hat holding all
1,200, then your sample is a **random sample**. Every student has the same
chance of being picked, and no student's inclusion changes another's in any
systematic way.

Random selection does something remarkable. It makes your error predictable.
You still do not know whether your particular 50 students happen to be sporty,
but you can calculate how often a random 50 would land far from the truth. That
calculation is what lets you say "the average is close to 6.2 hours, probably
within about half an hour", which is a far more useful sentence than "the
average of my 50 students was 6.2 hours".

### The two ways a sample goes wrong

Your estimate misses the parameter for two different reasons, and telling them
apart matters more than any formula in this chapter.

**Sampling error** is the ordinary luck of the draw. A random 50 students will
not have exactly the school's average. This error is unavoidable, it is random,
and it gets smaller as you measure more people.

**Bias** is a systematic tilt in how you chose the sample or made the
measurement. If you collect your 50 students by standing outside the sports
field at 4 p.m., your sample leans sporty. That tilt does not shrink if you
interview 500 students outside the sports field. You get a very precise estimate
of the wrong quantity.

Bias is the dangerous one, because more data hides it. Sampling error announces
itself as noise. Bias looks like a confident answer.

## The formulas you need

Write $N$ for the population size and $n$ for the sample size.

The population mean, a parameter, over values $x_1,\dots,x_N$:

$$\mu = \frac{1}{N}\sum_{i=1}^{N} x_i$$

The sample mean, a statistic, over the $n$ values you measured:

$$\bar x = \frac{1}{n}\sum_{i=1}^{n} x_i$$

The sample proportion, when each observation is a yes or a no and $x$ counts
the yes answers:

$$\hat p = \frac{x}{n}$$

The **standard error** of the sample mean, which measures how much $\bar x$
moves from sample to sample. Here $\sigma$ is the population standard
deviation, a parameter you usually have to estimate:

$$\operatorname{SE}(\bar x) = \frac{\sigma}{\sqrt{n}}$$

That last formula carries the chapter's main practical lesson. The $\sqrt{n}$
in the denominator means precision improves with the square root of effort.
Four times the sample gives you half the error, not a quarter of it.

## A worked example

A school of 1,200 students wants the average weekly sport hours. You draw 50
students at random and record their hours. The 50 values sum to 310, and their
standard deviation works out at 2.8 hours.

**Step 1.** Compute the sample mean.

$$\bar x = \frac{310}{50} = 6.2 \text{ hours}$$

**Step 2.** Estimate the standard error. You do not know $\sigma$, so use the
sample standard deviation $s = 2.8$ in its place.

$$\operatorname{SE}(\bar x) \approx \frac{2.8}{\sqrt{50}} = \frac{2.8}{7.07} = 0.40 \text{ hours}$$

**Step 3.** Read what that means. Your estimate of the school's average is 6.2
hours, and a typical sample of this size lands about 0.4 hours away from the
truth. So a claim of "somewhere near 6.2, give or take under an hour" is
defensible. A claim of "exactly 6.2" is not.

**Step 4.** Suppose the principal wants the error down to 0.2 hours. Set
$2.8/\sqrt{n} = 0.2$, so $\sqrt{n} = 14$ and $n = 196$. Four times the sample
size for half the error, exactly as the square root predicts.

The answer to give the principal: students average about 6.2 hours of sport a
week, and measuring 50 of them pins that down to within roughly half an hour.

## Common mistakes

- **Calling a large sample a good sample.** Size fixes sampling error and does
  nothing about bias. A self-selected online poll with 100,000 responses is
  weaker evidence than a random sample of 1,000.
- **Confusing the sample standard deviation with the standard error.** The
  standard deviation $s$ describes how spread out the individual students are.
  The standard error $s/\sqrt{n}$ describes how spread out the *average* would
  be across repeated samples. The second is smaller, and shrinks with $n$.
- **Treating the statistic as the parameter.** Writing $\mu = 6.2$ claims you
  measured all 1,200 students. Write $\bar x = 6.2$ and say what it estimates.
- **Sampling from the wrong population.** If the principal's question is about
  this school, a sample from three schools does not answer it. Define the
  population before you draw.
- **Forgetting the people who did not answer.** If 50 students were asked and
  38 replied, your sample is those 38, and they may differ from the 12 who did
  not. Non-response is a form of bias.

## Stepping up

This tier stated that random sampling makes your error predictable, and gave
you the standard error formula without saying where the $\sqrt{n}$ comes from
or why $\sigma$ may be replaced by $s$. The undergraduate tier derives both. It
also makes precise what "a random sample" means as a mathematical object: $n$
independent random variables sharing one distribution, which turns the sample
mean itself into a random variable with a mean and a variance you can compute.
That shift, from a sample as a list of numbers to a sample as a random object,
is the single step that makes the rest of the subject possible.
