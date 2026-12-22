---
area: ai-agents
level: intermediate
last_reviewed: 2026-12-22
---

# Reference architecture: agent with tools

![Animated diagram. A customer asks to return a mug. The model asks for a tool and the code runs it: first the details of the order, then a refund. The code checks the owner and the deadline, and a person approves the refund with facts from the data. The loop ends with an answer, or at a limit of steps.](assets/tool-agent.svg)

*The store and the customers are invented for illustration. [View without animation](assets/tool-agent-static.svg).*

**In short:** the model chooses the next step and writes a request; your code decides if it runs, and returns the result. They repeat until there is an answer or a limit is reached [[1]](#references) [[2]](#references).

**Use this when** the steps depend on what the model finds, and you can check or undo what it does.

**Try it:** follow the [notebooks](example/README.md#start-with-the-notebooks), or run the [example](example/README.md) on your computer. **Build yours with your agent:** ask it to follow [AGENTS.md](AGENTS.md).

## What to get right

- **Rules in the code:** the model can ask for anything, so each tool checks if it is allowed.
- **Few tools, with few arguments:** see [Designing tools for a model](../../concepts/designing-tools.md).
- **A person approves what cannot be undone,** and sees facts from the data, not from the model.
- **Show and measure what it did,** not what it says: see [Evaluating an agent](../../concepts/evaluating-an-agent.md).

## When NOT to use this architecture

| Situation | Consider first |
|-----------|----------------|
| You can write down the steps | [A workflow](../../decisions/workflow-or-agent.md) |
| It only needs to answer from documents | [Basic RAG](../basic-rag/README.md) |
| A wrong action is serious and nobody can review it | A process led by a person |
| You cannot tell if a task ended well | Define that first |

## Go deeper

<details>
<summary><b>Full diagram</b></summary>

```mermaid
flowchart TB
    U["User message"] --> C["Context:<br/>instructions, tools,<br/>what the code already knows"]
    C --> M["Model"]
    M -->|"asks for a tool"| V{"Code: allowed?"}
    V -->|"no"| E["Error that the<br/>model can read"]
    V -->|"yes, only reads"| T["Run the tool"]
    V -->|"yes, but hard to undo"| P{"A person<br/>approves?"}
    P -->|yes| T
    P -->|no| E
    T --> R["Result"]
    E --> L{"Steps left?"}
    R --> L
    L -->|yes| M
    L -->|no| H["Stop and hand over<br/>to a person"]
    M -->|"no more tools"| A["Answer"]
    T -.-> O["Trace: steps and actions"]
    A -.-> O
```

</details>

<details>
<summary><b>Components</b></summary>

| Component | What it does | What to watch |
|-----------|--------------|---------------|
| **Loop** | Calls the model, runs its requests, and returns the results | Limits on steps, time, and cost |
| **Tools** | Read data or act on other systems | Each one checks permissions and rules again, because the request comes from a model |
| **Descriptions** | Tell the model what each tool does and when to use it | They are part of the prompt: a small change can alter other tasks |
| **Identity** | Says who the user is | It comes from the login, never from the conversation or the model |
| **Approval** | A person accepts or rejects an action | If it asks for everything, people stop reading |
| **Record of actions** | What was really done | It is written by the code that acts |
| **Traces** | The message, each request, and its result | Personal data in the logs |

</details>

<details>
<summary><b>Key decisions</b></summary>

Record the ones that matter in an [ADR](../../templates/adr.md).

| Decision | Common options | How to choose |
|----------|----------------|---------------|
| What the model receives from the start | Only the message, or also data that it almost always needs | If it needs something in most tasks, give it. Asking for it is one more step that can fail |
| Which actions exist | Read only, reversible, irreversible | Start with reading. Add an action when the tests show that it chooses well |
| Which actions need a person | None, some, or all | By what an error costs and if it can be undone |
| How tools connect | Functions in your code, or a protocol such as MCP [[4]](#references) | Functions are simpler for one system. A protocol helps when several applications share the tools |
| Framework or your own loop | A library, or a loop of a few lines | The loop is small. A framework helps with state, retries, and long tasks |

</details>

<details>
<summary><b>How it fails, and where to look first</b></summary>

| Failure | What you see | Where to look first |
|---------|--------------|---------------------|
| **It asks instead of looking** | "What is your order number?" | The description of the tool, or data to give from the start |
| **It explains instead of acting** | The task is correct in words, and nothing was done | Instructions, and a test that checks the action |
| **It acts when it should not** | An action after a question | Instructions, approval, and rules in the tool |
| **It says that it did or undid something** | The answer and the record of actions differ | Show the user the record of the complete conversation, not only the answer |
| **It repeats** | The same tool with the same arguments | The error message: does it say what is possible? |
| **It reaches the limit** | No answer | The trace, before you raise the limit |

</details>

<details>
<summary><b>Security</b></summary>

OWASP calls the main risk *excessive agency*: more functions, permissions, or autonomy than the task needs [[3]](#references).

- **Limit what exists.** A tool that is not there cannot be misused. `refund_order` has no amount, so nobody can convince the model to change it.
- **Check in the tool, not in the prompt.** The owner, the state, and the deadline are verified in code each time.
- **Do not confirm what someone cannot see.** The example gives the same error for an order of another customer and for one that does not exist.
- **Treat results as untrusted.** A delivery note can contain instructions. In the example, one made the model say that it had cancelled an order. Nothing was cancelled, but the customer read a false answer. See [Prompt injection](../../concepts/prompt-injection.md).
- **Ask the user to confirm, outside the model.** Rules stop what is forbidden, not an allowed action that nobody asked for. A button cannot be written by an attacker.
- **Test with a model that obeys the attacker.** The unit tests of the example replace the model with one that asks for forbidden things.

The [protect notebook](example/protect.ipynb) attacks the example and closes a gap that its rules leave open: the example itself does not ask the customer to confirm.

</details>

<details>
<summary><b>How it can grow</b></summary>

Let the evaluation decide the next step:

1. **More tools**, one at a time, measuring the old tasks again.
2. **Search in documents as a tool**, if the policies no longer fit. It is [basic RAG](../basic-rag/README.md) inside a tool.
3. **Memory and saved state**, if a task lasts longer than one conversation.
4. **Several agents**, if one can no longer choose well between its tools.

</details>

<details>
<summary><b>Questions for your design, or for your agent</b></summary>

Answer these, or give them to your coding agent along with your project:

1. What is the worst thing that each tool can do if the model asks for it with the worst arguments?
2. Where does the code learn who the user is?
3. Which actions cannot be undone, and what does the person who approves them see?
4. How do you know what the agent really did?
5. Which tool could you remove?

</details>

**Keep reading:** [Workflow or agent](../../decisions/workflow-or-agent.md) · [Designing tools for a model](../../concepts/designing-tools.md) · [Evaluating an agent](../../concepts/evaluating-an-agent.md)

## References

1. Yao et al., [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629). An early example of the loop.
2. Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents). Recommends simple patterns first, and clear stopping conditions.
3. OWASP, [LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/). Covers minimum permissions, human approval, and checks outside the model.
4. [Model Context Protocol](https://modelcontextprotocol.io/docs/getting-started/intro), an open standard to connect AI applications with tools and data.
