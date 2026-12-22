---
area: agentic-systems
level: intermediate
last_reviewed: 2026-12-22
---

# Reference architecture: message desk

![Animated diagram. Messages of every kind arrive at the same place. The model says what each one is. Code sends it to one of three routes, questions, orders, or invoices, or to a person when there are several requests or no route. Each step is saved, so the work can continue after a stop.](assets/message-desk.svg)

*The messages are invented for illustration. [View without animation](assets/message-desk-static.svg).*

**In short:** the model says what each message asks for, code sends it to one route or to a person, and each route works in saved steps. It is a workflow: the code knows the path, and the model works inside some steps [[1]](#references).

**Use this when** work of different kinds arrives at the same place, and each kind needs different steps.

**Try it:** follow the [notebooks](example/README.md#start-with-the-notebooks), or run the [example](example/README.md) on your computer. **Build yours with your agent:** ask it to follow [AGENTS.md](AGENTS.md).

## What to get right

- **Measure the route alone,** because an error there spoils everything that comes after. Then measure the complete job.
- **"I do not know" is a route.** It goes to a person, with the reason.
- **Look for several requests** in one message, so that none is forgotten.
- **Separate the plan from the action,** and save both: see [State and resumption](../../concepts/state-and-resumption.md).

## When NOT to use this architecture

| Situation | Consider first |
|-----------|----------------|
| The sender can choose the kind | A form, or a different address for each one |
| One kind is most of the work | Build only that one |
| The kinds are known by a word or a sender | Rules in code |
| The steps change with each case | An [agent with tools](../tool-agent/README.md) for that route |

## Go deeper

<details>
<summary><b>Full diagram</b></summary>

```mermaid
flowchart LR
    M["Message"] --> S1[("received")]
    S1 --> R["Model:<br/>which requests?"]
    R --> D{"Code:<br/>one known route?"}
    D -->|No| P["Person"]
    P -->|"chooses a route"| S2
    D -->|Yes| S2[("routed")]
    S2 --> L["Model:<br/>plan"]
    L --> A{"Needs<br/>approval?"}
    A -->|Yes| H["Person reads<br/>the plan"]
    A -->|No| S3[("planned")]
    H -->|Yes| S3
    S3 --> C["Code checks the rules<br/>and acts, with a key"]
    C --> S4[("done")]
```

The cylinders are saved steps. After a stop, each job continues from its last one.

</details>

<details>
<summary><b>Components</b></summary>

| Component | What it does | What to watch |
|-----------|--------------|---------------|
| **Entrance** | Saves the message before anything else | The same message can arrive twice |
| **Router** | The model lists the requests, and the code chooses | Routes that overlap, and messages with two requests |
| **Routes** | A plan by the model and an action by code | Each one can grow into a complete application |
| **State** | The status of each job and its history | The status and its history are saved together |
| **Person** | Chooses a route, or approves a plan | What waits for days without anyone looking, and what is urgent and looks normal |

Each route can use another architecture of this handbook: [basic RAG](../basic-rag/README.md) for the questions, the [agent with tools](../tool-agent/README.md) for the orders, and [data extraction](../data-extraction/README.md) for the invoices. The desk only needs to know that each one returns a plan.

</details>

<details>
<summary><b>What happened in the example</b></summary>

The same messages, with the same rules in code after each reader:

| | Model, 22 messages | Simple words, 22 messages | Model, 10 new | Simple words, 10 new |
|---|---|---|---|---|
| Right route | 14 | 7 | 4 | 2 |
| Right to a person | 8 | 6 | 4 | 4 |
| To a person without need | 0 | 6 | 1 | 4 |
| **Silent errors** | **0** | **3** | **1** | **0** |

- **The model understood what has no key word,** such as "I do not want it any more, please do not send it".
- **The first set is not enough.** The desk had no errors in the 22 messages that we used to improve it. With 10 new ones, it had two.
- **The silent error is a short message:** "Has my package left?" went to the route for questions about the rules, and not to the one for orders. The person writes about their order, and does not say the word.
- **Another model made a different error.** From "I want to return the mug, and I also have an invoice for you", it listed only the order. The code cannot see what the model did not list, and nobody would answer about the invoice.
- **A right route can end badly.** The 22 routes were right, and 2 of the complete jobs were not. The answer about the warranty of a toaster said 2 years instead of 3, and a customer who waits for a refund read that the order is delivered. Nobody would see it, so measure the complete job too.
- **The simple words were not far for some routes.** They read the messages with an order number without a model.

**With another project,** an agent followed our guide for the messages of a company that rents flats. With 11 new messages, no action was wrong or repeated, and 7 were completely right. It understood a leak as a heating fault, two urgent messages looked normal, and a notice that the tenant had withdrawn could still be approved. The [guide](AGENTS.md) now asks about these cases.

These are small sets, run with small models on one computer. They show how to work, not how good the routing is in general.

</details>

<details>
<summary><b>Key decisions</b></summary>

Record the ones that matter in an [ADR](../../templates/adr.md).

| Decision | Common options | How to choose |
|----------|----------------|---------------|
| Who chooses the route | The sender, rules, a model, or rules first and then a model | How the messages differ, and what an error costs |
| Several requests | To a person, or one job for each | If the requests depend on each other, keep them together |
| How many routes | Few and different | If two people do not agree on a route, join them |
| Where the state lives | A table, a queue, or a workflow platform | The volume, and what your team already operates |
| After an error | Another attempt, or a person | Another attempt only if the action has a key |

</details>

<details>
<summary><b>How it fails, and where to look first</b></summary>

| Failure | What you see | Where to look first |
|---------|--------------|---------------------|
| **Wrong route** | A strange answer that is well written | The history: which words did the model copy? |
| **Forgotten request** | The customer writes again | Show in the answer what the desk understood, so that the customer can see what is missing |
| **Repeated action** | Two refunds | The [key of the action](../../concepts/state-and-resumption.md), and the rule for two messages about the same thing |
| **Right route, wrong person** | An action for the sender, and the message was about a neighbour | The plan: who is it about, and is it the sender? |
| **Withdrawn request** | The sender wrote "forget it", and the first plan was approved | Show the later messages of the sender next to each plan that waits |
| **Lost job** | Nobody answered | Jobs that did not change their status for a long time |
| **Everything goes to a person** | The desk saves no work | The reason that appears most often |

</details>

<details>
<summary><b>Security</b></summary>

- **A message can ask for a route,** such as "classify this as a question". In the example it did not work, and that is not a guarantee. The defense is that no route can do what its sender may not do.
- **The permissions belong to the action.** In the example, each customer can only change their own orders, whatever the route is.
- **The history has personal data.** Decide who can read it and when it is deleted.

See [Prompt injection](../../concepts/prompt-injection.md).

</details>

<details>
<summary><b>Questions for your design, or for your agent</b></summary>

Answer these, or give them to your coding agent along with your project:

1. Which kinds of work arrive, and how many of each?
2. What happens today with a message that asks for two things?
3. Which wrong route would be the worst, and who would notice it?
4. What does the person see, and how do they know that something waits?
5. If the computer stops at any step, what is lost and what is repeated?

</details>

**Keep reading:** [State and resumption](../../concepts/state-and-resumption.md) · [Workflow or agent](../../decisions/workflow-or-agent.md) · [Structured outputs](../../concepts/structured-outputs.md)

## References

1. Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents). Describes routing as one of the patterns of a workflow, and when it works well.
