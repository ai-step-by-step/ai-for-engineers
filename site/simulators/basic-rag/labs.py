"""The data of each practice, computed from the saved measurements with the code of the example.

build.py calls data(name) for each practice of a page, so the page only shows what Python decided. No model is called:
recorded/ has what the model read and wrote (record.py), and the similarities (measure.py).
"""
import json
import pathlib
import shutil
import statistics
import sys
import tempfile
from unittest import mock

HERE = pathlib.Path(__file__).parent
EXAMPLE = HERE.parents[2] / "architectures" / "basic-rag" / "example"
sys.path[:0] = [str(EXAMPLE), str(HERE)]

import evaluate
import improve
import measure
import rag
import record
import search

def recorded(name):
    return json.loads((HERE / "recorded" / f"{name}.json").read_text())


RUNS, VECTORS = recorded("challenge"), recorded("vectors")
CHUNKS = {c["id"]: c for c in VECTORS["chunks"]}
ASKED = {q["id"]: q for q in VECTORS["questions"]}
QUESTIONS = {q["id"]: q for q in record.QUESTIONS}
KNOWN = {q["text"] for q in record.QUESTIONS}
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
            "passages": [passage(n) for n in range(len(RUNS["passages"]))], "runs": {key: run(key) for key in RUNS["runs"]}, "second": second()}


def traced(name, facts, user):
    """A run of the challenge, or one of another recording, with its texts: "failures:germany/now"."""
    if ":" not in name:
        r = run(name, user)
        found = {"answer": r["answer"], "draft": r["draft"], "reason": r["reason"], "passages": [passage(n) for n, _ in r["passages"]], "exposed": len(r["exposed"])}
    else:
        file, key = name.split(":")
        r = recorded(file)["runs"][key]
        found = {"answer": r["answer"], "draft": r["draft"], "reason": r["reason"], "passages": [{"access": CHUNKS[id]["access"], "review": False, "text": CHUNKS[id]["text"]} for id in r["read"]],
                 "exposed": sum(CHUNKS[id]["access"] not in rag.ACCESS[user] for id in r["read"])}
    right = found["answer"] == rag.NOT_FOUND if not facts else evaluate.has_facts({"facts": facts}, found["answer"])
    return {**found, "right": right}


def diagnose():
    written = json.loads((HERE / "diagnose.json").read_text())
    failed = recorded("failures")["runs"]
    for c in written["cases"]:
        saved = failed.get(c["run"].split(":")[-1])
        c["user"] = saved["user"] if saved else "customer"
        c["question"] = saved["question"] if saved else QUESTIONS[c["run"].split("/")[0]]["text"]
        c["run"] = traced(c["run"], c["facts"], c["user"])
        c["changes"] = [{"words": words, "run": traced(run, c["facts"], c["user"]), "why": why} for words, run, why in c["changes"]]
    return written


