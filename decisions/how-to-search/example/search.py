"""Three ways to search the same catalog, and a fourth one that chooses between two. Read it from top to bottom.

python3 search.py                       the comparison, by kind of question
python3 search.py --fresh               the same, with the questions that were set apart
python3 search.py --signs               the same searches, after adding to each part how its failure is noticed
python3 search.py "I need two PS-4401"  the first three results of each way. A question that is not saved needs vectors.py
It needs no model and no packages: the vectors are saved in vectors.json.
"""
import json
import math
import pathlib
import re
import sqlite3
import sys

HERE = pathlib.Path(__file__).parent
PARTS = json.loads((HERE / "parts.json").read_text())
QUESTIONS = [q for name in ("questions.json", "questions-fresh.json") for q in json.loads((HERE / name).read_text())]
VECTORS = json.loads((HERE / "vectors.json").read_text()) if (HERE / "vectors.json").exists() else {"parts": {}, "signs": {}, "questions": {}}


# 1. By meaning: the closest vectors


def similarity(a, b):
    return sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b))


def text(part, signs):
    return f"{part['text']} {part['signs']}" if signs else part["text"]


def semantic(question, signs=False):
    query, vectors = VECTORS["questions"][question], VECTORS["signs" if signs else "parts"]
    return sorted((p["id"] for p in PARTS), key=lambda id: -similarity(query, vectors[id]))


# 2. By words: BM25, from the search of SQLite. A rare word in common, such as a part number, gives more points


def keyword(question, signs=False):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE VIRTUAL TABLE parts USING fts5(id UNINDEXED, text, tokenize='porter unicode61')")
    db.executemany("INSERT INTO parts VALUES (?, ?)", [(p["id"], text(p, signs)) for p in PARTS])
    words = re.findall(r"[a-z0-9]+(?:-[0-9]+)?", question.lower())
    query = " OR ".join(f'"{word}"' for word in words)
    return [id for id, in db.execute("SELECT id FROM parts WHERE parts MATCH ? ORDER BY bm25(parts)", [query])]


# 3. Hybrid: both, joined by position (RRF)


def hybrid(question, signs=False, c=60):
    points = {}
    for ranking in (semantic(question, signs), keyword(question, signs)):
        for place, id in enumerate(ranking, 1):
            points[id] = points.get(id, 0) + 1 / (c + place)
    return sorted(points, key=points.get, reverse=True)


# 4. By rule: code looks for a part number, and only then searches by words


CODE = re.compile(r"\b[a-z]{2}-\d{4}\b", re.I)


def by_rule(question, signs=False):
    return keyword(question, signs) if CODE.search(question) else semantic(question, signs)


WAYS = {"semantic": semantic, "keyword": keyword, "hybrid": hybrid, "by rule": by_rule}


def place(ranking, right):
    """The place of the first right part. 0: it is not in the list."""
    return next((n for n, id in enumerate(ranking, 1) if id in right), 0)


def measure(questions, signs=False):
    """For each question, the place of the right part with each way."""
    return [{**q, "places": {name: place(way(q["question"], signs), q["right"]) for name, way in WAYS.items()}} for q in questions]


def table(rows, k=1):
    """How many questions have the right part in the first k, by kind of question."""
    kinds = list(dict.fromkeys(r["kind"] for r in rows))
    counts = {kind: {name: sum(0 < r["places"][name] <= k for r in rows if r["kind"] == kind) for name in WAYS} for kind in kinds}
    return {**counts, "all": {name: sum(c[name] for c in counts.values()) for name in WAYS}}


def show(rows):
    for k in (1, 3):
        print(f"\nright part in the first {k}" if k > 1 else "right part first")
        print(f"{'':<8}", *(f"{name:>9}" for name in WAYS), "       of")
        for kind, counts in table(rows, k).items():
            print(f"{kind:<8}", *(f"{n:>9}" for n in counts.values()), f"{sum(kind in (r['kind'], 'all') for r in rows):>9}")


if __name__ == "__main__":
    signs, fresh = "--signs" in sys.argv, "--fresh" in sys.argv
    asked = [word for word in sys.argv[1:] if not word.startswith("--")]
    if asked:
        if asked[0] not in VECTORS["questions"]:
            import vectors
            VECTORS["questions"][asked[0]] = vectors.embed([asked[0]], "query")[0]
        for name, way in WAYS.items():
            print(f"{name:<9}", *way(asked[0], signs)[:3])
    else:
        rows = measure([q for q in QUESTIONS if q["set"] == ("fresh" if fresh else "test")], signs)
        for r in rows:
            print(*(f"{r['places'][name]:>3}" for name in WAYS), " ", r["question"])
        show(rows)
