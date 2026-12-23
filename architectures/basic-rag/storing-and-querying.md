---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-22
---

# Storing and querying: indexes, updates, and permissions

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/storing-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/storing-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/storing-dark.svg">
  <img src="assets/storing-light.svg" width="100%" alt="Two orders for the same search. Filter first and then take the 3 closest: the model receives 3 chunks. Take the 3 closest and then filter: it receives fewer.">
</picture>

**Before you start:** read [Embeddings and semantic search](embeddings-and-search.md).

**In short:** store each chunk with its vector and its metadata, and apply the permissions inside the query. Comparing with every vector is exact, and often enough for tens of thousands of chunks. Use an approximate index when you measure that you need it, and then test it with a user who may read very little.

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
- **Filters get harder**, as you will see now.

## Permissions go inside the query

The user may read some chunks and not others. There are two orders:

```sql
-- Right: only what this user may read takes part in the search
SELECT id, text FROM chunks
WHERE access && :groups_of_the_user    -- two lists with a group in common
ORDER BY embedding <=> :question LIMIT 3;
```

`access` is a list of groups, and so is the other side: each user has the group `public` and their own.

The other order is to take the 3 closest, and then remove the forbidden ones in your code. In our example, a customer asks "When will I get my money back?", and the second closest chunk is for staff. Filter first, and the model gets 3 chunks. Filter later, and it gets 2.

<!-- web: filter -->

Filtering later is not only wasteful. The user receives fewer chunks, or none, and the right one was perhaps in place 4. And in the time between the search and the filter, forbidden text is in your process, your logs, and perhaps your traces.

**Be careful:** a `WHERE` in the query does not always mean that the filter runs first. With an approximate index, a database can walk the index first and filter later. We asked for 5 chunks among 60,000, with PostgreSQL 17 and pgvector 1.0:

| Search | A person who may read everything | A person who may read only the 1% of HR |
|--------|---------------------------------:|----------------------------------------:|
| Exact | 223 ms, 5 chunks | 7 ms, 5 chunks |
| Approximate (HNSW), with iterative scans | 3 ms, 5 chunks | 49 ms, 5 chunks |
| Approximate, without them | 2 ms, 5 chunks | 2 ms, **0.5 chunks** on average |

Look at the first row too: when the filter leaves few chunks, exact search is fast. An index on the groups (`USING gin (access)`) lets PostgreSQL go directly to those chunks: from 7 ms to 2 ms for HR. So begin with that index and exact search. Partitions need one value for each row, so they work for a customer or a language, and not for a list of groups.

The last row is the danger: a fast search that finds nothing, for the person with the fewest permissions, without an error. Iterative scans continue until there are enough, or until a limit: 20,000 rows by default, and an amount of memory [[2]](#references). So a very small group can still receive too few. pgvector uses them by default since version 1.0. Before, you had to enable them. The vectors are random, so take the pattern and not the times. You can repeat it with [pgvector.sql](example/pgvector.sql).

**In hybrid search, both searches need the filter.** A keyword index without permissions is the same leak through another door.

**Where do the groups come from?** From the login, never from the question or from the model. And if a permission changes in the source, the index has to know: until then, it applies the old one. If a group contains other groups, resolve them at the login, so that the query compares simple lists.

## Keep the index in sync

The system answers from the index, not from your documents.

| Event | What must happen | What goes wrong |
|-------|------------------|-----------------|
| **A document changes** | Replace all its chunks in one transaction | Old and new chunks together, which contradict each other |
| **A document is deleted** | Delete its chunks, and its copies in caches, traces, test sets, and backups | It keeps being cited |
| **A permission changes** | Update the metadata, soon. The text did not change, so a hash of the text does not see it | A person who left the project still reads it |
| **The embedding model or the cut changes** | Build a second index, compare, and switch | Mixed vectors, and no way back |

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

## Architecture decision: where to store?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Memory, a file, or SQLite**, exact | One process, up to some tens of thousands of chunks | No access from several servers | You need several servers, or many writes at once |
| **Your current database**, such as PostgreSQL with pgvector | You already operate it. Permissions, data, and vectors are in one transaction | It shares resources with your application | The search slows the rest, or the index does not fit in memory |
| **A search engine**, such as OpenSearch or Elasticsearch | You need good keyword search, filters, and vectors | Heavy to operate, if you do not have it already | You use it only for vectors |
| **A vector database**, such as Milvus, Pinecone, Qdrant, or Weaviate | Many millions of vectors, or a very high number of searches | One more system, and a copy of your data and permissions to keep in sync | You operate it for a collection that fits in your database |

**A starting point:** the database that you already have, with exact search. Add the index when a real measurement asks for it.

**Signs in production:** searches that return fewer than k, a p95 time that grows with the collection, or a difference between the number of documents in the source and in the index. Count both each day.

## Check that you understood

1. An HR document can be read by 5 people of 200. You take the 10 closest chunks and then filter. Whose answers get worse?
2. You move from exact to HNSW, and nobody notices anything. What could have changed?
3. A person asks you to delete their data. Where do you look?

<details>
<summary><b>Answers</b></summary>

1. Those of the other 195, when a question is close to HR chunks that take places in the first 10. No error appears.
2. Some right chunks stopped arriving. You see it only if you measure recall against exact search.
3. In the source, the chunks, the vectors, the caches, the traces, the backups, and the test sets.

</details>

## References

1. Malkov and Yashunin, [Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs](https://arxiv.org/abs/1603.09320).
2. pgvector, [Filtering](https://github.com/pgvector/pgvector#filtering), and the questions about fewer results in the same page.

Risks of this stage, with more detail: OWASP, [LLM08:2025 Vector and Embedding Weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/).

---

**Page 4 of 8.** Previous: [Embeddings and semantic search](embeddings-and-search.md) · Next: [Answering with sources](answering-with-sources.md)
