"""Compare the judge with the people who reviewed the same answers.

python3 evaluate.py                               the answers used to write the questions of the judge
python3 evaluate.py --answers answers-fresh.json  answers used only to check it
python3 evaluate.py --save results.jsonl          also keep each verdict, with its complete reasons, and continue after a stop
python3 evaluate.py --score                       a judge that gives a number from 1 to 10
"""
import argparse
import json
import pathlib

import judge

HERE = pathlib.Path(__file__).parent


def outcome(person, model):
    if person == model:
        return "agree"
    return "MISSED" if model else "false alarm"  # missed: the judge accepted a bad answer


def summary(results):
    """`results` is a list of (what the person said, what the judge said). True means a good answer."""
    bad = [model for person, model in results if not person]
    good = [model for person, model in results if person]
    print(f"  bad answers found: {bad.count(False)} of {len(bad)}")
    print(f"  good answers accepted: {good.count(True)} of {len(good)}")


def measure(cases, run=judge.review, save=None):
    results = []
    lines = save.read_text().splitlines() if save and save.exists() else []
    saved = {line["id"]: (line["judge"], line["reasons"]) for line in map(json.loads, lines)}
    for case in cases:
        model, reasons = saved.get(case["id"]) or run(case)
        results.append((case["good"], model))
        print(f"  {case['id']} {outcome(case['good'], model):12} {case['kind']:36} {reasons[:150]}", flush=True)
        if save and case["id"] not in saved:  # at once, so that a stop does not lose the work
            with open(save, "a") as file:
                file.write(json.dumps({"id": case["id"], "person": case["good"], "judge": model, "reasons": reasons}) + "\n")
    summary(results)
    return results


def measure_score(cases):
    """There is no correct limit for a number, so show what each limit would do."""
    scores = [(case["good"], judge.score(case)[0]) for case in cases]
    print("  good answers:", sorted(number for good, number in scores if good))
    print("  bad answers: ", sorted(number for good, number in scores if not good))
    for limit in range(5, 11):
        print(f"  accept from {limit}:")
        summary([(good, number >= limit) for good, number in scores])
    return scores


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--answers", type=pathlib.Path, default=HERE / "answers.json")
    parser.add_argument("--score", action="store_true")
    parser.add_argument("--save", type=pathlib.Path)
    args = parser.parse_args()
    cases = json.loads(args.answers.read_text())
    measure_score(cases) if args.score else measure(cases, save=args.save)
