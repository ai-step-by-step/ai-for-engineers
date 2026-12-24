"""Draws the page about how to search, with the pencil of site/drawing.py: python3 site/simulators/how-to-search/drawing.py"""
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE)]
import labs
from drawing import card, save, t

words = lambda y, *rows, kind="blue": "".join(t(30, y + i * 25, r, 18.5, kind) for i, r in enumerate(rows))


def asks(question, kind, k, way, name, signs=False):
    n = labs.count(kind, k, signs)[way]
    return lambda: ('<path d="M20 92h232v62h-150l-18 18v-18h-64z" class="sheet"/>' + "".join(t(34, 118 + i * 24, line, 18.5) for i, line in enumerate(question)) + card(30, 200, name, 222, "found")
                    + words(276, f"right in {'the first place' if k == 1 else 'the first three'}:") + t(30, 318, f"{n} of 10", 30))


ABOUT = ("The same catalog of parts and four ways to ask, each with the search that worked best in our test. 1, “I need two PS-4401”: search by words, right in the first place in 10 of 10. "
         "2, “Rivo 300 hums and will not start”: hybrid, right in the first three in 8 of 10. 3, “It hums but does not get going”: by meaning, only 3 of 10. "
         "4, the same question after adding to the catalog how each failure is noticed: hybrid, 6 of 10.")
DECIDE = (ABOUT, [
    ("1 A number", "Written as in the catalog.", asks(["I need two", "PS-4401"], "code", 1, "keyword", "by words"), ["By meaning, two similar", "numbers are confused."]),
    ("2 Both", "A name, and what happens.", asks(["Rivo 300 hums and", "will not start"], "both", 3, "hybrid", "hybrid"), ["It needs a person who", "looks at three results."]),
    ("3 Other words", "Not in the catalog.", asks(["It hums but does", "not get going"], "words", 3, "semantic", "by meaning"), ["No search finds what", "the text does not say."]),
    ("4 A better text", "The same question.", asks(["It hums but does", "not get going"], "words", 3, "hybrid", "hybrid, and new text", True), ["Better, and it still", "fails 4 of 10."]),
])

if __name__ == "__main__":
    for kind, k, way, signs, n in (("code", 1, "keyword", False, 10), ("both", 3, "hybrid", False, 8), ("words", 3, "semantic", False, 3), ("words", 3, "hybrid", True, 6)):
        assert labs.count(kind, k, signs)[way] == n, "the description has another number"
    save(HERE.parents[2] / "decisions" / "how-to-search" / "assets", {"decide": DECIDE}, {})
