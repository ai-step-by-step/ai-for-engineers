---
area: knowledge-systems
level: advanced
last_reviewed: 2026-12-27
learn: "To see the failures that give no error, and to write down who decides and when to review it."
---

# Who answers when it fails?

To operate an assistant is to see that it fails before the people who use it, and to know who does what then. It is harder than with other services, because a wrong answer gives no error.

Monday, 9:10. Your dashboard is green, and support says that the assistant answers about something else. Find what broke, and decide what to do.

<!-- web: incident -->

## Why was the dashboard green?

<!-- moves -->

A service that fails gives an error. An assistant that fails gives an answer. The alerts that you already have are necessary, and none of these three incidents made them ring.

**No signal saw the three.** Fixed questions each night see a search or instructions that got worse. They do not see an old rule, because the test is old too. Only the comparison with the documents sees that.

## What do I write before the next Monday?

| Write | For example |
|-------|-------------|
| **The number that rings** | Two sections less than last night in the fixed questions, or one section with another text or permission than its document |
| **Who receives it** | One name for each alert, and who follows if that person does not answer |
| **What people see meanwhile** | The sections without a written answer, if the search works. If it does not, a person |
| **How you go back** | The index, the model of embeddings, and the instructions of one version, together |
| **When it is over** | The fixed questions are as before, and the first complaint has its answer |

The numbers are an example. Choose yours with what changes on a normal day.

## Before you give it to a whole company

<details>
<summary><b>The three incidents in numbers, and the code</b></summary>

Three failures in our example. None of them gave an error:

| What happened | “Not found” | The same questions, each night | The index against the sources |
|---------------|-------------|--------------------------------|-------------------------------|
| A stricter prompt | From 0 to 11 of 26 | Right answers: from 15 to 12 | Equal |
| The questions use a new model, and the index the old one | We did not measure it | Right section in the first three: **from 26 to 4** | The texts and the permissions are equal |
| The job stopped, and a rule changed | We did not measure it, and we expect the same | We expect the same: the test is old too | **1 section is different** |

- **No signal sees the three.** Use the four together: errors, “not found”, fixed questions, and the difference with the sources.
- **Fixed questions are the cheapest one for the search:** they need no model that writes.
- **Tests get old with the documents.** When a rule changes, its question changes too.

**Try it:** in [operation.ipynb](example/operation.ipynb), cause each failure, and see which signal rings.

<!-- code: operation-code.json -->

Three failures, and what each signal shows.

- **`model_changed` is a real mistake:** two models with 384 numbers, so a database accepts both.
- **`job_stopped` compares the text and the permission,** and not dates. A date can be new with an old text.
- **Change it:** save the name of the model in the index and compare it. Which failure do you see now, before the first question?

<!-- end of code -->

</details>

<details>
<summary><b>What a company adds, and what fails without it</b></summary>

| It adds | Because without it |
|---------|--------------------|
| **A queue between the sources and the index** | One bad file stops all the others |
| **Versions of the index**: build, compare, and switch | A new model is a night without search |
| **The tests, before each change goes out** | People find what broke |
| **Time limits, and another way** | A model that does not answer leaves a blank page. Show the sections that you found, without a written answer |
| **Limits for each person** | One script uses the capacity of all |
| **A date to delete** traces and copies | You keep what you promised to delete |
| **A name for each alert** | It rings, and nobody knows whose it is |

</details>

<details>
<summary><b>Where the time goes, and how much capacity you need</b></summary>

In our store example, with small models on a laptop and one person, embedding the question took 10 to 20 ms with the model already in memory, comparing it with 22 texts 1 ms, and writing the answer 1.4 seconds. The model that writes takes most of it. So a faster index would not be noticed, and shorter texts would. Measure each part of yours before you change one.

**How much do you need?** Count it before you choose a server. With invented numbers: 2,000 people, and one of each ten asks three questions in the busiest hour, are 600 questions, or 0.17 each second. Plan for bursts of five times more: about one each second. If an answer takes 1.4 seconds, that is two at once. Then multiply the text of each question by the questions of a day, and compare it with the limits of your provider.

**A cache of answers** needs in its key the question, the groups of the person, and the versions of the index and the prompt. Without the groups, one person reads the answer of another. Start without it.

