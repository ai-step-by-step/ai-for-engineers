# Example: a RAG for an invented software company

Three examples, from the smallest one:

- **This folder:** four handbooks and two PDFs, 26 questions in English and Spanish, and a script for each decision of [the guide](../README.md).
- **[short-documents/](short-documents/README.md):** 49 short documents of the same company, and the searches of [Search](../search.md) and [Re-ranking](../re-ranking.md).
- **[store/](store/README.md):** a complete RAG for an invented online store, with its chat, its permissions, and attacks. You run it with a model of your choice, and it grows in three notebooks.

| Decision | Script | Step by step |
|----------|--------|--------------|
| [Extraction](../extraction.md) | [extract.py](extract.py) reads the [PDF](documents/service-limits.pdf) in four ways, and [extract_next.py](extract_next.py) reads [another one](documents/bank-transfers.pdf) | [extraction.ipynb](extraction.ipynb) |
| [Chunks](../chunks.md) | [chunks.py](chunks.py) cuts the handbooks in nine ways, and measures them with [26 questions](questions-long.json) | [chunks.ipynb](chunks.ipynb) |
| [Embeddings](../embeddings.md) | [embeddings.py](embeddings.py) compares three models, with the questions in [Spanish](questions-long-es.json) too | [embeddings.ipynb](embeddings.ipynb) |
| [Answers](../answers.md) | [answers.py](answers.py) has three prompts and a check in code. What we found when we read the answers is in [answers-read.json](answers-read.json) | [answers.ipynb](answers.ipynb) |
| [Testing](../testing.md) and [real use](../real-use.md) | [testing.py](testing.py) looks at the same answers in five ways | [testing.ipynb](testing.ipynb), [real-use.ipynb](real-use.ipynb) |
| [Storage](../storage.md) | [updates.py](updates.py) makes four changes, and updates the index in four ways | [storage.ipynb](storage.ipynb) |
| [Conversation](../conversation.md) | [talk.py](talk.py) searches the second question of [14 conversations](talks.json) | [conversation.ipynb](conversation.ipynb) |
| [Permissions](../permissions.md) | [permissions.py](permissions.py) applies them in three places | [permissions.ipynb](permissions.ipynb) |
| [Re-ranking](../re-ranking.md) | [stages.py](stages.py) orders the first results again | [re-ranking.ipynb](re-ranking.ipynb) |
| [Operation](../operation.md) | [operation.py](operation.py) causes three failures without an error | [operation.ipynb](operation.ipynb) |

Each script runs with `python3` and its name, without packages, models, or an account: the vectors, the answers, and the scores are saved. To make them again, add `--again` to the scripts that have it. [vectors.py](vectors.py) makes the vectors of the handbooks again. You need it only if you change a text, a question, or a cut.
