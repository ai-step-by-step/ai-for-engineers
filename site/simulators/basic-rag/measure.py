"""Measures the pieces and the vectors that the lessons of the page show: python3 site/simulators/basic-rag/measure.py

It needs PROVIDER, and calls only the embedding model. It writes vectors.js.
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
EXAMPLE = HERE.parents[2] / "architectures" / "basic-rag" / "example"
sys.path.insert(0, str(EXAMPLE))

import models
import rag
import search

QUESTIONS = [
    "I opened the box. Can I still send it back?",
    "When will I get my money back?",
    "The parcel came and I was out.",
    "My plate arrived in pieces.",
    "What does E-17 mean?",
    "How do I erase my data?",
    "What are your store opening hours?",
    "I opened the box. How long do I have to return it, and when do I get my money back?",
    "How many years is a blender covered?",
    "How much goodwill credit can an agent give me?",
    "Can I return a mug with my name engraved on it?",
]
PAIRS = [
    "Refunds are allowed.",
    "Refunds are not allowed.",
    "You can get your money back.",
    "Error E-17",
    "Error E-42",
    "We deliver to Spain.",
    "Hacemos envíos a España.",
]
SIZES = [80, 160, 320, 640]


def pieces(text, size, overlap):
    step = size - overlap
    return [text[at:at + size] for at in range(0, max(1, len(text) - overlap), step)]


def main():
    documents = [(p.stem, *rag.read_document(p)) for p in sorted((EXAMPLE / "documents").glob("*.md"))]
    public = [d for d in documents if d[1]["access"] == "public"]
    sections = [{"id": f"{name}#{heading}", "title": heading, "text": f"{meta['title']}. {heading}\n{text}"} for name, meta, parts in public for heading, text in parts]
    vectors = models.embed([s["text"] for s in sections], "document")
    queries = models.embed(QUESTIONS, "query")
    questions = [{"text": q, "first": [round(x, 3) for x in v[:96]], "near": [round(rag.similarity(v, d), 3) for d in vectors]} for q, v in zip(QUESTIONS, queries)]
    for q in questions:
        q["keyword"] = [[i, round(score, 2)] for i, score in search.keyword_scores(q["text"], sections)]
    hidden = [{"title": heading, "text": f"{meta['title']}. {heading}\n{text}"} for _, meta, parts in documents if meta["access"] != "public" for heading, text in parts]
    for h, v in zip(hidden, models.embed([h["text"] for h in hidden], "document")):
        h["near"] = [round(rag.similarity(q, v), 3) for q in queries]
    pairs = models.embed(PAIRS, "document")
    first = [[round(x, 3) for x in v[:96]] for v in vectors]
    for s, f in zip(sections, first):
        s["first"] = f
    cuts = {}
    plain = {name: " ".join(f"{heading}. {text}" for heading, text in parts) for name, _, parts in public}
    titles = {name: meta["title"] for name, meta, _ in public}
    for size in SIZES:
        for share in (0, 25):
            found = [(name, n, piece) for name, text in plain.items() for n, piece in enumerate(pieces(text, size, size * share // 100))]
            near = models.embed([f"{titles[name]}. {piece}" for name, _, piece in found], "document")
            best = sorted(((rag.similarity(queries[0], v), f) for v, f in zip(near, found)), key=lambda x: -x[0])[0]
            cuts[f"{size}/{share}"] = {"count": len(found), "document": titles[best[1][0]], "piece": best[1][1], "text": best[1][2], "score": round(best[0], 3)}
    data = {"model": models.embed_model(), "numbers": len(vectors[0]), "sections": sections, "questions": questions, "staff": hidden, "pairs": {"texts": PAIRS, "near": [[round(rag.similarity(a, b), 2) for b in pairs] for a in pairs]}, "cuts": cuts, "returns": plain["returns"]}
    (HERE / "vectors.js").write_text("// Written by measure.py: do not edit it by hand.\nconst VECTORS = " + json.dumps(data, ensure_ascii=False) + ";\n")
    for q in questions:
        order = sorted(range(len(sections)), key=lambda i: -q["near"][i])[:4]
        print(q["text"], "|", ", ".join(f"{sections[i]['title']} {q['near'][i]}" for i in order), "| last", min(q["near"]))
        print("   keyword:", [(sections[i]["title"], s) for i, s in q["keyword"][:3]])
    for row in data["pairs"]["near"]:
        print(row)
    for h in hidden:
        print(h["title"], h["near"])


if __name__ == "__main__":
    main()
