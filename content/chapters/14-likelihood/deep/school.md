---
tier: school
minutes: 15
sources:
  - title: "MIT 18.05 Introduction to Probability and Statistics, Spring 2022 (maximum likelihood estimates)"
    url: "https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/"
  - title: "Stigler (2007), The epic story of maximum likelihood"
    url: "https://arxiv.org/abs/0804.2996"
  - title: "Cambridge Part IB Statistics, lecture notes (Dexter Chua's transcription)"
    url: "https://dec41.user.srcf.net/notes/IB_L/statistics.pdf"
  - title: "Wasserman, All of Statistics, companion page"
    url: "https://www.stat.cmu.edu/~larry/all-of-statistics/"
---

## The Poisson rule, derived and used

The core tier stated that the maximum likelihood estimate of a Poisson mean is
the sample average, $\hat\lambda = \bar x$, without showing the steps. The steps
are the same four as for the coin, and they are worth doing once by hand.

A helpline records how many calls arrive in each of twelve ten-minute slots
during a quiet afternoon: 3, 1, 4, 2, 0, 3, 5, 2, 3, 1, 2, 4. The manager models
the count in each slot as Poisson with an unknown average $\lambda$ calls per
slot, and wants the value of $\lambda$ that makes these twelve counts least
surprising.

**Step 1: write the likelihood.** The Poisson probability of a count $x$ is
$e^{-\lambda}\lambda^x / x!$. The slots are independent, so the probability of
all twelve counts together is the product of twelve such terms:

$$L(\lambda) = \frac{e^{-\lambda}\lambda^{3}}{3!} \times \frac{e^{-\lambda}\lambda^{1}}{1!} \times \dots \times \frac{e^{-\lambda}\lambda^{4}}{4!} = \frac{e^{-12\lambda}\,\lambda^{30}}{3!\,1!\,4!\cdots 4!}$$

The twelve factors $e^{-\lambda}$ combine into $e^{-12\lambda}$, and the powers of
$\lambda$ add up to the total count, $3 + 1 + \dots + 4 = 30$. The denominator
does not contain $\lambda$, so, like the $\binom{n}{x}$ in the coin example, it
cannot move the peak.

**Step 2: take logarithms.**

$$\ell(\lambda) = -12\lambda + 30\ln\lambda - \ln(3!\,1!\,4!\cdots 4!)$$

**Step 3: differentiate and solve.**

$$\ell'(\lambda) = -12 + \frac{30}{\lambda} = 0 \quad\Longrightarrow\quad \hat\lambda = \frac{30}{12} = 2.5$$

**Step 4: check it is a maximum.** The second derivative is
$\ell''(\lambda) = -30/\lambda^2$, which is negative for every $\lambda > 0$.
The curve bends downward everywhere, so the single point where the slope is
zero is the top.

The same steps with $n$ counts totalling $\sum x_i$ give
$\ell'(\lambda) = -n + \sum x_i/\lambda$, so $\hat\lambda = \sum x_i / n = \bar x$
in general. The following table checks the answer the way the core tier's coin
table did, leaving out the constant that does not depend on $\lambda$.

| $\lambda$ | $-12\lambda + 30\ln\lambda$ |
|---|---|
| 2.0 | $-3.206$ |
| 2.5 | $-2.511$ |
| 3.0 | $-3.042$ |
| 3.5 | $-4.417$ |

The value at 2.5 is the largest. The estimate means the helpline should plan for
about 2.5 calls per ten-minute slot, or 15 an hour, when it decides how many
people to put on the phones.

## Counting fish: a likelihood you maximise without calculus

Not every unknown can be differentiated. Sometimes the parameter is a whole
number, and the likelihood idea still works, because all it needs is a way to
compare candidates.

An ecologist wants to know how many fish, $N$, live in a pond. She catches 60
fish, tags them, and releases them. A week later she catches 45 fish and finds
that 7 of them carry tags. If the pond holds $N$ fish, of which 60 are tagged,
the chance that a random catch of 45 contains exactly 7 tagged fish is a
combinations problem of the kind you met in class 11:

