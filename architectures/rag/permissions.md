---
area: knowledge-systems
level: advanced
last_reviewed: 2026-12-27
learn: "To apply the permissions in the search, and to prove that nothing private reaches the model."
---

# Who may read what?

Four people use the same assistant, and not all of them may open the same documents. A model does not know who asks: everything in front of it can end in the answer. So there must be a filter somewhere.

It starts in the worst place. Move it, change the person, and look at two things: what the model read, and if the answer arrived.

<!-- web: allowed -->

## The right section arrived in the three places

<!-- moves -->

We gave a group to each of the 24 sections, and four people asked the same 26 questions. In 60 of the 104 cases, the person may read the answer:

| Where the permission acts | The model read something private | The model received nothing | The allowed answer arrived |
|---------------------------|--------------------------------:|---------------------------:|---------------------------:|
| **In the search** | **0** of 104 | 0 | 60 of 60 |
| After the search, in code | 0 | 29 | 60 |
| In the prompt | 61 | 0 | 60 |

The last column is the same. **If you test only that the right text arrives, the instructions look as good as a filter.** The first column shows the difference: count what the model read, apart. No model wrote here, so we do not know how many of those 61 would end in an answer. With a filter, you do not need to know.

Removing after the search is safe for the model, and it wastes the places. The three pieces were private, code removed them, and nothing was left. In these cases the person could not read the answer. But a lost answer is possible too. We added a question that is not in the table, “Payments do not work. How serious is it?”: support may read its answer, and it was in the place number five. The more private texts you have, the more this happens.

So the filter goes in the query:

```sql
SELECT id, text FROM chunks
WHERE access && :groups_of_the_person    -- two lists with a group in common
ORDER BY embedding <=> :question LIMIT 3;
```

The groups of the person come from the login. If they come from the question, or from the model, anybody can write another group.

<!-- code: permissions-code.json -->

The same search, with the permission in three places.

- **`before` changes who takes part.** The other two search in everything.
- **The rule is data:** each section has its groups, copied from the owner of the document.
- **Change it:** give `SEND` the value 1 in `chunks.py`. How many people receive nothing with `after`?

<!-- end of code -->

In [permissions.ipynb](example/permissions.ipynb) you can change the group of a person and see what each way lets through.

## Four doors that people forget

- **Every search needs the filter.** A search by words without it is the same leak.
- **The copies too:** caches, records, and test questions. A cache of answers without the group of the person gives one person the answer of another.
- **The sentence of “not found”.** “You do not have permission” says that the document exists.
- **A permission that is removed.** The index has a copy, so it can be late. See [Storage](storage.md).

<details>
<summary><b>With many texts: a filter in the query can still arrive late</b></summary>

With an approximate index, a database can walk the index first and filter later, also when you wrote a `WHERE`. We asked for 5 texts among 60,000, with random vectors, PostgreSQL 17, and pgvector 1.0. The person may read 1% of the texts:

| Search | Time | Texts that arrived, of 5 |
|--------|-----:|-------------------------:|
| Exact | 7 ms | 5 |
| Approximate, and it continues until it has enough | 49 ms | 5 |
| Approximate, and it does not continue | 2 ms | **0.5** on average |

The last row is fast, gives no error, and leaves this person without answers. With this kind of index (HNSW), pgvector continues by default since version 1.0, up to a limit [[1]](#references). So test with a person who may read very little, and begin with an exact search: with few texts to compare, it is fast.

</details>

<details>
<summary><b>Where the permission lives: groups, separate indexes, or the system of the document</b></summary>

| You choose | When | Change it when |
|------------|------|----------------|
| **Groups in each chunk**, and a filter in the query | Most cases | Permissions depend on more than groups, or change all the time |
| **An index for each customer or area** | Each person belongs to one, and mixing them would be serious | People need documents of several |
| **Ask the system of the document**, for each result, after the filter | A permission that is removed must stop at once | The time of that call is what people notice |

</details>

## Decide for a law office

An office has 300 clients. Each lawyer works for some of them, and a lawyer who changes to the other side of a case must lose access **that same minute**: it is the law. The team tested the assistant with 50 questions of three lawyers, and no answer had something private. The permissions are copied to the index each night. They ask you for the yes.

<details>
<summary><b>What we would answer</b></summary>

Not yet. Two things are missing.

**The test looked at the answers.** Ask how many private texts the model read. It must be 0 for each lawyer, also when the answers are right. Include a lawyer with only one client: with an approximate index, this person can receive nothing.

**One night is late.** The law says that same minute. After the filter in the query, ask the system of the office for each result, at that moment, if this lawyer can still open it. That check comes after the search, so it can also leave empty places: bring more candidates than you send, and search again if too few are left. It adds time to each answer, and here it is worth it.

A separate index for each client is also a good option, because mixing two would be serious. The list of who may open each index must then be the one of this minute too. It is more to operate, and a lawyer with 20 clients needs 20 searches.

</details>

## References

1. pgvector, [Filtering](https://github.com/pgvector/pgvector#filtering), and its questions about fewer results.

More about this risk: OWASP, [LLM08:2025 Vector and Embedding Weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/).

*Measured with our [example](example/permissions.py). We invented the groups. The times of PostgreSQL are of our test for the first version of this guide, and you can repeat it with [pgvector.sql](example/store/pgvector.sql). The recommendations without a source are ours.*