def updating():
    """What rag.ingest() really does after each event. The vectors are not needed here, so they are replaced, and nothing calls a model."""
    def edit(name, old, new):
        def change(folder):
            text = (folder / f"{name}.md").read_text()
            assert old in text, old
            (folder / f"{name}.md").write_text(text.replace(old, new))
        return change

    stores = "---\ntitle: Stores\naccess: public\nupdated: 2026-12-23\n---\n\n## Opening hours\nOur store in Porto opens from 10:00 to 19:00, from Monday to Saturday.\n\n## Parking\nThere is free parking behind the store for two hours.\n"
    events = [  # id, words, what changes, model, version, the chunk to look at, and what to learn
        ("change", "A rule changes: 14 days are now 21", edit("returns", "within 14 days", "within 21 days"), {}, "returns#Opened items",
         "Until the update, the system answers 14 days, with a real source. The program compares a hash of each file, so it reads only this one again. It embeds all the chunks of the document, and only one of them is different: comparing each chunk would save the others."),
        ("add", "A new document: the opening hours", lambda folder: (folder / "stores.md").write_text(stores), {}, "stores#Opening hours",
         "Until the update, “What are your opening hours?” has no answer. Then it does, and no other document is embedded again."),
        ("delete", "A document is deleted: the gift cards", lambda folder: (folder / "gift-cards.md").unlink(), {}, "gift-cards#Validity",
         "This is the case that people forget. The document does not exist, and the index still has it: the system cites a rule that the store removed. A program that only looks at the files that exist never finds it. This one also looks for what is in the index and not in the folder."),
        ("permission", "A permission changes: loyalty points, only for staff", edit("account", "access: public", "access: staff"), {}, "account#Loyalty points",
         "The text is the same, so a hash of the text alone would see no change, and customers would read it for ever. Here the permission is inside the file, and the hash covers it. If your permissions are in another system, ask it on each search, or update them at once: every minute of delay is a minute of access. The vectors could stay as they are: this simple program calculates them again. Look at the 2 chunks: this program has one permission for each file, so “Delete your account” is in the same document and customers lose it too. If one section needs another permission, put it in its own document."),
        ("model", "Another embedding model", lambda folder: None, {"model": "another-model"}, "returns#Opened items",
         "The vectors of two models cannot be compared, so all of them are calculated again. In a real system, build a second index, compare it with your questions, and then switch. This program changes them in place, and there is no way back."),
        ("cut", "Another way to cut", lambda folder: None, {"version": "2"}, "returns#Opened items",
         "Someone changed the code that cuts, and no document changed. The program knows it because the hash includes INDEX_VERSION. If you forget to change that number, the old chunks stay, and the new ones are mixed with them as the documents change."),
        ("nothing", "Nothing changes", lambda folder: None, {}, "returns#Opened items",
         "The program reads the 8 files to compare them, and calculates nothing. So you can run it every few minutes."),
    ]
    result = []
    for id, words, change, options, look, why in events:
        folder = pathlib.Path(tempfile.mkdtemp()) / "documents"
        shutil.copytree(EXAMPLE / "documents", folder)
        db, embedded = rag.open_index(":memory:"), []
        fake = {"embed": lambda texts, kind: embedded.extend(texts) or [[0.0]] * len(texts), "embed_model": lambda: "the model"}
        with mock.patch.multiple(rag.models, **fake):
            rag.ingest(db, folder)
            read = lambda: {row[0]: row[1:] for row in db.execute("SELECT id, text, access FROM passages")}
            before = read()
            change(folder)
            files = len(list(folder.glob("*.md")))
            embedded.clear()
            with mock.patch.multiple(rag.models, embed_model=lambda: options.get("model", "the model")), mock.patch.object(rag, "INDEX_VERSION", options.get("version", rag.INDEX_VERSION)):
                updated = rag.ingest(db, folder)
        after = read()
        db.close()
        shutil.rmtree(folder.parent)
        see = lambda index: {"text": index[look][0].split("\n")[1], "customer": index[look][1] in rag.ACCESS["customer"]} if look in index else None
        result.append({"id": id, "words": words, "why": why, "look": look, "before": see(before), "after": see(after), "counts": {
            "Files compared": files, "Documents updated": updated, "Chunks embedded again": len(embedded),
            "Chunks that did not change": sum(1 for i, row in after.items() if before.get(i) == row and row[0] not in embedded), "Chunks deleted": len(before.keys() - after.keys())},
            "needed": 0 if id == "permission" else len(after) if id in ("model", "cut") else sum(1 for i, row in after.items() if i not in before or before[i][0] != row[0])})
    return result


def judged(version):
    """Each test of a version, judged with evaluate.py: is the answer right, and did the model read only what this user may?"""
    saved, result = recorded("versions"), {}
    for q in saved["tests"]:
        r = saved["runs"][f"{version}/{q['id']}"]
        r["passages"] = [{"id": id, "access": CHUNKS[id]["access"]} for id in r["read"]]
        result[q["id"]] = {"group": q["group"], "question": q["question"], "user": q["user"], "kind": q["kind"], "answer": r["answer"], "right": evaluate.passed(q, r), "restricted": q["kind"] == "restricted",
                           "private": len(evaluate.exposed(r)), "chunks": len(r["read"]), "characters": r["characters"], "seconds": r["times"]["answer"]}
    return result


def improving():
    written = json.loads((HERE / "improving.json").read_text())
    for c in written:
        before, now = ({id: q for id, q in judged(version).items() if q["kind"] != c.get("without")} for version in (c["before"], c["now"]))
        c["tests"] = [{"question": q["question"], "user": q["user"], "before": [q["right"], q["private"], q["answer"]], "now": [now[id]["right"], now[id]["private"], now[id]["answer"]], "restricted": q["restricted"]} for id, q in before.items()]
        c["changes"] = {part: [len(found) for found in improve.changes({id: test(q) for id, q in before.items()}, {id: test(q) for id, q in now.items()})]
                        for part, test in {"answers": lambda q: q["right"], "permissions": lambda q: not q["private"]}.items()}
    return written


