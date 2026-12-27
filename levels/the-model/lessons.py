"""The recorded answers of the lessons of level 1. They are the same files that the web pages use, so there is one copy."""
import json
import pathlib

LEVEL = pathlib.Path(__file__).resolve().parents[2] / "course" / "level-1"
ALERT_DAY = "25 December"  # the alert of lesson 1


def recorded(lesson):
    text = (LEVEL / lesson / "data.js").read_text()
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def day(lines, start="00:00", without=()):
    """The logs of one day as text, from an hour. `without` has the hours of the lines to take out."""
    return "\n".join(f"{hour} {system}: {what}" for hour, system, what in lines if hour >= start and hour not in without)
