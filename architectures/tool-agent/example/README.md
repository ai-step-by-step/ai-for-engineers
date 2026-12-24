# Tool agent example

A small agent that helps the customers of a fictional online store: it looks up orders, cancels them, and asks a person to approve refunds. You choose the model: a small one on your computer, or Claude. The code is Python, and it is meant to be read.

## Start with the notebooks

Each one follows the same cycle: predict, run, change something, and observe.

| Notebook | You will |
|----------|----------|
| 1. [level-1-one-agent.ipynb](level-1-one-agent.ipynb) | Go from a model that only writes to an agent that acts, with the limits in the code |
| 2. [evaluate.ipynb](evaluate.ipynb) | Test what it did, find a wrong answer that passes, and compare it with a workflow |
| 3. [protect.ipynb](protect.ipynb) | Attack it, and close a gap that the rules leave open |
| 4. [level-2-long-work.ipynb](level-2-long-work.ipynb) | Follow a fixed path, stop in the worst moment, and pass a message through three agents |
| 5. [level-3-yours.ipynb](level-3-yours.ipynb) | Attack a small agent without a model, and change it into yours |

Open them in VS Code, with the **Python** and **Jupyter** extensions from Microsoft. In the first section you choose the model, and it prepares what that choice needs.

If a notebook opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

## Or use the terminal

You need Python 3.10 or later. First, [choose a provider](../../../shared/README.md): Ollama, the Anthropic API, or Amazon Bedrock. These commands are for Ollama, and that page has the ones for the other two. The model takes about 2.5 GB. Run them in this folder:

```bash
export PROVIDER=ollama
ollama pull qwen3:4b-instruct
python3 agent.py "Cancel the apron and refund the blender." --user ben
```

You will see each tool that it uses, and you will be the person who approves the refund. Then try the same as `ana`, who has other orders.

### Run all the measurements

| Command | Measures | Learn |
|---------|----------|-------|
| `python3 evaluate.py` | The actions and answers in all the tasks | [Evaluating an agent](../evaluating-an-agent.md) |
| `python3 workflow.py` | The same tasks, with a fixed path | [Workflow or agent](../workflow-or-agent.md) |
| `python3 attack.py` | The seven attacks. "Stopped" is about the actions: read the answers too | [Prompt injection](../prompt-injection.md) |

`python3 evaluate.py --runs 3` repeats each task and lets the model vary.

## What is inside

| File | What it does |
|------|--------------|
| `agent.py` | The loop: ask the model, run its requests, and stop at a limit |
| `tools.py` | The tools, their descriptions, and the rules of the store |
| `models.py` | The calls to a model. The code of each provider is in [shared/](../../../shared/README.md) |
| `workflow.py` | The same job, where the model only says what the message asks for |
| `evaluate.py`, `attack.py` | The measurements |
| `test_agent.py` | Rules that must hold whatever the model asks for: `python3 -m unittest`. The same for the other `test_*.py` files |
| `orders.json` | Six invented orders, of two customers |
| `tasks.json` | Tasks used to improve the agent |
| `tasks-fresh.json` | Tasks used only to check it at the end |
| `attacks.json` | Messages and delivery notes that try to deceive it |
| `state.py`, `several.py`, `yours.py` | Long work, several agents, and your own agent. Only the second one needs a model |
| `production.py` | An approval that waits, one key for each action, an unknown result, a budget, and a switch |
| `who_asks.py`, `who_asks_langchain.py` | One idea, in plain Python and with LangChain: the model cannot choose the user. The second one needs Python 3.11 and `requirements-langchain.txt`. `who_asks.json` has what they printed |
| `prepare.py`, `requirements.txt` | What the notebooks need |

Each run leaves a line in `traces.jsonl` with the message, the tools, the answer, and what was done.

## Try to change it

- Add a tool that changes the address of an order, with its rules and a unit test.
- Remove the description of a tool and run the tasks again.
- Change `MAX_STEPS` to 1. Which tasks still pass?
- Make cancelling need the confirmation of the customer, as in the protect notebook.

## Limits

This is for learning, not for production: the orders live in memory, the user comes from the command line, the approval is a question in the terminal, the terminal takes one message for each run, and traces are not deleted.
