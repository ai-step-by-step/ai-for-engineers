# The harness

The code and the notebook of level 3: everything that surrounds a model when it works. You turn off one part at a time, and you see what gets through. The payments, the people, and the scholarship are invented.

## Two ways to use it

- **To see it:** open [the-harness.ipynb](the-harness.ipynb). You can read it with its saved results, or run it. In most of it a script takes the place of the model, so only its last part needs one.
- **To build yours:** ask your coding agent to follow [AGENTS.md](AGENTS.md), and tell it which agent you have, or which one you want. It looks at what that agent can really do today, and you decide what changes.

To run the notebook, open it in VS Code with the **Python** and **Jupyter** extensions from Microsoft. Its first section prepares everything. If it opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

## What is inside

| File | What it does |
|------|--------------|
| `harness.py` | A small harness with six parts: a yes before an action, a limit of time, a limit of steps, saved work, results that say what they cut, and a check of the end |
| `payments.py` | The invented system, with its tools and its alert, and the script that takes the place of the model |
| `walls.py` | A rule that reads commands, and a key that opens only one system |
| `stops.py` | A program that really stops in the middle of a repair, and starts again |
| `desk.py` | Old lines in a guide, limits that a summary loses, and requests compared with the system |
| `night.py` | The challenge of the level |
| `test_the_harness.py` | What must hold with any model, without one: `python3 -m unittest` |
| `models.py`, `prepare.py`, `requirements.txt` | What the last part of the notebook needs. The code of each provider is in [shared/](../../shared/README.md) |

## Limits

This harness is small, so that you can read it. It has no sandbox, it does not isolate the tools, and when a tool takes too long only the wait ends: the tool can continue, and its action can happen later. It knows that a request is repeated only if it is identical: the same message in other words is sent again. The script always asks for the same things, so the results show what each part stops, and not how often a real model needs it. The last part was tested with Ollama and `qwen3:4b-instruct`, and not with real calls to the Anthropic API or Amazon Bedrock.
