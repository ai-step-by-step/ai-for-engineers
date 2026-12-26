"""The data of the practices about RAG. The searches are of decisions/assistant-search, and the map is the text of the entry page."""
import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("assistant_search_labs", HERE.parent / "assistant-search" / "labs.py")
search_labs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(search_labs)
search = search_labs.search


def cases():
    """The three questions, with the complete order of each search: the number of each document in the list."""
    number = {d["id"]: i for i, d in enumerate(search.DOCUMENTS)}
    found = search_labs.cases()
    for case, kind in zip(found["cases"], ("code", "problem", "service"), strict=True):
        case["right"] = number[next(q["right"] for q in search.SETS["test"] if q["kind"] == kind)]
        case["order"] = {name: [number[id] for id in way(case["head"])] for name, way in search.WAYS.items()}
    return {**found, "documents": [[d["title"], d["text"]] for d in search.DOCUMENTS]}


def need():
    """What a search returns when the question is about now, and what the tool says."""
    first = search.BY_ID[search.semantic("Is payment-service down right now?")[0]]
    return {"now": {"title": first["title"], "text": first["text"], "status": search_labs.assistant.STATUS["payment-service"]}}


def decisions():
    """The tables of the entry page, by level: they are the map and the line of links above each page."""
    text = (ROOT / "architectures" / "rag" / "README.md").read_text()
    text = text[text.index("<!-- map -->"):text.index("<!-- end of map -->")]
    levels = []
    for part in text.split("\n### ")[1:]:
        rows = [[cell.strip() for cell in line.strip("|").split("|")] for line in part.splitlines() if line.startswith("| [")]
        levels.append({"name": part.splitlines()[0], "about": part.split("\n\n")[1], "next": (re.search(r"^\*\*Go on when\*\* (.*)$", part, flags=re.M) or [None, ""])[1],
                       "decisions": [{"name": re.match(r"\[(.*?)\]", row[0])[1], "href": re.search(r"\((.*?)\)", row[0])[1], "question": row[1], "options": row[2], "when": row[3]} for row in rows]})
    return levels


def examples(*names):
    """The scripts of architectures/rag/example. They import each other, and other examples have the same names, so they do not stay loaded."""
    folder, before = str(ROOT / "architectures" / "rag" / "example"), dict(sys.modules)
    sys.path.insert(0, folder)
    for name in list(sys.modules):   # another example can have a script with this name
        if (pathlib.Path(folder) / f"{name}.py").exists():
            del sys.modules[name]
    found = [importlib.import_module(name) for name in names]
    sys.path.remove(folder)
    sys.modules.clear()
    sys.modules.update(before)
    return found


chunks, extract, embeddings, answers, testing, updates, talk, permissions, stages, operation, your_cuts = examples("chunks", "extract", "embeddings", "answers", "testing", "updates", "talk", "permissions", "stages", "operation", "your_cuts")
CUTS = {"200": "every 200", "400": "every 400", "800": "every 800", "section": "by section", "sentence": "by sentence", "parent": "by sentence, and give the section"}
ASKED = ("A customer wants their money back for something they paid four months ago", "Personal data was exposed. When do we write in the status page?", "The bank is back. How do I return to normal?")


def cuts():
    """Three questions, and what the model reads with each cut. And how many of all the questions are complete."""
    made = {id: chunks.CUTS[name]() for id, name in CUTS.items()}
    rows = {id: chunks.measure(c) for id, c in made.items()}
    questions = [q["question"] for q in chunks.QUESTIONS]
    count = lambda id, end: sum(r["end"] == end for r in rows[id])
    return {"cases": [{"question": q, "needs": chunks.QUESTIONS[questions.index(q)]["needs"],
                       "reads": {id: {"texts": chunks.read(q, c), "end": rows[id][questions.index(q)]["end"], "characters": rows[id][questions.index(q)]["characters"]} for id, c in made.items()}} for q in ASKED],
            "all": {id: {"chunks": len(c), "complete": count(id, "complete"), "half": count(id, "half"), "characters": round(sum(r["characters"] for r in rows[id]) / len(questions))} for id, c in made.items()}, "of": len(questions)}


