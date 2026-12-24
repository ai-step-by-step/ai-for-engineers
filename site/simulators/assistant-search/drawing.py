"""Draws the page about the search of an assistant, with the pencil of site/drawing.py: python3 site/simulators/assistant-search/drawing.py"""
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE)]
import labs
from drawing import card, save, t


def asks(question, name, *result):
    return lambda: ('<path d="M20 92h232v62h-150l-18 18v-18h-64z" class="sheet"/>' + "".join(t(34, 118 + i * 24, line, 18.5) for i, line in enumerate(question)) + card(30, 200, name, 222, "found")
                    + "".join(t(30, 278 + i * 27, line, 18.5, "blue") for i, line in enumerate(result)))


ABOUT = ("One assistant and four questions, each with a different way to look. 1, “What does AUTH-4012 mean?”: exact lookup, with no AI; a code that does not exist gives nothing. "
         "2, “Users have to log in again after each deploy”: semantic search, the right guide in place 1, and with hybrid in place 9. "
         "3, “503 in payment-service 2.4.1”: hybrid with filters, place 1, and without filters the incident of version 2.3.0 is first. 4, “Is payment-service down right now?”: a monitoring tool, because the documents only have an old incident.")
DECIDE = (ABOUT, [
    ("1 A code", "It exists, or it does not.", asks(["What does", "AUTH-4012 mean?"], "exact lookup", "8 of 8, and no AI"), ["If the code does not", "exist, it can say so."]),
    ("2 A problem", "Said in other words.", asks(["Users log in again", "after each deploy"], "semantic search", "the guide: place 1", "with hybrid: place 9"), ["Joining two lists can", "lose the good one."]),
    ("3 An incident", "Of one version.", asks(["payment-service", "2.4.1 returns 503"], "hybrid, with filters", "the incident: place 1", "without filters: 2.3.0"), ["What must be equal", "is a filter."]),
    ("4 The state", "Of this moment.", asks(["Is payment-service", "down right now?"], "a monitoring tool", "now: degraded"), ["The documents only", "have an old incident."]),
])

BEGIN = ("One assistant and four questions that it receives: “What does AUTH-4012 mean?”, “Users have to log in again after each deploy”, “payment-service 2.4.1 returns 503”, and “Is payment-service down right now?”. For each one there is an open question: where should it look?", [
    ("1 A code", "From a screen.", asks(["What does", "AUTH-4012 mean?"], "?"), ["The documents have", "four similar codes."]),
    ("2 A problem", "From a chat.", asks(["Users log in again", "after each deploy"], "?"), ["The guide says it", "in other words."]),
    ("3 An incident", "From a team.", asks(["payment-service", "2.4.1 returns 503"], "?"), ["Another version had", "the same error."]),
    ("4 The state", "From a person on call.", asks(["Is payment-service", "down right now?"], "?"), ["There is a document", "about an old outage."]),
])

if __name__ == "__main__":
    head = {kind: next(r["places"] for r in labs.ROWS["test", False] if r["question"] == q) for kind, q in labs.HEAD.items()}
    assert labs.count("code", 1)["exact"] == 8 and (head["problem"]["semantic"], head["problem"]["hybrid"], head["service"]["filtered"]) == (1, 9, 1), "the drawing has another number"
    assert "2.3.0" in labs.filters()[""]["first"] and labs.assistant.STATUS["payment-service"]["state"] == "degraded"
    save(HERE.parents[2] / "decisions" / "assistant-search" / "assets", {"begin": BEGIN, "decide": DECIDE}, {})
