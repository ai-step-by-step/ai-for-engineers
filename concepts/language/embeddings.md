---
area: generative-ai
level: fundamental
last_reviewed: 2026-12-23
learn: "How a program compares meanings, why opposites look alike to it, and what you should not decide with that number."
---

# Embeddings: near does not mean equal

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/meaning-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/meaning-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/meaning-dark.svg">
  <img src="assets/meaning-light.svg" width="100%" alt="Technical drawing of embeddings in four steps. 1, a list: the token Monday becomes 768 numbers. 2, a place: words that appear in similar texts are near, such as Monday and Tuesday, and happy and glad. 3, near is not equal: hot and cold have 0.52, more than hot and warm, with 0.45. 4, in a sentence: the word bank changes its vector, and the one of a loan is nearer to a bank where somebody works than to the bank of a river. In red: nobody can read one number, vectors of two models do not compare, opposites are near, and a word alone has all its meanings mixed.">
</picture>

**Before you start:** read [What a model reads: tokens](README.md). For the idea without code, see [What is an embedding?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/what-is-an-embedding.md)

**In short:** an **embedding** is a list of numbers, a vector, that a model gives to a token, a sentence, or an image. Things that appear in similar contexts get similar vectors, so a program can find "send it back" when the user wrote "return". It is very useful to search. But it measures if two texts are **about the same thing**, and not if they **say the same**: a sentence and its negation can be nearer than two ways to say one thing.

## Meaning as a place

The number of a token has no meaning: 41236 is not more than 41235. So the first thing that a model does is to look up the row of that token in a table. In GPT-2, each row has 768 numbers. They start at random, and the training moves them, as [any other weight](../learning/README.md), until they help to predict the next token.

Words that can fill the same gap in a sentence end with similar rows. Nobody told GPT-2 that Tuesday is a day:

| Word | Its nearest ones, of five that we chose |
|------|---------|
| Monday | Tuesday .86, week .48, morning .41, happy .14, kitchen .10 |
| happy | glad .50, **sad .44**, angry .36, Monday .14, table .12 |
| buy | purchase .69, **sell .52**, cheap .28, store .27, kitchen .11 |
| hot | **cold .52**, warm .45, water .33, fire .32, chair .12 |

The number is the **cosine similarity**: 1 if the two vectors point in the same direction, and near 0 if they have little in common.

```python
similar = a @ b / (norm(a) * norm(b))
```

Look at `hot`. Its nearest word is its opposite, because people use both in the same sentences: "the water is hot", "the water is cold". The idea that a word is known by its neighbors is what makes this work [[1]](#references), and also what makes it fail.

## With whole sentences, the same problem

To search, you use a model that was trained to give one vector to a complete text. We compared one sentence of a store with five others, with `bge-small-en-v1.5`:

| "You can return opened items." and… | Similarity |
|---|---:|
| You can return **un**opened items. | .94 |
| You **cannot** return opened items. | .88 |
| Items that are out of the box may be sent back. | .87 |
| Opened items have a warranty of 2 years. | .78 |
| The kettle is blue. | .46 |

Only the third one says the same, and it is below two that say something else. For a search this is fine: the first four are about returns or opened items, and [the model that answers](../../architectures/basic-rag/answering-with-sources.md) reads them. To decide with that number is not fine.

<!-- web: near -->

**Do not use the similarity alone to decide** that two contracts say the same, that a question was already answered, or that an answer is correct. A cache that gives the saved answer of a "similar" question can give the rule of the opposite case.

## A word in its sentence

The row of the table is only the start. In each layer of a transformer, the vector of a token takes information from the others, so the same word gets another vector in each sentence. We compared `bank` in "I need a loan from the bank" with `bank` in four sentences, in layer 8 of GPT-2:

| Sentence | Similarity of `bank` |
|---|---:|
| She works at the bank | .93 |
| The bank raised its interest rates | .92 |
| The boat reached the other bank | .84 |
| We sat on the grass by the river bank | .75 |

This is why you send a complete sentence to an embedding model, and not a loose word, and why a chunk that starts with "It takes 14 days" is hard to find. How the tokens take that information is in [Inside an LLM](../transformers/README.md#attention-what-each-token-takes-from-the-others).

## What the number does not tell you

- **There is no universal limit.** .78 here is another topic, and with another model it could be a very good result. Each model has its own scale: look for the limit with your examples.
- **Two models do not share a map.** If you change the model, calculate again all the vectors that you saved.
- **A name or a code has little meaning.** "A1042" and "A1043" are near and are two customers. Search them by their exact text.

**Try it:** in section 5 of [level-1-words.ipynb](example/level-1-words.ipynb), look for the neighbors of your words, and move `bank` to another sentence.

## Architecture decision: how do you compare texts?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Exact words** | Codes, names, and texts that must be equal | It does not find another way to say it | People ask with their own words |
| **Embeddings** | To find candidates about a topic, to group, or to recommend | A negation or a number changes little | You have to decide, and not only to find |
| **A model that reads both texts** | To decide if they say the same, or if one supports the other | Slower: it reads each pair. And it can be wrong, so you have to test it | There are too many pairs. First reduce them with embeddings |

**A starting point:** embeddings to find, and something that reads to decide. That is also the design of RAG. Which type to choose, with measures, is in [Types of embeddings](../../architectures/basic-rag/types-of-embeddings.md), and how to search is in [Embeddings and search](../../architectures/basic-rag/embeddings-and-search.md).

## Ask your agent

```text
Read concepts/language/embeddings.md in github.com/ai-systems-atlas/ai-for-engineers.
Find where my project compares embeddings, and tell me what happens with the result: does it find candidates, or does it decide?
For each decision, write 10 pairs of my own texts: 5 that say the same with other words, and 5 with a negation or another number.
Show me the similarity of the 10, in order. Do not change the limit yet.
```

**Check its work:** read the pairs yourself: they must be sentences of your work. If the two groups are mixed in the list, no limit can separate them, and the solution is another step and not another number.

## Check that you understood

1. A chat saves its answers, and uses one again if the new question has a similarity above .85. What can go wrong?
2. You change the embedding model, and calculate only the new documents with it. What happens?
3. Why is "cold" near "hot"?

<details>
<summary><b>Answers</b></summary>

1. "Can I return opened items?" and "Can I return unopened items?" can pass that limit, and they have different answers. Use the saved text as a candidate, and check that the question is the same.
2. The search compares two maps that have no relation. The old documents appear at random, or not at all. Calculate all of them again.
3. They appear in the same sentences. The vector learned the use of the word, and both are used to talk about temperature.

</details>

## References

1. Mikolov et al., [Efficient Estimation of Word Representations in Vector Space](https://arxiv.org/abs/1301.3781). Learns vectors by predicting the words that are near.

*The numbers come from [words.py](example/words.py) and [measure.py](../../site/simulators/language/measure.py). From the vectors of the table we subtract their mean, because all of them share a part. The recommendations are ours.*

---

**Level 1.** Previous: [How a language model writes](how-a-language-model-writes.md) · Next: [Why a model invents](why-it-invents.md), the start of level 2
