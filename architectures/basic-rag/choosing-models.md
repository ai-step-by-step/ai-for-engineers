---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-23
learn: "To choose the two models of the system, and to test them with your questions."
---

# What to use: choosing the models

<picture>
  <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="assets/choosing-tall-dark.svg">
  <source media="(max-width: 700px)" srcset="assets/choosing-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/choosing-dark.svg">
  <img src="assets/choosing-light.svg" width="100%" alt="Two choices. The embedding model decides what is found, and changing it means indexing again. The answer model decides how it is written, and you can change it any day.">
</picture>

**Before you start:** read [Embeddings and semantic search](embeddings-and-search.md).

**In short:** a RAG system uses two models, and you choose them separately. Choose the embedding model first and with more care, because changing it means indexing everything again. Then use the simplest answer model that passes your tests.

## The embedding model

First, the type. Most projects need a **dense** one for text, and the rest of this page is about them. Look for another only if you have one of these reasons, and read [when to use each type](types-of-embeddings.md):

| Your reason | Look for | Examples |
|-------------|----------|----------|
| Exact codes and names fail | BM25 first, and then a sparse model | BGE-M3, SPLADE |
| Dense finds the topic and not the detail | A reranker first, and then a multi-vector model | BGE-M3, ColBERT |
| The answer is in images or in the layout | A multimodal model | Cohere `embed-v5.0-pro`, Google `gemini-embedding-2`, Voyage `voyage-multimodal-3.5`, ColPali |
| The collection is only code, law, or finance | A specialized model, compared with a general one | Voyage `voyage-code-4`, `voyage-law-2`, `voyage-finance-2` |

The same model can be served in one place with less than it can do: with Ollama, BGE-M3 gives only the dense vector.

Then discard with the facts of each model's page, and then measure the ones that remain.

| Question | Why it can discard a model |
|----------|----------------------------|
| **In which languages do users ask, and are the documents written?** | Many small models are mainly English |
| **Where may the text go?** | With an API, all your documents and each question leave your systems |
| **How long is your longest chunk?** | The input has a limit |
| **How many vectors will you store?** | The size of the vector multiplies the memory |
| **What does its license allow?** | "Open" weights can have conditions |

