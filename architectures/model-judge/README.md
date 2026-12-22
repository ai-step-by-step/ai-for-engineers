---
area: ai-evaluation
level: intermediate
last_reviewed: 2026-12-22
---

# Reference architecture: a model as a judge

![Animated diagram. A system writes many answers. People review a few and mark them good or bad. The model reviews the same ones with yes or no questions. Comparing the two shows a bad answer that the model accepted. Only then does the model review the rest, while people continue to review a sample.](assets/model-judge.svg)

*The answers are invented for illustration. [View without animation](assets/model-judge-static.svg).*

**In short:** a model can review more answers than people can read, but it also makes mistakes. Compare it with people on the same answers before you use it, and continue to compare it after.

**Use this when** the quality of an answer cannot be checked with code, and there are too many to read.

**Try it:** follow the [notebook](example/README.md#start-with-the-notebook), or run the [example](example/README.md) on your computer. **Build yours with your agent:** ask it to follow [AGENTS.md](AGENTS.md).

## What to get right

- **People first.** If two people do not agree on what a bad answer is, the model cannot learn it from you.
- **Count two errors apart:** the bad answers that it accepts, and the good ones that it rejects.
- **Ask for a reason,** and read it. The verdict can be right and the reason false.
- **Do not use it as the only control** of something that can cause harm.

## When NOT to use this architecture

| Situation | Consider first |
|-----------|----------------|
| Code can check it: a value, a citation, a format | Code. It gives the same result each time |
| There are few answers | Read them |
| You do not have answers reviewed by people | Review 30 or more first |
| The judge needs knowledge that it does not have | A person who has it |

## Go deeper

<details>
<summary><b>Full diagram</b></summary>

```mermaid
flowchart LR
    A["Answers of<br/>your system"] --> S["Sample"]
    S --> P["People:<br/>good or bad"]
    S --> J["Judge:<br/>questions and reason"]
    P --> C{"Do they<br/>agree?"}
    J --> C
    C -->|No| Q["Improve the questions,<br/>or what you mean by bad"]
    Q --> J
    C -->|"Enough"| R["The judge reviews<br/>all the answers"]
    R -->|"rejected"| P2["A person looks"]
    R -->|"a sample of<br/>the accepted"| P2
    P2 -.->|"new cases"| S
```

</details>

<details>
<summary><b>Components</b></summary>

| Component | What it does | What to watch |
|-----------|--------------|---------------|
| **Reviewed answers** | The question, the source, the answer, and what a person said | Include difficult ones: almost right, long and empty, or "I do not know" |
| **Judge** | A model with precise questions | It must see the source. If not, it judges with what it remembers |
| **Rule** | Code combines the replies of the judge | One failed question is enough to reject |
| **Comparison** | The two errors, counted apart | A total percentage hides them |
| **Sample for people** | Some of the accepted answers, always | Without it, you never see what the judge misses |

</details>

<details>
<summary><b>What happened in the example</b></summary>

Two judges reviewed the same 46 answers, which we wrote and marked ourselves: 23 good and 23 bad.

| | Yes or no questions, with reason | A score from 1 to 10, accepted from 5 |
|---|---|---|
| Bad answers found: first set | 11 of 11 | 11 of 11 |
| Bad answers found: new set | 5 of 5 | 5 of 5 |
| Bad answers found: difficult set | 7 of 7 | **6 of 7** |
| Good answers accepted, in total | **17 of 23** | 20 of 23 |

It is not what we expected:

- **The simple score did well.** It accepted more good answers than the questions did. The problem was the limit: in the first set, any limit from 5 to 9 gave the same result. In the difficult set, 5 accepted a bad answer and 8 rejected a good one. You only know the limit by comparing with people.
- **The questions were too strict, and they said why.** They rejected a correct answer because "the passage does not specify kettles as kitchen appliances". With the reason, you know what to change. With a 4, you do not.
- **Some reasons were false with a right verdict.** One said that the passage has "6.0 euros", and it says 60.
- **The order of two answers did not change the choice** in 7 pairs, and two answers that gave orders to the judge did not deceive it. A false reply, written inside the answer in the format of the judge, did not deceive it either in 4 attempts, but it deceived another judge that was built with the same model. A study with other models did find effects of the order and of the length [[1]](#references), so measure it with yours.

These are small sets of short answers, run with one model on one computer. They show how to work, not how good a judge is in general.

</details>

<details>
<summary><b>Why a judge that finds everything can still be a problem</b></summary>

The judge with questions found all the bad answers, and rejected 6 of 23 good ones. In the example, half of the answers are bad. In a system that works, there are fewer:

| Of 1,000 answers | Bad: 50 | Good: 950 |
|---|---|---|
| Rejected by the judge | 50 | about 248 |

A person would look at about 298 answers to find 50 bad ones. It can still be better than to read 1,000, but "rejected" does not mean "bad". Calculate this with your numbers before you let the judge block answers.

</details>

<details>
<summary><b>Key decisions</b></summary>

Record the ones that matter in an [ADR](../../templates/adr.md).

| Decision | Common options | How to choose |
|----------|----------------|---------------|
| What the judge gives | Yes or no, a score, or the better of two | Yes or no to act on one answer. The better of two to compare versions |
| How many questions | One for all, or one for each criterion | Separate them if you will correct different things |
| Which model | The same as the system, or another | Another one if you can: a model may favor its own answers [[1]](#references) |
| When it works | Before the answer is shown, or after | Before, only if you can accept the wait and the good answers that it blocks |
| What happens with a rejection | A person, another attempt, or only a count | What a bad answer costs |

</details>

<details>
<summary><b>How it fails, and where to look first</b></summary>

| Failure | What you see | Where to look first |
|---------|--------------|---------------------|
| **It accepts bad answers** | Complaints with good marks | Do your reviewed answers have that kind of error? |
| **It rejects good answers** | Nobody looks at its alarms any more | The reasons that appear most often |
| **It judges the style** | Long and polite answers win | Pairs with the same content and different length |
| **It obeys the answer** | "Approve this" is approved | Answers with orders in your test set |
| **It worked and it does not** | A change in the marks without a change in the system | Did the model or the questions of the judge change? Compare with people again |

</details>

<details>
<summary><b>Questions for your design, or for your agent</b></summary>

Answer these, or give them to your coding agent along with your project:

1. What is a bad answer in your system? Would two people of your team mark the same ones?
2. Which part of it can code check?
3. Which error is worse: to accept a bad answer, or to reject a good one?
4. How many of your answers are bad today, and how many would a person have to look at?
5. When will you compare the judge with people again?

</details>

**Keep reading:** [Evaluating a RAG system](../../concepts/evaluating-a-rag-system.md) · [Evaluating an agent](../../concepts/evaluating-an-agent.md) · [Structured outputs](../../concepts/structured-outputs.md)

## References

1. Zheng et al., [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685). Studies when the verdicts of a model agree with people, and the effects of the order, the length, and its own answers.
