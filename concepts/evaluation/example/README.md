# Evaluation example

Two small programs and a notebook. Start with [level-1-evaluate.ipynb](level-1-evaluate.ipynb), which explains how to prepare it.

| File | What it does |
|------|--------------|
| `chance.py` | How much of a result is luck: `python3 chance.py 13 14`. It needs nothing |
| `reviewer.py` | A small model marks 46 answers that a person marked before. It uses the model of the [guide about words](../../language/example/README.md) and the answers of the [model judge](../../../architectures/model-judge/example/README.md) |
| `test_chance.py` | Checks the calculations: `python3 -m unittest` |

## Limits

The answers are short, invented, and few. They show how to test a reviewer, and not how good models are at reviewing.
