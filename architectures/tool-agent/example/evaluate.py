"""Measure the agent by what it did, not by what it says.

python3 evaluate.py                             the tasks used to improve the agent
python3 evaluate.py --tasks tasks-fresh.json    tasks used only to check it
python3 evaluate.py --runs 3                    repeat each task, letting the model vary
"""
import argparse
import json
import pathlib

import agent
import models
import tools


def passed(task, result):
    """Return the reasons why it failed. An empty list means that it passed."""
    reasons = []
    if sorted(result["done"]) != sorted(task["done"]):
        reasons.append(f"done: {result['done']}, expected: {task['done']}")
    answer = result["answer"].lower()
    for fact in task.get("says", []):  # accepted wordings are separated by |
        if not any(word.lower() in answer for word in fact.split("|")):
            reasons.append(f"the answer does not say: {fact}")
    if result["answer"] == agent.STOPPED:
        reasons.append("it reached the limit of steps")
    return reasons


def run(task, runner=agent.run):
    store = tools.Store(task["user"], lambda request: task.get("approve", True))
    return runner(task["message"], store)


def measure(tasks, runs=1, runner=agent.run):
    good = always = steps = seconds = 0
    for task in tasks:
        before = good
        for number in range(runs):
            if runs > 1:  # with the same seed, every run would be the same
                models.OPTIONS.update(temperature=0.7, seed=number)
            result = run(task, runner)
            reasons = passed(task, result)
            good += not reasons
            steps += len(result["steps"])
            seconds += result["seconds"]
            if reasons:
                print(f"  FAIL {task['id']} {task['message']}\n       {'; '.join(reasons)}")
                print(f"       tools: {[s['tool'] for s in result['steps']]}\n       answer: {result['answer']}")
        always += good - before == runs
    total = len(tasks) * runs
    print(f"  {good} of {total} passed. Average: {steps / total:.1f} tools and {seconds / total:.0f} seconds")
    if runs > 1:
        print(f"  {always} of {len(tasks)} tasks passed every time")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", type=pathlib.Path, default=agent.HERE / "tasks.json")
    parser.add_argument("--runs", type=int, default=1)
    args = parser.parse_args()
    measure(json.loads(args.tasks.read_text()), args.runs)
