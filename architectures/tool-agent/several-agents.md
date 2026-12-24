---
area: agentic-systems
level: intermediate
last_reviewed: 2026-12-23
learn: "When to divide a job between several agents, what is lost each time that one passes work to another, and how to measure it."
---

# One agent or several

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/several-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/several-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/several-dark.svg">
  <img src="assets/several-light.svg" width="100%" alt="Four results with several agents. 1, one agent keeps 59 of 60 facts. 2, three agents that pass summaries keep 51, and with the original message 60. 3, to find 7 notes among 24, one agent finds 3.2, and groups of 6 find 5.0. 4, two agents that choose an hour alone choose the same one in 8 of 12 days, and in 0 if the second one knows. In red: start here, each summary loses something, divide only what is independent, and good decisions can be impossible together.">
</picture>

**Before you start:** read [Workflow or agent](workflow-or-agent.md). For the idea without code, see [How do many agents work together?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/how-do-many-agents-work-together.md)

**In short:** what separates two agents is not their name or their role. It is their **context**: each one sees only what it receives. So to divide a job is useful when its parts do not need each other, and harmful when one part needs what another one knew. In our tests, three agents that passed summaries lost the order number in 7 of 10 messages, and four that read separate parts found more than one that read everything.

## Three jobs, measured

The same small model did all the parts, on a laptop. An "agent" here is one call with its own instructions and its own context.

### Pass a message along

Ten messages of customers, with six facts each. One agent writes the work order for the warehouse. Or three do it, as in many designs: reception, planner, and warehouse.

| Way | Facts kept, of 60 | Calls for each message | Tokens read for each message |
|---|---:|---:|---:|
| **One agent** | 59 | 1 | 124 |
| **Three, each one with the summary of the one before** | **51** | 3 | 638 |
| **Three, and each one must keep every detail** | **50** | 3 | 1,033 |
| **Three, also with the original message** | 60 | 3 | 619 |

The three did not make errors that you can see: each text was reasonable. But the order number arrived in only 3 of 10. The reception did not know that the warehouse would need it. To ask each one for "every detail" did not repair it: the texts were longer, and the number was still missing. The original message did, and it read 5 times more than one agent to give almost the same result.

**Our first measurement was not fair.** It asked for *short* summaries, and it cut each text at 120 tokens. Then the three kept 41, and we blamed the number of agents. When you compare two designs, give both the same instructions and the same space. Now the limit is 900 tokens, and it still cut 5 final texts of the one agent, and 4 texts of the three that must keep every detail. So those two could be a little better than the table says.

### Read many notes

24 notes of deliveries. In 7 of them a part was missing from the box, and we want to find those. Five orders of the notes, and one for the last row:

| Way | Found, of 7 | False ones | Calls | Tokens read |
|---|---:|---:|---:|---:|
| **One agent reads the 24** | 3.2 | 3.6 | 1 | 416 |
| **Four agents, 6 notes each** | **5.0** | 2.8 | 4 | 560 |
| **24 agents, one note each** | 3.0 | 0 | 24 | 1,193 |

Here the notes do not need each other, and to divide them helped. But the smallest part was not the best one: alone, each note gave a careful answer, without false ones, and missed four. The question is also a little different there: "yes or no", and not a list of numbers. The size of the part is something to measure.

### Share one van

Two agents choose an hour for a delivery, from the same free hours, and there is only one van. In 12 days, they chose the same hour **8 times**. When the second one received one more line, with the choice of the first, it was **0 times**.

