---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-23
---

# Keyword and hybrid search

**Before you start:** read [Embeddings and semantic search](embeddings-and-search.md).

**In short:** keyword search finds exact words, codes, and names that an embedding can confuse. Hybrid search runs both and joins their lists by position. It helps when your users ask in both ways, and it can also make the result worse, so measure it with your questions.

## Two searches, one list

**BM25** is the usual keyword method. It gives points for each word in common: more if the word is rare in the collection or repeated in the chunk, less if the chunk is long. Most engines also join the forms of a word, such as "return" and "returned". It needs no model, and it is a strong baseline [[1]](#references).

**Hybrid search** runs both and joins the two lists. Their scores have different scales, so it is common to join the positions, with reciprocal rank fusion (RRF) [[2]](#references):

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

The question says "engraved", and the document says "personalized". The keyword list was wrong, and it took the right chunk from place 1 to 5. Do not read too much in the total: 24 against 22 of 25 can be chance. What the example shows is the mechanism, and that semantic search left little to improve here. In a large collection with codes and names, an embedding can find the topic "error codes" and miss the exact code [[3]](#references), and there the second list helps. **Do not choose it because it sounds more complete: measure it.** Repeat ours with `python3 search.py methods`, in [example/](example/README.md).

If not everyone may read the same documents, the permission filter must be in **both** searches.

## Architecture decision: which search?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Keyword** | Users and documents use the same words, codes, or names | No synonyms, and it does not work across languages | Users ask in their own words, and the right chunk does not appear |
| **Semantic** | Questions in natural language. Across languages, only with a multilingual model | Exact terms can be missed. It adds a model to operate, and indexing again when it changes | Questions with codes or names fail |
| **Hybrid** | You have both kinds of question | Two indexes, and a fusion to adjust | The right chunk is in the first 50, but not in the first k |
| **Hybrid or semantic, with a reranker** | The order matters, and you have time for another call | Latency on each question, and one more model | Questions need several searches |

**A starting point:** semantic search, comparing with every chunk, k between 3 and 5, and BM25 as a baseline to compare. Write 20 to 50 real questions with their right chunk, and measure how often it is in the first k (recall@k). Change one thing at a time. See [Test it with 25 questions](testing.md).

**Signs in production:** recall@k goes down after new documents, users ask the same thing again in other words, or "not found" grows for a topic that is documented.

## References

1. Thakur et al., [BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models](https://arxiv.org/abs/2104.08663).
2. Cormack, Clarke, and Büttcher, [Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods](https://doi.org/10.1145/1571941.1572114).
3. Anthropic, [Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval).

*The scores come from our example: an invented store, 19 public chunks, and `nomic-embed-text`. The recommendations without a source are ours: a place to start, not a rule.*

---

**Level 2.** Previous: [Storing and updating the documents](storing-and-updating.md) · Next: [Permissions for each user](permissions.md), the start of level 3
