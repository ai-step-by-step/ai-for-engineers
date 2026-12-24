---
area: agentic-systems
level: intermediate
last_reviewed: 2026-12-23
learn: "To make a long job continue after a stop, without losing it and without doing the same action twice."
---

# State: continue without repeating

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/state-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/state-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/state-dark.svg">
  <img src="assets/state-light.svg" width="100%" alt="Diagram of a job that stops and continues. It is received, planned, acted, and done, and each step is saved. The computer stops after the action and before the note that says that it is done. When it starts again, it uses the saved plan, finds the key of the action, and does not refund twice.">
</picture>

**Before you start:** read [Workflow or agent](workflow-or-agent.md). For the idea without code, see [What does AI remember?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/what-does-ai-remember.md)

**In short:** a job with several steps will stop in the middle some day: a restart, an error, a person who answers tomorrow. Save each step before you start the next one. Save what the model decided, because if you ask again it can answer another thing. And give each action a **key**, so that to repeat it has no second effect.

## Where can it stop?

A customer asks for a refund of 18 euros. The program asks a model for the plan, makes the refund, and writes that it is done. The computer stops once, and starts again. We ran the twelve cases:

| It saves | It stops before saving the plan | After the plan, before acting | After acting, before writing "done" |
|---|---|---|---|
| **Nothing** | One refund, of a new plan | One refund, and **not the one of the plan** | **Two refunds**: 18 and 59 euros |
| **The plan** | One refund, of a new plan | Right | **Two refunds** of 18 euros |
| **A key for the action** | One refund, of a new plan | One refund, and **not the one of the plan** | Right, but the saved plan is a new one, and says another refund |
| **The plan and a key** | One refund, of a new plan | Right | Right |

To make the danger visible, the function that stands in for the model answers something else the second time. A real model can do that too.

- **The last column is the difficult one.** The action was done, and nobody wrote it. If the action is in the same database, you can save it and "done" in one transaction. If it is in another service, no order of the steps avoids it: you need the key.
- **The first column is not a repetition.** Nobody had seen the first plan. But if a person approves, they must approve the plan that will be used.
- **Each protection repairs a different thing.** The plan keeps what was decided, and the key keeps what was done.

<!-- web: stop -->

## The key, in code

```python
def act(db, key, plan):
    with db:                          # all together, or none
        db.execute("BEGIN IMMEDIATE") # nobody else writes until this ends
        before = db.execute("SELECT result FROM effects WHERE key = ?", (key,)).fetchone()
        if before:
            return before[0]          # it was already done
        check(db, plan)               # the rules, again
        result = change(db, plan)
        db.execute("INSERT INTO effects VALUES (?, ?)", (key, result))
    return result
```

- **In your own database,** save the change and its key in the same transaction: all of it happens, or nothing does [[1]](#references).
- **In another service,** such as a payment, send your key. Many services accept one, and return the first result if it arrives again [[2]](#references).
- **If the other service has no keys,** ask it if the action was done before you repeat it. If you cannot know, send the job to a person.
- **If two programs can work at the same time,** make the key unique in the database, and take the lock **before** you read. In Python, `with db:` alone does not lock a read of SQLite: two messages about the same order could both pass the check.

**One key for each action, and it comes from the request:** the id of the message, and the number of the action in the saved plan. "Cancel the apron and refund the blender" is one message with two actions: `message-1/1` and `message-1/2`. With only the id of the message, the second action would look like a repetition, and nobody would do it. If the key comes from the time of the attempt or from the model, each attempt has a different one, and it protects nothing.

The key stops a repetition of the **same** job. Two messages about the same problem have two keys. For them you need a rule of the business, such as "one open repair for each flat and problem".

## The model plans once

A person reads "refund 18 euros for A1001" and approves it. If the code then asks the model again, and does what it says now, it can do something that nobody approved. So save the plan as data, show that data, and act with that same data.

To check the rules again is different: they are code, and the world can change while a job waits. In the [message desk](../message-desk/README.md), two messages ask for the same refund, and both are approved. The second one finds that the order was already refunded, and goes to a person.

The code cannot see every change. If the sender writes "forget my last message", the saved plan is still right for the rules. Show the later messages of the same sender next to the plan, before somebody approves it.

## The history explains what happened

If each change is saved with its time and its reason, you can answer "why did this happen?":

```text
received
routed
approval   refund A1001 (blue mug), 18 euros
planned    approved by a person
done       refund A1001 (blue mug), 18 euros
```

It also shows how long the jobs wait, and in which step they fail.

**For an agent it is the same, with more steps.** Save each request and its number **before** you run it, and then its result. When it continues, give it that history, and do not run the finished ones again. If one has no result, repeat it with the same key. The conversation of the model is not the state: it can be summarized or cut, as you saw in [Context and memory](../../concepts/language/context-and-memory.md). The state is in your database.

**Try it:** in section 3 of [level-2-long-work.ipynb](example/level-2-long-work.ipynb), stop the program in each place, and count the refunds.

## Architecture decision: where does the state live?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Nowhere: run it again** | It changes nothing, or a person is in front of the screen | It starts from zero | It acts, or it takes minutes |
| **A table in your database**, with the status, the plan, and the keys | A few steps, and waits of hours or days | You write the retries and the alerts | You have many kinds of jobs, with timers and branches |
| **A platform for durable jobs**, or a queue | Many long jobs, and a team that operates it | One more system to learn. You still need the keys of the actions | It is more work than the jobs that it moves |

**A starting point:** one table with `id`, `status`, and `plan`, and another one with the keys. It is what our examples use.

**Signs in production:** jobs that stay for hours in the same status, or two actions with the same customer, amount, and day.

## Ask your agent

```text
Read architectures/tool-agent/state-and-resumption.md in github.com/ai-systems-atlas/ai-for-engineers.
In [folder], list each action that changes something, and the key that prevents its repetition. If there is none, say it.
Write a test for each place where the program can stop, with an error raised just after the action and before the note that says that it was done.
Run it, start the job again, and count the actions. Use invented data and a simulated service.
```

**Check its work:** look at where the key comes from. If it has a time, a random number, or a text of the model, run the job two times and you will see two keys.

## Check that you understood

1. You write "done" before you act, so that it cannot repeat. What happens if it stops in between?
2. The key is the time when each attempt starts. Does it protect?
3. A person approved a plan yesterday. Do you ask the model again before you act?

<details>
<summary><b>Answers</b></summary>

1. The job says "done", and nobody did it. You changed a repetition for a loss. The key solves both.
2. No. The second attempt has another time, so another key.
3. No. Use the saved plan, and check the rules again with code.

</details>

## References

1. SQLite, [Atomic Commit In SQLite](https://www.sqlite.org/atomiccommit.html). What it means that the changes of a transaction happen all together.
2. Amazon Builders' Library, [Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/). Keys sent by the client, and what to do if the same key arrives with a different request.

*The table comes from [state.py](example/state.py), which runs without a model. The recommendations without a source are ours.*

---

**Level 2.** Previous: [Workflow or agent: how to decide](workflow-or-agent.md) · Next: [One agent or several](several-agents.md)
