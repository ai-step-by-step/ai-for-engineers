# Connect it

The code and the notebook of level 4: what happens when an agent reads other systems, your documents, and what strangers write. The shop and the building are invented. The answers between quotation marks are real.

## Two ways to use it

- **To see it:** open [connect-it.ipynb](connect-it.ipynb). You prepare what may reach the model and what may leave, and you see what passes. You can read it with its saved results, or run it. Only its last part needs a model.
- **To build yours:** ask your coding agent to follow [AGENTS.md](AGENTS.md), and tell it what you want to connect. It draws the paths with you, and you decide which ones stay open.

To run the notebook, open it in VS Code with the **Python** and **Jupyter** extensions from Microsoft. Its first section prepares everything. If it opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

## What is inside

| File | What it does |
|------|--------------|
| `places.py` | A connection that says its place and its hour, and a check before the model reads it |
| `library.py` | A small search with valid and old texts, permissions, and a copy that must be updated |
| `doors.py` | An agent that believes everything, and the ways out that you leave open |
| `building.py` | The challenge of the level |
| `lessons.py` | Reads the recorded answers of the lessons, from [the course](../../course/README.md) |
| `test_connect_it.py` | What must hold without a model: `python3 -m unittest` |
| `models.py`, `prepare.py`, `requirements.txt` | What the last part of the notebook needs. The code of each provider is in [shared/](../../shared/README.md) |

## Limits

The search counts words in common, so that you can follow it. For a real one, see [the RAG guide](../../architectures/rag/README.md). There is no MCP server here: the lesson has the messages. `doors.py` knows five ways out, and a real system has more. This is not a security review. The last part was tested with Ollama and `qwen3:4b-instruct`, and not with real calls to the Anthropic API or Amazon Bedrock.
