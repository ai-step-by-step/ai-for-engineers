"""Compare three ways to answer the same questions with the same model.

python3 compare.py
"""
import json
import time

import evaluate
import models
import rag


def no_documents(db, q):
    return models.chat("You answer questions from customers of an online store.", q["question"])


def all_documents(db, q):
    return rag.answer(db, q["question"], q["user"], k=1000)["answer"]


def basic_rag(db, q):
    return rag.answer(db, q["question"], q["user"])["answer"]


if __name__ == "__main__":
    db = rag.open_index()
    rag.ingest(db)
    questions = json.loads((rag.HERE / "questions.json").read_text())
    questions = [q for q in questions if q["kind"] == "answerable"]
    for approach in [no_documents, all_documents, basic_rag]:
        start, good = time.time(), 0
        print(approach.__name__)
        for q in questions:
            answer = approach(db, q)
            good += evaluate.has_facts(q, answer)
            if not evaluate.has_facts(q, answer):
                print(f"  FAIL {q['id']} {q['question']}\n       {answer[:200]!r}")
        print(f"  {good} of {len(questions)}, {(time.time() - start) / len(questions):.1f} s per question\n")
