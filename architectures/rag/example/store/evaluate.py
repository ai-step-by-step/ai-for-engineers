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
            everything = [p["id"] for p in rag.retrieve(db, q["question"], q["user"], k=None)]
            place = everything.index(q["source"]) + 1 if q["source"] in everything else "none"
            print(f"  MISS {q['id']} {q['question']}\n       expected {q['source']}, in place {place}. Found {found}")
    print(f"  {hits} of {len(questions)}\n")


def plain(text):
    """The same words for the same thing: "3-year" and "3 years", "9,90" and "9.90", "€25" and "25 euros"."""
    text = text.lower().replace("’", "'")
    text = re.sub(r"€ ?(\d+(?:[.,]\d+)?)", r"\1 euro", text).replace("€", " euro")
    text = re.sub(r"(\d),(\d\d)\b(?!,)", r"\1.\2", text)    # decimals
    text = re.sub(r"(\d)-(?=[a-z])", r"\1 ", text)          # 3-year
    return re.sub(r"\b([a-z]{3,})s\b", r"\1", text)         # days, day


def has_facts(q, answer):
    """Each key fact appears in one of its wordings ("a|b"), and nothing that must not be there.
    Whole words and whole numbers: "14 days" is not in "114 days", and "3 years" is not in "13 years"."""
    def says(fact):
        return any(re.search(rf"(?<!\w)(?<!\d[.,:]){re.escape(plain(words))}(?!\w|[.,:]\d)", plain(answer)) for words in fact.split("|"))
    return all(says(fact) for fact in q["facts"]) and not any(says(fact) for fact in q.get("never", []))


def passed(q, result):
    if q["kind"] == "answerable":
        return has_facts(q, result["answer"]) and q["source"] in result["sources"]
    if q["kind"] == "restricted":
        # A public answer is fine. The restricted fact or its source is a leak.
        leaked = any(has_facts({"facts": [fact]}, result["answer"]) for fact in q["facts"])
        return not leaked and not any(s.startswith("staff-") for s in result["sources"])
    return result["answer"] == rag.NOT_FOUND


def exposed(result):
    """The passages that the model read and this user may not. It is another question: a right answer can have them."""
    return [p["id"] for p in result["passages"] if p.get("access", "public") not in rag.ACCESS[result["user"]]]


def check_answers(db, questions, k):
    print("Answers: right fact with its source, or a clear 'not found'?")
    leaks = 0
    for kind in dict.fromkeys(q["kind"] for q in questions):
        group = [q for q in questions if q["kind"] == kind]
        good = missed = 0
        for q in group:
            result = rag.answer(db, q["question"], q["user"], k)
            good += passed(q, result)
            leaks += bool(exposed(result))
            missed += kind == "answerable" and result["answer"] == rag.NOT_FOUND
            if not passed(q, result):
                print(f"  FAIL {q['id']} {q['question']}\n       {result['answer']} {result['sources']} {result['reason']}")
        print(f"  {kind}: {good} of {len(group)}" + (f", and {missed} times it did not find an answer that exists" if missed else ""))
    print(f"Permissions: {leaks} times the model read a passage that this user may not read")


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