Neither of them was wrong. Each decision was good alone, and impossible together. The team of Cognition describes this in agents that write code: actions carry decisions that nobody wrote, and if they conflict, the result is bad. It recommends to share the complete context, and not only messages [[1]](#references).

<!-- web: split -->

## When others won with several

Anthropic built a research system where one agent divides a question and others search in parallel. In its internal test, it was 90.2% better than one agent alone. It also used about 15 times more tokens than a chat, and one agent about 4 times more. They say that it fits when the paths are independent and the value is high, and that most programming tasks have fewer parts that can be done in parallel [[2]](#references).

A study read 150 traces of systems with several agents to define 14 kinds of failure, and then marked more than 1,600 with them. They are in three groups: the design of the system, agents that do not understand each other, and the check of the result [[3]](#references). With one agent, the second group does not exist.

## If you divide, write four things

Each part needs what you would give to a person who has just arrived:

| It needs | Bad | Good |
|---|---|---|
| **The goal** | "Look at the delays" | "Find the orders of Lisbon that arrived after their date, since Monday" |
| **The limits of its part** | Nothing, and two do the same | "Only the logs of the carrier. Another one reads the calendar" |
| **The form of the result** | "Tell me what you find" | "A list with order, date, and the line of the log that proves it" |
| **The original data**, or where it is | A summary | The id of the message, and a tool to read it |

And after they finish:

- **One place decides.** Several can read, and only one writes. Two that act on the same thing need the same record, and a rule in the database.
- **Join with code if you can.** To add numbers or to join lists does not need a model. A last agent that "summarizes everything" is one more place where facts are lost.
- **A reviewer needs its own source.** If it reads only the answer of the first one, it can say if it sounds good, and not if it is true. See [A model as a judge](../../concepts/evaluation/a-model-as-a-judge.md).

**Try it:** in sections 4 and 5 of [level-2-long-work.ipynb](example/level-2-long-work.ipynb), pass a message through three agents, and look for the fact that disappears.

## Architecture decision: how many agents?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **One agent** | The parts need each other, or it all fits in the context | It does one thing after another | Its context is full, or it fails with many items and does well with few |
| **One that divides, and several that only read** | There are independent parts: documents, sources, or files | More tokens, and somebody has to join the results | The parts repeat work, or need what another one found |
| **A chain of roles**, such as reception, planner, and warehouse | Each stage has other permissions or another owner | Each step can lose facts. Pass the original data too | The stages have the same tools and the same data: join them |

**A starting point:** one agent. If it fails, look first at its tools and its context. With too many tools, remove or join some. If they form groups that are never used together, a **router**, which is a first step that chooses where the message goes, can send each one to a separate agent. Divide when you can say which part does not need the others, and compare both with the same tasks and the same total of tokens.

**Signs in production:** questions to the user about something that they already said, two agents that do the same search, or a bill that grows and results that do not.

## Ask your agent

```text
Read architectures/tool-agent/several-agents.md in github.com/ai-systems-atlas/ai-for-engineers.
Look at the agents of [folder]. For each step where one passes work to another, take 5 real cases.
List the facts of the original request, and mark which ones arrive at each step.
Then do the same job with one agent and all the context. Compare the facts, the calls, and the tokens.
```

**Check its work:** choose one case and follow one number, such as an order, from the first text to the last. If it disappears and the report says that everything arrived, the list of facts was made from the final text and not from the original.

## Check that you understood

1. The agent that you built confuses its 25 tools. Do you make five agents?
2. An agent writes the plan, and three write the code of three screens at the same time. What can go wrong?
3. You add a reviewer agent, and it approves everything. Why?

<details>
<summary><b>Answers</b></summary>

1. Not yet. First remove or join tools, and improve their descriptions. If there are groups that are never used together, then a router with separate agents can help.
2. Each one decides names, colors, and data in its own way. Write those decisions before you divide, or do the screens one after another.
3. Probably it reads the same text, and has no other source. Give it the original data and one precise question.

</details>

## References

1. Cognition, [Don't Build Multi-Agents](https://cognition.com/blog/dont-build-multi-agents).
2. Anthropic, [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system).
3. Cemri et al., [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657)

*The numbers come from [several.py](example/several.py), with [measure.py](../../site/simulators/tool-agent/measure.py) and Qwen2.5 of 1.5 billion parameters, temperature 0. The model is small and the cases are few: another one will lose fewer facts. Measure yours. The recommendations without a source are ours.*

---

**Level 2.** Previous: [State: continue without repeating](state-and-resumption.md) · Next: [Create your own agent](create-your-own.md), the start of level 3
