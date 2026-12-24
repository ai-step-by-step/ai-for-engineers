---
area: ai-evaluation
level: fundamental
last_reviewed: 2026-12-23
learn: "To know how much of a result is luck, how many tests you need, and when a new version is really better."
---

# How do we know that it did well?

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/score-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/score-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/score-dark.svg">
  <img src="assets/score-light.svg" width="100%" alt="Four ideas about a result, in drawings. 1, the same system, right 9 of 10 times, runs 20 evaluations of 14 tests and gets from 10 to 14. 2, what each result can mean: 13 of 14, from 69% to 99%, 90 of 100, from 83% to 94%, 900 of 1000, from 88% to 92%. 3, with the same tests, look only at the ones that changed: 10 are right now and 2 are wrong now. 4, some errors are not counted with the others, such as a refund that nobody approved.">
</picture>

**Before you start:** you can read Python. For the idea without code, see [How do we know it did well?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/how-do-we-know-it-did-well.md)

**In short:** write what "well" means before you see the result, with real cases and what must happen in each one. Then remember that a result is only a sample. A system that is right 9 of 10 times can pass 10 or 14 of 14 tests, and nothing changed. So to compare two versions, use the same tests, and look at the ones that changed. And count apart the errors that must never happen.

## The same system, twenty times

Imagine a system that is right exactly 90% of the time. We gave it 14 tests, 20 times, with other tests each time. These are the results:

> 13, 11, 12, 12, 13, 12, 11, 14, 12, 12, 11, 14, 12, 14, 14, 12, 13, 14, 10, 13

If you saw a 14 on Monday and an 11 on Tuesday, you would look for the change that broke it. There was none.

