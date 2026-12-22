# Data extraction example

A small system that turns the invoices of the suppliers of a fictional store into records, and sends the doubtful ones to a person. It runs on your computer, in Python without extra packages, and the code is meant to be read.

## Start with the notebooks

Each one follows the same cycle: predict, run, change something, and observe.

| Notebook | You will |
|----------|----------|
| 1. [build.ipynb](build.ipynb) | Go from a text to a record, find one that is valid and false, and see why the model should not correct itself |
| 2. [evaluate.ipynb](evaluate.ipynb) | Count the errors that nobody sees, stop them, and compare the model with patterns |

Open them in VS Code, with the **Python** and **Jupyter** extensions from Microsoft. The first section prepares everything: the environment, the package it needs, and the model.

If a notebook opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

## Or use the terminal

You need Python 3.10 or later and [Ollama](https://ollama.com), running. The model takes about 2.5 GB. Run the commands in this folder:

```bash
ollama pull qwen3:4b
python3 extract.py invoices/e02.txt
python3 extract.py invoices/e05.txt
```

The first one is accepted. The second one goes to a person, because the supplier made a mistake in the sum.

### Run all the measurements

| Command | Measures |
|---------|----------|
| `python3 evaluate.py` | The 14 invoices used to improve the system. It can take several minutes |
| `python3 evaluate.py --expected expected-fresh.json` | The 6 invoices used only to check it |
| `python3 rules.py` | All of them, with patterns and without a model. It is immediate |

The results are explained in [Data extraction](../README.md), in "What happened in the example".

## What is inside

| File | What it does |
|------|--------------|
| `extract.py` | The schema, the instructions, and the checks |
| `models.py` | The call to a model. To use another provider, change only this file |
| `rules.py` | The same job with patterns |
| `evaluate.py` | Compares with the expected record and counts the silent errors |
| `test_extract.py` | Rules that must hold whatever the model writes: `python3 -m unittest` |
| `invoices/` | 20 invented messages. Some are not invoices, and one gives orders to the model |
| `expected.json`, `expected-fresh.json` | The correct records, and if they can be used without a person |
| `prepare.py`, `requirements.txt` | What the notebooks need. The scripts need nothing |

## Try to change it

- Add an invoice of your own, with its expected record.
- Remove `null` from the currencies. What does the model write in `e07`?
- Use the patterns first, and the model only when they fail.
- Add the discount as a field, so that `f03` can be used.

## Limits

This is for learning, not for production: it reads text and not images or PDF files, the date check does not know which country the supplier is from, it does not compare the invoice with an order, and the review is only a list of reasons.
