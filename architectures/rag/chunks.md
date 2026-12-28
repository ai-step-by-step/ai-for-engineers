---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-27
learn: "To cut documents so that a rule and its condition arrive together, and to know what that costs."
---

# Where do I cut a document?

A search does not give whole documents to the model. It gives pieces, called **chunks**, and the model reads only the first few. So the place where you cut decides what arrives together.

This handbook of a payments team is cut at each sentence, and the model reads three pieces. When the bank is back, the rule for that moment does not arrive. Repair it with one join. Then try the refund of four months ago, which is harder.

<!-- web: cutter -->

<!-- moves -->

## Which cut do I choose?

**Start at the headings.** With four handbooks and 26 questions, all that the answer needs arrived for the 26, and the model read 1,454 characters. In the practice, every four sentences gives the same answers with less to read. Take it if it wins with your documents too, but it does not know where a rule ends: one new sentence moves all the cuts after it.

**If that is too much to read, use two sizes:** a sentence finds the place, and the model reads its section. It read about half, 759 characters, and lost one of the 26: how to return to normal when the bank is back. In the practice that question arrives, because there only the first sentence of a section carries its heading. So small a change moves the places, and that is why you measure.

**Be careful with half of an answer.** With each sentence alone, 9 of the 26 brought only a part of what the answer needs, such as a rule without its condition. Nothing looks wrong, and a larger model cannot know what it did not read.

**No cut joins what is far.** If the exception is in another chapter, a larger piece does not bring it. Save with the rule the number of the clause that changes it, and give both to the model. And if each item is short, such as a ticket, do not cut.

**To move cuts by hand has a danger.** You can do it until your questions are right, and repair only those questions. In our test, with five joins, the seven questions of the page are complete, and four of the seven that we set apart. A simple rule, tested with questions that you did not use to choose it, is worth more.

## How do I decide with my documents?

1. **Write 20 questions with the sentences that each answer needs**, before you cut.
2. **Start by section.** If there are no headings, by size at the end of a sentence.
3. **Count the complete answers and the halves apart.** A total hides the halves.
4. **Look at what the model reads.** A cut that wins one question and reads the double can be a bad change.
5. **Read ten chunks alone.** If a person cannot understand one, add its title and heading.

## Other documents, and all the numbers

<details>
<summary><b>The nine cuts that we measured, and the code</b></summary>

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
- **All the chunks carry the title of their document for the search.** We did not measure them without it. It can matter more for a heading that says little alone, such as “Exceptions” or “Step 3”.

These sections are short, so each one fits in the model of embeddings. If yours are longer than its maximum input, some tools cut the rest and do not tell you.

**Try it:** in [chunks.ipynb](example/chunks.ipynb), look at the text that each cut gives, and change how many pieces arrive.

<!-- code: chunks-code.json -->

The nine cuts, and the same search for all of them.

- **Each chunk has two texts.** `find` is what the search compares, and `give` is what the model reads. `find` also has the title of the document and, by sentence, its heading.
- **Complete means that each sentence that the answer needs is whole** in one of the texts that the model reads.
- **Change it:** set `SEND` to 5. Which cuts improve, and how much more does the model read?

<!-- end of code -->

</details>

<details>
<summary><b>Other ways to cut, and when each one fails</b></summary>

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

</details>

<details>
<summary><b>Contracts, tables, chats, code: where to start</b></summary>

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

</details>

<details>
<summary><b>What to save with each chunk</b></summary>

What you do not save here, you cannot filter, cite, or delete later:

| Data | Why you will need it |
|------|----------------------|
| **Document, section, and link** | To cite the source, and so that a person can open it |
| **Date and version** | To prefer the current rule, and to filter by version |
| **Who may read it** | So that the search removes what a person must not see |
| **A hash of the content** | To index again only what changed |

</details>

<details id="your-mission-direct-your-agent">
<summary><b>Your mission: do it with your documents</b></summary>

Use a long document of your work, or the [four handbooks](example/documents) and their [questions](example/questions-long.json).

| Instead of | A person who directs says |
|------------|---------------------------|
| “Use good chunks” | “Compare by section, and by sentence giving the section. Show me the halves apart” |
| “Add overlap” | “Show me a question that fails because of a cut, and then what the overlap changes in all of them” |
| “Why is the answer incomplete?” | “Print the exact text that the model read for this question” |

**You finish when** you can say how you cut, which questions still fail, how much the model reads, and what would make you change it.

</details>

## Three piles of an insurance company

Its assistant will answer from three collections, and somebody proposes the same cut for all of them, every 1,000 characters:

- **3,000 claims,** of about five lines each.
- **The policies.** Clause 12 pays for the damage of water. Clause 31 says that clause 12 does not apply to a house that is empty for 30 days.
- **The calls,** written by a program: one long text without headings.

Where do you cut each one? And which question would you write first, to see a failure?

<details>
<summary><b>What we would answer</b></summary>

- **The claims:** no cut. One claim is one chunk. A cut would separate what happened from what was paid.
- **The policies:** by clause, with its number and its title. It is not enough. Someone asks “do you pay for water damage?”, clause 12 arrives, and clause 31 does not. So save in clause 12 that 31 changes it, and give both. A piece of any size would fail here.
- **The calls:** by size, at the end of a turn, and write in each piece who speaks. We have no headings to help, so here the test matters most.

**The first question:** “My house was empty for two months, and a pipe broke. Do you pay?” It needs two clauses. Count its halves apart, because half of that answer promises money.

</details>

## References

1. Qu, Tu, and Bao, [Is Semantic Chunking Worth the Computational Cost?](https://arxiv.org/abs/2410.13070)
2. Microsoft, [Chunk large documents for vector search](https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-chunk-documents).
3. Smith and Troynikov, [Evaluating Chunking Strategies for Retrieval](https://research.trychroma.com/evaluating-chunking).

*Measured with our [example](example/chunks.py), and the cuts that you move with [your_cuts.py](example/your_cuts.py), and the model `BAAI/bge-small-en-v1.5`. No model wrote an answer: we look at what a model would read. We wrote the documents and the questions, and the sections are short and clear, so this result favors the cut by section. The recommendations without a source are ours.*
