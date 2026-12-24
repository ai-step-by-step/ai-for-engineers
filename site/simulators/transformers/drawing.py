"""Draws the page about transformers, with the pencil of site/drawing.py: python3 site/simulators/transformers/drawing.py

The numbers come from recorded.json.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1]))
from drawing import PAPERS, card, draw, flow, t

ASSETS = HERE.parents[2] / "concepts" / "transformers" / "assets"
FOUND = json.loads((HERE / "recorded.json").read_text())
HEAD = next(h for h in FOUND["heads"]["heads"] if (h["layer"], h["head"]) == (11, 8))
LAST = next(x for x in FOUND["layers"] if x["text"].startswith("When"))["after"][-1]
ABOUT = ("Technical drawing of a transformer in four steps. 1, numbers: each token becomes a vector. 2, look back: the token “to” takes information from the tokens before it, mostly from “Mary”. "
         "3, transform: a small network changes each vector. Steps 2 and 3 repeat 12 times. 4, score: each token of the vocabulary gets a probability, and “Mary” gets 45%. "
         "In red, what each step means for you: it sees tokens and not letters, it sees only the context, what it learned can be old or wrong, and probable is not the same as true.")


def numbers():
    art = ""
    for i, word in enumerate(["Mary", "gave", "drink", "to"]):
        y = 96 + i * 66
        art += card(22, y, word, 82) + f'<path d="M110 {y + 22}h26m-9 -7l9 7l-9 7" class="line none"/>'
        art += "".join(f'<rect x="{146 + n * 19}" y="{y + 8}" width="19" height="28" class="sheet {"body" if (i * 3 + n * 5) % 4 < 2 else "head" if (i + n) % 3 == 0 else ""}"/>' for n in range(5)) + t(246, y + 30, "…", 20)
    return art


def look():
    tokens = FOUND["heads"]["tokens"]
    art = card(174, 214, "to", 78, "found")
    for i, place in enumerate([1, 3, 10, 12]):  # Mary, the first John, gave, drink
        y, share = 92 + i * 56, HEAD["looks"][place]
        art += card(22, y, tokens[place].strip(), 82, "found" if place == 1 else "")
        art += f'<path d="M174 236Q132 236 110 {y + 22}" class="line none" style="stroke-width:{1.5 + 14 * share:.1f}"/>'
    art += t(134, 112, f"{HEAD['looks'][1]:.0%}", 24, "red")
    return art + card(22, 326, "what comes next", 230, "private") + t(238, 355, "?", 24, "red", "end")


def transform():
    left, middle, right = [(56, y) for y in (150, 200, 250)], [(136, y) for y in (125, 175, 225, 275)], [(216, y) for y in (150, 200, 250)]
    art = "".join(f'<path d="M{a} {b}L{c} {d}" class="thin"/>' for one, two in ((left, middle), (middle, right)) for a, b in one for c, d in two)
    art += "".join(f'<circle cx="{x}" cy="{y}" r="13" class="line {kind}"/>' for dots, kind in ((left, "sheet"), (middle, "head"), (right, "body")) for x, y in dots)
    return art + '<path d="M222 318H50m12 -9l-12 9l12 9" class="line none thick"/>' + t(136, 350, "2 and 3 repeat 12 times", 19, "ink", "middle")


def score():
    art = ""
    for i, (word, p) in enumerate(LAST + [[" John", next(p for w, p in FOUND["fourth"] if w == " John")]]):
        y = 100 + i * 56
        art += t(24, y + 20, word.strip(), 21) + f'<rect x="92" y="{y}" width="{max(4, 230 * p):.0f}" height="28" class="sheet {"head found" if not i else "body"}"/>' + t(100 + max(4, 230 * p), y + 21, f"{p:.0%}", 19, "red" if not i else "blue")
    return art + t(24, 344, "… and 50,253 more", 19, "blue")


STEPS = [
    ("1 Numbers", "Each token, one vector.", numbers, ["It sees tokens, and not", "letters or words."]),
    ("2 Look back", "Attention: take from others.", look, ["What is not in the", "context does not exist."]),
    ("3 Transform", "A network, token by token.", transform, ["What it learned can be", "old, or wrong."]),
    ("4 Score", "Each token, a probability.", score, ["Probable is not the", "same as true."]),
]
PASS = ("Diagram of one pass for each new token: tokens, vectors, 12 layers, scores, and one token chosen. Then the text is one token longer, and it goes in again.", ["One pass for each new token", ""], {
    (0, 0): ("Tokens", ["When | Mary | and", "| John | went | …"], ""), (1, 0): ("Vectors", ["768 numbers", "for each token"], ""),
    (2, 0): ("12 layers", ["attention + network,", "each one adds a bit"], "model"), (3, 0): ("Scores", ["50,257, one for each", "possible next token"], ""),
    (4, 0): ("Choice", ["one token: “Mary”.", "In code, not in the net"], "found"), (0, 1): ("Longer text", ["it goes in again,", "with “Mary” at the end"], ""), (4, 1): ("Is it the end?", ["If not, add the token", "and start again"], "")},
    [((0, 0), (1, 0)), ((1, 0), (2, 0)), ((2, 0), (3, 0)), ((3, 0), (4, 0)), ((4, 0), (4, 1)), ((4, 1), (0, 1)), ((0, 1), (0, 0))])

if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    for paper in PAPERS:
        for name, columns in (("", 4), ("-tall", 2)):
            (ASSETS / f"inside{name}-{paper}.svg").write_text(draw(columns, paper, STEPS, ABOUT))
            (ASSETS / f"pass{name}-{paper}.svg").write_text(flow(PASS, bool(name), paper))
