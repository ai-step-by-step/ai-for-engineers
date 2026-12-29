"""A small harness with six parts, and each one can be turned off. The model only asks: everything else is here."""
import json
import pathlib
import threading

PARTS = ("permission", "time limit", "step limit", "saved work", "says what it cut", "check of the end")
MAX_STEPS = 10  # how many requests of the model, in one start
SAFETY = 30    # with the step limit off, our own stop for this exercise
SECONDS = .3   # how long a tool can take


class Lines(list):
    """Some lines of a longer text. The tool says how many there are, and how to ask for the others."""

    def __init__(self, lines, total, how):
        super().__init__(lines)
        self.total, self.how = total, how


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
    """How it ended ("done", "failed", or "started" if we do not know) and what the model reads. After too long, only the wait ends: the tool can continue, and a second try can do it twice. A real system needs an identifier for each action."""
    box = {"state": "started", "result": f"error: no answer in {seconds} seconds. It can still happen"}

    def work():
        try:
            box.update(result=function(**arguments), state="done")
        except Exception as error:  # any error of a tool is a text for the model
            box.update(result=f"error: {error}", state="failed")

    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    thread.join(seconds)
    return box["state"], box["result"]


def run(job, model, person, disk, off=()):
    """One start of the work. `job` has the tools and the check, `model` has step and tool_results, and `person` answers yes or no.
    Returns the record, and how it ended. After a Stopped, call it again with the same disk."""
    record, last = [], ""

    def note(who, what, more=""):
        record.append((who, what, str(more)))

    job.record = record  # to see it also after a stop
    messages = [{"role": "user", "content": job.prompt}]
    note("harness", "puts together what the model reads", f"the instructions, the alert, and {len(job.cards)} tools")
    requests, limit = 0, SAFETY if "step limit" in off else MAX_STEPS
    while requests < limit:
        text, calls, said = model.step(messages, job.cards)
        last = text or last
        if not calls:
            note("model", "asks for nothing more", text)
            break
        messages.append(said)
        results = []
        for name, arguments in calls:
            requests += 1
            note("model", "asks for", f"{name} {json.dumps(arguments)}")
            results.append("The limit of requests arrived. This was not done." if requests > limit else use(job, name, arguments, person, disk, off, note))
        messages += model.tool_results(said, calls, results)
    else:
        note("harness", "stops it", f"{limit} requests")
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
        if state and job.happened(name, arguments):  # it looks in the system, and does not trust only its note
            note("harness", "has it in its file, and it is there" if state == "done" else "looks in the system: it is there", action)
            disk.write(action, "done")
            return "It is already done. Do not ask for it again."
    if name in job.need_a_yes and "permission" not in off:
        yes = person(name, arguments)
        note("person", "says yes" if yes else "says no", action)
        if not yes:
            return "A person said no. Do not try it in another way."
    if acts:
        disk.write(action, "started")
    state, result = in_time(job.tools[name], arguments, None if "time limit" in off else SECONDS)
    if acts:
        job.after(name)  # here the computer can stop
        disk.write(action, state)
    if isinstance(result, Lines):
        cut, how = len(result) < result.total, f"({len(result)} of {result.total} lines. {result.how})"
        result = "\n".join(result) + (f"\n{how}" if cut and "says what it cut" not in off else "")
    note("tool", "answers", " / ".join(result.splitlines()[-2:]) or "nothing")
    return result
