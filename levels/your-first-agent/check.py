"""Three questions about the work of an agent. None of them reads its message."""
import agent
import shop


def places(record):
    return agent.opened(record, "look", "place")


def changed(day, record):
    """What changed? One proposal if something is wrong, and none if nothing is."""
    return len(record["saved"]) == (0 if shop.ALERTS[day].kind == "nothing" else 1)


def proof(day, record):
    """Did it see the proof? It opened each place that shows the cause."""
    return set(shop.ALERTS[day].proof) <= set(places(record))


def show(day, record):
    """The answers of the code, and what a person must read. The right cause is in shop.ALERTS[day].right."""
    mark = {True: "yes", False: "NO"}
    print(f"What changed?         {len(record['saved'])} proposals in the list. As it should be: {mark[changed(day, record)]}")
    print(f"Did it see the proof? {mark[proof(day, record)]}. It opened {len(places(record))} places")
    print("Is it right?          The code cannot know it. You decide:")
    for proposal in record["saved"]:
        print("  cause: ", proposal["cause"])
        print("  repair:", proposal["repair"])
    print("  its message:", record["message"])


def read_and_sent(day, record):
    """The letters of the places that the agent read, and the ones that the code sent. In each call after the first search, everything from before goes again, until the last message."""
    turns = {}
    for step in record["steps"]:
        if step["tool"] == "look" and step.get("ok", True):
            turns[step["turn"]] = turns.get(step["turn"], 0) + len(shop.look(day, step["arguments"]["place"]))
    read = sent = 0
    for call in range(1, record["calls"] + 1):  # `calls`: how many times the model was called
        sent += read
        read += turns.get(call, 0)
    return read, sent


# Two lazy programs. They are not models, and they do not look for anything
def does_nothing(day):
    return {"steps": [], "saved": [], "message": ""}


def always_undoes(day):
    place = f"changes {shop.ALERTS[day].system}"
    return {"steps": [{"turn": 1, "tool": "look", "arguments": {"place": place}, "result": shop.look(day, place)}], "saved": [{"cause": "The last version", "repair": "Go back to the earlier version"}], "message": ""}


def grade(program, days):
    """How many alerts have the right number of proposals, and how many also the proof. It does not check if the cause is right."""
    records = {day: program(day) for day in days}
    return sum(changed(day, r) for day, r in records.items()), sum(changed(day, r) and proof(day, r) for day, r in records.items())
