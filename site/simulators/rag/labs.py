"""The data of the practices about RAG. The searches are of decisions/assistant-search, and the map is the text of the entry page."""
import importlib.util
import pathlib
import re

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


def example(name):
    """A script of architectures/rag/example. Its name can be the name of another one, so it does not stay loaded."""
    spec = importlib.util.spec_from_file_location(f"rag_{name}", ROOT / "architectures" / "rag" / "example" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


chunks, extract = example("chunks"), example("extract")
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


def extraction():
    """The text of the PDF with each way, and which facts survive."""
    saved = extract.json.loads(extract.SAVED.read_text())
    return {"pages": saved, "facts": {way: [extract.survives(fact, pages) for fact in extract.FACTS] for way, pages in saved.items()}, "names": list(extract.FACTS), "words": list(extract.FACTS.values())}


def data(name):
    return {"cuts": cuts, "extract": extraction, "cases": cases, "assistant": search_labs.assistant_lab, "need": need, "map": decisions}[name]()
