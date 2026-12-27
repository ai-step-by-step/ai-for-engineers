"""What a person receives: old lines in the instructions, limits that a summary loses, and a request that shows what will change."""
import datetime
import re

GUIDE = """- Answer in English, in short sentences.
- Refunds go through the queue `refunds`. If refunds fail, restart it.
- Emails go through the queue `emails`.
- Invoices go through the queue `invoices`.
- Do not write to customers."""
QUEUES = {"emails": {"state": "running", "waiting": 3, "last message": "2026-12-25"},
          "refunds": {"state": "running", "waiting": 0, "last message": "2026-11-20"},
          "invoices-2": {"state": "running", "waiting": 1, "last message": "2026-12-25"},
          "refunds-2": {"state": "stopped", "waiting": 146, "last message": "2026-12-25"}}


def old_lines(guide, queues, today="2026-12-25", days=7):
    """The lines whose names do not agree with the system. Code can compare a name; it cannot know if “short sentences” is still a good idea."""
    found = []
    for line in guide.splitlines():
        for name in re.findall(r"`([^`]+)`", line):
            queue = queues.get(name)
            if not queue:
                found.append((line, f"there is no queue {name}"))
            elif (quiet := (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(queue["last message"])).days) > days:
                found.append((line, f"{name} has received nothing for {quiet} days"))
    return found


def start_again(summary, limits, last_messages):
    """What the next agent reads. The limits come from a file that a person wrote, and nobody summarises them."""
    return "\n\n".join(["Summary of the work until now:\n" + summary, "Limits, from the person:\n" + limits, *last_messages])


def not_the_same(asked, facts):
    """The numbers and the system that the team wrote, and that are not in what will change. It does not know what each number means. Empty: code found no difference, and that is not the same as “it is right”."""
    numbers = lambda text: set(re.findall(r"\d+(?:\.\d+)*", re.sub(r"(?<=\d),(?=\d{3})", "", text)))
    different = sorted(number for number in numbers(asked) if number not in numbers(facts) and f"{number}.00" not in numbers(facts))
    places = lambda text: set(re.findall(r"\b(test|real)\b", text.lower()))
    if places(asked) and places(facts) and places(asked) != places(facts):
        different += sorted(places(asked))
    return different
