"""Draws the page about transformers, with the pencil of site/drawing.py: python3 site/simulators/transformers/drawing.py

The numbers come from recorded.json.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1]))
from drawing import PAPERS, card, draw, flow, lines, t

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

CREATE = json.loads((HERE / "recorded-create.json").read_text())["learning"]
MIDDLE = next(s for s in CREATE["steps"] if s["step"] == 150)


def hide():
    art = ""
    for i, word in enumerate(["the lamp …", "has a", "warranty of"]):
        art += card(40, 96 + i * 54, word, 170)
    return art + card(40, 258, "?", 60, "found") + t(112, 288, "years", 21) + t(40, 340, "the text has the answer", 19, "blue")


def guess():
    art = ""
    for i, (word, p) in enumerate(MIDDLE["next"]):
        y = 104 + i * 66
        art += t(24, y + 21, word, 24) + f'<rect x="56" y="{y}" width="{400 * p:.0f}" height="30" class="sheet {"head found" if word == "2" else "body"}"/>' + t(64 + 400 * p, y + 22, f"{p:.0%}", 19, "red" if word == "2" else "blue")
    return art + t(24, 326, "step 150: it prefers 3,", 19, "blue") + t(24, 350, "and the right one is 2", 19, "blue")


def measure():
    x, y = lambda step: 34 + step * .53, lambda error: 330 - error * 58
    line = " ".join(f"{x(s['step']):.0f} {y(s['error']):.0f}" for s in CREATE["steps"])
    art = f'<path d="M34 96V330H254" class="line none"/><path d="M{line.replace(" ", " ", 1)}" class="line none thick"/>'
    art += t(60, 122, "3.81", 20, "red") + t(212, 288, "0.57", 20, "red") + t(34, 354, "step 0", 17, "blue") + t(254, 354, "step 400", 17, "blue", "end")
    return art + t(140, 180, "the error", 20)


def adjust():
    art = ""
    for i, (old, move) in enumerate([(120, 14), (70, -16), (160, 10), (96, -12)]):
        y = 112 + i * 50
        art += f'<path d="M30 {y}h210" class="thin"/><circle cx="{old}" cy="{y}" r="11" class="line sheet private"/><circle cx="{old + 2 * move}" cy="{y}" r="11" class="line head"/>'
    return art + '<path d="M222 318H50m12 -9l-12 9l12 9" class="line none thick"/>' + t(136, 350, "again, 400 times", 19, "ink", "middle")


TRAINING = ("Technical drawing of training in four steps. 1, hide: the next word of a sentence about a lamp is hidden. 2, guess: at step 150 the model gives 35% to 3 years, 33% to 2 years, and 24% to 1 year. "
            "3, measure: the error goes down from 3.81 to 0.57. 4, adjust: each weight moves a little, and it starts again with other sentences, 400 times. "
            "In red, what each step means for you: it learns only what the text says, a guess always comes out, a low error is not yet a right answer, and a fact is in no table, so you cannot edit it.", [
    ("1 Hide", "The next word.", hide, ["It learns only what", "its text says."]),
    ("2 Guess", "Each word, a probability.", guess, ["A guess always comes", "out, also without data."]),
    ("3 Measure", "How wrong was it?", measure, ["A low error is not", "yet a right answer."]),
    ("4 Adjust", "Each weight, a little.", adjust, ["A fact is in no table:", "you cannot edit it."]),
])
TYPES = ("Diagram of three types of transformer. To write: each token looks only at the ones before, and the next token comes out. To search: each token looks at both sides, and one vector comes out for the text. "
         "To order: it reads the question and a text together, and one score comes out.", ["What it reads", ""], {
    (0, 0): ("To write", ["each token looks only", "at the ones before"], "model"), (1, 0): ("To search", ["one text; each token", "looks at both sides"], "model"), (2, 0): ("To order", ["a question and a text,", "read together"], "model"),
    (0, 1): ("The next token", ["and again, until", "the text is complete"], "found"), (1, 1): ("One vector", ["made once, compared", "with many"], "found"), (2, 1): ("One score", ["for this pair, and", "again for the next"], "found")},
    [((0, 0), (0, 1)), ((1, 0), (1, 1)), ((2, 0), (2, 1))])
CONTEXT = json.loads((HERE / "recorded-context.json").read_text())
TIMES = {x["tokens"]: x for x in CONTEXT["time"]}
LONG = [x["right"] for x in CONTEXT["find"] if x["lines"] == 120]


def bubble(y, words, kind="", h=62):
    return f'<path d="M22 {y}h236v{h}h-190l-16 16v-16h-30z" class="sheet {kind}"/>' + "".join(t(34, y + 26 + 24 * i, line, 19) for i, line in enumerate(words))


def predict():
    return bubble(92, ["How do I return a lamp?"], h=40) + "".join(card(40, 172 + i * 54, "I have a lamp that I…", 204) for i in range(3)) + t(40, 350, "it continues, and repeats", 19, "blue")


def follow():
    return (card(22, 96, "In five words: the store…", 236) + '<path d="M140 146v24m-7 -9l7 9l7 -9" class="line none"/>' + card(22, 178, "Store closed early…", 236, "found")
            + t(22, 262, "13,000 instructions", 21) + t(22, 288, "in a study of 2022", 19, "blue") + t(22, 336, "the same network,", 19, "blue") + t(22, 360, "other weights", 19, "blue"))


def prefer():
    return (card(22, 96, "answer A", 110) + card(148, 96, "answer B", 110, "found") + '<path d="M184 176l14 14l28 -34" class="line none thick"/>'
            + t(22, 236, "people choose one,", 21) + t(22, 262, "and the weights move", 21) + t(22, 288, "toward it", 21) + lines(22, 316, 2, 220))


def one_text():
    return ('<rect x="22" y="92" width="236" height="250" class="sheet"/>' + t(34, 120, "‹system›", 18, "red") + t(34, 146, "You are a helpful…", 19) + t(34, 184, "‹user›", 18, "red") + t(34, 210, "What is the capital…?", 19)
            + t(34, 248, "‹assistant›", 18, "red") + t(34, 274, "The capital of France", 19) + t(34, 298, "is Paris.", 19) + t(34, 328, "‹end›", 18, "red"))


def read():
    art = ""
    for i, n in enumerate((1000, 2000, 4000, 8000)):
        y, wide = 100 + i * 58, 150 * TIMES[n]["read"] / TIMES[8000]["read"]
        art += t(22, y + 20, f"{n:,}", 19) + f'<rect x="78" y="{y}" width="{wide:.0f}" height="28" class="sheet {"head found" if n == 8000 else "body"}"/>' + (t(84 + wide, y + 20, f"{TIMES[n]['read']:.2f} s", 18, "blue") if n < 8000 else t(120, y + 20, f"{TIMES[n]['read']:.2f} s", 18))
    return art + t(22, 350, "tokens, and time to read", 19, "blue")


def keep():
    art = ""
    for layer in range(4):
        for i in range(8):
            art += f'<rect x="{22 + i * 28}" y="{100 + layer * 34}" width="28" height="26" class="sheet {"body" if (layer + i) % 2 else "head"}"/>'
    return art + t(22, 268, "each token, in each layer", 20) + t(22, 304, f"{TIMES[8000]['memory'] / 1e6:.0f} MB", 28, "red") + t(118, 304, "for 8,000", 19, "blue") + t(22, 340, "a larger model: more", 19, "blue")


def writes():
    art = '<rect x="22" y="100" width="150" height="60" class="sheet body"/>' + t(34, 136, "what it kept", 20) + '<path d="M178 130h30m-9 -7l9 7l-9 7" class="line none"/>' + card(214, 108, "?", 44, "found")
    for i, n in enumerate((500, 8000)):
        art += t(22, 216 + i * 54, f"after {n:,}", 20) + t(258, 216 + i * 54, f"{TIMES[n]['write']:.3f} s", 22, "red" if i else "blue", "end")
    return art + t(22, 330, "tokens, for each new one", 19, "blue")


def find():
    art = '<path d="M30 300H256" class="line"/>'
    for i, right in enumerate(LONG):
        art += f'<rect x="{34 + i * 44}" y="{300 - right * 9}" width="34" height="{right * 9}" class="sheet {"head found" if i in (0, 4) else "body"}"/>' + t(51 + i * 44, 292 - right * 9, right, 20, "red" if i not in (0, 4) else "ink", "middle")
    return art + t(30, 326, "start", 18, "blue") + t(256, 326, "end", 18, "blue", "end") + t(143, 352, "found, of 20 times", 19, "ink", "middle")


ASSISTANT = ("Technical drawing in four steps. 1, predict: with a lot of text, the model learns to continue it. Asked how to return a lamp, it repeats: I have a lamp that I want to return. "
             "2, follow: with examples of instructions and good answers, it learns to answer. 3, prefer: of two answers, it learns to give the one that people chose. 4, use: a chat is one text with marks that say who speaks. "
             "In red, what each step means for you: it continues and does not answer, it learns the form of an answer, what people like is not always true, and a mark is not a wall.", [
    ("1 Predict", "A lot of text.", predict, ["It continues. It does", "not answer you."]),
    ("2 Follow", "Instructions and answers.", follow, ["It learns the form,", "and not your facts."]),
    ("3 Prefer", "Which answer is better?", prefer, ["What people like is", "not always true."]),
    ("4 Use", "A chat is one text.", one_text, ["A mark says who speaks.", "It is not a wall."]),
])
LENGTH = (f"Technical drawing in four steps. 1, read: all the tokens pass through the layers, 1,000 in {TIMES[1000]['read']:.2f} seconds and 8,000 in {TIMES[8000]['read']:.2f}. 2, keep: the keys and values of each token stay in memory, 98 megabytes with 8,000 tokens. "
          f"3, write: each new token uses what was kept, {TIMES[500]['write']:.3f} to {TIMES[8000]['write']:.3f} seconds each. 4, find: in a list of 120 orders, the right city was found {LONG[0]} times of 20 at the start, {LONG[2]} in the middle, and {LONG[4]} at the end. "
          "In red, what each step means for you: the user waits for this, each open conversation needs its own, a change at the start loses it, and in the context is not the same as used.", [
    ("1 Read", "All the tokens, one pass.", read, ["The user waits for this", "before the first word."]),
    ("2 Keep", "Keys and values.", keep, ["Each open conversation", "needs its own memory."]),
    ("3 Write", "One token each time.", writes, ["A change at the start", "loses what it kept."]),
    ("4 Find", "Where is the right line?", find, ["In the context is not", "the same as used."]),
])
WAYS = {x["name"]: x["right"] for x in json.loads((HERE / "recorded-ways.json").read_text())}


def result(right, end=" right"):
    return t(22, 352, f"{right} of 40{end}", 26, "red")


def use():
    return card(22, 96, "the rules", 104) + card(154, 96, "message", 104) + '<path d="M74 144v30M206 144v30" class="line none"/><rect x="22" y="178" width="236" height="66" class="sheet body"/>' + t(140, 218, "the LLM, as it is", 21, "ink", "middle") + '<path d="M140 248v24m-7 -9l7 9l7 -9" class="line none"/>' + card(86, 276, "repairs", 108, "found") + result(WAYS["instruct, rules"])


def closest():
    art = '<path d="M34 296H250M34 296V96" class="line none"/>'
    for x, y in ((66, 130), (92, 152), (70, 170), (190, 124), (216, 140), (200, 164), (128, 262), (154, 246), (164, 274)):
        art += f'<circle cx="{x}" cy="{y}" r="7" class="line {"head" if y > 200 else "body" if x > 150 else "sheet"}"/>'
    return art + '<circle cx="136" cy="222" r="10" class="line sheet found"/><path d="M140 234l6 12" class="line"/>' + t(152, 212, "new message", 18) + result(WAYS["embeddings, 100"])


def correct():
    return ('<rect x="22" y="100" width="150" height="100" class="sheet body"/>' + t(97, 146, "494 million", 21, "ink", "middle") + t(97, 170, "do not change", 18, "blue", "middle")
            + '<rect x="196" y="100" width="20" height="100" class="sheet head found"/><rect x="224" y="100" width="34" height="20" class="sheet head found"/>' + t(180, 156, "+", 22) + t(258, 226, "0.1% learns", 19, "red", "end")
            + t(22, 262, "100 examples,", 21) + t(22, 288, "three trainings:", 21) + result(", ".join(str(WAYS[f"adapted, 100, start {n}"]) for n in (1, 2, 3)), ""))


def alone():
    art = "".join(card(22 + i * 10, 96 + i * 26, "message", 130) for i in range(3))
    return art + '<path d="M184 150h26m-9 -7l9 7l-9 7" class="line none"/><rect x="216" y="128" width="42" height="42" class="sheet body private"/>' + t(237, 156, "?", 22, "red", "middle") + t(22, 236, "what is a kettle?", 21) + t(22, 262, "what is a refund?", 21) + t(22, 288, "it never read about them", 19, "blue") + result(WAYS["zero, start 1"])


SAME = (f"Technical drawing of four ways to do the same task: send 40 messages to five teams. 1, use an LLM as it is, with the rules: {WAYS['instruct, rules']} of 40 right. 2, use another type: choose the team whose examples are closest: {WAYS['embeddings, 100']}. "
        "3, adapt: 494 million weights do not change, and a correction of 0.1% learns from 100 examples: 36, 33, and 35 in three trainings. 4, train from zero, with only those 100 messages: 14. "
        "In red, what each way means for you: a new rule is one line, it needs examples of each label, you own a model and its versions, and 100 examples are too few.", [
    ("1 Use", "The rules, in the prompt.", use, ["A new rule", "is one line."]),
    ("2 Another type", "The closest team.", closest, ["It needs examples", "of each label."]),
    ("3 Adapt", "A small correction learns.", correct, ["You own a model,", "and all its versions."]),
    ("4 From zero", "Only your examples.", alone, ["100 examples do not", "teach a language."]),
])
PANELS = {"inside": (ABOUT, STEPS), "training": TRAINING, "assistant": ASSISTANT, "context": LENGTH, "ways": SAME}
FLOWS = {"pass": PASS, "types": TYPES}

if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    for paper in PAPERS:
        for name, columns in (("", 4), ("-tall", 2)):
            for file, (about, steps) in PANELS.items():
                (ASSETS / f"{file}{name}-{paper}.svg").write_text(draw(columns, paper, steps, about))
            for file, drawing in FLOWS.items():
                (ASSETS / f"{file}{name}-{paper}.svg").write_text(flow(drawing, bool(name), paper))
