"""Does the judge prefer an answer because of its place? Ask in both orders.

python3 order.py
"""
import json
import pathlib

import judge

HERE = pathlib.Path(__file__).parent


def pairs(cases):
    """The questions that have a good and a bad answer."""
    for good in cases:
        for bad in cases:
            if good["question"] == bad["question"] and good["good"] and not bad["good"]:
                yield good, bad


def compare(cases):
    same = right = total = 0
    for good, bad in pairs(cases):
        one = judge.prefer(good, good["answer"], bad["answer"]) == "first"
        two = judge.prefer(good, bad["answer"], good["answer"]) == "second"
        total += 1
        same += one == two
        right += one and two
        print(f"  {good['id']} or {bad['id']}: {'right in both orders' if one and two else 'wrong in both orders' if one == two else 'CHANGES with the order'}", flush=True)
    print(f"  {right} of {total} right in both orders, {total - same} change with the order")


if __name__ == "__main__":
    compare(json.loads((HERE / "answers.json").read_text()))
