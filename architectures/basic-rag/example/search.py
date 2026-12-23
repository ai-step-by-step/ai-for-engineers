"""Compare ways to cut and search, over the questions that have an answer. No answer model is needed.

python3 search.py methods   semantic, keyword, and hybrid
python3 search.py cuts      by section, with and without the title, and by size, with and without overlap
python3 search.py numbers   all the numbers of each vector, or only the first ones
python3 search.py languages the same questions in English and in Spanish. Set EMBED_MODEL to try another model
python3 search.py answers   complete answers in Spanish, with and without asking for the language. It uses the answer model
python3 search.py speed     time to compare one question with every vector. It needs numpy, and no model
"""
import argparse
import collections
import json
import re
import sqlite3
import time

import models
import rag

K = 3


def load():
    """The chunks as the example indexes them, and the questions with their right chunk."""
    chunks = []
    for path in sorted((rag.HERE / "documents").glob("*.md")):
        meta, sections = rag.read_document(path)
        for heading, text in sections:
            chunks.append({"id": f"{path.stem}#{heading}", "access": meta["access"], "text": f"{meta['title']}. {heading}\n{text}"})
    questions = [q for name in ("questions.json", "questions-fresh.json") for q in json.loads((rag.HERE / name).read_text()) if q["source"]]
    return chunks, questions


def semantic(query, chunks):
    scores = [(rag.similarity(query, c["vector"]), i) for i, c in enumerate(chunks)]
    return [i for _, i in sorted(scores, key=lambda s: -s[0])]


def words(text):
    return re.findall(r"[a-z0-9]+(?:-[0-9]+)?", text.lower())


def keyword_scores(question, chunks):
    """BM25, from the full-text search of SQLite. "porter" joins the forms of an English word: return, returned."""
    db = sqlite3.connect(":memory:")
    db.execute("CREATE VIRTUAL TABLE chunks USING fts5(text, tokenize='porter unicode61')")
    db.executemany("INSERT INTO chunks (rowid, text) VALUES (?, ?)", [(i, c["text"]) for i, c in enumerate(chunks)])
    query = " OR ".join(f'"{word}"' for word in words(question))
    return db.execute("SELECT rowid, -bm25(chunks) FROM chunks WHERE chunks MATCH ? ORDER BY bm25(chunks)", [query]).fetchall()


def keyword(question, chunks):
    return [i for i, _ in keyword_scores(question, chunks)]


def rrf(lists, c=60):
    """Reciprocal rank fusion: join lists by position, because their scores have different scales."""
    points = collections.defaultdict(float)
    for ranking in lists:
        for place, i in enumerate(ranking, 1):
            points[i] += 1 / (c + place)
    return sorted(points, key=points.get, reverse=True)


def places(chunks, questions, queries):
    """For each question, the place of its right chunk with each method. 0 is not found."""
    rows = []
    for q, query in zip(questions, queries):
        allowed = [c for c in chunks if c["access"] in rag.ACCESS[q["user"]]]
        lists = [semantic(query, allowed), keyword(q["question"], allowed)]
        lists.append(rrf(lists))
        ids = [[allowed[i]["id"] for i in found] for found in lists]
        rows.append([found.index(q["source"]) + 1 if q["source"] in found else 0 for found in ids])
    return rows


def recall(ranks, k):
    return sum(0 < place <= k for place in ranks)


def methods():
    chunks, questions = load()
    for c, vector in zip(chunks, models.embed([c["text"] for c in chunks], "document")):
        c["vector"] = vector
    rows = places(chunks, questions, models.embed([q["question"] for q in questions], "query"))
    print("place of the right chunk (0: not found)\nsemantic  keyword  hybrid")
    for q, row in zip(questions, rows):
        print("{:>8}  {:>7}  {:>6}  ".format(*row), q["question"])
    for k in (1, 3, 5):
        print(f"recall@{k}:", *(f"{recall(column, k)} of {len(rows)}" for column in zip(*rows)), sep="  ")


