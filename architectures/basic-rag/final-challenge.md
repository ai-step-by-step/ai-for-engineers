---
area: ai-architecture
level: advanced
last_reviewed: 2026-12-23
learn: "To go from requirements to decisions, and to repair a system that someone left badly set."
---

# A complete decision, and the final challenge

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/deciding-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/deciding-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/deciding-dark.svg">
  <img src="assets/deciding-light.svg" width="100%" alt="A requirement that is true today leads to a decision, its reason, and what would change it.">
</picture>

**Before you start:** you know the pages of the three levels, or you want to test yourself first.

**In short:** choose each part for a requirement that is true today, write why, and write what would make you change it. Then repair a system that someone left badly set.

## From a requirement to a decision

Choose what is true in your system:

<!-- web: requirements -->

| Requirement | Decision | See |
|-------------|----------|-----|
| Users have different permissions | Groups from the login, in the query of both searches. Test with a user who may read little | [Permissions](permissions.md) |
| Users ask in several languages | A multilingual embedding model, and test questions in each language | [Choosing models](choosing-models.md) |
| Users search codes, names, or numbers | Hybrid search or a reranker, if your test shows the need | [Hybrid search](hybrid-search.md), [search in stages](search-in-stages.md) |
| A change must be seen in minutes | An event for each change, a queue, and an alert for the delay | [Storing and updating](storing-and-updating.md) |
| Documents may not leave your systems | Both models on your computers, or in an approved cloud account | [Choosing models](choosing-models.md) |
| A wrong answer has serious consequences | Checks in code, and a person who approves | [Answering with sources](answering-with-sources.md) |
| People outside the team can write documents | A separate source, a review before indexing, and attacks as tests | [Prompt injection](../../concepts/prompt-injection.md) |
| Answers must start in about a second | Stream the text, a smaller model, and no reranker at first. But a check needs the complete draft: decide which one matters more | [Answering with sources](answering-with-sources.md) |
| Questions need several searches | First, split the question in code. Then consider an agent that searches | [Workflow or agent](../../decisions/workflow-or-agent.md) |

## A decision, complete

Write each important choice in a page, with the [ADR template](../../templates/adr.md). This one is invented:

> **Context.** 200 people, 6,000 internal documents in English that change each day, questions in English and Spanish. HR documents are only for HR. We already operate PostgreSQL.
>
> **Decision.** RAG with one search for each question. Chunks, vectors, and groups in PostgreSQL, with exact search. A multilingual embedding model and the answer model, both on our servers, so the HR chunks do not leave them. Index each night.
>
> **Why.** About 60,000 chunks: in our test, exact search took about 220 ms with vectors of 768 numbers, next to an answer that takes more than a second, and it does not lose chunks for people who may read little. The permissions are in the same transaction as the data. Spanish questions discard models that work only in English. Many multilingual models give 1,024 numbers, so the time will be longer: we measure it before we build the rest.
>
> **We accept.** A change takes up to one day to appear, except a permission that is removed: a small job copies those every five minutes.
>
> **We will review it if** the search takes more than 500 ms for the slowest 5%, or recall@5 is under 90% in either language.

The last line is the one that is usually missing. Without it, nobody knows when the decision stopped being right.

## Ask your agent

```text
Read architectures/basic-rag/final-challenge.md in github.com/ai-systems-atlas/ai-for-engineers.
Write the decision of my system in [folder], in the format of "A decision, complete".
Take the facts from the code and the measurements. Ask me for the ones that you do not find: do not invent sizes, times, or limits.
Write what we accept, and what would make us review it.
```

**Check its work:** read the last line first. If it has no number or event that you can observe, nobody will know when to review the decision.

## Final challenge

<!-- web: challenge -->

In section 6 of [level-1-prototype.ipynb](example/level-1-prototype.ipynb), you find and repair a real failure of the example, in code.

---

**Level 3.** Previous: [Operating it: audit, scale, and failures](operating.md)
