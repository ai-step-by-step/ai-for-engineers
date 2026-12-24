"""Asks GPT-2 what the page about transformers shows, and saves it in recorded.json. It takes less than a minute.

pip install numpy regex
python3 site/simulators/transformers/measure.py
"""
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "concepts" / "transformers" / "example"))
import transformer as t

NAMES = "When Mary and John went to the store, John gave a drink to"
# The same sentence with other names, places and things, to see if a result is only of one sentence.
OTHERS = [(f"When {a} and {b} went to the {place}, {b} gave a {thing} to", f" {a}")
          for a, b in [("Mary", "John"), ("John", "Mary"), ("Anna", "Paul"), ("Paul", "Anna"), ("Sarah", "Tom")]
          for place, thing in [("store", "drink"), ("park", "book")]]
LAYERS = ["The Eiffel Tower is in the city of", "I like peanut butter and", NAMES, "The Tower is in the city of"]
BANKS = ["We sat on the grass of the river bank", "She put her money in the savings bank", "He got a loan from the bank"]


def chance(text, word, off=()):
    id, = t.encode(word)
    return float(t.softmax(t.scores(t.run(t.encode(text), off)[0][-1][-1]).astype(np.float64))[id])


def heads():
    ids = t.encode(NAMES)
    attention = t.run(ids)[1][:, :, -1]
    every = [(l, h) for l in range(1, 13) for h in range(1, 13)]
    return {"tokens": [t.text_of(i) for i in ids], "before": chance(NAMES, " Mary"),
            "heads": [{"layer": l, "head": h, "looks": [round(float(a), 4) for a in attention[l - 1, h - 1]], "after": chance(NAMES, " Mary", [(l, h)])} for l, h in every]}


def others():
    def row(text, name):
        return {"text": text, "name": name, "before": chance(text, name), "after": {f"{l}.{h}": chance(text, name, [(l, h)]) for l, h in [(11, 8), (12, 11), (10, 7), (10, 10), (5, 12)]}}
    return [row(*x) for x in OTHERS]


def layers():
    return [{"text": text, "tokens": [t.text_of(i) for i in t.encode(text)], "after": [[[w, round(p, 4)] for w, p in t.next_tokens(x[-1], 3)] for x in t.run(t.encode(text))[0]]} for text in LAYERS]


def banks():
    vectors = [[x[-1] for x in t.run(t.encode(text))[0]] for text in BANKS]
    assert all(t.encode(text)[-1] == t.encode(" bank")[0] for text in BANKS)
    near = lambda a, b: [round(float(x @ y / np.linalg.norm(x) / np.linalg.norm(y)), 3) for x, y in zip(a, b)]
    return {"texts": BANKS, "savings and river": near(vectors[1], vectors[0]), "savings and loan": near(vectors[1], vectors[2])}


def size():
    count = lambda part: sum(v.size for name, v in t.W.items() if part in name and not name.endswith(".attn.bias"))
    return {"all": count(""), "attention": count(".attn."), "network": count(".mlp."), "tokens": count("wte"), "places": count("wpe")}


if __name__ == "__main__":
    found = {"heads": heads(), "others": others(), "layers": layers(), "banks": banks(), "size": size(),
             "fourth": [[w, round(p, 4)] for w, p in t.next_tokens(t.run(t.encode(NAMES))[0][-1][-1], 4)]}
    (HERE / "recorded.json").write_text(json.dumps(found, ensure_ascii=False, indent=1) + "\n")
