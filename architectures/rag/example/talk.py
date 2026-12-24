"""What to do with a question that depends on the one before. Read it from top to bottom.

python3 talk.py          the comparison, with the saved texts in talk.json
python3 talk.py --again  the model completes the questions again, and makes the vectors
"""
import json
import pathlib
import sys

import chunks

HERE = pathlib.Path(__file__).parent
SAVED = HERE / "talk.json"
TALKS = json.loads((HERE / "talks.json").read_text())
COMPLETE = """Rewrite the last question so that it can be understood alone. Use the question before only if the last one needs it. Do not answer. Write only the question.

Before: How do I create a user?
Last: And delete one?
Alone: How do I delete a user?

Before: How do I create a user?
Last: What is the price of the plan Team?
Alone: What is the price of the plan Team?

Before: {before}
Last: {asks}
Alone:"""


BETWEEN = "How do I turn on a flag?"  # in the longer conversations, a question about another topic is in the middle


def texts(talk, saved, longer=False):
    """What the search receives with each way."""
    last = BETWEEN if longer else talk["before"]
    return {"alone": talk["asks"], "with the one before": f"{last} {talk['asks']}", "with all of them": f"{talk['before']} {last} {talk['asks']}" if longer else f"{talk['before']} {talk['asks']}",
            "completed": saved["longer" if longer else "completed"][talk["asks"]], "by us": talk["whole"]}


def place(text):
    """The place of the right section. The search compares sentences, and each one brings its section."""
    found = sorted(chunks.by_sentence("section"), key=lambda c: chunks.similarity(chunks.VECTORS[text], chunks.VECTORS[c["find"]]), reverse=True)
    return [heading for heading in dict.fromkeys(c["give"].split("\n")[0] for c in found)]


def measure(saved, longer=False):
    chunks.VECTORS.update(saved["vectors"])
    return [{**talk, "texts": texts(talk, saved, longer), "places": {way: place(text).index(talk["right"]) + 1 for way, text in texts(talk, saved, longer).items()}} for talk in TALKS]


if __name__ == "__main__":
    if "--again" in sys.argv:
        import answers
        import vectors
        model = answers.Model()
        complete = lambda before, asks: model.say(COMPLETE.format(before=before, asks=asks), 40).split("\n")[0]
        saved = {"completed": {t["asks"]: complete(t["before"], t["asks"]) for t in TALKS}, "longer": {t["asks"]: complete(f"{t['before']} {BETWEEN}", t["asks"]) for t in TALKS}}
        every = list(dict.fromkeys(x for t in TALKS for longer in (False, True) for x in texts(t, saved, longer).values()))
        saved["vectors"] = dict(zip(every, vectors.embed(every, "query")))
        SAVED.write_text(json.dumps(saved, ensure_ascii=False, separators=(",", ":")) + "\n")
    saved = json.loads(SAVED.read_text())
    for longer in (False, True):
        rows = measure(saved, longer)
        print("\nA question about another topic is in the middle" if longer else "The second question of a conversation")
        for r in rows:
            print(*(f"{r['places'][way]:>3}" for way in r["places"]), f"  {r['asks']}  ->  {r['texts']['completed']}")
        for name, some in (("needs the first question", rows[:10]), ("starts another topic", rows[10:])):
            for k in (1, chunks.SEND):
                print(f"{name}, right section in the first {k}: " + ", ".join(f"{way} {sum(r['places'][way] <= k for r in some)}" for way in rows[0]["places"]) + f", of {len(some)}")
