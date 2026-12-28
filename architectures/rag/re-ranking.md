---
area: knowledge-systems
level: advanced
last_reviewed: 2026-12-27
learn: "To decide, with a measurement, if a second model must order the results again."
---

# Is a second look worth the wait?

A search is fast because it compares numbers that were made before anybody asked. So it cannot read the question together with a text. A **re-ranker** can: it is a second model that reads the question with each candidate, gives a score, and orders them again.

It sounds like a clear improvement. Turn it on and follow the lines.

<!-- web: second -->

## Here it made things worse

<!-- moves -->

24 questions about 49 short documents, and a small model that scores each pair:

| Search | Right one first | In the first three |
|--------|----------------:|-------------------:|
| **Semantic** | **17** of 24 | 18 |
| Hybrid | 16 | 17 |
| Semantic, and a second look at 10 | 11 | 18 |
| Hybrid, and a second look at 25 | 11 | 17 |

With the search by meaning, seven right documents lost the first place and one won it. In the first three the total did not change: three left and three arrived.

The case for it looked good. The right document was in the first 25 for all the questions, and in the first three for only 18: there was something to order, and this model did not order it well. It also repaired a code that was number five. **If somebody shows you only that question, you will say yes.**

The time was not the reason to say no: in the next collection, this same model ordered 50 texts in about a tenth of a second.

## In another collection it won

A catalog of an invented store, with many similar products and 51 questions:

| Who orders the first 50 | Right one first | Seconds |
|-------------------------|----------------:|--------:|
| Nobody | 34 of 51 | 0.3 |
| The same small model that scores pairs, a **cross-encoder** | 35 | 0.4 |
| A language model of 4 billion parameters | **45** | 3.4 |

The small one that failed before changed almost nothing. A larger one put 11 more in the first place, and it needs three seconds more.

But people read answers, and not places. We counted the answers that cite the right text, with these 51 questions and 25 more, and the language model that orders 10 candidates. When the model that writes received one text, they went from 51 to 62 of 76. When it received five, from 60 to 63. **So five texts without a second look gave almost the same as one text with it, and without the wait.** Try that first, if the model that writes can read five.

<!-- code: stages-code.json -->

Two searches, and a second look at 10 or at 25 of their results.

- **The scores are saved** in `scores.json`: one for each question with each document.
- **Only the first ones change their order.** The rest stay behind them.
- **Change it:** look only at the first five. Does it break fewer questions?

<!-- end of code -->

In [re-ranking.ipynb](example/re-ranking.ipynb) you can find a question that the second look repairs, and one that it breaks.

## Two numbers before you build it

Count how often the right document is in the first 3, and in the first 25.

- **The two are close:** there is almost nothing to order. A re-ranker cannot find what the first search did not bring.
- **The second one is much higher:** send more texts to the model first. If that is not enough, try a re-ranker with 10 candidates, and count what it repairs and what it breaks.

<details>
<summary><b>Kinds of re-ranker</b></summary>

| Re-ranker | Use it when | It fails when |
|-----------|-------------|---------------|
| **A cross-encoder**: a small model that scores each pair [[1]](#references) | You need it fast, and it knows your language and your kind of text | It learned from other texts, such as web searches |
| **A language model that orders a list** [[2]](#references) | You already have one, and two seconds more are acceptable | There are many candidates, or long ones: it can skip some |
| **A service** | You do not want to operate it | Your texts may not go there |

</details>

<details>
<summary><b>The four stages in order, and what each one can lose</b></summary>

| Stage | It does | If it fails |
|-------|---------|-------------|
| 1. **Filter** | Leaves only what this person may read | A leak, and no later stage repairs it |
| 2. **Search**, by meaning and by words | Brings 10 to 50 candidates | The right one is not there |
| 3. **Join** | Makes one list, by position | A weak list pulls the good one down |
| 4. **Second look** | Orders them, and leaves three or five | The wrong one is first, and it takes more time |

Save the place of the right document in each stage. With that, you know which one lost it. And if the second look does not answer in time, use the order that you had.

</details>

## Decide for a library of patents

A company searches in two million patents. A person who works all day with them reads the first 20 results, and looks for the one that can stop a product. The numbers of its test:

| Of 200 questions, the right patent is | Now | With a re-ranker of 100 candidates |
|---------------------------------------|----:|-----------------------------------:|
| In the first 20 | 131 | 168 |
| In the first 100 | 174 | 174 |

It adds four seconds to each search. Do you pay for them?

<details>
<summary><b>What we would answer</b></summary>

Yes, probably. 37 more questions have the patent where the person looks, of the 43 that it could win. Four seconds are little for somebody who then reads for an hour, and a patent that nobody saw can cost a product. Ask for the list of the questions that got worse: the total hides them.

And look at the other number. In 26 questions the patent is not in the first 100, so no second look will bring it. The next work is in the search.

The same four seconds in a chat with customers could be too many. The numbers of this table are invented, to practice.

</details>

## References

1. Nogueira and Cho, [Passage Re-ranking with BERT](https://arxiv.org/abs/1901.04085).
2. Sun et al., [Is ChatGPT Good at Search? Investigating Large Language Models as Re-Ranking Agents](https://arxiv.org/abs/2304.09542).

*Measured with our [example](example/stages.py) and `ms-marco-MiniLM-L-6-v2`. The store is another example, with its own [script](example/store/stages.py). Both collections are small and invented. The recommendations without a source are ours.*
