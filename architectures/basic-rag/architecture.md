---
area: ai-architecture
level: advanced
last_reviewed: 2026-12-22
---

# Architecture: from prototype to production

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/production-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/production-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/production-dark.svg">
  <img src="assets/production-light.svg" width="100%" alt="A production RAG system. Ingestion: sources, queue, extract and chunk, embed, index. Question: user with login, API, search with permissions, answer model, checks. Around both: traces, evaluation, and alerts.">
</picture>

**Before you start:** read the pages about [storing](storing-and-querying.md), [answering](answering-with-sources.md), and [models](choosing-models.md).

**In short:** the four stages stay the same from a laptop to production. What grows is around them: how documents enter, who may read, how you know that it still works, and what happens when a part fails. Add each part for a requirement that you can name.

## Three sizes

### 1. Prototype: does the idea work?

One process, one file for the index, and you as the user. This is our [example](example/README.md): 8 documents, SQLite, and exact search.

- **It must have:** real documents, 25 real questions with their answers, and saved traces.
- **It can wait:** a user interface, a queue, an approximate index, a reranker.
- **You move on when** the search finds the right chunk for the questions, and someone who knows the subject has read the answers.

### 2. Internal application: can other people use it?

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/internal-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/internal-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/internal-dark.svg">
  <img src="assets/internal-light.svg" width="100%" alt="An internal application. A scheduled job reads the sources and updates the database, which has chunks, vectors, and permissions. A user with a login asks the API, which searches with the groups of the user, calls the answer model, checks the answer, and saves a trace.">
</picture>

| What it adds | Why |
|--------------|-----|
| **Login, and groups in the query** | Now there are documents that not everyone may read |
| **A scheduled job for ingestion**, with a report | Documents change without you, and an extraction that fails must be seen |
| **One database** for chunks, vectors, and permissions | One transaction, one backup |
| **Traces and a button for "this is wrong"** | The real questions are not the ones that you imagined |
| **The tests, run by hand before each change** | A new prompt can repair one question and break three |

### 3. Production: does it hold when something fails?

| What it adds | Why | Without it |
|--------------|-----|------------|
| **A queue between the sources and the index** | Changes arrive in bursts, and the embedding API has limits | One bad file stops all the others |
| **Versions of the index** | A new model or cut is built apart, compared, and switched | A change of model is a night without search |
| **Evaluation in the release process** | The same questions run for each change of prompt, model, or cut | You learn about it from users |
| **Timeouts, retries, and a fallback** | Models and APIs fail. A useful fallback is to show the chunks found, without a written answer | A blank page |
| **Limits for each user** | One script can use all the capacity | Everyone waits |
| **Alerts about quality, not only errors** | "Not found" goes from 10% to 30%, and all the responses are 200 OK | A silent failure |
| **Retention and deletion** | Traces have questions of people, and pieces of documents. Decide who reads them too: a trace of an HR question is an HR document | You keep what you promised to delete, or a developer reads salaries |

## Where the time goes

Measured in our example, with small models on a laptop, for one user:

| Stage | Typical time |
|-------|-------------:|
| Embed the question | About 300 ms, or 10 ms if the model is already in memory |
| Compare with 22 chunks, in plain Python | 1 ms |
| Write the complete answer | 1.4 s |

Our server keeps one model in memory, so after each answer it loads the embedding model again. That is a choice for a laptop: in a server, keep both loaded.

The answer model takes most of the time. So a faster index would not be noticed here, and a shorter prompt or a smaller model would. Showing the text while it is written also feels faster, but then the user reads it before the code has checked it: choose one of the two. Measure each stage apart in yours: a slow search and a slow model need different repairs.

## Who does what

Separate the two programs from the first version, also if they run on the same computer:

| Component | Its responsibility | It must not |
|-----------|--------------------|-------------|
| **Ingestion** | Extract, cut, embed, and save, with permissions | Serve questions |
| **Search service** | Return chunks that this user may read, with their scores | Know anything about prompts |
| **Answer service** | Build the prompt, call the model, check, and save the trace | Read the index without the search |
| **Evaluation** | Test the search and the answers apart, with fixed questions | Use the questions that you repaired as the only proof |

The border between search and answers pays for itself: you test the search without a model, other applications can use it, and later an agent can call it as a [tool](../tool-agent/README.md).

## From a requirement to a decision

Choose what is true in your system:

<!-- web: requirements -->

| Requirement | Decision | See |
|-------------|----------|-----|
| Users have different permissions | Groups from the login, in the query of both searches. Test with a user who may read little | [Storing and querying](storing-and-querying.md) |
| Users ask in several languages | A multilingual embedding model, and test questions in each language | [Choosing models](choosing-models.md) |
| Users search codes, names, or numbers | Hybrid search, if your test shows the need | [Embeddings and search](embeddings-and-search.md) |
| A change must be seen in minutes | An event for each change, a queue, and an alert for the delay | [Storing and querying](storing-and-querying.md) |
| Documents may not leave your systems | Both models on your computers, or in an approved cloud account | [Choosing models](choosing-models.md) |
| A wrong answer has serious consequences | Checks in code, and a person who approves | [Answering with sources](answering-with-sources.md) |
| People outside the team can write documents | A separate source, a review before indexing, and attacks as tests | [Prompt injection](../../concepts/prompt-injection.md) |
| Answers must start in about a second | Stream the text, a smaller model, and no reranker at first. But a check needs the complete draft: decide which one matters more | [Answering with sources](answering-with-sources.md) |
| Questions need several searches | First, split the question in code. Then consider an agent that searches | [Workflow or agent](../../decisions/workflow-or-agent.md) |

## Architecture decision: build or use a managed service?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Build it**, with your database and a model API | You need control of the cut, the permissions, or the checks | You maintain it | Most of your time goes to extraction and connectors |
| **A framework** | You want connectors and usual patterns ready | Its abstractions hide the prompt and the query, and change often | You fight with it to change one step |
| **A managed RAG service** | Usual documents, a small team, and a cloud that you already use | Less control, and it is harder to see why an answer failed | You cannot repair a failure that matters |

Whichever you choose, ask for three things: see the exact chunks and scores of an answer, filter by the permissions of each user, and take your questions and documents with you.

Large providers publish their own reference architectures. They are useful to compare components, with their products in each box: [AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/introduction.html), [Google Cloud](https://docs.cloud.google.com/architecture/rag-capable-gen-ai-app-using-vertex-ai), and [Microsoft Azure](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide).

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

*The sizes and limits here are our recommendations, not standards. The example runs only the first size: we have not operated the third one with this code.*

---

**Page 7 of 8.** Previous: [What to use](choosing-models.md) · Next: [Evaluating and fixing it](evaluating-and-fixing.md)
