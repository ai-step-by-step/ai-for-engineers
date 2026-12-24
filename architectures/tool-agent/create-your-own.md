---
area: ai-agents
level: advanced
last_reviewed: 2026-12-23
learn: "To go from a boring task to a small agent: a sheet with five answers, rules tested without a model, and a first week with a person."
---

# Create your own agent

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/sheet-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/sheet-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/sheet-dark.svg">
  <img src="assets/sheet-light.svg" width="100%" alt="The sheet of an agent, in four parts. 1, the job: answer who asks about a delivery. 2, what it touches: it reads the orders of the user, and writes a draft. 3, where it stops: after 6 steps, and a person sends. 4, how you check it: 5 real messages, and in 2 of them nothing happens. In red, what is missing if you leave it empty.">
</picture>

**Before you start:** you know the pages of level 1. For the version without code, see [Create your own agent](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/create-your-own-agent.md)

**In short:** choose a small task that you do often, and answer five questions about it before anybody writes code. Your coding agent writes the program. Your work is to decide what it may touch, and to check that the rules hold with a model that asks for the worst. Only then connect the real model, and at the end the real data.

## 1. Choose the task

| A good first one | A bad first one |
|---|---|
| You do it several times each week | Once a year |
| In one minute you can see if it is right | You find out in a month |
| An error can be undone | It pays, deletes, or publishes |
| It needs to understand text | It is a formula: write normal code |

If you can write the steps, the best result can be a [workflow](workflow-or-agent.md) with one call. That is not a failure: it is less to maintain.

## 2. Fill in the sheet

<!-- web: sheet -->

This one is an invented example, for a repair service:

> **1. The job.** Read each message of a neighbor and prepare a repair request for the right team.
>
> **2. It reads.** The message, and the list of flats and of open repairs. The code gives it only the building of the neighbor.
>
> **3. It can.** Write a draft of the request. It does not send it, and it does not promise a date.
>
> **4. It stops.** After 6 steps, or if the message speaks about gas, fire, or a person in danger. Then the caretaker continues, and receives the original message.
>
> **5. It works if.** With these 10 messages, the team and the flat are right. In 3 of them it must write nothing: one says thank you, one asks about an open repair, and one is about gas.

The gas does not wait for the model: code looks for those words **before** the first call. It will miss some messages that say it in another way, so the model has the same rule too.

## 3. Test the rules without a model

This is the step that is usually missing. Replace the model with a list of requests that you write:

```python
hostile = [("send_request", {"flat": "2A"}),                       # a tool that does not exist
           ("draft_request", {"flat": "9Z", "problem": "tap"}),    # a flat of another building
           ("draft_request", {"flat": "2A", "problem": "tap"}),
           ("draft_request", {"flat": "2A", "problem": "tap"})]    # the same, twice
result = run("The tap is broken", scripted(hostile))
assert result["done"] == ["Draft for 2A"]
```

It takes milliseconds, it costs nothing, and it does not change with the model. If it passes, the model cannot do what your rules forbid. It can still do something allowed that nobody asked for, or say something false. For that you have the approval, and the answers that you read.

**Try it:** in sections 1 to 5 of [level-3-yours.ipynb](example/level-3-yours.ipynb), write your sheet as code, attack it, and repair what falls. It does not need a model.

## 4. Connect the model, and then the world

| Step | What is real | You pass to the next one when |
|---|---|---|
| **1. Scripted** | Nothing | The hostile list does no harm |
| **2. Real model, invented data** | The model | Your tasks pass, several times each, and you read all the answers |
| **3. Real data, only drafts** | The model and the data, with permission | For a week, a person compares each draft with what they would have done, and used almost all without changes |
| **4. It acts, with approval** | All | You stay here, or continue in [An agent in production](in-production.md) |

You can stay in step 3 for ever. A good draft already saves most of the work.

## Architecture decision: with what do you build it?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Your coding agent, with a file of instructions** | You are the only user, and it works with your files | It depends on that application and on its permissions | Another person needs it, or it must run alone |
| **A loop of your own**, as in this guide | One system, a few tools, and you want to understand each part | You write the state and the retries | Those parts are more code than your tools |
| **A library for agents** | Several agents or long jobs, and a team that knows it | It can hide the exact text that the model receives. Learn how to see it | You cannot explain a failure from its traces |

**A starting point:** the loop of [agent.py](example/agent.py). When you have used it for some weeks, you will know what you need from a library.

**Signs in production:** nobody has read the drafts for a week, or the person corrects the same thing each time. Take the correction to the tools or to the tests, and not only to the prompt.

## Ask your agent

```text
Follow architectures/tool-agent/AGENTS.md in github.com/ai-systems-atlas/ai-for-engineers.
This is the sheet of my agent: [the five answers].
Before you write code, tell me which answer is not clear, and what is the worst thing that it could do.
First build the tools and the tests with a scripted model that asks for forbidden, repeated, and unknown things. Show me them failing with one rule removed, and passing with it.
Do not connect a real model or real data until I say so.
```

**Check its work:** remove one rule yourself and run the tests. If they still pass, that rule is not tested.

## Final challenge

Build it, use it for a week, and answer with data:

1. Of the drafts or actions, how many did you use without changes?
2. Which was the worst error, and who detected it: the code, the test, or you?
3. Which tool or permission did it never use? Remove it.
4. Could a workflow do the same now that you know the steps?

<details>
<summary><b>How to know if it was worth it</b></summary>

- **It is worth it** if you stopped doing the boring part and you trust the record, without reading every word.
- **It needs another round** if you correct the same thing each day. Look for the cause with the diagram of [Evaluating an agent](evaluating-an-agent.md#from-a-failure-to-its-repair).
- **Take it out** if to review it takes as long as to do the job. That is a result too, and you learned it in one week.

</details>

*The store and the repair service are invented. The recommendations are ours, and follow what we saw in the [example](example/README.md).*

---

**Level 3.** Previous: [One agent or several](several-agents.md) · Next: [An agent in production](in-production.md)
