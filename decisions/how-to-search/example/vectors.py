"""Makes vectors.json again. You need it only if you change the parts, the questions, or the model.

pip install torch transformers
python3 vectors.py                            the model of the saved file, on your computer. It downloads about 130 MB
PROVIDER=ollama python3 vectors.py --provider your own provider, see shared/README.md
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
NAME = "BAAI/bge-small-en-v1.5"  # for English, with 384 numbers for each text
PREFIX = {"query": "Represent this sentence for searching relevant passages: ", "document": ""}


def embed(texts, kind, loaded={}):
    if "--provider" in sys.argv:
        sys.path.insert(0, str(HERE.parents[2] / "shared"))
        import providers
        return providers.embed(texts, kind)
    import torch
    from transformers import AutoModel, AutoTokenizer
    if not loaded:
        loaded.update(tokenizer=AutoTokenizer.from_pretrained(NAME), model=AutoModel.from_pretrained(NAME).eval())
    with torch.no_grad():
        inputs = loaded["tokenizer"]([PREFIX[kind] + text for text in texts], padding=True, truncation=True, return_tensors="pt")
        first = loaded["model"](**inputs).last_hidden_state[:, 0]  # this model puts the meaning in its first position
    return [[round(x, 4) for x in row] for row in torch.nn.functional.normalize(first, dim=1).tolist()]


if __name__ == "__main__":
    parts, *both = (json.loads((HERE / name).read_text()) for name in ("parts.json", "questions.json", "questions-fresh.json"))
    questions = [q for some in both for q in some]
    ids = [p["id"] for p in parts]
    asked = [q["question"] for q in questions]
    name = "of your provider" if "--provider" in sys.argv else NAME
    saved = {"model": name, "parts": dict(zip(ids, embed([p["text"] for p in parts], "document"))),
             "signs": dict(zip(ids, embed([f"{p['text']} {p['signs']}" for p in parts], "document"))),
             "questions": dict(zip(asked, embed(asked, "query")))}
    (HERE / "vectors.json").write_text(json.dumps(saved, separators=(",", ":")) + "\n")
    print("Saved", len(parts), "parts and", len(asked), "questions, with the model", name)
