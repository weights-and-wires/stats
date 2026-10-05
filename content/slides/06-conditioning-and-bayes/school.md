---
title: Conditioning and Bayes
subtitle: How should evidence change what you believe?
notes: |
  Today is about one skill: changing a probability when information arrives. By the end, you will be able to take a test result, a defect report, or a late arrival and say exactly how much it should move your belief, and you will see why a very accurate test can still leave you unsure.
---

# Introduction

A probability that cannot change when evidence arrives cannot learn.

Note:
Before any formula, I want you to feel the problem this chapter solves. It starts with a screening camp and one worrying test result.

### One positive result {#hook}

- A school screens all 1,200 students for a rare eye condition
- Almost nobody is expected to have it
- One student's five-minute test comes back **positive**

**The question:** how worried should that student be?

> [!QUESTION] Isn't that the test's accuracy, 99%?
> No. Accuracy answers a different question. By the end of today, you will see the answer here is 50%.

Note:
Start with the story, because everyone in the room has met a version of it: a medical screen, a fraud alert, a failed quality check. Ask the room to guess the answer before you show anything. Most people say "about 99 percent", and that guess is the misconception we will take apart. Leave the 50 percent hanging; we earn it in the worked example.

### What you already know {#already-know}

- A **sample space** is the set of every possible outcome
- An **event** is a set of outcomes, with a probability between 0 and 1
- Probabilities follow three rules, the axioms from the last chapter
- Missing piece: nothing in those rules changes when evidence arrives

> [!KEY]
> This chapter adds one idea, conditioning, and builds everything else from it.

Note:
Remind the audience that the previous chapter gave probability a fixed value for a fixed event. That account is silent about time and information. A doctor reading a test result, or a manager reading a defect report, is doing something those axioms cannot express. Conditioning is the missing operation, and the rest of today's tools follow from that one definition.

### The road ahead {#roadmap}

The following path takes you from one definition to the health camp answer:

```mermaid
flowchart LR
  A["Given that: conditional probability"] --> B["Independence"]
  B --> C["Total probability"]
  C --> D["Bayes' theorem"]
  D --> E["The health camp, worked"]
```

Note:
Walk through the path left to right. We define conditional probability first, then ask when information changes nothing, which is independence. Then we build an overall probability from pieces, and reverse it with Bayes' theorem. The last stop is the screening camp, worked in full with real numbers.

# Conditional probability and independence

Restricting your attention to a smaller world.

Note:
This section gives you the one definition the chapter rests on, and then the special case where extra information makes no difference at all.

## Given that

### A smaller world {#smaller-world book=s-the-idea video=given-that}

- Picture all outcomes as a rectangle; an event is a region inside it
- Told that $B$ happened? Discard everything outside $B$
- Ask what fraction of $B$ is also covered by $A$

$$P(A \mid B) = \frac{P(A \cap B)}{P(B)}, \qquad P(B) > 0$$

> [!KEY]
> Learning $B$ doesn't change the world. It changes which part of the world you're still considering.

Note:
You already use "given that" in daily speech: given that it is raining, take an umbrella. Read the formula aloud as "the probability of A given B". Stress the picture: the top counts what is in both A and B, and the bottom rescales so the smaller world adds up to one again. The condition that P of B is positive matters; we come back to it in the mistakes.

### Why the formula divides by P(B) {#glasses-table book=d-why-the-formula-divides-by-p-b}

A survey of 200 students in class 12 gives the following counts:

| | Glasses | No glasses | Total |
|---|---|---|---|
| Sport | 30 | 90 | 120 |
| No sport | 30 | 50 | 80 |
| Total | 60 | 140 | 200 |

$$P(\text{glasses} \mid \text{sport}) = \frac{30}{120} = \frac{30/200}{120/200} = 0.25$$

Note:
Tables make the definition concrete. Overall, 60 of 200 students wear glasses, which is 0.30. Told the student plays a sport, you are choosing only from the 120 in the first row, and 30 of those wear glasses, so 0.25. Dividing top and bottom by 200 turns the counts into exactly the formula from the last slide. Next, watch what happens if you swap the two conditions.

