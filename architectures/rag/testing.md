---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-27
learn: "To test the search and the answers apart, and to know what a passing test does not say."
---

# How do I prove that it works?

Somebody changed the instructions of an assistant, and now you must say if it is better. There are 26 questions, and three tests that look at the same answers: did the text arrive, does a program find the expected words, and what does a person say after reading?

Look for the rows where they do not agree.

<!-- web: tests -->

## What one number would have hidden

<!-- moves -->

| What we counted | Before | Now |
|-----------------|-------:|----:|
| The search brought all that the answer needs | 25 of 26 | 25 |
| Right | 15 | 12 |
| Wrong | 11 | 2 |
| “Not found” | 0 | 11 |
| Stopped by code | 0 | 1 |
| A program that looks for words says “right” | 20 | 11 |

- **Before the change, the program accepted five wrong answers.** Three say “Yes”, and then explain why not. They have all the expected words.
- **With the new instructions, it also rejected a right one**, because it used other words than the ones that we wrote.
- **“12 right and not 15” says that the change is bad.** The wrong ones went from 11 to 2. With both numbers, it is a decision about what an error costs.
- **A better search would not help here.** Of the 11 “not found”, the model had the text in front in all of them.

- **Compare question by question.** Three fewer can be three lost, or eight lost and five repaired. And with 26 questions, one or two of difference can be luck.

The line about the search is the reason to test two things and not one. A wrong answer has at least two possible causes: the text did not arrive, or it arrived and the model used it badly. And there is a third count that must be 0: how many times the model read something that this person may not. See [Permissions](permissions.md).

## Find the stage that failed

Take one bad answer. Ask in this order, and stop at the first “no”:

1. **Was the question understood?** In a chat, compare what the person wrote with what was [searched](conversation.md).
2. **Do the documents have the answer?** If not, “not found” is right.
3. **Is each fact complete in a piece?** If not, look at the [extraction](extraction.md) and at the [cut](chunks.md).
4. **Did that piece arrive?** If not, look at its place in the whole list. Number 5 is a question of order, and number 80 is a question of the [model](embeddings.md) or of the [search](search.md).
5. **Did the answer use it well?** If not, look at the [instructions](answers.md) or at the model.
6. **Did a check stop a good answer?** Then repair the check.

You can do it only if you saved what the model read.

<!-- code: testing-code.json -->

Five ways to look at the same answers.

- **`found` tests the search alone:** each sentence that the answer needs is in the text that the model received.
- **`with_words` is the cheap test.** We wrote the words before the model answered.
- **`compare` goes question by question,** because a total hides what broke.
- **Change it:** make the words of one question stricter in `answers.py`. Does the program agree more with our reading?

<!-- end of code -->

In [testing.ipynb](example/testing.ipynb) you can find the stage of each failure.

## Write the questions first

A test question has what a person asks, and what must be true in the answer. This is a format to follow:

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

Start with 25. Take them from real people if you can: the ones that you write use the words of the document, and they are easier. **Keep some apart**, and use them only at the end. If you repair the instructions while you look at the questions, they stop being a test.

<details>
<summary><b>Who judges the answers: code, a model, or a person</b></summary>

| Way | Use it when | It fails when |
|-----|-------------|---------------|
| **Words and numbers in code** | Dates, amounts, names | The answer has the word and says the opposite |
| **A model as a judge** [[1]](#references) | Long answers, and many | You did not compare it with people first |
| **A person** | To set the standard, and to find new failures | You need it for each change |

Use code for each change, and read 20 answers before each release, also some that pass.

</details>

<details>
<summary><b>Is the prototype ready?</b></summary>

- You know in how many questions the right text arrives, and which ones fail.
- You count right, wrong, and “not found” apart.
- Someone who knows the subject read the answers, also the ones that passed.
- Everybody in the test may read all the documents.

Then the idea works with your documents. Go on to the chat when other people will use it, or when the documents change.

</details>

## Decide for a town hall

A town hall has an assistant for its citizens. The team shows you this, before and after they changed the model of embeddings:

| 40 questions | Before | After |
|--------------|-------:|------:|
| The text arrived | 38 | 39 |
| Right, read by a person | 24 | 26 |
| Wrong | 9 | 9 |
| “Not found” | 7 | 5 |

They want to publish it, and to use the next month to compare more models of embeddings. Do you agree?

<details>
<summary><b>What we would answer</b></summary>

With publishing it, perhaps. Ask first for the list of the questions that changed. Two more can be two repaired, or six repaired and four broken, and a difference of two can also be luck.

With the plan for the month, no. The text already arrives in 39 of 40. At least 13 of the 14 questions without a right answer had the text in front, so the work is in the instructions, in the checks, or in the model that writes. Begin with the nine wrong ones: a citizen follows them.

This table is invented, to practice.

</details>

## References

1. Zheng et al., [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685).

*Measured with our [example](example/testing.py). We wrote the questions and read the answers, so our reading is an opinion that you can check. The recommendations without a source are ours.*