def cuts():
    """The cut changes the chunks, so we count how much of the right section reaches the model, and how much text it reads."""
    _, questions = load()
    queries = models.embed([q["question"] for q in questions], "query")
    documents = {path.stem: rag.read_document(path) for path in (rag.HERE / "documents").glob("*.md")}
    print(f"with the {K} closest chunks\ncut             chunks  complete  covered  characters read")
    for size, overlap in [(None, 0), (None, None), (80, 0), (160, 0), (160, 40), (320, 0), (320, 80), (640, 0)]:
        chunks, spans = [], {}
        for name, (meta, sections) in documents.items():
            text, borders = "", []
            for heading, body in sections:
                start = len(text)
                text += f"{heading}\n{body}\n\n"
                spans[f"{name}#{heading}"] = (start + len(heading) + 1, len(text) - 2)
                borders.append((start, len(text) - 2))
            if size:
                borders = [(at, min(at + size, len(text))) for at in range(0, max(1, len(text) - overlap), size - overlap)]
            chunks += [{"name": name, "access": meta["access"], "span": span, "text": (f"{meta['title']}. " if overlap is not None else "") + text[slice(*span)]} for span in borders]
        for c, vector in zip(chunks, models.embed([c["text"] for c in chunks], "document")):
            c["vector"] = vector
        covered, read = [], 0
        for q, query in zip(questions, queries):
            allowed = [c for c in chunks if c["access"] in rag.ACCESS[q["user"]]]
            found = [allowed[i] for i in semantic(query, allowed)[:K]]
            name, (start, end) = q["source"].split("#")[0], spans[q["source"]]
            seen = {at for c in found if c["name"] == name for at in range(*c["span"])}
            covered.append(len(seen & set(range(start, end))) / (end - start))
            read += sum(len(c["text"]) for c in found)
        label = f"{size}, overlap {overlap}" if size else "by section" if overlap == 0 else "without title"
        print(f"{label:<16}{len(chunks):>5}{sum(c == 1 for c in covered):>7} of {len(covered)}{sum(covered) / len(covered):>8.0%}{read / len(covered):>12.0f}")


def numbers():
    """Only for models trained for it: their first numbers keep most of the meaning."""
    chunks, questions = load()
    vectors = models.embed([c["text"] for c in chunks], "document")
    queries = models.embed([q["question"] for q in questions], "query")
    for size in (len(vectors[0]), 512, 256, 128, 64, 32):
        for c, vector in zip(chunks, vectors):
            c["vector"] = vector[:size]
        ranks = [row[0] for row in places(chunks, questions, [q[:size] for q in queries])]
        print(f"{size:>4} numbers, {size * 4:>4} bytes: ", *(f"recall@{k} {recall(ranks, k)} of {len(ranks)}" for k in (1, 3)))


def languages():
    """The documents stay in English. Can the model join a question in another language with them?"""
    chunks, questions = load()
    spanish = json.loads((rag.HERE / "questions-es.json").read_text())
    for c, vector in zip(chunks, models.embed([c["text"] for c in chunks], "document")):
        c["vector"] = vector
    print(models.embed_model())
    for name, asked in (("English", questions), ("Spanish", [{**q, "question": spanish[q["id"]]} for q in questions])):
        rows = places(chunks, asked, models.embed([q["question"] for q in asked], "query"))
        for method, column in zip(("semantic", "keyword"), zip(*rows)):
            print(f"  {name}, {method}: ", *(f"recall@{k} {recall(column, k)} of {len(rows)}" for k in (1, 3)))


def answers():
    """Read them: which are right, and in which language is each one?"""
    chunks, questions = load()
    spanish = json.loads((rag.HERE / "questions-es.json").read_text())
    for c, vector in zip(chunks, models.embed([c["text"] for c in chunks], "document")):
        c["vector"] = vector
    asked = [spanish[q["id"]] for q in questions]
    queries = models.embed(asked, "query")
    for name, line in (("The prompt of the example", ""), ("With one more line", "- Write in the language of the question.\n")):
        print(f"\n{name}")
        rules = rag.SYSTEM.replace("- After each", line + "- After each")
        for q, text, query in zip(questions, asked, queries):
            allowed = [c for c in chunks if c["access"] in rag.ACCESS[q["user"]]]
            found = "\n\n".join(f"[{n}] {allowed[i]['text']}" for n, i in enumerate(semantic(query, allowed)[:K], 1))
            draft = models.chat(rules, f"Passages:\n{found}\n\nQuestion: {text}")
            print(f"  {text}\n    {draft}")


def speed():
    """Only the comparison, with random vectors. A database and the network add their own time."""
    import numpy as np
    random = np.random.default_rng(0)
    for count in (1_000, 10_000, 100_000, 1_000_000):
        vectors = random.random((count, 768), dtype=np.float32)
        query, times = random.random(768, dtype=np.float32), []
        for _ in range(20):
            start = time.perf_counter()
            np.argpartition(-(vectors @ query), 3)[:3]
            times.append(time.perf_counter() - start)
        print(f"{count:>9,} chunks  {sorted(times)[10] * 1000:7.2f} ms  {vectors.nbytes / 1e6:7,.0f} MB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("experiment", choices=["methods", "cuts", "numbers", "languages", "answers", "speed"])
    globals()[parser.parse_args().experiment]()
