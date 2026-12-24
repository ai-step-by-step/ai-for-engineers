---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-24
learn: "To cut documents so that a rule and its condition arrive together, and to know what that costs."
---

# Where do I cut a document?

Your agent writes the code. You decide what to build, why, and whether it is right.

<!-- web: cuts -->

## Two sizes, and not one

A chunk does two jobs. The search compares it with the question, and the model reads it. A small one is easier to find, because it speaks about one thing. A large one is easier to understand, because it brings the condition with the rule. **You can choose a size for each job.**

| Way to cut | Use it when | It fails when |
|------------|-------------|---------------|
| **Every N characters** | The text has no structure, such as a transcript | It cuts a rule in two. An overlap repeats the end of a chunk in the next one, and helps only sometimes |
| **By section** | People wrote the documents with headings | A section is very long, or mixes topics |
| **By section, with a maximum** | Mixed documents | There are two rules to maintain |
| **By sentence** | One sentence has the complete answer | The condition is in the next sentence |
| **By sentence, and give the section** | Questions are precise, and the answer needs what is around it | The sentence that would match has other words |
| **By meaning** | Long texts without headings, if it wins in your test | It costs more calls, and it is hard to explain. In a study with several collections its gains were not consistent [[1]](#references) |
| **No cut** | Each item is short: a ticket, a product, an error code | One item is long |

## What we measured

Four handbooks of our invented company, with 24 sections of 350 to 580 characters. We wrote 26 questions and the sentences that each answer needs, before the test. The search returns three chunks:

| Cut | Chunks | Complete | Half of the answer | Characters that the model reads |
|-----|-------:|---------:|-------------------:|--------------------------------:|
| Every 200 characters | 60 | 15 of 26 | 8 | 594 |
| Every 200, overlap of 50 | 77 | 16 | 7 | 594 |
| Every 400 | 31 | 21 | 2 | 1,188 |
| Every 400, overlap of 100 | 40 | 20 | 2 | 1,140 |
| Every 800 | 16 | 23 | 1 | 2,249 |
| Every 800, overlap of 200 | 20 | 22 | 2 | 2,279 |
| **By section** | 24 | **26** | 0 | 1,454 |
| By sentence | 149 | 15 | 9 | 232 |
| **By sentence, and give the section** | 149 | 25 | 0 | **759** |

- **Half of an answer is the dangerous result.** By sentence, the model reads that a refund is for the last 90 days, and not what to do with an older payment. Nothing looks wrong.
- **Overlap did not decide anything here.** With 200 characters it won one question. With 400 and 800 it lost one.
- **Section and sentence are almost equal, and the second one reads half.** It lost one question, about how to return to normal when the bank is back.
- **With five pieces, the sentence with its section arrives at 26**, and it reads 1,177 characters: less than the cut by section with three. The cut and the number of pieces are one decision.
- **The title inside the chunk did not change the result by section:** 26 of 26 with and without it. Each section is clear alone. It matters more for a heading such as “Exceptions” or “Step 3”.

These sections are short, so each one fits in the model of embeddings. If yours are longer than its maximum input, some tools cut the rest and do not tell you.

**Try it:** in [chunks.ipynb](example/chunks.ipynb), look at the text that each cut gives, and change how many pieces arrive.

<!-- code: chunks-code.json -->

The nine cuts, and the same search for all of them.

- **Each chunk has two texts.** `find` is what the search compares, and `give` is what the model reads. In most cuts they are the same.
- **Complete means that each sentence that the answer needs is whole** in one of the texts that the model reads.
- **Change it:** set `SEND` to 5. Which cuts improve, and how much more does the model read?

<!-- end of code -->

## Your document decides the first cut

These are recommendations, and we did not measure them:

| Your documents | Start with | Be careful with |
|----------------|------------|-----------------|
| **Handbooks, policies, wikis** | By section, and cut again the long ones | An exception that is in another section |
| **Error codes, tickets, products** | No cut: one item, one chunk | Items longer than the input of the model |
| **Contracts** | By clause, with its number and title | Definitions, and clauses that depend on another one |
| **Transcripts and chats** | By size, at the end of a turn, with overlap | Who speaks and when: put it in each chunk |
| **Tables** | One row, or a few, with the names of the columns | Totals: that is a question for a database |
| **Source code** | By function or class, with the path of the file | A function that is not clear without its class |

If you cut by size, the sources do not agree. Microsoft suggests 512 tokens with an overlap of 128 for its search service [[2]](#references). A study by Chroma found that 200 tokens without overlap did well [[3]](#references). Test both.

## What each chunk must carry

What you do not save here, you cannot filter, cite, or delete later:

| Data | Why you will need it |
|------|----------------------|
| **Document, section, and link** | To cite the source, and so that a person can open it |
| **Date and version** | To prefer the current rule, and to filter by version |
| **Who may read it** | So that the search removes what a person must not see |
| **A hash of the content** | To index again only what changed |

## How to choose yours

1. **Write 20 questions with the sentences that each answer needs**, before you cut.
2. **Start by section.** If there are no headings, by size at the end of a sentence.
3. **Count the complete answers and the halves apart.** A total hides the halves.
4. **Look at what the model reads.** A cut that wins one question and reads the double can be a bad change.
5. **Read ten chunks alone.** If a person cannot understand one, add its title and heading.

## Check that you understood

Decide, and say why, before you open the answers.

1. The answers are right, and they often miss an exception. Your agent proposes a larger model. What do you look at first?
2. Your agent cuts every 1,000 characters with an overlap of 200, “because it is the usual value”. What do you ask for?
3. The documents are 3,000 tickets of five lines. Which cut?

<details>
<summary><b>Answers</b></summary>

1. What the model read. If the exception was not there, a larger model cannot know it. Then change the cut, or give the section.
2. The same questions with a cut by section, and three numbers: complete, half, and how much the model reads.
3. None. Each ticket is one chunk. A cut would separate the problem from its solution.

</details>

## Your mission: direct your agent

Use a long document of your work, or the [four handbooks](example/documents) and their [questions](example/questions-long.json).

| Instead of | A person who directs says |
|------------|---------------------------|
| “Use good chunks” | “Compare by section, and by sentence giving the section. Show me the halves apart” |
| “Add overlap” | “Show me a question that fails because of a cut, and then what the overlap changes in all of them” |
| “Why is the answer incomplete?” | “Print the exact text that the model read for this question” |

**You finish when** you can say how you cut, which questions still fail, how much the model reads, and what would make you change it.

## References

1. Qu, Tu, and Bao, [Is Semantic Chunking Worth the Computational Cost?](https://arxiv.org/abs/2410.13070)
2. Microsoft, [Chunk large documents for vector search](https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-chunk-documents).
3. Smith and Troynikov, [Evaluating Chunking Strategies for Retrieval](https://research.trychroma.com/evaluating-chunking).

*Measured with our [example](example/chunks.py) and the model `BAAI/bge-small-en-v1.5`. No model wrote an answer: we look at what a model would read. We wrote the documents and the questions, and the sections are short and clear, so this result favors the cut by section. The recommendations without a source are ours.*