### Order matters {#order-matters book=d-why-the-formula-divides-by-p-b}

- $P(\text{glasses} \mid \text{sport}) = 30/120 = 0.25$: restrict to a row
- $P(\text{sport} \mid \text{glasses}) = 30/60 = 0.5$: restrict to a column
- Same 30 students on top, different world underneath

> [!QUESTION] Why does the direction matter so much?
> The two questions divide by different groups. "Almost every elephant has four legs" says nothing about how many four-legged animals are elephants.

> [!WARNING]
> Keep track of which event comes after the bar. Mixing them up is the most common error in this chapter.

Note:
This is the slide to slow down on. The numerator is the same 30 students in both cases, but the denominators are different groups, so the answers differ. The elephant example sticks: four legs given elephant is nearly 1, elephant given four legs is tiny. In the worked example, the test's 99 percent is the first kind of statement and the patient's question is the second kind.

## Independence

### When knowing B changes nothing {#independence book=s-the-idea video=independence}

**Independent** means $P(A \mid B) = P(A)$, or equivalently

$$P(A \cap B) = P(A)\,P(B)$$

Roll a fair die. $A$ = even, $B$ = more than 3.

- $P(A) = 1/2$
- Given $B$, the outcomes left are 4, 5, 6, and two are even: $P(A \mid B) = 2/3$
- Knowing $B$ shifts $A$, so they are **not** independent

Note:
Independence is the special case where the extra information is useless. The product form follows from the multiplication rule, P of A and B equals P of A given B times P of B. On the die, being told "more than 3" leaves 4, 5, and 6, and two of those three are even. So the probability moves from a half to two thirds, and the events are dependent. Next comes the confusion that catches almost everyone.

### Mutually exclusive is not independent {#exclusive-vs-independent book=s-the-idea}

```mermaid
flowchart TD
  Q["You learn that B happened"] --> M["Mutually exclusive: A becomes impossible"]
  Q --> I["Independent: P(A) is unchanged"]
  M --> R["Strong dependence"]
  I --> S["No dependence"]
```

> [!QUESTION] Can two events be both?
> Only if one has probability zero. Otherwise, no overlap means learning one rules out the other.

Note:
Mutually exclusive means the two events cannot happen together, so P of A and B is zero. People hear "separate" and think "independent", but the logic runs the other way. If A and B cannot both happen and you learn B did, A has dropped to probability zero, which is as large a change as there is. So mutually exclusive events depend on each other about as strongly as two events can.

# From pieces to Bayes

Build an overall probability from parts, then run the question backwards.

Note:
Two tools in this section. The law of total probability builds an overall chance from pieces. Bayes' theorem uses it to reverse the direction of conditioning, from effect back to cause.

## Total probability

### The factory tree {#factory-tree book=s-the-idea video=factory}

```mermaid
flowchart LR
  S["All bulbs"] -->|0.70| A["Machine A"]
  S -->|0.30| B["Machine B"]
  A -->|0.02| AD["Defective: 0.70 × 0.02 = 0.014"]
  B -->|0.06| BD["Defective: 0.30 × 0.06 = 0.018"]
```

$$P(\text{defective}) = 0.014 + 0.018 = 0.032$$

$$P(B) = \sum_{i=1}^{k} P(B \mid A_i)\,P(A_i)$$

Note:
Machine A makes 70 percent of the bulbs with a 2 percent defect rate, machine B makes 30 percent with a 6 percent rate. Multiply along each path that ends in "defective", then add the paths: 3.2 percent of all bulbs are defective. The general formula is the law of total probability. Stress the condition: the pieces must not overlap and must cover every case, so a forgotten third machine breaks the sum.

## Bayes' theorem

### Turning the question around {#bayes-flip book=s-the-idea video=bayes-flip}

A bulb on the shelf is defective. Did it come from machine A?

$$P(A \mid \text{def}) = \frac{P(A)\,P(\text{def} \mid A)}{P(\text{def})} = \frac{0.014}{0.032} \approx 0.44$$

- Numerator: the one path through A to "defective"
- Denominator: every path to "defective", from the last slide