$$L(N) = \frac{\binom{60}{7}\binom{N - 60}{38}}{\binom{N}{45}}$$

The top counts the ways to pick 7 of the tagged fish and 38 of the untagged
ones, and the bottom counts all possible catches of 45. This is the likelihood:
the data (60, 45, 7) are fixed, and $N$ is the candidate you vary.

You cannot differentiate with respect to a whole number, but you can compare
neighbours. Divide $L(N)$ by $L(N-1)$ and simplify the binomial coefficients:

$$\frac{L(N)}{L(N-1)} = \frac{(N - 60)(N - 45)}{N\,(N - 60 - 45 + 7)}$$

The likelihood rises while this ratio is at least 1. Cross-multiplying and
cancelling the terms that appear on both sides leaves the condition
$60 \times 45 \ge 7N$, that is $N \le 2700/7 \approx 385.7$. So $L(N)$ climbs up
to $N = 385$ and falls after it. The maximum likelihood estimate is $\hat N = 385$
fish.

The same argument in general, with $T$ tagged fish, a second catch of $c$, and
$r$ recaptured, gives $\hat N$ as the largest whole number that does not exceed $Tc/r$. The idea
behind it is sensible: the tagged fraction of your second catch, $r/c$, should
match the tagged fraction of the pond, $T/N$.

The likelihood also warns you how much to trust the answer. Its value is
0.1723 at $N = 380$, 0.1724 at $N = 385$, and 0.1723 at $N = 390$. The peak is
almost flat. With only 7 recaptured fish, the data barely prefer 385 to its
neighbours, and a careful ecologist would report a range rather than a single
number.

## Why logarithms, in numbers

The core tier gave two reasons to maximise $\ln L$ instead of $L$: the peak
does not move, and sums are easier than products. Both reasons have a concrete
face.

**The algebra.** Differentiate the coin likelihood $p^7(1-p)^3$ directly and you
need the product rule:

$$\frac{d}{dp}\big[p^7(1-p)^3\big] = 7p^6(1-p)^3 - 3p^7(1-p)^2 = p^6(1-p)^2\,\big(7(1-p) - 3p\big)$$

Setting the last bracket to zero gives $7 = 10p$, so $p = 0.7$, the same answer.
With two factors this is manageable. With the twelve Poisson factors, or a
thousand, the product rule becomes hopeless, while the logarithm turns the
thousand factors into a thousand terms that you differentiate one at a time.

**The arithmetic.** Suppose you toss a coin 1000 times and see 520 heads. At
$p = 0.52$,

$$\ln L = 520\ln 0.52 + 480\ln 0.48 \approx -692.3$$

so $L \approx e^{-692.3} \approx 2 \times 10^{-301}$. A computer stores ordinary
decimal numbers only down to about $10^{-308}$. Double the data to 2000 tosses
with 1040 heads, and $L$ is about $10^{-601}$, which the computer rounds to
exactly 0. At that point every candidate $p$ has likelihood "0", and the
comparison is lost. The logarithm, about $-1384.7$, is an ordinary number.
Statistical software always works with $\ln L$ for this reason.

## How sharp is the peak: 10 tosses against 100

Two coins can give the same estimate with very different certainty. One coin
shows 7 heads in 10 tosses, and another shows 70 heads in 100 tosses. Both give
$\hat p = 0.7$.

To compare the two curves fairly, divide each likelihood by its own peak value.
This **relative likelihood** equals 1 at $\hat p$ and says how much less
probable the data are under any other candidate. The following table gives its
value at two candidates for each coin.

| Candidate $p$ | 7 heads in 10 tosses | 70 heads in 100 tosses |
|---|---|---|
| 0.7 | 1 | 1 |
| 0.6 | 0.806 | 0.115 |
| 0.5 | 0.439 | 0.000267 |

With 10 tosses, a fair coin makes your data about 44% as probable as the best
candidate does, so $p = 0.5$ remains very believable. With 100 tosses, a fair
coin makes the data about 3700 times less probable than $p = 0.7$ does, and it
is no longer a serious candidate. More data makes the likelihood curve narrower
around its peak. The undergraduate tier measures that narrowness with the
second derivative of $\ln L$ at the peak, which it calls the observed
information, the sample version of the Fisher information.

