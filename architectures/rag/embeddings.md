---
area: knowledge-systems
level: intermediate
last_reviewed: 2026-12-27
learn: "To choose the model that makes the vectors with your own questions, in the languages of your users."
---

# Which model decides what is similar?

A search by meaning needs a model that turns each text into a list of numbers, called an **embedding** or a vector. Texts with a close meaning get close numbers. So this model decides which pieces of your documents the assistant will read, before any answer is written.

Here are three of these models, with 24 sections of handbooks in English. Choose a question and look at how high each model puts the section with the answer. The assistant reads the first three.

<!-- web: models -->

## The question that changed the winner

<!-- moves -->

| Model | Numbers | English: first | English: in 3 | Spanish: first | Spanish: in 3 |
|-------|--------:|---------------:|--------------:|---------------:|--------------:|
| BGE small, English | 384 | 23 of 26 | 26 | 7 | 15 |
| MPNet base, English | 768 | 24 | 26 | 8 | 13 |
| E5 small, multilingual | 384 | 23 | 25 | **17** | **23** |

If you test only in English, you say that the three are almost equal, and you take any of them. Then a person writes in Spanish, and with two of them the right section stays out of the first three in about half of the questions.

- **There was no error.** A model that learned from English also gives numbers for a question in Spanish. They only mean less.
- **More numbers did not help.** In Spanish, the largest vector won one question in the first place, and lost two in the first three.
- **The multilingual one also fails.** 3 of the 26 questions in Spanish do not bring their section.

## “Similar” is what the model learned

The model was trained with pairs of texts, in some languages and about some topics. That explains three surprises that arrive later:

- **Close does not mean equal.** “Refunds are allowed” and “Refunds are not allowed” can be very close. We measured a pair like that in [Embeddings: near does not mean equal](../../concepts/language/embeddings.md).
- **Its number has no fixed meaning.** A similarity of 0.63 can be good with one model and bad with another. Compare it only with the others of the same search.
- **Each model has its own space.** The index has the vectors of one model. If the questions use another one with vectors of another size, you usually see an error. If the size is the same, there is no error, and the search returns other texts. In our example, the right section went from 26 of 26 questions to 4. You can live that day in [Operation](operation.md).

So save the name of the model with each vector. To change it, build a second index, compare the two, and then switch.

## Your questions choose

1. Write 20 questions of your users, **in each language that they use**, with the right document of each one.
2. Look at the page of each model and remove the ones that cannot do your case: languages, longest text, license, and where it runs. Some also want a word before each text, such as `query:`.
3. With two or three that stay, count each language apart: first, and in the first three.
4. If two are almost equal, take the one that is easier to operate.

A public ranking, such as [MTEB](https://huggingface.co/spaces/mteb/leaderboard), helps you to find three candidates. It does not know your documents.

<!-- code: embeddings-code.json -->

Three models, two languages, and one count.

- **Each model has its rules** in `MODELS`: what it wants to read before the text, and how its vector is made.
- **The same sections and the same questions** for all of them. If not, you compare two things at once.
- **Change it:** add your own questions to both lists. Does the order of the models change?

<!-- end of code -->

To add your own questions, open [embeddings.ipynb](example/embeddings.ipynb).

<details>
<summary><b>Where it runs, and some models to look at</b></summary>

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

</details>

<details>
<summary><b>How much memory the vectors take</b></summary>

A number takes 4 bytes. With 384 numbers, a million texts take about 1.5 GB, and with 768 about 3 GB, before the index. Two ways to reduce it, if memory is a problem and not before:

- **Fewer numbers.** Some models are trained so that you can keep only the first ones. Do it only with those.
- **Smaller numbers.** The extreme is one bit: positive or not. In our example, the right section was in the first three for 24 of 26 questions with BGE, 26 with MPNet, and only 11 with the multilingual one. So the same idea can be good for one model and bad for another.

</details>

<details>
<summary><b>Other kinds of vector: sparse, multi-vector, and of images</b></summary>

| Kind | Use it when | It fails when |
|------|-------------|---------------|
| **Dense**: one vector for each text | People ask in their own words, or in another language. Start here | An exact code or name decides |
| **Sparse**: a weight for each word [[1]](#references) | Codes and technical names, next to a dense one | Questions and documents use other words. You can also use a [keyword search](search.md) |
| **Multi-vector**: one for each token [[2]](#references) | Dense finds the topic and not the detail | Memory: it needs many vectors for each text |
| **Of images** [[3]](#references) | The answer is in a diagram or in the layout of a page | It gives you the page, and the model that answers must read images |
| **For code, law, or finance** | The collection is only that, and it wins against a general one in your test | Mixed collections |

In another example, an invented store with 19 texts, one model gave us the first three kinds. With questions in English, dense and multi-vector put the right text first in 25 of 25, and multi-vector used 35 times more space. Sparse did it in 15, because customers do not use the words of the policies.

</details>

## Decide for a museum

A museum has 900 descriptions of its works, all in French. Visitors will ask from their phones, in the language that they speak. The museum has already paid for a service, and its embedding model is strong in French and English. Your agent has tested it with 30 questions in French and 30 in English, and it is right in 58 of 60.

The opening is in three weeks. Do you take this model?

<details>
<summary><b>What we would answer</b></summary>

Not yet, and it can still be the right one. The 58 of 60 is good evidence for two languages. It says nothing about a visitor who writes in Japanese or in Arabic.

Ask the museum which languages its visitors speak. Then add 10 questions in each of the most common ones, with the same right answers. It is little work next to an opening that goes wrong. If the model passes, take it: it is already paid. If it does not, compare it with a multilingual model, or show the visitors which languages work.

If the museum says that 95% of its visitors speak French or English, opening with this model and a clear message for the others is also a good decision.

</details>

## References

1. Formal, Piwowarski, and Clinchant, [SPLADE: Sparse Lexical and Expansion Model for First Stage Ranking](https://arxiv.org/abs/2107.05720).
2. Khattab and Zaharia, [ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT](https://arxiv.org/abs/2004.12832).
3. Faysse et al., [ColPali: Efficient Document Retrieval with Vision Language Models](https://arxiv.org/abs/2407.01449).

*Measured with our [example](example/embeddings.py) and the models `BAAI/bge-small-en-v1.5`, `all-mpnet-base-v2`, and `multilingual-e5-small`. The collection is small and we wrote the questions in both languages, so it does not say which model is better in general. The recommendations without a source are ours.*
