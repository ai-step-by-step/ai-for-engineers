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


SEARCHES = ("keyword", "semantic", "hybrid", "filtered")


def words(text):
    return re.findall(r"[a-z0-9]+(?:[-.][a-z0-9]+)*", text.lower())


def cases():
    """Each question with a right document, and one code that does not exist: the first five of each search, and the words that they share."""
    number = {d["id"]: i for i, d in enumerate(search.DOCUMENTS)}
    share = lambda q, id: [w for w in dict.fromkeys(words(q)) if w in words(search.text(search.BY_ID[id]))]
    out = []
    for r in search.measure(search.SETS["test"]) + [{"question": search_labs.UNKNOWN, "kind": "nothing", "right": None, "places": {}}]:
        q = r["question"]
        first = {name: [number[id] for id in search.WAYS[name](q)[:5]] for name in SEARCHES}
        seen = {i for found in first.values() for i in found} | ({number[r["right"]]} if r["right"] else set())
        out.append({"text": q, "kind": r["kind"], "right": number.get(r["right"]), "places": r["places"], "first": first, "exact": [number[id] for id in search.exact(q)], "share": {i: share(q, search.DOCUMENTS[i]["id"]) for i in sorted(seen)}})
    return {"questions": out, "documents": [[d["title"], d["text"]] for d in search.DOCUMENTS]}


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


chunks, extract, embeddings, answers, testing, updates, talk, permissions, stages, operation, your_cuts, extract_next = examples("chunks", "extract", "embeddings", "answers", "testing", "updates", "talk", "permissions", "stages", "operation", "your_cuts", "extract_next")
CUTS = {"200": "every 200", "400": "every 400", "800": "every 800", "section": "by section", "sentence": "by sentence", "parent": "by sentence, and give the section"}
ASKED = ("A customer wants their money back for something they paid four months ago", "Personal data was exposed. When do we write in the status page?", "The bank is back. How do I return to normal?")


def cutter():
    """A handbook in sentences, and how near each possible piece is to each question. The page cuts, and it computes nothing else."""
    y, scores = your_cuts, json.loads(your_cuts.SAVED.read_text())["scores"]
    ask = lambda q: {"text": q["question"], "needs": q["needs"], "mine": [round(x * 1e5) for x in scores[q["question"]]["mine"].values()], "others": [round(x * 1e5) for x in scores[q["question"]]["others"]]}
    return {"title": y.MINE[0]["title"], "headings": [s["heading"] for s in y.MINE], "sentences": y.SENTENCES, "sets": [[ask(q) for q in y.ASKED], [ask(q) for q in y.APART]],
            "others": [[c["give"].split("\n")[0], len(c["give"])] for c in y.OTHERS]}


def extraction():
    """The text of two PDFs with each way, and which facts survive."""
    saved, after = json.loads(extract.SAVED.read_text()), json.loads(extract_next.SAVED.read_text())
    return {"pages": saved, "facts": {way: [extract.survives(fact, pages) for fact in extract.FACTS] for way, pages in saved.items()}, "names": list(extract.FACTS), "words": list(extract.FACTS.values()),
            "next": after, "after": {way: [extract_next.survives(fact, pages) for fact in extract_next.FACTS] for way, pages in after.items()}}


QUESTIONS = [q["question"] for q in chunks.QUESTIONS]


def models():
    """Each question in two languages: the place of its section with each model, and the first three sections."""
    saved = json.loads(embeddings.SAVED.read_text())
    rows = embeddings.measure(saved)

    def first(name, language, n):
        question, sections = saved[name][language][n], saved[name]["sections"]
        return sorted(range(len(sections)), key=lambda i: sum(x * y for x, y in zip(question, sections[i])), reverse=True)[:3]

    count = lambda places, k: sum(p <= k for p in places)
    return {"questions": {"english": embeddings.ENGLISH, "spanish": embeddings.SPANISH}, "right": embeddings.RIGHT, "sections": [s["give"].split("\n")[0] for s in embeddings.SECTIONS],
            "found": {name: {language: [[r[language][n], first(name, language, n)] for n in range(len(QUESTIONS))] for language in ("english", "spanish")} for name, r in rows.items()},
            "all": {name: {"numbers": r["numbers"], **{key: [count(r[key], 1), count(r[key], 3)] for key in ("english", "spanish", "bits")}} for name, r in rows.items()}}


