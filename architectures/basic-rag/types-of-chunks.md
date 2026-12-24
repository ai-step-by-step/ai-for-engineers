---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-23
learn: "To choose a cut for your documents."
---

# Types of chunks: which one, and when

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/cuts-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/cuts-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/cuts-dark.svg">
  <img src="assets/cuts-light.svg" width="100%" alt="Your document decides the first cut: by section, one item, by size, or one row.">
</picture>

**Before you start:** read [Preparing documents](preparing-documents.md), which explains each way to cut.

**In short:** look for your kind of document in the first table, start there, and change it when a test says so. Cut by size when there is no structure. Search small pieces and give large ones when a section is too long to be found.

## Which cut for your documents

Find your document, start there, and change it when a test says so. These are recommendations, not measurements: the sizes in the second table have a source, and the rest is our advice.

| Your documents | Start with | Be careful with |
|----------------|------------|-----------------|
| **Policies, manuals, wikis** | By section, and cut again the long ones | A condition or an exception in the next section |
| **Questions with answers, product pages, tickets** | No cut: one item, one chunk | Items that are longer than the input of the model |
| **Contracts, laws** | By clause, with its number and title inside | Definitions, and clauses that depend on another one |
| **Transcripts, calls, chats** | By size, at the end of a turn, with overlap | Who speaks, and when: put it in each chunk |
| **Articles and reports without headings** | By size, at the end of a paragraph. Compare with by meaning | Topics that are mixed in one chunk |
| **Tables** | One row, or a few, with the headers in each chunk | Sums and filters: that is a question for a database, not for a search |
| **Source code** | By function or class, with the path of the file | A function that is not clear without its class |
| **Slides and scanned pages** | One page, one chunk | Text recognition fails with diagrams: see [multimodal embeddings](types-of-embeddings.md) |

If you cut by size, the sources do not agree, so test both:

| Starting point | Overlap | Source |
|---------------:|--------:|--------|
| 512 tokens | 128 tokens | Microsoft, for its search service [[1]](#references) |
| 200 tokens | None | A study by Chroma, with several collections [[2]](#references) |

Then move in one direction. **Smaller**, if the questions ask for one fact and the right chunk appears too low. **Larger**, if the chunk arrives but the answer is incomplete.

<!-- web: cutcases -->

## Ask your agent

```text
Read architectures/basic-rag/types-of-chunks.md in github.com/ai-systems-atlas/ai-for-engineers.
My documents are [kind], and this is one: [paste it, or its path].
Propose two ways to cut it from that page, and tell me why. Show me the chunks of each one.
Then compare them with my test questions in [file]: how many get their complete rule, and how much text the model reads.
```

**Check its work:** the best cut is not the one with more complete rules if the model has to read three times more text. Look at both numbers.

## Two of them, measured

**Small to search, large to read.** We searched each sentence, and then changed only what the model reads. The characters here do not count the titles:

| The search finds | The model reads | Complete | Characters read |
|------------------|-----------------|---------:|----------------:|
| A section | The section | 25 of 25 | 356 |
| A sentence | The sentence | 18 of 25 | 181 |
| A sentence | One more on each side | 25 of 25 | 246 |
| A sentence | Its section | **25 of 25** | **257** |

It reads less because two sentences of the same section give one section. The sentence alone was found, and it was not enough. Some services offer this as *hierarchical* or *parent* chunks [[3]](#references).

**By meaning.** We gave it its best case: all the documents joined in long texts, without headings. The three cuts give 22 chunks:

| Cut | Complete | Characters read |
|-----|---------:|----------------:|
| Where each topic really ends | 25 of 25 | 355 |
| By size, at the end of a sentence | 20 of 25 | 360 |
| Where the meaning changes most | 17 of 25 | 591 |

It cut at only 8 of the 19 changes of topic: two sentences of one rule can look less alike than two rules about returns. We used the simplest version and very short sections, so do not discard it for long texts. But a study with several collections also found that its gains are not consistent, and do not justify the extra work [[4]](#references).

Repeat them with `python3 search.py parents` and `python3 search.py meaning`.

## References

1. Microsoft, [Chunk large documents for vector search](https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-chunk-documents).
2. Smith and Troynikov, [Evaluating Chunking Strategies for Retrieval](https://research.trychroma.com/evaluating-chunking). Published by Chroma, which makes a vector database.
3. Amazon, [How content chunking works for knowledge bases](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-chunking.html).
4. Qu, Tu, and Bao, [Is Semantic Chunking Worth the Computational Cost?](https://arxiv.org/abs/2410.13070)

---

**Reference for all levels.** Back to [the path](README.md#the-path)
