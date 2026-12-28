---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-27
learn: "To keep the index equal to its sources, and to choose where it lives."
---

# Where do the documents live, and who updates them?

An assistant does not read your documents. It searches in a copy of them, cut in pieces and with a vector for each one: the **index**. On the first day both are equal. Then somebody corrects a rule.

<!-- moves -->

Make the change yourself, and find a job that leaves the copy right again. There are four changes and four jobs.

<!-- web: updating -->

## Four jobs, and two of them are right in the four changes

The number is how many vectors must be made again:

| What changes | Add what is new | Compare the text | Compare the text and the model, and copy the permission | Make everything again |
|--------------|-------------|------------------|-----------------------------|-----------|
| A text | Old | Right, 1 | Right, 1 | Right, 24 |
| A document is deleted | Old | Right, 0 | Right, 0 | Right, 23 |
| A permission is removed | Old | **Old** | Right, 0 | Right, 24 |
| The model of embeddings | Old | **Old** | Right, 24 | Right, 24 |

- **“Add what is new” is the first version of many projects.** It is easy to write, it works on the first day, and it fails in all of these changes, without an error.
- **Comparing the text looks complete.** It misses two changes, because the permission and the model are not in the text.
- **Making everything again is right here, and simple.** With a small collection it is a good first version.

To compare, a job does not read the whole text of both sides. It saves a **hash** of each section: a short code that changes when the text changes.

So a RAG has two programs, and only the second one is the chat. The **job** extracts, cuts, makes the vectors, and saves, each time that a document changes. The **assistant** searches and answers, and it never changes the index.

<!-- code: storage-code.json -->

Four changes, and four ways to update the index.

- **`hash_of_everything` separates two things:** the vector depends on the text and on the model, and the permission is only copied.
- **What is not in the source is deleted,** because the new index is made from the names of the source.
- **Change it:** add the date of each document. Must it be in the hash, or only copied?

<!-- end of code -->

In [storage.ipynb](example/storage.ipynb) you can change a rule, run each job, and read what the index says.

## How old can an answer be?

It is a decision of the business, so ask it with an example: “Finance corrects a rule at 10:00. When must the assistant know it?” If they say “tomorrow”, it is one job each night. If they say “in five minutes”, it is an event for each change, a queue, and retries. That is more to operate.

**A permission that is removed can need another speed than a text.** There are two ways. A small job copies only the permissions, every few minutes. Or the assistant asks the system that owns the document, for each result, just before it uses it: that is never late, and it adds time to each answer.

**And each day, compare the two sides:** the text, the permission, and the model of each section. It is the alarm for a job that stopped. To count the documents is not enough: of the four changes of this page, a count sees only the one that deletes.

<details>
<summary><b>Every change, and what must happen</b></summary>

| Event | What must happen | If not |
|-------|------------------|--------|
| **A document changes** | Replace all its chunks in one transaction | Old and new rules together, that contradict each other |
| **It is deleted** | Delete its chunks, and its copies in caches, traces, tests, and backups | The assistant continues to cite it |
| **A permission is removed** | Update it soon, apart from the text | Somebody reads what they should not |
| **The model or the cut changes** | Build a second index, compare, and switch | Mixed vectors, and no way back |

</details>

<details>
<summary><b>Where to keep the index</b></summary>

| Place | Use it when | Change it when |
|-------|-------------|----------------|
| **A file, or SQLite** | One process, and some tens of thousands of chunks | Several servers, or many writes at once |
| **The database that you have**, such as PostgreSQL with pgvector | You already operate it. Text, vectors, and permissions change in one transaction | The search slows down the rest |
| **A search engine**, such as OpenSearch | You also need a good search by words, and filters | You use it only for vectors |
| **A vector database**, such as Milvus, Pinecone, Qdrant, or Weaviate | Many millions of vectors, or many searches each second | The collection fits in your database: it is one more system to keep equal |

Start with the one that you have, and look at the others when a measurement asks for it.

</details>

<details>
<summary><b>Exact or approximate search, with times</b></summary>

An **exact** search compares the question with every vector. It misses nothing, and its time grows with the collection. An **approximate** one, such as HNSW [[1]](#references), looks at a part: it is much faster in large collections, and it can miss a good text without telling you.

We measured it with random vectors of 768 numbers, on a laptop (Apple M1 Max). It is another test, and not the handbooks:

| Texts | Only the comparison, in memory | Memory |
|------:|-------------------------------:|-------:|
| 10,000 | 0.7 ms | 31 MB |
| 100,000 | 9 ms | 307 MB |
| 1,000,000 | About 90 ms | 3.1 GB |

PostgreSQL took about 220 ms for 60,000 texts, because it also reads each row. Next to an answer that takes more than a second, it can be enough. If you go to an approximate index, compare its results with the exact ones, and look at the case of [people who may read little](permissions.md).

</details>

## Decide for a school

A school has 3,000 pages of rules, menus, and calendars, in a PostgreSQL that its team already operates. The menus change each week. The pages about a student can be read only by their family, and a family can lose that access from one day to the next, by order of a judge.

A provider offers a vector database that updates in one second. Your agent proposes one job each night that makes everything again, in the PostgreSQL. What do you take?

<details>
<summary><b>What we would answer</b></summary>

The plan of the agent is good for the texts. With 3,000 pages, making everything again each night is simple, and it repairs also what somebody forgot. An exact search in the database that they have can be enough: measure it.

It is not good for the access. One night is too late when a judge removes it. Copy the permissions with a small job every few minutes, or ask the system of the school for each result before it is used. Ask the school how many minutes it can accept: that number chooses between the two.

The other database solves neither of the two: it updates fast what a job sends to it, and the job is still yours.

</details>

## References

1. Malkov and Yashunin, [Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs](https://arxiv.org/abs/1603.09320).

*Measured with our [example](example/updates.py), without a database: we compare the index with the source. The times of PostgreSQL and of the comparison are of our tests for the first version of this guide. The recommendations without a source are ours.*
