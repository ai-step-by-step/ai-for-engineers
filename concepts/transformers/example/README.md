# Transformers: the example

Small programs to look inside a transformer, create one, and adapt one. The code is Python, and it is meant to be read. Everything runs on your computer, without a graphics card and without an account.

## Start with the notebooks

Each one follows the same cycle: predict, run, change something, and observe.

| Notebook | You will |
|----------|----------|
| [level-1-understand.ipynb](level-1-understand.ipynb) | Follow a sentence through 12 layers, turn off a head, read what a chat really sends, and find where a long context fails |
| [level-2-create.ipynb](level-2-create.ipynb) | Train a small transformer, take out its attention, ask it what it never read, and do one task in five ways |

Open them in VS Code, with the **Python** and **Jupyter** extensions from Microsoft. Their first section prepares everything. If a notebook opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

## Or use the terminal

You need Python 3.11 or later. Install only what you use:

| Command | Install | Downloads | What it does |
|---------|---------|-----------|--------------|
| `python3 transformer.py "The capital of France is"` | `numpy regex` | 550 MB | GPT-2, with its favorite tokens after each layer |
| `python3 small.py` | `torch` | Nothing | Trains a transformer in some seconds, and uses it |
| `python3 real.py "How do I return a lamp?"` | `torch transformers` | 2 GB | The same question to a model before and after it learned to follow instructions |
| `python3 adapt.py` | `torch transformers` | 1.1 GB | One task in six ways, with LoRA |

| File | What it has |
|------|-------------|
| `messages.json` | 100 messages to learn and 40 for the test, with the team of each one. We invented them |
| `prepare.py`, `requirements.txt` | What the notebooks need |

## Limits

These are examples to learn. `transformer.py` gives the next token, and does not write a complete text: it has no cache, so each token would read everything again. The models are very small: a larger one answers better, and it has the same parts.
