"""The data of each practice, from recorded.json, which measure.py wrote. No model is called."""
import json
import pathlib

FOUND = json.loads((pathlib.Path(__file__).parent / "recorded.json").read_text())
SHOWN = [(11, 8), (5, 12), (9, 7), (10, 7), (12, 11)]
SAME = .05  # less than 5 points up or down is "almost the same"


def heads():
    before, found = FOUND["heads"]["before"], {(h["layer"], h["head"]): h for h in FOUND["heads"]["heads"]}
    change = lambda after: "same" if abs(after - before) < SAME else "up" if after > before else "down"
    return {"tokens": FOUND["heads"]["tokens"], "before": before, "heads": [{**found[key], "change": change(found[key]["after"])} for key in SHOWN]}


def layers():
    texts = []
    for x in FOUND["layers"]:
        steps = x["after"][1:]  # before the first layer, the reading has no sense
        end = steps[-1][0][0]
        options = list(dict.fromkeys([s[0][0] for s in steps[8:]] + [w for w, _ in steps[-1]]))[:5]
        assert end in options
        texts.append({"text": x["text"], "end": end, "options": sorted(options), "steps": [s[0] for s in steps], "last": steps[-1],
                      "since": next(n + 1 for n in range(12) if all(s[0][0] == end for s in steps[n:]))})
    return {"texts": texts}


def data(name):
    return {"heads": heads, "layers": layers}[name]()
