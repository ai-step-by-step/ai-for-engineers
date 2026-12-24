---
area: ai-fundamentals
level: fundamental
last_reviewed: 2026-12-23
learn: "What it means that a model learns, what can go wrong in its training, and when a rule in code is better."
---

# How a model learns from examples

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/learning-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/learning-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/learning-dark.svg">
  <img src="assets/learning-light.svg" width="100%" alt="Technical drawing of learning in four steps, with deliveries as points: the distance and the minutes. 1, guess: a line passes under the points. 2, measure: a red stroke joins each point and the line. 3, adjust: two dials move from 0 to 12.5 minutes, and from 0 to 3.8 for each km. 4, use: for a new delivery of 6 km, the line says 35 minutes. In red, what each step means for you: it always gives a guess, it improves only what you measure, a step that is too large breaks it, and far from its examples it does not know.">
</picture>

**Before you start:** you can read Python. You do not need mathematics beyond a multiplication and a mean. For the idea without code, see [How does a machine learn?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/how-does-a-machine-learn.md)

**In short:** in a normal program you write the rule. In machine learning you write a formula with numbers that are not decided, called **weights**, and a way to measure the error. Then a program moves the weights until the error is low for your examples. That is the training. An LLM learns with this same method, with thousands of millions of weights and with text as its examples.

## Two weights, and forty deliveries

A fictional store wants to tell its customers how many minutes a delivery takes. It has 40 deliveries, with their distance and their time. The formula is a line:

```python
minutes = base + per_km * km      # base and per_km are the two weights
```

Nobody tells the program the values. It finds them with four steps, that you can see in the drawing:

```python
wrong = base + per_km * km - minutes        # 1 and 2: guess all the deliveries, and compare
base   -= step * 2 * mean(wrong)            # 3: how much did each weight add to the error?
per_km -= step * 2 * mean(wrong * km)       #    move it a little, the other way
```

And the fourth is to repeat. This method is called **gradient descent**: the gradient says, for each weight, in which direction the error grows, and the program goes the other way.

The error is the mean of `wrong ** 2`, and the step is 0.01:

| Round | Minutes to prepare | Minutes for each km | Error |
|------:|-------------------:|--------------------:|------:|
| 0 | 0.0 | 0.0 | 1,176.3 |
| 1 | 0.7 | 4.0 | 125.5 |
| 100 | 4.8 | 5.0 | 17.5 |
| 1,000 | 12.5 | 3.8 | 4.5 |
| 3,000 | 12.7 | 3.8 | 4.5 |

The examples are invented by a program, so here we know the true rule: 12 minutes to prepare, 4 for each km, and some luck. The training ends at 12.7 and 3.8. It is not exact, because it only saw 40 deliveries, and the luck of those 40 is also in them. With new deliveries, it is wrong by 2.6 minutes on average.

Look at round 1: the weight of the distance moved much more than the other. Its part of the error is multiplied by the km, so the same mistake moves it more. It does not mean that it is more important.

## The error decides what it learns

The program does not know what you want. It knows only the number that you ask it to lower. So the choice of that number is a decision about your product:

- **The square of the difference**, as here, punishes a large mistake much more than several small ones. One wrong record, such as a delivery of 900 minutes, can move the whole line.
- **The absolute difference** gives the same importance to each minute.
- **Neither of them knows your customers.** To arrive 15 minutes later than you said is worse than 15 minutes sooner. If that matters, the error has to say it.

## The size of the step

The gradient gives a direction, and you decide how far to move. This number is called the **learning rate**, and it is the first one to look at when a training goes wrong.

<!-- web: steps -->

With 0.03 the error does not go down slowly: it grows in each round, until the numbers have no sense. The difference with 0.025, which works, is small. So when a training "explodes", try a smaller step before you look for a more complicated reason.

## What the model has at the end

After the training, all the examples can be deleted: the model is only two numbers. That explains things that you will see in much larger models:

- **It does not look up its examples.** It cannot tell you which delivery taught it something.
- **To correct one fact, you cannot edit a line.** You train again, or you give the fact from outside, as in [RAG](../../architectures/basic-rag/README.md).
- **It answers far from its examples.** Ours saw deliveries up to 10 km. Ask it for 60 km and it says 240 minutes, with the same confidence.
- **It does not learn while you use it.** Its weights change only if somebody trains it again.

