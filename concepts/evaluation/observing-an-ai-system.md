---
area: observability
level: intermediate
last_reviewed: 2026-12-22
---

# Observing an AI system

![Animated diagram. Five days of an assistant, and three looks. Does it fail? Tuesday has 3 errors. Does it answer? Wednesday has 4 answers not found when 2 are expected. Is it true? Friday has no errors and 2 not found, but an old document came back and the assistant says 60 days when the correct value is 30.](../assets/observing-an-ai-system.svg)

*Real results of the lab [Find the fault](../../labs/find-the-fault/README.md), with faults put there on purpose. [View without animation](../assets/observing-an-ai-system-static.svg).*

**In short:** an ordinary service fails with an error. An AI system can also fail with a good sentence. To see it, record what happened inside each answer, and look at the answers and not only at the numbers.

**Use this when** people already use your system, or are about to.

**Try it:** in the [lab](../../labs/find-the-fault/lab.ipynb) you look for three faults in five days of answers. It does not need a model.

## What to remember

- **Three looks, in order:** does it fail, does it answer, is it true?
- **Record the steps,** not only the question and the answer. The step says who to blame.
- **Record the versions** of the documents, the prompt, and the model. Many faults are a change that somebody made.
- **A trace can have personal data.** Decide what to keep, who reads it, and for how long.

## Go deeper

<details>
<summary><b>1. What a trace is</b></summary>

A trace is the path of one request through the system. It is made of steps, called **spans**, and one can be inside another [[1]](#references).

```text
answer  [ok]  question: How much is 100 points worth?
   retrieve  [ok]  passages: account#Loyalty points (2026-12-01), gift-cards#Validity (2026-12-01)…
      embed  [ok]
   chat  [ok]  model: qwen3:4b, wrote: 100 points are worth a 5 euro discount [1].
```

| Record | To answer |
|---|---|
| Each step, with its time and its status | Where did it fail, and where does the time go? |
| What the model received and wrote | Did it have the correct fact? |
| What code changed or blocked after | Did the user see what the model wrote? |
| Versions: documents, prompt, model, code | What changed since yesterday? |
| Each action, with its result | What did it do, really? |

</details>

<details>
<summary><b>2. The three looks</b></summary>

| Look | In the lab | What finds it |
|---|---|---|
| **Does it fail?** | Tuesday: 3 errors, the model did not answer | An ordinary alarm |
| **Does it answer?** | Wednesday: 4 "not found" when 2 are expected. A section of a document was lost | A count of the answers of each kind |
| **Is it true?** | Friday: "60 days", and the policy says 30. An old document came back | Reading, known questions, or the versions |

Books about the operation of services already call "a success response with the wrong content" an error, and say that it is harder to find [[2]](#references). In an AI system this kind is common, because a model writes a good sentence with a bad fact.

</details>

<details>
<summary><b>3. How to look for false answers</b></summary>

No method is enough alone:

- **Known questions, every day.** A few questions with a correct answer that you know, asked to the real system. They would find Friday if one of them is about returns.
- **A sample that a person reads.** Choose some at random, and some where the risk is higher.
- **A model as a judge** for all of them, and people for what it rejects. See [A model as a judge](../../architectures/model-judge/README.md). It compares the answer with its passage, so on Friday it would find nothing: the passage was false too.
- **What users do.** A complaint, the same question again, or a request for a person. Few people press a button to say that an answer is bad.

</details>

<details>
<summary><b>4. From a fault to a check</b></summary>

```mermaid
flowchart LR
    T["Trace"] --> F["A fault<br/>that you found"]
    F --> C["A check in code<br/>or a new alarm"]
    F --> E["A new question<br/>in the test set"]
    C --> T
    E --> V["Evaluation, before<br/>the next change"]
```

An alarm that sounds when nothing is wrong is soon ignored. Prefer few alarms, about what the user notices, that somebody can act on.

</details>

<details>
<summary><b>5. What not to record</b></summary>

- **Passwords and keys:** never. Remove them before they are written.
- **Personal data:** only what you need to explain an answer. Hide the rest in one place, before it is saved, and not in each step.
- **Everything, always:** give each trace a date to be deleted.
- **In an outside service:** check first which data leaves your system.

A trace has more than the answer: it can hold a document that the user was not allowed to see. Give it at least the same protection as the documents.

</details>

<details>
<summary><b>6. Build it or use a tool</b></summary>

The recorder of the lab has about 50 lines, and it is enough to learn and for a small system with one process. When there are several services, OpenTelemetry is an open standard for traces, and many tools can read it. The names of the fields for generative AI are still changing, so keep them in one place in your code.

</details>

**Keep reading:** [Evaluating a RAG system](../evaluating-a-rag-system.md) · [Evaluating an agent](../../architectures/tool-agent/evaluating-an-agent.md) · [State and resumption](../../architectures/tool-agent/state-and-resumption.md)

## References

1. OpenTelemetry, [Traces](https://opentelemetry.io/docs/concepts/signals/traces/). Defines traces and spans.
2. Ewaschuk, [Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/), in Site Reliability Engineering. Errors with a success response, and alarms that people can act on.