Options from different makers, in alphabetical order. Checked on 2026-12-22 on their pages [[1]](#references):

| Model | Where it runs | Languages | Numbers | Maximum input, in tokens |
|-------|---------------|-----------|---------|--------------------------|
| BGE-M3 | Your computers | Multilingual | 1,024 | 8,192 |
| Cohere `embed-v5.0-pro`, `-fast` | API | Multilingual | 256 to 2,048 | 128,000 |
| EmbeddingGemma | Your computers | Multilingual | 128 to 768 | 2,048 |
| Google `gemini-embedding-2` | API | Multilingual | Up to 3,072 | 8,192 |
| Nomic `nomic-embed-text-v1.5` | Your computers, or API | English | 64 to 768 | 8,192 |
| OpenAI `text-embedding-3-small` | API | Multilingual | Up to 1,536 | 8,192 |
| Qwen3-Embedding 0.6B | Your computers | Multilingual | 32 to 1,024 | 32,000 |
| Titan Text Embeddings V2 | API | English, others in preview | 256 to 1,024 | 8,192 |
| Voyage `voyage-4` | API | Multilingual | 256 to 2,048 | 32,000 |

<!-- web: models -->

It is not a complete list, and it does not say which is best. The Anthropic API has no embedding model, so with Claude you choose another for the search.

## Measure with your questions

Public rankings, such as [MTEB](https://huggingface.co/spaces/mteb/leaderboard), compare models on public texts. Yours are different. We ran three models that work on a laptop, with the same 25 questions in English and in Spanish. The documents are in English:

| Model | English, first place | English, first 3 | Spanish, first place | Spanish, first 3 |
|-------|---------------------:|-----------------:|---------------------:|-----------------:|
| Nomic Embed Text v1.5 | 24 of 25 | 25 of 25 | **7 of 25** | **13 of 25** |
| EmbeddingGemma | 24 of 25 | 25 of 25 | 23 of 25 | 25 of 25 |
| BGE-M3 | 25 of 25 | 25 of 25 | 25 of 25 | 25 of 25 |
| Keyword search, to compare | 20 of 25 | 22 of 25 | 5 of 25 | 7 of 25 |

In English you would say that the three are the same. **One question about your users changes the decision.** And nothing fails with an error: the Spanish user receives a "not found", or an answer from the wrong chunk.

There are two repairs: a multilingual model, or translating each question before the search, which adds a call and its errors. And finding the chunk is only half: see [the answers in another language](answering-with-sources.md#if-users-write-in-another-language).

It is a small, easy collection, so it does not say which model is better in general. Repeat it with yours:

```bash
PROVIDER=ollama EMBED_MODEL=bge-m3 python3 search.py languages
```

**The instructions of the model are part of the model.** Nomic expects `search_query:` before a question, and `search_document:` before a chunk. EmbeddingGemma expects `task: search result | query:` and `title: none | text:`. Read its page, and check that your library adds them.

## The answer model

Its work here is narrow: read a few chunks and write some sentences. In our example `qwen3:4b-instruct`, a model of 4 billion parameters on a laptop, answered 16 of 17 questions right, and our checks rejected one of the 16. The one that failed asked for a deduction: the documents list the countries with delivery, and it did not conclude that Germany is not one of them.

| Check | How |
|-------|-----|
| **It stays in the chunks** | Questions whose answer is well known, but different in your documents |
| **It says "not found"** | Questions without an answer |
| **It copies numbers and names well** | Compare them in code |
| **It joins two chunks, and applies a rule to a case** | "I bought it 40 days ago. Can I return it?" Small models fail more here |
| **Its time is acceptable** | Measure the slow 5%, not only the mean |
| **It may receive your data** | Contract, region, and retention |

The example runs with Ollama, the Anthropic API, or Amazon Bedrock, with [the same code](../../shared/README.md). Keep that separation in yours: the answer model is the part that changes most often, and it does not need a new index.

## Architecture decision: where do the models run?

| Option | Fits when | Trade-off | Change it when |
|--------|-----------|-----------|---------------------|
| **APIs for both** | You may send the documents, and you want to start soon | You depend on a provider, its limits, and the end of life of its models | The data may not leave, or the limits stop you |
| **Your own embeddings, answers from an API** | Indexing a large collection again must not depend on anyone | You operate one small model, and the chunks of each question still leave | Not even those chunks may leave |
| **Both on your own computers** | The data may not leave | You operate everything, and large models need special hardware | The quality is not enough for the hard questions |
| **Both in your cloud account** | Your company already approved that cloud | Only the models that it offers in your region | A model that you need is not there |

**A starting point:** choose the embedding model with 25 real questions in the languages of your users. For answers, start with a capable model, make the system work, and then try a smaller one with the same questions.

**Pin the version.** Save the exact name of both models with each answer. A name such as "latest" changes your system on a day that you did not choose.

**Signs in production:** the same question starts to have another answer and nobody changed anything, the provider announces the end of a model, or the answers in one language get worse than in the others.

## Ask your agent

```text
Read architectures/basic-rag/choosing-models.md in github.com/ai-systems-atlas/ai-for-engineers.
Find three embedding models for my case: [languages, length of the chunks, where they may run].
Read the page of each maker today, and give me the link for the license, the languages, and the input size.
Then test them with my questions in [file], and show me the right chunks and the time.
```

**Check its work:** open the links: the memory of a model about other models is often old. Decide with the test of your questions, not with a public ranking.

## Check that you understood

1. Your retrieval finds the right chunk in 60% of the questions. Does a better answer model help?
2. A new embedding model is first in a ranking. What do you do before you use it?
3. Documents in English, users in Spanish. Name two solutions.

<details>
<summary><b>Answers</b></summary>

1. Little. In the other 40% it does not have the text. Repair the search.
2. Check its languages, input, license, and where it runs. Then build a second index and compare both with your questions.
3. A multilingual embedding model, or translating the question before the search. The first has fewer parts.

</details>

## References

1. Pages of the makers: [BGE-M3](https://huggingface.co/BAAI/bge-m3), [Cohere](https://docs.cohere.com/docs/cohere-embed), [EmbeddingGemma](https://ai.google.dev/gemma/docs/embeddinggemma/model_card), [Google](https://ai.google.dev/gemini-api/docs/embeddings), [Nomic](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5), [OpenAI](https://developers.openai.com/api/docs/guides/embeddings), [Qwen](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B), [Amazon Titan](https://docs.aws.amazon.com/bedrock/latest/userguide/titan-embedding-models.html), [Voyage AI](https://docs.voyageai.com/docs/embeddings) and its [multimodal models](https://docs.voyageai.com/docs/multimodal-embeddings).

---

**Reference for all levels.** Back to [the path](README.md#the-path)
