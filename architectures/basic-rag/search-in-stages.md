---
area: knowledge-systems
level: advanced
last_reviewed: 2026-12-23
learn: "What each stage of a search can repair, and to decide with numbers if you need a reranker."
---

# Search in stages, with a reranker

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/stages-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/stages-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/stages-dark.svg">
  <img src="assets/stages-light.svg" width="100%" alt="Search in stages. 1, filter: 258 chunks, 240 that this user may read. 2, search: the best 50 by meaning, and the best 50 by words. 3, join: one list, by position. 4, rerank: a model reads the question with each candidate, and keeps the best 5 for the answer model.">
</picture>

**Before you start:** read [Keyword and hybrid search](hybrid-search.md) and [Permissions for each user](permissions.md).

**In short:** a fast search finds candidates, and a slower model reads them again and puts the best ones first. In our catalog, it took the right chunk to the first place in 69 of 76 questions, from 56 with the best simple search. But when the answer model could read five chunks, almost the same number of answers cited the right chunk, with it and without it. So measure the answers, and not only the order.

## Four stages

| Stage | What it does | If it fails |
|-------|--------------|-------------|
| 1. **Filter** | Keeps only what this user may read | A leak. No later stage can repair it |
| 2. **Search**, in several ways | The best 50 by meaning, and the best 50 by words | The right chunk is not among the candidates, and the reranker cannot invent it |
| 3. **Join**, with RRF | One list, by position | A good chunk can go down, but it is still in the list |
| 4. **Rerank** | Reads the question together with each candidate, and keeps the best 5 | The wrong chunk is first. It also adds time |

An embedding is made without seeing the question, so it loses details. A reranker reads both texts together. That is more precise, and too slow for the whole collection. So the first stages have to **find**, and the last one has to **order**.

```python
def retrieve(db, question, user, k=5, first=50):
    chunks = allowed_chunks(db, user)                          # 1. filter
    lists = [semantic(question, chunks)[:first],               # 2. several searches
             keyword(question, chunks)[:first]]
    candidates = rrf(lists)[:first]                            # 3. one list, by position
    return rerank(question, candidates)[:k]                    # 4. read them again
```

The complete code is in [stages.py](example/stages.py). It also saves the place of each chunk in each stage: with that in the trace, you know which stage lost the right one.

## Two kinds of reranker

