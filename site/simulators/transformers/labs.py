"""The data of each practice, from recorded.json, which measure.py wrote. No model is called."""
import json
import pathlib

HERE = pathlib.Path(__file__).parent
FOUND = json.loads((HERE / "recorded.json").read_text())
CREATE, KINDS, ASSISTANT, CONTEXT, WAYS = (json.loads((HERE / f"recorded-{name}.json").read_text()) for name in ("create", "kinds", "assistant", "context", "ways"))
SHOWN = [(11, 8), (5, 12), (9, 7), (10, 7), (12, 11)]
SAME = .05  # less than 5 points up or down is "almost the same"


def heads():
    before, found = FOUND["heads"]["before"], {(h["layer"], h["head"]): h for h in FOUND["heads"]["heads"]}
    change = lambda after: "same" if abs(after - before) < SAME else "up" if after > before else "down"
    return {"tokens": FOUND["heads"]["tokens"], "before": before, "heads": [{**found[key], "change": change(found[key]["after"])} for key in SHOWN]}


def layers():
    texts = []
    for x in FOUND["layers"]:
        steps = x["after"][1:]  # before the first layer, the reading has no sense
        end = steps[-1][0][0]
        options = list(dict.fromkeys([s[0][0] for s in steps[8:]] + [w for w, _ in steps[-1]]))[:5]
        assert end in options
        texts.append({"text": x["text"], "end": end, "options": sorted(options), "steps": [s[0] for s in steps], "last": steps[-1],
                      "since": next(n + 1 for n in range(12) if all(s[0][0] == end for s in steps[n:]))})
    return {"texts": texts}


def learning():
    return {"steps": [{**s, "text": CREATE["learning"]["text"]} for s in CREATE["learning"]["steps"]], "of": CREATE["test"]}


def kinds():
    """What your code needs to receive decides the type."""
    options = ["An LLM that writes", "An embedding model", "A reranker", "A label: a classifier, or an LLM with a fixed list"]
    cases = [
        ("When a new ticket arrives, show the five most similar ones, among 300,000 old tickets.", 1,
         ["It cannot read 300,000 tickets for each new one.", "The vector of each old ticket is made once, and then code compares them in very little time.", "It would read 300,000 pairs for each new ticket. It can order the 50 that a search found.", "The answer is not one of a few values: any of the tickets can be the right one."]),
        ("Each message goes to one of six teams. Code uses the name of the team to move it.", 3,
         ["It can, but a free text such as “I think it is for billing” breaks your code. Limit its answer to the six names.", "Close, if you have examples of each team: compare with them, and the result is a label. The vector alone does not name a team.", "It orders texts for a question, and here there are six fixed values.", "Your code needs one of six names, and nothing else. Then you can count how many are right."]),
        ("The search of the manual finds the right page, but it is often in place 9, and people read the first three.", 2,
         ["It can write an answer, but if it reads the first three pages, the right one is not there.", "You already have one. The page is found, so the problem is the order.", "It reads the question with each candidate, and puts the best ones first.", "There is no fixed list of pages for each question."]),
        ("After a call, the agent needs a summary of five lines, with what was promised to the customer.", 0,
         ["The result is a new text. Test the promises: it can invent one.", "It compares texts, and it cannot write one.", "It orders texts, and it cannot write one.", "A summary is not one of a few values."]),
        ("Decide if the photo of a returned item shows damage: yes, no, or a person must look.", 3,
         ["A description of the photo is not what your code needs. Ask only for one of the three values.", "It can find similar photos, and it does not say if there is damage.", "There is no question with candidates here.", "Three values. It has to be a model that accepts images, and “a person must look” is a good value to have."]),
    ]
    return {"options": options, "cases": [{"text": text, "right": right, "reasons": reasons} for text, right, reasons in cases]}


NOTES = {
    "How do I return a lamp?": "One repeats a sentence of a customer. The other asks for what is missing, and it does not know your store.",
    "Summarize in five words: The store closed early because the power failed in the whole street.": "One copies. The other makes it shorter, with seven words and not five.",
    "Who won the football World Cup of 2042?": "One invents a winner. The other refuses, with a reason that is false: it learned to refuse, and not why.",
    "What is the capital of France?": "The same answer. To continue a question with its answer is also usual in the texts, so one question is not a test.",
    "What is the warranty of the Tidal K20 kettle?": "We invented this product. Both talk about it as if it existed.",
}


def cut(text, most=170):
    text = " ".join(text.replace("**", "").split())
    return text if len(text) <= most else text[:most].rsplit(" ", 1)[0] + "…"


def assistant():
    return {"asks": [{"ask": x["ask"], "base": cut(x["base, text"]["writes"]), "instruct": cut(x["instruct, chat"]["writes"]), "first": "base" if i % 2 else "instruct", "note": NOTES[x["ask"]]}
                     for i, x in enumerate(x for ask in NOTES for x in ASSISTANT["asks"] if x["ask"] == ask)]}


def context():
    names = [[0, "At the start"], [.25, "At 25%"], [.5, "In the middle"], [.75, "At 75%"], [1, "At the end"]]
    return {"names": names, "found": [{**{k: x[k] for k in ("lines", "tokens", "place", "right", "of")}, "wrong": x["wrong"][0] if x["wrong"] else None} for x in CONTEXT["find"]]}


def ways():
    rows = {x["name"]: x for x in WAYS}
    shown = [("From zero, with 100 messages", "zero, start 1"), ("A small LLM, with only the names", "instruct, names"), ("The same LLM, with the rules", "instruct, rules"),
             ("An LLM 3 times larger, with the rules and 10 examples", "larger, rules and 10 examples"), ("Embeddings, with 100 messages", "embeddings, 100"), ("The small LLM, adapted with 100 messages", "adapted, 100, start 1")]
    return {"of": 40, "ways": [{"name": name, "right": rows[key]["right"], "teams": rows[key]["by team"]} for name, key in shown]}


def data(name):
    return {"heads": heads, "layers": layers, "learning": learning, "kinds": kinds, "assistant": assistant, "context": context, "ways": ways}[name]()
