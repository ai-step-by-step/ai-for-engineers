"""Records what labs.py shows: python3 site/simulators/evaluation/measure.py. About one minute, with the model already downloaded."""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "concepts" / "evaluation" / "example"))
import reviewer
import limits

model = limits.Model("larger")
found = [reviewer.count(model, way) for way in reviewer.WAYS]
(HERE / "recorded.json").write_text(json.dumps(found, indent=1) + "\n")
for r in found:
    print(r["way"], r["found"], r["bad"], r["rejected"], r["good"])
