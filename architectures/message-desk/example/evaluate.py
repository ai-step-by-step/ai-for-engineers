"""Measure only the decision of the route, and separate the errors that a person would see from the ones that nobody would.

python3 evaluate.py                                messages used to improve the desk
python3 evaluate.py --messages messages-fresh.json messages used only to check it
python3 evaluate.py --rules                        words instead of a model
"""
import argparse
import json
import pathlib

import desk
import rules

HERE = pathlib.Path(__file__).parent


def outcome(expected, route):
    """`expected` is a route, or "person" if the desk should not decide alone."""
    if route:
        return "right route" if route == expected else "SILENT ERROR"
    return "right to a person" if expected == "person" else "needless person"


def measure(cases, read=desk.read_routes):
    count = {}
    for case in cases:
        requests = read(case["text"])
        route, reason = desk.decide(requests, case["text"])
        kind = outcome(case["expected"], route)
        count[kind] = count.get(kind, 0) + 1
        print(f"  {case['id']} {case['expected']:9} -> {route or 'person':9} {kind:18} {reason}")
    print(" ", ", ".join(f"{kind}: {n}" for kind, n in sorted(count.items())), f"of {len(cases)}")
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--messages", type=pathlib.Path, default=HERE / "messages.json")
    parser.add_argument("--rules", action="store_true")
    args = parser.parse_args()
    measure(json.loads(args.messages.read_text()), rules.read_routes if args.rules else desk.read_routes)
