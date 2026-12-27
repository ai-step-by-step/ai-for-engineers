# Production

The code and the notebook of level 6: how to know what an agent did while nobody was looking, change it without breaking it, and go back. The shop and the travel agency are invented. The recorded results are real.

## Two ways to use it

- **To see it:** open [production.ipynb](production.ipynb). You look for the step where a failure began, write the rule that stops a change, and see what falls first on a bad night. You can read it with its saved results, or run it. Only its last part needs a model.
- **To work on yours:** ask your coding agent to follow [AGENTS.md](AGENTS.md), and give it one real run of your agent, better if it went wrong.

To run the notebook, open it in VS Code with the **Python** and **Jupyter** extensions from Microsoft. Its first section prepares everything. If it opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

## What is inside

| File | What it does |
|------|--------------|
| `alerts.py` | Twenty alerts with their right ending, and the tool that looks at a system |
| `agent.py` | An agent that ends each alert, its trace, and one number for each version |
| `gate.py` | Compares two versions case by case, and stops a change with your rule |
| `cost.py` | The text of a finished job, and which limit is too small first |
| `lessons.py` | Reads the recorded results of the lessons, from [the course](../../course/README.md) |
| `test_production.py` | What must hold without a model: `python3 -m unittest` |
| `models.py`, `prepare.py`, `requirements.txt` | What the last part of the notebook needs. The code of each provider is in [shared/](../../shared/README.md) |

## Limits

Twenty alerts are few, and most results are of one small model. The limits of `cost.py` are invented. The number of a version knows only what you put in its list: if you change the code around the agent, it stays the same. Nothing here publishes a change slowly, or attends many alerts at the same time. For that, see [an agent in production](../../architectures/tool-agent/in-production.md). The last part was tested with Ollama and `qwen3:4b-instruct`, and not with real calls to the Anthropic API or Amazon Bedrock.
