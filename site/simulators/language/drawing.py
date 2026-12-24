"""Draws the pages about words, with the pencil of site/drawing.py: python3 site/simulators/language/drawing.py

The numbers come from the recorded files of measure.py.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE)]
import labs
from drawing import card, robot, row, save, t

FULL = next(d for d in labs.WORDS["dials"] if d["temperature"] == 1 and d["top_p"] == 1)
NEAR = {w["word"]: dict(w["others"]) for w in labs.WORDS["near"]}
STORE = [r for r in labs.INVENTS["instruct"] if r["kind"] == "store" and r["rules"] == "plain"]
LOW, HIGH = (f(round(100 * r["number"]) for r in STORE if r["given"] == "nothing") for f in (min, max))
WAYS = {w["way"]: w for w in labs.memory()}
arrow = lambda x, y: f'<path d="M{x} {y}v26m-7 -9l7 9l7 -9" class="line none thick"/>'
share = lambda y, name, part, kind="body": t(30, y, name, 19) + f'<rect x="30" y="{y + 8}" width="{222 * part:.0f}" height="16" class="line {kind}"/>' + t(252, y, f"{part:.0%}" if part >= .1 or part == 0 else f"{part:.1%}", 19, "blue", "end")


def cut():
    return card(30, 100, "a strawberry", 200) + arrow(130, 152) + card(30, 188, "a", 60) + card(100, 188, "·strawberry", 130) + t(30, 270, "without the space:", 18, "blue") + card(30, 286, "st", 50) + card(88, 286, "raw", 62) + card(158, 286, "berry", 76)


def number():
    return card(30, 110, "·strawberry", 130) + arrow(95, 162) + card(30, 198, "41236", 130, "found") + t(176, 226, "one", 18, "blue") + card(30, 286, "301", 58, "found") + card(96, 286, "1831", 66, "found") + card(170, 286, "8396", 70, "found") + t(30, 272, "and three", 18, "blue")


def guess():
    return "".join(share(124 + i * 52, name, p, "head" if i == 0 else "body") for i, (name, p) in enumerate(FULL["first"]))


def again():
    return card(30, 104, "…and found a", 170) + arrow(115, 156) + card(30, 192, "…found a pair", 170) + arrow(115, 244) + card(30, 280, "…a pair of", 170) + '<path d="M212 302q46 -90 4 -180m-9 9l9 -9l9 9" class="line none thick"/>'


WORDS = ("Technical drawing of how a model reads and writes, in four steps. 1, cut: “ strawberry” with its space is one token, and without the space it is three: st, raw, berry. 2, number: each token has a number in the vocabulary, and the model sees only those numbers. "
         f"3, score: after “The customer opened the box and found a”, small has {FULL['first'][0][1]:.1%} and box {FULL['first'][1][1]:.1%}. 4, repeat: the chosen token is added, and it starts again. In red, what each step means for you: it does not see letters, limits count tokens, probable is not true, and it cannot go back.", [
    ("1 Cut", "Text into tokens.", cut, ["It does not see", "the letters."]),
    ("2 Number", "One for each token.", number, ["Limits count tokens,", "and not words."]),
    ("3 Score", "How probable is each one?", guess, ["Probable is not", "the same as true."]),
    ("4 Choose", "Then it starts again.", again, ["It does not go back", "to correct it."]),
])


def dial(temperature):
    first = next(d for d in labs.WORDS["dials"] if d["temperature"] == temperature and d["top_p"] == 1)
    return lambda: "".join(share(124 + i * 52, name, p, "head" if i == 0 else "body") for i, (name, p) in enumerate(first["first"][:4]))


def cutoff():
    last = next(d for d in labs.WORDS["dials"] if d["temperature"] == 1 and d["top_p"] == .9)
    return "".join(share(124 + i * 52, name, p, "head" if i == 0 else "body") for i, (name, p) in enumerate(last["first"][:3])) + '<path d="M24 292H256" class="cut none"/>' + t(30, 322, f"{last['possible']:,} stay", 20) + t(30, 350, f"{50257 - last['possible']:,} go out", 20, "red")


CHOICE = {c["temperature"]: c for c in labs.CHOICE}
WRITES = ("Technical drawing of the choice of a token in four cases, for “The customer opened the box and found a”. With temperature 0, the most probable token, small, always wins. With 0.5, small has 18%. With 1, it has 2.8%, and thousands of tokens are possible. "
          "With top-p 0.9, only the best tokens that add up to 90% stay. In red: the same text is not a true text, a low temperature repeats, a high one breaks the sentence, and a cut does not check facts.", [
    ("Temperature 0", "The favorite, always.", dial(0), ["The same answer, also", "when it is wrong."]),
    ("Temperature 0.5", "The favorites win more.", dial(.5), ["Less variety, and", "less surprise."]),
    ("Temperature 1", "As the model learned it.", dial(1), ["Many rare tokens can", "come out too."]),
    ("Top-p 0.9", "Take out the rare ones.", cutoff, ["It cuts what is rare,", "and not what is false."]),
])


def point(x, y, name, kind="body", dy=-16):
    return f'<circle cx="{x}" cy="{y}" r="9" class="line {kind}"/>' + t(x, y + dy, name, 19, "ink", "middle")


def places():
    return point(70, 150, "Monday") + point(104, 196, "Tuesday", dy=32) + point(200, 280, "happy", dy=32) + point(222, 226, "glad") + point(74, 316, "kitchen")


def list_of():
    v = ["0.03", "0.10", "0.12", "…"]
    return card(30, 104, "·Monday", 110) + arrow(85, 156) + "".join(card(30, 192 + i * 38, x, 110, "found", 36) for i, x in enumerate(v)) + t(156, 262, "768", 26) + t(156, 288, "numbers", 18, "blue")


def opposites():
    return "".join(share(124 + i * 52, name, NEAR["hot"][name], "head" if name == "cold" else "body") for i, name in enumerate(("cold", "warm", "water", "chair")))


def bank():
    b = dict(labs.WORDS["bank"])
    return (t(30, 118, "“a loan from the bank”", 19) + t(30, 142, "near this one:", 18, "blue") + share(190, "where she works", b["She works at the bank"]).replace(">93%", ">.93")
            + share(256, "next to the river", b["We sat on the grass by the river bank"]).replace(">75%", ">.75"))


MEANING = (f"Technical drawing of embeddings in four steps. 1, a list: the token Monday becomes 768 numbers. 2, a place: words that appear in similar texts are near, such as Monday and Tuesday, and happy and glad. 3, near is not equal: hot and cold have {NEAR['hot']['cold']:.2f}, more than hot and warm, with {NEAR['hot']['warm']:.2f}. "
           "4, in a sentence: the word bank changes its vector, and the one of a loan is nearer to a bank where somebody works than to the bank of a river. In red: nobody can read one number, vectors of two models do not compare, opposites are near, and a word alone has all its meanings mixed.", [
    ("1 A list", "Numbers from training.", list_of, ["Nobody can read what", "one number means."]),
    ("2 A place", "Similar use, near.", places, ["Each model has its own", "map. Do not mix two."]),
    ("3 Near", "How near is it to “hot”?", lambda: opposites().replace("52%", ".52").replace("45%", ".45").replace("33%", ".33").replace("12%", ".12"), ["The opposite is the", "nearest one."]),
    ("4 In a sentence", "The others change it.", bank, ["A word alone has its", "meanings mixed."]),
])


def continues():
    return robot(62, 118, .86) + t(141, 352, "it always gives a next token", 17.5, "blue", "middle")


def alone():
    return t(30, 112, "The Breeze F1 fan has a", 19) + share(150, "3-year", STORE[0]["number"], "head") + t(30, 220, "warranty.", 19) + t(30, 268, "Ten products,", 19) + t(30, 296, "ten false numbers,", 19, "red") + t(30, 324, f"with {LOW}% to {HIGH}%", 19, "blue")


def given():
    return card(30, 100, "warranty of 2 years", 222, "found") + arrow(130, 152) + t(30, 210, "The Breeze F1 fan has a", 19) + share(248, "2-year", 1.0, "head") + t(30, 318, "Ten of ten are right.", 19)


def way_out():
    row = next(r for r in labs.invent() if r["given"] == "another product" and r["rules"] == "may say no")["count"]
    return (t(30, 112, "The text is of another", 19) + t(30, 136, "product, and it may say", 19) + t(30, 160, "“I do not know”:", 19) + share(206, "It says so", row["does not know"] / 10).replace(">70%", ">7 of 10")
            + share(266, "A bad answer", row["invents"] / 10, "head").replace(">30%", ">3 of 10"))


INVENTS = (f"Technical drawing of why a model invents, in four cases. 1, it always gives a next token, also when it has nothing to say. 2, without the fact, it gave ten false years of warranty for ten products, with a probability of {LOW}% to {HIGH}% that the sentence does not show. "
           "3, with the text of the product, ten of ten are right. 4, with the text of another product and permission to say “I do not know”, it said it 7 times of 10, and 3 answers were false or about another product. In red: silence is not an option, the sentence hides the doubt, the text must be the right one, and a rule helps but does not guarantee.", [
    ("1 It continues", "That is all its work.", continues, ["To be silent is not", "one of its options."]),
    ("2 Without the fact", "It writes a usual one.", alone, ["The sentence hides", "that it was a guess."]),
    ("3 With the fact", "In its context.", given, ["Only if it is the", "right text."]),
    ("4 With a way out", "A rule helps.", way_out, ["Helps. It does not", "guarantee."]),
])

N, L, E, U = (WAYS[w] for w in ("notes", "last 3", "everything", "summary"))
RIGHT = lambda w: [f"{w['order']} of 8 orders right", f"{w['address']} of 8 addresses right", ]
KEEPS = ("Four ways to continue a conversation, and what a small model answered about 8 of them. "
         + " ".join(f"{name}: {w['tokens']} tokens, {w['order']} of 8 order numbers and {w['address']} of 8 addresses right." for name, w in (("Send everything", E), ("Only the last 3 exchanges", L), ("A summary by the model", U), ("Facts saved by code", N))),
         ["What you send, and what it answers", ""], {
    (0, 0): ("Everything", ["with the old and the", "new address"], "model"), (1, 0): ("The last 3", ["the start goes out", ""], ""), (2, 0): ("A summary", ["the model decides", "what matters"], ""), (3, 0): ("Saved facts", ["code decides, and the", "new one replaces"], "found"),
    **{(i, 1): (f"{w['tokens']} tokens", RIGHT(w), "") for i, w in enumerate((E, L, U, N))}},
    [((n, 0), (n, 1)) for n in range(4)])

if __name__ == "__main__":
    save(HERE.parents[2] / "concepts" / "language" / "assets", {"words": WORDS, "writes": WRITES, "meaning": MEANING, "invents": INVENTS}, {"keeps": KEEPS})
