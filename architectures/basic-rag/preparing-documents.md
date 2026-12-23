---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-23
learn: "To turn files into chunks that make sense alone, and to see when a cut breaks a rule."
---

# Preparing documents: from files to chunks

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/chunking-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/chunking-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/chunking-dark.svg">
  <img src="assets/chunking-light.svg" width="100%" alt="Four steps. Extract: files become clean text. Chunk: the text is cut at its sections. Add context: the title goes inside each chunk. Add metadata: source, access, and date.">
</picture>

**Before you start:** read [How RAG works](README.md).

**In short:** a chunk is the unit that the search finds and the model reads. Cut where the meaning ends, give each chunk the context that it loses, and save who may read it. A fact that was cut in two is hard to repair later: more chunks can bring both halves, but not each time.

## Extract the text

The search works on text, and most documents are not text. Look at what comes out before you do anything else, because a bad extraction does not give an error: it gives bad answers.

| Source | What gets lost | What to do |
|--------|----------------|------------|
| **PDF** | Order of columns, headers repeated on each page, tables | Try your extractor with your ten worst files. For scanned pages, you need text recognition (OCR) |
| **Tables** | Which column each number belongs to | Write each row as text with its headers: "Plan: basic. Price: 10" |
| **Web pages, wikis** | Structure, among menus and footers | Keep the headings, remove what repeats |
| **Images, diagrams** | Everything | Describe them in text, or use a model that embeds images |

Also remove what must not be found: drafts, old versions, and copies. Two versions of a policy are a contradiction that the model cannot resolve.

## Cut the text

| Way | How | Fits when | Trade-off |
|-----|-----|-----------|-----------|
| **By structure** | At headings, list items, or functions | The documents have a clear structure | Sections of very different sizes |
| **By size** | Every N tokens, better at the end of a sentence | Transcripts, or text without headings | It cuts ideas |
| **By structure, then by size** | Sections, and only the long ones are cut again | Most real collections | A little more code |
| **By meaning** | Where the embedding of the text changes | Long text that changes topic without headings, and only if it wins in your test | More calls, and results that are harder to explain |
| **Small to search, large to read** | Search a sentence or a paragraph, and give the model its section | Precise questions whose answer needs the text around it | Two levels to keep in sync |
| **No cut** | The document is the chunk | Short items: a question with its answer, a product, a ticket | A long one gives a mix of topics |

**Overlap** repeats the end of a chunk at the start of the next. It is insurance against a cut in the wrong place, paid with repeated text.

For your documents, look at [Types of chunks](types-of-chunks.md): which one to use for contracts, transcripts, tables, or code, and with which size.

<!-- web: chunks -->

## What we measured

25 questions with a known answer, over the 8 documents of the example, with the 3 closest chunks. "Complete" means that the whole section with the answer reached the model:

| Cut | Chunks | Complete | Characters that the model read |
|-----|-------:|---------:|-------------------------------:|
| **By section** | 22 | **25 of 25** | **449** |
| Every 80 characters | 40 | 12 of 25 | 283 |
| Every 160 | 21 | 19 of 25 | 503 |
| Every 160, overlap of 40 | 26 | 23 of 25 | 495 |
| Every 320 | 12 | 23 of 25 | 825 |
| Every 320, overlap of 80 | 12 | 24 of 25 | 879 |
| Every 640: nearly the whole document | 8 | 25 of 25 | 1,319 |

"Read" includes the title that each chunk carries, so three chunks of 160 can add up to more than 480.

- **Structure won, and with less text.** It gives the complete section each time by definition, because our unit is the section. What matters is that the model read a third of what it needed with chunks of 640 characters.
- **Overlap helped small chunks.** With 160 characters, from 19 to 23 complete, and the model read the same amount.
- **Larger chunks also work**, but the model reads three times more. With ten documents it does not matter. With a long context and many questions, it does.

