"""Makes vectors-chunks.json again. You need it only if you change the documents, the questions, or a cut.

pip install torch transformers
python3 vectors.py       the model runs on your computer. It downloads about 130 MB the first time
"""
import json

import answers
import chunks
import permissions

SHARED = chunks.HERE.parents[2] / "decisions" / "assistant-search" / "example" / "vectors.py"
scope = {"__name__": "shared", "__file__": str(SHARED)}
exec(SHARED.read_text(), scope)  # the same model of the other example, with the same function

embed = scope["embed"]

if __name__ == "__main__":
    questions = [q["question"] for q in chunks.QUESTIONS] + answers.ABSENT + permissions.MORE
    texts = list(dict.fromkeys(c["find"] for cut in chunks.CUTS.values() for c in cut()))
    vectors = dict(zip(questions, scope["embed"](questions, "query")))
    for start in range(0, len(texts), 32):
        vectors |= dict(zip(texts[start:start + 32], scope["embed"](texts[start:start + 32], "document")))
    chunks.SAVED.write_text(json.dumps({"model": scope["NAME"], "vectors": vectors}, separators=(",", ":")) + "\n")
    print("Saved", len(vectors), "vectors, with the model", scope["NAME"])
