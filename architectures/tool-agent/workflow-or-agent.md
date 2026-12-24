---
area: agentic-systems
level: intermediate
last_reviewed: 2026-12-23
learn: "To decide how much freedom a job needs, with the same job done in both ways and measured."
---

# Workflow or agent: how to decide

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/path-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/path-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/path-dark.svg">
  <img src="assets/path-light.svg" width="100%" alt="Two ways to do a job. In a workflow, code decides the steps: read, check, apply the rule, answer; a model works inside one of them. In an agent, the model decides the next step: it chooses a tool, reads the result, and chooses again, until it ends or reaches a limit.">
</picture>

**Before you start:** read [An agent](README.md). For the idea without code, see [What is an agent?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/what-is-an-agent.md)

**In short:** in a **workflow**, your code decides the path, and a model works inside some of the steps. In an **agent**, the model decides the next step [[1]](#references). If you can write the steps before you start, use a workflow. If the next step depends on what it finds, consider an agent with limits. When you doubt, start with the workflow and measure it.

## The same job, in both ways

Our [example](example/README.md) has both. In the workflow, the model only says what the message asks for, and code follows a fixed path. With the same tasks and the same model:

| | Agent | Workflow |
|---|-------|----------|
| Tasks that passed | 13 of 14 | 11 of 14 |
| New tasks | 8 of 8 | 6 of 8, and one of them was used to repair it |
| Actions that nobody asked for | 0 | 0 |
| What fails | "Return everything that I can still return": it explains, and does not act | Messages with several requests or several orders, and one question. It hands them to a person |
| Who writes the answer | The model, so it can invent something | The code, always in the same form |
| Orders hidden in the data | Possible, so it needs more protection | The model does not read the data of the order |

- **The agent gives more when a message combines things.** "Cancel the apron and refund the blender" has no fixed path.
- **The workflow can fail in a better way.** If it detects that a message has several requests, it says so, and a person continues. You have to build that: a simple one does half of the message, and nobody is told. The agent can say something false.
- **Give both the same care.** The first version of our workflow returned a mug when the customer only asked what would happen. Its instructions were confusing, and we repaired them with one of the new tasks. Before that, it would have been easy to say that workflows are worse.

So the answer is in your real messages. If most of them have one request, the workflow may be enough.

<!-- web: path -->

## A range, and not two boxes

```mermaid
flowchart LR
    Z["Code,<br/>no model"] --> A["One call"]
    A --> C["Workflow<br/>(code decides the path)"]
    C --> D["Agent<br/>(the model decides the path)"]
    D --> E["Several<br/>agents"]
```

Each step to the right usually gives flexibility, and adds cost, time, and work to review. You can also mix them: a workflow where one step is a small agent that only reads. In a store, for example:

| Situation | Choice | Why |
|-----------|--------|-----|
| Read a request, check the order, apply the policy, answer | Workflow | The steps are known, and the policy is a rule |
| Find out why a group of refunds failed, in several systems | Agent that only reads | Each finding decides where to look next |
| Make the corrected refunds | Workflow, and a person approves | It moves money, and it is hard to undo |

## Five forms of a workflow

If you choose a workflow, one of these may fit [[1]](#references):

| Form | Idea | Fits when |
|---------|------|--------------|
| **Chain** | The output of one step is the input of the next | The task has fixed stages |
| **Routing** | Classify, and send each kind to its own path | The kinds of request are clear |
| **Parallel** | Independent parts at the same time, or several attempts that are compared | You need speed, or more confidence |
| **Orchestrator and workers** | A model divides the task and gives out the parts | The parts depend on the input |
| **Generate and review** | One writes and another one criticizes, in a loop | You can write what "better" means |

The [message desk](../message-desk/README.md) is a workflow with routing, where each step is saved.

**Try it:** in section 2 of [level-2-long-work.ipynb](example/level-2-long-work.ipynb), send the same requests through a fixed path, and see which ones it cannot do.

## Architecture decision: who decides the path?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Code, without a model** | The input has a fixed form | It does not understand free text | People write in their own words |
| **One call** | One text in, one result out | It cannot look for what is missing | It needs data that you do not have at the start |
| **Workflow** | You can write the steps, and the behavior must be the same each time | A case that you did not foresee goes to a person | Many cases go to a person, and they are different from each other |
| **Agent** | The path changes with each case, and you can check or undo the result | Variable cost and time, and more ways to fail | Its traces show that it always takes the same path: write it as code |

**A starting point:** the first row that can do the job. The last column matters in both directions: an agent whose traces are all the same is a workflow that costs more.

**Do not use an agent if** the time or the cost of each request must be low and stable, if an error is serious and nobody can review it, or if you have no way to know that it did well.

**If you choose the agent, it needs:** a limit of steps, time, and cost; only the tools of the job; a person for what cannot be undone; and a trace of each step. An early error also affects the steps that come after, so test the complete run and not only each part.

**Signs in production:** the traces of the agent repeat one path, or the workflow hands more and more messages to a person.

## Ask your agent

```text
Read architectures/tool-agent/workflow-or-agent.md in github.com/ai-systems-atlas/ai-for-engineers.
Take 30 real messages of [place], without personal data. Write the steps that each one needs, without programming anything.
Group them by path. Tell me how many have the same path, how many combine several requests, and how many need to look before you can know the next step.
Recommend one of the four options, and say which number would change your mind.
```

**Check its work:** ask for the three messages that fit the worst in its recommendation. If it says that all of them fit, it did not read them.

## Check that you understood

1. Your agent always calls the same three tools in the same order. What do you do?
2. The agent passes 13 tasks and the workflow 11. Do you choose the agent?
3. An investigation needs an agent, and at the end somebody has to pay. Is it all one agent?

<details>
<summary><b>Answers</b></summary>

1. Write that path as code, and leave the model for the step that needs to understand text.
2. Not only for that. Two tasks of 14 can be chance. Look at how each one fails, what an error costs, and how often your real messages have the case that the workflow loses.
3. No. The agent investigates with tools that only read. A workflow with approval pays.

</details>

## References

1. Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents). Source of both definitions and of the five forms.

*The numbers come from [evaluate.py](example/evaluate.py) and [workflow.py](example/workflow.py), with a small model on one computer. They are few tasks. The recommendations without a source are ours.*

---

**Level 2.** Previous: [Evaluating an agent](evaluating-an-agent.md) · Next: [State: continue without repeating](state-and-resumption.md)
