"""Every possible cut of one handbook, so that you can move the cuts and see what the model reads. Read it from top to bottom.

python3 your_cuts.py             four cuts of the payments handbook, with its seven questions, and with seven more that we set apart
python3 your_cuts.py --again     make the scores again, with the model of embeddings
Here a piece has a heading only if it contains the start of the section. In chunks.py each sentence has it, so the results are not the same.
A cut goes between two sentences. The handbook has 38, so it has 741 possible pieces, and each one was compared with each question.
"""
import json
import sys

import chunks

SAVED = chunks.HERE / "your-cuts.json"
NAME = "payment-runbook"
MINE = [s for s in chunks.sections() if s["document"] == NAME]
OTHERS = [c for c in chunks.by_section() if c["document"] != NAME]  # the other handbooks stay cut by section
SENTENCES = [(number, x) for number, s in enumerate(MINE) for x in chunks.sentences(s["text"])]
STARTS = [i for i, (section, _) in enumerate(SENTENCES) if i == 0 or SENTENCES[i - 1][0] != section]
ASKED = [q for q in chunks.QUESTIONS if q["document"] == NAME]
APART = json.loads((chunks.HERE / "questions-apart.json").read_text())  # written before we compared them with any cut


def text(first, last):
    """The text from one sentence to another. A heading is there only if the piece has the start of its section."""
    out = ""
    for i in range(first, last + 1):
        section, sentence = SENTENCES[i]
        out += f"{chr(10) if out else ''}{MINE[section]['heading']}\n{sentence}" if i in STARTS else f"{' ' if out else ''}{sentence}"
    return out


def pieces(cuts):
    """The pieces of a cut: cuts has the numbers of the sentences that start one."""
    starts = sorted({0, *cuts})
    return list(zip(starts, [s - 1 for s in starts[1:]] + [len(SENTENCES) - 1]))


def read(question, cuts, send=3, whole=False):
    """What the model reads. With whole, a piece only finds, and the model reads the complete section."""
    scores = json.loads(SAVED.read_text())["scores"][question]
    found = [(scores["mine"][f"{a}-{b}"], (a, b)) for a, b in pieces(cuts)] + [(score, OTHERS[i]["give"]) for i, score in enumerate(scores["others"])]
    out = []
    for _, piece in sorted(found, key=lambda x: x[0], reverse=True)[:send]:
        if isinstance(piece, str):
            out.append(piece)
        elif whole:
            out += [f"{MINE[n]['heading']}\n{MINE[n]['text']}" for n in range(SENTENCES[piece[0]][0], SENTENCES[piece[1]][0] + 1)]
        else:
            out.append(text(*piece))
    return list(dict.fromkeys(out))


def measure(cuts, send=3, whole=False, questions=ASKED):
    """For each question: did all that the answer needs arrive, only a part, or nothing? And how much does the model read?"""
    rows = []
    for q in questions:
        texts = read(q["question"], cuts, send, whole)
        has = [any(need in t for t in texts) for need in q["needs"]]
        rows.append(("complete" if all(has) else "half" if any(has) else "nothing", sum(map(len, texts))))
    return rows


FITTED = [n for n in range(len(SENTENCES)) if n not in (17, 18, 23, 34, 37)]  # each sentence, and the five joins that the seven questions asked for
CUTS = {"every 4 sentences": range(0, len(SENTENCES), 4), "each sentence": range(len(SENTENCES)), "each sentence, and five joins": FITTED, "at the headings": STARTS, "no cut": [0]}


def again():
    import vectors
    ranges = [(a, b) for a in range(len(SENTENCES)) for b in range(a, len(SENTENCES))]
    title, made = MINE[0]["title"], []
    for start in range(0, len(ranges), 32):
        made += vectors.embed([f"{title}. {text(a, b)}" for a, b in ranges[start:start + 32]], "document")
    scores = {}
    for q in ASKED + APART:
        asked = vectors.embed([q["question"]], "query")[0]
        scores[q["question"]] = {"mine": {f"{a}-{b}": round(chunks.similarity(asked, v), 5) for (a, b), v in zip(ranges, made)}, "others": [round(chunks.similarity(asked, chunks.VECTORS[c["find"]]), 5) for c in OTHERS]}
    SAVED.write_text(json.dumps({"model": "BAAI/bge-small-en-v1.5", "scores": scores}, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    if "--again" in sys.argv:
        again()
    print(f"{'':<54}{'the seven':>15}{'set apart':>15}{'characters':>12}")
    for name, cuts in CUTS.items():
        for whole in (False, True):
            seven, apart = measure(cuts, whole=whole), measure(cuts, whole=whole, questions=APART)
            complete = lambda rows: f"{sum(end == 'complete' for end, _ in rows)} of {len(rows)}"
            print(f"{name + (', and give the section' if whole else ''):<54}{complete(seven):>15}{complete(apart):>15}{sum(n for _, n in seven + apart) / 14:>12,.0f}")
