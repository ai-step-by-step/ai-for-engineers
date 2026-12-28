---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-27
learn: "To turn a complaint into a repair, and to change something without breaking the rest."
---

# How does it get better with use?

An assistant does not learn from its conversations. It gets better when a person sees a failure, finds the part that failed, and changes it. Follow one complaint from the first message to the decision to publish the repair.

<!-- web: using -->

## One complaint, thirteen changes

<!-- moves -->

The team repaired one question, with stricter instructions and three solved examples. Question by question, this is what else happened:

| What happened | Questions |
|---------------|----------:|
| Repaired | 1 |
| Broken: it was right, and now it is not | 4 |
| Wrong before, and now “not found”, or stopped by code | 8 |

- **The four that broke are clear rules**, such as if you can restart a service at midnight. They tell you what to repair in the new instructions.
- **The eight that stopped are not in the total.** One of them told an engineer to go back to the version before, when the handbook says the opposite.
- **Nobody would report that one.** It sounds right. So silence is not success: read some answers that nobody reported, and begin with commands, money, and dates.

<!-- code: compare-code.json -->

The end of this script compares two versions, question by question.

- **`compare` gives lists, and not totals.** You can open each question.
- **It needs the same questions in both versions,** and the saved answers of the old one.
- **Change it:** compare `exit`, the instructions of this story, with `quote`, the ones that ask to copy a sentence first. Which right answers does the quote cost?

<!-- end of code -->

To take another complaint and find where it failed, open [real-use.ipynb](example/real-use.ipynb).

## The way of a complaint

1. **It arrives.** One button, and a comment if they want. It is a report and not a verdict: sometimes the answer is right, and the person does not like the rule. Somebody opens the document.
2. **You find the stage that failed**, with what you saved. The order is in [Testing](testing.md#find-the-stage-that-failed).
3. **The question enters the tests**, with its right section, before you repair anything.
4. **You change one thing**, and compare the two lists: repaired and broken.

For the second step you need this, days later, when the documents and the model are already different:

| Save | To know |
|------|---------|
| What the person wrote, and what was searched | If the question changed on the way |
| The number and the place of each chunk | If the right text arrived |
| The draft, and what the person saw | If the model failed, or a check stopped a good answer |
| The versions of the model, the prompt, and the index | What was different that day |

**It has personal data.** People write names and problems in a chat. Decide who may read it, delete it on a date, and save the number of a piece and not a copy.

<details>
<summary><b>Is the difference more than luck?</b></summary>

Look only at the questions that changed. If the change did nothing, each one is like a coin: repaired or broken. With 2 repaired and 0 broken, a coin does it 1 time in 4, so 20 and 22 of 25 prove little. With 5 and 0, it is 1 time in 32. If you doubt, add questions of that kind before you decide.

</details>

<details>
<summary><b>How to find failures: people, a button, or a model</b></summary>

| You choose | When | Change it when |
|------------|------|----------------|
| **A person reads 20 answers** each week | Some hundreds of questions | There are more answers than time |
| **The button**, and the tests | Any chat | You need the failures that nobody sees |
| **A model that reads a sample** | Thousands of questions | It does not agree with people. Compare it first |

Start with the first two, and compare before each change.

</details>

## Decide for a gym

A chain of gyms has an assistant with 900 questions each week. In a month, 6 people pressed “this is wrong”. The director is happy: “99.8% of the answers are good”. There is money for one thing: a person who reads for two hours each week, or a model that gives a mark to each answer.

<details>
<summary><b>What we would answer</b></summary>

First, 6 reports of about 3,600 questions do not say that 99.8% are good. They say that few people press the button.

Then, the person, for now. In two hours they can read 40 or 50 answers: some reported, some at random, and the ones about prices and cancellations. After a month you know which failures exist, and you have questions for the tests.

The model that gives marks is a good second step. You will need those answers read by a person to know if you can believe its marks. If a wrong answer can hurt somebody, for example about an injury, a rule in code that sends those questions to a person is better than both.

</details>

*Measured with our [example](example/testing.py), with 26 questions and one small model. The complaints of the practice are a story, and the answers are real. The recommendations without a source are ours.*
