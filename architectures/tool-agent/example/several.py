"""One agent or several? Three small tests: pass a message along, read many notes, and share one calendar.

pip install torch transformers
python3 several.py            the three tests, about three minutes after the download
python3 several.py handoff    only one: handoff, notes, or calendar

It uses the small model of the guide about words, Qwen2.5 of 1,540 million weights: about 3 GB to download, and 4 GB of free memory.
Each "agent" is one call with its own instructions and its own context. That is what separates two agents, and not their name.
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.resolve().parents[2] / "concepts" / "language" / "example"))
CASES = json.loads((HERE / "several.json").read_text())


class Team:
    """Counts the calls and the tokens that all the agents read."""

    def __init__(self, model):
        self.model, self.calls, self.read, self.cut = model, 0, 0, 0

    def agent(self, role, work, most=120):
        messages = [{"role": "system", "content": role}, {"role": "user", "content": work}]
        self.calls += 1
        self.read += self.model.count(messages)
        text, tokens = self.model.reply(messages, most)
        self.cut += len(tokens) >= most  # it did not end: the limit cut it
        return text


# --- 1. Pass a message along ---

DETAILS = "Include every detail that the person who prepares and delivers the order needs."
RECEPTION = "You are the reception of a store. Write a summary of the message of the customer for the planner."
PLANNER = "You are the planner of a store. Write the instructions for the warehouse."
WAREHOUSE = f"You write the work order for the warehouse of a store. {DETAILS}"
LONGEST = 900  # tokens for each text. With a smaller limit, some of them ended in the middle, and that also loses facts


def one(team, message):
    return team.agent(WAREHOUSE, f"Message of the customer: {message}", LONGEST)


def chain(team, message, details="", original=""):
    note = team.agent(f"{RECEPTION} {details}".strip(), f"Message of the customer: {message}", LONGEST)
    plan = team.agent(f"{PLANNER} {details}".strip(), f"{original}Summary of the reception: {note}", LONGEST)
    return team.agent(WAREHOUSE, f"{original}Instructions of the planner: {plan}", LONGEST)


HANDOFFS = {
    "one agent": one,
    "three, with summaries": chain,
    "three, told to keep every detail": lambda team, message: chain(team, message, DETAILS),
    "three, with the original": lambda team, message: chain(team, message, original=f"Message of the customer: {message}\n\n"),
}


def kept(text, facts):
    return [f for f in facts if any(re.search(rf"\b{re.escape(word)}\b", text, re.I) for word in f.split("|"))]


# --- 2. Read many notes ---

READER = "You read the notes of deliveries of a store."


def together(team, notes, size=None):
    """One agent reads `size` notes each time, or all of them. It answers with the numbers of the notes."""
    found, size = set(), size or len(notes)
    for start in range(0, len(notes), size):
        part = "\n".join(f"Note {start + i + 1}: {n}" for i, n in enumerate(notes[start:start + size]))
        answer = team.agent(READER, f"{part}\n\nIn which notes was a part missing from the box? Answer only with the numbers of the notes, or with: none.", 60)
        found |= {int(n) for n in re.findall(r"\d+", answer) if start < int(n) <= start + size}
    return found


def each(team, notes):
    """One agent for each note, and code joins the answers."""
    return {i for i, n in enumerate(notes, 1) if re.match(r"\W*yes", team.agent(READER, f"Note: {n}\n\nWas a part missing from the box? Answer only yes or no.", 4), re.I)}


READERS = {"one agent, 24 notes": together, "one for each 6": lambda team, notes: together(team, notes, 6), "one for each note": each}


# --- 3. Share one calendar ---

def slot(team, order, free, taken=None):
    known = f"\nAlready taken by another agent: {', '.join(taken)}." if taken else ""
    answer = team.agent("You plan the deliveries of a store. There is one van.", f"Free hours: {', '.join(free)}.{known}\nChoose one hour for order {order}. Answer only with the hour.", 10)
    return next((h for h in free if h in answer), None)


if __name__ == "__main__":
    import limits
    team = Team(limits.Model("larger"))
    asked = sys.argv[1:] or ["handoff", "notes", "calendar"]
    if "handoff" in asked:
        for name, way in HANDOFFS.items():
            case = CASES["messages"][0]
            text = way(team, case["message"])
            print(f"{name}: {len(kept(text, case['facts']))} of {len(case['facts'])} facts\n{text}\n")
    if "notes" in asked:
        for name, way in READERS.items():
            found = way(team, [n for n, _ in CASES["notes"]])
            print(f"{name}: {sorted(found)}, and the right ones are {[i for i, (_, missing) in enumerate(CASES['notes'], 1) if missing]}")
    if "calendar" in asked:
        free = CASES["hours"][0]
        first = slot(team, "A1001", free)
        print("without telling the other:", first, slot(team, "B2001", free), "  telling it:", first, slot(team, "B2001", free, [first]))
