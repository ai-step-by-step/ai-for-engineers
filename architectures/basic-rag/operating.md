---
area: ai-architecture
level: advanced
last_reviewed: 2026-12-23
learn: "What a system for a company adds, and which requirement asks for each part."
---

# Operating it: audit, scale, and failures

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/production-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/production-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/production-dark.svg">
  <img src="assets/production-light.svg" width="100%" alt="A production RAG system. Ingestion: sources, queue, extract and chunk, embed, index. Question: user with login, API, search with permissions, answer model, checks. Around both: traces, evaluation, and alerts.">
</picture>

**Before you start:** read [Permissions for each user](permissions.md).

**In short:** the four stages stay the same from a laptop to production. What grows is around them: how documents enter, who may read, how you know that it still works, and what happens when a part fails. Add each part for a requirement that you can name.

## What a system for a company adds

| What it adds | Why | Without it |
|--------------|-----|------------|
| **A queue between the sources and the index** | Changes arrive in bursts, and the embedding API has limits | One bad file stops all the others |
| **Versions of the index** | A new model or cut is built apart, compared, and switched | A change of model is a night without search |
| **Evaluation in the release process** | The same questions run for each change of prompt, model, or cut | You learn about it from users |
| **Timeouts, retries, and a fallback** | Models and APIs fail. A useful fallback is to show the chunks found, without a written answer | A blank page |
| **Limits for each user** | One script can use all the capacity | Everyone waits |
| **Alerts about quality, not only errors** | "Not found" goes from 10% to 30%, and all the responses are 200 OK | A silent failure |
| **Retention and deletion** | Traces have questions of people, and pieces of documents. Decide who reads them too: a trace of an HR question is an HR document | You keep what you promised to delete, or a developer reads salaries |

**The example of this guide is for learning.** It has SQLite in a file, one process, and users that you write by hand, without a login. Do not put it in front of a company. Take from it what does not depend on the size: the four stages, the filter before the search, the checks, the traces, and the tests.

<!-- web: building -->

## Where the time goes

Measured in our example, with small models on a laptop, for one user:

| Stage | Typical time |
|-------|-------------:|
| Embed the question | About 300 ms, or 10 to 20 ms if the model is already in memory |
| Compare with 22 chunks, in plain Python | 1 ms |
| Write the complete answer | 1.4 s |

Our server keeps one model in memory, so after each answer it loads the embedding model again. That is a choice for a laptop: in a server, keep both loaded.

The answer model takes most of the time. So a faster index would not be noticed here, and a shorter prompt or a smaller model would. Showing the text while it is written also feels faster, but then the user reads it before the code has checked it: choose one of the two. Measure each stage apart in yours: a slow search and a slow model need different repairs.

## How much capacity do you need?

Calculate it before you choose a model or a server. An example with invented numbers for the company, and the times of our laptop:

| Step | Example |
|------|---------|
| **Questions in the busiest hour** | 2,000 people, and 1 of each 10 asks 3 questions: 600 |
| **Questions for each second** | 600 / 3,600 = 0.17 on average. Plan for bursts, such as 5 times more: 0.8 |
| **Answers at the same time** | 0.8 for each second, and 1.4 s for each one: about 1.2, so 2 at once |
| **Text for each question** | 3 chunks, about 450 characters in our example, plus the instructions and the question. Count them with the tokenizer of your model |

Then multiply the text by the questions of a day: that is what you compare with the limits of a provider, for each minute, and with your budget. The first number to change is usually the number and the size of the chunks, not the model.

**A cache** saves an answer or an embedding to use it again. The embedding of a question is safe to share. An answer is not: its key needs the question, the groups of the user, and the versions of the index and of the prompt. Without the groups, one person reads the answer of another. Without the version of the index, a deleted document keeps answering. Start without a cache of answers, and add it only if your traces show that the same questions repeat.

## Who does what

Separate the two programs from the first version, also if they run on the same computer:

| Component | Its responsibility | It must not |
|-----------|--------------------|-------------|
| **Ingestion** | Extract, cut, embed, and save, with permissions | Serve questions |
| **Search service** | Return chunks that this user may read, with their scores | Know anything about prompts |
| **Answer service** | Build the prompt, call the model, check, and save the trace | Read the index without the search |
| **Evaluation** | Test the search and the answers apart, with fixed questions | Use the questions that you repaired as the only proof |

The border between search and answers pays for itself: you test the search without a model, other applications can use it, and later an agent can call it as a [tool](../tool-agent/README.md).

## Architecture decision: build or use a managed service?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Build it**, with your database and a model API | You need control of the cut, the permissions, or the checks | You maintain it | Most of your time goes to extraction and connectors |
| **A framework** | You want connectors and usual patterns ready | Its abstractions hide the prompt and the query, and change often | You fight with it to change one step |
| **A managed RAG service** | Usual documents, a small team, and a cloud that you already use | Less control, and it is harder to see why an answer failed | You cannot repair a failure that matters |

**A starting point:** build the first version with your database and a model API, even if you buy later. With your own questions and measurements, you can compare the products.

**Signs in production:** nobody can say why an answer failed, each repair waits for a provider, or the team spends more time on connectors than on answers.

Whichever you choose, ask for three things: see the exact chunks and scores of an answer, filter by the permissions of each user, and take your questions and documents with you.

Large providers publish their own reference architectures. They are useful to compare components, with their products in each box: [AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/introduction.html), [Google Cloud](https://docs.cloud.google.com/architecture/rag-capable-gen-ai-app-using-vertex-ai), and [Microsoft Azure](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide).

## Ask your agent

```text
Read architectures/basic-rag/operating.md in github.com/ai-systems-atlas/ai-for-engineers.
Read my system in [folder]. For each row of the table "What a system for a company adds", tell me if I have it, and in which file.
For what is missing, tell me what a user would see if it fails tomorrow.
Order them by the damage in my case. Do not build anything yet.
```

**Check its work:** each "yes" needs a file or a test. Choose the first one or two: a small internal tool does not need the complete table.

## Check that you understood

1. Your prototype works. Someone proposes a vector database, a reranker, and an agent for the first release. What do you ask?
2. Why is a "not found" rate an alert, if it is not an error?
3. Which component would you separate first, and why?

<details>
<summary><b>Answers</b></summary>

1. Which requirement needs each one, and which measurement shows it.
2. Because it is how a broken ingestion, a deleted index, or a wrong filter looks from outside.
3. Ingestion from questions. They have different loads and failures, and a slow extraction must not affect a user.

</details>

*The sizes and limits here are our recommendations, not standards. We have not operated a system of this size with this code.*

---

**Level 3.** Previous: [Search in stages, with a reranker](search-in-stages.md) · Next: [A complete decision, and the final challenge](final-challenge.md)
