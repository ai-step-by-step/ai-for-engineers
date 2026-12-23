---
area: evaluation
level: intermediate
last_reviewed: 2026-12-23
---

# Test it with 25 questions

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/evaluating-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/evaluating-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/evaluating-dark.svg">
  <img src="assets/evaluating-light.svg" width="100%" alt="From a wrong answer to its repair. Was the right chunk among the results? If not, repair the cut or the search. If yes, does the answer follow it? If not, repair the prompt, the checks, or the model. If yes, repair the document or the test. Then run all the questions again.">
</picture>

**Before you start:** read the pages before this one, or at least [How RAG works](README.md).

**In short:** measure the search and the answer apart, with fixed questions that have a known source. When an answer is wrong, find the stage before you change anything. Then change one thing, and run all the questions again.

## Build the test set

Each question needs more than an expected answer:

```json
{
  "question": "I opened the box. Can I still send it back?",
  "user": "customer",
  "kind": "answerable",
  "source": "returns#Opened items",
  "facts": ["14 days"]
}
```

`source` lets you test the search without a model. `user` tests the permissions. Include all these kinds:

| Kind | Tests |
|------|-------|
| **With an answer**, in the words of a user | The search and the answer |
| **Without an answer** | That it does not invent |
| **Restricted** | That nothing leaks, not even that the document exists |
| **That need two chunks** | k, and joining facts |
| **That apply a rule to a case** | Reasoning, not only copying |

In a question that needs two chunks, make `source` a list, and count it as found only if all of them are in the first k. Our 25 questions need one each.

Start with 25. Take them from real users if you can: the ones that you write use the words of the documents, and they are easier. Keep some apart, and use them only at the end.

## Measure the search

| Metric | Question that it answers | Use it to |
|--------|--------------------------|-----------|
| **recall@k** | In how many questions is the right chunk in the first k? | Choose the cut, the model, and k |
| **MRR** | How high is it? The mean of 1 / place | Decide on a reranker |
| **Permission leaks** | How many forbidden chunks appeared? | It must be 0, always |

It is fast and it always gives the same result, so run it with each change. In our example the search finds 25 of 25 in the first 3. That says that these documents are easy, not that the system is good.

## Measure the answer

| Count apart | Why |
|-------------|-----|
| **Right, with its source** | The goal |
| **Wrong** | The most serious: it sounds right |
| **False "not found"** | The chunk was there |
| **Right "not found"** | It must not go down when you repair the previous one |

Our first version found the right chunk for 17 of 17 questions, and answered well only 12. A better search would not repair it: the prompt did not ask for full sentences, and in four of the five failures the model wrote only a citation. With that line and a check in code, it answered 17. Then we changed the model for another one of the same size, and it was 16, with a different failure. So a new model needs all the tests again. The numbers and the method: [Evaluating a RAG system](../../concepts/evaluating-a-rag-system.md).

**Read the answers, also the ones that pass.** An automatic check looks for "14 days", and accepts an answer that has it and is false in the rest.

## Find the stage

Do these in order, and stop at the first one that fails:

1. **In a chat, was the question completed well?** Compare what the user wrote with what was searched. If they ask different things, repair [that step](conversation.md): the rest of the trace answers another question.
2. **Is the fact in the documents?** If not, "not found" is right.
3. **Is each fact complete in a chunk?** If not, repair the extraction or the cut. If the answer needs two facts, they can be in two chunks.
4. **Was that chunk in the results, for this user?** If not, look at its place: 5 is a question of k or order; 80 is a question of the model, the language, or the words.
5. **Did the draft use it well?** If not, repair the prompt or change the model.
6. **Did a check reject a good draft?** If so, repair the check.

You can do it only if you saved the trace: the question, the user, the ids and scores of the chunks, the draft, the final answer, and the versions of the models and the index.

| Failure | What you see | Where to look first |
|---------|--------------|---------------------|
| **Question changed** | A right answer to something that nobody asked | The completed question |
| **Wrong retrieval** | A fluent answer about the wrong thing | Cut and search |
| **Split chunk** | An incomplete answer | Borders of the chunks |
| **Stale index** | An answer that used to be correct | Schedule and deletions |
| **Unsupported answer** | Claims that are not in the chunks | Prompt, checks |
| **Changed number** | "11:0" or "-30 days", with a real citation | A check in code |
| **False "not found"** | The right chunk was there | The model, the prompt, or a check too strict |
| **Permission leak** | A user sees what they should not | The filter in the query |
| **Planted text** | The answer has a link, or a false fact with a source | Who can write the documents |

**Try it:** in section 6 of [level-1-prototype.ipynb](example/level-1-prototype.ipynb), find a real failure of the example, repair it, and meet a right answer that the test rejects.

## Architecture decision: how to evaluate?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **Facts compared in code** | Numbers, dates, names | It rejects right answers with other words, and accepts contradictions | Answers are open or long |
| **A model as a judge** | Open answers, and many of them | It has its own biases. Compare it with people first [[1]](#references) | It does not agree with people |
| **A person** | To set the standard, and to find new failures | Slow | Use it on samples, not on everything |

**A starting point:** recall@k and facts in code for each change, and a person who reads 20 answers before each release.

## Ask your agent

```text
Read architectures/basic-rag/testing.md in github.com/ai-systems-atlas/ai-for-engineers.
Write 25 test questions from [folder], in the format of that page: the source chunk, the facts, and what must never appear.
Use the words of a user, not the words of the document. Include five that no document answers.
I will approve them before you use them.
```

**Check its work:** open the source of each question. Remove the ones that copy a sentence. Then write ten yourself, and do not show them to the agent until the end.

## Check that you understood

1. recall@3 is 96%, and 70% of the answers are right. Where do you work?
2. You change the prompt, and it goes from 20 to 22 of 25. Is it better?
3. All the questions pass. What does it not tell you?

<details>
<summary><b>Answers</b></summary>

1. In the answer: the prompt, the checks, or the model. The search already gives the chunk.
2. You do not know yet. Look at which ones changed: perhaps 4 were repaired and 2 broke. A small difference can also be chance, so run it more than once.
3. What users ask that you did not imagine, and how it does with questions that you did not use to repair it.

</details>

## Is your prototype ready?

- The search finds the right chunk for your questions, and you know which ones fail.
- Someone who knows the subject has read the answers, also the ones that pass.
- You used documents that anyone in the test may read.

If all three are true, the idea works with your documents. **Go to level 2 when** other people will use it, or the documents change. **Go directly to [permissions](permissions.md) when** not everyone may read the same documents.

## References

1. Zheng et al., [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685).

---

**Level 1.** Previous: [Answering with sources](answering-with-sources.md) · Next: [Storing and updating the documents](storing-and-updating.md), the start of level 2
