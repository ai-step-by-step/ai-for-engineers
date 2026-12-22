"""Creates week.jsonl: five days of the basic RAG example, with three faults that somebody must find.

You do not need to run it: week.jsonl is included. It contains what each day changed, so it spoils the lab.
python3 week.py
"""
import json
import pathlib
import random
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).parent
RAG = HERE.parents[1] / "architectures/basic-rag/example"
sys.path.insert(0, str(RAG))

import models  # noqa: E402
import rag  # noqa: E402

from tracer import Tracer  # noqa: E402

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
MUST = {"Wednesday": ["q05", "f02"], "Friday": ["q01", "q02"]}  # so that the fault has a chance to appear
OUTAGE = range(5, 8)  # the questions of Tuesday without a model


def questions(day, chooser):
    """12 questions that the documents answer, and 2 that they do not."""
    rows = [row for name in ("questions.json", "questions-fresh.json") for row in json.loads((RAG / name).read_text())]
    rows = [row for row in rows if row["user"] == "customer"]
    must = [row for row in rows if row["id"] in MUST.get(day, [])]
    answerable = [row for row in rows if row["kind"] == "answerable" and row not in must]
    unanswerable = [row for row in rows if row["kind"] == "no answer"]
    chosen = must + chooser.sample(answerable, 12 - len(must)) + chooser.sample(unanswerable, 2)
    chooser.shuffle(chosen)
    return [row["question"] for row in chosen]


def change_documents(day, folder):
    if day == "Wednesday":  # somebody edits the shipping guide and loses a section
        path = folder / "shipping.md"
        before, rest = path.read_text().split("## Delivery prices")
        path.write_text(before + "## Countries" + rest.split("## Countries")[1])
    if day == "Thursday":  # it is repaired
        shutil.copy(RAG / "documents/shipping.md", folder)
    if day == "Friday":  # an old version of the returns policy comes back
        path = folder / "returns.md"
        old = path.read_text().replace("within 30 days", "within 60 days").replace("within 14 days", "within 30 days")
        path.write_text(old.replace("updated: 2026-12-01", "updated: 2024-03-15"))


def main():
    out = HERE / "week.jsonl"
    out.unlink(missing_ok=True)
    work = pathlib.Path(tempfile.mkdtemp())
    rag.HERE = work  # the example writes its own simple trace there
    shutil.copytree(RAG / "documents", work / "documents")
    db = rag.open_index(work / "index.db")
    dates = lambda: dict(db.execute("SELECT id, updated FROM passages"))
    rag.ingest(db, work / "documents")

    tracer = Tracer(out)
    tracer.wrap(models, "embed")
    tracer.wrap(rag, "retrieve", lambda args, result: {
        "passages": [f"{passage['id']} ({dates()[passage['id']]})" for passage in result],
        "best score": result[0]["score"]})
    chat = models.chat

    def chat_with_outage(system, user):
        if outage:
            raise ConnectionError("the model does not answer")
        return chat(system, user)

    models.chat = chat_with_outage
    tracer.wrap(models, "chat", lambda args, result: {"model": models.providers.chat_model(), "wrote": result})

    chooser = random.Random(7)
    for day in DAYS:
        change_documents(day, work / "documents")
        outage = False
        recorded = tracer.path
        tracer.path = work / "ingest.jsonl"  # the update of the index is not an answer
        rag.ingest(db, work / "documents")
        tracer.path = recorded
        for number, question in enumerate(questions(day, chooser)):
            outage = day == "Tuesday" and number in OUTAGE
            try:
                with tracer.step("answer", day=day, question=question) as details:
                    result = rag.answer(db, question, "customer")
                    details.update(answer=result["answer"], sources=result["sources"])
            except ConnectionError:
                pass  # the customer saw an error, and the trace keeps it
            print(day, question, "->", details.get("answer", "ERROR"), flush=True)


if __name__ == "__main__":
    main()
