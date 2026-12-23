"""Measures the pieces and the vectors that the lessons of the page show: python3 site/simulators/basic-rag/measure.py

It needs PROVIDER, and calls only the embedding model. It writes recorded/vectors.json, and labs.py turns it into the data of each practice.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
EXAMPLE = HERE.parents[2] / "architectures" / "basic-rag" / "example"
sys.path.insert(0, str(EXAMPLE))

import models
import rag
import search

# id, question, and the chunk with its answer. The page finds each one by its id, so the order and the words can change.
QUESTIONS = [
    ("box", "I opened the box. Can I still send it back?", "returns#Opened items"),
    ("refund", "When will I get my money back?", "returns#How refunds are paid"),
    ("missed", "The parcel came and I was out.", "shipping#Missed deliveries"),
    ("broken", "My plate arrived in pieces.", "orders#Damaged on arrival"),
    ("error", "What does E-17 mean?", "warranty#Error codes"),
    ("erase", "How do I erase my data?", "account#Delete your account"),
    ("hours", "What are your store opening hours?", None),
    ("money", "I opened the box. How long do I have to return it, and when do I get my money back?", "returns#Opened items"),
    ("warranty", "How many years is a blender covered?", "warranty#Coverage"),
    ("credit", "How much goodwill credit can an agent give me?", None),
    ("mug", "Can I return a mug with my name engraved on it?", "returns#Items we do not accept"),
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


def lines(data):
    """JSON with one line for each item, so that a change is easy to read in git."""
    parts = []
    for name, value in data.items():
        if isinstance(value, list) and value and isinstance(value[0], dict):
            text = "[\n" + ",\n".join("  " + json.dumps(v, ensure_ascii=False) for v in value) + "\n ]"
        elif isinstance(value, dict) and len(value) > 7:
            text = "{\n" + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in value.items()) + "\n }"
        else:
            text = json.dumps(value, ensure_ascii=False)
        parts.append(f" {json.dumps(name)}: {text}")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def main():
    documents = [(p.stem, *rag.read_document(p)) for p in sorted((EXAMPLE / "documents").glob("*.md"))]
    chunks = [{"id": f"{name}#{heading}", "access": meta["access"], "text": f"{meta['title']}. {heading}\n{text}"} for name, meta, parts in documents for heading, text in parts]
    chunks.sort(key=lambda c: c["access"] != "public")
    public = [c for c in chunks if c["access"] == "public"]
    vectors = models.embed([c["text"] for c in chunks], "document")
    queries = models.embed([text for _, text, _ in QUESTIONS], "query")
    questions = [{"id": id, "text": text, "right": right, "first": [round(x, 3) for x in v[:5]], "near": [round(rag.similarity(v, d), 4) for d in vectors],
                  "keyword": [[public[i]["id"], round(score, 2)] for i, score in search.keyword_scores(text, public)]} for (id, text, right), v in zip(QUESTIONS, queries)]
    pairs = models.embed(PAIRS, "document")
    cuts = {}
    plain = {name: " ".join(f"{heading}. {text}" for heading, text in parts) for name, meta, parts in documents if meta["access"] == "public"}
    titles = {name: meta["title"] for name, meta, _ in documents}
    for size in SIZES:
        for share in (0, 25):
            found = [(name, n, piece) for name, text in plain.items() for n, piece in enumerate(pieces(text, size, size * share // 100))]
            near = models.embed([f"{titles[name]}. {piece}" for name, _, piece in found], "document")
            score, best = max(((rag.similarity(queries[0], v), f) for v, f in zip(near, found)), key=lambda x: x[0])
            cuts[f"{size}/{share}"] = {"count": len(found), "document": titles[best[0]], "piece": best[1], "text": best[2], "score": round(score, 3)}
    data = {"model": models.embed_model(), "numbers": len(vectors[0]), "chunks": chunks, "questions": questions,
            "pairs": {"texts": PAIRS, "near": [[round(rag.similarity(a, b), 2) for b in pairs] for a in pairs]}, "cuts": cuts, "returns": plain["returns"]}
    (HERE / "recorded" / "vectors.json").write_text(lines(data))
    print(len(chunks), "chunks and", len(questions), "questions")


if __name__ == "__main__":
    main()
