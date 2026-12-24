---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-24
learn: "To choose the model that makes the vectors with your own questions, in the languages of your users."
---

# Which model decides what is similar?

Your agent writes the code. You decide what to build, why, and whether it is right.

<!-- web: models -->

## What an embedding model gives you

It reads a text and gives a list of numbers, a vector. Two texts with a close meaning get close vectors, so the search compares numbers and not words. Four things follow from that:

- **“Similar” is what it learned.** It was trained with pairs of texts, in some languages and about some topics. “Refunds are allowed” and “Refunds are not allowed” are very close for most of them.
- **It does not fail with an error.** A model for English gives numbers for a question in Spanish too.
- **Each model is its own space.** You cannot compare the vectors of two models. If you change it, every document must be embedded again.
- **It has instructions.** Some models want `query:` before a question and `passage:` before a document. Read its page, and check that your library adds them.

## What we measured

The same 24 sections in English of our invented company, and the same 26 questions in English and in Spanish. We count the questions whose right section is first, and in the first three:

| Model | Numbers | English: first | English: in 3 | Spanish: first | Spanish: in 3 |
|-------|--------:|---------------:|--------------:|---------------:|--------------:|
| BGE small, English | 384 | 23 of 26 | 26 | 7 | 15 |
| MPNet base, English | 768 | 24 | 26 | 8 | 13 |
| E5 small, multilingual | 384 | 23 | 25 | **17** | **23** |

- **In English you would say that they are equal.** One question about your users changes the decision.
- **More numbers did not repair the language.** The largest vector was the worst one in Spanish, by two questions.
- **The multilingual one is not free of failures:** 3 of the 26 questions in Spanish do not bring their section. Test each language apart.

**Try it:** in [embeddings.ipynb](example/embeddings.ipynb), write a question in your language and look at the three closest sections of each model.

<!-- code: embeddings-code.json -->

Three models, two languages, and one count.

- **Each model has its rules** in `MODELS`: what it wants to read before the text, and how its vector is made.
- **The same sections and the same questions** for all of them. If not, you compare two things at once.
- **Change it:** add your own questions to both lists. Does the order of the models change?

<!-- end of code -->

## Which kind of vector

Most systems need the first row. Look at the others when a test shows the need:

