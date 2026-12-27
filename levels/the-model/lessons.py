"""The recorded answers of the lessons of level 1. They are the same files that the web pages use, so there is one copy."""
import json
import pathlib

LEVEL = pathlib.Path(__file__).resolve().parents[2] / "course" / "level-1"
ALERT_DAY = "25 December"  # the alert of lesson 1
FACTS = {  # what the model received in lesson 2
    "clinic": "Two patients have the same appointment, Monday at 9:00.\nCause: the calendar was open on two computers.\nProposed: move the second patient to 9:30.\nNot started. A person must approve it.",
    "refund": "A customer paid twice for the same jacket.\nCause: the payment page was sent two times.\nProposed: return one of the two payments.\nNot started. A person must approve it.",
}


def recorded(lesson):
    text = (LEVEL / lesson / "data.js").read_text()
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def day(lines, start="00:00", without=()):
    """The logs of one day as text, from an hour. `without` has the hours of the lines to take out."""
    return "\n".join(f"{hour} {system}: {what}" for hour, system, what in lines if hour >= start and hour not in without)
