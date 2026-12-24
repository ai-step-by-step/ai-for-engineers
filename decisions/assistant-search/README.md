---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-24
learn: "To decide how an assistant looks for a technical answer, to say why, and to know when it does not need AI."
---

# How should my AI assistant search for technical answers?

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/begin-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/begin-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/begin-dark.svg">
  <img src="assets/begin-light.svg" width="100%" alt="One assistant and four questions that it receives: “What does AUTH-4012 mean?”, “Users have to log in again after each deploy”, “payment-service 2.4.1 returns 503”, and “Is payment-service down right now?”. For each one there is an open question: where should it look?">
</picture>

**In short:** an assistant for engineers receives very different questions. An error code, a problem in other words, an incident of one version, and “is it down right now?” do not need the same thing. You decide which one goes where, and you prove it with a test.

<!-- web: cases -->

## The options

| Option | How it finds | Use it when | It fails when |
|--------|--------------|-------------|---------------|
| **Exact lookup** | A table or a database: the code is there, or it is not | The question has an identifier | There is no identifier |
| **Keyword** (BM25) | Words in common. A rare word gives more points | People and documents use the same words | They use other words |
| **Semantic** | A model turns each text into numbers, and near means similar | People describe a problem in their own way | A small difference matters, such as 2.3.0 and 2.4.1 |
| **Hybrid** | Both lists, joined by position | The question has names and also a description | One of the lists is bad, and takes down the good one |
| **Filters** | Code removes what is of another service or version, and then a search orders the rest | Some data must be equal | The data of the documents is wrong or missing |
| **A tool** | It asks a system for its state of now | The answer changes each minute | The answer is written in a guide |
| **The model alone** | What it learned in its training | General knowledge, such as what HTTP 503 means | The answer is only in your company |

## What we measured

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/decide-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/decide-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/decide-dark.svg">
  <img src="assets/decide-light.svg" width="100%" alt="One assistant and four questions, each with a different way to look. 1, “What does AUTH-4012 mean?”: exact lookup, with no AI; a code that does not exist gives nothing. 2, “Users have to log in again after each deploy”: semantic search, the right guide in place 1, and with hybrid in place 9. 3, “503 in payment-service 2.4.1”: hybrid with filters, place 1, and without filters the incident of version 2.3.0 is first. 4, “Is payment-service down right now?”: a monitoring tool, because the documents only have an old incident.">
</picture>

An invented software company, with 49 short documents: error codes, guides, incidents, API documentation, and architecture decisions. How many questions had the right document:

| Questions | Exact | Keyword | Semantic | Hybrid | With filters |
|-----------|------:|--------:|---------:|-------:|-------------:|
| With an error code, **first place** | **8** of 8 | 6 | 7 | **8** | **8** |
| A service, a version, and a problem, **first place** | 0 of 8 | 5 | 7 | 7 | **8** |
| A problem in other words, **first three** | 0 of 8 | 1 | **3** | 1 | 1 |

**Try it:** in sections 2 to 7 of [level-1-decide.ipynb](example/level-1-decide.ipynb), open each search and see why it wins or loses.

Three things that we did not expect to be so clear:

- **Semantic search did find AUTH-4012.** We thought that it would confuse it with 4010, 4011, and 4013. The reason for a table is another one: it calls no model, and it can say “this code does not exist”. For AUTH-4099, each search returned a document.
- **Hybrid lost a document that semantic had.** For “users have to log in again”, the right guide went from place 1 to place 9.
- **The model alone invents with confidence.** We asked a small one, Qwen2.5 1.5B, about our eight codes. It was near the meaning of one, because “AUTH” helps to guess. For `gw-1009` it spoke about gravitational waves.

## When the document is the problem

With a problem in other words, no search was good. The guide explains the cause, and the person tells what they see. So we added one section to each of the ten guides:

```text
Common symptoms: Users are logged out after deployments.
Sessions disappear after restarting containers.
Authentication is lost when scaling instances.
```

