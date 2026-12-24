"""The three tests of several.py, complete, and writes recorded-several.json: python3 site/simulators/tool-agent/measure.py handoff notes calendar"""
import json
import pathlib
import random
import sys
import time

HERE = pathlib.Path(__file__).parent
EXAMPLE = HERE.parents[2] / "architectures" / "tool-agent" / "example"
sys.path.insert(0, str(EXAMPLE))
import several

import limits  # several.py knows where it is

FILE = HERE / "recorded-several.json"


def handoff(model):
    out = []
    for name, way in several.HANDOFFS.items():
        team, rows, start = several.Team(model), [], time.time()
        for case in several.CASES["messages"]:
            text = way(team, case["message"])
            rows.append({"kept": [f in several.kept(text, case["facts"]) for f in case["facts"]], "text": text})
        out.append({"way": name, "calls": team.calls, "read": team.read, "cut": team.cut, "seconds": round(time.time() - start), "facts": sum(sum(r["kept"]) for r in rows), "of": sum(len(r["kept"]) for r in rows),
                    "by fact": [sum(r["kept"][i] for r in rows) for i in range(6)], "rows": rows})
        print({k: v for k, v in out[-1].items() if k != "rows"}, flush=True)
    return out


def notes(model):
    out = []
    for name, way in several.READERS.items():
        team, runs, start = several.Team(model), [], time.time()
        for order in range(1 if name == "one for each note" else 5):  # the place of a note matters only when there are others next to it
            mixed = list(several.CASES["notes"])
            random.Random(order).shuffle(mixed)
            right, found = {i for i, (_, missing) in enumerate(mixed, 1) if missing}, way(team, [n for n, _ in mixed])
            runs.append({"found": len(found & right), "false": len(found - right), "of": len(right), "wrong": [mixed[i - 1][0] for i in sorted(found ^ right)]})
        out.append({"way": name, "calls": team.calls / len(runs), "read": round(team.read / len(runs)), "seconds": round((time.time() - start) / len(runs), 1), "runs": runs})
        print(out[-1], flush=True)
    return out


def calendar(model):
    team, rows = several.Team(model), []
    for free in several.CASES["hours"]:
        first = several.slot(team, "A1001", free)
        rows.append({"free": free, "first": first, "alone": several.slot(team, "B2001", free), "told": several.slot(team, "B2001", free, [first])})
    print(sum(r["first"] == r["alone"] for r in rows), "of", len(rows), "at the same hour without telling;", sum(r["first"] == r["told"] for r in rows), "telling it")
    return rows


if __name__ == "__main__":
    found = json.loads(FILE.read_text()) if FILE.exists() else {}
    model = limits.Model("larger")
    for name in sys.argv[1:]:
        found[name] = globals()[name](model)
        FILE.write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n")
