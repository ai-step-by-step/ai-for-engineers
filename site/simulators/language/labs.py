"""The data of each practice, from the recorded files that measure.py wrote. No model runs here."""
import json
import pathlib

HERE = pathlib.Path(__file__).parent
read = lambda name: json.loads((HERE / f"recorded-{name}.json").read_text())
WORDS, CLOSE, CHOICE = (read(n) for n in ("words", "close", "choice-instruct"))
MODELS = ("instruct", "larger")
INVENTS, MEMORIES = ({m: read(f"{name}-{m}") for m in MODELS} for name in ("invent", "memory"))


def tokens():
    notes = ["GPT-2 learned from English text, so most common words are one token, with the space before them.", "The same meaning, and double the tokens. GPT-2 saw little Spanish, so it has few whole words.",
             "GPT-2 has almost no pieces for this writing: some letters need two or three tokens. The newer model learned from many languages.", "Quotes, names, and marks are tokens too.",
             "The same data without names. It costs less, and now somebody has to say what each value is.", "It has no words, so it is cut into very small pieces. Do not make a model copy it: give it a short number, and change it in your code.",
             "Capitals are another text. The model has no whole piece for this one.", "With a space before, and in lower case, it is one piece."]
    return [{"name": x["name"], "text": x["text"].strip(), "pieces": [p if "\ufffd" not in p else "▯" for p in x["pieces"]], "gpt2": x["gpt2"], "qwen": x["qwen"], "note": n} for x, n in zip(WORDS["texts"], notes)]


def choice():
    right = {x["temperature"]: x for x in CHOICE}
    return {"start": WORDS["start"], "dials": [{**d, "right": f"{right[d['temperature']]['right']} of {right[d['temperature']]['of']}"} for d in WORDS["dials"]]}


def near():
    sentences = {"word": CLOSE["base"], "others": CLOSE["others"], "note": "The two sentences that say something different are above the one that says the same with other words. A vector says “it is about the same thing”, and not “it says the same”."}
    notes = ["Its opposite is almost as near as a word with the same meaning. Both appear in the same sentences.", "The opposite is the nearest one. Text about temperature uses both.", "The nearest is right, and the opposite comes second.", "Another day of the week is much nearer than the word “week”."]
    return [{**w, "note": n} for w, n in zip(WORDS["near"], notes)] + [sentences]


def invent(model="instruct"):
    rows = []
    for given in ("nothing", "another product", "its text"):
        for rules in ("plain", "may say no"):
            mine = [r for r in INVENTS[model] if r["kind"] == "store" and r["given"] == given and r["rules"] == rules]
            rows.append({"given": given, "rules": rules, "count": {v: sum(r["verdict"] == v for r in mine) for v in ("right", "does not know", "invents")}, "examples": [[r["question"], r["answer"], r["number"]] for r in mine[:3]]})
    return rows


def memory(model="instruct"):
    out = []
    for way in ("everything", "last 3", "summary", "notes"):
        mine = [r for r in MEMORIES[model] if r["way"] == way]
        count = lambda asked: sum(r["right"] for r in mine if r["asked"] == asked)
        out.append({"way": way, "order": count("order"), "address": count("address"), "old": sum(r["old"] for r in mine), "tokens": round(sum(r["tokens"] for r in mine) / len(mine)), "kept": (mine[0]["kept"] or [""])[0], "answers": [[r["asked"], r["answer"], r["right"]] for r in mine[:2]]})
    return out


def data(name):
    both = lambda f: lambda: {m: f(m) for m in MODELS}
    return {"tokens": tokens, "choice": choice, "near": near, "invent": both(invent), "memory": both(memory)}[name]()
