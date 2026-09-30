---
tier: school
minutes: 11
sources:
  - "12.pdf ch. 9"
questions:
  - q: "Two agronomists test the same fertiliser at the same 5% false-alarm rate. One rejects the no-effect hypothesis whenever the yield differs from the usual amount, in either direction. The other rejects it only when the yield is unusually high, because the fertiliser cannot lower yield. Which test is more likely to catch a genuine increase, and why?"
    a: "The one-sided test, the one that only checks for an increase. Because chemistry rules out a decrease, spending any of the 5% false-alarm budget on watching for a drop is wasted. The one-sided test spends the whole budget on the increase side, which sets a lower bar for rejecting and so catches a real increase more often at the same overall false-alarm rate."
  - q: "What is the difference between the significance level of a test and its power?"
    a: "The significance level is how often the test raises a false alarm when nothing is actually going on — you choose this number, usually 0.05, before collecting data. Power is how often the test correctly detects an effect that is really there. Two tests can share the same significance level and have very different power, which is exactly the comparison this chapter is about."
  - q: "In words, what does a likelihood ratio measure?"
    a: "It compares two explanations for the data you actually collected: how probable that data would be if the effect were real, against how probable it would be if nothing had changed. A large ratio means the data fits the 'real effect' story far better than the 'nothing changed' story, and that is the evidence a test acts on."
  - q: "A researcher increases the significance level from 0.05 to 0.10 and finds the test now has higher power. Has the researcher found a better test?"
    a: "Not for free. Raising the significance level does increase power, but it also raises the false-alarm rate from 5% to 10%, so the comparison is no longer fair. A test is only meaningfully more powerful than another if both hold the same significance level. Comparing power at two different significance levels answers a different question than the one this chapter asks."
---

A fertiliser company has a new product it believes raises average crop yield
above the usual 100 kilograms per plot. Two agronomists design a trial to
check the claim, and both agree to allow a false alarm — declaring the
fertiliser works when it does not — no more than 5% of the time. Working from
the same data and the same false-alarm rate, they still end up with two
different decision rules, and one of those rules is genuinely better than the
other. This chapter is about what "better" means here and how you would spot
it.

## The idea

The previous chapter gave you the machinery for a single test: state a null
hypothesis, fix a false-alarm rate, and decide when the evidence is strong
enough to reject the null. It never asked whether the particular rejection
rule you chose was the best one available. It is not the only rule that holds
the false-alarm rate you picked, and the other rules that hold the same rate
do not all catch a real effect equally often.

Call the rate at which a test correctly detects a real effect its **power**.
Power is not the same number as the false-alarm rate. The false-alarm rate is
something you choose in advance, usually 5%, and it applies when the null
hypothesis is true. Power applies when the null hypothesis is false, and it is
the rate at which your rule notices.

Picture the fertiliser trial. One agronomist tests for a yield that differs
from 100 kilograms in either direction, because that agronomist wants to catch
anything unusual, good or bad. The other knows the fertiliser's chemistry
rules out a drop in yield, so that agronomist only tests for an increase.
Both fix the false-alarm rate at 5%. The one-sided agronomist puts the entire
5% budget on the side where the real effect could actually show up, which
lets a smaller increase count as evidence. The two-sided agronomist splits the
budget between two directions, one of which can never happen, and so needs a
bigger increase before rejecting. At the same false-alarm rate, the one-sided
test catches a genuine increase more often. That gap in how often two tests
with the same false-alarm rate catch a real effect is the whole subject of
this chapter.

There is a second, deeper idea behind why some tests do better than others.
Every test is, underneath, comparing two stories about where the data came
from: the null story and the alternative story. A natural way to judge the
evidence is to ask how much more probable the data you saw is under the
alternative story than under the null story. That comparison is called a
**likelihood ratio**, and a test built directly from it turns out to squeeze
the most power out of a given false-alarm rate. You do not need the formula
for this idea to land: "how much more likely is what I saw, under one story
than the other" is the whole thought.

## The formulas you need

Write $\bar x$ for the sample mean, $\mu_0$ for the value the null hypothesis
names, $\sigma$ for the population standard deviation, assumed known here, and
$n$ for the sample size.

