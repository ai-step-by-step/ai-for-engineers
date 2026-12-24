"""Three models of embeddings, with the same sections and the same questions in two languages.

python3 embeddings.py          the comparison, with the saved vectors
python3 embeddings.py --again  makes the vectors again. pip install torch transformers. It downloads up to 1 GB
"""
import json
import math
import pathlib
import sys

import chunks

HERE = pathlib.Path(__file__).parent
SAVED = HERE / "vectors-models.json"
ENGLISH = [q["question"] for q in chunks.QUESTIONS]
SPANISH = json.loads((HERE / "questions-long-es.json").read_text())
SECTIONS = chunks.by_section()
RIGHT = [next(i for i, s in enumerate(SECTIONS) if all(need in s["give"] for need in q["needs"])) for q in chunks.QUESTIONS]

# Each model has its rules: where its vector is, and what it wants to read before the text
MODELS = {
    "bge-small-en": {"name": "BAAI/bge-small-en-v1.5", "query": "Represent this sentence for searching relevant passages: ", "document": "", "mean": False},
    "mpnet-en": {"name": "sentence-transformers/all-mpnet-base-v2", "query": "", "document": "", "mean": True},
    "e5-small-multilingual": {"name": "intfloat/multilingual-e5-small", "query": "query: ", "document": "passage: ", "mean": True},
}


def embed(model, texts, kind):
    import torch
    from transformers import AutoModel, AutoTokenizer
    tokenizer, network = AutoTokenizer.from_pretrained(model["name"]), AutoModel.from_pretrained(model["name"]).eval()
    with torch.no_grad():
        inputs = tokenizer([model[kind] + text for text in texts], padding=True, truncation=True, return_tensors="pt")
        states, mask = network(**inputs).last_hidden_state, inputs["attention_mask"].unsqueeze(-1)
        vectors = (states * mask).sum(1) / mask.sum(1) if model["mean"] else states[:, 0]
    return [[round(x, 4) for x in row] for row in torch.nn.functional.normalize(vectors, dim=1).tolist()]


def places(questions, sections):
    """The place of the right section for each question."""
    out = []
    for question, right in zip(questions, RIGHT):
        scores = [sum(x * y for x, y in zip(question, s)) for s in sections]
        out.append(sorted(range(len(scores)), key=scores.__getitem__, reverse=True).index(right) + 1)
    return out


def bits(vectors):
    """The cheapest vector: of each number, only if it is positive."""
    return [[1 if x > 0 else -1 for x in v] for v in vectors]


def measure(saved):
    rows = {}
    for name, v in saved.items():
        rows[name] = {"numbers": len(v["sections"][0]), "english": places(v["english"], v["sections"]), "spanish": places(v["spanish"], v["sections"]), "bits": places(bits(v["english"]), bits(v["sections"]))}
    return rows


if __name__ == "__main__":
    if "--again" in sys.argv:
        saved = {name: {"sections": embed(m, [s["find"] for s in SECTIONS], "document"), "english": embed(m, ENGLISH, "query"), "spanish": embed(m, SPANISH, "query")} for name, m in MODELS.items()}
        SAVED.write_text(json.dumps(saved, separators=(",", ":")) + "\n")
    first = lambda places, k: sum(p <= k for p in places)
    print(f"{'right section':<24}{'numbers':>8}{'English: 1st':>14}{'first 3':>9}{'Spanish: 1st':>14}{'first 3':>9}{'one bit: 1st':>14}{'first 3':>9}")
    for name, r in measure(json.loads(SAVED.read_text())).items():
        print(f"{name:<24}{r['numbers']:>8}" + "".join(f"{first(r[k], 1):>14}{first(r[k], 3):>9}" for k in ("english", "spanish", "bits")))
