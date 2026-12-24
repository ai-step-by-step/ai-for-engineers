---
area: generative-ai
level: intermediate
last_reviewed: 2026-12-23
learn: "When to use a model as it is, when to adapt it, and when to train one, with the same task done in eight ways."
---

# Use, adapt, or train from zero

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/ways-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/ways-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/ways-dark.svg">
  <img src="assets/ways-light.svg" width="100%" alt="Technical drawing of four ways to do the same task: send 40 messages to five teams. 1, use an LLM as it is, with the rules: 18 of 40 right. 2, use another type: put each message near the closest examples: 35. 3, adapt: 494 million weights do not change, and a correction of 0.1% learns from 100 examples: 36, 33, and 35 in three trainings. 4, train from zero, with only those 100 messages: 14. In red, what each way means for you: a new rule is one line, it needs examples of each label, you own a model and its versions, and 100 examples are too few.">
</picture>

**Before you start:** read [Create and train a small transformer](create-a-small-one.md) and [Types of transformers](types-of-transformers.md).

**In short:** start with a model that exists, and with a test. Change first what you ask, then the type of model, and only then the weights. In our task, 100 examples were far too few to train from zero (14 of 40 right). They were enough to compare messages with embeddings (35 of 40), or to adapt a small model (33 to 36). A model 3 times larger, with rules and only 10 examples in the prompt, got 33. The way with the largest model was not the best one, and it needed the fewest examples.

## The same task, in eight ways

A store has five teams, and each message has to go to one: `delivery`, `returns`, `repairs`, `billing`, or `sales`. There is a rule that the names do not say: an item that **arrives** broken goes to `returns`, and one that breaks **after some use** goes to `repairs`.

We wrote 100 messages with their team, 20 for each one, and 40 different ones for the test. The most simple answer, always the same team, gets 8 of 40.

| Way | Right, of 40 | What it needs |
|-----|------:|---------------|
| **Train from zero**: the [small transformer](create-a-small-one.md) with the 100 messages | 14, 16, 12 | The examples |
| **Use** a small LLM, with only the names of the teams | 10 | Nothing |
| **Use** the same one, with the rules of the store | 18 | The rules, written |
| **Use** the same one, with the rules and 10 examples | 18 | The rules and 10 examples |
| **Use** one 3 times larger, with the rules | 22 | The rules, and more memory and time |
| **Use** the larger one, with the rules and 10 examples | 33 | The rules, 10 examples, and more memory and time |
| **Use another type**: [embeddings](types-of-transformers.md), and the closest team | **35** | The examples |
| **Adapt** the small LLM, with the 100 examples | **36, 33, 35** | The examples, and 21 seconds of training |

*Where there are three numbers, we trained three times with other random starts.*

<!-- web: ways -->

What it teaches:

- **What the model already read is worth more than your 100 examples.** From zero, it has to learn from them what `kettle` and `refund` mean. The others already knew.
- **The rules helped a small model only in part.** It read that broken things after some use go to `repairs`, and it sent none of the 8 there. With the 10 examples it repaired that, and lost `sales`: the total did not move.
- **Rules and examples need a model that can use them.** The larger one got 22 with the rules, and 33 when it also saw 10 examples. The small one did not move. Test the prompt again when you change the model.
- **The type of model can matter more than its size.** The one for embeddings has 33 million weights, 15 times fewer than the LLM. It cannot write one word, and here nobody needs it to write.
- **The random start is part of the result.** With the same examples, the adapted model got 36, 33, and 35. If you train once and get 36, you do not have "a model of 90%".
- **With 40 messages, a difference of 1 or 2 says nothing.** Between the best ones, decide with the rest: what you have to maintain, and how long it takes.

With only 25 examples, 5 for each team, the embeddings got 30, and the adapted model 23. Fewer examples hurt more when they have to change weights.

## What it means to adapt

