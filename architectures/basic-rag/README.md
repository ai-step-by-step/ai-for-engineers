---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-21
---

# Reference architecture: basic RAG

![Animated diagram. Documents are split into passages and indexed. A question arrives, the system searches the index, removes a passage the user may not see, and sends the rest to the model, which answers and cites its source. When no passage is relevant, the system says so.](assets/basic-rag.svg)

*The documents and the answer are invented for illustration. [View without animation](assets/basic-rag-static.svg).*

**In short:** retrieval-augmented generation (RAG) finds passages in your documents and gives them to the model, so it can answer from them and cite them [[1]](#references). If the right passage is not found, a better model will not supply it.

**Use this when** answers must come from private or changing documents that do not fit comfortably in the model's context.

**Build it with your agent:** ask it to follow [AGENTS.md](AGENTS.md). It asks for your decisions, builds in small steps, tests the result, and explains it.

## What to get right

- **Retrieval first:** much of the quality depends on finding the right passage.
- **Permissions before the model:** once a passage reaches the model, it can appear in the answer [[5]](#references).
- **Two separate tests:** did it find the passage, and did it answer from it [[4]](#references)?
- **A way to say "I don't know":** include questions your documents cannot answer.

## When NOT to use this architecture

| Situation | Consider first |
|-----------|----------------|
| The documents are few and fit in the model's context | Send them directly |
| The answer is a record or a total | A database query or an API |
| The question depends on relationships between many entities | A knowledge graph |
| Users only need to find a document | A search engine |

## Go deeper

<details>
<summary><b>Full diagram</b></summary>

```mermaid
flowchart TB
    subgraph Ingestion["Ingestion (offline)"]
        D["Documents"] --> L["Cleaning and<br/>extraction"]
        L --> C["Chunking"]
        C --> E1["Embeddings"]
        E1 --> V[("Vector index<br/>+ metadata")]
    end
    subgraph Query["Query (online)"]
        U["User question"] --> E2["Question<br/>embedding"]
        E2 --> R["Top-k retrieval<br/>+ permission filters"]
        V --> R
        R --> RR["Reranking<br/>(optional)"]
        RR --> P["Context<br/>assembly"]
        P --> M["Language model"]
        M --> A["Answer<br/>with citations"]
    end
    A --> O["Traces, metrics,<br/>and feedback"]
```

There are two separate flows. **Ingestion** prepares the documents ahead of time, and **query** answers each question.

</details>

<details>
<summary><b>Components</b></summary>

| Component | What it does | What to watch |
|-----------|--------------|---------------|
| **Extraction** | Turns documents into clean text | Lost tables, headings, and scanned pages |
| **Chunking** | Splits text into passages | Passages that lose their meaning when separated |
| **Embeddings and index** | Represent meaning, so you can search by similarity | Metadata for permissions, source, and date |
| **Retrieval** | Finds candidate passages for the question | Permission filters apply here, before the model |
| **Reranking** (optional) | Reorders the candidates more precisely | Added latency and cost |
| **Generation** | Answers from the passages and cites them | Allow "I don't know" when the evidence is missing |
| **Traces** | Record the question, passages, and answer | Sensitive data in the logs |

</details>

<details>
<summary><b>Key decisions</b></summary>

Record the ones that matter in an [ADR](../../templates/adr.md).

| Decision | Common options | How to choose |
|----------|----------------|---------------|
| Chunking | Fixed size, document structure, semantic | Start with the document's own structure if it has a clear one |
| Search | Vector, keyword, or **hybrid** | Keyword search helps with codes and names, and is a solid baseline to compare against [[2]](#references) |
| Vector store | Extension of your current database, or a dedicated service | Volume, filters, and what your team already operates |
| Reranking | With or without | Add it if the right passage is found but ranked too low |
| Number of passages | Few or many | More passages can add noise, and details in a long context can be missed [[3]](#references) |

</details>

<details>
<summary><b>How it fails, and where to look first</b></summary>

| Failure | What you see | Where to look first |
|---------|--------------|---------------------|
| **Wrong retrieval** | A fluent answer about the wrong thing | Search method and chunking |
| **Split passage** | An incomplete answer | Chunk boundaries |
| **Stale index** | An answer that used to be correct | Ingestion schedule and deletions |
| **Unsupported answer** | Claims that are not in the passages | Instructions, citations, faithfulness checks |
| **Permission leak** | A user sees content they should not | Filters at retrieval time |
| **Injected instructions** | The model follows text inside a document | Handling of untrusted content |

</details>

<details>
<summary><b>Evaluate retrieval and generation separately</b></summary>

A single score hides which half failed. Start with real questions and their expected answers.

| Part | Question | If it fails |
|------|----------|-------------|
| Retrieval | Is the right passage among the results? | Fix ingestion, chunking, or search |
| Generation | Is the answer supported by the passages, and does it address the question? | Fix instructions, context, or model |

Include questions that your documents cannot answer. The expected result is that the system says so.

</details>

<details>
<summary><b>Security</b></summary>

- **Filter by permission at retrieval time.** Once a passage reaches the model, it can appear in the answer [[5]](#references).
- **Treat documents as untrusted.** They can contain instructions aimed at the model [[6]](#references).
- **Remove access everywhere.** When a document is deleted or restricted, update the index too.
- **Check where data goes.** Confirm that each external service is allowed to process it.

</details>

<details>
<summary><b>How it can grow</b></summary>

Let the evaluation decide the next step:

1. **Hybrid search**, if exact terms are missed.
2. **Reranking**, if the right passage is found but ranked low.
3. **Agentic retrieval**, where the model decides what to search for and when, if questions need several searches. See [Workflow or agent](../../decisions/workflow-or-agent.md).

</details>

<details>
<summary><b>Questions for your design, or for your agent</b></summary>

Answer these, or give them to your coding agent along with your project:

1. For a wrong answer, can you tell whether retrieval or generation failed?
2. At which point in the code are permissions applied?
3. How long does a changed or deleted document take to be reflected in the answers?
4. What does the system do when no passage is relevant?
5. Which question would keyword search answer better than your current search?

</details>

**Keep reading:** [The LLM as a system component](../../concepts/the-llm-as-a-system-component.md) · [Workflow or agent](../../decisions/workflow-or-agent.md) · [Thinking like an AI architect](../../concepts/thinking-like-an-ai-architect.md)

## References

1. Lewis et al., [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401). The original method also trains the model; the architecture here uses an existing one.
2. Thakur et al., [BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models](https://arxiv.org/abs/2104.08663). Reports that BM25, a keyword method, is a robust baseline.
3. Liu et al., [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172). The effect varies by model and task.
4. Es et al., [Ragas: Automated Evaluation of Retrieval Augmented Generation](https://arxiv.org/abs/2309.15217).
5. OWASP, [LLM08:2025 Vector and Embedding Weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/).
6. OWASP, [LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/).
