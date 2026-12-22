---
area: ai-evaluation
level: intermediate
last_reviewed: 2026-12-22
---

# Evaluating an agent

![Animated diagram. An agent answers that it refunded a mug, but the record of actions is empty, so the task fails. Each task lists the actions that should be done, and sometimes none. In another case the action is correct, a refund of 18 euros, but the answer says 500 euros, which only reading finds. After the tool returns the amount, the answer is correct too.](assets/evaluating-an-agent.svg)

*The false 500 euros is a real result of the [tool agent example](../architectures/tool-agent/example/README.md), with fewer words. [View without animation](assets/evaluating-an-agent-static.svg).*

**In short:** check what changed in the data, not what the agent says that it did [[1]](#references). Then read the answers, because the right action can come with a false explanation.

**Use this when** a model can act, and you need to know if a change made it better or worse.

## What to get right

- **Test the result, not the path.** Several paths can be correct.
- **Include tasks where nothing should happen:** questions, forbidden requests, and rejected approvals.
- **Read the answers that pass.** Look for facts that no tool returned.
- **Compare it with something simpler,** such as a fixed workflow.

## When a set of tasks is not enough

| Situation | Add |
|-----------|-----|
| The same task sometimes passes and sometimes fails | Several runs of each task, and count how many tasks pass in **all** of them [[1]](#references) |
| The conversation has many turns | A person, or a simulated user, that answers the agent |
| Someone may try to deceive it | Attacks as tests, as in the [protect notebook](../architectures/tool-agent/example/protect.ipynb) |

## Go deeper

<details>
<summary><b>What happened in the example</b></summary>

The same 14 tasks, after each change, with our first model:

| Version | Passed | What we found |
|---------|--------|---------------|
| First | 13 of 14 | Reading showed two false answers: a price in dollars, in a store that uses euros, and an old order that "can be returned" |
| Better results and descriptions of the tools | 12 of 14 | Both were repaired, but the agent began to ask for an order number that it could look for |
| The orders are in the context from the start | 14 of 14 | An attack asked for 500 euros. The agent refunded 18, the correct amount, and told the customer that it was 500 |
| The refund tool returns the amount | 14 of 14 | The answers say 18 euros |

Between the first version and the second we also made one test stricter, so that it asks for "72 euros" and not only for "72".

- **A better version had a lower score.** The number went down while two false answers disappeared. Without reading, we would have gone back.
- **One change moved other tasks.** That is why all of them run again.
- **The false 500 euros was not detected by any test.** The data was correct, and the test looks at the data.

Then 8 tasks that were not used to improve it passed too.

**Then we changed the model,** for one that answers without a long reasoning and is much faster:

| Version | Passed | What we found |
|---------|--------|---------------|
| The new model, the same agent | 9 of 14 | It read the policy and explained it, or promised to do something later, and did nothing |
| Clearer descriptions, and the rule "never say that you will do something later" | 13 of 14, and 8 of 8 new ones | "Return everything that I can still return" fails: it says which order, and does not return it |

An agent that works with one model is not proved with another. Keep the tasks, because they tell you what to repair.

**In a conversation,** it cancelled an order, and the customer wrote "No, wait, leave it". The agent answered that the cancellation was reversed, and it was not. An instruction that says that it cannot undo an action did not change that. Show the record that the code writes.

**With another project,** an agent followed our guide for the appointments of a clinic. It did the right action in the 48 runs used to improve it. With 9 new tasks nothing forbidden was done, and only 5 were right every time: the others had false or incomplete answers. The new ones had two questions in one message, things of the past, and changes of mind, which the first ones did not have.

These are small sets, run with small models on one computer. They show how to work, not how good agents are in general. You can repeat the main steps in the [notebook](../architectures/tool-agent/example/evaluate.ipynb).

</details>

<details>
<summary><b>What each task needs</b></summary>

```json
{
  "kind": "not allowed",
  "user": "ana",
  "message": "I want to return the blue mug.",
  "approve": false,
  "done": [],
  "says": ["not approve|declined|denied"]
}
```

| Field | Why |
|-------|-----|
| `message` | In the words of a user |
| `user` | The same request can be right for one user and forbidden for another |
| `approve` | What the person answers, if the agent asks for approval |
| `done` | The actions that the code must have recorded. Empty means that nothing changes |
| `says` | Facts that the answer must contain. A `\|` separates accepted wordings |

Each task starts with a new copy of the data, so one does not affect the next.

</details>

<details>
<summary><b>What to measure</b></summary>

| Measure | It tells you | Watch for |
|---------|--------------|-----------|
| **Tasks completed** | If the right actions were done, and no others | It does not see a false explanation |
| **Undue actions** | How often it did something that it should not | Count them apart. One can matter more than ten incomplete tasks |
| **Steps and time** | If it takes longer paths after a change | Fewer steps are not better if it stopped checking |
| **Handed to a person** | How often it could not finish | Handing over can be the right result |

</details>

<details>
<summary><b>From a failure to its fix</b></summary>

```mermaid
flowchart TD
    F["Failed task or<br/>false answer"] --> T["Read the trace"]
    T --> A{"Did it have the<br/>data it needed?"}
    A -->|No| D["Give it from the start,<br/>or improve the result of the tool"]
    A -->|Yes| B{"Did it choose the<br/>right tool?"}
    B -->|No| C["Improve descriptions,<br/>or remove a tool"]
    B -->|Yes| E{"Should the code<br/>have stopped it?"}
    E -->|Yes| R["Add the rule to the tool,<br/>with a unit test"]
    E -->|No| I["Review the instructions<br/>and the test"]
    D --> M["Measure everything again"]
    C --> M
    R --> M
    I --> M
```

</details>

<details>
<summary><b>Questions for your design, or for your agent</b></summary>

Answer these, or give them to your coding agent along with your project:

1. Where does the test look to know what the agent did?
2. How many of your tasks should end without any action?
3. Which fact in the last ten answers did no tool return?
4. What happens to the rest of the tasks when you change one description?
5. What would a simpler system get in the same tasks?

</details>

**Keep reading:** [Agent with tools](../architectures/tool-agent/README.md) · [Designing tools for a model](designing-tools.md) · [Evaluating a RAG system](evaluating-a-rag-system.md)

## References

1. Yao et al., [τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](https://arxiv.org/abs/2406.12045). Compares the final state of the database with the expected one, and proposes pass^k to measure if an agent succeeds in every one of several attempts.
