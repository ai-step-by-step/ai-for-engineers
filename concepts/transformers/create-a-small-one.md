---
area: generative-ai
level: intermediate
last_reviewed: 2026-12-23
learn: "How a transformer learns from text, why it can sound right before it is right, and why it invents what nobody told it."
---

# Create and train a small transformer

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/training-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/training-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/training-dark.svg">
  <img src="assets/training-light.svg" width="100%" alt="Technical drawing of training in four steps. 1, hide: the next word of a sentence about a lamp is hidden. 2, guess: at step 150 the model gives 35% to 3 years, 33% to 2 years, and 24% to 1 year. 3, measure: the error goes down from 3.81 to 0.57. 4, adjust: each weight moves a little, and it starts again with other sentences, 400 times. In red, what each step means for you: it learns only what the text says, a guess always comes out, a low error is not yet a right answer, and a fact is in no table, so you cannot edit it.">
</picture>

**Before you start:** read [Inside an LLM: the transformer](README.md). It helps to know [how a model that only counts words](../../labs/tiny-language-model/README.md) works, because here we compare with one.

**In short:** to create a transformer you choose its size, start with random weights, and repeat one exercise: hide the next token, let the model guess, measure the error, and move each weight a little. Ours has 104,512 weights and learns in seconds on a laptop. The exercise is the same for a large LLM. What changes is the amount of text, of weights, and of machines, and that is why few teams create one from zero.

## What it has to learn

The complete program is [small.py](example/small.py): the data, the transformer, the training, and the use. Its text has 212 sentences about a fictional store, made by code, with a rule that nobody explains: **the years of warranty depend on the product**.

```text
the lamp has a warranty of 2 years .
the kettle that arrived on friday has a warranty of 3 years .
the store sent a new teapot .
```

Between the product and the number there can be other words. To know the number, the model has to look back to the product, wherever it is.

We set apart 36 sentences for the test. They join a product and a phrase that the model knows, in a pair that it never saw. Without them, we would not know if it learned the rule or the sentences.

## The exercise, repeated 400 times

```python
for step in range(400):
    read, comes = batch(sample(texts, 32))        # 32 sentences, and the next word of each word
    loss = cross_entropy(model(read), comes)      # low if it gave a high probability to the right word
    loss.backward()                               # how much each weight added to the error
    optimizer.step()                              # move each weight a little, against it
```

A sentence of ten words is ten exercises: one for each next word. Nobody labels anything, because the text has its own answers. That is why a model can learn from so much text.

<!-- web: learning -->

<!-- moves -->

Look at step 150. The error went down from 3.81 to 0.69, and the sentences sound perfect. But only 15 of the 36 new sentences have the right years. With three possible numbers, chance gives about 12. Fifty steps later, all 36 are right.

**First it learned to sound right, and later to be right.** With five random starts, at step 150 it had 15, 10, 30, 13, and 9 right, and at step 250 all five had 36. The error is a mean of all the words, and most of them are easy: after `warranty` comes `of`. The word that matters to you is one of ten, so it can be wrong while the mean looks good. For that reason, do not decide with the error only: test the thing that you need. The error also stops near 0.57 and does not reach 0, and that is not a failure: nobody can guess which product or which phrase comes next.

## What each part gives

We trained it again, and changed one thing each time. Each row has three trainings with different random weights at the start:

| Version | Right years, of 36 new sentences |
|---------|---------------------------------:|
| Complete: 2 layers, 4 heads | 36, 36, 36 |
| With 1 layer | 36, 36, 36 |
| **Without attention** | **8, 10, 11** |
| With 24 sentences about warranties, and not 108 | 32, 31, 35 |
| With 12 | 20, 18, 27 |

- **Without attention it is chance.** Each word sees only itself, and `of` does not know which product came before.
- **The second layer was not necessary** for this rule. More size is worth it when the test improves, and not before.
- **With fewer examples it knows less,** and it writes with the same style.