def cutter():
    """A handbook in sentences, and how near each possible piece is to each question. The page cuts, and it computes nothing else."""
    y, scores = your_cuts, json.loads(your_cuts.SAVED.read_text())["scores"]
    ask = lambda q: {"text": q["question"], "needs": q["needs"], "mine": [round(x * 1e5) for x in scores[q["question"]]["mine"].values()], "others": [round(x * 1e5) for x in scores[q["question"]]["others"]]}
    return {"title": y.MINE[0]["title"], "headings": [s["heading"] for s in y.MINE], "sentences": y.SENTENCES, "sets": [[ask(q) for q in y.ASKED], [ask(q) for q in y.APART]],
            "others": [[c["give"].split("\n")[0], len(c["give"])] for c in y.OTHERS]}


def extraction():
    """The text of the PDF with each way, and which facts survive."""
    saved = extract.json.loads(extract.SAVED.read_text())
    return {"pages": saved, "facts": {way: [extract.survives(fact, pages) for fact in extract.FACTS] for way, pages in saved.items()}, "names": list(extract.FACTS), "words": list(extract.FACTS.values())}


QUESTIONS = [q["question"] for q in chunks.QUESTIONS]


def models():
    """One question in two languages, and what each model of embeddings finds first."""
    saved = json.loads(embeddings.SAVED.read_text())
    rows, n = embeddings.measure(saved), QUESTIONS.index("How often does an administrator have to log in?")
    headings = [s["give"].split("\n")[0] for s in embeddings.SECTIONS]

    def first(name, language):
        question = saved[name][language][n]
        order = sorted(range(len(headings)), key=lambda i: sum(x * y for x, y in zip(question, saved[name]["sections"][i])), reverse=True)
        return [headings[i] for i in order[:3]]

    count = lambda places, k: sum(p <= k for p in places)
    return {"questions": [embeddings.ENGLISH[n], embeddings.SPANISH[n]], "right": headings[embeddings.RIGHT[n]],
            "found": {name: {language: {"first": first(name, language), "place": r[language][n]} for language in ("english", "spanish")} for name, r in rows.items()},
            "all": {name: {"numbers": r["numbers"], **{key: [count(r[key], 1), count(r[key], 3)] for key in ("english", "spanish", "bits")}} for name, r in rows.items()}}


ANSWERED = ("Can I restart payment-service at midnight?", "The last release deleted data and now it fails. Do I go back?", "How long does it take to restart order-service?")
SAYS = ("Do not restart it between 23:50 and 00:20, because the daily settlement is running.", "No: “If the release had a migration that deleted or changed data, do not use it.”", "Nothing: the handbooks have the time of payment-service only.")


def answering():
    """Three questions, what the model wrote with each prompt, and how it ended."""
    ends = {p: answers.ends(p) for p in answers.PROMPTS}
    counts = {}
    for p in answers.PROMPTS:
        present, absent = answers.measure(p)
        counts[p] = {"present": present, "absent": absent}
    return {"cases": [{"question": q, "says": says, "ways": {p: {"said": answers.SAID[p][q], "end": ends[p][q]} for p in answers.PROMPTS}} for q, says in zip(ANSWERED, SAYS)], "all": counts}


def tests():
    """The same answers, seen by each kind of test."""
    count = lambda values: {kind: list(values).count(kind) for kind in ("right", "wrong", "no", "stopped", "search")}
    words = {p: testing.with_words(p) for p in answers.PROMPTS}
    wrong = "A user tried the wrong password all day. Can support unlock the account?"
    return {"found": sum(testing.found(q) for q in QUESTIONS), "of": len(QUESTIONS), "ends": {p: count(list(answers.ends(p).values())[:len(QUESTIONS)]) for p in answers.PROMPTS},
            "stages": {p: count(testing.stages(p).values()) for p in answers.PROMPTS}, "words": {p: sum(w.values()) for p, w in words.items()}, "example": {"question": wrong, "said": answers.SAID["free"][wrong], "words": words["free"][wrong], "source": next(s["text"] for s in chunks.sections() if s["heading"] == "Accounts that are locked")}}


