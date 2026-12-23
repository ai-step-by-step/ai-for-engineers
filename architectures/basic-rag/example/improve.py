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
    return "checks: the draft was rejected" if trace["answer"] != trace["draft"] and rag.NOT_FOUND not in trace["draft"] else "answer: the chunk was there"


def show_reports():
    traces = {t.get("id"): t for t in lines("traces.jsonl")}
    for r in lines("reports.jsonl"):
        t = traces.get(r["trace"])
        if not t:
            print(r["trace"], "its trace was deleted\n")
            continue
        print(f"{t['id']}  {t['when']}  {r['comment']}\n  asked:    {t.get('asked', t['question'])}\n  searched: {t['question']}")
        print("  found:   ", ", ".join(f"{p['id']} {p['score']}" for p in t["passages"]))
        print(f"  draft:    {t['draft']}\n  answer:   {t['answer']}\n")


def run(db, k):
    """Each test, and if it passed. The questions of a conversation are completed as in the chat."""
    results = {}
    for q in json.loads((rag.HERE / "questions.json").read_text()):
        results[f"{q['question']} ({q['user']})"] = evaluate.passed(q, rag.answer(db, q["question"], q["user"], k))
    for c in json.loads((rag.HERE / "conversations.json").read_text()):
        result = chat.reply(db, list(c["history"]), c["question"], "customer", k=k)
        results[f"{c['history'][-1]['question']} > {c['question']}"] = evaluate.passed({**c, "kind": "answerable"}, result)
    return results


def compare(before, now):
    repaired = [q for q in now if now[q] and not before.get(q, True)]
    broken = [q for q in now if not now[q] and before.get(q, False)]
    print(f"before: {sum(before.values())} of {len(before)}   now: {sum(now.values())} of {len(now)}")
    for name, list_ in (("repaired", repaired), ("BROKEN", broken)):
        print(f"{name}: {len(list_)}", *list_, sep="\n  ")
    return not broken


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
        print(f"{sum(now.values())} of {len(now)} tests pass. Saved.")
    elif not compare(json.loads(baseline.read_text()), now):
        raise SystemExit(1)  # so that an automatic check stops the change
