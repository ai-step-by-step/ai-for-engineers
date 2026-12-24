---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-23
learn: "Where to store the vectors, and what must happen when a document, a permission, or a model changes."
---

# Storing and updating the documents

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/updating-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/updating-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/updating-dark.svg">
  <img src="assets/updating-light.svg" width="100%" alt="When a document changes, its hash says if there is work. If there is, all its chunks are replaced together.">
</picture>

**Before you start:** read [Embeddings and semantic search](embeddings-and-search.md).

**In short:** store each chunk with its vector and its metadata, in the database that you already have. Comparing with every vector is exact, and often enough for tens of thousands of chunks. The system answers from the index and not from your documents, so an index that is not updated gives old answers, with a source.

## Keep the index in sync

The system answers from the index, not from your documents.

| Event | What must happen | What goes wrong |
|-------|------------------|-----------------|
| **A document changes** | Replace all its chunks in one transaction | Old and new chunks together, which contradict each other |
| **A document is deleted** | Delete its chunks, and its copies in caches, traces, test sets, and backups | It keeps being cited |
| **A permission changes** | Update the metadata, soon. The text did not change, so a hash of the text does not see it | A person who left the project still reads it |
| **The embedding model or the cut changes** | Build a second index, compare, and switch | Mixed vectors, and no way back |

<!-- web: updating -->

A hash avoids work: if nothing changed, skip the document. This is what `ingest()` does in [rag.py](example/rag.py):

```python
# INDEX_VERSION changes when you change the cut
version = f"{INDEX_VERSION} {embed_model()} "
digest = sha256(version.encode() + path.read_bytes()).hexdigest()
if known.get(name) == digest:
    continue
```

**Be careful if you copy it.** In the example the permission is inside the file, so the hash sees a change. In a wiki or a shared drive, permissions live in another place: put them in the hash, or compare them apart. If you do not, the document is skipped and the old permission stays.

Decide how old an answer may be. "One night" lets you index once a day. "Five minutes" needs an event for each change, a queue, and retries.

**Try it:** in section 1 of [level-2-chat.ipynb](example/level-2-chat.ipynb), change a document and see the system answer with the old one.

## Exact or approximate

**Exact search** compares the question with every vector. It does not miss anything, and its time grows with the collection. We measured only the comparison, with NumPy on a laptop (Apple M1 Max) and random vectors of 768 numbers. You can repeat it with `python3 search.py speed`:

| Chunks | Time for one search | Memory |
|-------:|--------------------:|-------:|
| 10,000 | 0.7 ms | 31 MB |
| 100,000 | 9 ms | 307 MB |
| 1,000,000 | About 90 ms | 3.1 GB |

```python
scores = vectors @ query                       # normalized vectors: the dot product is the cosine
best = np.argpartition(-scores, k)[:k]         # the k closest, without ordering them all
```

This is the floor, not what your database takes. **PostgreSQL took about 220 ms for 60,000 chunks**, with vectors of 768 numbers, on the same laptop, because it also has to read each row. That is 6,000 documents with 10 chunks each. Next to an answer that takes more than a second, it can be acceptable. With many users at once, it may not be.

**Approximate search** (ANN) looks at only a part. **HNSW** is a common index: a graph with layers, where the search jumps from neighbor to neighbor toward the question [[1]](#references). It is much faster in large collections, and it has a price:

- **It can miss a good chunk.** A parameter exchanges speed for recall (`ef_search` in pgvector). Measure against exact search with your own vectors.
- **It takes memory and time to build.** For those 60,000 chunks, more than a minute, and as much disk again as the data.
- **It can have a limit of size.** The `vector` type of pgvector is indexed up to 2,000 numbers, and `halfvec` up to 4,000. Look at it before you choose a model that gives 3,072.
- **Filters get harder.** If not everyone may read the same documents, read [Permissions for each user](permissions.md) first.

## Architecture decision: where to store?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Memory, a file, or SQLite**, exact | One process, up to some tens of thousands of chunks | No access from several servers | You need several servers, or many writes at once |
| **Your current database**, such as PostgreSQL with pgvector | You already operate it. Permissions, data, and vectors are in one transaction | It shares resources with your application | The search slows the rest, or the index does not fit in memory |
| **A search engine**, such as OpenSearch or Elasticsearch | You need good keyword search, filters, and vectors | Heavy to operate, if you do not have it already | You use it only for vectors |
| **A vector database**, such as Milvus, Pinecone, Qdrant, or Weaviate | Many millions of vectors, or a very high number of searches | One more system, and a copy of your data and permissions to keep in sync | You operate it for a collection that fits in your database |

**A starting point:** the database that you already have, with exact search. Add the index when a real measurement asks for it.

**Signs in production:** searches that return fewer than k, a p95 time that grows with the collection, or a difference between the number of documents in the source and in the index. Count both each day.

## Ask your agent

```text
Read architectures/basic-rag/storing-and-updating.md in github.com/ai-systems-atlas/ai-for-engineers.
Work with a copy of my index in [folder], never with the real one.
Change a document, delete another, and change a permission. After each one, ask a question about it.
Show me the answer before and after, and how long the old one stayed.
```

**Check its work:** it must show real answers, not only say what the code should do. Look at the deleted document: search for it in the traces and caches too.

## Check that you understood

1. Someone corrects a document at 10:00, and the index is updated each night. What does the chat answer at 11:00?
2. You move from exact to HNSW, and nobody notices anything. What could have changed?
3. A person asks you to delete their data. Where do you look?

<details>
<summary><b>Answers</b></summary>

1. The old text, with a real source. Decide if that is acceptable, and say in the chat when the documents were read.
2. Some right chunks stopped arriving. You see it only if you measure recall against exact search.
3. In the source, the chunks, the vectors, the caches, the traces, the backups, and the test sets.

</details>

## References

1. Malkov and Yashunin, [Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs](https://arxiv.org/abs/1603.09320).

---

**Level 2.** Previous: [Test it with 25 questions](testing.md) · Next: [A conversation with history](conversation.md)
