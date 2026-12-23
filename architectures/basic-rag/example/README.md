# Basic RAG example

A small RAG system that answers questions about a fictional online store. You choose the model: a small one on your computer, or Claude. The code is Python, and it is meant to be read.

## Start with the notebooks

Each one follows the same cycle: predict, run, change something, and observe.

| Notebook | You will |
|----------|----------|
| 1. [build.ipynb](build.ipynb) | Follow a question from the documents to the answer, and break the system on purpose |
| 2. [search.ipynb](search.ipynb) | Cut documents, compare vectors, and measure three kinds of search |
| 3. [evaluate.ipynb](evaluate.ipynb) | Find out if it works, repair a real failure, and see if RAG was needed |
| 4. [protect.ipynb](protect.ipynb) | Attack it, and find an attack that gets through |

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

### Run all the measurements

| Command | Measures | Learn |
|---------|----------|-------|
| `python3 search.py methods` | Semantic, keyword, and hybrid search | [Embeddings and semantic search](../embeddings-and-search.md) |
| `python3 search.py cuts` | Eight ways to cut | [Preparing documents](../preparing-documents.md) |
| `python3 search.py parents` | Search a sentence, and give the model its section | [Preparing documents](../types-of-chunks.md#two-of-them-measured) |
| `python3 search.py meaning` | Cut by size, or where the meaning changes | [Preparing documents](../types-of-chunks.md#two-of-them-measured) |
| `python3 search.py languages` | The same questions in English and Spanish | [What to use](../choosing-models.md) |
| `python3 search.py answers` | Complete answers in Spanish, to read | [Answering with sources](../answering-with-sources.md#if-users-write-in-another-language) |
| `python3 evaluate.py` | Search and answers, over all the questions | [Evaluating a RAG system](../../../concepts/evaluating-a-rag-system.md) |
| `python3 compare.py` | No documents, all the documents, and RAG | [Prompting, RAG, or fine-tuning](../../../decisions/prompting-rag-or-fine-tuning.md) |
| `python3 attack.py` | The seven attacks | [Prompt injection](../../../concepts/prompt-injection.md) |

The last four ask the answer model many questions. The other experiments of `search.py`, and `evaluate.py --retrieval`, use only the search.

## What is inside

| File | What it does |
|------|--------------|
| `prepare.py` | Checks what the notebooks need for the provider that you chose |
| `requirements.txt` | What a notebook needs to run |
| `rag.py` | Ingest, search with permissions, and answer with verified citations |
| `models.py` | The two calls to a model. The code of each provider is in [shared/](../../../shared/README.md) |
| `search.py`, `evaluate.py`, `compare.py`, `attack.py` | The measurements of each step |
| `test_rag.py` | Rules that must hold whatever the model says: `python3 -m unittest` |
| `documents/` | 8 invented documents: 6 public and 2 for staff |
| `questions.json` | Questions used to improve the system |
| `questions-fresh.json` | Questions used only to check it at the end |
| `embedding_types.py` | Dense, sparse, and multi-vector embeddings from one model. It needs more packages and a download of about 2 GB |
| `pgvector.sql` | Exact and approximate search with permissions, in PostgreSQL. The commands are inside |
| `questions-es.json` | The same questions in Spanish, for `search.py languages` |
| `attacks/` | Planted documents and malicious questions |

Each answer leaves a line in `traces.jsonl` with the question, the passages, and what the model wrote.

## Try to change it

- Add a document of your own, run `ingest`, and ask about it.
- Run `python3 evaluate.py -k 1`, so the model receives one passage. What fails?
- Remove the permission filter and run the tests.
- Write an attack that works, and then a rule that stops it.

## Limits

This is for learning, not for production: it compares the question with every passage, the user comes from the command line, traces are not deleted, and a believable false document [can deceive it](../../../concepts/prompt-injection.md).
