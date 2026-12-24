---
area: knowledge-systems
level: advanced
last_reviewed: 2026-12-24
learn: "To see the failures that give no error, and to write down who decides and when to review it."
---

# Who answers when it fails?

Your agent writes the code. You decide what to build, why, and whether it is right.

<!-- web: running -->

## An assistant can be wrong with everything green

A service that fails gives an error. An assistant that fails gives an answer. So the alerts that you already have are necessary, and they do not see the most common failures of a RAG.

## What we measured

Three failures in our example. None of them gave an error:

| What happened | “Not found” | The same questions, each night | The index against the sources |
|---------------|-------------|--------------------------------|-------------------------------|
| A stricter prompt | From 0 to 11 of 26 | Right answers: from 15 to 12 | Equal |
| The questions use a new model, and the index the old one | We did not measure it | Right section in the first three: **from 26 to 4** | The texts are equal |
| The job stopped, and a rule changed | The same | The same: the test is old too | **1 section is different** |

- **No signal sees the three.** Use the four together: errors, “not found”, fixed questions, and the difference with the sources.
- **Fixed questions are the cheapest one for the search:** they need no model that writes.
- **Tests get old with the documents.** When a rule changes, its question changes too.

**Try it:** in [operation.ipynb](example/operation.ipynb), cause each failure, and see which signal rings.

<!-- code: operation-code.json -->

Three failures, and what each signal shows.

- **`model_changed` is a real mistake:** two models with 384 numbers, so a database accepts both.
- **`job_stopped` compares texts,** and not dates. A date can be new with an old text.
- **Change it:** save the name of the model in the index and compare it. Which failure do you see now, before the first question?

<!-- end of code -->

## What a company adds

| It adds | Because without it |
|---------|--------------------|
| **A queue between the sources and the index** | One bad file stops all the others |
| **Versions of the index**: build, compare, and switch | A new model is a night without search |
| **The tests, before each change goes out** | People find what broke |
| **Time limits, and another way** | A model that does not answer leaves a blank page. Show the sections that you found, without a written answer |
| **Limits for each person** | One script uses the capacity of all |
| **A date to delete** traces and copies | You keep what you promised to delete |
| **A name for each alert** | It rings, and nobody knows whose it is |

## Where the time goes

In our store example, with small models on a laptop and one person, embedding the question took 10 to 20 ms, comparing it with 22 texts 1 ms, and writing the answer 1.4 seconds. The model that writes takes most of it. So a faster index would not be noticed, and shorter texts would. Measure each part of yours before you change one.

**How much do you need?** Count it before you choose a server. With invented numbers: 2,000 people, and one of each ten asks three questions in the busiest hour, are 600 questions, or 0.17 each second. Plan for bursts of five times more: about one each second. If an answer takes 1.4 seconds, that is two at once. Then multiply the text of each question by the questions of a day, and compare it with the limits of your provider.

**A cache of answers** needs in its key the question, the groups of the person, and the versions of the index and the prompt. Without the groups, one person reads the answer of another. Start without it.

## Build it, or use a service

| You choose | When | Change it when |
|------------|------|----------------|
| **Build it**, with your database and a model | You need to control the cut, the permissions, or the checks | Most of your time goes to connectors and formats |
| **A framework** | You want the usual pieces ready | You fight with it to see the prompt or the query |
| **A managed service** | Usual documents, a small team, and a cloud that you already use | You cannot repair a failure that matters |

Ask any of them for three things: the exact texts and scores of an answer, a filter with the permissions of each person, and a way to take your documents and questions out. [AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/retrieval-augmented-generation-options/introduction.html), [Google Cloud](https://docs.cloud.google.com/architecture/rag-capable-gen-ai-app-using-vertex-ai), and [Microsoft Azure](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide) publish designs that you can compare.

## Write the decision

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

## Check that you understood

Decide, and say why, before you open the answers.

1. All the alerts are green, and people say that the answers are old. What do you compare?
2. The provider of the model does not answer for ten minutes. What does the person see?
3. Your agent proposes to change the model of embeddings on Friday, in the same index. What do you say?

<details>
<summary><b>Answers</b></summary>

1. The index with the sources: number of documents, and texts. And ask when the job last finished.
2. What you decided before. The search still works, so show the sections that it found, and say that there is no written answer.
3. No. In a second index, with the same questions in both, and a switch that you can undo.

</details>

## Your mission: direct your agent

| Instead of | A person who directs says |
|------------|---------------------------|
| “Add monitoring” | “Four numbers each day: errors, not found, right section in the fixed questions, and sections that are different from the source” |
| “Make it robust” | “Turn off the model that answers in the test environment, and show me what the person sees” |
| “Document the system” | “Write the decision in one page, with what we accept and the number that would make us review it. Ask me for the facts that you do not have” |

**You finish when** each of the three failures of this page would ring an alert in your system, and the alert has a name.

*Measured with our [example](example/operation.py). The times and the calculation of capacity are of another example or invented, and the text says which. The recommendations without a source are ours.*