| Kind | Use it when | It fails when |
|------|-------------|---------------|
| **Dense**: one vector for each text | People ask in their own words, or in another language. Start here | An exact code or name decides |
| **Sparse**: a weight for each word [[1]](#references) | Codes and technical names, next to a dense one | Questions and documents use other words. You can also use a [keyword search](search.md) |
| **Multi-vector**: one for each token [[2]](#references) | Dense finds the topic and not the detail | Memory: it needs many vectors for each text |
| **Of images** [[3]](#references) | The answer is in a diagram or in the layout of a page | It gives you the page, and the model that answers must read images |
| **For code, law, or finance** | The collection is only that, and it wins against a general one in your test | Mixed collections |

In another example, an invented store with 19 texts, one model gave us the first three kinds. With questions in English, dense and multi-vector put the right text first in 25 of 25, and multi-vector used 35 times more space. Sparse did it in 15, because customers do not use the words of the policies.

## How much space

A number takes 4 bytes. With 384 numbers, a million texts take about 1.5 GB, and with 768 about 3 GB, before the index. Two ways to reduce it, if memory is a problem and not before:

- **Fewer numbers.** Some models are trained so that you can keep only the first ones. Do it only with those.
- **Smaller numbers.** The extreme is one bit: positive or not. In our example, the right section was in the first three for 24 of 26 questions with BGE, 26 with MPNet, and only 11 with the multilingual one. So the same idea can be good for one model and bad for another.

## Where it runs

| Your case | Look at |
|-----------|---------|
| The documents may not leave your systems | A model on your computers. You operate it |
| You may send them, and you want to start soon | An API. All your documents and each question go there, and you depend on the life of that model |
| Your company already uses a cloud | The models of that cloud, if one passes your test |

First discard with facts of its page: languages, longest input, license, and size of the vector. These are examples and not a ranking, checked on 2026-12-22 in the pages of their makers:

| Model | Runs | Languages | Numbers |
|-------|------|-----------|---------|
| [BGE-M3](https://huggingface.co/BAAI/bge-m3) | Your computers | Many | 1,024 |
| [EmbeddingGemma](https://ai.google.dev/gemma/docs/embeddinggemma/model_card) | Your computers | Many | 128 to 768 |
| [Qwen3-Embedding 0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | Your computers | Many | 32 to 1,024 |
| [Cohere](https://docs.cohere.com/docs/cohere-embed) `embed-v5.0-pro` | API | Many | 256 to 2,048 |
| [Google](https://ai.google.dev/gemini-api/docs/embeddings) `gemini-embedding-2` | API | Many | Up to 3,072 |
| [OpenAI](https://developers.openai.com/api/docs/guides/embeddings) `text-embedding-3-small` | API | Many | Up to 1,536 |
| [Amazon Titan](https://docs.aws.amazon.com/bedrock/latest/userguide/titan-embedding-models.html) Text V2 | API | English, and others in preview | 256 to 1,024 |
| [Voyage](https://docs.voyageai.com/docs/embeddings) `voyage-4` | API | Many | 256 to 2,048 |

A public ranking, such as [MTEB](https://huggingface.co/spaces/mteb/leaderboard), helps you to choose three candidates. Your questions choose one.

## How to choose yours

1. **Write 20 questions of your users, in each language that they use**, with the right document of each.
2. **Take two or three models** that pass the facts of your case.
3. **Count each language apart**, first and in the first three.
4. **If two are almost equal, take the one that is easier to operate**: smaller, or the one that you already have.
5. **Save the name of the model with each vector.** One day you will change it.

## Check that you understood

Decide, and say why, before you open the answers.

1. The assistant works for the team of Mexico when they write in English, and not in Spanish. Your agent proposes to translate the documents. What do you test first?
2. Your agent changes the model and keeps the index, “because both give 384 numbers”. What happens?
3. A similarity of 0.63 is the best one for a question. Is it a good match?

<details>
<summary><b>Answers</b></summary>

1. A multilingual model with the same documents. Translating the question is another way, with one more call and its errors.
2. Nothing fails, and the search returns other texts. In our example, the right section in the first three went from 26 questions to 4.
3. You cannot know. The number depends on the model. Compare it only with the others of the same search, and use a limit only if you set it with your own questions, some without an answer.

</details>

## Your mission: direct your agent

Use documents of your work, or the [four handbooks](example/documents) with their questions in [English](example/questions-long.json) and [Spanish](example/questions-long-es.json).

| Instead of | A person who directs says |
|------------|---------------------------|
| “Use the best model” | “Our users write in Spanish and English. Compare two multilingual models and a small English one, and count each language apart” |
| “Make it more precise” | “Show me the questions whose right document is not in the first three, and what came first” |
| “Change the model” | “Build a second index, compare both with the same questions, and then switch” |

**You finish when** you can say which model you use, in which languages you tested it, which questions fail, and what would make you change it.

## References

1. Formal, Piwowarski, and Clinchant, [SPLADE: Sparse Lexical and Expansion Model for First Stage Ranking](https://arxiv.org/abs/2107.05720).
2. Khattab and Zaharia, [ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT](https://arxiv.org/abs/2004.12832).
3. Faysse et al., [ColPali: Efficient Document Retrieval with Vision Language Models](https://arxiv.org/abs/2407.01449).

*Measured with our [example](example/embeddings.py) and the models `BAAI/bge-small-en-v1.5`, `all-mpnet-base-v2`, and `multilingual-e5-small`. The collection is small and we wrote the questions in both languages, so it does not say which model is better in general. The recommendations without a source are ours.*
