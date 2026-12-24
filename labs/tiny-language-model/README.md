# Lab: a tiny language model

A language model of about 100 lines, in Python without extra packages. It learns from 61 sentences about a fictional store, and you can read everything that it knows. It writes good sentences, and also false ones, for reasons that you can see.

Follow [lab.ipynb](lab.ipynb): predict, run, change something, and observe. Only its last sections need a real model, which runs on your computer with [Ollama](https://ollama.com).

Open it in VS Code, with the **Python** and **Jupyter** extensions from Microsoft. Its first section prepares everything. If it opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

Or use the terminal, in this folder: `python3 tiny.py "the kettle has a"`.

| File | What it does |
|------|--------------|
| `tiny.py` | Cuts the text in pieces, counts, and writes |
| `text.txt` | All that the model reads |
| `test_tiny.py` | What the lab says, as tests: `python3 -m unittest` |
| `models.py` | Asks a real model for its probabilities. It uses Ollama, and not [another provider](../../shared/README.md), because the lab needs those numbers |
| `prepare.py`, `requirements.txt` | What the notebook needs |

The ideas are explained in [How a language model writes](../../concepts/language/how-a-language-model-writes.md).

## Limits

It is not a small version of a modern model: it counts words, and a modern model learns with a neural network. They share the task, which is to give a probability to what comes next, and not the way to solve it.
