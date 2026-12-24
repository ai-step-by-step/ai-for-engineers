# How to search: example

An invented catalog of 48 parts for water pumps, 42 questions, and four ways to search. It shows what the [page](../README.md) says, and it runs in seconds, without a model or packages: the vectors are saved.

If you want to do [the mission](../README.md#your-mission-direct-your-agent) first, use only `parts.json` and `questions.json`, and open the rest later.

| File | What it does |
|------|--------------|
| [level-1-decide.ipynb](level-1-decide.ipynb) | Each search from inside, with a prediction before each result |
| `parts.json` | The parts. `signs` is the sentence that we added later: how a failure is noticed |
| `questions.json`, `questions-fresh.json` | 30 questions, and 12 that were set apart, which nobody used to improve anything |
| `search.py` | By words, by meaning, hybrid, and by rule, and the comparison: `python3 search.py` |
| `vectors.json`, `vectors.py` | The saved vectors, and the program that makes them again with this model or with yours |
| `test_search.py` | `python3 -m unittest` |

You need Python 3.10 or later.

## Limits

The catalog is small and invented, and the same people wrote it and its questions. Use it to see why each search wins or loses, and not to choose one for your data.
