# Your first agent

The code and the notebook of the four lessons about a first agent: if a job needs one, what its tools say, why it stopped, and if it did well. The case is an online shop with an alert, and it is invented. The answers of the models are real.

## Two ways to use it

- **To see it:** open [your-first-agent.ipynb](your-first-agent.ipynb). You look at what an agent did, and you decide if it is right. You can read it with its saved results, or run it. Only its last part needs a model.
- **To build yours:** ask your coding agent to follow [AGENTS.md](AGENTS.md), and tell it your job. You decide, and it writes the code.

To run the notebook, open it in VS Code with the **Python** and **Jupyter** extensions from Microsoft. Its first section prepares everything. If it opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

## What is inside

| File | What it does |
|------|--------------|
| `agent.py` | The loop, with its limits and its record, and three jobs with their tools |
| `check.py` | Three questions about the work of an agent, and two lazy programs that test the test |
| `shop.py`, `work.py` | The invented shop: alerts, places to look, payments, reports, and invoices |
| `recorded.json` | The answers of two models, with the name of each one |
| `test_first_agent.py` | What must hold with any model, without one: `python3 -m unittest` |
| `models.py`, `prepare.py`, `requirements.txt` | What the last part of the notebook needs. The code of each provider is in [shared/](../../shared/README.md) |

## Limits

Most cases have one run, so the results are examples and not rates. The last part of the notebook was tested with Ollama and a small model, `qwen3:4b-instruct`. With the Anthropic API and with Amazon Bedrock, it was not tested with real calls. This agent only reads and proposes: for one that acts, see [Agent with tools](../../architectures/tool-agent/README.md).
