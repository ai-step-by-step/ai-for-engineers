---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-24
learn: "To say if a system needs RAG at all, and which decisions come after a yes."
---

# How should my assistant answer from our own documents?

Your agent writes the code. You decide what to build, why, and whether it is right.

<!-- web: need -->

## A RAG is a search and a model that reads

Retrieval-augmented generation (RAG) keeps the knowledge out of the model. A search finds a few pieces of your documents for each question, and the model answers from them and says where it read it [[1]](#references). So it has a limit: **what the search does not find, the model cannot use.**

| You gain | You take on |
|----------|-------------|
| Knowledge that changes without training a model | An index that must follow each change, also when a document is deleted |
| Answers that a person can check in the source | A second place where the system can fail: the search |
| Only the documents that a person may read | Applying that rule in the search, because the model does not know who asks |

## Start with less

If everybody may read everything, and it fits in the prompt, send it all and measure. Anthropic suggested it below about 200,000 tokens [[2]](#references). Our invented software company has 49 short documents and fewer than 1,000 words: with so little, a real team would not build a search. We build one here because you can see what each decision does.

Another example, an invented store with 8 short documents, gave us a comparison. The same small model answered the same 17 questions:

| What the model received | Right answers |
|-------------------------|--------------:|
| Only the question | 7 of 17 |
| All the documents that the person may read | 14 of 17 |
| The three pieces that a search found, and checks in code | **15** of 17 |

One question of difference is not a reason to build a search. These are reasons: the documents do not fit, each answer is too slow or costs too much, or each person may read different things. The details are in [Prompting, RAG, or fine-tuning](../../decisions/prompting-rag-or-fine-tuning.md).

## The decisions of a RAG

The same system grows in three levels. Each decision has its own page, and you can start with the one that you need today.

<!-- map -->

### Prototype

One computer, one user, and documents that everybody may read.

| Decision | The question | You choose between | Look here when |
|----------|--------------|--------------------|----------------|
| [Extraction](../basic-rag/preparing-documents.md#extract-the-text) | What text is really in our files? | Reading the text of the file, recognizing it from the image, or keeping its tables as tables | A table or a scanned page never appears in an answer |
| [Chunks](../basic-rag/types-of-chunks.md) | Where do I cut a document? | By section, by size, or small to search and large to read | The answers are right, and half of the rule is missing |
| [Embeddings](../basic-rag/types-of-embeddings.md) | Which model decides what is similar? | A local model or a provider, and one language or several | The same question works in English and not in Spanish |
| [Search](search.md) | How should my assistant search for technical answers? | Exact lookup, keyword, semantic, hybrid, and filters | One kind of question fails, and the others work |
| [Answers](../basic-rag/answering-with-sources.md) | How do I know where an answer comes from? | How strict the prompt is, and what code checks before the person reads | It cites a document that does not say it |
| [Testing](../basic-rag/testing.md) | How do I prove that it works? | Real questions, their right document, and a number for each kind | A change repairs one answer, and nobody knows what it broke |

**Go on when** other people will use it, or the documents change.

### Chat

Several people, questions that follow other questions, and documents that change.

| Decision | The question | You choose between | Look here when |
|----------|--------------|--------------------|----------------|
| [Storage](../basic-rag/storing-and-updating.md) | Where do the documents live, and who updates them? | A file, the database that you have, or a search engine | It answers with the rule of last month |
| [Conversation](../basic-rag/conversation.md) | What does “and that one?” mean? | No history, the question before, or a model that completes the question | The first question works, and the second does not |
| [Real use](../basic-rag/improving.md) | How does it get better with use? | What you save of each answer, and how a person says “this is wrong” | People complain, and you cannot see what the model read |

**Go on when** not everybody may read the same, or there are several sources and teams.

### Company

Different permissions, several sources, and people who answer for it.

| Decision | The question | You choose between | Look here when |
|----------|--------------|--------------------|----------------|
| [Permissions](../basic-rag/permissions.md) | Who may read what? | A filter in the search, or a separate index for each group | An answer mentions a document that the person may not open |
| [Re-ranking](../basic-rag/search-in-stages.md) | Is a second look worth the wait? | One search, or a second model that orders the first results again | The right document is found, and not in the first places |
| [Operation](../basic-rag/operating.md) | Who answers when it fails? | Build it, or use a managed service, and what you measure each day | Nobody knows if it is worse than last week |

<!-- end of map -->

If permissions differ from the first day, start with that page, and not at the end.

## How to use a page

- **Decide first.** Each page starts with a problem. You choose, you give a reason, and then you see the evidence.
- **Prove it.** The notebook of the topic repeats the same cases, so you can change them.
- **Direct your agent.** Its [guide](../../decisions/assistant-search/AGENTS.md) has the context of the whole topic. You say what you want to build. It asks about your case, and it writes the code.

## References

1. Lewis et al., [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401). The original method also trains the model. The one of these pages uses an existing model.
2. Anthropic, [Contextual Retrieval](https://www.anthropic.com/engineering/contextual-retrieval). It is a guide figure of 2024, and not a limit.

*The cases of the first practice are examples, and nobody measured them, except where the page says it. The recommendations without a source are ours.*
