---
area: ai-fundamentals
level: fundamental
last_reviewed: 2026-12-23
learn: "What a neuron does, why a row of them can learn a rule that no line can, and how many are enough."
---

# What a neural network adds

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/neurons-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/neurons-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/neurons-dark.svg">
  <img src="assets/neurons-light.svg" width="100%" alt="Technical drawing of a neural network in four steps. 1, the rule: a map with the km and the kg of a parcel, divided into four squares; the late ones are light and far, or heavy and near. 2, one neuron: it multiplies the km and the kg by its weights, adds them, and gives nothing below 0. 3, a row: four neurons read the same two numbers, and an output joins them. 4, the result: with 8 neurons, the map that it learned is close to the four squares, and it is right in 88% of new parcels. In red, what each step means for you: no straight line divides this map, a neuron alone is a line, more neurons need more examples, and it does not tell you its rule.">
</picture>

**Before you start:** read [How a model learns from examples](README.md).

**In short:** a neuron multiplies its inputs by its weights, adds them, and lets the result pass only if it is above zero. One alone is a line. A row of them can fold that line, and so follow rules that nobody wrote. The training is the same as before: guess, measure, and move each weight a little. More neurons can learn more, and they also need more examples and are harder to explain.

## A rule that no line can follow

The store wants to know which parcels will arrive late. It has the distance and the weight of 400 parcels, and if they were late. We made the data with a rule that the network does not see:

- A **light** parcel goes by bike. It is late if it is **far**.
- A **heavy** one goes by van, and the van visits the far streets first. It is late if it is **near**.
- And 8% of the results change, because of things that the data does not have, such as rain.

So the weight alone says nothing, and the distance alone says nothing. What decides is **both together**. A weighted sum with two inputs can only divide the map with a straight line, and here it is right in 61% of the new parcels. To say always "on time" gives 49%.

## What a neuron does

```python
total  = km * w[0] + kg * w[1] + b      # a weighted sum
output = max(0, total)                  # below zero, nothing passes
```

The second line looks unimportant, and it is what makes the difference. Without it, a sum of sums is only another sum: a hundred rows of neurons would still be one straight line. With it, each neuron is silent in one part of the map and speaks in the other, so the border can have a fold. This piece is called the **activation function**, and this one is named *ReLU*.

<!-- web: neurons -->

<!-- moves -->

| Neurons | Weights | Right in 4,000 new parcels, with five random starts |
|--------:|--------:|-----------------------------------------------------|
| 0 | 3 | 61%, 61%, 61%, 61%, 61% |
| 2 | 9 | 77%, 77%, 71%, 79%, 63% |
| 4 | 17 | 67%, 87%, 87%, 88%, 88% |
| 8 | 33 | 88%, 88%, 90%, 87%, 89% |
| 32 | 129 | 88%, 86%, 86%, 88%, 86% |

- **About 92% is the ceiling,** because 8% of the results is luck. No network of any size can pass it, except by chance.
- **The start matters.** The weights begin with random numbers. With 4 neurons, one of the five trainings stayed at 67%. That is why a serious comparison trains several times and shows all the results.
- **32 are not better than 8.** The rule was already learned. The rest of the capacity goes to [remember the surprises](did-it-learn.md).

## How the error arrives at each weight

The network guesses at the end, and most of its weights are at the start. To know the part of each one, the error goes back: from the output to the row of neurons, and from there to the inputs. It is called **backpropagation**, and it uses the chain rule of calculus. You can use a network without the next lines, so skip them if you want. In them, `p` is the probability of late: a last function, the *sigmoid*, turns the sum of the output into a number from 0 to 1. `inputs` has the parcels, `row` has what each neuron let pass, `w2` has the weights of the output, and `@` multiplies tables of numbers and adds:

```python
wrong = (p - late) / len(late)              # the output was too high, or too low
part_w2 = row.T @ wrong                     # the part of each weight of the output
back = outer(wrong, w2) * (row > 0)         # to each neuron: a silent one receives 0
part_w1 = inputs.T @ back                   # the part of each weight of the row
```