## Examples with an answer, and without one

| Way | What the examples have | In this handbook |
|-----|------------------------|------------------|
| **Supervised** | An input and its right answer, that a person or the past gave | These deliveries |
| **Self-supervised** | Only data. A part is hidden, and that part is the answer | [A model that predicts the next word](../transformers/create-a-small-one.md#the-exercise-repeated-400-times) |
| **With rewards** | The model tries, and something gives points to the result | A part of [how an assistant is trained](../transformers/from-text-to-assistant.md) |
| **Without answers** | Only data, to find groups or strange cases | To group tickets by [their embeddings](../../architectures/basic-rag/types-of-embeddings.md) |

The first three move weights to improve a number, and some of the last ones do too. What changes is where the right answer comes from, and that is usually the part that takes most of the work.

**Try it:** in sections 2 and 3 of [level-1-learn.ipynb](example/level-1-learn.ipynb), train the line, break it with a large step, and see what one wrong record does.

## Architecture decision: a rule, a trained model, or an LLM?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **A rule in code** | You can write it, and people must be able to explain it | It does not find what you did not think of | The rule has many exceptions, and nobody dares to change it |
| **A model that you train** | You have examples with their real result, and the input is numbers or categories | You need data, tests, and a new training when the world changes | It does not pass the rule that you already have |
| **An LLM that already exists** | The input is text or images, and you have few examples | Slower, and it can change its answer. See [Use, adapt, or train](../transformers/use-adapt-or-train.md) | The task is always the same, there are many cases, and you now have examples |

**A starting point:** the rule. It works from the first day, and later it is the number that a model has to pass. A guide written with the experience of Google starts with the same advice: do not be afraid to launch without machine learning [[1]](#references).

**Signs that a model is not the answer:** nobody can say what the right result is, or the result is only known after months, or the store already decides it with a policy.

## Ask your agent

```text
Read concepts/learning/README.md in github.com/ai-systems-atlas/ai-for-engineers.
I want to predict [what] from [the data that I have]. Before you train anything, tell me:
which examples with a real result I have, how many, and from which dates;
which number the training should lower, and which mistakes it punishes most;
and a rule in code to compare with. Then write only the rule, and measure it.
```

**Check its work:** the data must exist at the moment of the prediction, and not after: see [a column that knows the future](did-it-learn.md#a-column-that-knows-the-future). If it goes directly to a neural network, ask for the result of the rule.

## Check that you understood

1. The error grows in each round. What do you change first?
2. Your store moved to a warehouse where it takes 5 minutes to prepare an order. What does the model say tomorrow?
3. You delete the 40 deliveries after the training. What can the model still do?

<details>
<summary><b>Answers</b></summary>

1. The size of the step. Make it 10 times smaller, and look at the first rounds again.
2. The same as today: about 12.7 minutes to prepare. Its weights are the old warehouse, until you train it with new deliveries.
3. All that it did before. It uses only its two weights. But you can no longer train it again, or find out why it learned something strange.

</details>

## The path

One level, and three ways to use it: read a page, try it in the notebook, or build with your coding agent.

### Level 1: learn

1. **How a model learns from examples.** You are here
2. **[What a neural network adds](neural-networks.md).** Rules that no line can follow, and the price of more neurons
3. **[Did it learn, or does it remember?](did-it-learn.md)** Why 99% can be a bad sign

**Try it:** the notebook [level-1-learn.ipynb](example/level-1-learn.ipynb) trains the line and the network in seconds, without a graphics card and without an account.

**Build it:** ask your agent: "Follow concepts/learning/[AGENTS.md](AGENTS.md) to find out if a trained model helps with: [task]."

## References

1. Google, [Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml). Its first rule.

*The numbers come from our run of [learn.py](example/learn.py), with [measure.py](../../site/simulators/learning/measure.py). The deliveries are invented. The recommendations without a source are ours.*

---

**Level 1.** Next: [What a neural network adds](neural-networks.md)
