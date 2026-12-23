---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-23
learn: "To choose between dense, sparse, multi-vector, and multimodal embeddings."
---

# Types of embeddings: which one, and when

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/types-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/types-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/types-dark.svg">
  <img src="assets/types-light.svg" width="100%" alt="Three types. Dense: one vector for the text, compared by direction. Sparse: a weight for each word, compared by the words in common. Multi-vector: one vector for each token, where each token of the question looks for its closest one.">
</picture>

**Before you start:** read [Embeddings and semantic search](embeddings-and-search.md).

**In short:** start with a dense model. Add words when exact terms fail, look at multi-vector or a reranker when the detail fails, and use a multimodal model when the answer is in an image.

## Dense, sparse, and multi-vector

The first difference is what one text becomes:

| Type | Use it when | Do not use it when | What it costs |
|------|-------------|--------------------|---------------|
| **Dense** | Users ask in their own words, or in another language. It is the place to start | Exact codes and names decide the answer, and nothing else searches them | One vector for each chunk |
| **Sparse** | The exact word matters: codes, names, technical terms. Usually next to a dense one | Users and documents use different words or languages | Little space, and an engine that supports it |
| **Multi-vector**, or late interaction | Dense finds the topic but not the detail, and a reranker is too slow for you | A dense one already passes your test | Many vectors for each chunk, and an engine that supports it |

Sparse has two families. Some models give a weight only to the words that the text has. Others, such as SPLADE, also add related words that it does not have [[1]](#references). The idea of multi-vector comes from ColBERT [[2]](#references).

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

With scanned pages there are two ways: extract the text, or embed the image of each page. A study with documents full of tables and figures got better results with the image, using multi-vector [[3]](#references). We did not measure it. For documents that are only text, extract the text.

<!-- web: typecases -->

## Ask your agent

```text
Read architectures/basic-rag/types-of-embeddings.md in github.com/ai-systems-atlas/ai-for-engineers.
My documents are [kind], in [languages], and people ask with [their words, codes, images].
Which type of embedding fits, and which one would be too much? Use only the reasons in that page.
Tell me what I would have to see in my tests to change the type.
```

**Check its work:** for most text, the answer should be a dense model. If it proposes another, it must name the questions that fail today.

## How much space the vectors take

Each number usually takes 4 bytes, so 768 numbers take about 3 KB for each chunk, and one million chunks about 3 GB, before the index. If that is a problem, some models let you keep only the first numbers of the vector, with a small loss. Ours does [[4]](#references), and in our 25 questions:

| Numbers kept | Bytes for each chunk | recall@1 | recall@3 |
|-------------:|---------------------:|---------:|---------:|
| 768 | 3,072 | 24 of 25 | 25 of 25 |
| 256 | 1,024 | 23 of 25 | 25 of 25 |
| 64 | 256 | 23 of 25 | 24 of 25 |
| 32 | 128 | 17 of 25 | 24 of 25 |

The maker of this model lists sizes down to 64, and below it the first place gets much worse. Do it only with models trained for it, and measure it with your questions.

## References

1. Formal, Piwowarski, and Clinchant, [SPLADE: Sparse Lexical and Expansion Model for First Stage Ranking](https://arxiv.org/abs/2107.05720).
2. Khattab and Zaharia, [ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT](https://arxiv.org/abs/2004.12832).
3. Faysse et al., [ColPali: Efficient Document Retrieval with Vision Language Models](https://arxiv.org/abs/2407.01449).
4. Nomic, [nomic-embed-text-v1.5](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5).

*The scores come from our example: an invented store, 19 public chunks, and `nomic-embed-text`, except the comparison of types, with `BAAI/bge-m3`. The recommendations without a source are ours: a place to start, not a rule.*

---

**Reference for all levels.** Back to [the path](README.md#the-path)
