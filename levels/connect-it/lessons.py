"""The recorded answers of the lessons of level 4. They are the same files that the web pages use, so there is one copy."""
import json
import pathlib

LEVEL = pathlib.Path(__file__).resolve().parents[2] / "course" / "level-4"


def recorded(lesson):
    text = (LEVEL / lesson / "data.js").read_text()
    return json.loads(text[text.index("{"):text.rindex("}") + 1])
