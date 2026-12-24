"""The ways to look for a technical answer, over the same documents. Read it from top to bottom.

python3 search.py                         the comparison, by kind of question
python3 search.py --symptoms              the same, after adding a section of symptoms to the guides
python3 search.py --fresh                 the same, with the questions that were set apart
python3 search.py "What is AUTH-4012?"    the first three results of each way. A question that is not saved needs vectors.py
It needs no model and no packages: the vectors are saved in vectors.json.
"""
import contextlib
import json
import math
import pathlib
import re
import sqlite3
import sys

HERE = pathlib.Path(__file__).parent
read = lambda name: json.loads((HERE / name).read_text())
DOCUMENTS = read("company/documents.json")
BY_ID = {d["id"]: d for d in DOCUMENTS}
SERVICES = sorted({d["service"] for d in DOCUMENTS if d["service"]})
SETS = {"test": read("questions.json"), "fresh": read("questions-fresh.json")}
VECTORS = read("vectors.json") if (HERE / "vectors.json").exists() else {}


def text(document, symptoms=False):
    """What each search reads of a document."""
    more = f"\nCommon symptoms: {document['symptoms']}" if symptoms and document["symptoms"] else ""
    return f"{document['title']}. {document['text']}{more}"


# 1. Exact: a dictionary of error codes. The code is there, or it is not


CODE = re.compile(r"\b[a-z]{2,4}-\d{4}\b", re.I)
CODES = {CODE.search(d["title"])[0]: d["id"] for d in DOCUMENTS if d["kind"] == "error code"}


def exact(question, symptoms=False):
    return [CODES[code.upper()] for code in CODE.findall(question) if code.upper() in CODES]


# 2. By words: BM25, from the search of SQLite. A rare word in common gives more points


def keyword(question, symptoms=False):
    words = re.findall(r"[a-z0-9]+(?:[-.][a-z0-9]+)*", question.lower())
    query = " OR ".join(f'"{word}"' for word in words)
    with contextlib.closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE VIRTUAL TABLE documents USING fts5(id UNINDEXED, text, tokenize='porter unicode61')")
        db.executemany("INSERT INTO documents VALUES (?, ?)", [(d["id"], text(d, symptoms)) for d in DOCUMENTS])
        return [id for id, in db.execute("SELECT id FROM documents WHERE documents MATCH ? ORDER BY bm25(documents)", [query])]


# 3. By meaning: the closest vectors. It always returns something


def similarity(a, b):
    return sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b))


def scores(question, symptoms=False):
    query, vectors = VECTORS["questions"][question], VECTORS["symptoms" if symptoms else "documents"]
    return {id: similarity(query, vector) for id, vector in vectors.items()}


def semantic(question, symptoms=False):
    found = scores(question, symptoms)
    return sorted(found, key=found.get, reverse=True)


# 4. Hybrid: both lists, joined by position (RRF)


def hybrid(question, symptoms=False, c=60):
    points = {}
    for ranking in (semantic(question, symptoms), keyword(question, symptoms)):
        for place, id in enumerate(ranking, 1):
            points[id] = points.get(id, 0) + 1 / (c + place)
    return sorted(points, key=points.get, reverse=True)


# 5. Hybrid with filters: what is of another service or of another version does not enter. A document with no version stays


def filtered(question, symptoms=False):
    services = [s for s in SERVICES if s in question.lower()]
    versions = re.findall(r"\b\d+\.\d+\.\d+\b", question)
    fits = [d for d in DOCUMENTS if not services or d["service"] in services]
    if versions and not any(d["version"] in versions for d in fits):
        return []  # nothing is written about that version, and code can say it
    fits = {d["id"] for d in fits if not versions or d["version"] in (None, *versions)}
    return [id for id in hybrid(question, symptoms) if id in fits]


WAYS = {"exact": exact, "keyword": keyword, "semantic": semantic, "hybrid": hybrid, "filtered": filtered}


def place(ranking, right):
    """The place of the right document. 0: it is not in the list."""
    return ranking.index(right) + 1 if right in ranking else 0


def measure(questions, symptoms=False):
    """For each question that a document answers, the place of that document with each way."""
    return [{**q, "places": {name: place(way(q["question"], symptoms), q["right"]) for name, way in WAYS.items()}} for q in questions if q["right"] in BY_ID]


def table(rows, k=1):
    """How many questions have the right document in the first k, by kind of question."""
    kinds = list(dict.fromkeys(r["kind"] for r in rows))
    return {kind: {name: sum(0 < r["places"][name] <= k for r in rows if r["kind"] == kind) for name in WAYS} for kind in kinds}


if __name__ == "__main__":
    symptoms = "--symptoms" in sys.argv
    asked = [word for word in sys.argv[1:] if not word.startswith("--")]
    if asked:
        if asked[0] not in VECTORS["questions"]:
            import vectors
            VECTORS["questions"][asked[0]] = vectors.embed([asked[0]], "query")[0]
        for name, way in WAYS.items():
            print(f"{name:<9}", *way(asked[0], symptoms)[:3])
    else:
        rows = measure(SETS["fresh" if "--fresh" in sys.argv else "test"], symptoms)
        for r in rows:
            print(*(f"{r['places'][name]:>3}" for name in WAYS), " ", r["question"])
        for k in (1, 3):
            print(f"\nright document in the first {k}" if k > 1 else "\nright document first")
            print(f"{'':<8}", *(f"{name:>9}" for name in WAYS), "       of")
            for kind, counts in table(rows, k).items():
                print(f"{kind:<8}", *(f"{n:>9}" for n in counts.values()), f"{sum(r['kind'] == kind for r in rows):>9}")
