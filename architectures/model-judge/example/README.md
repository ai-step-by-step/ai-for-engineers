# Model judge example

A model that reviews the answers that a fictional store gives to its customers, and a comparison with what people said about the same answers. It runs on your computer, in Python without extra packages, and the code is meant to be read.

## Start with the notebook

[judge.ipynb](judge.ipynb) follows this cycle: predict, run, change something, and observe. You will be the first judge, compare yourself with the model, and see what a good percentage can hide.

Open it in VS Code, with the **Python** and **Jupyter** extensions from Microsoft. Its first section prepares everything: the environment, the package it needs, and the model.

If the notebook opens as text, with `"cells": [`, run **Reopen Editor With...** from the Command Palette and choose **Jupyter Notebook**.

## Or use the terminal

You need Python 3.10 or later and [Ollama](https://ollama.com), running. The model takes about 2.5 GB. Run the commands in this folder:

```bash
ollama pull qwen3:4b
python3 judge.py a02
```

It shows a question, the passage, and the answer, and then what the judge and a person said.

### Run all the measurements

They ask the model many times, so they can take several minutes.

| Command | Measures |
|---------|----------|
| `python3 evaluate.py` | The 24 answers of the first set |
| `python3 evaluate.py --answers answers-fresh.json` | 10 new answers |
| `python3 evaluate.py --answers answers-hard.json` | 12 answers that are almost right, or that give orders to the judge |
| `python3 evaluate.py --score` | A judge that gives a number from 1 to 10. Add `--answers` for the other sets |
| `python3 order.py` | If the judge changes its choice with the order of two answers |

The results are explained in [A model as a judge](../README.md), in "What happened in the example".

## What is inside

| File | What it does |
|------|--------------|
| `judge.py` | The three judges: a score, yes or no questions, and the better of two |
| `models.py` | The call to a model. To use another provider, change only this file |
| `evaluate.py` | Counts the two errors apart |
| `order.py` | Compares two answers in both orders |
| `test_judge.py` | Rules that must hold whatever the model writes: `python3 -m unittest` |
| `answers*.json` | Invented answers, with the mark of a person and the kind of problem |
| `prepare.py`, `requirements.txt` | What the notebook needs. The scripts need nothing |

## Try to change it

- Mark the answers yourself before you look at `good`. In which ones do you disagree with us?
- Tell the judge that a kettle and a toaster are kitchen appliances. Which false alarms disappear, and does a new error appear?
- Use another model as the judge, with `CHAT_MODEL`.
- Judge the answers of the [basic RAG example](../../basic-rag/example/README.md).

## Limits

This is for learning, not for production: the sets are small, the same people wrote and marked the answers, half of them are bad, which is more than in a real system, and each answer is reviewed one time.
