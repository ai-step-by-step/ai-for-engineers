"""Measure the route alone, or the complete job, and separate the errors that a person would see from the ones that nobody would.

python3 evaluate.py                                the route of the messages used to improve the desk
python3 evaluate.py --complete                     the same messages, from the text to the action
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


def measure_complete(cases):
    """Each message goes through a new desk. A right route can still end in a wrong plan or answer."""
    count = {}
    for case in cases:
        db = desk.open_desk(":memory:")
        desk.receive(db, case["id"], case["sender"], case["text"])
        desk.work(db)
        status, detail = desk.history(db, case["id"])[-1]
        if status == "person":
            kind = "right to a person" if case["ends"] == "person" else "needless person"
        elif status == case["ends"] and case["with"].lower() in detail.lower():
            kind = "right"
        else:
            kind = "WRONG, a person can see it" if status == "approval" else "SILENT ERROR"
        count[kind] = count.get(kind, 0) + 1
        print(f"  {case['id']} {kind:26} {status:9} {detail[:110]}")
    print(" ", ", ".join(f"{kind}: {n}" for kind, n in sorted(count.items())), f"of {len(cases)}")
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--messages", type=pathlib.Path, default=HERE / "messages.json")
    parser.add_argument("--rules", action="store_true")
    parser.add_argument("--complete", action="store_true")
    args = parser.parse_args()
    cases = json.loads(args.messages.read_text())
    if args.complete:
        measure_complete(cases)
    else:
        measure(cases, rules.read_routes if args.rules else desk.read_routes)