> [!QUESTION] Is Bayes' theorem a separate law I must memorise?
> No. It is the definition of conditional probability applied twice, forwards and backwards, and divided through.

Note:
The manager knows the forward direction: a bulb from machine A is defective 2 percent of the time. The useful question at work runs backwards, from the effect you see to the cause you want. Machine A makes 70 percent of bulbs, but only about 44 percent of the defective ones, because its defect rate is lower. The denominator is the total-probability sum we built a moment ago.

### Which bus made you late? {#bus-example book=d-a-second-worked-example-which-bus-made-you-late}

Routes X, Y, Z are taken 50%, 30%, 20% of days and run late 5%, 10%, 20% of the time.

```mermaid
xychart-beta
  title "Before (line) and after (bars) a late arrival"
  x-axis ["Route X", "Route Y", "Route Z"]
  y-axis "Probability" 0 --> 0.6
  bar [0.263, 0.316, 0.421]
  line [0.5, 0.3, 0.2]
```

Note:
Multiply along each late path: 0.025 for X, 0.030 for Y, 0.040 for Z, totalling 0.095. Divide each by the total and you get the bars: about 0.26, 0.32, and 0.42, which add to 1. Before the late arrival, X was the best guess at 50 percent. After it, X is the worst guess. The evidence did not nudge the order; it reversed it, because route Z is late four times as often as X.

# The health camp, worked

Back to the student with the positive result.

Note:
We have every tool we need. Let's answer the opening question with numbers, and then see how the answer moves when the setting changes.

## The calculation

### Count 10,000 students {#screening-counts book=s-a-worked-example video=screening-counts}

Prevalence 1%. Sensitivity 99%. Specificity 99%.

```mermaid
flowchart TD
  P["10,000 students"] --> C["100 with the condition"]
  P --> H["9,900 without it"]
  C --> TP["99 test positive: true positives"]
  H --> FP["99 test positive: false positives"]
```

Note:
Define the two accuracy words as you go. Sensitivity is how often the test flags people who have the condition; specificity is how often it clears people who do not. Imagine 10,000 students so the arithmetic stays visible. One percent is 100 students, and 99 of them test positive. The 9,900 healthy students are wrongly flagged 1 percent of the time, which is another 99. Point at the two bottom boxes: they are the same size.

### The answer: 50% {#screening-answer book=s-a-worked-example video=screening-answer}

$$P(\text{condition} \mid \text{positive}) = \frac{99}{99 + 99} = \frac{99}{198} = 0.50$$

- The tiny sick group produces 99 true alarms
- The huge healthy group produces 99 false alarms
- A 99% accurate test gives a coin flip here

> [!QUESTION] So is the test useless?
> No. It moved the chance from 1% to 50%, a fiftyfold rise. The doctor orders a second, different test before treating.

Note:
Of 198 positive results, only 99 are real, so the answer is one half. This is not an arithmetic trick or a flaw in the test. It is what a rare condition and an imperfect test produce together. Stress the takeaway for work: a fraud model or a security alert with high accuracy can still be wrong half the time when the thing it hunts is rare.

### Same test, different town {#prevalence-curve book=d-same-test-different-town}

The same 99%/99% test, with the share of people who have the condition varied:

```mermaid
xychart-beta
  title "P(condition given positive) against prevalence"
  x-axis "Prevalence" ["0.1%", "0.5%", "1%", "2%", "5%", "10%", "20%", "50%"]
  y-axis "Probability" 0 --> 1
  line [0.09, 0.332, 0.5, 0.669, 0.839, 0.917, 0.961, 0.99]
```

> [!QUESTION] Why do doctors test people with symptoms first?
> Symptoms raise the starting probability, and a higher starting point makes every positive result more trustworthy.

Note:
The test is identical at every point; only the prevalence changes. At 0.1 percent, the kind of rate a rare condition has in the general public, fewer than one positive in ten is real. At 10 percent, the kind of rate among patients a doctor already suspects, more than nine in ten are real. That is why the same positive result means more from a specialist clinic than from a random screening camp.

### A second test changes everything {#second-test book=d-a-third-worked-example-when-a-second-test-changes-everything}

