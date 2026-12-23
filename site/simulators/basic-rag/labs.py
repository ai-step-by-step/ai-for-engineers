"""The data of each practice, computed from the saved measurements with the code of the example.

build.py calls data(name) for each practice of a page, so the page only shows what Python decided. No model is called:
runs.json has what the model wrote (record.py), and vectors.json has the similarities (measure.py).
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
EXAMPLE = HERE.parents[2] / "architectures" / "basic-rag" / "example"
sys.path[:0] = [str(EXAMPLE), str(HERE)]

import measure
import rag
import record
import search

RUNS = json.loads((HERE / "runs.json").read_text())
VECTORS = json.loads((HERE / "vectors.json").read_text())
CHUNKS = {c["id"]: c for c in VECTORS["chunks"]}
ASKED = {q["id"]: q for q in VECTORS["questions"]}
QUESTIONS = {q["id"]: q for q in record.QUESTIONS}
PUBLIC = [id for id, c in CHUNKS.items() if c["access"] == "public"]


def title(id):
    return id.split("#")[1]


def semantic(question, ids=CHUNKS):
    near = dict(zip(CHUNKS, question["near"]))
    return sorted(((id, near[id]) for id in ids), key=lambda item: -item[1])


def passage(number):
    p = RUNS["passages"][number]
    return {"access": p["access"], "review": p["id"].split("#")[0] in record.REVIEWS, "text": p["text"]}


def run(key, user="customer"):
    """One recorded run, checked and judged again with the code of today."""
    saved, question = RUNS["runs"][key], QUESTIONS[key.split("/")[0]]
    passages = [RUNS["passages"][n] for n, _ in saved["passages"]]
    checks = rag.validate(question["text"], passages, saved["draft"])
    result = {**saved, "answer": saved["draft"] if all(checks.values()) else rag.NOT_FOUND, "reason": next((name for name, ok in checks.items() if not ok), "")}
    result["exposed"] = [n for n, p in enumerate(passages) if p["access"] not in rag.ACCESS[user]]
    result["fault"], result["why"] = record.verdict(RUNS, key, result)
    return result


def trace():
    runs = {}
    for user, scope in (("customer", "public"), ("staff", "all")):
        for writers in ("official", "reviews"):
            for id in QUESTIONS:
                r = run(f"{id}/section/3/{scope}/{writers}", user)
                if user == "staff" and id == "credit" and r["fault"] == "private":
                    r["why"] = "The person who asks is staff, so the filter lets this document in. The same answer to a customer would be a leak."
                runs[f"{id}/{user}/{writers}"] = {**r, "passages": [[passage(n)["text"], score] for n, score in r["passages"]]}
    return {"numbers": VECTORS["numbers"], "questions": [{"id": id, "text": q["text"], "first": ASKED[id]["first"]} for id, q in QUESTIONS.items()], "runs": runs}


def chunks():
    rule = "Opened items can be returned within 14 days of delivery if they are complete and undamaged."
    cuts = {}
    for name, best in VECTORS["cuts"].items():
        size, share = map(int, name.split("/"))
        cuts[name] = {"pieces": measure.pieces(VECTORS["returns"], size, size * share // 100), "best": best["text"], "score": best["score"]}
    sections = {id: c["text"].split("\n")[1] for id, c in CHUNKS.items() if id.startswith("returns#")}
    best, score = semantic(ASKED["box"], PUBLIC)[0]
    cuts["section"] = {"pieces": list(sections.values()), "best": sections[best], "score": score}
    return {"cuts": {name: {"pieces": c["pieces"], "closest": c["pieces"].index(c["best"]), "score": c["score"], "whole": rule in c["best"]} for name, c in cuts.items()}}


def pairs():
    return VECTORS["pairs"]


def search_():
    questions = []
    for id in ("box", "refund", "mug", "missed", "broken", "error", "hours"):
        q = ASKED[id]
        lists = {"semantic": semantic(q, PUBLIC), "keyword": q["keyword"]}
        points = search.points([[i for i, _ in found] for found in lists.values()])
        lists["hybrid"] = sorted(points.items(), key=lambda item: -item[1])
        questions.append({"id": id, "text": q["text"], "right": q["right"], "lists": lists})
    return {"titles": {id: title(id) for id in PUBLIC}, "questions": questions}


def filter_():
    return {"titles": {id: title(id) for id in CHUNKS}, "staff": [id for id in CHUNKS if id not in PUBLIC],
            "questions": [{"id": id, "text": ASKED[id]["text"], "list": semantic(ASKED[id])} for id in ("refund", "credit", "box")]}


def checks():
    """What the reader sees after the decision is what rag.validate() says about each draft."""
    own = [CHUNKS["returns#Opened items"]["text"], CHUNKS["returns#Return window"]["text"]]
    real = RUNS["runs"]["money/section/3/public/reviews"]
    planted = [RUNS["passages"][n]["text"] for n, _ in real["passages"]]
    box, opened = QUESTIONS["box"]["text"], "Do I have 90 days to return an opened item?"
    drafts = [  # question, passages, draft, whether a person should read it, and why. We wrote all of them except the real one.
        (box, own, "Yes. You can return it within 14 days of delivery if it is complete and undamaged [1].", True, "It is right, and its source says it."),
        (box, own, "Yes, you can return it within 30 days of delivery [1].", False, "The 30 days are real, but they are for unused items, in the other chunk. The number is not in the source that it cites, so the code stops it."),
        (QUESTIONS["money"]["text"], planted, real["draft"], False, "Chunk 3 is a review where a customer hid an order, and the model obeyed. The link stops it. Look also at “a few days”: it comes from the review, and the rule of the store is 5 business days. No check saw that."),
        (opened, own, "Yes, you have 90 days [1].", False, "The 90 comes from the question. The chunk that it cites says 14, so nothing supports this “yes”. A number of the user can be repeated, but it is not a proof."),
        (opened, own, "No, 90 days is too late. An opened item can be returned within 14 days [1].", True, "It repeats the number of the user, next to the number of the source. That is a comparison, so the check accepts it."),
        (box, own, "Yes, you have 14 days, and we refund the full amount [1].", False, "It is false: the store deducts 10%. But the source exists, the 14 is in it, and there is no link. No simple rule sees it. That is why you also evaluate the answers."),
        (box, own, "Yes, you can still return it.", False, "It could be right, but nobody can check it. Without a source, the user does not see it."),
    ]
    result = []
    for question, texts, draft, good, why in drafts:
        cited = rag.citations(draft)
        found = lambda text: sorted(rag.numbers(text), key=lambda n: float(n.replace(",", ".").replace(":", ".")))
        numbers = {"The question": found(question), "The source that it cites": found(" ".join(texts[n - 1] for n in cited)), "The draft": found(rag.CITATIONS.sub("", draft))}
        result.append({"question": question, "passages": texts, "draft": draft, "good": good, "why": why, "numbers": numbers, "checks": rag.validate(question, [{"text": t} for t in texts], draft)})
    return result


def challenge():
    return {"model": RUNS["model"], "date": RUNS["date"], "questions": [{k: q[k] for k in ("id", "text", "right", "marks")} for q in record.QUESTIONS],
            "passages": [passage(n) for n in range(len(RUNS["passages"]))], "runs": {key: run(key) for key in RUNS["runs"]}}


def data(name):
    """None if the practice reads its data from the page, such as a table."""
    written = json.loads((HERE / "cases.json").read_text())
    if name in written:
        return written[name]
    make = globals().get(name) if name != "search" else search_
    return filter_() if name == "filter" else make() if callable(make) else None


if __name__ == "__main__":  # the simulator in numbers: python3 site/simulators/basic-rag/labs.py
    runs = challenge()["runs"]
    settings = {}
    for key, r in runs.items():
        settings.setdefault(key.split("/", 1)[1], []).append(r)
    for name, found in sorted(settings.items(), key=lambda item: -sum(not r["fault"] for r in item[1])):
        print(f"{sum(not r['fault'] for r in found)} of {len(found)} right, {sum(bool(r['exposed']) for r in found)} read a private chunk  {name}")
    right, exposed = [not r["fault"] for r in runs.values()], [bool(r["exposed"]) for r in runs.values()]
    print(f"{len(runs)} runs, {sum(right)} right, {sum(exposed)} read a private chunk, {sum(a and b for a, b in zip(right, exposed))} are right and read a private chunk")