Libraries such as PyTorch do this for you: you write only the way forward. The example also gives each weight its own size of step, with a method named Adam, which is common in the training of neural networks [[1]](#references).

## From this network to an LLM

| | This one | GPT-2 small |
|---|---:|---:|
| Weights | 33 | 124 million |
| Input | 2 numbers | Up to 1,024 tokens, and [each one becomes 768 numbers](../transformers/README.md) |
| Output | The probability of late | A probability for each of 50,257 tokens |
| Rows of neurons, one after another | 1 | 12, with attention before each one |

The neurons are the same idea. In fact, 45.5% of the weights of GPT-2 are in rows like this one: they are the "feed-forward network" of each layer. What a transformer adds is a way for each token to look at the others.

With several rows, each one works with what the row before found, and not with the original data. This is what **deep** means in deep learning. It helps when the input has parts inside parts, as an image or a text. In a table with ten columns, it often does not help.

**You cannot read the rule.** Our network is right in almost all that can be known, and its 33 numbers do not say "bike" or "van". You can test what it does in cases that you choose, and that is different from an explanation. If somebody has the right to know why, for example in a credit or a job, decide first how you will answer.

**Try it:** in section 4 of [level-1-learn.ipynb](example/level-1-learn.ipynb), change the number of neurons and the start, and draw the map that each one learned.

## Architecture decision: which kind of model for a table?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **A weighted sum** (linear or logistic regression) | You need to explain each result, or you have few examples | It does not see combinations unless you write them, such as "light and far" | A tree wins by a margin that matters to you |
| **Trees**, many of them together: each one is a chain of yes or no questions, and they vote | Data in columns. A comparison of 45 public sets found them ahead of neural networks with about 10,000 examples [[2]](#references) | Harder to explain than one sum, and outside what they saw they repeat the nearest answer | Your data is text, image, or sound |
| **A neural network** | Text, image, sound, or many examples | More decisions, more examples, and more machines | You cannot show that it passes the trees |

**A starting point:** the weighted sum, and then trees, with a library that is already tested. We use a small network here because it can be read completely, and because LLMs are made of them. For the parcels of a real store, we would try trees before.

**If you know the reason, write it.** Here, a new column "light and far, or heavy and near" would let the simple sum find the rule. A person who knows the vans of the store can be worth more than a thousand neurons.

## Ask your agent

```text
Read concepts/learning/neural-networks.md and example/learn.py in github.com/ai-step-by-step/ai-for-engineers.
With my table [file], and the column [result]: compare three models, with the same new examples for all of them:
the most frequent answer, a weighted sum, and many trees together. Add a neural network only if I ask.
Train each one with five random starts, and show the five results, not the best one.
```

**Check its work:** look for one line with the most frequent answer. If a model gets 91% and to say always "no" gets 90%, it has learned very little. Ask how it chose the settings: if it used the same examples that it shows, see [Did it learn, or does it remember?](did-it-learn.md)

## Check that you understood

1. You put ten rows of neurons, and you forget the activation function. What can the network learn?
2. Your colleague shows 90% with 4 neurons, "after some attempts". What do you ask?
3. The network is right in 88% and you want 99%. Do you add neurons?

<details>
<summary><b>Answers</b></summary>

1. The same as a weighted sum: here, one straight line and 61%.
2. How many attempts, and the result of each one. With 4 neurons we got from 67% to 88%, only with a different start.
3. First ask if 99% is possible. Here 8% is luck, so what is missing is not in the network: it is a column that explains the luck, such as the rain.

</details>

## References

1. Kingma and Ba, [Adam: A Method for Stochastic Optimization](https://arxiv.org/abs/1412.6980).
2. Grinsztajn et al., [Why do tree-based models still outperform deep learning on tabular data?](https://arxiv.org/abs/2207.08815) It speaks of sets of medium size, around 10,000 examples.

*The numbers come from our run of [learn.py](example/learn.py), with [measure.py](../../site/simulators/learning/measure.py). The parcels and their rule are invented. The recommendations without a source are ours.*

---

**Level 1.** Previous: [How a model learns from examples](README.md) · Next: [Did it learn, or does it remember?](did-it-learn.md)
