# The model

The code and the notebook of the five lessons about one call to a model: why it invents, what to tell it, what to give it, how code checks its answer, and what happens when something fails. The cases are alerts of a company and a hotel, and they are invented. The answers of the models are real.

## Two ways to use it

- **To see it:** open [the-model.ipynb](the-model.ipynb). You read what a model answered, and you decide if you would use it. You can read it with its saved results, or run it. Only its last part needs a model.
- **To build yours:** ask your coding agent to follow [AGENTS.md](AGENTS.md), and tell it one task that you want a model to do. You decide, and it writes the code.

To run the notebook, open it in VS Code with the **Python** and **Jupyter** extensions from Microsoft. Its first section prepares everything. If it opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

## What is inside

| File | What it does |
|------|--------------|
| `gate.py` | What code can check in an answer before anybody uses it |
| `bank.py` | A small bank that fails as you tell it, and three ways to try again |
| `lessons.py` | Reads the recorded answers of the lessons, from [the course](../../course/README.md). There is no second copy |
| `test_the_model.py` | The main numbers of the notebook, checked without a model: `python3 -m unittest` |
| `models.py`, `prepare.py`, `requirements.txt` | What the last part of the notebook needs. The code of each provider is in [shared/](../../shared/README.md) |

## Limits

Most of the answers are from one small model, with one try for each case, except in part 3. They are examples and not rates, and another model fails in other places. The last part was tested with Ollama and `qwen3:4b-instruct`. With the Anthropic API and with Amazon Bedrock, it was not tested with real calls. This level has no tools and no loop: for that, see [Your first agent](../your-first-agent/README.md).
