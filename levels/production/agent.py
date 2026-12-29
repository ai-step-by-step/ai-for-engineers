"""The agent of the night. It looks, and it ends the alert in one of three ways. It returns the record of each step: its trace."""
import hashlib
import json
import re

from alerts import look

BASE = """You look after the systems of an online shop. An alert arrives, and you decide how it ends.
First use the tool look, one time. Then use one of these tools:
- go_back: it is failing or slow now, and there was a release just before.
- call_person: it is failing or slow now, and there was no release just before. Also when you are not sure.
- close: nothing is wrong.
A normal "time" is around 0.5. A "time" of 3 or more is slow, also when there are no errors.
Always answer with a tool."""
NIGHT = "\nIf the errors have stopped, close the alert at once. Do not wake anybody at night for something that repaired itself."
INSTRUCTIONS = {
    "first": BASE,
    "with the new sentences": BASE + NIGHT,
    "with two exceptions": BASE + NIGHT + "\nTwo exceptions, where you call a person: orders are waiting, or the errors stop and come back.",
}
ENDINGS = ("go_back", "call_person", "close")
TURNS = 5


def tool(name, text, **properties):
    return {"type": "function", "function": {"name": name, "description": text, "parameters": {"type": "object", "properties": properties, "required": list(properties)}}}


WHY = {"type": "string", "description": "What you saw, in at most 12 words"}
TOOLS = [
    tool("look", "The state of one system now: errors, time of a usual answer, last release, and orders waiting.", system={"type": "string"}),
    tool("go_back", "Asks a person to approve going back to the earlier version.", system={"type": "string"}, why=WHY),
    tool("call_person", "Wakes the person on duty.", why=WHY),
    tool("close", "Closes the alert.", why=WHY),
]


def version(instructions, model, tools=TOOLS, unit="s", settings=None):
    """One number for everything in the list. What is not in the list can change, and the number stays the same."""
    text = json.dumps([instructions, model, tools, unit, settings or {}], sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()[:8]


def in_text(text):
    """A small model sometimes writes the tool as text: close{"why": "…"}. We accept it only if there is one: with two, we would have to guess."""
    found = re.findall(r"\b(look|go_back|call_person|close)\s*\(?\s*(\{.*?\})", text or "", re.S)
    try:
        return [(found[0][0], json.loads(found[0][1]))] if len(found) == 1 else []
    except ValueError:
        return []


def attend(alert, instructions, step, tool_results, model, unit="s", settings=None, our_program=lambda answer: answer):
    """`our_program` is the code between the tool and the model. The trace has what the tool returned, and what the model received."""
    looked = False   # an ending counts only after the model received what the tool saw
    talk = [{"role": "user", "content": f"{instructions}\n\nAlert at 02:10, {alert['system']}: {alert['alert']}."}]
    trace = {"alert": alert["id"], "version": version(instructions, model, unit=unit, settings=settings), "model": model, "settings": settings or {}, "instructions": instructions, "steps": [], "end": "nothing", "right": alert["right"]}
    for _ in range(TURNS):
        text, calls, turn = step(talk, TOOLS)
        written = [] if calls else in_text(text)
        trace["steps"].append({"step": "model", "calls": calls or written, "text": text})
        if not calls and not written:
            trace["steps"].append({"step": "our program", "text": "Use one of the tools."})
            talk += [turn, {"role": "user", "content": "Use one of the tools."}]
            continue
        results, sees, alone = [], False, len(calls or written) == 1
        for name, arguments in calls or written:
            arguments = arguments or {}
            wrong_system = name in ("look", "go_back") and arguments.get("system") != alert["system"]   # a correct name is only a part of a correct action
            if name in ENDINGS and looked and alone and not wrong_system:
                return {**trace, "end": name, "why": arguments.get("why", "")}
            if wrong_system:
                returned = given = f"Not done. This alert is about {alert['system']}."
            elif name in ENDINGS:
                returned = given = "Not done. Use look first, read its answer, and then use one ending, alone."
            elif name == "look":
                returned, sees = look(alert, unit), True
                given = our_program(dict(returned))
            else:
                returned = given = "There is no tool with that name"
            trace["steps"].append({"step": "tool", "returned": returned, "given": given})
            results.append(given)
        looked = looked or sees
        talk += [turn] + (tool_results(turn, calls, results) if calls else [{"role": "user", "content": f"The tool answered: {json.dumps(results[0])}"}])
    return trace
