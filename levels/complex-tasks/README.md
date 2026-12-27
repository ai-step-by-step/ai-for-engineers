# Complex tasks

The code and the notebook of level 5: how to ask for work that you cannot check line by line, and how to say if it is good. The shop and the fund are invented. The results of agents are real.

## Two ways to use it

- **To see it:** open [complex-tasks.ipynb](complex-tasks.ipynb). You look for a mistake that the tests do not see, put a plan in order, and compare one agent with several. You can read it with its saved results, or run it. Only its last part needs a model.
- **To do your job:** ask your coding agent to follow [AGENTS.md](AGENTS.md), and tell it what you want to have at the end. It writes with you what must be true, and it brings you proofs that you can look at.

To run the notebook, open it in VS Code with the **Python** and **Jupyter** extensions from Microsoft. Its first section prepares everything. If it opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

## What is inside

| File | What it does |
|------|--------------|
| `resend.py` | A short version of a program that an agent wrote, and its green tests |
| `plan.py` | Eight steps, what each one needs, and how long the plan takes |
| `relay.py` | A message that passes from one agent to another, and code that looks for its facts |
| `fund.py` | The challenge of the level: notes of 24 letters, and the rules that need them all |
| `lessons.py` | Reads the recorded results of the lessons, from [the course](../../course/README.md) |
| `test_complex_tasks.py` | What must hold without a model: `python3 -m unittest` |
| `models.py`, `prepare.py`, `requirements.txt` | What the last part of the notebook needs. The code of each provider is in [shared/](../../shared/README.md) |

## Limits

The recorded results are few runs, some of a large model and some of a small one: they show what can happen, not how often. `resend.py` is much shorter than the program of the agent, and it leaves out things that the real one did well. The last part was tested with Ollama and `qwen3:4b-instruct`, and not with real calls to the Anthropic API or Amazon Bedrock.
