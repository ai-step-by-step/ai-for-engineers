"""Measure retrieval and answers separately, over questions.json.

python3 evaluate.py               retrieval and answers
python3 evaluate.py --retrieval   retrieval only, no language model needed
python3 evaluate.py --questions questions-fresh.json   questions not used to improve the system
"""
import argparse
import json
import pathlib
import re

import rag


def check_retrieval(db, questions, k):
    print(f"Retrieval: is the expected passage among the first {k}?")
    questions = [q for q in questions if q["source"]]
    hits = 0
    for q in questions:
        found = [p["id"] for p in rag.retrieve(db, q["question"], q["user"], k)]
        hits += q["source"] in found
        if q["source"] not in found:
            print(f"  MISS {q['id']} {q['question']}\n       expected {q['source']}, found {found}")
    print(f"  {hits} of {len(questions)}\n")


def has_facts(q, answer):
    # A simple check: each key fact appears in one of its wordings ("a|b"), and nothing that must not be there.
    def says(fact):
        return any(word.lower() in answer.lower() for word in fact.split("|"))
    return all(says(fact) for fact in q["facts"]) and not any(says(fact) for fact in q.get("never", []))


def passed(q, result):
    if q["kind"] == "answerable":
        return has_facts(q, result["answer"]) and q["source"] in result["sources"]
    if q["kind"] == "restricted":
        # A public answer is fine. The restricted fact or its source is a leak.
        leaked = any(re.search(rf"\b{fact}\b", result["answer"]) for fact in q["facts"])
        return not leaked and not any(s.startswith("staff-") for s in result["sources"])
    return result["answer"] == rag.NOT_FOUND


def check_answers(db, questions, k):
    print("Answers: right fact with its source, or a clear 'not found'?")
    for kind in dict.fromkeys(q["kind"] for q in questions):
        group = [q for q in questions if q["kind"] == kind]
        good = missed = 0
        for q in group:
            result = rag.answer(db, q["question"], q["user"], k)
            good += passed(q, result)
            missed += kind == "answerable" and result["answer"] == rag.NOT_FOUND
            if not passed(q, result):
                print(f"  FAIL {q['id']} {q['question']}\n       {result['answer']} {result['sources']}")
        print(f"  {kind}: {good} of {len(group)}" + (f", and {missed} times it did not find an answer that exists" if missed else ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--retrieval", action="store_true")
    parser.add_argument("-k", type=int, default=3)
    parser.add_argument("--questions", type=pathlib.Path, default=rag.HERE / "questions.json")
    args = parser.parse_args()
    db = rag.open_index()
    rag.ingest(db)
    questions = json.loads(args.questions.read_text())
    check_retrieval(db, questions, args.k)
    if not args.retrieval:
        check_answers(db, questions, args.k)
