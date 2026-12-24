---
area: ai-evaluation
level: intermediate
last_reviewed: 2026-12-23
learn: "To turn a report into a test, and to see what a better total hides."
---

# Improving it with real use

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/circle-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/circle-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/circle-dark.svg">
  <img src="assets/circle-light.svg" width="100%" alt="A report becomes a cause, a test, and one change that is compared with the version of before.">
</picture>

**Before you start:** read [Test it with 25 questions](testing.md).

**In short:** the questions of real users are not the ones that you imagined. Save a trace of each answer, give people a button that says "this is wrong", and turn each report into a test. Then compare before and after each change, because a repair can break something else.

## The circle

1. **A person reports an answer.** The report saves the id of its trace, and a comment.
2. **You find the stage that failed,** with the trace: [find the stage](testing.md#find-the-stage).
3. **The question enters the tests,** with its right source, before you repair anything.
4. **You change one thing** and compare all the tests with the version of before.

## What a trace must have

You will need it days later, when the documents and the model are different:

| Save | To answer |
|------|-----------|
| What the user wrote, and the [completed question](conversation.md) | Did we search for what they asked? |
| The ids and scores of the chunks | Was the right one there? |
| The draft, and what the user saw | Did the model fail, or did a check reject a good answer? |
| The time, and the versions of the models, the prompt, and the index | What was different that day? |

The example saves all of them. The versions matter most when more than one person makes changes.

**A trace has personal data.** People write names, orders, and illnesses in a chat. Decide who can read the traces, and delete them on a date.

## The button "this is wrong"

```text
e820a146  2026-12-23 06:50  "I asked about my mug"
  asked:    And if it has my name on it?
  searched: And if the item has my name on it?
  found:    returns#Items we do not accept 0.611, orders#Wrong address 0.589, ...
  answer:   If the item has your name on it, we do not accept returns of it [1].
```

- **Ask for little.** One button, and an optional comment. A form with five fields receives no reports.
- **Save the id, not a copy.** The trace has the rest, and there is one place to delete.
- **A report is not a verdict.** Sometimes the answer is right, and the person does not like the policy. Someone has to look for the right source.
- **Silence is not success.** Most people leave without a report. Read also some answers that nobody reported.
- **Check who reports.** Accept reports only about the answers of that person. If not, the button is a way to test the ids of others.

The example has a small chat with this button: `python3 app.py`, in [example/](example/README.md).

## Compare before each change

A total hides what happened: "36 to 38" can be 4 repaired and 2 broken. So compare question by question. We changed the number of chunks from 3 to 1, to make the prompt shorter:

```text
answers   before: 36 of 43   now: 35 of 43
  repaired: 1
    Can support accept a return after 40 days? (staff)
  BROKEN: 2
    I was not home when the parcel came. What happens now? (customer)
    How long do I have to return something? > How do I get the money?
permissions   before: 43 of 43   now: 43 of 43
  repaired: 0
  BROKEN: 0
```

**Two results for each test:** if the answer is right, and if the model read only what that user may. A change that wins two answers and gives one private chunk to the model is not better.

**Give each test its own name.** The same question from a customer and from staff is two tests. Our first version saved them under the same text, so the second result covered the first one, and a leak to the customer would not have appeared.

`improve.py compare` ends with an error if something broke, so an automatic check can stop the change. Run it when you change the prompt, the model, k, the cut, or the documents.

**Is the difference more than chance?** Look only at the tests that changed. If the change did nothing, each of them is like a coin: repaired or broken. With 2 repaired and 0 broken, a coin does that 1 time in 4, so 20 and 22 of 25 prove little. With 5 and 0, it is 1 time in 32. If you are in doubt, add questions of that kind before you decide.

A model can write another answer for the same question. If a test changes from one run to the next, run it several times before you decide.

<!-- web: improving -->

**Try it:** in section 4 of [level-2-chat.ipynb](example/level-2-chat.ipynb), report an answer, find its stage, and see a change that breaks another question.

## The architecture of level 2

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/chat-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/chat-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/chat-dark.svg">
  <img src="assets/chat-light.svg" width="100%" alt="The chat of level 2. On each change of a document, a job extracts, cuts, embeds, and updates the database. On each question: the user writes in the chat, a model completes the question with the history, the search uses meaning and words, the answer model writes, and code checks. Traces and the button “this is wrong” feed the tests.">
</picture>

| Part | Why it is here |
|------|----------------|
| **A job for the documents**, with a report | They change without you, and an extraction that fails must be seen |
| **History, for each session** | People do not repeat the topic |
| **One database** for the chunks and the vectors | One transaction, and one backup |
| **Traces, and the button** | The real questions are not the ones that you imagined |
| **Tests before each change** | A new prompt can repair one question and break three |

**It has no permissions for each user.** Everyone who enters may read all its documents. Put it behind the login of your company, and index only what all of them may read.

## Architecture decision: how to learn from real use?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **A person reads traces** each week | Up to some hundreds of questions | It takes hours, and depends on that person | There are more traces than time |
| **Reports of users**, and tests | Any chat | Few people report, and mostly what annoys them | You need to find failures that nobody sees |
| **A model that evaluates a sample** | Thousands of questions | It has its own errors: compare it with people first | It does not agree with them |

**A starting point:** the button, 20 traces read each week, and the comparison before each change.

**Signs in production:** "not found" for a topic with many questions (a document is missing), or reports that repeat the same source.

## Go to level 3 when

- Not everyone may read the same documents.
- There are several sources, or several teams that own them.
- The collection has many similar documents, and the right chunk is found but too low.

## Ask your agent

```text
Read architectures/basic-rag/improving.md in github.com/ai-systems-atlas/ai-for-engineers.
A user reported this answer: [paste its trace, without personal data].
Follow "Find the stage" in testing.md, in the same folder. First, compare what the user wrote with what was searched. Tell me which stage failed, and which line of the trace shows it.
Write the test for this question. Do not repair anything yet.
```

**Check its work:** read the two questions of the trace yourself: if they ask different things, the answer is not what failed. If it proposes to change the prompt before it finds the stage, stop it.

## Check that you understood

1. A change goes from 36 to 38 of 43. Do you publish it?
2. Nobody has used the button in a month. Is the system right?
3. A report says that the answer is wrong, and the draft was right. Where do you look?

<details>
<summary><b>Answers</b></summary>

1. Look first at which ones changed. If it broke a question that many people ask, no.
2. You do not know. Read traces that nobody reported, and look at the rate of "not found".
3. In the check that rejected it. The trace has the draft and what the user saw.

</details>

---

**Level 2.** Previous: [Keyword and hybrid search](hybrid-search.md) · Next: [Permissions for each user](permissions.md), the start of level 3
