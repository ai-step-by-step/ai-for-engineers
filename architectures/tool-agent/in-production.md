---
area: agentic-systems
level: advanced
last_reviewed: 2026-12-23
learn: "What an agent needs before real people use it: approvals that wait, unknown results, a budget, a person who receives, and a switch."
---

# An agent in production

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/production-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/production-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/production-dark.svg">
  <img src="assets/production-light.svg" width="100%" alt="Diagram of an action of an agent in real use. The agent proposes, and the code saves the request with its key. A person says yes, perhaps tomorrow. The code checks the rules again and writes “sent” before it calls the service. If there is a result, it is done. If the service does not answer, nobody knows if it was done: the code asks again with the same key, and after some tries a person looks. A switch stops everything before the call.">
</picture>

**Before you start:** read [State](state-and-resumption.md) and [Create your own agent](create-your-own.md). For why a limit is not a sentence, see [Create your own agent](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/create-your-own-agent.md) without code.

**In short:** in a notebook, the person who approves is in front of the screen, and every service answers. In real use, the yes arrives tomorrow, a service does not answer, and one day you need to stop it all. None of this is solved by a better model. It needs states in a database, one key for each action, a list that a person reads, and a switch. The example is one file, without a model.

## What changes when people use it

| In the notebook | In real use | What it needs |
|---|---|---|
| The program waits for your "yes" | The manager or the customer answers in hours | The request is **saved**, and the program ends. The answer starts it again |
| A tool returns a result or an error | It does not answer, and you **do not know** if it was done | A third state, and the same key to ask again |
| One message, one action | One message, two or three actions | One key for each one: `message-1/1`, `message-1/2` |
| "A person will continue" | Nobody reads that sentence | A list with a name and a time limit |
| You see each step | It works while you sleep | A budget, an alarm, and a switch |

## An approval that arrives tomorrow

The agent does not wait. It proposes, the code saves, and the process ends:

```python
def decide(db, key, yes):
    """The button of the person. It can be pressed tomorrow, and only once."""
    with db:
        db.execute("UPDATE actions SET status = ? WHERE key = ? AND status = 'waiting'",
                   ("approved" if yes else "rejected", key))
```

Another program, which runs each minute, does what is approved. Three details:

- **The person sees the saved action,** with facts of the data, and the program does that same one. It does not ask the model again.
- **`AND status = 'waiting'`** makes a decision final. Without it, somebody could change a "no" with an old tab of the browser.
- **The world changed since yesterday.** Check the rules again just before you send. Compare also the facts that the person saw with the ones of now: a change can pass every rule and not be what they approved. If something is different, nothing is sent, and a person sees why. In the example, that is the function `check` that you give it.

## When you do not know if it was done

You send a refund, and the service does not answer. There are not two results, there are three: done, refused, and **unknown**. If you treat unknown as an error, somebody repeats the refund. If you treat it as done, somebody does not receive the money.

This is a run of [production.py](example/production.py), with a service that does the work and does not answer the first time:

```text
2. Approved the next day. The service did not answer the first one
   job message-1 | working
       message-1/1 | cancel B2002 | sent
       message-1/2 | refund B2001 89 | done

3. It asked again, with the same key
   job message-1 | done
```

The word `sent` is written **before** the call. So after a stop, `sent` without a result means "ask again with the same key", and not "start from zero". It only works if the service accepts keys. If it does not, a person has to look the first time.

To ask again has an end, for two reasons:

- **Keys expire.** For example, Stripe can remove them after 24 hours, and then the same key makes a new payment [[1]](#references). The example stops sooner, after 12 hours.
- **Two people must not solve the same thing.** After three tries the action is `unknown`, and the program does not touch it any more. A person finds out what happened, solves it, and closes it.

Our first version did both at the same time: it sent the case to a person, and it continued to ask. A reviewer closed a refund by hand, and the program sent it again. Now a test covers it.

**And if it stops before it has a plan?** The message is saved as soon as it arrives. If after five minutes it has no answer, it goes to the list for a person. And if the same message arrives again, do not call the model: it could make another plan, with the same keys for other actions.

**And two copies of the program?** One can start before the other ends. Each one takes an action with a condition, `WHERE status = ... AND tries = ...`, and only one of them changes the row.

<!-- web: unsure -->

## The budget and the switch

- **Limit steps, time, and tokens.** Add the tokens of each call, and stop before the next one: it is `spend` in the example. The last call can pass the limit a little. A limit that is checked between steps does not stop a call that takes ten minutes: give each call its own time limit too.
- **Limit the harm for each day,** in code: for example, 20 refunds or 500 euros. After that, all of them wait for a person. This also limits an attack that you did not imagine. The example does not have it.
- **A switch that a person can use without a programmer.** In the example it is one value in the database, read before each action. Off means that it continues to answer and to save proposals, and does nothing.

**Test the switch.** The first time that you use it must not be the bad day.

## A person who receives

To hand over is a part of the product, and not a sentence. The list needs: the original message, what was already done, what was not done, why it stopped, and who takes it before when. If the user has to explain everything again, the agent made the problem longer. The example gives the message, the actions, and the reasons. The name and the time limit are yours to add.

**Try it:** run `python3 production.py` in the [example](example/README.md), and read its tests. They need no model.

## Architecture decision: how do you begin?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **In the shadow:** it proposes, and nobody outside sees it | You have the old process, and can compare | Double work for a while | Its proposals are the same as the ones of the team, or you know why not |
| **For a few users,** with approval | An error can be undone, and those users know that it is a test | You need both processes at the same time | A complete week without an action that nobody asked for |
| **For everybody,** with a limit for each day | The other two went well, and somebody looks at the list each day | What you have not seen will arrive | The limit is reached: find out why before you raise it |

**A starting point:** in the shadow, for one or two weeks. It gives you real tasks for your tests, which are better than the ones that you imagined.

**Signs in production:** actions in `sent` for more than some minutes, a list for people that grows, or approvals that take one second.

## Ask your agent

```text
Read architectures/tool-agent/in-production.md in github.com/ai-systems-atlas/ai-for-engineers.
Look at the agent of [folder]. For each action, answer with the line of code: what happens if the approval takes a day, if the service does not answer, and if the program stops just after sending?
Then write a test for each of the three, with a simulated service, as in example/test_production.py. Do not call any real service.
Tell me how I turn it off, and how long it takes.
```

**Check its work:** ask it to run the test where the service does the work and does not answer. Count the actions in the simulated service: there must be one.

## Check that you understood

1. A payment service did not answer in 30 seconds. The code says "the payment failed" to the user. What is wrong?
2. One message asks for two refunds, and the key is the id of the message. What happens?
3. You turned the agent off at 10:00, and at 10:05 a refund was made. How?

<details>
<summary><b>Answers</b></summary>

1. It is not known if it failed. Say that it is being checked, and ask the service with the same key.
2. The second one looks like a repetition, and it is not done. Use one key for each action.
3. The switch was not read before each action, or that refund was already sent. Look at the state of the action: `last_sent` says when it was sent.

</details>

## References

1. Stripe, [Idempotent requests](https://docs.stripe.com/api/idempotent_requests).

*The example is in [production.py](example/production.py), with a simulated service. The recommendations are ours. For the operation of a system that answers from documents, see [Operating it](../basic-rag/operating.md).*

---

**Level 3.** Previous: [Create your own agent](create-your-own.md)
