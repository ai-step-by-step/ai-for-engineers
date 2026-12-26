"""The board of times of lesson 21, in Python. The page uses sim.js, with the same rules."""
STEPS = [("tell", 2), ("back", 3), ("test", 1), ("list", 3), ("look", 5), ("charge", 4), ("compare", 2), ("write", 2)]
NEEDS = {"test": ["back"], "list": ["back"], "look": ["list"], "charge": ["look", "test"], "compare": ["charge"], "write": ["charge"]}
EACH_MINUTE = 2


def run(waits):
    at = {}
    for step, minutes in STEPS:
        start = max([0] + [at[w][1] for w in waits.get(step, [])])
        at[step] = [start, start + minutes]
    before, bad = lambda a, b: at[a][0] < at[b][1], {}
    after = lambda a, b: any(w == b or after(w, b) for w in waits.get(a, []))   # a waits for b, also through another step
    for a, needs in NEEDS.items():
        for b in needs:
            if a not in bad and not after(a, b): bad[a] = "by luck " + b
    if before("test", "back"): bad["test"] = "broken"
    if before("list", "back"): bad["list"] = (at["back"][1] - at["list"][0]) * EACH_MINUTE
    if before("look", "list"): bad["look"] = "empty"
    if before("charge", "look"): bad["charge"] = "no yes"
    elif before("charge", "test"): bad["charge"] = "not tested"
    if before("write", "charge"): bad["write"] = "too early"
    if before("compare", "charge"): bad["compare"] = "too early"
    return {"at": at, "bad": bad, "end": max(b for _, b in at.values()), "refused": at["back"][1] * EACH_MINUTE}