## Three confusions worth untangling

Each of the following mistakes comes from treating the likelihood as something
it is not.

**"The likelihood is the probability that $p$ is correct."** It is not. For 7
heads in 10 tosses, the area under $L(p) = p^7(1-p)^3$ from $p = 0$ to $p = 1$
is $1/1320 \approx 0.00076$, nowhere near 1. If you include the factor
$\binom{10}{7} = 120$, every height is multiplied by 120 and the area becomes
$120/1320 \approx 0.091$, still not 1, while the peak stays at 0.7. Only the
*shape* of $L$ carries information. Turning it into probabilities for $p$
needs a starting belief about $p$, which is the Bayesian approach of
[The Bayesian account](/book/17-the-bayesian-account).

**"The maximum likelihood estimate is always a sensible value."** A small
sample can put the maximum on the edge. Five tosses with no heads give $\hat p = 0/5 = 0$,
which says heads is impossible. That is the correct maximum of $(1-p)^5$, and it
is a poor summary of five tosses. The peak's location is only half the story,
and the previous section's sharpness is the other half.

**"The maximum likelihood estimate is always unbiased."** Often it is not. For a
normal sample, the maximum likelihood estimate of the variance divides by $n$,
not $n - 1$, and [What makes an estimator good](/book/13-what-makes-an-estimator-good)
showed that dividing by $n$ is biased low. Maximum likelihood answers "which
value makes the data least surprising", and that is a different question from
"which recipe is right on average".

## Try it yourself

A driving school records how many attempts each of ten learners needed to pass
the test: 2, 1, 3, 1, 5, 2, 1, 2, 3, 1. Model each learner's attempts as
independent tries with the same pass probability $p$, so the probability of
passing on attempt $x$ is $(1-p)^{x-1}p$: fail $x - 1$ times, then pass. Answer
the following three questions:

1. Write the likelihood $L(p)$ for all ten learners and simplify it.
2. Find $\hat p$ by taking logarithms and differentiating.
3. Check your answer against $p = 0.45$ and $p = 0.5$.

Work it out before you read on.

**Answer.** The ten learners needed 21 attempts in total, of which 10 were
passes and 11 were failures. Multiplying the ten probabilities gives
$L(p) = p^{10}(1-p)^{11}$. Then $\ell(p) = 10\ln p + 11\ln(1-p)$ and

$$\ell'(p) = \frac{10}{p} - \frac{11}{1-p} = 0 \quad\Longrightarrow\quad 10(1-p) = 11p \quad\Longrightarrow\quad \hat p = \frac{10}{21} \approx 0.476$$

That is one pass per $\bar x = 2.1$ attempts, so $\hat p = 1/\bar x$. The
log-likelihood is about $-14.532$ at $\hat p$, against $-14.561$ at 0.45 and
$-14.556$ at 0.5, so $\hat p$ beats both neighbours. The estimate says a
learner at this school passes on a given attempt a little under half the time.

## Further reading

- [MIT 18.05, Introduction to Probability and Statistics](https://ocw.mit.edu/courses/18-05-introduction-to-probability-and-statistics-spring-2022/).
  Reading 10b, on maximum likelihood estimates, works through coin, light-bulb
  lifetime, uniform, and capture-recapture examples a step above
  this one.
- [Stigler, The epic story of maximum likelihood](https://arxiv.org/abs/0804.2996).
  A history of how the idea developed, from early attempts through Fisher's
  papers of the 1920s. Most of it reads well without the mathematics.
- [Cambridge Part IB Statistics notes](https://dec41.user.srcf.net/notes/IB_L/statistics.pdf).
  The section on maximum likelihood gives the Poisson and normal derivations in
  a few lines each, a good next step once this page is comfortable.
- [Wasserman, All of Statistics](https://www.stat.cmu.edu/~larry/all-of-statistics/).
  Chapter 9 introduces the likelihood function and its maximum at undergraduate
  level.
