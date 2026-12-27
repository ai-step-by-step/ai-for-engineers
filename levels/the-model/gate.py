"""What code can check in an answer before a program or a person uses it. None of these checks asks a model."""
import json
import re

SYSTEMS = ["payments", "login", "database", "email"]
ACTIONS = ["restart", "go back", "renew", "ask a person"]
# The form for the service. It also accepts "other", and the check below stops it: a person must look at that report
FORM = {"type": "object", "additionalProperties": False, "required": ["system", "action", "line"], "properties": {
    "system": {"type": "string", "enum": SYSTEMS + ["other"]}, "action": {"type": "string", "enum": ACTIONS}, "line": {"type": "string"}}}


def read(answer):
    """The form inside an answer, or None. Models often put it between three marks of code."""
    try:
        data = json.loads(re.sub(r"^\s*```(json)?\s*|\s*```\s*$", "", answer))
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def why_not(answer, report, exact=True):
    """The first reason to stop an answer, or None. With exact=False, the line may come without its hour."""
    form, lines = read(answer), report.split("\n")
    if form is None:
        return "it is not JSON"
    if set(form) != {"system", "action", "line"}:
        return "it has other names"
    if form["system"] not in SYSTEMS:
        return "the system is not in the list"
    if form["action"] not in ACTIONS:
        return "the action is not in the list"
    if form["line"] not in lines and (exact or form["line"] not in [line.split(" ", 1)[1] for line in lines]):
        return "the line is not in the report"
    return None


def broken_rule(answer, report):
    """A rule of our work, that no form knows: go back only if the report says that a new version was installed."""
    form = read(answer)
    if form and form.get("action") == "go back" and "new version installed" not in report:
        return "go back, and nobody installed a new version"
    return None


def other_day(logs, day):
    """True if the logs do not say the day of the alert."""
    return logs is None or day not in logs


def wrong_hour(reply, starts="7:30"):
    """The hotel: a reply that says when breakfast starts or can be eaten must have the true hour. It is a strict check: it only looks for that hour."""
    return starts not in reply
