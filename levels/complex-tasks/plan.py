"""The board of times of lesson 21. The same rules as in course/level-5/plan/sim.js."""
import itertools

STEPS = {"tell": ("Tell the customers", 2), "back": ("Put the old version back", 3), "test": ("Try one payment", 1), "list": ("Make the list of refused payments", 3),
         "look": ("A person looks at the list", 5), "charge": ("Send them again", 4), "compare": ("Compare with the bank", 2), "write": ("Write “you have paid”", 2)}
NEEDS = {"test": ["back"], "list": ["back"], "look": ["list"], "charge": ["look", "test"], "compare": ["charge"], "write": ["charge"]}
IN_A_LINE = {step: [before] for before, step in itertools.pairwise(STEPS)}


def times(waits):
    """When each step starts and ends, if each one starts as soon as what it waits for has finished."""
    for step, before in waits.items():
        if not isinstance(before, list):
            raise ValueError(f"Write a list for “{step}”, such as [\"back\"]")
        if unknown := [name for name in (step, *before) if name not in STEPS]:
            raise ValueError(f"There is no step called “{unknown[0]}”. The steps are: {', '.join(STEPS)}")
    at = {}
    while len(at) < len(STEPS):
        ready = [step for step in STEPS if step not in at and all(before in at for before in waits.get(step, []))]
        if not ready:
            raise ValueError("Some steps wait for each other, and none can start")
        for step in ready:
            start = max([at[before][1] for before in waits.get(step, [])], default=0)
            at[step] = (start, start + STEPS[step][1])
    return at


def does_not_wait(waits):
    """Each need that the plan does not say, also through another step. It can be right today only by luck."""
    waits_for = lambda step, need: any(before == need or waits_for(before, need) for before in waits.get(step, []))
    return [(step, need) for step, needs in NEEDS.items() for need in needs if not waits_for(step, need)]


def show(waits):
    at = times(waits)
    for step, (name, _) in STEPS.items():
        start, end = at[step]
        print(f"{name:34}{' ' * start}{'█' * (end - start)}")
    print(f"\n{max(end for _, end in at.values())} minutes")
    for step, need in does_not_wait(waits):
        luck = at[step][0] >= at[need][1]
        print(f"{'BY LUCK' if luck else 'DANGER '}: “{STEPS[step][0]}” does not wait for “{STEPS[need][0]}”")
