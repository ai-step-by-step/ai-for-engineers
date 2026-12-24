"""Ways to cut long documents, and what each one gives to the model. Read it from top to bottom.

python3 chunks.py                 the comparison of the cuts
python3 chunks.py "A question"    what the model would read with each cut
The vectors are saved in vectors-chunks.json. If you change a text, run vectors.py.
"""
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
QUESTIONS = json.loads((HERE / "questions-long.json").read_text())
SAVED = HERE / "vectors-chunks.json"
VECTORS = json.loads(SAVED.read_text())["vectors"] if SAVED.exists() else {}
SEND = 3  # chunks that the search returns


def sections():
    """Each section of each document: its document, its heading, and its text."""
    for path in sorted((HERE / "documents").glob("*.md")):
        title, *parts = re.split(r"^##? ", path.read_text(), flags=re.M)[1:]
        for part in parts:
            heading, _, body = part.partition("\n")
            yield {"document": path.stem, "title": title.strip(), "heading": heading, "text": body.strip()}


def sentences(text):
    return re.split(r"(?<=[.?!”]) (?=[A-Z])", text)


# Each cut gives chunks: what the search reads (find), and what the model reads (give)


def by_section():
    return [{"document": s["document"], "find": f"{s['title']}. {s['heading']}\n{s['text']}", "give": f"{s['heading']}\n{s['text']}"} for s in sections()]


def by_size(size, overlap=0):
    """Every N characters, without looking at the text. The title goes in each chunk, and the heading only where it falls."""
    chunks = []
    for name in sorted({s["document"] for s in sections()}):
        mine = [s for s in sections() if s["document"] == name]
        text = "\n".join(f"{s['heading']}\n{s['text']}" for s in mine)
        for start in range(0, max(1, len(text) - overlap), size - overlap):
            piece = text[start:start + size]
            chunks.append({"document": name, "find": f"{mine[0]['title']}. {piece}", "give": piece})
    return chunks


def by_sentence(give="sentence"):
    """Small to search. The model reads the sentence, or the complete section of the sentence."""
    return [{"document": s["document"], "find": f"{s['title']}. {s['heading']}\n{x}", "give": x if give == "sentence" else f"{s['heading']}\n{s['text']}"} for s in sections() for x in sentences(s["text"])]


CUTS = {
    "every 200": lambda: by_size(200), "every 200, overlap of 50": lambda: by_size(200, 50),
    "every 400": lambda: by_size(400), "every 400, overlap of 100": lambda: by_size(400, 100),
    "every 800": lambda: by_size(800), "every 800, overlap of 200": lambda: by_size(800, 200),
    "by section": by_section, "by sentence": by_sentence, "by sentence, and give the section": lambda: by_sentence("section"),
}


def similarity(a, b):
    return sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b))


def read(question, chunks):
    """What the model reads: the text of the first chunks, and each text only once."""
    found = sorted(chunks, key=lambda c: similarity(VECTORS[question], VECTORS[c["find"]]), reverse=True)
    return list(dict.fromkeys(c["give"] for c in found[:SEND]))


def measure(chunks):
    """For each question: is each sentence that the answer needs complete in what the model reads? And how much does it read?"""
    rows = []
    for q in QUESTIONS:
        texts = read(q["question"], chunks)
        has = [any(need in text for text in texts) for need in q["needs"]]
        rows.append({"question": q["question"], "end": "complete" if all(has) else "half" if any(has) else "nothing", "characters": sum(map(len, texts))})
    return rows


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for name, cut in CUTS.items():
            print(f"\n=== {name}", *read(sys.argv[1], cut()), sep="\n- ")
    else:
        print(f"{'':<36}{'chunks':>7}{'complete':>9}{'half':>6}{'nothing':>8}{'characters':>11}")
        for name, cut in CUTS.items():
            chunks = cut()
            rows = measure(chunks)
            count = lambda end: sum(r["end"] == end for r in rows)
            print(f"{name:<36}{len(chunks):>7}{count('complete'):>9}{count('half'):>6}{count('nothing'):>8}{sum(r['characters'] for r in rows) / len(rows):>11.0f}")