| A problem in other words, first three | Keyword | Semantic | Hybrid |
|---------------------------------------|--------:|---------:|-------:|
| The guides as they were | 1 of 8 | 3 | 1 |
| With symptoms | 2 of 8 | **5** | 4 |

The guide of the sessions went from place 9 to place 1 in hybrid. But with three new questions that we set apart, semantic stayed the same: 1 of 3. A better text helps, and it does not replace a test with your own questions.

## A document says what happened. A tool says what happens now

“Is payment-service down right now?” The most similar document was *Payments down on 12 November*. It is closed, and it is about another day. An assistant that only searches can say that the service is down, with a source, and be wrong.

For the state of now, the assistant calls a tool, such as the API of your monitoring. **The guide says how to repair it, and the tool says if it is broken.** An incident can need both. How to give a tool to a model: [Agent with tools](../../architectures/tool-agent/README.md).

<!-- web: assistant -->

We tried all the combinations of these rules: none has what it needs for the 34 questions. The best ones arrive at 28, or at 30 with symptoms. Two questions, about a VPN and a coffee machine, are in no document, and a search always returns something. **Which failures you accept is a decision about your product, and not about the search.**

## Architecture decision: how to choose yours

1. **Collect 20 to 30 real questions**, each with its right document, and separate them by kind.
2. **Ask first if you need AI for that kind.** An identifier needs a table, and a state of now needs an API.
3. **What must be equal is a filter. What can be similar is a search.**
4. **Decide what happens when nothing is found**, and test it with questions that have no answer.
5. **Write your reason before the test**, and look at each kind apart. A total hides the kind that fails.

**A starting point, not a rule:** exact for codes, a tool for the state of now, filters when there is a version, and semantic for the rest. Move to hybrid when your own questions show that both lists help.

## Check that you understood

Decide, and say why, before you open the answers.

1. Your agent wants a vector database to find the owner of a service by its name. Do you approve it?
2. The assistant gives the solution of version 2.3.0 to a person who has 2.4.1. Your agent proposes a larger embedding model. What do you say?
3. After a change, the assistant never answers without evidence. What do you look at before you celebrate?

<details>
<summary><b>Answers</b></summary>

1. No. The name is an identifier, so a table is enough. It is exact, and it can say that the service does not exist.
2. Ask for a filter first. The version must be equal, and a search only says that two texts are similar.
3. How many times it asks for more details when the document exists. An assistant that answers nothing makes no mistakes.

</details>

## Your mission: direct your agent

Your company wants this assistant. You direct, and your agent writes the code. Give it the [documents](example/company/documents.json), the [status](example/company/status.json), and the [questions](example/questions.json), or use your own.

You start: tell your agent to read [AGENTS.md](../../architectures/rag/AGENTS.md), and say what you want to build. It asks about your case, raises the decisions that are open, and writes the code. You decide.

| Instead of | A person who directs says |
|------------|---------------------------|
| “Add hybrid search” | “Compare the searches with these questions. Show me each kind apart, and what each one loses” |
| “Make the search better” | “The questions without a code fail. Before you change the search, check if the guides say what the person sees” |
| “Is it ready?” | “What does it say for a code that does not exist, and for a service that is down now?” |

**You finish when** you can say which rule you chose for each kind of question, why, what still fails, and what would make you change it. At the end, run the [questions that we set apart](example/questions-fresh.json): do not open them before.

## References

1. Thakur et al., [BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models](https://arxiv.org/abs/2104.08663). Why BM25 is a baseline to compare with.
2. Cormack, Clarke, and Büttcher, [Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods](https://doi.org/10.1145/1571941.1572114). How the two lists are joined.

*Measured with our [example](example/search.py) and the model `BAAI/bge-small-en-v1.5`. In the assistant, no model writes: “had what it needed” means that the right document, or the live status, was in what a model would read. We count the calls, we do not measure time or cost. We wrote the documents and the questions, one title uses the same words as a question, and we chose the limit of “similar enough”, 0.6, after we saw the results. These are few questions: another model, or your data, can give another order. The recommendations without a source are ours.*

---

**A decision of RAG.** The complete path: [Basic RAG](../../architectures/basic-rag/README.md)
