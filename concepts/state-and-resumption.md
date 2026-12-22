---
area: agentic-systems
level: intermediate
last_reviewed: 2026-12-22
---

# State: continue without losing or repeating work

![Animated diagram. A job goes through four steps: received, routed, planned, and done, and each one is saved. The computer stops after the order was cancelled and before the last step was saved. When it starts again, the job continues from planned, finds the key of the action, and does not cancel twice.](assets/state-and-resumption.svg)

*It follows the code of the [message desk example](../architectures/message-desk/example/README.md). [View without animation](assets/state-and-resumption-static.svg).*

**In short:** save each step before you start the next one, save what the model decided, and give each action a key, so that repeating it has no second effect.

**Use this when** a job has several steps, takes long, or waits for a person.

## What to get right

- **Save the status after each step.** After a stop, the job continues from the last one.
- **Save the plan of the model.** If you ask again, it can answer something else.
- **One key for each action,** so that a repetition returns the first result.
- **Check the rules again before acting,** if the job waited.

## When you do NOT need this

| Situation | Consider first |
|-----------|----------------|
| One call that changes nothing | Run it again if it fails |
| A person is waiting in front of the screen | Show the error, and let them try again |
| Your queue or platform already saves the steps | Use it. You still need the keys of the actions |

## Go deeper

<details>
<summary><b>Where it can stop, and what happens</b></summary>

| It stops… | Without state | With state and keys |
|-----------|---------------|---------------------|
| Before the plan is saved | The message is lost | It plans again. Nothing had changed |
| After the plan, before acting | The model plans again, maybe differently | It does the saved plan |
| **After acting, before saving "done"** | It acts twice, or says that it failed | It finds the key and returns the first result |
| While a person decides | The request is lost | It waits, for days if necessary |

The third row is the difficult one, because the action was done and nobody wrote it down. No order of the steps avoids it: you need the key.

</details>

<details>
<summary><b>How to do it in code</b></summary>

```python
def act(db, key, plan):
    before = db.execute("SELECT result FROM effects WHERE key = ?", (key,)).fetchone()
    if before:
        return before[0]          # it was already done
    check(db, plan)               # the rules, again
    with db:                      # the change and its key together, or none
        change(db, plan)
        db.execute("INSERT INTO effects VALUES (?, ?)", (key, result))
    return result
```

- **In your own database,** save the change and its key in the same transaction: all of it happens, or nothing does [[1]](#references).
- **In another service,** such as a payment, send it your key. Many services accept one, and return the first result if it arrives again [[2]](#references).
- **If the other service has no keys,** ask it if the action was done before you repeat it. If you cannot know, send the job to a person.
- **Look for your own action first, and check the rules after.** In the other order, your own action looks like a duplicate of someone else.

The key comes from the request, such as the id of the message. If the key comes from the time or from the model, each attempt has a different one and it protects nothing.

The key stops a repetition of the **same** job. Two messages about the same problem have two keys. For them you need a rule of the business, such as "one open repair for each flat and problem".

</details>

<details>
<summary><b>Why the model must not plan twice</b></summary>

A person reads "refund 18 euros for A1001" and approves it. If the code then asks the model again and does what it says now, it can do something that nobody approved.

Save the plan as data, show that data to the person, and act with that same data. The model proposes one time, and the code acts one time.

Checking the rules again is different: they come from code, and the world may have changed. In the example, two messages ask for the same refund and both are approved. The second one finds that the order was already refunded, and goes to a person.

The code cannot see every change. If the sender writes "forget my last message", the saved plan is still correct for the rules. Show the later messages of the same sender next to the plan, before somebody approves it.

</details>

<details>
<summary><b>The history explains what happened</b></summary>

If each change of status is saved with its time and its reason, you can answer the question "why did this happen?":

```text
received
routed
approval   refund A1001 (blue mug), 18 euros
planned    approved by a person
done       refund A1001 (blue mug), 18 euros
```

It is also where you see how long the jobs wait, and in which step they fail.

</details>

<details>
<summary><b>Questions for your design, or for your agent</b></summary>

Answer these, or give them to your coding agent along with your project:

1. If the computer stops now, which jobs are lost and which ones are repeated?
2. For each action, what is its key, and who checks it?
3. Does the code do exactly what the person approved?
4. What can change while a job waits?
5. How do you test a stop between the action and the note that says that it was done?

</details>

**Keep reading:** [Message desk](../architectures/message-desk/README.md) · [Workflow or agent](../decisions/workflow-or-agent.md) · [Designing tools for a model](designing-tools.md)

## References

1. SQLite, [Atomic Commit In SQLite](https://www.sqlite.org/atomiccommit.html). What it means that the changes of a transaction happen all together.
2. Amazon Builders' Library, [Making retries safe with idempotent APIs](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/). Keys sent by the client, and what to do if the same key arrives with a different request.
