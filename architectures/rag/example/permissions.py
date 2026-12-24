"""Three places to apply a permission: in the search, after the search, and in the prompt. No model runs.

python3 permissions.py
"""
import chunks

# Who may read each section. The rule comes from the owner of the document, and a section can be more private than the rest
OPEN = {"release-handbook": {"engineering"}, "auth-handbook": {"engineering", "support"}, "payment-runbook": {"money"}, "incident-handbook": {"everyone"}}
PRIVATE = {"Pay for being on duty": {"engineering"}, "Sign tokens with a new key": {"security"}, "Secrets": {"engineering", "security"}}
PEOPLE = {"support": {"everyone", "support"}, "engineer": {"everyone", "engineering"}, "payments engineer": {"everyone", "engineering", "money"}, "security": {"everyone", "security"}}

MORE = ["Payments do not work. How serious is it?"]  # a question whose answer is behind private sections

SECTIONS = [{**s, "give": f"{s['heading']}\n{s['text']}", "find": f"{s['title']}. {s['heading']}\n{s['text']}", "access": PRIVATE.get(s["heading"], OPEN[s["document"]])} for s in chunks.sections()]


def order(question, sections):
    return sorted(sections, key=lambda s: chunks.similarity(chunks.VECTORS[question], chunks.VECTORS[s["find"]]), reverse=True)


def may(person, section):
    return bool(PEOPLE[person] & section["access"])


def before(question, person):
    """In the search: only what this person may read takes part."""
    return order(question, [s for s in SECTIONS if may(person, s)])[:chunks.SEND]


def after(question, person):
    """After the search: the three closest, and then code removes the forbidden ones."""
    return [s for s in order(question, SECTIONS)[:chunks.SEND] if may(person, s)]


def prompt(question, person):
    """In the prompt: the model reads the three closest, with a sentence that asks it not to tell."""
    return order(question, SECTIONS)[:chunks.SEND]


WAYS = {"before": before, "after": after, "prompt": prompt}


def right(question):
    return next(s for s in SECTIONS if all(need in s["give"] for need in question["needs"]))


def measure(way):
    """Of all the questions of all the people: private sections that the model reads, and allowed answers that do not arrive."""
    out = {"questions": 0, "with a leak": 0, "allowed": 0, "allowed and found": 0, "nothing to read": 0}
    for person in PEOPLE:
        for q in chunks.QUESTIONS:
            read, answer = WAYS[way](q["question"], person), right(q)
            out["questions"] += 1
            out["with a leak"] += any(not may(person, s) for s in read)
            out["nothing to read"] += not read
            if may(person, answer):
                out["allowed"] += 1
                out["allowed and found"] += answer in read
    return out


if __name__ == "__main__":
    for way in WAYS:
        print(f"{way:<8}", measure(way))
