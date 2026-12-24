---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-23
learn: "What a search by words adds, how two lists are joined, and when joining them makes the result worse."
---

# Keyword and hybrid search

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/hybrid-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/hybrid-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/hybrid-dark.svg">
  <img src="assets/hybrid-light.svg" width="100%" alt="One question goes to two searches, and their lists are joined by position.">
</picture>

**Before you start:** read [Embeddings and semantic search](embeddings-and-search.md).

**In short:** keyword search finds exact words, codes, and names that an embedding can confuse. Hybrid search runs both and joins their lists by position. In our tests it was the best with codes, and worse than semantic search with questions in other words.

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

<!-- web: fusion -->

## When does it help?

It depends on the questions. We measured two invented collections. This is how often the right chunk was the first one:

| Questions | Semantic | Keyword (BM25) | Hybrid (RRF) |
|-----------|---------:|---------------:|-------------:|
| **Policies**, 22 chunks: 25 questions | 24 | 20 | 22 |
| **Catalog**, 240 chunks: 22 with a code, such as "E-17" or "TK-1212" | 17 | 18 | **20** |
| **Catalog:** 29 in other words, such as "the beep wakes the baby" | **17** | 6 | 13 |
| **Catalog:** 25 with a product and other words, such as "How heavy is the Tidal K20?" | **22** | 11 | 21 |
| **Catalog, all:** 76 questions | **56** | 35 | 54 |

The catalog has 30 products with similar names (Tidal K2, K20) and codes that repeat with another meaning. So look at each row, and not only at the total:

- **With codes, hybrid was the best.** An embedding finds the topic "error codes" and can confuse E-17 with E-42.
- **With other words, hybrid was worse than semantic.** The keyword search found chunks that share "the" or "can", and RRF gave them the same weight as the good list.

The differences are small sets of questions, so they show the mechanism, and not which search is better in general. **Do not choose hybrid because it sounds more complete: measure it.**

**Why can a good chunk go down?** RRF rewards being high in both lists. For "Can I return a mug with my name engraved on it?", in the policies:

| Chunk | Semantic | Keyword | Points |
|-------|---------:|--------:|-------:|
| Return window | 3 | 1 | 1/63 + 1/61 = 0.0323 |
| Items we do not accept, **the right one** | 1 | 10 | 1/61 + 1/70 = 0.0307 |

The question says "engraved", and the document says "personalized". The keyword list was wrong, and it took the right chunk from place 1 to 5.

If you need both kinds of question, there are two ways to continue: look for codes with a pattern and use the keyword search only for those questions, or let [a reranker](search-in-stages.md) read the joined list again.

**Try it:** in section 3 of [level-2-chat.ipynb](example/level-2-chat.ipynb), compare the three searches with your own questions.

If not everyone may read the same documents, the permission filter must be in **both** searches.

## Ask your agent

```text
Read architectures/basic-rag/hybrid-search.md in github.com/ai-systems-atlas/ai-for-engineers.
Compare semantic, keyword, and hybrid search with my questions in [file].
Group them: with codes or names, in other words, and both. Show how many have the right chunk first, in each group.
List the questions that hybrid search lost.
```

**Check its work:** look at how many questions each group has. A difference of one or two can be chance. If you have no questions with codes, you do not know yet if you need the second search.

## Architecture decision: which search?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Keyword** | Users and documents use the same words, codes, or names | No synonyms, and it does not work across languages | Users ask in their own words, and the right chunk does not appear |
| **Semantic** | Questions in natural language. Across languages, only with a multilingual model | Exact terms can be missed. It adds a model to operate, and indexing again when it changes | Questions with codes or names fail |
| **Hybrid** | You have both kinds of question | Two indexes, and a fusion to adjust | The right chunk is in the first 50, but not in the first k |
| **Hybrid or semantic, with a reranker** | The order matters, and you have time for another call | Latency on each question. See [Search in stages](search-in-stages.md) | Questions need several searches |

**A starting point:** semantic search, comparing with every chunk, k between 3 and 5, and BM25 as a baseline to compare. Write 20 to 50 real questions with their right chunk, and measure how often it is in the first k (recall@k). Change one thing at a time. See [Test it with 25 questions](testing.md).

**Signs in production:** recall@k goes down after new documents, users ask the same thing again in other words, or "not found" grows for a topic that is documented.

## Check that you understood

1. A chunk is in place 1 of the semantic list and is not in the keyword list. Another is in place 5 of both. Which one is first after joining them?
2. Why not add the two scores, and not the places?
3. Hybrid search has 54 of 76 right chunks in the first place, and semantic search 56. Do you remove the keyword search?

<details>
<summary><b>Answers</b></summary>

1. The second one: 1/65 + 1/65 = 0.0308, and the first one has 1/61 = 0.0164. RRF prefers what both lists have.
2. The similarity goes from 0 to about 1, and the points of BM25 have no maximum. The larger scale would decide alone. With places, you lose how far one is from the next, and you gain that the two lists can be compared.
3. Look at the kinds of question first. With codes it wins, and with other words it loses. If your users ask for codes, perhaps use it only for them.

</details>

## References

1. Thakur et al., [BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models](https://arxiv.org/abs/2104.08663).
2. Cormack, Clarke, and Büttcher, [Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods](https://doi.org/10.1145/1571941.1572114).

*The scores come from our example, with `nomic-embed-text`. Repeat them with `python3 search.py methods` and `python3 stages.py measure`. The recommendations without a source are ours: a place to start, not a rule.*

---

**Level 2.** Previous: [A conversation with history](conversation.md) · Next: [Improving it with real use](improving.md)
