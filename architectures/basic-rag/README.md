---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-23
learn: "What each part of a RAG system does, when it is worth it, and where a wrong answer starts."
---

# How RAG works, and when to use it

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/blueprint-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/blueprint-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/blueprint-dark.svg">
  <img src="assets/blueprint-light.svg" width="100%" alt="Technical drawing of basic RAG in four steps. 1, cut: the documents are divided into chunks, one for each rule. 2, filter: a private chunk is left out before the search. 3, search: the question finds the chunk about opened items. 4, answer: a robot answers “Yes, within 14 days”, with its source. In red, where each step fails: a cut in the middle of a rule, a private chunk gets in, the right chunk stays out, and a number changes.">
</picture>

**Before you start:** you can read Python, and you know what [tokens](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/what-is-a-token.md), [embeddings](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/what-is-an-embedding.md), and [RAG](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/what-is-rag.md) are. If not, those three short lessons of AI Made Simple are enough.

**In short:** retrieval-augmented generation (RAG) separates knowledge from the model. You keep the knowledge in an index that you control, retrieve a few relevant chunks for each question, and the model answers from them and cites them [[1]](#references). The quality has a limit: what the search does not find, the model cannot use.

## What you gain, and what you take on

| You gain | You take on |
|----------|-------------|
| Knowledge that changes without training a model | An ingestion pipeline that keeps the index in sync, deletions included |
| Answers that a person can check in the source | A second place where the system can fail: the search |
| Permissions for each document | Applying them in the search, because the model does not know who asks |
| Short prompts, although the collection is large | Losing what stayed out of the prompt |

## The system: two programs and one index

**Indexing** runs when a document changes. **Querying** runs on each question. They run at different times, fail in different ways, and scale separately. Two things join them: the index, and the embedding model, which must be the same.

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/system-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/system-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/system-dark.svg">
  <img src="assets/system-light.svg" width="100%" alt="Two lines. Once, and again when a document changes: documents, chunks, embedding model, index. On each question: question, the same embedding model, search in the index, prompt, answer model, checks in code.">
</picture>

| Stage | In the example | Decides |
|-------|----------------|---------|
| Extract and chunk | `read_document()` in [rag.py](example/rag.py) | What can be found. A fact cut in two is not in any chunk |
| Embed and store | `ingest()` | What "similar" means, and which filters are possible later |
| Retrieve | `retrieve()` | What the model gets to read |
| Generate and check | `answer()` | What the user sees |

This is the complete query side, without the details. (The code of the example calls a chunk a *passage*.)

```python
def answer(question, user, k=3):
    query = embed([question], "query")[0]
    # permissions first, and then the k closest. Here each chunk has one group
    allowed = [c for c in index if c["access"] in ACCESS[user]]
    allowed.sort(key=lambda c: -similarity(query, c["vector"]))
    chunks = allowed[:k]
    draft = chat(RULES, format(chunks) + question)
    # code checks the source, the numbers, and the links
    return draft if passes(draft, chunks) else NOT_FOUND
```

The checks in code are limits, not a proof. They reject an invented source or a changed number, and they accept a false sentence that has a real source. See [Answering with sources](answering-with-sources.md). If a chunk can belong to several groups, compare two lists, as in [Permissions for each user](permissions.md).

<!-- web: trace -->

## Architecture decision: do you need RAG?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **All the documents in the prompt** | They fit in the context, and everyone may read all of them. Anthropic suggests it below about 200,000 tokens [[3]](#references) | You send everything on each question, although some providers can cache the repeated part. Details in the middle of a long context can be missed [[2]](#references) | The collection grows, answers get slow, or users have different permissions |
| **RAG**, one search for each question | Many or changing documents, and the answer is in a few chunks | You operate an index, and an answer depends on one search | Many questions need several searches, or evidence from many documents |
| **Agentic retrieval**: the model decides what to search, and how many times | Questions with several steps, or several sources | More calls and latency, and a path that is harder to test | Most questions need only one search. Go back to simple RAG |
| **SQL or an API** | The answer is a record, a total, or a current state | It needs structured data | Users also ask about free text. Then combine them |
| **Fine-tuning** | You need another behavior or format | It does not give reliable facts, or citations | What was missing was a fact. Then use RAG |

**A starting point:** put all the documents in the prompt, if they fit, and measure. Move to RAG for a reason that you can name: size, latency, permissions, or citations. See [Prompting, RAG, or fine-tuning](../../decisions/prompting-rag-or-fine-tuning.md).

## Where it fails

From outside, most failures look alike: an answer that sounds right. The chunk was cut in two, the search did not find it, the index was old, the model changed a number, or a document had a hidden order. The [table of failures](testing.md#find-the-stage) says where to look for each one.

So the first question about a wrong answer is not "which model?" but **"was the right chunk in the prompt?"** If not, look at the chunks and the search. If it was, look at the prompt and the model. To answer it, save the question, the chunks with their scores, the draft, the final answer, and the check that rejected it. The example does it in `traces.jsonl`.

## Ask your agent

```text
Read architectures/basic-rag/README.md in github.com/ai-systems-atlas/ai-for-engineers.
My case: [which documents, how many, how often they change, and who asks].
Do I need RAG, or is a simpler option enough? Compare my case with its table of options.
If you need a fact that I did not give, ask me. Tell me which fact would change your answer.
```

**Check its work:** it should name a simpler option, and say why it is or is not enough. If it recommends RAG without asking about size and permissions, ask again.

## The path

The same example grows in three levels. Each one explains only what it adds. There are three ways to use it, in any order:

- **Read** a page to know what to decide.
- **Try it** in the notebook of the level: predict, run, and compare. You change values, not programs.
- **Build it** with your agent. [AGENTS.md](AGENTS.md) tells it how, and which decisions are yours. Each page also has a question for your agent, and what to check in its work.

### Level 1: a prototype

One computer, one user, and documents that anyone may read.

1. **How RAG works, and when to use it.** You are here
2. **[Preparing documents](preparing-documents.md).** Where to cut, and what to save with each chunk
3. **[Embeddings and semantic search](embeddings-and-search.md).** How the right chunk is found
4. **[Answering with sources](answering-with-sources.md).** The prompt, the citations, and the checks
5. **[Test it with 25 questions](testing.md).** Find the stage that failed

**Try it:** the notebook [level-1-prototype.ipynb](example/level-1-prototype.ipynb) builds and tests this prototype, step by step.

**Build it:** ask your agent: "Follow architectures/basic-rag/[AGENTS.md](AGENTS.md) to build level 1 with my documents in [folder]."

**Go to level 2 when** other people will use it, or the documents change.

### Level 2: a chat for real users

6. **[Storing and updating the documents](storing-and-updating.md).** So that an answer is not old
7. **[A conversation with history](conversation.md).** "And for a gift?"
8. **[Keyword and hybrid search](hybrid-search.md).** Codes, names, and synonyms
9. **[Improving it with real use](improving.md).** Traces, a button for "this is wrong", and tests before each change

**Try it:** the notebook [level-2-chat.ipynb](example/level-2-chat.ipynb) adds a conversation, a second search, and reports of wrong answers.

**Build it:** "Follow architectures/basic-rag/[AGENTS.md](AGENTS.md) to take my prototype in [folder] to level 2."

**Go to level 3 when** not everyone may read the same, or there are several sources and teams. If that is true from the first day, read [Permissions for each user](permissions.md) before you build level 1.

### Level 3: a company

10. **[Permissions for each user](permissions.md).** What the search may not return
11. **[Search in stages](search-in-stages.md).** Several searches, one list, and a reranker
12. **[Operating it](operating.md).** Audit, scale, and failures
13. **[A complete decision, and the final challenge](final-challenge.md)**

**Try it:** the notebook [level-3-company.ipynb](example/level-3-company.ipynb) adds permissions, a reranker, and an audit of an answer.

**Build it:** "Follow architectures/basic-rag/[AGENTS.md](AGENTS.md) to take my chat in [folder] to level 3. Start with the permissions."

### To choose, at any level

- **[Types of chunks](types-of-chunks.md)**, **[types of embeddings](types-of-embeddings.md)**, and **[the two models](choosing-models.md)**: which one, and when.

## References

1. Lewis et al., [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401). The original method also trains the model; the architecture here uses an existing one.
2. Liu et al., [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172). The effect varies by model and task.
3. Anthropic, [Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval). It is a guide figure from 2024, not a limit.

*The answers and scores come from our example: an invented store, 19 public chunks, `nomic-embed-text` for the search, and `qwen3:4b-instruct` for the answers. The recommendations without a source are ours.*

---

**Level 1.** Next: [Preparing documents: from files to chunks](preparing-documents.md)
