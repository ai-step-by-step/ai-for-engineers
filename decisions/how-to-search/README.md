---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-24
learn: "To choose how your system searches, to say why, and to know when to change it."
---

# How should it search? You decide

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/decide-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/decide-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/decide-dark.svg">
  <img src="assets/decide-light.svg" width="100%" alt="The same catalog of parts and four ways to ask, each with the search that worked best in our test. 1, “I need two PS-4401”: search by words, right in the first place in 10 of 10. 2, “Rivo 300 hums and will not start”: hybrid, right in the first three in 8 of 10. 3, “It hums but does not get going”: by meaning, only 3 of 10. 4, the same question after adding to the catalog how each failure is noticed: hybrid, 6 of 10.">
</picture>

**In short:** your agent can build any of these searches in minutes. What it cannot know is how your users ask and what a mistake costs you. Those two facts decide, and in this page the best search is different in each case.

<!-- web: decide -->

## The options

Your agent can offer you these. In all of them, the system looks for the parts of your documents that answer a question.

| Option | How it finds | What you gain | What you lose | Change it when |
|--------|--------------|---------------|---------------|----------------|
| **By words** (BM25) | Words in common. A rare word gives more points | Exact numbers, codes, and names. No model to operate | “Hums” does not find “makes a sound” | People ask in their own words |
| **By meaning** (semantic) | A model turns each text into numbers, and near means similar | Other words for the same idea | It confuses similar codes. When you change the model, you index everything again | Questions with codes or names fail |
| **Hybrid** | Both, and it joins the two lists by position | Questions that have a name and a description | A bad list can take down what the good one had. Two indexes | The right result is found, and it is not first |
| **By rule** | Code looks for a pattern, such as `PS-4401`, and chooses the search | Each question goes to the search that fits, and you can explain why | Someone has to keep the rule | The codes have no clear pattern |

To see how each one works inside, read [Embeddings and semantic search](../../architectures/basic-rag/embeddings-and-search.md) and [Keyword and hybrid search](../../architectures/basic-rag/hybrid-search.md).

## What happened with the same catalog

An invented catalog of 48 parts for water pumps, and 30 questions. How many had the right part:

| Questions | By words | By meaning | Hybrid | By rule |
|-----------|---------:|-----------:|-------:|--------:|
| With a part number, **first place** | **10** of 10 | 6 | 8 | **10** |
| With the pump and what happens, **first three** | 4 of 10 | 4 | **8** | 4 |
| Only what happens, **first three** | 0 of 10 | 3 | 3 | 3 |
| All, **first place** | 13 of 30 | 12 | 14 | **16** |
| All, **first three** | 14 of 30 | 14 | **21** | 17 |

**Try it:** in sections 2 to 6 of [level-1-decide.ipynb](example/level-1-decide.ipynb), open each search and see why it wins or loses.

Look at the last two rows. If a program takes the first result alone, the rule was better. If a person sees three, hybrid was better. **The same data gives two decisions, and the difference is who uses the result.**

## When no search is enough

With only what happens, all of them failed. The catalog said “Carbon and ceramic faces with a steel spring”, and the customer said “water drips out”. So we changed the catalog, and not the search. We added one sentence to each part, such as “When it wears: a leak at the shaft”:

| Questions, first three | By words | By meaning | Hybrid | By rule |
|------------------------|---------:|-----------:|-------:|--------:|
| Only what happens, before | 0 of 10 | 3 | 3 | 3 |
| Only what happens, after | 3 of 10 | 5 | **6** | 5 |
| With a part number, before | 10 of 10 | 7 | 10 | 10 |
| With a part number, after | 10 of 10 | **5** | **7** | 10 |

It repaired one kind of question and damaged another: with more text in common, the numbers weigh less. Test all the kinds after each change, and not only the one that you wanted to repair.

## Architecture decision: how to choose yours

