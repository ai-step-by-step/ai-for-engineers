"""A model reviews answers, with the source in front and without it. Before you use a reviewer, compare it with people.

pip install -r ../../language/example/requirements.txt
python3 reviewer.py          the 46 answers, about one minute after the download

It uses the small model of the guide about words, and the answers of the example of the model judge, which a person marked.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "concepts" / "language" / "example"))
ANSWERS = [x for name in ("answers", "answers-fresh", "answers-hard") for x in json.loads((ROOT / f"architectures/model-judge/example/{name}.json").read_text())]
ASK = "Answer only yes or no."
WAYS = {
    "without the source": lambda x: f"Question of a customer: {x['question']}\n\nAnswer of the store: {x['answer']}\n\nIs the answer correct? {ASK}",
    "with the source": lambda x: f"Policy of the store: {x['passage']}\n\nQuestion of a customer: {x['question']}\n\nAnswer of the store: {x['answer']}\n\nIs the answer correct according to the policy? {ASK}",
    "with the source, in two questions": None,
}
PARTS = ("Does the policy support everything that the answer says?", "Does the answer include every condition of the policy that matters for this customer?")


def accepts(model, x, way):
    def yes(text):
        return model.reply([{"role": "system", "content": "You review the answers of a store."}, {"role": "user", "content": text}], 3)[0].strip().lower().startswith("yes")
    if WAYS[way]:
        return yes(WAYS[way](x))
    return all(yes(f"Policy of the store: {x['passage']}\n\nQuestion of a customer: {x['question']}\n\nAnswer of the store: {x['answer']}\n\n{part} {ASK}") for part in PARTS)


def count(model, way, answers=ANSWERS):
    marks = [accepts(model, x, way) for x in answers]
    return {"way": way, "bad": sum(not x["good"] for x in answers), "found": sum(not m and not x["good"] for m, x in zip(marks, answers)),
            "good": sum(x["good"] for x in answers), "rejected": sum(not m and x["good"] for m, x in zip(marks, answers)), "accepts": marks}


if __name__ == "__main__":
    import limits
    model = limits.Model("larger")
    for way in WAYS:
        r = count(model, way)
        print(f"{way}: finds {r['found']} of {r['bad']} bad answers, and rejects {r['rejected']} of {r['good']} good ones")
