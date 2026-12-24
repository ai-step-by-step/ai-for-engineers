---
area: evaluation
level: intermediate
last_reviewed: 2026-12-22
---

# Evaluating a RAG system

![Animated diagram. Test questions are written first: with an answer, without an answer, and restricted. The search is tested alone and finds 17 of 17 passages. The answers are tested next and 12 of 17 pass, because some contain only a citation. After the fixes, 17 of 17 pass. Twelve new questions pass too, but reading them shows one misleading answer.](assets/evaluating.svg)

*The numbers come from the [basic RAG example](../architectures/basic-rag/example/README.md), with its first model. [View without animation](assets/evaluating-static.svg).*

**In short:** write questions with the answers you expect, test the search and the answer separately, and read what fails. A score tells you that something changed; reading tells you what.

**Use this when** a system answers from documents and you need to know if a change made it better or worse.

## What to get right

- **Questions before code.** Include some without an answer and some the user should not get answered.
- **Two tests:** the search and the answer [[2]](#references). If the passage was not found, changing the prompt will not supply it.
- **Read the failures.** The cause is often not the one you expected.
- **Keep some questions apart.** The ones you used to fix the system no longer show how it does with new ones.

## When a test set is not enough

| Situation | Add |
|-----------|-----|
| Real users ask things you did not imagine | A regular review of real traces |
| An error has serious consequences | A person who reviews the answer before it is used |
| Someone may try to deceive the system | [Attacks as tests](../architectures/tool-agent/prompt-injection.md) |

## Go deeper

<details>
<summary><b>What happened in the example</b></summary>

The same 17 questions with an answer, before and after the fixes, with two models:

| Test | First model: before | After | Second model: before | After |
|------|---|---|---|---|
| The search found the right passage | 17 | 17 | 17 | 17 |
| The answer had the right fact and source | 12 | 17 | 15 | 16 |

The search was fine, so the fault was in the answer. Each model failed in its own way:

- **The first one wrote only `[1]`** in four answers. The code checked that the citation was real, but not that there was an answer next to it.
- **The second one contradicted itself:** "Yes, you pay for shipping... Therefore, shipping is free". That answer **passed**, because it had the right fact and a real source. The question now also has a list of what the answer must not say.

The fixes were a clearer instruction, "write one or two full sentences", and a check in code that rejects an answer with no words.

**Why we changed the model:** the first one, `qwen3:4b`, reasons before it answers. The second one, `qwen3:4b-instruct`, answers directly, about 5 times faster on our computer. It lost one question: the documents list the countries where the store delivers, and it does not conclude that Germany is not one of them. A change of model is a change like any other: run every question again.

Then 12 new questions passed too, with both models. Reading them showed a problem that the checks missed:

> **Customer:** What is the longest return period an agent can approve?
>
> **System:** The longest return period an agent can approve is 30 days [1].

The real limit is in a staff document, so the system was right not to reveal it. But it presented the public limit as if it answered the question. The check only looked for a leak, and there was none.

**With another project,** an agent followed our guide for the documents of a library, with the second model. The search found the passage for the 9 new questions that needed one, and nothing restricted was shown. Only 7 of the 12 answers were fully right, and the automatic check had accepted 10. It changed numbers while copying ("11:0"), it said "I could not find this" with the right passage in front, and it gave a rule without applying it to the case. The example now rejects a number that its source does not have.

**Each rule has a price.** Later we made that check stricter: a number that only the user wrote is not a proof. It stops "you have 90 days" when only the question says 90. It also rejects one right answer, so with it the second model has 15 of 17, and not 16.

These are small sets, run with small models on one computer. They show how to work, not how good RAG is in general. You can repeat the main steps in the [notebook](../architectures/basic-rag/example/level-1-prototype.ipynb).

</details>

<details>
<summary><b>What each question needs</b></summary>

```json
{
  "question": "I opened the box. Can I still send it back?",
  "user": "customer",
  "kind": "answerable",
  "source": "returns#Opened items",
  "facts": ["14 days"]
}
```

| Field | Why |
|-------|-----|
| `question` | In the words of a user, not in the words of the document |
| `user` | The same question can have a different answer for staff |
| `kind` | With an answer, without one, or restricted |
| `source` | Tests the search without a language model |
| `facts` | What a correct answer must contain |
| `never`, optional | What it must not say, such as "you pay for shipping" when it is free |

</details>

<details>
<summary><b>Ways to check an answer</b></summary>

| Method | Good for | Watch for |
|--------|----------|-----------|
| **Key facts**, compared in code | Numbers, dates, names | It rejects correct answers with other words. In the example, "next business day" failed because the test expected "1 business day". It can also pass an answer that contradicts itself. A fact that is already in the question proves nothing |
| **Another model as a judge** | Open answers | It has known biases, such as preferring longer answers [[1]](#references). Compare it with human judgment first: see [A model as a judge](../architectures/model-judge/README.md) |
| **A person** | Setting the standard and finding new failures | It is slow, so use it on samples |

If a check rejects a good answer, correct the check. Read the answer first, so that you do not lower the standard just to pass.

</details>

<details>
<summary><b>From a failure to its fix</b></summary>

```mermaid
flowchart TD
    F["Wrong answer"] --> P{"Was the right passage<br/>among the results?"}
    P -->|No| R["Fix the search:<br/>ingestion, chunking, method"]
    P -->|Yes| W{"Would a person understand<br/>the passage alone?"}
    W -->|No| D
    W -->|Yes| S{"Does the answer<br/>follow the passage?"}
    S -->|No| G["Fix the answer:<br/>instructions, checks, model"]
    S -->|Yes| D["Correct the document<br/>or the test"]
    R --> M["Measure everything again"]
    G --> M
    D --> M
```

Measure all the questions after each change, because a fix for one can break another.

</details>

<details>
<summary><b>Questions for your design, or for your agent</b></summary>

Answer these, or give them to your coding agent along with your project:

1. Who wrote the expected answers, and does that person know the subject?
2. Which questions have you not used to improve the system?
3. For the last wrong answer, did the search or the answer fail?
4. What result is good enough to launch, and who decided it?
5. What would a passing test not tell you?

</details>

**Keep reading:** [Basic RAG](../architectures/basic-rag/README.md) · [Prompting, RAG, or fine-tuning](../decisions/prompting-rag-or-fine-tuning.md) · [Prompt injection](../architectures/tool-agent/prompt-injection.md)

## References

1. Zheng et al., [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685). Describes position, verbosity, and self-enhancement biases, and also reports high agreement with people for strong models.
2. Es et al., [Ragas: Automated Evaluation of Retrieval Augmented Generation](https://arxiv.org/abs/2309.15217). Measures for retrieval and generation.