</details>

<details>
<summary><b>Build it, or use a service</b></summary>

| You choose | When | Change it when |
|------------|------|----------------|
| **Build it**, with your database and a model | You need to control the cut, the permissions, or the checks | Most of your time goes to connectors and formats |
| **A framework** | You want the usual pieces ready | You fight with it to see the prompt or the query |
| **A managed service** | Usual documents, a small team, and a cloud that you already use | You cannot repair a failure that matters |

Ask any of them for three things: the exact texts and scores of an answer, a filter with the permissions of each person, and a way to take your documents and questions out. [AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/introduction.html), [Google Cloud](https://docs.cloud.google.com/architecture/rag-capable-gen-ai-app-using-vertex-ai), and [Microsoft Azure](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide) publish designs that you can compare.

</details>

<details>
<summary><b>From a requirement to a decision</b></summary>

Start with what is true today in your system, and not with a list of parts:

| Requirement | Decision | See |
|-------------|----------|-----|
| People have different permissions | Groups from the login, in the query of each search. Test with a person who may read little | [Permissions](permissions.md) |
| People ask in several languages | A multilingual model of embeddings, and test questions in each language | [Embeddings](embeddings.md) |
| People search codes, names, or numbers | A rule for the codes, or a search by words next to the one by meaning | [Search](search.md) |
| A change must be seen in minutes | An event for each change, a queue, and an alert for the delay | [Storage](storage.md) |
| Documents may not leave your systems | Both models on your computers, or in a cloud account that your company approved | [Embeddings](embeddings.md) |
| A wrong answer has serious consequences | Checks in code, and a person who approves | [Answers](answers.md) |
| People outside the team can write documents | A separate source, a review before indexing, and attacks as tests | [Prompt injection](../tool-agent/prompt-injection.md) |
| An answer must start in about a second | Show the text while it is written, a smaller model, and no second look at first. But a check needs the complete draft: decide which one matters more | [Answers](answers.md) |
| One question needs several searches | First, divide the question in code. Then think of an agent that searches | [Workflow or agent](../tool-agent/workflow-or-agent.md) |

</details>

<details>
<summary><b>A decision written in one page</b></summary>

One page for each important choice, with the [template](../../templates/adr.md). This one is invented:

> **Context.** 200 people, 6,000 internal documents in English that change each day, and questions in English and Spanish. The documents of HR are only for HR. We already operate PostgreSQL.
>
> **Decision.** One search for each question, with chunks, vectors, and groups in PostgreSQL, and an exact search. A multilingual model of embeddings and the model that answers, both on our servers. The index is updated each night.
>
> **Why.** In our test, an exact search in 60,000 chunks took about 220 ms, and it does not lose texts for people who may read little. The questions in Spanish discard the models that are only for English.
>
> **We accept.** A change takes up to one day to appear, except a permission that is removed: a small job copies those every five minutes.
>
> **We will review it if** the slowest 5% of the searches take more than 500 ms, or the right text is in the first five for less than 90% of the questions in either language.

The last line is the one that is usually missing. Without it, nobody knows when the decision stopped being right.

</details>

<details>
<summary><b>The provider of the model does not answer for ten minutes: what do people see?</b></summary>

What you decided before. If the embeddings come from another place, the search still works: show the sections that it found, and say that there is no written answer. If the same provider makes them, the search by meaning stops too. Then a search by words, in your database, can bring the sections.

</details>

<details id="your-mission-direct-your-agent">
<summary><b>Your mission: make your own alerts ring</b></summary>

| Instead of | A person who directs says |
|------------|---------------------------|
| “Add monitoring” | “Four numbers each day: errors, not found, right section in the fixed questions, and sections whose text, permission, or model is different from the source” |
| “Make it robust” | “Turn off the model that answers in the test environment, and show me what the person sees” |
| “Document the system” | “Write the decision in one page, with what we accept and the number that would make us review it. Ask me for the facts that you do not have” |

**You finish when** each of the three failures of this page would ring an alert in your system, and the alert has a name.

</details>

*Measured with our [example](example/operation.py). The times and the calculation of capacity are of another example or invented, and the text says which. The recommendations without a source are ours.*
