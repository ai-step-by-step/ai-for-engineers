---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-27
learn: "To decide how an assistant looks for a technical answer, to say why, and to know when it does not need AI."
---

# How should my AI assistant search for technical answers?

Before an assistant answers, a program chooses which documents it will read. There is more than one way to choose. One looks for the same words, which is an old method and still a good one to compare with [[1]](#references). Another one looks for a close meaning, and for an error code a simple table can be enough.

<!-- moves -->

An invented software company has 49 short documents: error codes, guides, incidents, and decisions. Ask them the questions of its team, and compare the lists. The right document has a tick.

<!-- web: cases -->

## Each kind of question has another winner

How many questions had the right document:

| Questions | Exact | Keyword | Semantic | Hybrid | With filters |
|-----------|------:|--------:|---------:|-------:|-------------:|
| With an error code, **first place** | **8** of 8 | 6 | 7 | **8** | **8** |
| A service, a version, and a problem, **first place** | 0 of 8 | 5 | 7 | 7 | **8** |
| A problem in other words, **first three** | 0 of 8 | 1 | **3** | 1 | 1 |

- **A code needs a table, and not a search.** The searches also find most of the codes. But for AUTH-4099, which does not exist, each one returned a document. A table can say “this code does not exist”.
- **People do not use the words of the guide.** They say “users have to log in again”, and the guide is called “Session persistence configuration”. No important word is the same.
- **To join two lists is not always better.** For that question, the search by meaning had the guide in place 1. Joined with the list by words, it went to place 9: the bad list took down the good one.

Joining counts positions: each document gets `1 / (c + place)` points for its place in each list [[2]](#references). `c` is a fixed number, 60 in our example, so that the first place does not decide alone. It does not know how similar a text was.

<details>
<summary><b>The options in one table: when to use each one, and when it fails</b></summary>

| Option | How it finds | Use it when | It fails when |
|--------|--------------|-------------|---------------|
| **Exact lookup** | A table or a database: the code is there, or it is not | The question has an identifier | There is no identifier |
| **Keyword** (BM25) | Words in common. A rare word gives more points | People and documents use the same words | They use other words |
| **Semantic** | A model turns each text into numbers, and near means similar | People describe a problem in their own way | A small difference matters, such as 2.3.0 and 2.4.1 |
| **Hybrid** | Both lists, joined by position | The question has names and also a description | One of the lists is bad, and takes down the good one |
| **Filters** | Code removes what is of another service or version, and then a search orders the rest | Some data must be equal | The data of the documents is wrong or missing |
| **A tool** | It asks a system for its state of now | The answer changes each minute | The answer is written in a guide |
| **The model alone** | What it learned in its training | General knowledge, such as what HTTP 503 means | The answer is only in your company |

</details>

<!-- code: search-code.json -->

The same question with the five searches: `Every time I deploy a new version, users have to log in again`.

- **Hybrid counts positions.** `1 / (c + place)` gives points for the place in each list, and not for how similar a text is. So a bad list can take down a good one.
- **The filter is code, and not a prompt.** It removes documents before the model can read them.
- **Change it:** give the semantic list two votes in `hybrid()`, and run the test. Look at each kind apart: what gets better, and what gets worse?

<!-- end of code -->

The notebook [level-1-decide.ipynb](example/short-documents/level-1-decide.ipynb) opens each search from the inside.

## Sometimes the document is the problem

With a problem in other words, the best search had the guide in only 3 of 8. The guide explains the cause, and the person tells what they see. So we added one section to each of the ten guides:

```text
Common symptoms: Users are logged out after deployments.
Sessions disappear after restarting containers.
Authentication is lost when scaling instances.
```

| A problem in other words, first three | Keyword | Semantic | Hybrid |
|---------------------------------------|--------:|---------:|-------:|
| The guides as they were | 1 of 8 | 3 | 1 |
| With symptoms | 2 of 8 | **5** | 4 |

The guide of the sessions went from place 9 to place 1 in hybrid. But with three new questions that we set apart, semantic stayed the same, 1 of 3. Keyword went from 0 to 2, and hybrid from 0 to 1. A better text helps, and it does not replace a test with your own questions.

## A document says what happened. A tool says what happens now

“Is payment-service down right now?” The most similar document was *Payments down on 12 November*. It is closed, and it is about another day. An assistant that only searches can say that the service is down, with a source, and be wrong.

For the state of now, the assistant calls a tool, such as the API of your monitoring. The guide says how to repair it, and the tool says if it is broken. An incident can need both. How to give a tool to a model: [Agent with tools](../tool-agent/README.md).

## Now write the rules

This assistant uses hybrid search for everything. A few lines of code look at each question and send it to one of your rules. Change them, one at a time, and look at what each change repairs and what it costs. Then try the 13 questions that we set apart.

<!-- web: assistant -->

<details>
<summary><b>How good can it get?</b></summary>

We tried all the combinations of these rules: none has what it needs for the 34 questions. The best ones arrive at 28, or at 30 with symptoms. The ones that still fail are problems in other words. The questions about a VPN and a coffee machine are in no document, and only a search with a limit can say so. **Which failures you accept is a decision about your product, and not about the search.**

</details>

With your own documents: collect 20 to 30 real questions with their right document, separate them by kind, and look at each kind apart. What must be equal is a filter. What can be similar is a search. A range, a count, or a total is a query to a database. And decide what the assistant says when nothing is found.

## Decide for a workshop

A workshop repairs airplanes. Its people ask about 60,000 pages of manuals: “torque for bolt NAS6604-12”, “it vibrates when it brakes”, and “which bulletin applies to the airplane with serial 4471?”. Your agent proposes one search by meaning for everything, because it understands how people speak.

What do you keep of that plan, and what do you change?

<details>
<summary><b>What we would answer</b></summary>

- **“It vibrates when it brakes”**: keep it. A person describes what they feel, and the manual uses other words. Test if adding the list by words helps or takes good results down.
- **The bolt**: the part number must be equal. A search by meaning can return NAS6604-10, which is very similar and is another bolt. Look in a table, or by words with a filter.
- **The serial number**: it is not a search. A bulletin applies to a range of serial numbers, so a query to a database answers it, and it can say “none”. A filter over the first and last number of each bulletin is the same idea.

In this work a similar answer can be dangerous. So the most important decision is what it says when it is not sure, and that it always shows the page of the manual.

</details>

## References

1. Thakur et al., [BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models](https://arxiv.org/abs/2104.08663). Why BM25 is a baseline to compare with.
2. Cormack, Clarke, and Büttcher, [Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods](https://doi.org/10.1145/1571941.1572114). How the two lists are joined.

*Measured with our [example](example/short-documents/search.py) and the model `BAAI/bge-small-en-v1.5`. In the assistant, no model writes: “had what it needed” means that the right document, or the live status, was in what a model would read. We count the calls, we do not measure time or cost. We wrote the documents and the questions, one title uses the same words as a question, and we chose the limit of “similar enough”, 0.6, after we saw the results. These are few questions: another model, or your data, can give another order. The recommendations without a source are ours.*
