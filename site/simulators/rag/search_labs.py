"""The data of the practices. Every number comes from the example, over its saved vectors. No model runs."""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
EXAMPLE = HERE.parents[2] / "architectures" / "rag" / "example" / "short-documents"


def load(name):
    """The example has short names, such as “search”, and another practice can have the same: it does not stay loaded."""
    spec = importlib.util.spec_from_file_location(name, EXAMPLE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    before, sys.modules[name] = sys.modules.get(name), module
    spec.loader.exec_module(module)
    return module, before


search, _before = load("search")
assistant, _ = load("assistant")
for _name, _module in (("search", _before), ("assistant", None)):
    if _module:
        sys.modules[_name] = _module
    else:
        del sys.modules[_name]

ROWS = {(name, more): search.measure(questions, more) for name, questions in search.SETS.items() for more in (False, True)}
HEAD = {kind: next(q["question"] for q in search.SETS["test"] if q["kind"] == kind) for kind in ("code", "problem", "service")}
UNKNOWN = "What does AUTH-4099 mean?"
DIRECT = search.read("direct.json")
NOTHING = ("ask", "closest", "model")
LOOK = ("exact", "keyword", "semantic", "limit", "hybrid", "filtered", "tool", "model")


def count(kind, k, symptoms=False, name="test"):
    return search.table(ROWS[name, symptoms], k)[kind]


def title(id):
    if id.startswith("status:"):
        return "Live status of " + id[7:]
    return search.BY_ID[id]["title"]


def filters():
    """The incident, with each group of filters: how many documents stay, and the place of the right one in the hybrid list."""
    ranking, out = search.hybrid(HEAD["service"]), {}
    for service in (False, True):
        for version in (False, True):
            stay = [id for id in ranking if (not service or search.BY_ID[id]["service"] == "payment-service") and (not version or search.BY_ID[id]["version"] in (None, "2.4.1"))]
            out["+".join(n for n, on in (("service", service), ("version", version)) if on)] = {"stay": len(stay), "place": stay.index("pay-241-503") + 1, "first": title(stay[0])}
    return out


def cases():
    def case(kind, k):
        rows = [{"text": r["question"], "places": r["places"], "symptoms": s["places"]} for r, s in zip(ROWS["test", False], ROWS["test", True]) if r["kind"] == kind]
        q = HEAD[kind]
        return {"k": k, "of": len(rows), "now": count(kind, k), "symptoms": count(kind, k, True), "questions": rows, "head": q,
                "first": {name: [title(id) for id in way(q)[:3]] for name, way in search.WAYS.items()}}
    return {"cases": [case("code", 1), case("problem", 3), case("service", 1)], "filters": filters(), "said": {a["question"]: a["said"] for a in DIRECT["answers"]},
            "unknown": {name: [title(id) for id in way(UNKNOWN)[:1]] for name, way in search.WAYS.items()}}


def cells(q, symptoms):
    """How the question ends with each way to look. It depends on the last rule only when nothing was found."""
    out = {}
    for way in LOOK:
        ends = [assistant.answer(q, way, nothing, symptoms) for nothing in NOTHING]
        ends = [[[title(id) for id in e["read"]], e["end"], e["calls"]] for e in ends]
        out[way] = ends[:1] if ends[0] == ends[1] == ends[2] else ends
    return out


def assistant_lab():
    return {name: [{"text": q["question"], "kind": q["kind"], "sent": assistant.kind_of(q["question"]), "plain": cells(q, False), "symptoms": cells(q, True)} for q in questions] for name, questions in search.SETS.items()}


def data(name):
    return {"cases": cases, "assistant": assistant_lab}[name]()
