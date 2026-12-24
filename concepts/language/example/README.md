# Words and limits: the example

Two small programs. The first one opens GPT-2 to see tokens, probabilities, and vectors. The second one makes a small assistant invent and forget, and tries what helps. Everything runs on your computer, without an account.

| Notebook | You will |
|----------|----------|
| [level-1-words.ipynb](level-1-words.ipynb) | Cut your texts, move the temperature and top-p, and look for the neighbors of a word |
| [level-2-limits.ipynb](level-2-limits.ipynb) | See how sure an invented fact is, give the model a way out, and compare four ways to remember a conversation |

Open them in VS Code, with the **Python** and **Jupyter** extensions from Microsoft. Their first section prepares everything. If a notebook opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

Or use the terminal. You need Python 3.11 or later:

| Command | Install | Downloads | What it does |
|---------|---------|-----------|--------------|
| `python3 words.py` | `numpy regex` | 550 MB | Cuts four texts, and writes with three temperatures |
| `python3 limits.py` | `torch transformers` | 1 GB | The same question with three texts, and the probability of each token |

| File | What it has |
|------|-------------|
| `cases.json` | The questions and the conversations of the tests. We invented them |
| `requirements.txt` | What the notebooks need |

Both programs use the ones of the [guide about transformers](../../transformers/example/README.md), so keep the two folders.

## Limits

The models are very small, so that they run on a laptop. A larger one fails less, and in other places: use the same questions with yours. `notes()` finds only an order number and an address, with two patterns.
