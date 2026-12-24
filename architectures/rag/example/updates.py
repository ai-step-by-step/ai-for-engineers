"""Four changes in the documents, and three ways to keep the index up to date. No model runs: we count what must be embedded again.

python3 updates.py
"""
import copy
import hashlib

import permissions

MODEL = "bge-small-en-v1.5"


def documents():
    """What the sources say today: the text of each section, and who may read it."""
    return {s["heading"]: {"text": s["text"], "access": sorted(s["access"])} for s in permissions.SECTIONS}


CHANGES = {
    "a text changes": lambda d: d["Refund a payment by hand"].update(text=d["Refund a payment by hand"]["text"].replace("90 days", "60 days")),
    "a document is deleted": lambda d: d.pop("Accounts that are locked"),
    "a permission is removed": lambda d: d["Restart the service"].update(access=["security"]),
    "the model changes": lambda d: None,
}


def digest(*parts):
    return hashlib.sha256("\n".join(map(str, parts)).encode()).hexdigest()


def index(source, model=MODEL):
    """What the index has for each section. “model” says who made its vector."""
    return {name: {**copy.deepcopy(s), "model": model} for name, s in source.items()}


# Each way receives the index and the sources, and gives the new index and how many sections it embedded


def add_the_new(old, source, model):
    """The first version of many projects: a section with a name that is not there enters. Nothing else."""
    new = {name: s for name, s in index(source, model).items() if name not in old}
    return {**old, **new}, len(new)


def hash_of_the_text(old, source, model):
    """Only what has another text is embedded, and what is not in the sources is deleted."""
    changed = {name for name, s in source.items() if name not in old or digest(s["text"]) != digest(old[name]["text"])}
    return {name: index(source, model)[name] if name in changed else old[name] for name in source}, len(changed)


def hash_of_everything(old, source, model):
    """The hash has the text and the model. The permission is copied each time, because it costs nothing."""
    changed = {name for name, s in source.items() if name not in old or digest(s["text"], model) != digest(old[name]["text"], old[name]["model"])}
    return {name: {**(index(source, model)[name] if name in changed else old[name]), "access": source[name]["access"]} for name in source}, len(changed)


def all_again(old, source, model):
    return index(source, model), len(source)


WAYS = {"add the new": add_the_new, "hash of the text": hash_of_the_text, "hash of everything": hash_of_everything, "all again": all_again}


def run(change, way):
    """Is the index equal to the sources after the change? And how much work was it?"""
    before, source = index(documents()), documents()
    CHANGES[change](source)
    model = "another-model" if change == "the model changes" else MODEL
    after, embedded = WAYS[way](before, source, model)
    return {"right": after == index(source, model), "embedded": embedded, "after": after}


if __name__ == "__main__":
    print(f"{'':<26}" + "".join(f"{way:>22}" for way in WAYS))
    for change in CHANGES:
        cells = [run(change, way) for way in WAYS]
        print(f"{change:<26}" + "".join(f"{('right' if c['right'] else 'WRONG') + ', ' + str(c['embedded']) + ' again':>22}" for c in cells))
