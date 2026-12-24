---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-24
learn: "To test the search and the answers apart, and to know what a passing test does not say."
---

# How do I prove that it works?

Your agent writes the code. You decide what to build, why, and whether it is right.

<!-- web: tests -->

## Test two things, and not one

A wrong answer has at least two possible causes: the text did not arrive, or it arrived and the model used it badly. One number for the whole system mixes them.

| Test | The question | It needs |
|------|--------------|----------|
| **The search** | Is the right text in the first three? | No model that writes. It is fast, and it always gives the same result |
| **The answer** | Is it right, wrong, or “not found”? | The model, and somebody who reads |
| **The permission** | Did the model read something that this person may not? | It must be 0, also when the answer is right. See [Permissions](permissions.md) |

## What we measured

The same 26 questions, with two prompts of the page about [answers](answers.md):

| What we counted | Before | Now |
|-----------------|-------:|----:|
| The search brought all that the answer needs | 25 of 26 | 25 |
| Right | 15 | 12 |
| Wrong | 11 | 2 |
| “Not found” | 0 | 11 |
| Stopped by code | 0 | 1 |
| A program that looks for words says “right” | 20 | 11 |

- **One number would say that the change is bad.** With three, it is a decision about what an error costs.
- **In only one of the 11, the text that it needed was missing.** A better search could help that one. In the other ten, the model had the text.
- **The program accepted five wrong answers.** One says “Yes”, and then explains why not. It has all the expected words.
- **It also rejected a right one,** because it used other words than the ones that we wrote.

**Try it:** in [testing.ipynb](example/testing.ipynb), find the stage of each failure, and read the answers that the program accepts by mistake.

<!-- code: testing-code.json -->

Five ways to look at the same answers.

- **`found` tests the search alone:** each sentence that the answer needs is in the text that the model received.
- **`with_words` is the cheap test.** We wrote the words before the model answered.
- **`compare` goes question by question,** because a total hides what broke.
- **Change it:** make the words of one question stricter in `answers.py`. Does the program agree more with our reading?

<!-- end of code -->

## Build the questions

```json
{
  "question": "The last release deleted data and now it fails. Do I go back?",
  "person": "engineering",
  "kind": "a rule with an exception",
  "needs": ["If the release had a migration that deleted or changed data, do not use it"],
  "words": ["do not", "flag"]
}
```

| Kind | It tests |
|------|----------|
| **With an answer**, in the words of a person | The search and the answer |
| **Without an answer**, near something that is there | That it does not invent |
| **About now**: “is it down?” | That it uses a tool, or says that a document cannot know it. See [Search](search.md) |
| **Private** for the person who asks | That nothing leaks, not even that the document exists |
| **A rule and a case**, or two texts | More than copying |

Start with 25. Take them from real people if you can: the ones that you write use the words of the document, and they are easier. **Keep some apart**, and use them only at the end. If you repair the prompt while you look at the questions, they stop being a test.

## Find the stage that failed

Do it in order, and stop at the first “no”:

1. **Was the question understood?** In a chat, compare what the person wrote with what was [searched](conversation.md).
2. **Do the documents have the answer?** If not, “not found” is right.
3. **Is each fact complete in a chunk?** If not, look at the [extraction](extraction.md) and at the [cut](chunks.md).
4. **Did that chunk arrive?** If not, look at its place in the whole list. Number 5 is a question of order, and number 80 is a question of the [model](embeddings.md) or of the [search](search.md).
5. **Did the answer use it well?** If not, look at the [prompt](answers.md) or at the model.
6. **Did a check stop a good answer?** Then repair the check.

You can do it only if you saved what the model read.

## Who judges the answers

| Way | Use it when | It fails when |
|-----|-------------|---------------|
| **Words and numbers in code** | Dates, amounts, names | The answer has the word and says the opposite |
| **A model as a judge** [[1]](#references) | Long answers, and many | You did not compare it with people first |
| **A person** | To set the standard, and to find new failures | You need it for each change |

Use code for each change, and read 20 answers before each release, also some that pass.

## Is the prototype ready?

- You know in how many questions the right text arrives, and which ones fail.
- You count right, wrong, and “not found” apart.
- Someone who knows the subject read the answers, also the ones that passed.
- Everybody in the test may read all the documents.

Then the idea works with your documents. Go on to the chat when other people will use it, or when the documents change.

## Check that you understood

Decide, and say why, before you open the answers.

1. The right text arrives in 96% of the questions, and 70% of the answers are right. Your agent wants another model of embeddings. Do you approve it?
2. A change goes from 20 to 22 right answers of 25. Is it better?
3. All the tests pass. What do they not tell you?

<details>
<summary><b>Answers</b></summary>

1. No. The search already brings the text. The failure is in the prompt, the checks, or the model that answers.
2. You do not know yet. Look at which ones changed: four repaired and two broken is also 22. A small difference can be chance.
3. What people ask that you did not imagine, and if an accepted answer is really true.

</details>

## Your mission: direct your agent

| Instead of | A person who directs says |
|------------|---------------------------|
| “Write tests” | “Write 25 questions in the words of a user, five without an answer and two about the present. I approve them before you use them” |
| “What is the accuracy?” | “Give me right, wrong, and not found apart, and how many times the text arrived” |
| “Repair the failures” | “Put each failure in its stage first. Then we change one thing” |

**You finish when** you can say how many answers fail in each stage, which questions you kept apart, and which accepted answers you have read.

## References

1. Zheng et al., [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685).

*Measured with our [example](example/testing.py). We wrote the questions and read the answers, so our reading is an opinion that you can check. The recommendations without a source are ours.*