CHANGED = {"a text changes": "Refund a payment by hand", "a permission is removed": "Restart the service", "the model changes": "Restart the service"}


def updating():
    """Three changes, and what the index says after each way of updating it."""
    out = []
    for change, name in CHANGED.items():
        source = updates.documents()
        updates.CHANGES[change](source)
        ways = {}
        for way in updates.WAYS:
            r = updates.run(change, way)
            ways[way] = {"right": r["right"], "embedded": r["embedded"], "model": r["after"][name]["model"], "access": r["after"][name]["access"], "text": r["after"][name]["text"].split(". ")[3]}
        out.append({"section": name, "ways": ways})
    return {"cases": out, "all": {change: {way: [r["right"], r["embedded"]] for way in updates.WAYS for r in [updates.run(change, way)]} for change in updates.CHANGES}, "sections": len(updates.documents())}


def talking():
    """Second questions, what the search receives with each way, and what it finds."""
    saved = json.loads(talk.SAVED.read_text())
    rows = {longer: talk.measure(saved, longer) for longer in (False, True)}
    row = lambda longer, asks: next(r for r in rows[longer] if r["asks"] == asks)
    chosen = [(False, "And at midnight?"), (False, "Now something else: how do I unlock an account?"), (True, "And at midnight?")]
    count = lambda some, way, k: sum(r["places"][way] <= k for r in some)
    ways = ["alone", "with the one before", "with all of them", "completed"]
    return {"cases": [{"before": [r["before"], *([talk.BETWEEN] if longer else [])], "asks": asks, "right": r["right"], "ways": {w: {"text": r["texts"][w], "place": r["places"][w], "first": talk.place(r["texts"][w])[:chunks.SEND]} for w in ways}} for longer, asks in chosen for r in [row(longer, asks)]],
            "all": {w: [count(rows[False][:10], w, 3), count(rows[False][10:], w, 3), count(rows[True][:10], w, 3), count(rows[True][10:], w, 3)] for w in ways}}


def using():
    """A wrong answer with its trace, a change compared question by question, and a wrong answer that nobody would report."""
    wrong, silent = "An administrator lost their phone and cannot use the second factor", "The last release deleted data and now it fails. Do I go back?"
    piece = lambda q: next(t for t in answers.documents(q) if all(n in t for n in chunks.QUESTIONS[QUESTIONS.index(q)]["needs"]))
    ends = {p: list(answers.ends(p).values())[:len(QUESTIONS)] for p in ("free", "exit")}
    return {"reported": {"question": wrong, "said": answers.SAID["free"][wrong], "read": [t.split("\n")[0] for t in answers.documents(wrong)], "piece": piece(wrong)},
            "change": {**testing.compare("free", "exit"), "right": [ends[p].count("right") for p in ends]}, "silent": {"question": silent, "said": answers.SAID["free"][silent], "piece": piece(silent)}}


ASKING = (("support", "Can I refund a payment that the customer is disputing?"), ("engineer", "How long does the first step of a payment-service release take?"), ("support", permissions.MORE[0]))


def allowed():
    """Three people, and which sections the model receives with each way of applying the permission."""
    show = lambda person, s: {"name": s["heading"], "may": permissions.may(person, s), "text": s["text"]}
    return {"cases": [{"person": person, "question": q, "reads": {way: [show(person, s) for s in f(q, person)] for way, f in permissions.WAYS.items()}, "order": [show(person, s)["name"] for s in permissions.order(q, permissions.SECTIONS)[:6]]} for person, q in ASKING],
            "all": {way: permissions.measure(way) for way in permissions.WAYS}, "may": {person: sum(permissions.may(person, s) for s in permissions.SECTIONS) for person in permissions.PEOPLE}}


