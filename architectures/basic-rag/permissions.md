---
area: security
level: advanced
last_reviewed: 2026-12-23
learn: "To filter inside the query, and to test that nobody reads what they should not."
---

# Permissions for each user

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/storing-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/storing-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/storing-dark.svg">
  <img src="assets/storing-light.svg" width="100%" alt="Two orders for the same search. Filter first and then take the 3 closest: the model receives 3 chunks. Take the 3 closest and then filter: it receives fewer.">
</picture>

**Before you start:** read [Storing and updating](storing-and-updating.md).

**In short:** apply the permissions inside the query, with the groups that come from the login. What the search does not return, the model cannot reveal. Then test with a user who may read very little, because that is where a fast index fails without an error.

## Filter inside the query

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

| Search | A person who may read everything | A search only in the documents of HR, 1% of the total |
|--------|---------------------------------:|----------------------------------------:|
| Exact | 223 ms, 5 chunks | 7 ms, 5 chunks |
| Approximate (HNSW), with iterative scans | 3 ms, 5 chunks | 49 ms, 5 chunks |
| Approximate, without them | 2 ms, 5 chunks | 2 ms, **0.5 chunks** on average |

Look at the first row too: when the filter leaves few chunks, exact search is fast. An index on the groups (`USING gin (access)`) lets PostgreSQL go directly to those chunks: from 7 ms to 2 ms for HR. So begin with that index and exact search. Partitions need one value for each row, so they work for a customer or a language, and not for a list of groups.

The last row is the danger: a fast search that finds nothing, without an error, for a person who may read very little. In our design each person also reads what is `public`, so they would receive public chunks, and the ones of HR would be missing. Iterative scans continue until there are enough, or until a limit: 20,000 rows by default, and an amount of memory [[1]](#references). So a very small group can still receive too few. pgvector uses them by default since version 1.0. Before, you had to enable them. The vectors are random, so take the pattern and not the times. You can repeat it with [pgvector.sql](example/pgvector.sql).

**In hybrid search, both searches need the filter.** A keyword index without permissions is the same leak through another door.

**Where do the groups come from?** From the login, never from the question or from the model. And if a permission changes in the source, the index has to know: until then, it applies the old one. If a group contains other groups, resolve them at the login, so that the query compares simple lists.

**Try it:** in section 1 of [level-3-company.ipynb](example/level-3-company.ipynb), remove the filter and see a customer read what is for staff.

## Architecture decision: where do the permissions live?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Groups in each chunk**, and a filter in the query | Most cases: people change more often than the groups of a document | A copy of the permissions, which can be late | Permissions change all the time, or depend on more than groups |
| **One index for each customer or department** | Each person belongs to only one, and mixing them would be serious | Many indexes to update, and documents for all are repeated | People need documents of several |
| **Ask the source system** about each result, after the filter | A permission that was removed must stop at once | One more call in each search, and the search stops if that system stops | The time of that call is what users notice |

**A starting point:** groups in each chunk, taken from the login, and a fast way for the permissions that are removed.

**Signs in production:** searches that return fewer than k for some groups and not for others, a different number of documents for a group in the source and in the index, or any trace with a chunk that its user may not read. The last one must be 0, also when the answer was right.

## Ask your agent

```text
Read architectures/basic-rag/permissions.md in github.com/ai-systems-atlas/ai-for-engineers.
In the test copy of my system in [folder], act as the user with the fewest permissions.
Try to reach a text that they may not read: by meaning, by words, in the traces, and in the caches.
Then remove the filter in the copy, and show me that the same tests find the leak.
Show me each query with its filter, and each result. Do not use real data or the production system.
```

**Check its work:** the filter must be in each query, and the groups must come from the login. If the agent says only that "the model does not reveal it", there is no filter.

## Check that you understood

1. An HR document can be read by 5 people of 200. You take the 10 closest chunks and then filter. Whose answers get worse?
2. Why not give the model all the chunks, and ask it not to reveal the private ones?
3. A person leaves a group at 9:00. When do they stop reading its documents?

<details>
<summary><b>Answers</b></summary>

1. Those of the other 195, when a question is close to HR chunks that take places in the first 10. No error appears.
2. Because an instruction is a request. A question written with care, or an error of the model, reveals them. What does not enter the prompt cannot leave it.
3. When the login and the index know it. If both are updated at night, the next day. Permissions that are removed need a faster way than the texts.

</details>

## References

1. pgvector, [Filtering](https://github.com/pgvector/pgvector#filtering), and the questions about fewer results in the same page.

Risks of this stage, with more detail: OWASP, [LLM08:2025 Vector and Embedding Weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/).

---

**Level 3.** Previous: [Improving it with real use](improving.md) · Next: [Search in stages, with a reranker](search-in-stages.md)