Prevalence 2%, sensitivity 90%, specificity 95%:

```mermaid
xychart-beta
  title "P(condition) as positive results arrive"
  x-axis ["Before testing", "One positive", "Two positives"]
  y-axis "Probability" 0 --> 1
  bar [0.02, 0.269, 0.869]
```

> [!QUESTION] Does this assume anything?
> Yes: the two tests make mistakes independently. If one medicine fools both, 87% is too high.

Note:
Per 10,000 adults, 180 true and 490 false positives give about 27 percent after one test. Only those 670 people take the second test: 162 true and 24.5 false positives remain on average, giving about 87 percent. The second test has the same accuracy but is applied to a group where the condition is far more common. Yesterday's answer becomes today's starting point.

## Traps

### Common mistakes {#mistakes book=s-common-mistakes video=mistakes}

- **Swapping the direction**: sensitivity is not the patient's probability
- **Exclusive versus independent**: nearly opposite ideas
- **Accuracy alone**: how rare the condition is matters equally
- **Bad pieces**: total probability needs pieces that don't overlap and cover everything
- **Dividing by zero**: $P(A \mid B)$ is undefined when $P(B) = 0$

Note:
These five mistakes cover almost every wrong answer I have seen on this topic. The first and third are the ones that matter most outside the classroom, in medical, forensic, and fraud evidence. The last one is a reminder that "given that B happened" is only a meaningful question if B can happen. Then move to the summary.

# Summary

What to carry out of the room.

Note:
Let's pull the threads together: the ideas, the formulas, a guide for choosing the tool, and where the course goes next.

### Key ideas {#summary book=s-stepping-up video=where-next}

- Conditioning restricts attention to the part of the world you still consider
- Independent: knowing one event changes nothing about the other
- Mutually exclusive events are strongly **dependent**
- Total probability adds the pieces, weighted by how likely each piece is
- Bayes' theorem reverses the conditioning
- A rare condition can make an accurate test weak

Note:
Read these as six sentences the audience should be able to say back to you. If someone remembers only one, make it the last: the starting probability matters as much as the test. Every one of these ideas came from the single definition of conditional probability.

### Formulas to remember {#formulas book=s-the-formulas-you-need}

| Rule | Formula |
|---|---|
| Conditional | $P(A \mid B) = P(A \cap B)/P(B)$ |
| Multiplication | $P(A \cap B) = P(A \mid B)\,P(B)$ |
| Independence | $P(A \cap B) = P(A)\,P(B)$ |
| Total probability | $P(B) = \sum_i P(B \mid A_i)\,P(A_i)$ |
| Bayes | $P(A_i \mid B) = P(B \mid A_i)\,P(A_i) / P(B)$ |

Note:
Five lines, and the first one generates the other four. The multiplication rule is the definition rearranged. Independence is the multiplication rule when the condition changes nothing. Total probability adds up multiplication rules, and Bayes divides one path by the total. The pieces in the last two rows must not overlap and must cover every case.

### Which tool when {#which-tool}

```mermaid
flowchart TD
  Q["What do you want?"] --> A["Chance of A inside a known B"]
  Q --> B["Overall chance from several sources"]
  Q --> C["Cause, given an observed effect"]
  A --> A1["Conditional probability"]
  B --> B1["Law of total probability"]
  C --> C1["Bayes' theorem"]
```

Note:
Use this as a decision guide when a problem lands on your desk. If you know the smaller world and want a chance inside it, condition. If you have several sources and want the overall rate, add the weighted pieces. If you see an effect and want the cause, use Bayes, and remember the denominator is the total-probability sum.

### What comes next {#whats-next}

- So far, every question was about an **event**: defective or not, positive or not
- Most questions are about a **number** attached to the outcome
- Next chapter: **random variables**, a way to turn an uncertain outcome into a number you can calculate with

Note:
Events are a clumsy thing to calculate with. The number of defective bulbs in a box, or the number of days the bus is late in a month, are numbers attached to outcomes. The next chapter gives those numbers a name and a toolkit, and conditioning will be there in every step.
