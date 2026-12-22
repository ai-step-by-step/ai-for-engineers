# Message desk example

A small desk for the messages of a fictional online store: it decides what each message is, does the work in saved steps, and asks a person when it should not decide alone. You choose the model: a small one on your computer, or Claude. The code is Python, and it is meant to be read.

## Start with the notebooks

Each one follows the same cycle: predict, run, change something, and observe.

| Notebook | You will |
|----------|----------|
| 1. [build.ipynb](build.ipynb) | Follow a message from start to end, stop the computer in the worst moment, and continue |
| 2. [evaluate.ipynb](evaluate.ipynb) | Count the messages that go to the wrong place, and compare the model with simple words |

Open them in VS Code, with the **Python** and **Jupyter** extensions from Microsoft. In the first section you choose the model, and it prepares what that choice needs.

If a notebook opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

## Or use the terminal

You need Python 3.10 or later. First, [choose a provider](../../../shared/README.md): Ollama, the Anthropic API, or Amazon Bedrock. These commands are for Ollama, and that page has the ones for the other two. The model takes about 2.5 GB. Run them in this folder:

```bash
export PROVIDER=ollama
ollama pull qwen3:4b-instruct
python3 desk.py receive m1 ana "The blue mug arrived, but it is not for me. I want my money back."
python3 desk.py work
python3 desk.py approve m1
python3 desk.py work
python3 desk.py history m1
```

The first `work` stops and waits for the approval. You can close the terminal there and continue another day. To start again from zero, delete `desk.db`.

### Run all the measurements

| Command | Measures |
|---------|----------|
| `python3 evaluate.py` | The route of the 22 messages used to improve the desk |
| `python3 evaluate.py --complete` | The same messages, from the text to the action |
| `python3 evaluate.py --messages messages-fresh.json` | The 10 messages used only to check it |
| `python3 evaluate.py --rules` | The same with simple words and no model. It is immediate |

The results are explained in [Message desk](../README.md), in "What happened in the example".

## What is inside

| File | What it does |
|------|--------------|
| `desk.py` | The route, the saved steps, and the decisions of a person |
| `handlers.py` | The plan and the action of each route |
| `models.py` | The call to a model. The code of each provider is in [shared/](../../../shared/README.md) |
| `rules.py` | The route with simple words |
| `evaluate.py` | Compares each route, or each complete job, with the expected one |
| `test_desk.py` | Rules that must hold whatever the model writes: `python3 -m unittest` |
| `messages.json`, `messages-fresh.json` | Invented messages, with their route or "person", and how the job must end |
| `prepare.py`, `requirements.txt` | What the notebooks need |

## Try to change it

- Add a route for complaints. Which messages change their route without being complaints?
- Split a message with two requests into two jobs, instead of sending it to a person.
- Make the desk show the jobs that have waited for more than two days.
- Connect a complete example to a route: [basic RAG](../../basic-rag/example/README.md) for questions, the [tool agent](../../tool-agent/example/README.md) for orders, or [data extraction](../../data-extraction/example/README.md) for invoices.

## Limits

This is for learning, not for production: one process works at a time, there are no automatic attempts after an error, the login is simulated, the orders are in the same database as the desk, and nobody is told when a job waits for a person.
