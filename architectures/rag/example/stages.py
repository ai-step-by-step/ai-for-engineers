"""A second look: a small model reads the question with each candidate, and orders them again. Read it from top to bottom.

python3 stages.py          the comparison, with the saved scores in scores.json
python3 stages.py --again  the model gives the scores again. pip install torch transformers
"""
import importlib.util
import json
import pathlib
import sys

import chunks

HERE = pathlib.Path(__file__).parent
SAVED = HERE / "scores.json"
MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
spec = importlib.util.spec_from_file_location("rag_search", HERE.parents[2] / "decisions" / "assistant-search" / "example" / "search.py")
search = importlib.util.module_from_spec(spec)
spec.loader.exec_module(search)

SHORT = [q for q in search.SETS["test"] if q["right"] in search.BY_ID]  # 24 questions over the 49 short documents
FIRST = {"semantic": search.semantic, "hybrid": search.hybrid}


def rerank(question, ranking, scores, first):
    """The best of the first search change their order. The rest stay behind, as they were."""
    return sorted(ranking[:first], key=lambda id: scores[question][id], reverse=True) + ranking[first:]


def measure(scores):
    """For each question, the place of the right document with each search, alone and with a second look at 10 and at 25."""
    rows = []
    for q in SHORT:
        row = {"question": q["question"], "kind": q["kind"], "right": q["right"], "places": {}}
        for name, way in FIRST.items():
            ranking = way(q["question"])
            row["places"][name] = search.place(ranking, q["right"])
            for first in (10, 25):
                row["places"][f"{name}, and {first} again"] = search.place(rerank(q["question"], ranking, scores, first), q["right"])
        rows.append(row)
    return rows


if __name__ == "__main__":
    if "--again" in sys.argv:
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        tokenizer, network = AutoTokenizer.from_pretrained(MODEL), AutoModelForSequenceClassification.from_pretrained(MODEL).eval()
        saved = {}
        for q in SHORT:
            with torch.no_grad():
                pairs = tokenizer([q["question"]] * len(search.DOCUMENTS), [search.text(d) for d in search.DOCUMENTS], padding=True, truncation=True, return_tensors="pt")
                saved[q["question"]] = dict(zip([d["id"] for d in search.DOCUMENTS], [round(x, 3) for x in network(**pairs).logits[:, 0].tolist()]))
        SAVED.write_text(json.dumps(saved, separators=(",", ":")) + "\n")
    rows = measure(json.loads(SAVED.read_text()))
    ways = list(rows[0]["places"])
    for r in rows:
        print(*(f"{r['places'][w]:>3}" for w in ways), " ", r["question"][:90])
    for k in (1, 3):
        print(f"\nright document in the first {k}")
        for w in ways:
            print(f"  {w:<28}", {kind: sum(0 < r["places"][w] <= k for r in rows if r["kind"] == kind) for kind in ("code", "problem", "service")})