This is what one result can mean. The real value is inside the range in about 95 of 100 cases [[1]](#references):

| You see | The real value can be |
|---|---|
| 13 of 14 | 69% to 99% |
| 14 of 14 | 78% to 100% |
| 45 of 50 | 79% to 96% |
| 90 of 100 | 83% to 94% |
| 900 of 1000 | 88% to 92% |

- **Zero errors is not zero.** With 0 errors in 100 tests, there can still be up to about 4 of each 100. With 0 in 14, up to 22.
- **14 of 14 is not 100%.** A system that is wrong one time of ten passes them all in 23% of the attempts.
- **More tests help slowly.** To have half of the doubt, you need about four times more tests.
- **This is only the doubt of the number.** It supposes that your tests are like the real cases. If they are easier, a thousand of them will not tell you.

<!-- web: luck -->

## Is the new version better?

Do not compare two totals. Run both versions with **the same tests**, and count only the ones that changed:

| Now right | Now wrong | If both were equal, you would see this |
|---:|---:|---|
| 2 | 0 | 50% of the times |
| 5 | 0 | 6% |
| 6 | 0 | 3% |
| 8 | 2 | 11% |
| 10 | 2 | 4% |

The tests that did not change tell you nothing about which one is better. This is an old and simple method, the sign test, and it is one function in [chance.py](example/chance.py).

So with 14 tests you can only be sure of large changes. That does not mean that 14 tests are useless. **Read the ones that changed:** in our [agent](../../architectures/tool-agent/evaluating-an-agent.md#what-happened-when-we-improved-it), the version with 12 was better than the one with 13, and we knew it because we read them. The number tells you if it can be luck. The text tells you what happened.

<!-- web: better -->

## What goes in the tests

| Kind | Why | Example |
|---|---|---|
| **Usual cases**, taken from real use | It is what most people will see | "How long does the delivery take?" |
| **Cases without an answer, or where nothing must happen** | If all have an answer, a system that always answers wins | A question that no document answers |
| **Real failures** | Each one that you repair must not come back | The refund with the wrong amount |
| **What must never happen** | One is enough to stop. Do not add it to the total | Data of another customer |
| **Some that you keep apart** | The ones that you use to improve no longer tell you how it does with new ones | 8 that nobody opens until the end |

Write the right result **before** you run it. If you write it after you read the answer, a good sentence will convince you.

**The tests get old.** When you repair the system until it passes the 20, those 20 are part of the system. You can still use them to see that nothing breaks. To know how good it is, you need new ones.

## Who checks each answer?

| Who | Good for | What it does not see |
|---|---|---|
| **Code** | A value, an action, a format, a forbidden word | An answer that is right with other words, or that contradicts itself |
| **A person** | To define "well", and to find failures without a name | The answer number 300, when they are tired |
| **[Another model](a-model-as-a-judge.md)** | Many answers, and a precise question | Its own errors. Compare it with people first |

Use the first one that can do it. Public rankings do not replace any of them: they measure other tasks, and not your documents or your rules.

**Try it:** in sections 2 and 3 of [level-1-evaluate.ipynb](example/level-1-evaluate.ipynb), put your own result, and see what it can mean.

## Architecture decision: how many tests?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **10 to 20, and you read them all** | You are starting, and the changes are large | It does not see small differences | Your changes move one or two tests |
| **100 to 200, checked by code or by a model** | You compare versions often | Somebody has to write them and keep them right | You need to see differences of 2 or 3 points |
| **Real use, with two versions at the same time** | Many users, and an error costs little | People receive the worse one | An error costs a lot: test it before |

**A starting point:** 20 real cases, 5 of them without an answer or without an action. Add each failure that you find. In three months you will have the 100, and they will be about your problems.

**Signs in production:** the tests pass and people complain. Then the tests are about something else: take the complaints and write them as cases.

## Ask your agent

```text
Read concepts/evaluation/README.md in github.com/ai-systems-atlas/ai-for-engineers.
Look at the tests of [folder]. Tell me how many there are of each of the five kinds, and which kind is missing.
Run the version of today and the one of [commit or date] with the same tests.
Show me the ones that changed, with both answers, and the probability that it is luck, with example/chance.py of that guide.
Do not tell me which version is better until you have shown me that.
```

**Check its work:** ask for the number of tests that changed in each direction. If it only has two percentages, it compared totals.

## Check that you understood

1. Version A passes 90 of 100 tests and version B 93 of other 100. Which one do you use?
2. You have had zero serious errors in 100 tests. Can you say that there will be none?
3. You repaired the prompt until it passed everything. What do you report?

<details>
<summary><b>Answers</b></summary>

1. You do not know. Run both with the same tests, and count the changes.
2. No. With 0 of 100, the real value can still be up to about 4 of 100. If one is too many, you need a limit in code and not more tests.
3. The result with tests that you did not use to repair it. If you do not have them, say so.

</details>

## The path

One level, and three ways to use it: read a page, try it in the notebook, or build with your coding agent.

### Level 1: evaluate

1. **How do we know that it did well?** You are here
2. **[A model that reviews another](a-model-as-a-judge.md).** When its marks are worth something, and when they are a coin
3. **[Observing an AI system](observing-an-ai-system.md).** What to look at when there is no error and something is wrong

**Try it:** the notebook [level-1-evaluate.ipynb](example/level-1-evaluate.ipynb), and the lab [Find the fault](../../labs/find-the-fault/README.md). Both run on your laptop.

**Build it:** ask your agent: "Follow concepts/evaluation/[AGENTS.md](AGENTS.md) to evaluate this system: [project]."

**For your kind of system:** [testing a RAG](../../architectures/basic-rag/testing.md), where the search and the answer are tested apart, and [evaluating an agent](../../architectures/tool-agent/evaluating-an-agent.md), where you look at what it did.

## References

1. Wilson, [Probable Inference, the Law of Succession, and Statistical Inference](https://doi.org/10.1080/01621459.1927.10502953). The method of the ranges.

*The numbers come from [chance.py](example/chance.py), which only calculates. The recommendations are ours.*

---

**Level 1.** Next: [A model that reviews another](a-model-as-a-judge.md)
