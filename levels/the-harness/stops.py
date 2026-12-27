"""A repair that waits for a yes, in a program that really stops. The "model" is a script: asked a second time, it proposes another repair. A real one can do that too.

In a notebook: stops.night(saved, stop). It starts this file as another program, which ends at once, without closing anything."""
import json
import os
import pathlib
import subprocess
import sys
import tempfile

SAVED = ("nothing", "only the yes", "the plan and the yes", "the plan and the yes, and it looks before it acts")
STOPS = ("while it waits for the yes", "after the yes, before the repair", "after the repair, before writing it down")
PLANS = ("restart payments", "go back to version 5.1")


def work(path, saved, stop):
    """One start of the program. The file has what it saved ("job") and what happened ("log"): the log is ours, to see it later. The program does not read it, except to look at the system."""
    data = json.loads(path.read_text())
    job, log = data["job"], data["log"]

    def write():
        path.write_text(json.dumps(data))

    def happens(who, what):
        log.append([who, what])
        write()

    def may_stop(here):
        if STOPS[here] == stop:
            happens("computer", "stops")
            os._exit(9)

    level = SAVED.index(saved)
    plan = job.get("plan")
    if not plan:
        plan = PLANS[sum(who == "model" for who, _ in log) % 2]
        happens("model", plan)
        if level >= 2:
            job["plan"] = plan
            write()
    if not job.get("yes"):
        may_stop(0)
        happens("person", f"yes: {plan}")
        if level >= 1:
            job["yes"] = True
            write()
    may_stop(1)
    if level == 3 and ["system", plan] in log:
        happens("code", "looks: it is already done")
    else:
        happens("system", plan)
    may_stop(2)


def night(saved, stop):
    """Runs the program until it stops, and starts it again. Returns what happened, and if the system did exactly what the person approved."""
    if saved not in SAVED or stop not in STOPS:
        raise ValueError(f"Write one of these: {'; '.join(SAVED)}")
    with tempfile.TemporaryDirectory() as folder:
        path = pathlib.Path(folder) / "job.json"
        path.write_text(json.dumps({"job": {}, "log": []}))
        for again in (stop, "never"):
            subprocess.run([sys.executable, __file__, str(path), saved, again])
        log = json.loads(path.read_text())["log"]
    approved = [what.removeprefix("yes: ") for who, what in log if who == "person"]
    done = [what for who, what in log if who == "system"]
    return log, len(approved) == 1 and done == approved


if __name__ == "__main__":
    work(pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3])