These documents are short, with clear headings and sections of about 150 characters, so this result favors structure and says nothing about long sections. Run it with yours: `python3 search.py cuts`, in [example/](example/README.md). In a larger study, chunks of about 200 tokens without overlap did well, and the usual large ones, of 800 with an overlap of 400, did worse [[1]](#references).

**Limits to know:** an embedding model has a maximum input, and some tools cut the rest without telling you. Your longest chunk must be shorter. A token is often about 4 characters in English, and fewer in other languages.

**Try it:** in section 1 of [level-1-prototype.ipynb](example/level-1-prototype.ipynb), cut a document yourself and see which rule breaks.

## Give the chunk its context

"The item must be unused" is clear under its heading. Alone, it could be about anything. So put the title and the heading **inside** the text that you embed:

```python
text = f"{meta['title']}. {heading}\n{body}"
```

In our example it did not change the result, because each section is clear alone: 25 of 25, with and without. It matters more when sections depend on their document, such as "Exceptions" or "Step 3". A stronger version asks a model to write one or two sentences of context for each chunk [[2]](#references). Another one, *late chunking*, gives the complete document to the embedding model and cuts later, so each vector knows the text around it. It needs a model with a long input, and access to the vectors of each token [[3]](#references). Use either of them only if the title is not enough in your test.

## Save the metadata

What you do not save here, you cannot filter, cite, or delete later:

| Field | Example | Used for |
|-------|---------|----------|
| `id` | `returns#Opened items` | Citing, and replacing it when the document changes. Add a number if a long section gives several chunks |
| `access` | A list of groups: `{public}`, `{hr, legal}` | The permission filter |
| `updated` | `2026-12-01` | Preferring the current version, and showing the date |
| `source` | Path or URL | A link that a person can open |
| `language`, `product` | `en`, `kettle` | Filters that make the search easier |
| `hash` | Of the content, the permissions, the cut, and the embedding model | Indexing only what changed |

If a document has no access data, stop and give an error. The example does: a document that nobody classified must not be public by accident.

## Architecture decision: how to cut?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **By section** | People wrote the documents with headings | It depends on good headings | Sections are longer than the input of the model, or mix topics |
| **By section, with a maximum size** | Mixed documents | Two rules to maintain | Right chunks arrive, but without the sentence before |
| **Small chunk to search, large to read** | Precise questions that need the context around the answer | Two levels to keep in sync | It gives the same recall as sections, so it adds nothing |
| **Context written by a model** | Chunks that are not clear alone, although you added the title | One call for each chunk, again when it changes | The title alone gives the same recall |

**A starting point:** by section, with the title inside, and a maximum of a few hundred tokens. Read 20 random chunks: if a person cannot understand one alone, the search cannot either.

**Signs in production:** answers that are right but incomplete, the same document in all the results, or chunks that start in the middle of a sentence.

## Ask your agent

```text
Read architectures/basic-rag/preparing-documents.md in github.com/ai-systems-atlas/ai-for-engineers.
Take three documents from [folder]. Show me the text that you extract, and the chunks that you would make.
Mark each rule that was cut in two, and each chunk that is not clear when it is read alone.
Do not index anything yet.
```

**Check its work:** read five chunks without opening the document. If you do not know what one is about, the search will not know either.

## Check that you understood

1. A policy says "14 days" in one chunk and "only if undamaged" in the next. What will the user read?
2. Your documents are transcripts of calls. Which cut would you try first?
3. You add a field `department` to filter. What do you have to do with the documents already indexed?

<details>
<summary><b>Answers</b></summary>

1. Probably "yes, within 14 days", without the condition, and with a real source. It is worse than "not found".
2. By size, at the end of a turn or a sentence, with some overlap. Structure does not exist there.
3. Add it to each one. The text did not change, so you do not need new embeddings if your store lets you update the metadata alone.

</details>

## References

1. Smith and Troynikov, [Evaluating Chunking Strategies for Retrieval](https://research.trychroma.com/evaluating-chunking). Published by Chroma, which makes a vector database.
2. Anthropic, [Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval).
3. Günther et al., [Late Chunking: Contextual Chunk Embeddings Using Long-Context Embedding Models](https://arxiv.org/abs/2409.04701).

---

**Level 1.** Previous: [How RAG works, and when to use it](README.md) · Next: [Embeddings and semantic search](embeddings-and-search.md)
