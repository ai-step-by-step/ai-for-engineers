---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-24
learn: "To turn a complaint into a repair, and to change something without breaking the rest."
---

# How does it get better with use?

Your agent writes the code. You decide what to build, why, and whether it is right.

<!-- web: using -->

## It does not get better alone

A RAG does not learn from its conversations. It gets better when a person sees a failure, finds the part that failed, and changes it. The circle has four steps:

1. **A failure arrives:** somebody presses “this is wrong”, or you find it when you read.
2. **You find the stage**, with what you saved of that answer. The order is in [Testing](testing.md#find-the-stage-that-failed).
3. **The question enters the tests** with its right section, before you repair anything.
4. **You change one thing, and compare** question by question.

## What we measured

We changed one thing in our example: a stricter prompt. The total went from 15 right answers to 12, of 26. Question by question, it says more:

| What happened | Questions |
|---------------|----------:|
| Repaired | 1 |
| Broken: it was right, and now it is not | 4 |
| Wrong before, and now “not found” | 8 |

- **The four that broke are clear rules,** such as if you can restart a service at midnight. They tell you what to repair in the new prompt.
- **The eight that stopped are not in the total.** One of them told an engineer to go back to the version before, when the handbook says the opposite.
- **Nobody would report that one.** It sounds right.

**Try it:** in [real-use.ipynb](example/real-use.ipynb), take a complaint, find its stage, and compare two versions.

<!-- code: compare-code.json -->

The end of this script compares two versions, question by question.

- **`compare` gives lists, and not totals.** You can open each question.
- **It needs the same questions in both versions,** and the saved answers of the old one.
- **Change it:** compare `exit` with `quote`. Which right answers does the quote cost?

<!-- end of code -->

## What to save of each answer

You will need it days later, when the documents and the model are different:

| Save | To know |
|------|---------|
| What the person wrote, and what was searched | If the question changed on the way |
| The number and the place of each chunk | If the right text arrived |
| The draft, and what the person saw | If the model failed, or a check stopped a good answer |
| The versions of the model, the prompt, and the index | What was different that day |

**It has personal data.** People write names and problems in a chat. Decide who may read it, delete it on a date, and save the number of a chunk and not a copy.

## The button “this is wrong”

- **Ask for little:** one button, and a comment if they want.
- **A report is not a verdict.** Sometimes the answer is right, and the person does not like the rule. Somebody opens the document.
- **Silence is not success.** Read some answers that nobody reported. Begin with commands, money, and dates.

## Is the difference more than chance?

Look only at the questions that changed. If the change did nothing, each one is like a coin: repaired or broken. With 2 repaired and 0 broken, a coin does it 1 time in 4, so 20 and 22 of 25 prove little. With 5 and 0, it is 1 time in 32. If you doubt, add questions of that kind before you decide.

## How to learn from use

| You choose | When | Change it when |
|------------|------|----------------|
| **A person reads 20 answers** each week | Some hundreds of questions | There are more answers than time |
| **The button**, and the tests | Any chat | You need the failures that nobody sees |
| **A model that reads a sample** | Thousands of questions | It does not agree with people. Compare it first |

Start with the first two, and compare before each change.

## Check that you understood

Decide, and say why, before you open the answers.

1. Your agent repairs a reported question by changing the prompt, and shows that now it is right. What is missing?
2. A report says that the answer is wrong. You have the question and the answer. What can you not know?
3. There are no complaints in a month. What do you do?

<details>
<summary><b>Answers</b></summary>

1. The other questions. A change of the prompt touches all of them.
2. If the right text arrived. Without it, you do not know if the search or the model failed.
3. Read 20 answers. Few people report, and a wrong answer that sounds right gets no complaint.

</details>

## Your mission: direct your agent

| Instead of | A person who directs says |
|------------|---------------------------|
| “Improve the prompt” | “Take these three failures. Tell me the stage of each one, and do not change anything yet” |
| “Is it better?” | “Show me the list of repaired and broken, and open the broken ones” |
| “Save the logs” | “For each answer, save what was searched, the chunks, the draft, and the versions. Delete it after 30 days” |

**You finish when** a complaint of last week can be explained today, and each change shows what it breaks before it goes out.

*Measured with our [example](example/testing.py), with 26 questions and one small model. The complaints of the practice are a story, and the answers are real. The recommendations without a source are ours.*
