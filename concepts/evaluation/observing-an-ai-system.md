---
area: observability
level: intermediate
last_reviewed: 2026-12-23
learn: "To find what goes wrong when there is no error: what to record, what to look at, and what to do with each fault."
---

# Observing an AI system

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/observe-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/observe-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/observe-dark.svg">
  <img src="assets/observe-light.svg" width="100%" alt="Three looks at an assistant, and what they start. 1, does it fail? On Tuesday there are 3 errors, and an ordinary alarm sees them. 2, does it answer? On Wednesday there are 4 “not found” when 2 are usual, because a section was lost. 3, is it true? On Friday the numbers are the usual ones, and it says 60 days when the policy says 30. 4, each fault that you find becomes a check or a test.">
</picture>

**Before you start:** read [How do we know that it did well?](README.md) For why a good sentence can be false, see [Why does AI make things up?](https://github.com/ai-systems-atlas/ai-made-simple/blob/main/lessons/why-does-ai-make-things-up.md)

**In short:** an ordinary service fails with an error. An AI system can also fail with a good sentence. To see it, record what happened inside each answer, and look at the answers and not only at the numbers. In our lab, one fault made an error, one changed a count, and the third one changed nothing except the truth.

## Three looks at the same week

These are real results of the lab [Find the fault](../../labs/find-the-fault/README.md): 70 answers in five days, with three faults put there on purpose.

| Look | What happened | What finds it |
|---|---|---|
| **Does it fail?** | Tuesday: 3 errors, the model did not answer | An ordinary alarm |
| **Does it answer?** | Wednesday: 4 "not found" when 2 are expected. A section of a document was lost | A count of the answers of each kind. With so few, 4 can also be chance: with real users, compare weeks and not one day |
| **Is it true?** | Friday: "60 days", and the policy says 30. An old document came back | Known questions, reading, or the versions of the documents |

Books about the operation of services already call "a success response with the wrong content" an error, and say that it is harder to find [[2]](#references). Here it is common, because a model writes a good sentence with a bad fact.

<!-- web: look -->

## What to record: the trace

A **trace** is the path of one request through the system. It is made of steps, called **spans**, and one can be inside another [[1]](#references):

```text
answer  [ok]  question: How much is 100 points worth?
   retrieve  [ok]  passages: account#Loyalty points (2026-12-01), gift-cards#Validity (2026-12-01)…
      embed  [ok]
   chat  [ok]  model: qwen3:4b, wrote: 100 points are worth a 5 euro discount [1].
```

| Record | To answer |
|---|---|
| Each step, with its time and its state | Where did it fail, and where does the time go? |
| What the model received and wrote | Did it have the right fact? |
| What code changed or blocked after | Did the user see what the model wrote? |
| Versions: documents, prompt, model, code | What changed since yesterday? |
| Each action, with its result | What did it really do? |

The versions are the ones that people forget. On Friday, the question and the answer look perfect. The date of the document is what shows the fault.

## How to look for false answers

No method is enough alone:

- **Known questions, every day.** A few with a right answer that you know, asked to the real system. They would find Friday, if one of them is about returns.
- **A sample that a person reads.** Some at random, and some where the risk is higher.
- **[A model that reviews](a-model-as-a-judge.md)** all of them, and people for what it rejects. It compares the answer with its passage, so on Friday it would find nothing: the passage was false too.
- **What users do.** A complaint, the same question again, or a request for a person. Few people press a button to say that an answer is bad.

## From a fault to a check

```mermaid
flowchart LR
    T["Trace"] --> F["A fault<br/>that you found"]
    F --> C["A check in code<br/>or a new alarm"]
    F --> E["A new question<br/>in the test set"]
    C --> T
    E --> V["Evaluation, before<br/>the next change"]
```

An alarm that sounds when nothing is wrong is soon ignored. Prefer few alarms, about what the user notices, that somebody can act on [[2]](#references).

## What not to record

- **Passwords and keys:** never. Remove them before they are written.
- **Personal data:** only what you need to explain an answer. Hide the rest in one place, before it is saved, and not in each step.
- **Everything, for ever:** give each trace a date to be deleted.
- **In an outside service:** check first which data leaves your system.

A trace has more than the answer: it can hold a document that the user was not allowed to see. Give it at least the same protection as the documents.

**Try it:** in the [notebook of the lab](../../labs/find-the-fault/lab.ipynb), you look for the three faults in the five days. It does not need a model.

## Architecture decision: with what do you record?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **A file with one line for each answer** | One process, and a team that starts | You write the charts and the deletion | There are several services, or several people look |
| **An open standard for traces**, such as OpenTelemetry | Several services, and the company already has a tool to see traces | You prepare each service. The names of the fields for generative AI are still changing: keep them in one place of your code | You need to mark answers and compare versions |
| **A product for AI systems** | You want traces, marks, and tests in one place | Your texts go to it, and it is harder to leave | Your data may not leave, or you use only the traces |

**A starting point:** one line for each answer, from the first day, with the versions. The recorder of the lab has about 50 lines. You can change the tool later, and you cannot recover what you did not record.

**Signs in production:** somebody asks "why did it say that?", and nobody can answer in ten minutes.

## Ask your agent

```text
Read concepts/evaluation/observing-an-ai-system.md in github.com/ai-systems-atlas/ai-for-engineers.
In [folder], show me what is recorded for one answer. For each row of the table "What to record", say if it is there.
Add what is missing, without passwords or personal data, and tell me when each line is deleted.
Then write 5 known questions with their right answer, and a job that asks them each day and tells me which one changed.
```

**Check its work:** change one of your documents, in a test copy, to a false value, and run the job. If no question notices it, there is no known question about that document.

## Check that you understood

1. All the charts are green, and a customer says that the answer was false. What do you open first?
2. A judge reviews each answer against its passage. Which fault of the week does it not see?
3. You save each question and each answer, and nothing else. What can you not explain?

<details>
<summary><b>Answers</b></summary>

1. The trace of that answer: what the model received, and the version of the document.
2. The one of Friday. The answer says the same as the passage, and the passage is old.
3. The cause. You do not know if the search, the document, the prompt, or the model failed.

</details>

## References

1. OpenTelemetry, [Traces](https://opentelemetry.io/docs/concepts/signals/traces/). Defines traces and spans.
2. Ewaschuk, [Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/), in Site Reliability Engineering. Errors with a success response, and alarms that people can act on.

*The recommendations without a source are ours.*

---

**Level 1.** Previous: [A model that reviews another](a-model-as-a-judge.md)
