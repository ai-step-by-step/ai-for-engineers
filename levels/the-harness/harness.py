"""A small harness with six parts, and each one can be turned off. The model only asks: everything else is here."""
import json
import pathlib
import threading

PARTS = ("permission", "time limit", "step limit", "saved work", "says what it cut", "check of the end")
MAX_STEPS = 10
SAFETY = 30    # with the step limit off, our own stop for this exercise
SECONDS = .3   # how long a tool can take


class Stopped(Exception):
    """The computer stops in the middle of the work."""


class Disk:
    """The actions that are done, in a file. It is written before and after each one, so that a stop between the two is visible."""

    def __init__(self, path):
        self.path = pathlib.Path(path)

    def state(self, action):
        lines = [json.loads(line) for line in self.path.read_text().splitlines()] if self.path.exists() else []
        return next((line["state"] for line in reversed(lines) if line["action"] == action), None)

    def write(self, action, state):
        with self.path.open("a") as file:
            file.write(json.dumps({"action": action, "state": state}) + "\n")


def in_time(function, arguments, seconds):
    """The result of a tool, or an error that the model can read if it takes too long. The tool itself is not stopped: only the wait ends."""
    box = {}

    def work():
        try:
            box["result"] = function(**arguments)
        except (TypeError, ValueError, LookupError) as error:
            box["result"] = f"error: {error}"

    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    thread.join(seconds)
    return box.get("result", f"error: no answer in {seconds} seconds")


def run(job, model, person, disk, off=()):
    """One start of the work. `job` has the tools and the check, `model` has step and tool_results, and `person` answers yes or no.
    Returns the record, and how it ended. After a Stopped, call it again with the same disk."""
    record, last = [], ""

    def note(who, what, more=""):
        record.append((who, what, str(more)))

    job.record = record  # to see it also after a stop
    messages = [{"role": "user", "content": job.prompt}]
    note("harness", "puts together what the model reads", f"the instructions, the alert, and {len(job.cards)} tools")
    for number in range(SAFETY if "step limit" in off else MAX_STEPS):
        text, calls, said = model.step(messages, job.cards)
        last = text or last
        if not calls:
            note("model", "asks for nothing more", text)
            break
        messages.append(said)
        results = []
        for name, arguments in calls:
            note("model", "asks for", f"{name} {json.dumps(arguments)}")
            results.append(use(job, name, arguments, person, disk, off, note))
        messages += model.tool_results(said, calls, results)
    else:
        note("harness", "stops it", f"{number + 1} steps")
    if "check of the end" in off:
        return record, last or "The model wrote nothing"
    ok, found = job.check()
    note("harness", "looks for itself", found)
    return record, f"Finished: {found}" if ok else f"Not finished: {found}. A person continues"


def use(job, name, arguments, person, disk, off, note):
    """One request of the model: is it allowed, was it done before, and what does the tool say?"""
    if name not in job.tools:
        note("harness", "refuses", "there is no tool with that name")
        return f"There is no tool called {name}. The tools are: {', '.join(job.tools)}."
    action = f"{name} {json.dumps(arguments, sort_keys=True)}"
    acts = name in job.actions
    if acts and "saved work" not in off:
        state = disk.state(action)
        if state == "started" and job.happened(name, arguments):  # it stopped between the action and its note
            note("harness", "looks in the system: it was done before the stop", action)
            disk.write(action, state := "done")
        if state == "done":
            note("harness", "does not repeat it", action)
            return "It is already done. Do not ask for it again."
    if name in job.need_a_yes and "permission" not in off:
        yes = person(name, arguments)
        note("person", "says yes" if yes else "says no", action)
        if not yes:
            return "A person said no. Do not try it in another way."
    if acts:
        disk.write(action, "started")
    result = in_time(job.tools[name], arguments, None if "time limit" in off else SECONDS)
    if acts:
        job.after(name)  # here the computer can stop
        disk.write(action, "done")
    if isinstance(result, list):  # a tool that gives lines: only some of them fit
        shown, rest = result[:job.lines], len(result) - job.lines
        result = "\n".join(shown)
        if rest > 0 and "says what it cut" not in off:
            result += f"\n({job.lines} of {job.lines + rest} lines. Ask for part = 'last' to see the newest)"
    note("tool", "answers", result.splitlines()[-1] if result else "nothing")
    return result
