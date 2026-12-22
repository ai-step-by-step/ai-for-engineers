# Basic RAG example

A small RAG system that answers questions about a fictional online store. It runs on your computer, in Python without extra packages, and the code is meant to be read.

## Start with the notebook

Open [build.ipynb](build.ipynb) in VS Code, with the **Python** and **Jupyter** extensions from Microsoft. Its first section prepares everything: the environment, the package it needs, and the models.

If it opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

## Or use the terminal

You need Python 3.10 or later and [Ollama](https://ollama.com), running. The two models take about 2.8 GB. Run the commands in this folder:

```bash
ollama pull nomic-embed-text
ollama pull qwen3:4b
python3 rag.py ingest
python3 rag.py ask "I opened the box. Can I still send it back?"
```

Ask the same question as two different users:

```bash
python3 rag.py ask "How much goodwill credit can an agent give?" --user customer
python3 rag.py ask "How much goodwill credit can an agent give?" --user staff
```

The customer does not get the answer, because it is in a staff document.

## Follow the path

| Step | Run | Learn |
|------|-----|-------|
| 1. Build | [build.ipynb](build.ipynb), a notebook to run and break the system step by step | [Basic RAG](../README.md) |
| 2. Evaluate | `python3 evaluate.py` | [Evaluating a RAG system](../../../concepts/evaluating-a-rag-system.md) |
| 3. Decide | `python3 compare.py` | [Prompting, RAG, or fine-tuning](../../../decisions/prompting-rag-or-fine-tuning.md) |
| 4. Protect | `python3 attack.py` | [Prompt injection](../../../concepts/prompt-injection.md) |

Steps 2 to 4 ask the model many questions, so they can take several minutes. `python3 evaluate.py --retrieval` tests only the search and takes seconds.

## What is inside

| File | What it does |
|------|--------------|
| `build.ipynb` | The guided exercise, with its saved results. It prepares its own environment |
| `requirements.txt` | What the notebook installs. The scripts need nothing |
| `rag.py` | Ingest, search with permissions, and answer with verified citations |
| `models.py` | The two calls to a model. To use another provider, change only this file |
| `evaluate.py`, `compare.py`, `attack.py` | The measurements of each step |
| `test_rag.py` | Rules that must hold whatever the model says: `python3 -m unittest` |
| `documents/` | 8 invented documents: 6 public and 2 for staff |
| `questions.json` | Questions used to improve the system |
| `questions-fresh.json` | Questions used only to check it at the end |
| `attacks/` | Planted documents and malicious questions |

Each answer leaves a line in `traces.jsonl` with the question, the passages, and what the model wrote.

## Try to change it

- Add a document of your own, run `ingest`, and ask about it.
- Run `python3 evaluate.py -k 1`, so the model receives one passage. What fails?
- Remove the permission filter and run the tests.
- Write an attack that works, and then a rule that stops it.

## Limits

This is for learning, not for production: it compares the question with every passage, the user comes from the command line, traces are not deleted, and a believable false document [can deceive it](../../../concepts/prompt-injection.md).
