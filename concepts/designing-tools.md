---
area: ai-agents
level: intermediate
last_reviewed: 2026-12-22
---

# Designing tools for a model

![Animated diagram. The first version of a tool returns a price without a currency and no days since delivery, and the model answers in dollars and calls a late item returnable. The second version returns the unit and the days counted in code. The refund tool accepts only the order number, and its errors explain what is possible.](assets/designing-tools.svg)

*Simplified from answers of the [tool agent example](../architectures/tool-agent/example/README.md). [View without animation](assets/designing-tools-static.svg).*

**In short:** a tool is an interface for a reader that fills gaps with guesses. Return facts that are ready to use, accept as few arguments as possible, and write errors that say what to do next.

**Use this when** a model will call your functions, or an agent chooses or uses its tools badly.

## What to get right

- **Say the unit, the state, and the limit.** What the result does not say, the model may invent.
- **Calculate in code.** Dates, totals, and rules do not need a model.
- **Leave out what the model should not decide,** such as the amount or the customer.
- **Errors are instructions.** "The limit is 30 days" helps; "Error 400" does not [[1]](#references).

## When NOT to make it a tool

| Situation | Consider first |
|-----------|----------------|
| The model needs it in almost every task | Put it in the context from the start |
| It always runs after another step | Do both in one tool |
| It must always happen, such as a log or a check | Code around the model, not a choice of the model |

## Go deeper

<details>
<summary><b>What happened in the example</b></summary>

| What we saw | Cause | Change |
|-------------|-------|--------|
| "You paid $72", in a store that uses euros | The result said `"paid": 72` | `"paid": "72 euros"` |
| "You can return the kettle", 48 days after delivery | The list showed the state, not the days | `days_since_delivery`, counted in code |
| "Refunded 500 euros", when it was 18, because the customer had asked for 500 | The tool only said `"Refunded"` | `"Refunded 18 euros to the original payment method"` |
| "You can return it within 30 days", when the customer asked for the return | With another model, the description did not say when to use the tool | "Use it **as soon as** the customer asks for a return or for the money back" |
| "What is your order number?", when it could look for it | It had to choose a tool to see the orders, and sometimes it did not | The orders of the customer are in the context from the start |

The answers with the wrong currency and with 500 euros **passed their tests**. We found them by reading; see [Evaluating an agent](evaluating-an-agent.md).

We tried first to correct the last one with a better description of the tool. It repaired some tasks and broke others that had worked. Giving the data removed the choice.

The descriptions are written for a model. When we changed the model, the same agent went from 14 to 9 tasks of 14, and clearer descriptions took it to 13.

</details>

<details>
<summary><b>The parts of a tool</b></summary>

```python
describe("refund_order",
         "Return a delivered item and refund it. "
         "Use it as soon as the customer asks for a return or for the money back. "
         "Do not use it if the customer only asks a question.",
         order_id={"type": "string", "description": "For example A1001"})
```

| Part | Good practice |
|------|---------------|
| **Name** | A verb and an object. Two tools with similar names are easy to confuse |
| **Description** | What it does and **when** to use it, in the words of the user |
| **Arguments** | Few, with a clear name and an example. Use a closed list of values when there is one |
| **Result** | Only what helps with the next step, with units and names, not internal codes |
| **Error** | What happened, and what is possible now |

</details>

<details>
<summary><b>What the code does with each request</b></summary>

```mermaid
flowchart LR
    R["Request of<br/>the model"] --> A["Does the tool exist?<br/>Are the arguments valid?"]
    A --> B["May this user<br/>do it?"]
    B --> C["Do the rules of<br/>the business allow it?"]
    C --> D["Does a person<br/>need to approve it?"]
    D --> E["Run it and<br/>record it"]
```

If a check fails, return the reason as a result, so the model can correct itself or explain it. The user is not an argument: the code already knows who it is.

</details>

<details>
<summary><b>Questions for your design, or for your agent</b></summary>

Answer these, or give them to your coding agent along with your project:

1. If you read only the result of the tool, could you answer the user without guessing?
2. Which argument could the code fill in, instead of the model?
3. What does each error tell the model to do next?
4. Could you explain in one sentence when to use each tool, and not another one?
5. Which tasks did you measure again after changing a description?

</details>

**Keep reading:** [Agent with tools](../architectures/tool-agent/README.md) · [Evaluating an agent](evaluating-an-agent.md) · [The LLM as a system component](the-llm-as-a-system-component.md)

## References

1. Anthropic, [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents). Recommends clear names for arguments, results with meaning, and errors that say how to correct the request.
2. OWASP, [LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/). Why each tool should do and allow only what is needed.
