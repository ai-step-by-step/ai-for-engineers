---
area: knowledge-systems
level: advanced
last_reviewed: 2026-12-24
learn: "To apply the permissions in the search, and to prove that nothing private reaches the model."
---

# Who may read what?

Your agent writes the code. You decide what to build, why, and whether it is right.

<!-- web: allowed -->

## The model does not know who asks

For a model, everything in the prompt can be used in the answer. So the permission must act before: **what a person may not read must not reach the model**. The groups of the person come from the login, and never from the question or from the model.

```sql
SELECT id, text FROM chunks
WHERE access && :groups_of_the_person    -- two lists with a group in common
ORDER BY embedding <=> :question LIMIT 3;
```

## What we measured

We gave a group to each of the 24 sections, and four people asked the same 26 questions. In 60 of the 104 cases, the person may read the answer:

| Where the permission acts | The model read something private | The model received nothing | The allowed answer arrived |
|---------------------------|--------------------------------:|---------------------------:|---------------------------:|
| **In the search** | **0** of 104 | 0 | 60 of 60 |
| After the search, in code | 0 | 29 | 60 |
| In the prompt | 61 | 0 | 60 |

- **The section that is allowed arrives in the three ways.** If you test only that, the third one looks good. Count what the model read, apart.
- **After the search is safe for the model, and it wastes the places.** In 29 cases the three pieces were private and nothing was left. In our questions the person could not read the answer in those cases. In the third case of the practice they could, and they lost it.
- **With more documents it gets worse:** the more private texts are close to the question, the fewer places are left.

**Try it:** in [permissions.ipynb](example/permissions.ipynb), change the group of a person and see what each way lets through.

<!-- code: permissions-code.json -->

The same search, with the permission in three places.

- **`before` changes who takes part.** The other two search in everything.
- **The rule is data:** each section has its groups, copied from the owner of the document.
- **Change it:** give `SEND` the value 1 in `chunks.py`. How many people receive nothing with `after`?

<!-- end of code -->

## A filter in the query can still arrive late

With an approximate index, a database can walk the index first and filter later, also when you wrote a `WHERE`. We asked for 5 texts among 60,000, with random vectors, PostgreSQL 17, and pgvector 1.0. The person may read 1% of the texts:

| Search | Time | Texts that arrived, of 5 |
|--------|-----:|-------------------------:|
| Exact | 7 ms | 5 |
| Approximate, and it continues until it has enough | 49 ms | 5 |
| Approximate, and it does not continue | 2 ms | **0.5** on average |

The last row is fast, gives no error, and leaves this person without answers. pgvector continues by default since version 1.0, up to a limit [[1]](#references). So test with a person who may read very little, and begin with an exact search: with few texts to compare, it is fast.

## Where the permission lives

| You choose | When | Change it when |
|------------|------|----------------|
| **Groups in each chunk**, and a filter in the query | Most cases | Permissions depend on more than groups, or change all the time |
| **An index for each customer or area** | Each person belongs to one, and mixing them would be serious | People need documents of several |
| **Ask the system of the document**, for each result, after the filter | A permission that is removed must stop at once | The time of that call is what people notice |

## The other doors

- **Every search needs the filter.** A search by words without it is the same leak.
- **The copies too:** caches, traces, and test questions. A cache of answers without the group of the person gives one person the answer of another.
- **The “not found” sentence.** Do not say “you do not have permission”: it says that the document exists.
- **A permission that is removed.** The index has a copy, so it can be late. See [Storage](storage.md).

## Check that you understood

Decide, and say why, before you open the answers.

1. Your agent tested 50 questions of support, and no answer had private data. Is it safe?
2. A person of HR says that the assistant finds nothing, and the others are happy. What do you look at?
3. Where do the groups of the person come from?

<details>
<summary><b>Answers</b></summary>

1. You do not know. Ask how many private texts the model read. It must be 0, also when the answers are right.
2. How many texts arrive for that person. The filter can be acting after the search, or inside an approximate index that stops too soon.
3. From the login. If they come from the question, anybody can write another group.

</details>

## Your mission: direct your agent

| Instead of | A person who directs says |
|------------|---------------------------|
| “Do not show private data” | “The filter goes in the query of every search, with the groups of the login” |
| “Test the permissions” | “For each group, count the private chunks that the model read. It must be 0. Include a person who may read almost nothing” |
| “Add a cache” | “The key has the groups of the person and the version of the index, or there is no cache” |

**You finish when** the count of private texts is 0 for each group, somebody who may read little gets their answers, and you know how long a removed permission still works.

## References

1. pgvector, [Filtering](https://github.com/pgvector/pgvector#filtering), and its questions about fewer results.

More about this risk: OWASP, [LLM08:2025 Vector and Embedding Weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/).

*Measured with our [example](example/permissions.py). We invented the groups. The times of PostgreSQL are of our test for the first version of this guide, and you can repeat it with [pgvector.sql](../basic-rag/example/pgvector.sql). The recommendations without a source are ours.*
