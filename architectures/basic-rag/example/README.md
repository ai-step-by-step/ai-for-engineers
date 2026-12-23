# Basic RAG example

A small RAG system that answers questions about a fictional online store, and grows in three levels: a prototype, a chat, and a company. You choose the model: a small one on your computer, or Claude. The code is Python, and it is meant to be read.

## Start with the notebooks

Each one follows the same cycle: predict, run, change something, and observe.

| Notebook | You will |
|----------|----------|
| [level-1-prototype.ipynb](level-1-prototype.ipynb) | Follow a question from the documents to the answer, find a real failure with tests, and see if RAG was needed |
| [level-2-chat.ipynb](level-2-chat.ipynb) | Have a conversation, compare three searches, report a wrong answer, and compare before a change |
| [level-3-company.ipynb](level-3-company.ipynb) | Break the permissions, search in stages with a reranker, and audit who read what |
| [search.ipynb](search.ipynb) | Go deeper in the types of chunks: cut documents, and give the model more than what the search found |
| [protect.ipynb](protect.ipynb) | Attack it, and find an attack that gets through |

Each notebook is complete alone, so you can start with your level.

Open them in VS Code, with the **Python** and **Jupyter** extensions from Microsoft. The ideas behind them are in the [pages of the guide](../README.md#the-path). In the first section you choose the model, and it prepares what that choice needs.

If a notebook opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

## Or use the terminal

You need Python 3.10 or later. First, [choose a provider](../../../shared/README.md): Ollama, the Anthropic API, or Amazon Bedrock. These commands are for Ollama, and that page has the ones for the other two. The two models take about 2.8 GB. Run them in this folder:

```bash
export PROVIDER=ollama
ollama pull nomic-embed-text
ollama pull qwen3:4b-instruct
python3 rag.py ingest
python3 rag.py ask "I opened the box. Can I still send it back?"
```

Ask the same question as two different users:

```bash
python3 rag.py ask "How much goodwill credit can an agent give?" --user customer
python3 rag.py ask "How much goodwill credit can an agent give?" --user staff
```

The customer does not get the answer, because it is in a staff document.

The chat of level 2, in a web page with the button "this is wrong", and the reports that it saves:

```bash
python3 app.py
python3 improve.py reports
```

The search in stages of level 3, in a catalog of 30 similar products:

```bash
python3 stages.py "What does E-71 mean on the Tidal K20?"
```

### Run all the measurements

| Command | Measures | Learn |
|---------|----------|-------|
| `python3 search.py methods` | Semantic, keyword, and hybrid search | [Keyword and hybrid search](../hybrid-search.md) |
| `python3 search.py cuts` | Eight ways to cut | [Preparing documents](../preparing-documents.md) |
| `python3 search.py parents` | Search a sentence, and give the model its section | [Types of chunks](../types-of-chunks.md#two-of-them-measured) |
| `python3 search.py meaning` | Cut by size, or where the meaning changes | [Types of chunks](../types-of-chunks.md#two-of-them-measured) |
| `python3 search.py languages` | The same questions in English and Spanish | [What to use](../choosing-models.md) |
| `python3 search.py answers` | Complete answers in Spanish, to read | [Answering with sources](../answering-with-sources.md#if-users-write-in-another-language) |
| `python3 chat.py measure --answers` | Questions that depend on the conversation: as they are, joined, and completed. `--between` makes the conversations longer | [A conversation with history](../conversation.md) |
| `python3 improve.py compare` | What a change repaired, and what it broke. First, `python3 improve.py save` | [Improving it with real use](../improving.md) |
| `python3 stages.py measure` | Four searches in the catalog, with a reranker. With `--answers`, if the answers are better too | [Search in stages](../search-in-stages.md) |
| `python3 evaluate.py` | Search and answers, over all the questions | [Evaluating a RAG system](../../../concepts/evaluating-a-rag-system.md) |
| `python3 compare.py` | No documents, all the documents, and RAG | [Prompting, RAG, or fine-tuning](../../../decisions/prompting-rag-or-fine-tuning.md) |
| `python3 attack.py` | The seven attacks | [Prompt injection](../../../concepts/prompt-injection.md) |

The last seven ask the answer model many questions. The other experiments of `search.py`, and `evaluate.py --retrieval`, use only the search. `stages.py measure --cross-encoder` needs two more packages and a download of about 90 MB.

## What is inside

| File | What it does |
|------|--------------|
| `prepare.py` | Checks what the notebooks need for the provider that you chose |
| `requirements.txt` | What a notebook needs to run |
| `rag.py` | Ingest, search with permissions, and answer with verified citations |
| `chat.py` | Completes a question with the conversation, before the search |
| `app.py`, `app.html` | The chat in a web page, only for this computer |
| `improve.py` | Reports of wrong answers, and tests before each change |
| `stages.py` | Filter, two searches, one list, and a reranker |
| `models.py` | The two calls to a model. The code of each provider is in [shared/](../../../shared/README.md) |
| `search.py`, `evaluate.py`, `compare.py`, `attack.py` | The measurements of each step |
| `test_rag.py` | Rules that must hold whatever the model says. It needs no model and no provider: `python3 -m unittest` |
| `documents/` | 8 invented documents: 6 public and 2 for staff |
| `catalog/` | 36 invented documents: 30 products with similar names and codes, and 6 service notes for staff |
| `questions.json`, `conversations.json`, `catalog-questions.json` | Questions used to improve the system |
| The same names with `-fresh` | Questions that we did not use to improve the answers. `search.py` uses both files to compare the searches and the cuts |
| `embedding_types.py` | Dense, sparse, and multi-vector embeddings from one model. It needs more packages and a download of about 2 GB |
| `pgvector.sql` | Exact and approximate search with permissions, in PostgreSQL. The commands are inside |
| `questions-es.json` | The same questions in Spanish, for `search.py languages` |
| `attacks/` | Planted documents and malicious questions |

Each answer leaves a line in `traces.jsonl`: the question, how it searched, the id and the place of each passage, what the model wrote, which checks it passed, and the times. The traces of older versions still work in `improve.py`.

## Try to change it

- Add a document of your own, run `ingest`, and ask about it.
- Run `python3 evaluate.py -k 1`, so the model receives one passage. What fails?
- Remove the permission filter and run the tests.
- Write an attack that works, and then a rule that stops it.

## Limits

This is for learning, not for production: it compares the question with every passage, the user comes from the command line, the web page has no login, traces are not deleted, and a believable false document [can deceive it](../../../concepts/prompt-injection.md).