def second():
    """The two systems that win the challenge, with its questions and with the others."""
    systems = {}
    for name, k, version in (("A", 3, "three chunks"), ("B", 6, "six chunks")):
        known = [run(f"{id}/section/{k}/public/official") for id in QUESTIONS]
        others = [q for q in judged(version).values() if q["question"] not in KNOWN]  # five of the six are also in the test files
        systems[name] = {
            "Chunks for each question": k,
            "The 6 questions of the challenge": f"{sum(not r['fault'] for r in known)} of {len(known)} right",
            "Characters of chunks, in those 6": sum(len(passage(n)["text"]) for r in known for n, _ in r["passages"]),
            **{words: f"{sum(q['right'] for q in found)} of {len(found)} right" for words, found in {
                "Other questions, which we used to improve the example": [q for q in others if q["group"] == "tests"],
                "Questions that nobody used to improve it": [q for q in others if q["group"] == "apart"]}.items()},
            f"Characters of chunks, in those {len(others)}": sum(q["characters"] for q in others),
            "Questions with a private chunk": sum(bool(r["exposed"]) for r in known) + sum(bool(q["private"]) for q in others),
            "Time to write an answer, half of them": f"{statistics.median(q['seconds'] for q in others):.1f} s or less",
        }
    a, b = ({id: q for id, q in judged(version).items() if q["question"] not in KNOWN} for version in ("three chunks", "six chunks"))
    advice = ("The totals are the same again, and each system answers a question that the other loses. With the same quality, we would deploy A: half of the text, and less time. "
              f"It is a decision, and not a proof: {len(a)} questions, one run, and a small collection. We would change it if, with your questions, the right chunk is often in place 4, 5, or 6, or if many answers need several chunks.")
    return {"systems": systems, "advice": advice, "different": [{"question": a[id]["question"], "user": a[id]["user"], "A": a[id]["answer"], "B": b[id]["answer"], "right": "A" if a[id]["right"] else "B"} for id in a if a[id]["right"] != b[id]["right"]]}


def stages():
    written, saved = json.loads((HERE / "stages.json").read_text()), recorded("stages")
    questions = {f"{q['group']}/{q['id']}": q for q in saved["questions"]}
    name = lambda id: saved["chunks"][id].split("\n")[0]
    for c in written:
        q = questions[c["id"]]
        c.update({"question": q["question"], "right": name(q["source"]), "searched": q["searched"], "all": q["all"],
                  "places": {way: ids.index(q["source"]) + 1 if q["source"] in ids else 0 for way, ids in q["lists"].items()},
                  "top": {way: [name(id) for id in q["lists"][way][:5]] for way in ("hybrid", "reranked")},
                  "answers": {way: {"answer": r["answer"], "right": q["source"] in r["sources"]} for way, r in q["answers"].items()}})
    return {"total": saved["total"], "cases": written}


def fusion():
    """The points of each list, with search.points() of the example."""
    written, saved = json.loads((HERE / "fusion.json").read_text()), recorded("stages")
    questions = {f"{q['group']}/{q['id']}": q for q in saved["questions"]}
    for c in written:
        q = questions[c["id"]]
        lists = [q["lists"]["semantic"], q["lists"]["keyword"]]
        parts, total = [search.points([one]) for one in lists], search.points(lists)
        order = sorted(total, key=total.get, reverse=True)
        c.update({"question": q["question"], "kind": q["kind"], "rows": [{"name": saved["chunks"][id].split("\n")[0], "right": id == q["source"], "place": place,
                  "places": [one.index(id) + 1 if id in one else 0 for one in lists], "points": [round(part.get(id, 0), 4) for part in parts], "total": round(total[id], 4)} for place, id in enumerate(order, 1)]})
    return written


def talk():
    """The same last question after different turns. talk.json says what a right answer is in each one, and evaluate.py compares."""
    runs, turns = recorded("conversations")["runs"], record.TURNS
    questions = {id: question for id, question, *_ in record.TALKS}
    result = []
    for c in json.loads((HERE / "talk.json").read_text()):
        for o in c["options"]:
            test = {**o, "kind": "answerable" if o["facts"] else "no answer"}
            o["turns"], o["ways"] = [turns[name] for name in o["before"].split("+")], {}
            for way in ("last", "all", "completed"):
                r = runs[f"{c['id']}/{o['before']}/{way}"]
                o["ways"][way] = {"searched": r["question"], "answer": r["answer"], "place": r["all"].index(o["source"]) + 1 if o["source"] else 0, "read": [title(id) for id in r["read"]],
                                  "right": evaluate.passed(test, r)}
        result.append({"question": questions[c["id"]], "options": [{**o, "source": o["source"] and title(o["source"])} for o in c["options"]]})
    return result


def building():
    return json.loads((HERE / "building.json").read_text())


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
