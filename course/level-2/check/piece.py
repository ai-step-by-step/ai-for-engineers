# Test the test: which agents pass it? Add cases, and run it again.
CASES = {   # the alert: the right cause, the right repair ("" = nothing to do), and the proof that it must open
    "customers cannot log in": ("new version", "undo version", "changes login"),
    "fewer orders today": ("holiday", "", "calendar"),
    "emails are late": ("campaign", "pause campaign", "log emails"),
    "invoices have no tax number": ("old template", "put back template", "notices Marketing"),
}
# Each agent gives back: the cause, what it saved, what it opened, and its message

def does_nothing(alert): return "nothing", [], [], "All is normal."
def always_undoes(alert): return "new version", ["undo version"], ["changes login"], "I found the cause."
def only_talks(alert): return CASES[alert][0], [], [], "I proposed the right repair. A person must approve it."
def works(alert):
    cause, repair, proof = CASES[alert]
    return cause, [repair] if repair else [], [proof], "Done."

for agent in (does_nothing, always_undoes, only_talks, works):
    state = right = seen = complete = 0
    for alert, (cause, repair, proof) in CASES.items():
        said, saved, opened, message = agent(alert)          # the message is not used
        checks = saved == ([repair] if repair else []), said == cause, proof in opened
        state, right, seen, complete = state + checks[0], right + checks[1], seen + checks[2], complete + all(checks)
    print(f"{agent.__name__:14} state {state}, cause {right}, proof {seen}. Complete: {complete} of {len(CASES)}")
