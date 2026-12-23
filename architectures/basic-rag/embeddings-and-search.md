---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-23
learn: "What a similarity score says and what it does not, and how to choose k."
---

# Embeddings and semantic search

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/embedding-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/embedding-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/embedding-dark.svg">
  <img src="assets/embedding-light.svg" width="100%" alt="A chunk is divided into tokens, the embedding model reads them together, and gives 768 numbers.">
</picture>

**Before you start:** read [How RAG works](README.md). For the idea without code, see [What is an embedding?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/what-is-an-embedding.md)

**In short:** an embedding model turns a text into a vector, so that texts with a similar meaning point in a similar direction. Semantic search embeds the question and returns the chunks with the closest vectors. It finds synonyms that keyword search misses, and it always returns something, even when no chunk has the answer.

## What an embedding is

An embedding model reads a text and returns numbers, not words. Inside, it is usually a [transformer](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/what-does-a-transformer-do.md), the same kind of network that language models use. It gives one vector for each token, and joins them into one for the whole text, for example with their mean. It is trained with pairs of texts, such as a question and its answer: the vectors of a pair move closer, and the others move apart.

That explains what to expect from it:

- **The length is fixed**, 768 numbers in our example, for one word or for a page. A long chunk with three topics gives a mix of the three. The input has a maximum, and some tools cut the rest without telling you.
- **A single number has no meaning** that you can read. Only the comparison of two vectors is useful.
- **"Similar" is what the training pairs taught.** "Refunds are allowed" and "Refunds are not allowed" get a similarity of 0.99 with our model.
- **Questions and documents are not written alike.** Some models expect you to say which one it is. Ours needs the prefix `search_query:` or `search_document:` [[1]](#references). Without it, the search still works, but not as it was trained to.

```python
vectors = embed(chunks, "document")      # once, when a document changes
query = embed([question], "query")[0]    # on each question, with the same model
```

**Not all of them know your language.** Ours is made for English. With the same questions in Spanish, it finds the right chunk first in 7 of 25, and a multilingual one in 25 of 25. See [What to use](choosing-models.md).

**Another model is another space.** Its vectors cannot be compared with the old ones, unless its maker says so, so changing the model means embedding everything again. Save the name of the model with the index. The example puts it in the hash of each document, so a change of model embeds everything again.

## How closeness is measured

**Cosine similarity** compares the direction of two vectors and ignores their length:

```python
def similarity(a, b):
    return dot(a, b) / (norm(a) * norm(b))
```

If the vectors are normalized to length 1, the division is not needed, and cosine, dot product, and Euclidean distance give the same order. Use the measure that the model's page recommends, and the same one in the index.

<!-- web: pairs -->

**The value has no absolute meaning.** In our example, the farthest chunk still gets 0.33, and a good match gets about 0.7. Another model has another range. Compare scores only inside one search.

**Try it:** in section 2 of [level-1-prototype.ipynb](example/level-1-prototype.ipynb), compare your own texts.

## Top k and thresholds

The search orders the chunks and keeps the first **k**.

- **k too low:** the right chunk can be in place 4. A question that needs two chunks needs k ≥ 2.
- **k too high:** more tokens, more noise, and more text that can contradict the answer.

A **minimum score** looks like a good way to say "not found": if no chunk reaches it, there is no answer.

<!-- web: search -->

In this example no threshold works. "What are your store opening hours?" has no answer in the documents, and its best chunk gets **0.63**. "What does E-17 mean?" has its answer first, with **0.57**. So the example lets the model say "I could not find this", and checks the answer with code. If you use a threshold, set it with your own questions, some without an answer, and only to discard what is clearly far.

**Try it:** in section 4 of [level-1-prototype.ipynb](example/level-1-prototype.ipynb), ask your question and look at the three closest chunks.

## Architecture decision: is one semantic search enough?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Semantic**, one search | A prototype, and questions in natural language | Exact terms can be missed. It adds a model to operate | Your test fails with codes, names, or numbers. Then read [Hybrid search](hybrid-search.md) |
| **Keyword (BM25)** | Users and documents use the same words | No synonyms, and it does not work across languages | Users ask in their own words |

**A starting point:** semantic search with a **dense** embedding model that knows the languages of your users, comparing with every chunk, and k between 3 and 5. [Choosing models](choosing-models.md) helps you to choose it, and [Types of embeddings](types-of-embeddings.md) says when to use another type.

**Signs in production:** users ask the same thing again in other words, or "not found" grows for a topic that is documented.

## Ask your agent

```text
Read architectures/basic-rag/embeddings-and-search.md in github.com/ai-systems-atlas/ai-for-engineers.
Make a small test with chunks from [folder]: five questions with an answer, and two without.
Run the search, and show me the scores of the first three chunks for each one.
Then explain what it confused, with those results.
```

**Check its work:** the scores must come from a run, not from its memory: ask for the command. Look at the questions without an answer. Their scores can be high too.

## Check that you understood

1. You change the embedding model for a better one, and embed only the new documents. What happens?
2. The right chunk is always in place 4 or 5, and k is 3. What do you look at?
3. Your best score for a question is 0.68. Is the answer in the documents?

<details>
<summary><b>Answers</b></summary>

1. The old and new vectors are not comparable, so the order makes no sense. Embed everything again.
2. The chunks first, because one with several topics gets a weak score. Then a larger k.
3. You cannot know it from the score alone. Look at the scores of questions that have no answer.

</details>

## References

1. Nomic, [nomic-embed-text-v1.5](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5).

*The scores come from our example: an invented store, 19 public chunks, and `nomic-embed-text`. The recommendations without a source are ours: a place to start, not a rule.*

---

**Level 1.** Previous: [Preparing documents: from files to chunks](preparing-documents.md) · Next: [Answering with sources](answering-with-sources.md)
