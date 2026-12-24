---
area: generative-ai
level: fundamental
last_reviewed: 2026-12-21
---

# The LLM as a system component

![Animated diagram. Without order data, the LLM guesses "Monday" and a check in code blocks the answer. The system adds the order record to the context, the same LLM answers "Thursday", the check passes, and the user sees the answer.](assets/llm-as-a-component.svg)

*The model stays the same; what changes is the context it receives. The order and percentages are invented for illustration. [View without animation](assets/llm-as-a-component-static.svg).*

**In short:** a large language model (LLM) generates a likely continuation of the text it receives. It is very good with language, but a fluent answer is not a verified one. The system around it supplies facts, checks outputs, and controls actions.

**Use this when** you are deciding whether an LLM belongs in your system, or what to build around it.

## What to remember

- **It works with what it has:** what it learned in training, plus the context of this call.
- **It proposes, the system acts:** when a model "uses a tool", it writes a request, and your code decides whether to run it.
- **It can be wrong with confidence:** check the output in proportion to what an error would cost.

## When NOT to use an LLM

| If the task is… | Consider first |
|-----------------|----------------|
| An exact calculation or a stable rule | Ordinary code |
| Looking up a known record | A database query or an API |
| Finding documents by exact terms | A search engine |
| Predicting a number or category from structured data | A statistical or classic machine learning model |
| High impact, with no way to check the output | A process led by a person |

An LLM fits better when the input or output is natural language, several answers can be acceptable, and you can check the result or tolerate some errors.

## Go deeper

<details>
<summary><b>How it generates text</b></summary>

An LLM reads its input as **tokens** (words or fragments of words), estimates which token could come next, picks one, adds it to the text, and repeats.

It does not look up your database or remember earlier calls unless the system provides that. Some models generate intermediate reasoning before they answer. This can improve results on complex tasks, but the output still needs checking.

</details>

<details>
<summary><b>Five properties to design around</b></summary>

| Property | What you will see | What the system needs |
|----------|-------------------|-----------------------|
| **Variable output** | The same input can give different answers, even with settings meant to prevent it [[1]](#references) | Validate the format, and evaluate over many cases and runs |
| **Limited context** | Input size has a limit, and details in a long input can be missed [[2]](#references) | Select what the model needs instead of sending everything |
| **Knowledge with a cutoff** | It lacks recent events and your private data | Provide current data through retrieval or tools |
| **Confident errors** | It can invent a fact, a quote, or a source in the same tone as a correct one [[3]](#references) | Ground answers in sources, check them, and allow "I don't know" |
| **Instructions and data share a channel** | Text inside a document can act as an instruction (*prompt injection*) [[4]](#references) | Treat inputs as untrusted, and enforce permissions in code |

These safeguards reduce risk; they do not remove it. How many you need depends on what an error would cost.

</details>

<details>
<summary><b>Example: "Can I get a refund for this order?"</b></summary>

| Step | Who does it | Why |
|------|-------------|-----|
| Understand the message and extract the order number | LLM | Language is ambiguous and varied |
| Check that the order belongs to this customer | Code | Permissions need an exact answer |
| Fetch the order and the refund policy | Database, retrieval | The facts live outside the model |
| Decide whether the order qualifies | Code | It is a rule: date, status, amount |
| Explain the decision clearly | LLM | Tone and wording are language tasks |
| Approve an unusual case | Person | The impact justifies human judgment |

The LLM handles two of the six steps. If its explanation contradicts the decision made in code, the system should block it.

</details>

<details>
<summary><b>Questions for your design, or for your agent</b></summary>

Answer these for each model call, or give them to your coding agent along with your project:

1. What does this call do that ordinary code could not do well?
2. Where do the facts in its context come from, and how current are they?
3. What checks the output before someone sees it or something acts on it?
4. What happens when the output is wrong, empty, or malformed?
5. What is the most harmful action it could trigger, and what prevents it?

</details>

**Keep reading:** [How a language model writes](language/how-a-language-model-writes.md) · [Thinking like an AI architect](thinking-like-an-ai-architect.md) · [Basic RAG](../architectures/basic-rag/README.md) · [Structured outputs](structured-outputs.md) · [Workflow or agent](../architectures/tool-agent/workflow-or-agent.md)

## References

1. Atil et al., [Non-Determinism of "Deterministic" LLM Settings](https://arxiv.org/abs/2408.04667).
2. Liu et al., [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172). The effect varies by model and task.
3. Kalai et al., [Why Language Models Hallucinate](https://arxiv.org/abs/2509.04664).
4. OWASP, [LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/).