JUDGED = ("Can I restart payment-service at midnight?", "I promoted the wrong bank key three days ago. Can I undo it?", "How often does an administrator have to log in?", "How long does it take to restart order-service?", "Can I deploy a bug fix on Friday?", "A user tried the wrong password all day. Can support unlock the account?")


def section_of(question):
    """The section that has what the answer needs."""
    needs = chunks.QUESTIONS[QUESTIONS.index(question)]["needs"]
    return next(s for s in chunks.sections() if any(n in s["text"] for n in needs))


def answering():
    """Six answers of the free prompt, next to the section that the model read, and how the 34 end with each prompt."""
    counts = {p: dict(zip(("present", "absent"), answers.measure(p))) for p in answers.PROMPTS}
    cards = []
    for q in JUDGED:
        s = section_of(q) if q in QUESTIONS else next(s for s in chunks.sections() if s["heading"] == "Restart the service")
        cards.append({"question": q, "section": s["heading"], "text": s["text"], "needs": chunks.QUESTIONS[QUESTIONS.index(q)]["needs"] if q in QUESTIONS else ["for payment-service"], "said": answers.SAID["free"][q], "end": answers.ends("free")[q]})
    return {"cards": cards, "all": counts}


def tests():
    """The same answers, seen by three tests: the search, a program that looks for words, and a person."""
    count = lambda values: {kind: list(values).count(kind) for kind in ("right", "wrong", "no", "stopped", "search")}
    words, ends = ({p: way(p) for p in ("free", "exit")} for way in (testing.with_words, answers.ends))
    rows = [{"text": q, "found": testing.found(q), "needs": x["needs"], "section": section_of(q)["text"], "ways": {p: {"said": answers.SAID[p][q], "words": words[p][q], "end": ends[p][q]} for p in words}} for q, x in zip(QUESTIONS, chunks.QUESTIONS)]
    return {"rows": rows, "found": sum(r["found"] for r in rows), "of": len(rows), "ends": {p: count([ends[p][q] for q in QUESTIONS]) for p in ends}, "stages": {p: count(testing.stages(p).values()) for p in ends}, "words": {p: sum(w.values()) for p, w in words.items()}}


CHANGED = ("Refund a payment by hand", "Accounts that are locked", "Restart the service")


def updating():
    """Four changes, and what the index has after each way of updating it, in the three sections that change."""
    short = lambda s: s and {"text": s["text"].split(". ")[3] if "60 days" in s["text"] or "90 days" in s["text"] else s["text"].split(". ")[0], "access": s["access"]}
    out = {}
    for change in updates.CHANGES:
        source = updates.documents()
        updates.CHANGES[change](source)
        model = "another-model" if change == "the model changes" else updates.MODEL
        ways = {}
        for way in updates.WAYS:
            r = updates.run(change, way)
            ways[way] = {"right": r["right"], "embedded": r["embedded"], "index": {n: r["after"].get(n) and {**short(r["after"][n]), "model": r["after"][n]["model"] == model, "equal": r["after"][n] == {**source[n], "model": model} if n in source else False} for n in CHANGED}}
        out[change] = {"source": {n: short(source.get(n)) for n in CHANGED}, "ways": ways}
    return {"cases": out, "all": {change: {way: [w["right"], w["embedded"]] for way, w in c["ways"].items()} for change, c in out.items()}, "sections": len(updates.documents())}