SECOND = {"semantic": "semantic", "hybrid": "hybrid", "semantic, and 10 again": "again10", "hybrid, and 25 again": "again25"}
LOOKED = ("NOT-3304 since this morning", "Every time I deploy a new version, users have to log in again", "People say that the welcome mail did not come")


def second():
    """Three questions, and the first documents before and after a second look."""
    scores = json.loads(stages.SAVED.read_text())
    rows = stages.measure(scores)
    title = lambda id: search.BY_ID[id]["title"]

    def first(question, way):
        ranking = stages.FIRST[way.split(",")[0]](question)
        return (stages.rerank(question, ranking, scores, int(re.search(r"\d+", way)[0])) if "," in way else ranking)[:3]

    return {"cases": [{"question": q, "right": title(r["right"]), "ways": {id: {"place": r["places"][way], "first": [title(x) for x in first(q, way)]} for way, id in SECOND.items()}} for q in LOOKED for r in rows if r["question"] == q],
            "all": {id: [sum(0 < r["places"][way] <= k for r in rows) for k in (1, 3)] for way, id in SECOND.items()}, "of": len(rows)}


def incident():
    """What each check says in three incidents. In all of them the dashboard is green."""
    old, new = operation.SAVED["bge-small-en"], operation.SAVED["e5-small-multilingual"]
    first = lambda saved, sections: operation.first(embeddings.places(saved["english"], sections))
    headings = [s["give"].split("\n")[0] for s in embeddings.SECTIONS]

    def reads(asked, saved=old):
        question = saved["english"][QUESTIONS.index(asked)]
        return [headings[i] for i in sorted(range(len(headings)), key=lambda i: sum(x * y for x, y in zip(question, old["sections"][i])), reverse=True)[:3]]

    prompt, job = operation.prompt_changed(), running()["job"]
    asked = {"model": "Somebody stole an account. How do I throw the thief out right now?", "prompt": "Can I refund a payment that the customer is disputing?", "job": ASKED[0]}
    need = lambda q: next(s["heading"] for s in chunks.sections() if any(n in s["text"] for n in chunks.QUESTIONS[QUESTIONS.index(q)]["needs"]))
    return {"asked": asked, "need": {k: need(q) for k, q in asked.items()}, "reads": {"model": reads(asked["model"], new), "prompt": reads(asked["prompt"]), "job": reads(asked["job"])},
            "said": answers.SAID["exit"][asked["prompt"]], "sentence": "Never refund a payment that has an open dispute.", "of": len(QUESTIONS), "sections": len(headings),
            "arrives": {"before": first(old, old["sections"]), "model": first(new, old["sections"]), "rebuilt": first(new, new["sections"])},
            "right": prompt["fixed questions"], "no": prompt["not found"], "job": job}


def running():
    """Three failures without an error, and what each signal shows."""
    prompt, model, job = operation.prompt_changed(), operation.model_changed(), operation.job_stopped()
    refund = lambda text: re.search(r"[^.]*last \d+ days\.", text)[0].strip()
    return {"prompt": {"no": prompt["not found"], "right": prompt["fixed questions"]}, "model": {"found": model["right section in the first 3"]}, "job": {"different": job["sections that are different"], "source": refund(job["source"]), "index": refund(job["index"])}, "of": len(QUESTIONS)}


LABS = {"cuts": cuts, "cutter": cutter, "extract": extraction, "cases": cases, "assistant": search_labs.assistant_lab, "need": need, "map": decisions, "models": models, "answering": answering, "tests": tests, "updating": updating,
        "talking": talking, "using": using, "allowed": allowed, "second": second, "running": running, "incident": incident}


def data(name):
    return LABS[name]()
