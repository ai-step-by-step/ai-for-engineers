"""Compare two versions case by case, and decide with a rule that was written before."""


def compare(before, after):
    """`before` and `after`: for each case, if it was right. The two versions must have the same cases."""
    if set(before) != set(after):
        raise ValueError("The two versions did not run the same cases")
    return {"repaired": [case for case in before if after[case] and not before[case]],
            "broken": [case for case in before if before[case] and not after[case]]}


def stops(before, after, never_break=(), most_broken=None, total=True):
    """Each reason to not let the change go live. An empty list: the rule lets it pass, and that is not the same as “it is good”."""
    if missing := set(never_break) - set(before):
        raise ValueError(f"The rule names cases that nobody ran: {', '.join(sorted(missing))}")
    if not after:
        raise ValueError("There are no results: run the cases first")
    broken, reasons = compare(before, after)["broken"], []
    if total and sum(after.values()) < sum(before.values()):
        reasons.append(f"the total goes down, from {sum(before.values())} to {sum(after.values())}")
    if lost := sorted(case for case in never_break if not after[case]):   # also when it was already wrong before
        reasons.append(f"a case that must never fail is wrong: {', '.join(lost)}")
    if most_broken is not None and len(broken) > most_broken:
        reasons.append(f"{len(broken)} cases that were right are now wrong")
    return reasons
