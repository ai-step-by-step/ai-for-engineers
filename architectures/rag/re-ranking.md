---
area: knowledge-systems
level: advanced
last_reviewed: 2026-12-24
learn: "To decide, with a measurement, if a second model must order the results again."
---

# Is a second look worth the wait?

Your agent writes the code. You decide what to build, why, and whether it is right.

<!-- web: second -->

## The first search finds, and the second look orders

The vector of a document is made before anybody asks, so it cannot know what matters for this question. A re-ranker reads the question **together with** each text and gives a score. It is slower, so it reads only the first results. That gives it a limit: **it cannot find what the first search did not bring.**

| Re-ranker | Use it when | It fails when |
|-----------|-------------|---------------|
| **A cross-encoder**: a small model that scores each pair [[1]](#references) | You need it fast, and it knows your language and your kind of text | It learned from other texts, such as web searches |
| **A language model that orders a list** [[2]](#references) | You already have one, and two seconds more are acceptable | There are many candidates, or long ones: it can skip some |
| **A service** | You do not want to operate it | Your texts may not go there |

## What we measured

The 24 questions about 49 short documents of our invented company, from the page about [search](search.md). The second model is a small cross-encoder:

| Search | Right one first | In the first three |
|--------|----------------:|-------------------:|
| **Semantic** | **17** of 24 | 18 |
| Hybrid | 16 | 17 |
| Semantic, and a second look at 10 | 11 | 18 |
| Hybrid, and a second look at 25 | 11 | 17 |

- **Here the second look put the right one first fewer times.** With semantic search, seven right documents lost the first place and one won it. In the first three the total did not change: three left and three arrived.
- **The case for it looked good.** Semantic search had the right document in the first 25 for all the questions, and in the first three for 18. There was something to order, and this model did not order it well.
- **It repaired a code that was number five.** If you see only that case, you will add it.
- **It took about 20 ms for 10 candidates and 50 ms for 25,** on a laptop. So the reason to say no is not the time.

With another collection the result was the opposite. In a catalog of an invented store, with many similar products, the search was hybrid and there were 51 questions:

| Who orders the first 50 | Right one first | Seconds |
|-------------------------|----------------:|--------:|
| Nobody | 34 of 51 | 0.3 |
| The same small cross-encoder | 35 | 0.4 |
| A language model of 4 billion parameters | **45** | 3.4 |

And the answers? With one text for the model that writes, the re-ranker repaired many: from 51 to 62 of 76. With five texts, the difference was small: from 60 to 63. **So first try to send five texts, and not three.** A second look is worth it if your texts are long, or if the right one is often after the fifth place.

**Try it:** in [re-ranking.ipynb](example/re-ranking.ipynb), find a question that the second look repairs, and one that it breaks.

<!-- code: stages-code.json -->

Two searches, and a second look at 10 or at 25 of their results.

- **The scores are saved** in `scores.json`: one for each question with each document.
- **Only the first ones change their order.** The rest stay behind them.
- **Change it:** look only at the first five. Does it break fewer questions?

<!-- end of code -->

## The four stages

If you need all of them, this is the order, and each one has its own failure:

| Stage | It does | If it fails |
|-------|---------|-------------|
| 1. **Filter** | Leaves only what this person may read | A leak, and no later stage repairs it |
| 2. **Search**, by meaning and by words | Brings 10 to 50 candidates | The right one is not there |
| 3. **Join** | Makes one list, by position | A weak list pulls the good one down |
| 4. **Second look** | Orders them, and leaves three or five | The wrong one is first, and it takes more time |

Save the place of the right document in each stage. With that, you know which one lost it. And if the second look does not answer in time, use the order that you had.

## Do you need it?

1. **Count how often the right one is in the first 3, and in the first 25.** If the two numbers are close, there is almost nothing to order.
2. **If the second one is much higher, first send more texts** to the model that answers.
3. **If that is not enough, try a re-ranker with 10 candidates**, and count what it repairs and what it breaks.
4. **Compare the answers, and not only the places.**

| You choose | When | Change it when |
|------------|------|----------------|
| **One search** | The right one is in the first three | It is found, and too low |
| **More texts for the model** | It works well with five or ten | It uses the wrong one, or the prompt is too long |
| **A second look** | The right one is a candidate, and low | It changes almost nothing: take it out |

## Check that you understood

Decide, and say why, before you open the answers.

1. The right document is in the first 25 for 60% of the questions, and in the first three for 58%. Do you add a re-ranker?
2. Your agent shows three questions that improved with it. What do you ask?
3. Must the filter of permissions be before or after the second look?

<details>
<summary><b>Answers</b></summary>

1. No. It can win two points at most. In 40% of the questions the document does not arrive: look at the search, the cut, or the model of embeddings.
2. Which ones got worse, and the total with all the questions.
3. Before everything. A second model must not read private texts either.

</details>

## Your mission: direct your agent

| Instead of | A person who directs says |
|------------|---------------------------|
| “Add a re-ranker” | “First give me two numbers: the right one in the first 3, and in the first 25” |
| “Improve the order” | “Show me which questions it repairs and which ones it breaks, with 10 candidates” |
| “Use the best one” | “Compare the answers with five texts and without it. If they are equal, we take it out” |

**You finish when** you can say what the second look repairs, what it breaks, how much time it adds, and what number would make you take it out.

## References

1. Nogueira and Cho, [Passage Re-ranking with BERT](https://arxiv.org/abs/1901.04085).
2. Sun et al., [Is ChatGPT Good at Search? Investigating Large Language Models as Re-Ranking Agents](https://arxiv.org/abs/2304.09542).

*Measured with our [example](example/stages.py) and `ms-marco-MiniLM-L-6-v2`. The store is another example, with its own [script](../basic-rag/example/stages.py). Both collections are small and invented. The recommendations without a source are ours.*