def talking():
    """Each second question, what the search receives with each way, and the place of the right section."""
    saved = json.loads(talk.SAVED.read_text())
    rows = {longer: talk.measure(saved, longer) for longer in (False, True)}
    count = lambda some, way, k: sum(r["places"][way] <= k for r in some)
    ways = ["alone", "with the one before", "with all of them", "completed"]
    show = lambda r: {w: [r["texts"][w], r["places"][w], talk.place(r["texts"][w])[0]] for w in ways}
    return {"between": talk.BETWEEN, "talks": [{"before": a["before"], "asks": a["asks"], "right": a["right"], "short": show(a), "long": show(b)} for a, b in zip(rows[False], rows[True])],
            "all": {w: [count(rows[False][:10], w, 3), count(rows[False][10:], w, 3), count(rows[True][:10], w, 3), count(rows[True][10:], w, 3)] for w in ways}}


def using():
    """A complaint with what was saved, a change compared question by question, and a wrong answer that nobody would report."""
    wrong, silent = "An administrator lost their phone and cannot use the second factor", "The last release deleted data and now it fails. Do I go back?"
    ends = {p: list(answers.ends(p).values())[:len(QUESTIONS)] for p in ("free", "exit")}
    return {"reported": {"question": wrong, "said": answers.SAID["free"][wrong], "now": answers.SAID["exit"][wrong], "read": [t.split("\n")[0] for t in answers.documents(wrong)], "section": section_of(wrong)["text"], "needs": chunks.QUESTIONS[QUESTIONS.index(wrong)]["needs"]},
            "change": {**testing.compare("free", "exit"), "right": [ends[p].count("right") for p in ends], "wrong": [ends[p].count("wrong") for p in ends]},
            "silent": {"question": silent, "said": answers.SAID["free"][silent], "now": answers.SAID["exit"][silent], "section": section_of(silent)["text"], "needs": chunks.QUESTIONS[QUESTIONS.index(silent)]["needs"]}}


ASKING = ("Can I refund a payment that the customer is disputing?", "How long does the first step of a payment-service release take?", permissions.MORE[0], "Our signing key was published by mistake", "I worked five hours last night for an incident. Do I come in the morning?")


def allowed():
    """Five questions with the 24 sections in order, who may read each one, and the count of each place of the filter."""
    number = {s["heading"]: i for i, s in enumerate(permissions.SECTIONS)}
    needs = lambda q: number[section_of(q)["heading"]] if q in QUESTIONS else number["The levels"]
    return {"sections": [{"name": s["heading"], "text": s["text"], "may": [permissions.may(p, s) for p in permissions.PEOPLE]} for s in permissions.SECTIONS], "people": list(permissions.PEOPLE),
            "questions": [{"text": q, "right": needs(q), "order": [number[s["heading"]] for s in permissions.order(q, permissions.SECTIONS)], "reads": {way: [[number[s["heading"]] for s in f(q, p)] for p in permissions.PEOPLE] for way, f in permissions.WAYS.items()}} for q in ASKING],
            "all": {way: permissions.measure(way) for way in permissions.WAYS}}


LOOKS = (0, 5, 10, 25)


def second():
    """The place of the right document for each question, with two searches and a second look at some of their results."""
    scores = json.loads(stages.SAVED.read_text())
    rows = []
    for q in stages.SHORT:
        ranking = {name: way(q["question"]) for name, way in stages.FIRST.items()}
        rows.append({"question": q["question"], "right": search.BY_ID[q["right"]]["title"], **{name: [search.place(stages.rerank(q["question"], r, scores, n), q["right"]) for n in LOOKS] for name, r in ranking.items()},
                     "first": {name: [search.BY_ID[stages.rerank(q["question"], r, scores, n)[0]]["title"] for n in LOOKS] for name, r in ranking.items()}})
    return {"rows": rows, "looks": LOOKS, "documents": len(search.DOCUMENTS)}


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


LABS = {"cutter": cutter, "extract": extraction, "cases": cases, "assistant": search_labs.assistant_lab, "need": need, "map": decisions, "models": models, "answering": answering, "tests": tests, "updating": updating,
        "talking": talking, "using": using, "allowed": allowed, "second": second, "incident": incident}


def data(name):
    return LABS[name]()