| Reranker | Use it when | Do not use it when |
|----------|-------------|--------------------|
| **A cross-encoder**: a small model that gives a score to each pair of question and text [[1]](#references) | You need an answer soon, and it is trained for your language and your kind of text | Its test with your questions does not improve. Many are only for English |
| **A language model that orders a list** [[2]](#references) | You already have one, there are few questions each second, and two seconds more are acceptable | You have many candidates or long texts: it can ignore some, or repeat them |

There are also reranking services, from Amazon Bedrock and Cohere, for example. They work like a cross-encoder that you do not operate, and they receive your texts.

**If the reranker is a language model, the chunks can give it orders,** as in any prompt. It returns only numbers, and code checks that they exist. So an attack can change the order, and not write text.

## What we measured

The invented [catalog](example/catalog/) has 30 products with similar names and codes: 258 chunks, 240 of them public. We asked 51 questions, and then 25 that we did not use for any decision. The seconds are for the search with the reranker, without the answer:

| Search | Right chunk first | In the first 5 | Seconds |
|--------|------------------:|---------------:|--------:|
| Semantic | 36 of 51, and 20 of 25 | 46, and 25 | 0.3 |
| Keyword (BM25) | 19 of 51, and 16 of 25 | 35, and 20 | 0.001 |
| Hybrid (RRF) | 34 of 51, and 20 of 25 | 41, and 21 | 0.3 |
| Hybrid, and `qwen3:4b-instruct` orders 50 | **45 of 51, and 24 of 25** | **48, and 24** | 3.4 |
| Hybrid, and a small cross-encoder orders 50 | 35 of 51, and 21 of 25 | 41, and 24 | 0.4 |

Then the question that matters: **are the answers better?** The answer model received the best 1, 3, or 5 chunks of each search, and we counted the answers that cite the right one. Here each search gives 10 candidates, and not 50, so the order of the hybrid one changes a little. These are the 76 questions together:

| The model reads | 1 chunk | 3 chunks | 5 chunks |
|-----------------|--------:|---------:|---------:|
| Semantic | 49 | 59 | 62 |
| Hybrid (RRF) | 51 | 56 | 60 |
| Hybrid, and reranked | **62** | **62** | 63 |

With one chunk, reranking repairs many answers. With five, the difference with semantic search is of one, and with the 25 questions set apart it was even worse than semantic search: 22 and 24. **So here a reranker buys shorter prompts, more than better answers.** It is worth it if your chunks are long, if more text confuses your model, or if the right chunk is often after place 5.

Last, we changed one thing at a time, and looked at the first place in the 51 questions:

| Change | Right chunk first | Seconds |
|--------|------------------:|--------:|
| The language model orders 10, and not 50 | 45 | 1.8 |
| The language model orders 50 of the semantic search only | 44 | 3.3 |

What it teaches:

- **The reranker changed the order, and not the number of searches.** With only the semantic search before it, the result was almost the same.
- **More candidates were not better here.** With 10, the same result in half of the time. The right number depends on how low your right chunks fall: look at the column "in 50" of the script.
- **Two rerankers can give very different results.** The cross-encoder put the 22 questions with codes in the first place, and did worse than semantic search with questions in other words. It learned from web searches, and our catalog is another kind of text.

In your collection the results can be different: ours is small, invented, and made with many similar products on purpose. Repeat it with `python3 stages.py measure`, and `--answers`, `--first 10`, `--only-semantic`, or `--cross-encoder`.

*Embedding the question takes most of the 0.3 seconds, because our server loads the model each time. With the model in memory, it is 0.02. The cross-encoder is `ms-marco-MiniLM-L6-v2`, on the processor of a laptop.*

<!-- web: stages -->

**Try it:** in section 2 of [level-3-company.ipynb](example/level-3-company.ipynb), follow a question through the four stages, and see which one lost its chunk.

## Architecture decision: do you need stages?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **One search** | The right chunk is already in the first k | Nothing more to operate | The answer model receives chunks that confuse it, or the right one is too low |
| **Two searches and RRF** | Questions with codes, and questions with other words | Two indexes. A weak list lowers the good one | The right chunk is in the list, but too low |
| **Search and rerank** | The right chunk is among the candidates, and the order fails | More time for each question, and one more model to test | It is not among the candidates: then repair the cut or the search |
| **A larger k**, without a reranker | The answer model works well with 10 chunks | Longer prompts, and more text that does not help | It uses the wrong chunk |

**A starting point:** measure how often the right chunk is in the first 5 and in the first 50. If they are close, first try to give the model five chunks and not three: it is simpler. If the second number is much higher, a reranker has something to repair. Try it with 10 candidates, and compare the answers.

**Signs in production:** the reranker changes nothing in most questions (remove it), or the slowest 5% of the answers wait for it (fewer candidates, and a time limit: if it does not answer, use the order of before).

## Ask your agent

```text
Read architectures/basic-rag/search-in-stages.md in github.com/ai-systems-atlas/ai-for-engineers.
With my questions in [file], tell me how many have the right chunk in the first 1, 5, 10, and 50.
If more than 1 of each 10 questions has its chunk between 6 and 50, try a reranker with 10 candidates. Compare the answers that cite the right chunk, and the complete time, with my search of today with 5 chunks.
If it is not better, say so, and leave my system as it was.
```

**Check its work:** ask which questions changed, and not only the total. The time must include the complete answer, because the user waits for that.

## Check that you understood

1. The right chunk is in place 70, and the reranker reads 50. What do you change?
2. Why does the filter go before the reranker, and not after?
3. A reranker improves your test from 80% to 82%, and adds two seconds. Do you use it?

<details>
<summary><b>Answers</b></summary>

1. The search or the cut. The reranker never saw that chunk. Reading 100 hides the problem and takes more time.
2. Because the reranker, its provider, and the traces would receive texts that the user may not read. And the forbidden ones would take places from the others.
3. Look at which questions changed, and at how many there are: 2% of 50 questions is one. It has to be worth two seconds in every answer.

</details>

## References

1. Nogueira and Cho, [Passage Re-ranking with BERT](https://arxiv.org/abs/1901.04085).
2. Sun et al., [Is ChatGPT Good at Search? Investigating Large Language Models as Re-Ranking Agents](https://arxiv.org/abs/2304.09542).

---

**Level 3.** Previous: [Permissions for each user](permissions.md) · Next: [Operating it: audit, scale, and failures](operating.md)
