"""The data of the practice. The searches run here, over the saved vectors of the example. No model runs."""
import importlib.util
import pathlib

HERE = pathlib.Path(__file__).parent
spec = importlib.util.spec_from_file_location("how_to_search", HERE.parents[2] / "decisions" / "how-to-search" / "example" / "search.py")
search = importlib.util.module_from_spec(spec)
spec.loader.exec_module(search)
SETS = {name: [q for q in search.QUESTIONS if q["set"] == name] for name in ("test", "fresh")}
ROWS = {(name, signs): search.measure(questions, signs) for name, questions in SETS.items() for signs in (False, True)}


def count(kind, k, signs=False, name="test"):
    """How many questions have the right part in the first k, with each way."""
    return search.table(ROWS[name, signs], k)[kind]


def decide():
    case = lambda kind, k: {"k": k, "of": 10, "now": count(kind, k), "signs": count(kind, k, True),
                            "questions": [{"text": r["question"], "places": r["places"], "signs": s["places"]} for r, s in zip(ROWS["test", False], ROWS["test", True]) if r["kind"] == kind]}
    return {"cases": [case("code", 1), case("words", 3), case("both", 3)]}


def data(name):
    return {"decide": decide}[name]()
