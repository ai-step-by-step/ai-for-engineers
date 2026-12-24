# Lab: find the fault

An assistant answered 70 questions in five days, and three things went wrong. Two of them left no error. You have the traces, and you look for what, when, and why.

Follow [lab.ipynb](lab.ipynb): predict, run, change something, and observe. It does not need a model: the answers are saved in `week.jsonl`.

Open it in VS Code, with the **Python** and **Jupyter** extensions from Microsoft. Its first section prepares everything. If it opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

| File | What it does |
|------|--------------|
| `tracer.py` | Records the steps of an answer, one inside the other, and prints them |
| `week.jsonl` | The traces of the five days |
| `test_tracer.py` | Checks the recorder: `python3 -m unittest` |
| `week.py` | Creates the five days, with [Ollama](https://ollama.com) and the [basic RAG example](../../architectures/basic-rag/example/README.md). **It says the solution** |

The ideas are explained in [Observing an AI system](../../concepts/evaluation/observing-an-ai-system.md).

## Limits

The questions come from a test set, there are few of them, and the faults were put there on purpose. A real week has more questions, more doubt, and faults that nobody planned. The recorder writes to one file and works for one process: for a real system, look first at [OpenTelemetry](https://opentelemetry.io/docs/concepts/signals/traces/), an open standard that many tools understand.
