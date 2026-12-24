"""Draws the pages about evaluation, with the pencil of site/drawing.py: python3 site/simulators/evaluation/drawing.py

The numbers come from recorded.json and from chance.py.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE)]
import labs
from drawing import card, row, save, t

words = lambda y, *rows, kind="blue": "".join(t(30, y + i * 25, r, 18.5, kind) for i, r in enumerate(rows))
RUNS = labs.chance.runs(.9, 14, 20)
RANGES = [(f"{k} of {n}", labs.chance.between(k, n)) for k, n in ((13, 14), (90, 100), (900, 1000))]


def twenty():
    bars = "".join(f'<rect x="{30 + i * 11}" y="{300 - 180 * x / 14:.0f}" width="8" height="{180 * x / 14:.0f}" class="line body"/>' for i, x in enumerate(RUNS))
    return bars + '<path d="M26 138H254" class="line none thick"/>' + t(30, 334, f"from {min(RUNS)} to {max(RUNS)}, of 14", 18.5, "blue")


def ranges():
    art = ""
    for i, (name, (low, high)) in enumerate(RANGES):
        y, x = 128 + i * 66, lambda p: 30 + (p - .6) * 555
        art += t(30, y, name, 19) + t(252, y, f"{low:.0%} to {high:.0%}", 18, "blue", "end") + f'<path d="M30 {y + 20}H252" class="thin"/><rect x="{x(low):.0f}" y="{y + 12}" width="{x(high) - x(low):.0f}" height="16" class="line head"/>'
    return art + words(334, "The real value is inside.")


def changed():
    return t(30, 126, "wrong, and now right", 19) + t(252, 126, "10", 19, "blue", "end") + '<rect x="30" y="136" width="200" height="16" class="line head"/>' + t(30, 192, "right, and now wrong", 19) + t(252, 192, "2", 19, "blue", "end") + '<rect x="30" y="202" width="40" height="16" class="line body"/>' + words(270, "The other 48 say nothing", "about which is better.")


def apart():
    return card(30, 104, "A refund without a yes", 222, "private") + words(182, "One is enough to stop.") + card(30, 216, "58 of 60 passed", 222) + words(294, "A total does not", "show which two.")


SCORE = (f"Four ideas about a result, in drawings. 1, the same system, right 9 of 10 times, runs 20 evaluations of 14 tests and gets from {min(RUNS)} to {max(RUNS)}. 2, what each result can mean: " + ", ".join(f"{n}, from {a:.0%} to {b:.0%}" for n, (a, b) in RANGES)
         + ". 3, with the same tests, look only at the ones that changed: 10 are right now and 2 are wrong now. 4, some errors are not counted with the others, such as a refund that nobody approved.", [
    ("1 Luck", "One system, 20 times.", twenty, ["You see only one bar,", "and it can be lucky."]),
    ("2 The range", "More tests, less doubt.", ranges, ["13 of 14 is not 93%:", "it is 69% to 99%."]),
    ("3 The change", "The same 60 tests.", changed, ["With other tests, you", "compare two things."]),
    ("4 Apart", "What cannot happen.", apart, ["A total hides the error", "that costs the most."]),
])

SMALL, _, _, LARGE = labs.REVIEWERS
found, wrong = labs.chance.rejected(1000, .05, LARGE["found"] / 23, LARGE["rejected"] / 23)


def mark(r):
    right = r["found"] + 23 - r["rejected"]
    return right, f'<rect x="30" y="{{y}}" width="{222 * right / 46:.0f}" height="16" class="line {{k}}"/>'


def two():
    art = ""
    for i, (r, name) in enumerate(((SMALL, "small, no source"), (labs.REVIEWERS[1], "small, with source"), (LARGE, "larger, with reasons"))):
        right, bar = mark(r)
        art += t(30, 128 + i * 60, name, 18.5) + t(252, 128 + i * 60, str(right), 18.5, "blue", "end") + bar.format(y=138 + i * 60, k="head" if i == 2 else "body")
    return art + words(326, "Right, of 46. A coin: 23.")


REVIEW = (f"How to use a model as a reviewer, in four steps. 1, people mark 46 answers, 23 good and 23 bad. 2, three reviewers mark the same ones: the small model is right in about half, as a coin, and a larger one with precise questions and a reason in {mark(LARGE)[0]}. 3, count two errors apart: the bad ones that it accepts and the good ones that it rejects. "
          f"4, of 1,000 answers with 50 bad, it rejects {round(found + wrong)}, and {round(found)} of them are bad.", [
    ("1 People first", "They mark some.", lambda: card(30, 104, "23 good", 104, "found") + card(148, 104, "23 bad", 104, "private") + words(190, "Two people, the same", "answers. If they do not", "agree, define “bad”."), ["Without this, you do not", "know if it is right."]),
    ("2 Compare", "The same 46 answers.", two, ["It always gives a mark,", "also when it is a coin."]),
    ("3 Two errors", "Apart, of 23 and 23.", lambda: t(30, 128, "it accepts a bad one", 19) + t(252, 128, str(23 - LARGE["found"]), 19, "blue", "end") + t(30, 190, "it rejects a good one", 19) + t(252, 190, str(LARGE["rejected"]), 19, "blue", "end") + words(262, "A user sees the first.", "Your team reads the", "second one."), ["One percentage hides", "which one it makes."]),
    ("4 In real use", "1,000 answers, 50 bad.", lambda: card(30, 104, f"{round(found + wrong)} rejected", 222) + words(184, f"{round(found)} of them are bad,", f"and {round(wrong)} are good.") + words(262, "Few are bad, so the", "good ones fill the list."), ["“Rejected” does not", "mean “bad”."]),
])


def day(name, a, b):
    return lambda: t(30, 128, "errors", 19) + t(252, 128, a[0], 19, a[1], "end") + '<path d="M30 140H252" class="thin"/>' + t(30, 172, "“not found”", 19) + t(252, 172, a[2], 19, a[3], "end") + '<path d="M30 184H252" class="thin"/>' + words(232, *b)


OBSERVE = ("Three looks at an assistant, and what they start. 1, does it fail? On Tuesday there are 3 errors, and an ordinary alarm sees them. 2, does it answer? On Wednesday there are 4 “not found” when 2 are usual, because a section was lost. "
           "3, is it true? On Friday the numbers are the usual ones, and it says 60 days when the policy says 30. 4, each fault that you find becomes a check or a test.", [
    ("1 Does it fail?", "Tuesday.", day("Tue", ("3", "red", "2", "blue"), ("The model did not", "answer. An ordinary", "alarm sees it.")), ["It is the easy one, and", "often the only alarm."]),
    ("2 Does it answer?", "Wednesday.", day("Wed", ("0", "blue", "4", "red"), ("A section of a document", "was lost. Count each", "kind of answer.")), ["For the program, “not", "found” is a success."]),
    ("3 Is it true?", "Friday.", day("Fri", ("0", "blue", "2", "blue"), ("“You have 60 days.”", "The policy says 30: an", "old document came back.")), ["All the numbers are", "good, and it is false."]),
    ("4 And then", "Do not lose it.", lambda: card(30, 104, "a known question", 222, "found") + card(30, 162, "a check in code", 222, "found") + card(30, 220, "a better alarm", 222, "found") + words(304, "Each fault leaves", "one of them."), ["Without this, you will", "find it again."]),
])

if __name__ == "__main__":
    save(HERE.parents[2] / "concepts" / "evaluation" / "assets", {"score": SCORE, "review": REVIEW, "observe": OBSERVE}, {})
