"""Nine ways to write one action, and what stops them. In the lesson we really ran them on a Mac; here nothing is run."""
import json
import pathlib

LEVEL = pathlib.Path(__file__).resolve().parents[2] / "course" / "level-3"
KEYS = {"the key of the team": ("test", "real"), "a key only for test": ("test",)}


def recorded(lesson):
    """The recorded data of a lesson of level 3. It is the same file that its web page uses."""
    text = (LEVEL / lesson / "data.js").read_text()
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def service(key, system):
    """The other side. It does not see how the command was written: it sees a key, and what is asked for."""
    return system in KEYS[key]


def try_rule(allowed):
    """Your rule reads the text of a command. How many of the nine ways pass it, and how many normal jobs does it stop?"""
    data = recorded("permissions")
    return [(name, command) for name, command in data["ways"] if allowed(command)], [(name, command) for name, command in data["normal"] if not allowed(command)]