In the complete model, one head of the first layer looks at the product: in "the lamp that the store sent on friday has a warranty of", it puts 69% of its attention on `lamp`. Nobody programmed it. Page 1 explains why [looking is not a proof](README.md#attention-what-each-token-takes-from-the-others). And taking out all the attention does not prove it either, because it shows only that some attention is necessary. So we took out one head each time: without that one, the model still gets 32 of 36, and without any other, 36. With the other two random starts, without the head that they miss most, the model got 17 and 14. Several heads can share the work, and each training can share it in its own way.

### Compared with counting words

The [tiny model of the other lab](../../labs/tiny-language-model/README.md) counts which word follows. With the same 212 sentences:

| It sees | Right years, of 36 | It has no answer |
|---------|-------------------:|-----------------:|
| The last 4 words | 10 | 0 |
| The last 5 words | 3 | 4 |
| The last 12 words | 0 | **36** |

With more context, counting gets worse. With 12 words, it never saw these exact words together, so it has nothing to say. With 5, it finds the words, such as "friday has a warranty of", but in its 29 errors the product is not one of those five. So it answers with the most frequent number of all the sentences that have them. We took the right sentence out of the text, so its number has one vote less. That is probably why it does worse than chance. The transformer does not need the same words. It learned what to look at, and that also works in a new sentence.

## What nobody told it, it invents

The text talks about a teapot, and never about its warranty. We asked five trained models, equal except for their random start, to complete "the teapot has a warranty of":

| Model | Its answer |
|------:|------------|
| 1 | 1 year, with 80% |
| 2 | 3 years, with 49% |
| 3 | 3 years, with **98%** |
| 4 | 1 year, with 78% |
| 5 | 3 years, with 48% |

There is no right answer in the text, and all five give one. The number came from the random start, and the probability does not warn you: 98% is as invented as 48%. **The probability says how sure the model is about its next word, not if somebody checked it.** This is a hallucination, in a model small enough to see where it comes from.

**Try it:** in sections 2, 3, 4, and 5 of [level-2-create.ipynb](example/level-2-create.ipynb), train it, take out a part, and ask it about what it never read.

## From this one to a large LLM

| | Ours | GPT-2 small | A large LLM |
|---|---|---|---|
| Weights | 104,512 | 124 million | Thousands of millions |
| Text | 212 sentences | About 40 GB of web pages [[1]](#references) | A large part of it is usually web text, and it is cleaned and mixed first |
| Token | A word | A piece of a word | A piece of a word |
| Machine | A laptop, seconds | Special hardware | Many machines, for a long time |
| After predicting text | Nothing | Nothing | [It learns to follow instructions](from-text-to-assistant.md) |

A study trained more than 400 models and found that, for a fixed amount of computing, weights and text should grow together: with twice the weights, twice the text [[2]](#references). So a very large model with little text is a bad use of the machines.

Small models still have a place. A study trained models of less than 10 million weights with simple stories, and they wrote fluent ones, with several paragraphs [[3]](#references). A narrow world needs less.

## Architecture decision: how large, and with which data?

If you train one, for real or to learn, these are the decisions:

| You decide | Start with | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **The data** | A quantity that you can read in part, to say that it is good | What is not in it, the model invents. What is wrong in it, the model learns: ours writes "1 years", because our code did | The test fails in cases that the data does not have. Add them before you add weights |
| **The test set** | Two groups set apart before the first training: one to decide, and one for the end | Less data to learn | You used the last one to decide. Then make a new one |
| **The size** | One or two layers | A larger one needs more data and time, and answers slower | The error is high also in the data that it learned |
| **When to stop** | The step where the group to decide stops improving | More steps can make it repeat its data | The error of that group goes up while the one of the learned data goes down |

In this page we have only one group apart, because we only compare. If you choose the size or the step with it, as you will in a real case, you need the other.

**A starting point:** 1 layer, a test of the thing that you need, and a model that counts or a simple rule to compare with. Then change one thing each time.

**Signs that something is wrong:** the first error should be close to chance. With 45 possible words that is 3.8, and ours started with 3.81. If the test is perfect at the first try, look for test sentences inside the training data.

## Ask your agent

```text
Read concepts/transformers/create-a-small-one.md and example/small.py in github.com/ai-step-by-step/ai-for-engineers.
Change the data for sentences of my domain, with one rule to discover: [for example, the approval depends on the department].
Set apart pairs that the model never sees. Train it with 1 and 2 layers, with 3 random starts for each.
Show me the right answers in the test, a model that always gives the most frequent answer, and one question that the data cannot answer.
```

**Check its work:** read ten sentences of the data and ten of the test, and look for repeated ones. Ask for the three results and not only the best one. The model must also fail in the question without an answer: if it seems right, somebody told it.

## Check that you understood

1. The error of your training went down 80%, and the texts sound good. Is the model ready?
2. Your model gives a product code with 97% of probability. Does it know it?
3. Why does the transformer answer in a new sentence, and the model that counts with 12 words does not?

<details>
<summary><b>Answers</b></summary>

1. You do not know yet. Ours was like that at step 150, with 15 of 36 right. Test the answers that you need.
2. The number does not tell you. One of our models gave 98% to an invented warranty. Look for the source outside the model.
3. The one that counts needs the same 12 words in its text. The transformer learned to take the product from any place of the sentence, so new pairs also work.

</details>

## References

1. Radford et al., [Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf). The paper of GPT-2.
2. Hoffmann et al., [Training Compute-Optimal Large Language Models](https://arxiv.org/abs/2203.15556).
3. Eldan and Li, [TinyStories: How Small Can Language Models Be and Still Speak Coherent English?](https://arxiv.org/abs/2305.07759)

*The numbers come from our run, with [create.py](../../site/simulators/transformers/create.py). On another computer they can change a little. The recommendations without a source are ours.*

---

**Level 2.** Previous: [Types of transformers: which one for each job](types-of-transformers.md) · Next: [Use, adapt, or train from zero](use-adapt-or-train.md)
