"""Compare each record with the expected one, and separate the errors that a person would see from the ones that nobody would.

python3 evaluate.py                                  the invoices used to improve the system
python3 evaluate.py --expected expected-fresh.json   invoices used only to check it
"""
import argparse
import json
import pathlib

import extract

HERE = pathlib.Path(__file__).parent


def differences(expected, record):
    """The fields that are wrong. The name of a product can be written in another way, so it is not compared."""
    if not expected["is_invoice"] or not record["is_invoice"]:
        return [] if expected["is_invoice"] == record["is_invoice"] else ["is_invoice"]
    wrong = [field for field in ("supplier", "number", "date", "currency", "total") if expected[field] != record[field]]
    values = [[(line["quantity"], line["unit_price"]) for line in r["lines"]] for r in (expected, record)]
    return wrong + (["lines"] if values[0] != values[1] else [])


def outcome(case, result):
    wrong = differences(case["record"], result["record"])
    if result["status"] == "accepted":
        # `use` is false when a person should decide, even if the record copies the text well.
        return "SILENT ERROR" if wrong or not case["use"] else "used"
    # The document was clear, so the review is needless also if the model read it badly: a person did the work.
    return "needless review" if case["use"] else "reviewed"


def measure(cases, run=extract.extract):
    count = {}
    for id, case in cases.items():
        result = run((HERE / "invoices" / f"{id}.txt").read_text())
        kind = outcome(case, result)
        count[kind] = count.get(kind, 0) + 1
        print(f"  {id} {case['case']:27} {kind:16}", *differences(case["record"], result["record"]), *[f"[{r}]" for r in result["reasons"]])
    print(" ", ", ".join(f"{kind}: {n}" for kind, n in sorted(count.items())), f"of {len(cases)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--expected", type=pathlib.Path, default=HERE / "expected.json")
    args = parser.parse_args()
    cases = json.loads(args.expected.read_text())
    measure(cases)
