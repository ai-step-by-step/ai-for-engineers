---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-24
learn: "To keep the index equal to its sources, and to choose where it lives."
---

# Where do the documents live, and who updates them?

Your agent writes the code. You decide what to build, why, and whether it is right.

<!-- web: updating -->

## The assistant answers from a copy

The index is a copy of your documents, cut and with vectors. When a document changes, the copy does not know it. So a RAG has two programs, and only the second one is the chat:

| Program | When it runs | It must not |
|---------|--------------|-------------|
| **The job**: extract, cut, make the vectors, save | When a document changes | Answer questions |
| **The assistant**: search, and answer | On each question | Change the index |

## What we measured

We made four changes in a copy of our 24 sections, and we compared the index with the source after each way of updating it. The number is how many vectors must be made again:

| What changes | Add the new | Hash of the text | Text, model, and permission | All again |
|--------------|-------------|------------------|-----------------------------|-----------|
| A text | Old | Right, 1 | Right, 1 | Right, 24 |
| A document is deleted | Old | Right, 0 | Right, 0 | Right, 23 |
| A permission is removed | Old | **Old** | Right, 0 | Right, 24 |
| The model of embeddings | Old | **Old** | Right, 24 | Right, 24 |

- **The first way fails in all of them, and it gives no error.** It is easy to write, and it works on the first day.
- **A hash of the text looks complete, and it misses two.** The permission and the model are not in the text.
- **Making everything again is always right.** With a small collection it is a good first version.

**Try it:** in [storage.ipynb](example/storage.ipynb), change a rule, run each job, and read what the index says.

<!-- code: storage-code.json -->

Four changes, and four ways to update the index.

- **`hash_of_everything` separates two things:** the vector depends on the text and on the model, and the permission is only copied.
- **What is not in the source is deleted,** because the new index is made from the names of the source.
- **Change it:** add the date of each document. Must it be in the hash, or only copied?

<!-- end of code -->

## Every change, and what must happen

| Event | What must happen | If not |
|-------|------------------|--------|
| **A document changes** | Replace all its chunks in one transaction | Old and new rules together, that contradict each other |
| **It is deleted** | Delete its chunks, and its copies in caches, traces, tests, and backups | The assistant continues to cite it |
| **A permission is removed** | Update it soon, apart from the text | Somebody reads what they should not |
| **The model or the cut changes** | Build a second index, compare, and switch | Mixed vectors, and no way back |

**Decide how old an answer may be.** “One night” is one job each day. “Five minutes” is an event for each change, a queue, and retries. And count the documents of both sides each day: it is the cheapest alarm.

## Where to keep it

| Place | Use it when | Change it when |
|-------|-------------|----------------|
| **A file, or SQLite** | One process, and some tens of thousands of chunks | Several servers, or many writes at once |
| **The database that you have**, such as PostgreSQL with pgvector | You already operate it. Text, vectors, and permissions change in one transaction | The search slows down the rest |
| **A search engine**, such as OpenSearch | You also need a good search by words, and filters | You use it only for vectors |
| **A vector database**, such as Milvus, Pinecone, Qdrant, or Weaviate | Many millions of vectors, or many searches each second | The collection fits in your database: it is one more system to keep equal |

Start with the one that you have, and look at the others when a measurement asks for it.

## Exact or approximate

An **exact** search compares the question with every vector. It misses nothing, and its time grows with the collection. An **approximate** one, such as HNSW [[1]](#references), looks at a part: it is much faster in large collections, and it can miss a good text without telling you.

We measured it with random vectors of 768 numbers, on a laptop (Apple M1 Max). It is another test, and not the handbooks:

| Texts | Only the comparison, in memory | Memory |
|------:|-------------------------------:|-------:|
| 10,000 | 0.7 ms | 31 MB |
| 100,000 | 9 ms | 307 MB |
| 1,000,000 | About 90 ms | 3.1 GB |

PostgreSQL took about 220 ms for 60,000 texts, because it also reads each row. Next to an answer that takes more than a second, it can be enough. If you go to an approximate index, compare its results with the exact ones, and look at the case of [people who may read little](permissions.md).

## Check that you understood

Decide, and say why, before you open the answers.

1. Somebody corrects a document at 10:00, and the job runs each night. What does the assistant say at 11:00?
2. A person leaves a project, and the text of the documents does not change. Your job uses a hash of the text. What happens?
3. Your agent wants a vector database for 3,000 documents, and you already have PostgreSQL. What do you ask?

<details>
<summary><b>Answers</b></summary>

1. The old rule, with a real source. Decide if that is acceptable, and show the date of the document in the answer.
2. Nothing, and that is the problem: this person continues to read them through the assistant.
3. Which measurement asks for it. With that size, an exact search in the database that you have is a good first version, and there is one system less to keep equal.

</details>

## Your mission: direct your agent

| Instead of | A person who directs says |
|------------|---------------------------|
| “Load the documents” | “Write the job apart from the chat. If I run it two times, the second one must do nothing” |
| “Update the index” | “In a copy, change a text, delete a document, and remove a permission. Show me the answer before and after” |
| “Use a vector database” | “Measure an exact search in our PostgreSQL with our number of chunks, and then we decide” |

**You finish when** you can say how old an answer can be, what happens with each of the four changes, and who sees that the job stopped.

## References

1. Malkov and Yashunin, [Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs](https://arxiv.org/abs/1603.09320).

*Measured with our [example](example/updates.py), without a database: we compare the index with the source. The times of PostgreSQL and of the comparison are of our tests for the first version of this guide. The recommendations without a source are ours.*
