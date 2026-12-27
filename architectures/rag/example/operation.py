"""Three failures that give no error, and what each signal shows. No model runs.

python3 operation.py
"""
import json

import answers
import chunks
import embeddings
import testing
import updates

SAVED = json.loads(embeddings.SAVED.read_text())
first = lambda places: sum(p <= chunks.SEND for p in places)


def prompt_changed():
    """Somebody makes the instructions stricter."""
    share = lambda prompt: sum(end == "no" for end in list(answers.ends(prompt).values())[:26])
    right = lambda prompt: sum(end == "right" for end in list(answers.ends(prompt).values())[:26])
    return {"errors": (0, 0), "not found": (share("free"), share("exit")), "fixed questions": (right("free"), right("exit")), "index and sources": (0, 0)}


def model_changed():
    """The questions use a new model, and the index keeps the vectors of the old one. Both have 384 numbers, so nothing fails."""
    old, new = SAVED["bge-small-en"], SAVED["e5-small-multilingual"]
    good, bad = embeddings.places(old["english"], old["sections"]), embeddings.places(new["english"], old["sections"])
    return {"errors": (0, 0), "right section in the first 3": (first(good), first(bad)), "places": bad}


def job_stopped():
    """The job that updates the index stopped, and somebody changed a document."""
    source, index = updates.documents(), updates.index(updates.documents())
    updates.CHANGES["a text changes"](source)
    return {"errors": (0, 0), "sections that are different": sum(any(source[name][x] != index[name][x] for x in ("text", "access")) for name in source), "source": source["Refund a payment by hand"]["text"], "index": index["Refund a payment by hand"]["text"]}


if __name__ == "__main__":
    print("the prompt changed: ", prompt_changed())
    print("the model changed:  ", {k: v for k, v in model_changed().items() if k != "places"})
    print("the job stopped:    ", {k: v for k, v in job_stopped().items() if k not in ("source", "index")})
