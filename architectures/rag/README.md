---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-27
learn: "To say if a system needs RAG at all, and which decisions come after a yes."
---

# How should my assistant answer from our own documents?

A model learned from public texts, and it does not know how your company works. For that, somebody must give it the right information with each question. There are several ways, and a search in your documents, called **RAG**, is only one of them.

<!-- moves -->

Here are five questions that people ask the same assistant. The first one is solved. Where should the answer of the others come from?

<!-- web: need -->

## A RAG is a search and a model that reads

Retrieval-augmented generation (RAG) keeps the knowledge out of the model. A search finds a few pieces of your documents for each question, and the model answers from them and says where it read it [[1]](#references). So it has a limit: **what the search does not find, the model cannot use.**

| You gain | You take on |
|----------|-------------|
| Knowledge that changes without training a model | An index that must follow each change, also when a document is deleted |
| Answers that a person can check in the source | A second place where the system can fail: the search |
| Only the documents that a person may read | Applying that rule in the search, because the model does not know who asks |

## Start with less

If everybody may read everything, and it fits in the prompt, send it all and measure. Anthropic suggested it below about 200,000 tokens [[2]](#references).

We compared it in an invented store with 8 short documents. The same small model answered the same 17 questions:

| What the model received | Right answers |
|-------------------------|--------------:|
| Only the question | 7 of 17 |
| All the documents that the person may read | 14 of 17 |
| The three pieces that a search found, and checks in code | **15** of 17 |

One question of difference is not a reason to build a search. These are reasons: the documents do not fit, each answer is too slow or costs too much, or each person may read different things. The details are in [Prompting, RAG, or fine-tuning](../../decisions/prompting-rag-or-fine-tuning.md).

The pages of this guide use an invented software company, which has 49 short documents and fewer than 1,000 words, and four handbooks. With so little, a real team would not build a search. We build one because in a small collection you can see what each decision does.

## The decisions of a RAG

The same system grows in three levels. Each decision has its own page. If this is new for you, follow the order. If you already have a RAG, look in the last column for what happens to you.

<!-- map -->

### Prototype

One computer, one user, and documents that everybody may read.

| Decision | The question | You choose between | Look here when |
|----------|--------------|--------------------|----------------|
| [Extraction](extraction.md) | What text is really in our files? | Reading the text of the file, recognizing it from the image, or keeping its tables as tables | A table or a scanned page never appears in an answer |
| [Chunks](chunks.md) | Where do I cut a document? | By size, by section, or small to search and large to read | The answers are right, and half of the rule is missing |
| [Embeddings](embeddings.md) | Which model decides what is similar? | A local model or a provider, and one language or several | The same question works in English and not in Spanish |
| [Search](search.md) | How should my assistant search for technical answers? | Exact lookup, keyword, semantic, hybrid, and filters | One kind of question fails, and the others work |
| [Answers](answers.md) | How do I know where an answer comes from? | How strict the prompt is, and what code checks before the person reads | It cites a document that does not say it |
| [Testing](testing.md) | How do I prove that it works? | Real questions, their right document, and a number for each kind | A change repairs one answer, and nobody knows what it broke |

**Go on when** other people will use it, or the documents change.

### Chat

Several people, questions that follow other questions, and documents that change.

| Decision | The question | You choose between | Look here when |
|----------|--------------|--------------------|----------------|
| [Storage](storage.md) | Where do the documents live, and who updates them? | A file, the database that you have, or a search engine | It answers with the rule of last month |
| [Conversation](conversation.md) | What does “and that one?” mean? | No history, the question before, or a model that completes the question | The first question works, and the second does not |
| [Real use](real-use.md) | How does it get better with use? | What you save of each answer, and how a person says “this is wrong” | People complain, and you cannot see what the model read |

**Go on when** not everybody may read the same, or there are several sources and teams.

### Company

Different permissions, several sources, and people who answer for it.

| Decision | The question | You choose between | Look here when |
|----------|--------------|--------------------|----------------|
| [Permissions](permissions.md) | Who may read what? | A filter in the search, or a separate index for each group | An answer mentions a document that the person may not open |
| [Re-ranking](re-ranking.md) | Is a second look worth the wait? | One search, or a second model that orders the first results again | The right document is found, and not in the first places |
| [Operation](operation.md) | Who answers when it fails? | Build it, or use a managed service, and what you measure each day | Nobody knows if it is worse than last week |

<!-- end of map -->

If permissions differ from the first day, start with that page, and not at the end.

## What you will find in each page

- **Something to look at and move**, with the texts and the numbers of an example that we ran.
- **A case of another field**, in most pages, such as a museum or a clinic. You decide with what you saw, and then you can read what we would answer.
- **A notebook**, to change the example.
- **A [guide for your agent](AGENTS.md)**, one for all the pages. You say what you want to build. It asks about your case, and it writes the code.

## References

1. Lewis et al., [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401). The original method also trains the model. The one of these pages uses an existing model.
2. Anthropic, [Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval). It is a guide figure of 2024, and not a limit.

*The five questions of the practice are examples. The document about payment-service that the search brings is from our search, and the rest was not measured. The recommendations without a source are ours.*
