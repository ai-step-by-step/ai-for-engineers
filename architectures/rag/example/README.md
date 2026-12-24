# Example: long documents

Four handbooks and one PDF of the same invented software company. They show how to get the text of a file, and where to cut it. The searches are in [another example](../../../decisions/assistant-search/example/README.md).

| File | What it does |
|------|--------------|
| [chunks.py](chunks.py) | Nine ways to cut the handbooks, measured with [26 questions](questions-long.json) |
| [extract.py](extract.py) | Four ways to read the [PDF](documents/service-limits.pdf), and which facts survive |
| [extraction.ipynb](extraction.ipynb), [chunks.ipynb](chunks.ipynb) | The same, step by step, with the saved results |
| [vectors.py](vectors.py) | Makes the saved vectors again. You need it only if you change a text, a question, or a cut |

`python3 chunks.py` and `python3 extract.py` need no packages and no model: the vectors and the texts of the PDF are saved.
