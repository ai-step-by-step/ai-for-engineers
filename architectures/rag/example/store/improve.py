"""Level 2: learn from real use. Reports of wrong answers, and tests before each change.

python3 improve.py reports          each report with its trace: what the search found, and what the model wrote
python3 improve.py save             run the tests and save the result as the version to compare with
python3 improve.py compare          run them again: what your change repaired, and what it broke
python3 improve.py compare -k 1     the same, to see a change that breaks something
"""
import argparse
import json
import time

import chat
import evaluate
import rag


def lines(name):
    path = rag.LOGS / name
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def report(trace_id, comment="", user=None):
    """The button "this is wrong". It saves which answer, not a copy of it: the trace has the rest."""
    trace = next((t for t in lines("traces.jsonl") if t.get("id") == trace_id), None)
    if not trace or user and trace["user"] != user:  # nobody reports, or tests, the answers of another person
        return False
    with open(rag.LOGS / "reports.jsonl", "a") as file:
        file.write(json.dumps({"trace": trace_id, "comment": comment[:500], "when": time.strftime("%Y-%m-%d %H:%M")}) + "\n")
    return True


def stage(trace, source, understood=True):
    """Where to look, once a person says two things: which chunk has the answer (None: no document has it),
    and if the completed question asks the same as the user. Code cannot know them."""
    if not understood:
        return "question: it was completed wrong, so the rest answered another thing"
    if source is None:
        return "documents: nobody wrote it" if trace["answer"] == rag.NOT_FOUND else "answer: it should say that it did not find it"
    if source not in [p["id"] for p in trace["passages"]]:
        return "search: the right chunk did not arrive"
    if trace["answer"] != trace["draft"] and rag.NOT_FOUND not in trace["draft"]:
        return f"checks: the draft was rejected. It failed: {trace.get('reason', 'look at the draft')}"
    return "answer: the chunk was there"


def show_reports():
    traces = {t.get("id"): t for t in lines("traces.jsonl")}
    for r in lines("reports.jsonl"):
        t = traces.get(r["trace"])
        if not t:
            print(r["trace"], "its trace was deleted\n")
            continue
        print(f"{t['id']}  {t['when']}  {r['comment']}\n  asked:    {t.get('asked', t['question'])}\n  searched: {t['question']}")
        print(f"  method:   {t.get('search', {}).get('method', 'not saved')}")  # the traces of the first versions do not have it
        for p in t["passages"]:
            print("  found:   ", p["id"], p["score"], p.get("places", ""))
        print(f"  draft:    {t['draft']}")
        if t.get("reason"):
            print(f"  rejected, it failed: {t['reason']}")
        print(f"  answer:   {t['answer']}\n")


def run(db, k):
    """Two results for each test: if the answer is right, and if the model read only what this user may.
    The questions of a conversation are completed as in the chat."""
    answers, permissions = {}, {}

    def save(name, q, result):
        answers[name] = evaluate.passed(q, result)
        permissions[name] = not evaluate.exposed(result)

    for q in json.loads((rag.HERE / "questions.json").read_text()):
        save(f"{q['question']} ({q['user']})", q, rag.answer(db, q["question"], q["user"], k))
    for c in json.loads((rag.HERE / "conversations.json").read_text()):
        result = chat.reply(db, list(c["history"]), c["question"], "customer", k=k)
        save(f"{c['history'][-1]['question']} > {c['question']}", {**c, "kind": "answerable"}, result)
    return {"answers": answers, "permissions": permissions}


def changes(old, new):
    """The tests that a change repaired, and the ones that it broke. A total can hide both."""
    return [q for q in new if new[q] and not old.get(q, True)], [q for q in new if not new[q] and old.get(q, False)]


def compare(before, now):
    """False if something that worked is broken now, also when the total is better."""
    safe = True
    for part, new in now.items():
        old = before[part]
        repaired, broken = changes(old, new)
        print(f"{part}   before: {sum(old.values())} of {len(old)}   now: {sum(new.values())} of {len(new)}")
        for name, list_ in (("repaired", repaired), ("BROKEN", broken)):
            print(f"  {name}: {len(list_)}", *list_, sep="\n    ")
        safe = safe and not broken
    return safe


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["reports", "save", "compare"])
    parser.add_argument("-k", type=int, default=3)
    args = parser.parse_args()
    baseline = rag.HERE / "baseline.json"
    if args.command == "reports":
        show_reports()
        raise SystemExit
    db = rag.open_index()
    rag.ingest(db)
    if args.command == "compare" and not baseline.exists():
        raise SystemExit("First, save a version to compare with: python3 improve.py save")
    now = run(db, args.k)
    if args.command == "save":
        baseline.write_text(json.dumps(now, indent=1))
        print(*(f"{part}: {sum(result.values())} of {len(result)}" for part, result in now.items()), "Saved.", sep="\n")
    elif not compare(json.loads(baseline.read_text()), now):
        raise SystemExit(1)  # so that an automatic check stops the change
