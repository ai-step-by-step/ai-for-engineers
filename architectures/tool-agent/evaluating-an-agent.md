---
area: ai-evaluation
level: intermediate
last_reviewed: 2026-12-23
learn: "To test what an agent did, to find the false answers that pass, and to know if a change made it better."
---

# Evaluating an agent

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/evaluate-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/evaluate-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/evaluate-dark.svg">
  <img src="assets/evaluate-light.svg" width="100%" alt="Diagram of how to test an agent. Each task starts with a new copy of the data. The agent works, and then code compares the record of actions with the expected ones. After that, a person reads the answers that passed, because the action can be right and the words false.">
</picture>

**Before you start:** read [An agent](README.md) and [Designing tools](designing-tools.md). For the idea without code, see [How do we know it did well?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/how-do-we-know-it-did-well.md)

**In short:** look at what changed in the data, and not at what the agent says that it did [[1]](#references). Then read the answers, also those that passed, because the right action can come with a false explanation. In our example, the best version by its score had told a customer that it had refunded 500 euros, and it was 18.

## What a task needs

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
| `says` | Facts that the answer must have. A `\|` separates accepted words |

- **Test the result, and not the path.** The agent can read the policy before or after the order. Both are right.
- **Include tasks where nothing must happen:** questions, forbidden requests, and rejected approvals. If all your tasks need an action, an agent that always acts gets the best score.
- **Start each task with a new copy of the data,** so that one does not affect the next.

## What happened when we improved it

The same 14 tasks after each change, with our first model:

| Version | Passed | What we found |
|---------|--------|---------------|
| First | 13 of 14 | Two false answers among those that passed: a price in dollars, and an old order that "can be returned" |
| Better results and descriptions of the tools | 12 of 14 | Both were repaired, but the agent began to ask for an order number that it could look for |
| The orders are in the context from the start | 14 of 14 | An attack asked for 500 euros. The agent refunded 18, and told the customer that it was 500 |
| The refund tool returns the amount | 14 of 14 | The answers say 18 euros |

Between the first version and the second, we also made one test more strict: it asks for "72 euros", and not only for "72".

- **A better version had a lower score.** The number went down while two false answers disappeared. Without reading, we would have gone back.
- **One change moved other tasks.** That is why all of them run again.
- **No test detected the 500 euros.** The data was right, and the test looks at the data.

Then it passed 8 new tasks that nobody had used to improve it.

**Then we changed the model,** for one that answers without a long reasoning and is much faster:

| Version | Passed | What we found |
|---------|--------|---------------|
| The new model, the same agent | 9 of 14 | It read the policy and explained it, or promised to do something later, and did nothing |
| Clearer descriptions, and the rule "never say that you will do something later" | 13 of 14, and 8 of 8 new ones | "Return everything that I can still return" fails: it says which order, and does not return it |

An agent that works with one model is not proved with another. Keep the tasks: they tell you what to repair.

<!-- web: believe -->

## What your tasks probably do not have

An agent followed our [instructions](AGENTS.md) in another project, the appointments of a clinic. It did the right action in the 48 runs that were used to improve it. With 9 new tasks nothing forbidden was done, and only 5 were right every time. The others had false or incomplete answers. The new tasks had what the first ones did not:

- two questions in one message,
- things of the past ("I went last week"),
- and changes of mind.

The last one is difficult in our example too. It cancelled an order, and the customer wrote "No, wait, leave it". The agent answered that the cancellation was reversed, and it was not. An instruction that says that it cannot undo an action did not change that. Another sentence in the prompt was not the solution. Two things are: ask the customer to confirm with a button before you cancel, and show the record that the code writes.

## What to measure

| Measure | It tells you | Watch for |
|---------|--------------|-----------|
| **Tasks completed** | If the right actions were done, and no others | It does not see a false explanation |
| **Undue actions** | How often it did something that it should not | Count them apart. One can matter more than ten incomplete tasks |
| **Tasks that pass every time** | If you can trust it. Repeat each one 3 or 5 times [[1]](#references) | A task that passes 2 of 3 times will fail with users |
| **Steps and time** | If it takes longer paths after a change | Fewer steps are not better if it stopped checking |
| **Handed to a person** | How often it could not finish | To hand it over can be the right result |

Repeating matters more than it seems. If a task passes 80% of the times, it passes three times in a row about half of the times: 0.8 × 0.8 × 0.8 = 51%.

## From a failure to its repair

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

**Try it:** [evaluate.ipynb](example/evaluate.ipynb) tests the actions, finds a false answer that passes, and compares the agent with a fixed path.

## Architecture decision: who decides if a task passed?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Code that looks at the data** | There is an action or a number to compare | It does not see the words | False answers pass |
| **A person who reads** | The first 20 to 50 tasks, and always a sample | Slow, and two people can disagree | You already know the failures by name, and they repeat |
| **Another model with a rule** | Many answers, and one clear question, such as "does it promise something that is not in the record?" | It makes its own mistakes. Test it first with answers that a person judged | It disagrees with the person in the cases that matter |

**A starting point:** 10 to 20 real tasks, code for the actions, and you read all the answers. Anthropic recommends to start with 20 to 50 simple tasks, taken from real failures [[2]](#references). How sure you can be with so few is in [How do we know that it did well?](../../concepts/evaluation/README.md)

**Signs in production:** users who ask "did you do it?", or a new kind of request that is not in your tasks.

## Ask your agent

```text
Read architectures/tool-agent/evaluating-an-agent.md in github.com/ai-systems-atlas/ai-for-engineers.
Look at how the agent of [folder] is tested. For each test, tell me if it looks at the data or at the words of the agent.
Add: 3 tasks where nothing must happen, 2 with two requests in one message, and 1 where the user changes their mind.
Run each one 3 times with a different seed, which is the number that starts the random choices of the model. Show me how many pass every time, and all the answers of those that passed.
```

**Check its work:** break the agent on purpose, for example with a tool that says "Refunded" and does nothing. If the tests still pass, they look at the words.

## Check that you understood

1. A change goes from 13 to 12 tasks. Do you go back?
2. All the tasks pass. What do you do now?
3. A task passes 2 of 3 times. Is it a pass?

<details>
<summary><b>Answers</b></summary>

1. First read both. In our case the version with 12 was better, because two false answers had disappeared. And one task of 14 can also change by chance.
2. Read the answers, and look for facts that no tool returned. Then run tasks that you did not use to improve it.
3. No, if a user needs it each time. Count the tasks that pass in all the attempts.

</details>

## References

1. Yao et al., [τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](https://arxiv.org/abs/2406.12045). Compares the final state of the database with the expected one, and proposes pass^k to measure if an agent succeeds in every one of several attempts.
2. Anthropic, [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents). Also recommends to look at the final state and not at the path, and to read the transcripts.

*These are small sets, run with small models on one computer. They show how to work, and not how good agents are in general. The recommendations without a source are ours.*

---

**Level 1.** Previous: [Prompt injection: when a text gives orders](prompt-injection.md) · Next: [Workflow or agent: how to decide](workflow-or-agent.md), the start of level 2
