"""Draws the pages about learning, with the pencil of site/drawing.py: python3 site/simulators/learning/drawing.py

The numbers come from recorded.json.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1]))
from drawing import card, row, save, t

FOUND = json.loads((HERE / "recorded.json").read_text())
LINE = FOUND["line"]
PATH = {r: (base, per_km, error) for r, base, per_km, error in LINE["paths"]["0.01"]}
KM = lambda km: 34 + km * 21
MINUTES = lambda minutes: 330 - minutes * 4.4


def points(line=None, wrong=False):
    art = '<path d="M34 96V330H254" class="line none"/>'
    if wrong:
        base, per_km = line
        art += "".join(f'<path d="M{KM(a):.0f} {MINUTES(b):.0f}V{MINUTES(base + per_km * a):.0f}" class="pencil"/>' for a, b in LINE["points"][:14])
    art += "".join(f'<circle cx="{KM(a):.0f}" cy="{MINUTES(b):.0f}" r="4.5" class="line body"/>' for a, b in LINE["points"][:22])
    if line:
        base, per_km = line
        art += f'<path d="M{KM(0):.0f} {MINUTES(base):.0f}L{KM(10):.0f} {MINUTES(base + 10 * per_km):.0f}" class="line none thick"/>'
    return art + t(254, 354, "km", 18, "blue", "end") + t(42, 108, "minutes", 18, "blue")


def dial(x, y, part, name, value):
    import math
    a = math.radians(-220 + 260 * part)
    return (f'<circle cx="{x}" cy="{y}" r="40" class="line sheet"/><path d="M{x} {y}L{x + 30 * math.cos(a):.0f} {y + 30 * math.sin(a):.0f}" class="line thick"/><circle cx="{x}" cy="{y}" r="6" class="line head"/>'
            + t(x, y + 66, name, 18, "blue", "middle") + t(x, y - 50, value, 21, "ink", "middle"))


def guess():
    base, per_km, _ = PATH[2]
    return points((base, per_km))


def measure():
    base, per_km, _ = PATH[2]
    return points((base, per_km), True)


def adjust():
    base, per_km, _ = PATH[1000]
    return (dial(76, 156, .08, "", "0") + dial(196, 156, base / 20, "", f"{base:.1f}") + dial(76, 290, .08, "", "0") + dial(196, 290, per_km / 6, "", f"{per_km:.1f}")
            + t(136, 218, "minutes to prepare", 18, "blue", "middle") + t(136, 352, "minutes for each km", 18, "blue", "middle")
            + '<path d="M124 156h20m-8 -6l8 6l-8 6M124 290h20m-8 -6l8 6l-8 6" class="line none"/>')


def new():
    base, per_km, _ = LINE["end"]
    return points((base, per_km)) + f'<path d="M{KM(6):.0f} 330V{MINUTES(base + 6 * per_km):.0f}H34" class="cut none"/>' + t(120, 312, "6 km", 20, "red") + t(44, MINUTES(base + 6 * per_km) - 8, f"{base + 6 * per_km:.0f}", 24, "red")


LEARNING = ("Technical drawing of learning in four steps, with deliveries as points: the distance and the minutes. 1, guess: a line passes under the points. 2, measure: a red stroke joins each point and the line. "
            f"3, adjust: two dials move from 0 to {PATH[1000][0]:.1f} minutes, and from 0 to {PATH[1000][1]:.1f} for each km. 4, use: for a new delivery of 6 km, the line says {LINE['end'][0] + 6 * LINE['end'][1]:.0f} minutes. "
            "In red, what each step means for you: it always gives a guess, it improves only what you measure, a step that is too large breaks it, and far from its examples it does not know.", [
    ("1 Guess", "With the weights of now.", guess, ["It always gives one,", "also before it learns."]),
    ("2 Measure", "How wrong, in total?", measure, ["It improves only what", "you measure."]),
    ("3 Adjust", "Each weight, a little.", adjust, ["Steps that are too large", "make it worse."]),
    ("4 Use", "With a new delivery.", new, ["At 60 km it also answers,", "and it saw none so far."]),
])


def dots(kind=lambda km, kg: None):
    side, art = 222, ""
    for y in range(12):
        for x in range(12):
            km, kg = (x + .5) / 1.2, (11.5 - y) / 1.2
            late = (km > 5) == (kg < 5)
            art += f'<rect x="{30 + x * 18.5:.1f}" y="{98 + y * 18.5:.1f}" width="18.5" height="18.5" class="{"blue-fill" if late else "body"}"/>'
    return art + f'<rect x="30" y="98" width="{side}" height="{side}" class="line none"/>' + t(252, 344, "km", 18, "blue", "end") + t(30, 344, "kg, up", 18, "blue")


def inputs():
    return dots() + t(141, 158, "", 18)


def cell(x, y, words, w=70, kind="sheet"):
    return f'<circle cx="{x}" cy="{y}" r="28" class="line {kind}"/>' + t(x, y + 7, words, 19, "ink", "middle")


def one():
    return (cell(54, 150, "km") + cell(54, 280, "kg") + cell(200, 215, "+", kind="head") + '<path d="M82 158L172 206M82 272L172 224" class="line none thick"/>' + '<path d="M228 215h28m-9 -7l9 7l-9 7" class="line none"/>'
            + t(112, 160, "× 0.8", 20, "red") + t(112, 284, "× -1.2", 20, "red") + t(140, 344, "below 0, it says 0", 19, "blue", "middle"))


def many():
    left, middle = [(50, 160), (50, 270)], [(142, 112), (142, 180), (142, 248), (142, 316)]
    art = "".join(f'<path d="M{a} {b}L{c} {d}" class="thin"/>' for a, b in left for c, d in middle) + "".join(f'<path d="M{c} {d}L232 214" class="thin"/>' for c, d in middle)
    art += "".join(f'<circle cx="{x}" cy="{y}" r="22" class="line sheet"/>' for x, y in left) + "".join(f'<circle cx="{x}" cy="{y}" r="22" class="line head"/>' for x, y in middle) + '<circle cx="232" cy="214" r="22" class="line body"/>'
    return art + t(50, 166, "km", 17, "ink", "middle") + t(50, 276, "kg", 17, "ink", "middle") + t(232, 221, "%", 19, "ink", "middle") + t(232, 262, "late", 18, "blue", "middle")


def drawn():
    best = next(n for n in FOUND["neurons"] if n["neurons"] == 8)["map"]
    art = "".join(f'<rect x="{30 + x * 11.1:.1f}" y="{98 + y * 11.1:.1f}" width="11.3" height="11.3" class="{"blue-fill" if best[y * 20 + x] >= "5" else "body"}"/>' for y in range(20) for x in range(20))
    return art + '<rect x="30" y="98" width="222" height="222" class="line none"/>' + t(252, 344, "km", 18, "blue", "end") + t(30, 344, "kg, up", 18, "blue")


EIGHT, NONE = (next(n for n in FOUND["neurons"] if n["neurons"] == c) for c in (8, 0))
NEURONS = (f"Technical drawing of a neural network in four steps. 1, the rule: a map with the km and the kg of a parcel, divided into four squares; the late ones are light and far, or heavy and near. 2, one neuron: it multiplies the km and the kg by its weights, adds them, and gives nothing below 0. "
           f"3, a row: four neurons read the same two numbers, and an output joins them. 4, the result: with 8 neurons, the map that it learned is close to the four squares, and it is right in {EIGHT['shown']}% of new parcels. "
           "In red, what each step means for you: no straight line divides this map, a neuron alone is a line, more neurons need more examples, and it does not tell you its rule.", [
    ("1 The rule", "Blue: it arrives late.", inputs, ["No straight line", "divides this map."]),
    ("2 One neuron", "A sum with weights.", one, ["Alone, it is only", "a line."]),
    ("3 A row", "Each one, its own line.", many, ["More neurons need", "more examples."]),
    ("4 It learned", f"Right in {EIGHT['shown']}% of new ones.", drawn, ["It does not tell you", "the rule in words."]),
])
FEW = next(m for m in FOUND["memory"] if m["examples"] == 100)
END = FEW["steps"][-1]
APART = (f"The examples are divided into three groups. The model learns with the first one, you decide with the second, and you look at the third only once. A network that got {END['learned']}% in the first group got {END['new']}% in new parcels.",
         ["Before the first training", ""], {
    (0, 0): ("Your examples", ["with what really", "happened"], ""), (1, 0): ("To learn", ["the weights move", "with these"], "model"), (2, 0): ("To decide", ["size, rounds, and", "limit"], "found"), (3, 0): ("For the end", ["looked at once, before", "you use it"], "private"),
    (1, 1): (f"{END['learned']}% right", ["it can be only", "memory"], ""), (2, 1): (f"{END['new']}% right", ["this is closer to", "the real use"], ""), (3, 1): ("Your promise", ["the number that you", "tell to others"], "")},
    row((0, 0), (1, 0), (2, 0), (3, 0)) + [((n, 0), (n, 1)) for n in (1, 2, 3)])

if __name__ == "__main__":
    save(HERE.parents[2] / "concepts" / "learning" / "assets", {"learning": LEARNING, "neurons": NEURONS}, {"apart": APART})