To train again all the weights of a large model needs a lot of memory. **LoRA** leaves them as they are, and adds to some layers a small correction, which is the only thing that learns [[1]](#references):

```python
def forward(self, x):
    return layer(x) + x @ down @ up * 2      # layer does not change. down and up learn
```

In our example, the model has 494 million weights and the correction has 540,672: 0.1%. The complete code is in [adapt.py](example/adapt.py). There are libraries for this, and methods that also compress the model while it is trained, so a larger one fits in one graphics card [[2]](#references).

**You take on more than a file:**

| Now you also have | Why |
|-------------------|-----|
| A set of examples to maintain | It is the source of the behavior. A wrong label is a wrong lesson |
| A training for each change | A new team, or a new rule, is a training and all the tests again. In a prompt, it is one line |
| A version that depends on another | The correction works only with that exact model |
| Changes that you did not ask for | We asked the adapted model for the capital of France. Before: "The capital of France is Paris." After, in two of the three trainings: "Paris". It learned to answer with one word, also there |

And it learns a behavior better than facts. For facts that change, give them in the context: see [Prompting, RAG, or fine-tuning](../../decisions/prompting-rag-or-fine-tuning.md).

**Try it:** in section 6 of [level-2-create.ipynb](example/level-2-create.ipynb), run these ways, read the messages where the best two do not agree, and decide.

## When does training from zero make sense?

It is rare for one team, and there are good reasons:

- **To learn,** as in [the page before](create-a-small-one.md). A small one, in minutes.
- **Your data is not text of people,** and no public model has read something similar: signals of a machine, or sequences of a laboratory. And you have a lot of it.
- **You must control all that it read,** by law or by contract.
- **It has to be very small,** for one narrow task inside a device.

"To know our documents" is not one of them. For that there is [RAG](../../architectures/basic-rag/README.md).

## Architecture decision: use, adapt, or train?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Use it**, with clear rules | You start, the rules change often, or you have few examples | Each call reads the rules. A small model can ignore them | You have written good rules, and a larger model fails too |
| **A larger or newer model** | The small one does not follow the rules | More time and resources in each call | It passes, and it is too slow for your volume |
| **Another type**, such as embeddings and examples | The output is a label, an order, or a search | It needs examples of each label, and it does not explain | The answer depends on a detail or on a step of reasoning |
| **Adapt it** | A narrow task, many calls, 100 or more good examples, and a test that shows the improvement | You own a model, with its data, its trainings, and its versions | The rules change each week, or the next general model does it without training |
| **Train from zero** | One of the reasons above, with a lot of data and a team for it | Everything is yours: data, computing, evaluation, safety | A public model with an adaptation passes the same test |

**A starting point:** write 40 real cases with their right answer. Try a general model with rules, then embeddings if the output is a label. Adapt only if you can say what they do badly and how many times.

**Signs in production:** the share of one label changes and nobody changed the business, a new kind of message goes always to the same team, or the people who receive the messages send many of them to another team. Keep those corrections: they are your next examples.

## Ask your agent

```text
Read concepts/transformers/use-adapt-or-train.md and AGENTS.md in github.com/ai-systems-atlas/ai-for-engineers.
My task: [what goes in, and what my code needs to receive]. My cases with their right answer: [file].
Set apart 40 cases that nobody uses until the end.
Compare: always the most frequent answer, the model that I use today with clear rules, and embeddings with my examples.
Show me the right answers for each label, and five wrong cases of each way. Recommend training only if the numbers ask for it.
```

**Check its work:** look for test cases inside the examples, also with small changes. Ask how many cases separate the first from the second. If it is one or two, ask for more cases before you decide.

## Check that you understood

1. Your adapted model gets 90% and the prompt 86%, with 50 cases. Is it worth it?
2. The company wants "our own model" that knows the internal policies. What do you answer?
3. A team adds a sixth category each month. What do you use?

<details>
<summary><b>Answers</b></summary>

1. You cannot know yet: it is a difference of two cases. Test with more, and train with other random starts. Then compare the gain with what you will have to maintain.
2. The policies are facts, and they change. Put them in the context with RAG, with permissions and sources. A model that learned them cannot cite them, and it is hard to correct.
3. Rules in the prompt, or embeddings with some examples of the new category. With an adapted model, each month is a training and all the tests again.

</details>

## References

1. Hu et al., [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685).
2. Dettmers et al., [QLoRA: Efficient Finetuning of Quantized LLMs](https://arxiv.org/abs/2305.14314).

*The numbers come from our run, with [ways.py](../../site/simulators/transformers/ways.py): Qwen2.5-0.5B-Instruct as the small LLM, Qwen2.5-1.5B-Instruct as the larger one, and `bge-small-en-v1.5` for the embeddings. The LLMs could only choose one of the five names. We invented and labelled the messages, so real ones will be harder. The recommendations without a source are ours.*

---

**Level 2.** Previous: [Create and train a small transformer](create-a-small-one.md)