The test statistic, which measures how many standard errors $\bar x$ sits from
$\mu_0$:

$$Z = \frac{\bar x - \mu_0}{\sigma/\sqrt{n}}$$

A **one-sided** rule, used when only an increase is possible, rejects the null
when $Z$ exceeds the critical value $z_\alpha$ for the chosen false-alarm rate
$\alpha$. For $\alpha = 0.05$, $z_\alpha = 1.645$.

A **two-sided** rule rejects the null when $Z$ is far from zero in either
direction, using the critical value $z_{\alpha/2}$, which puts a smaller tail
probability on each side. For $\alpha = 0.05$, $z_{\alpha/2} = 1.96$, which is
larger than $z_\alpha$ and so harder to exceed.

**Power** against a specific alternative mean $\mu_1$ is the chance the rule
rejects the null when $\mu_1$, not $\mu_0$, is the truth:

$$\text{Power} = P(\text{reject } H_0 \mid \text{true mean is } \mu_1)$$

The **likelihood ratio** compares how probable the sample is under the
alternative against under the null, and a test rejects when this ratio is
large:

$$\Lambda = \frac{P(\text{data} \mid \mu_1)}{P(\text{data} \mid \mu_0)}$$

## A worked example

Take $\sigma = 10$ kilograms and a sample of $n = 25$ plots, so the standard
error is $\sigma/\sqrt{n} = 10/5 = 2$ kilograms. The null hypothesis is
$\mu_0 = 100$. Suppose the fertiliser genuinely raises the mean yield to
$\mu_1 = 104$, and compare the two rules against that true value.

**One-sided rule.** Reject when $\bar x$ exceeds
$100 + 1.645 \times 2 = 103.29$. If the true mean is 104, this cutoff sits

$$Z = \frac{103.29 - 104}{2} = -0.355$$

standard errors below 104, so the power is $P(Z > -0.355) \approx 0.64$: about
64%.

**Two-sided rule.** Reject when $\bar x$ exceeds
$100 + 1.96 \times 2 = 103.92$ (the lower tail contributes almost nothing
here, since a drop is unlikely when the true mean is 104). Against the true
mean of 104, this cutoff sits

$$Z = \frac{103.92 - 104}{2} = -0.04$$

standard errors below 104, giving power $P(Z > -0.04) \approx 0.52$: about
52%.

Both rules hold the same 5% false-alarm rate. The one-sided rule catches the
real 4-kilogram improvement about 64 times in 100 trials, and the two-sided
rule catches it about 52 times in 100. Knowing the direction of the effect in
advance and building that knowledge into the test is worth 12 percentage
points of power here, for free.

## Common mistakes

- **Treating a two-sided test as automatically the safer or more rigorous
  choice.** It is more cautious about a direction you have already ruled out,
  and that caution costs power you could have kept.
- **Choosing the test's direction after looking at the data.** The direction
  has to come from outside knowledge, such as the fertiliser's chemistry,
  decided before you collect the sample. Picking the direction that matches
  whichever way the sample happened to lean invalidates the false-alarm rate.
- **Assuming a test that is more powerful in one comparison is more powerful
  in every comparison.** A test's power depends on which alternative is true,
  and a rule tuned for one kind of effect can lose to a different rule against
  a different effect.
- **Raising the significance level and calling the result a better test.** A
  bigger $\alpha$ does raise power, but it also raises the false-alarm rate.
  Comparing power only makes sense when both tests hold the same $\alpha$.
- **Forgetting that power grows with the sample size and the size of the real
  effect, not only with the choice of test.** A weak test with a large sample
  can out-detect a strong test with a small one.

## Stepping up

This tier showed you, with one comparison and no proof, that a one-sided test
can beat a two-sided test at the same false-alarm rate, and it described a
likelihood ratio in words as "how much more probable, under one story than the
other." The undergraduate tier proves that the likelihood-ratio rule is not
merely a good idea but the single most powerful test possible, for any pair of
exact hypotheses, at any chosen false-alarm rate. It also extends the ratio
into a general procedure, the likelihood ratio test, that works when a
hypothesis names a whole range of values rather than one exact number, which
is the situation nearly every real test actually faces.