1. **Collect 20 to 30 real questions**, with the right result for each one. The agent can prepare the file, but the questions that it invents use the words of the documents, and that makes any search look good.
2. **Separate them by how they ask:** with a code, in other words, with both.
3. **Say who uses the result.** A program that takes the first one needs it in the first place. A person, or a model that reads five, needs it among them.
4. **Write your choice and your reason before the test.** If the result surprises you, there is something about your data that you did not know.
5. **Take the simplest one that is enough.** If two are almost equal, 14 and 16 of 30 for example, the test does not separate them: look at which questions each one loses.

**A starting point, not a rule:** by words if people copy codes, by meaning if they describe, and one of the other two only if your questions show both.

## What to look at when you review

You do not need to read each line. Look for these four, and ask your agent to show you where they are:

- **What it searches:** which text is indexed. A field that is left out cannot be found.
- **Permissions:** the filter is in **both** searches of a hybrid, and it runs before the results are joined.
- **The end:** how many results it returns, and what happens when none is good.
- **The test:** it runs with your questions, and it says each kind apart.

## Check that you understood

Decide, and say why, before you open the answers.

1. Your agent changes to hybrid, and the total goes from 12 to 14 of 30. Do you approve it?
2. A hospital searches by the code of a medicine, and the program gives the first result to a machine. The agent proposes a search by meaning “because it understands better”. What do you say?
3. After a change in the documents, the questions in other words improve. What do you ask for before you accept it?

<details>
<summary><b>Answers</b></summary>

1. Not with that number alone. Ask for the result of each kind of question, and for the questions that it lost. Two more of 30 can be chance.
2. No. The code is exact, and an error is expensive: search the exact code, and if it does not exist, stop and ask a person. Do not return the most similar one.
3. The other kinds, with the same questions as before. Here, the same change that repaired one kind damaged the part numbers.

</details>

## Your mission: direct your agent

The workshop wants a search for its chat. Customers write the pump and what happens, some copy a part number, and the person who attends sees the results. You direct, and your agent writes the code. Give it the [parts](example/parts.json) and the [questions](example/questions.json).

You start: tell your agent to read [AGENTS.md](AGENTS.md), and say what you want to build. It asks about your case, raises the decisions that are open, and writes the code. You decide. It works the same with your own project.

There is no prompt to copy. These are the decisions that will come up:

| Decide | If you do not say it |
|--------|----------------------|
| Which text of each part it searches | The agent chooses the fields, and you will not know what cannot be found |
| How it searches, and why | It will probably choose what sounds most complete |
| How many results it shows, and to whom | You cannot say if a result in third place is good or bad |
| What happens when nothing is good enough | Search by meaning always returns something. It shows the most similar one, even for a question about pizza |
| Which result is enough, for each kind of question | “It works” will mean that it runs |

The difference is in what you ask for:

| Instead of | A person who directs says |
|------------|---------------------------|
| “Add hybrid search” | “Compare by words, by meaning, and hybrid with these questions. Show me each kind apart, and what each search loses” |
| “Make the search better” | “Questions without a part number fail. Before you change the search, check if the text of the parts says what the customer asks” |
| “Is it ready?” | “Which question still fails, and what would the customer see?” |

**You finish when** you can say which search you chose, why, what it still loses, and what would make you change it. At the end, run the [questions that we set apart](example/questions-fresh.json): do not open them before, and do not use them to improve it.

## References

1. Thakur et al., [BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models](https://arxiv.org/abs/2104.08663). Why BM25 is a baseline to compare with.
2. Cormack, Clarke, and Büttcher, [Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods](https://doi.org/10.1145/1571941.1572114). How the two lists are joined.

*Measured with our [example](example/search.py) and the model `BAAI/bge-small-en-v1.5`. We wrote the catalog and the questions, and also the new sentences after we saw what failed, so the improvement can be larger here than in a real case. Another model, or your data, can give another order. The recommendations without a source are ours.*

---

**A decision of RAG.** The complete path: [Basic RAG](../../architectures/basic-rag/README.md)
