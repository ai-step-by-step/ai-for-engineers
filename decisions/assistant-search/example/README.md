# Example: how an assistant looks for a technical answer

The searches and the assistant of [the page](../README.md), with an invented software company. It needs Python 3.10 or later, and no packages: the vectors are saved.

```bash
python3 search.py
python3 search.py --symptoms
python3 assistant.py
python3 -m unittest
```

| File | What it is |
| --- | --- |
| `level-1-decide.ipynb` | The same cases, step by step, with their results saved |
| `company/documents.json` | 49 short documents: error codes, guides, incidents, API documentation, and decisions. `symptoms` is the section that the experiment adds |
| `company/status.json` | The state of each service now, as a monitoring tool would give it |
| `questions.json`, `questions-fresh.json` | 34 questions, and 13 that were set apart |
| `search.py` | Exact lookup, keyword, semantic, hybrid, and hybrid with filters |
| `assistant.py` | One rule for each kind of question, and the evaluation |
| `vectors.py`, `vectors.json` | How the vectors were made, and the result |
| `direct.py`, `direct.json`, `questions-general.json` | What a small model says without documents: our eight codes, and five general questions |

If you are doing [the mission](../README.md#your-mission-direct-your-agent), this is one solution. Look at it at the end.
