---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-22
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

An embedding model is usually a transformer without the part that writes text. It gives one vector for each token, and joins them into one for the whole text, for example with their mean. It is trained with pairs of texts, such as a question and its answer: the vectors of a pair move closer, and the others move apart.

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

## Top k and thresholds

The search orders the chunks and keeps the first **k**.

- **k too low:** the right chunk can be in place 4. A question that needs two chunks needs k ≥ 2.
- **k too high:** more tokens, more noise, and more text that can contradict the answer.

A **minimum score** looks like a good way to say "not found": if no chunk reaches it, there is no answer.

<!-- web: search -->

In this example no threshold works. "What are your store opening hours?" has no answer in the documents, and its best chunk gets **0.63**. "What does E-17 mean?" has its answer first, with **0.57**. So the example lets the model say "I could not find this", and checks the answer with code. If you use a threshold, set it with your own questions, some without an answer, and only to discard what is clearly far.

## Keyword and hybrid search

**BM25** is the usual keyword method. It gives points for each word in common: more if the word is rare in the collection or repeated in the chunk, less if the chunk is long. Most engines also join the forms of a word, such as "return" and "returned". It needs no model, and it is a strong baseline [[2]](#references).

**Hybrid search** runs both and joins the two lists. Their scores have different scales, so it is common to join the positions, with reciprocal rank fusion (RRF) [[3]](#references):

```python
def rrf(lists, c=60):
    points = defaultdict(float)
    for ranking in lists:
        for place, chunk in enumerate(ranking, 1):
            points[chunk] += 1 / (c + place)
    return sorted(points, key=points.get, reverse=True)
```

We ran 25 questions with a known answer. This is how often the right chunk was in the first places (recall@k):

| Search | recall@1 | recall@3 | recall@5 |
|--------|---------:|---------:|---------:|
| Semantic | 24 of 25 | 25 of 25 | 25 of 25 |
| Keyword (BM25) | 20 of 25 | 22 of 25 | 22 of 25 |
| Hybrid (RRF) | 22 of 25 | 24 of 25 | 25 of 25 |

**Why was hybrid not better here?** RRF rewards being high in both lists. For "Can I return a mug with my name engraved on it?":

| Chunk | Semantic | Keyword | Points |
|-------|---------:|--------:|-------:|
| Return window | 3 | 1 | 1/63 + 1/61 = 0.0323 |
| Items we do not accept, **the right one** | 1 | 10 | 1/61 + 1/70 = 0.0307 |

The question says "engraved", and the document says "personalized". The keyword list was wrong, and it took the right chunk from place 1 to 5. Do not read too much in the total: 24 against 22 of 25 can be chance. What the example shows is the mechanism, and that semantic search left little to improve here. In a large collection with codes and names, an embedding can find the topic "error codes" and miss the exact code [[4]](#references), and there the second list helps. **Do not choose it because it sounds more complete: measure it.** Repeat ours with `python3 search.py methods`, in [example/](example/README.md).

If you use it, the permission filter must be in **both** searches.

## Types of embeddings

Up to here, one chunk was one vector. That is the most common type, and there are others. The first difference is what one text becomes:

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/types-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/types-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/types-dark.svg">
  <img src="assets/types-light.svg" width="100%" alt="Three types. Dense: one vector for the text, compared by direction. Sparse: a weight for each word, compared by the words in common. Multi-vector: one vector for each token, where each token of the question looks for its closest one.">
</picture>

| Type | Use it when | Do not use it when | What it costs |
|------|-------------|--------------------|---------------|
| **Dense** | Users ask in their own words, or in another language. It is the place to start | Exact codes and names decide the answer, and nothing else searches them | One vector for each chunk |
| **Sparse** | The exact word matters: codes, names, technical terms. Usually next to a dense one | Users and documents use different words or languages | Little space, and an engine that supports it |
| **Multi-vector**, or late interaction | Dense finds the topic but not the detail, and a reranker is too slow for you | A dense one already passes your test | Many vectors for each chunk, and an engine that supports it |

Sparse has two families. Some models give a weight only to the words that the text has. Others, such as SPLADE, also add related words that it does not have [[5]](#references). The idea of multi-vector comes from ColBERT [[6]](#references).

**What we measured.** BGE-M3 gives the three types, so the model is the same and only the type changes. The documents are in English:

| Type | English, first place | English, first 3 | Spanish, first place | Spanish, first 3 | Bytes for each chunk |
|------|---------------------:|-----------------:|---------------------:|-----------------:|---------------------:|
| Dense | 25 of 25 | 25 of 25 | 25 of 25 | 25 of 25 | 4,096 |
| Sparse, only words that it has | 15 of 25 | 19 of 25 | 5 of 25 | 6 of 25 | About 210 |
| Multi-vector | 25 of 25 | 25 of 25 | 24 of 25 | 24 of 25 | About 145,000, not compressed |
| Dense and sparse, with RRF | 20 of 25 | 23 of 25 | 11 of 25 | 20 of 25 | About 4,300 |

- **Here dense is enough.** Multi-vector used 35 times more space and found nothing more. Real engines compress it, and it can win in a harder collection.
- **Sparse failed for a reason that you can see.** "Can I still send it back?" and "Opened items can be returned" have almost no word in common.
- **Joining two lists does not always help.** If one is much worse, it takes the other down.

Our questions use the words of a customer, so they favor dense. A catalog with thousands of codes would favor sparse. Repeat it with [embedding_types.py](example/embedding_types.py), which downloads the model.

Two more differences are independent of the type:

| Choose | Use it when | Be careful with |
|--------|-------------|-----------------|
| **A specialized model**: code, law, finance | Your collection is only of that subject, and it wins against a general one with your questions | Mixed collections, and languages that it does not know |
| **A multimodal model**: text and images in the same space | The answer is in a diagram, a photo, or a page whose layout matters | It gives you the page, not its text: the answer model must also read images |
| **A shorter vector** | Memory is a problem, and the model was trained for it | [How much you lose](#how-much-space-the-vectors-take) |

With scanned pages there are two ways: extract the text, or embed the image of each page. A study with documents full of tables and figures got better results with the image, using multi-vector [[7]](#references). We did not measure it. For documents that are only text, extract the text.

<!-- web: typecases -->

## Reranking

An embedding is made without seeing the question, so it loses details. A **reranker** reads the question and one candidate together, and gives a score. It is more precise, and too slow for the whole collection. So the usual design has two steps: retrieve many (for example 50) with vectors, and rerank to keep a few. Add it when the right chunk is found but too low. If it is not in the 50, a reranker cannot help.

## Architecture decision: which search?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Keyword** | Users and documents use the same words, codes, or names | No synonyms, and it does not work across languages | Users ask in their own words, and the right chunk does not appear |
| **Semantic** | Questions in natural language. Across languages, only with a multilingual model | Exact terms can be missed. It adds a model to operate, and indexing again when it changes | Questions with codes or names fail |
| **Hybrid** | You have both kinds of question | Two indexes, and a fusion to adjust | The right chunk is in the first 50, but not in the first k |
| **Hybrid or semantic, with a reranker** | The order matters, and you have time for another call | Latency on each question, and one more model | Questions need several searches |

**A starting point:** semantic search, comparing with every chunk (approximate indexes come [later](storing-and-querying.md)), k between 3 and 5, and BM25 as a baseline to compare. Write 20 to 50 real questions with their right chunk, and measure how often it is in the first k (recall@k). Change one thing at a time. See [Evaluating a RAG system](../../concepts/evaluating-a-rag-system.md).

**Signs in production:** recall@k goes down after new documents, users ask the same thing again in other words, or "not found" grows for a topic that is documented.

## How much space the vectors take

Each number usually takes 4 bytes, so 768 numbers take about 3 KB for each chunk, and one million chunks about 3 GB, before the index. If that is a problem, some models let you keep only the first numbers of the vector, with a small loss. Ours does [[1]](#references), and in our 25 questions:

| Numbers kept | Bytes for each chunk | recall@1 | recall@3 |
|-------------:|---------------------:|---------:|---------:|
| 768 | 3,072 | 24 of 25 | 25 of 25 |
| 256 | 1,024 | 23 of 25 | 25 of 25 |
| 64 | 256 | 23 of 25 | 24 of 25 |
| 32 | 128 | 17 of 25 | 24 of 25 |

The maker of this model lists sizes down to 64, and below it the first place gets much worse. Do it only with models trained for it, and measure it with your questions.

## Check that you understood

1. You change the embedding model for a better one, and embed only the new documents. What happens?
2. The right chunk is always between places 5 and 15. What would you try, and in which order?
3. Your best score for a question is 0.68. Is the answer in the documents?

<details>
<summary><b>Answers</b></summary>

1. The old and new vectors are not comparable, so the order makes no sense. Embed everything again.
2. Look at the chunks first, because one with several topics gets a weak score. Then a larger k, or a reranker.
3. You cannot know it from the score alone. Look at the scores of questions that have no answer.

</details>

## References

1. Nomic, [nomic-embed-text-v1.5](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5).
2. Thakur et al., [BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models](https://arxiv.org/abs/2104.08663).
3. Cormack, Clarke, and Büttcher, [Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods](https://doi.org/10.1145/1571941.1572114).
4. Anthropic, [Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval).
5. Formal, Piwowarski, and Clinchant, [SPLADE: Sparse Lexical and Expansion Model for First Stage Ranking](https://arxiv.org/abs/2107.05720).
6. Khattab and Zaharia, [ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT](https://arxiv.org/abs/2004.12832).
7. Faysse et al., [ColPali: Efficient Document Retrieval with Vision Language Models](https://arxiv.org/abs/2407.01449).

*The scores come from our example: an invented store, 19 public chunks, and `nomic-embed-text`, except the comparison of types, with `BAAI/bge-m3`. The recommendations without a source are ours: a place to start, not a rule.*

---

**Page 3 of 8.** Previous: [Preparing documents](preparing-documents.md) · Next: [Storing and querying](storing-and-querying.md)
