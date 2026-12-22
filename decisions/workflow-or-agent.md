---
area: agentic-systems
level: intermediate
last_reviewed: 2026-12-22
---

# Workflow or agent: how to decide

![Animated diagram. In a workflow, code runs four fixed steps: read the request, check the order, apply the policy, reply. In an agent, the model chooses a tool, reads the result, and chooses again: logs, orders, documents. A limit on steps and a person's approval bound the agent.](assets/workflow-or-agent.svg)

*[View without animation](assets/workflow-or-agent-static.svg).*

**In short:** if you can write down the steps, use a workflow. If the steps depend on what the model finds, consider an agent with limits. When in doubt, start with the workflow and measure it.

**Use this when** you are deciding how much freedom to give a model.

## Decide

```mermaid
flowchart TD
    S["Can you describe the steps<br/>in advance?"] -->|Yes| Q["Is a single call<br/>enough?"]
    S -->|No| R["Is an error costly<br/>or irreversible?"]
    Q -->|Yes| U["Single model call"]
    Q -->|No| WF["Workflow"]
    R -->|Yes| H["Agent with human approval<br/>and least privilege"]
    R -->|No| A["Agent with limits<br/>on steps, cost, and time"]
```

- **Workflow:** code defines the path, and the model performs steps inside it [[1]](#references).
- **Agent:** the model chooses the next step and the tools, in a loop, until it reaches a goal or a limit [[1]](#references) [[2]](#references).

## When NOT to use an agent

- A workflow already reaches the quality you need.
- Cost or latency per request must be low and stable.
- An error would have serious consequences, and no one can review the actions.
- You have no way to evaluate whether it does the job well.

## Go deeper

<details>
<summary><b>Compare the criteria</b></summary>

If the tree does not settle it:

| Criterion | Lean toward a **workflow** if… | Lean toward an **agent** if… |
|-----------|-------------------------------|------------------------------|
| Path | It is known and stable | It changes with each case |
| Predictability | You need consistent behavior | You can tolerate variation |
| Auditability | You must explain each step | Reviewing the result and the trace is enough |
| Cost and latency | They must stay within a tight limit | They can vary with the task |
| Errors | They are costly or hard to undo | They are cheap to detect and undo |

You can combine both: a workflow can include one step where an agent has limited freedom.

</details>

<details>
<summary><b>The same job, done both ways</b></summary>

The [tool agent example](../architectures/tool-agent/example/README.md) also has a workflow: the model says what the message asks for, and code follows a fixed path. The same tasks:

| | Agent | Workflow |
|---|-------|----------|
| Tasks passed | 13 of 14 | 11 of 14 |
| New tasks | 8 of 8 | 6 of 8 |
| Actions that nobody asked for | 0 | 0 |
| What fails | "Return everything that I can still return": it explains, and does not act | Messages with several requests or about several orders, and one question. It hands them to a person |
| How the answers are written | By the model, so it can invent something | By the code, always in the same form |
| Actions that depend on text in the data | Possible, so it needs more protection | The model does not read the data of the order |

One of the new tasks was used to correct the workflow. Its first version with this model returned a mug when the customer only asked what would happen, because its instructions were confusing. Before you say that one of them is worse, check that both had the same care.

If most messages have one request, the workflow may be enough. If many combine several, the agent gives more. Your real messages answer that.

</details>

<details>
<summary><b>The range between both</b></summary>

Between them there is a range of autonomy:

```mermaid
flowchart LR
    A["A single<br/>model call"] --> B["Model +<br/>retrieval / tools"]
    B --> C["Workflow<br/>(code defines the path)"]
    C --> D["Agent<br/>(the model chooses the path)"]
    D --> E["Multiple<br/>agents"]
```

Moving to the right usually adds flexibility. It also tends to add cost, latency, and effort to audit.

</details>

<details>
<summary><b>Common workflow patterns</b></summary>

If you chose a workflow, one of these patterns may fit [[1]](#references):

| Pattern | Idea | When it fits |
|---------|------|--------------|
| **Prompt chaining** | The output of one step feeds the next | The task splits into fixed stages |
| **Routing** | Classify the input and send it down a specialized path | There are clear categories of requests |
| **Parallelization** | Run independent subtasks at once, or compare several attempts | You need speed or more confidence |
| **Orchestrator-workers** | A model splits the task and assigns the parts | The parts depend on the input |
| **Evaluator-optimizer** | One model generates and another critiques, in a loop | There is a clear criterion for "better" |

</details>

<details>
<summary><b>If you choose an agent: risks and limits</b></summary>

| Risk | What the system needs |
|------|-----------------------|
| **Compounding errors:** an early mistake affects later steps | Checks between steps, and tests of the whole run |
| **Loops:** it repeats without progress | Hard limits on steps, time, and cost |
| **Real effects:** it writes, deletes, or sends | Only the tools and permissions it needs, and human approval for irreversible actions [[3]](#references) |
| **Injected instructions:** content it reads tries to direct it | Treat content as untrusted, and enforce permissions in code [[4]](#references) |
| **Hard to debug:** the path can change on each run | A trace of each step, tool call, and result |

</details>

<details>
<summary><b>Example: handling refund requests</b></summary>

| Situation | Choice | Why |
|-----------|--------|-----|
| Read the request, check the order, apply the policy, reply | Workflow | The steps are known, and the policy is a rule |
| Investigate why a group of refunds failed across several systems | Agent with read-only access | Each finding decides where to look next |
| Issue the corrected refunds | Workflow with human approval | The action moves money and is hard to undo |

</details>

<details>
<summary><b>Questions for your design, or for your agent</b></summary>

Answer these, or give them to your coding agent along with your project:

1. Which steps can you write down today, and which ones depend on what the model finds?
2. What stops the system if it makes no progress?
3. Which of its actions cannot be undone, and who approves them?
4. Which tools or permissions could you remove without losing the goal?
5. Can you reconstruct what it did in a failed run?

</details>

**Keep reading:** [The LLM as a system component](../concepts/the-llm-as-a-system-component.md) · [Thinking like an AI architect](../concepts/thinking-like-an-ai-architect.md) · [Agent with tools](../architectures/tool-agent/README.md)

## References

1. Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents). Source of the workflow and agent definitions and of the five patterns.
2. Yao et al., [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629). An early example of the reason-and-act loop.
3. OWASP, [LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/).
4. OWASP, [LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/).
