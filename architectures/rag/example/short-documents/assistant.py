"""An assistant with a rule for each kind of question, and its evaluation. No model runs: we look at what the model would read.

python3 assistant.py            the rules of the agent, and then ours
python3 assistant.py --fresh    the same, with the questions that were set apart
"""
import re
import sys

import search

STATUS = search.read("company/status.json")
SEND = 3  # documents that the model reads
LIMIT = 0.6  # for “semantic, with a limit”. We chose it after we saw the questions, so it is optimistic


def kind_of(question):
    """The router: code, and no model. It looks for a pattern and does not understand the question."""
    if search.CODE.search(question):
        return "code"
    if re.search(r"\bnow\b|at this moment|in production|error rate", question, re.I):
        return "status"
    if any(s in question.lower() for s in search.SERVICES) or re.search(r"\d+\.\d+\.\d+", question):
        return "service"
    return "problem"


def look(way, question, symptoms=False):
    """What the assistant reads: documents, the live status of a service, or nothing."""
    if way == "tool":
        return [f"status:{s}" for s in STATUS if s in question.lower()][:1]
    if way == "model":
        return []
    if way == "limit":
        found = search.scores(question, symptoms)
        return [id for id in search.semantic(question, symptoms)[:SEND] if found[id] >= LIMIT]
    return search.WAYS[way](question, symptoms)[:SEND]


def answer(q, way, nothing, symptoms=False):
    """What happens with one question: what is read, how it ends, and how many times a model is called."""
    read = look(way, q["question"], symptoms)
    calls = way in ("semantic", "hybrid", "filtered", "limit")  # the vector of the question
    alone = way == "model"
    if not read and not alone:
        if nothing == "ask":
            return {"read": [], "end": "right" if q["kind"] == "nothing" else "asked", "calls": int(calls)}
        alone = nothing == "model"
        if nothing == "closest":
            read, calls = search.semantic(q["question"], symptoms)[:SEND], True
    writes = alone or way not in ("exact", "tool") or read[0] not in (*search.CODES.values(), *(f"status:{s}" for s in STATUS))
    right = f"status:{q['right']}" if q["kind"] == "status" else q["right"]
    return {"read": read, "end": "right" if right and right in read else "unsupported", "calls": int(calls) + int(writes)}


def evaluate(rules, questions, symptoms=False):
    return [{**q, "sent to": kind_of(q["question"]), **answer(q, rules[kind_of(q["question"])], rules["nothing"], symptoms)} for q in questions]


def total(rows):
    count = lambda end: sum(r["end"] == end for r in rows)
    return {"right": count("right"), "asked": count("asked"), "unsupported": count("unsupported"), "calls": sum(r["calls"] for r in rows), "of": len(rows)}


AGENT = {"code": "hybrid", "problem": "hybrid", "service": "hybrid", "status": "hybrid", "nothing": "closest"}
OURS = {"code": "exact", "problem": "semantic", "service": "filtered", "status": "tool", "nothing": "ask"}

if __name__ == "__main__":
    questions = search.SETS["fresh" if "--fresh" in sys.argv else "test"]
    for name, rules, symptoms in (("the agent: hybrid for everything", AGENT, False), ("one rule for each kind", OURS, False), ("the same, and symptoms in the guides", OURS, True)):
        rows = evaluate(rules, questions, symptoms)
        print(f"\n{name}: {total(rows)}")
        for r in rows:
            if r["end"] != "right":
                print(f"  {r['end']:<12} {r['question'][:70]:<70} {', '.join(r['read'])}")
