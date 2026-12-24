"""The data of each practice, from recorded.json, which measure.py wrote. No model is trained here."""
import json
import pathlib

HERE = pathlib.Path(__file__).parent
FOUND = json.loads((HERE / "recorded.json").read_text())
MEMORY = {m["examples"]: m for m in FOUND["memory"]}


def steps():
    """The size of a step: what happens with the error."""
    ends = {"0.0005": "slow", "0.01": "good", "0.025": "good", "0.03": "breaks"}
    notes = {"0.0005": "It goes in the right direction. After 1,000 rounds it still has not arrived.", "0.01": "It arrives, and it is close to the best possible line.",
             "0.025": "It jumps over the best point at the start, and it arrives sooner.", "0.03": "Each step jumps farther than the one before, so the error grows without end."}
    return {"best": FOUND["line"]["best"], "steps": [{"step": s, "end": ends[s], "note": notes[s], "path": path} for s, path in FOUND["line"]["paths"].items()]}


def neurons():
    return {"rule": "".join("9" if (x >= 10) == (y >= 10) else "0" for y in range(20) for x in range(20)), "tries": [n for n in FOUND["neurons"] if n["neurons"] in (0, 1, 2, 4, 8, 32)]}


def memory():
    return [{"examples": m["examples"], "steps": m["steps"], "best": m["best"]} for m in FOUND["memory"] if m["examples"] in (30, 100, 1000)]


def suspicious():
    """A number that looks good or bad, and its most probable cause."""
    leak, rare, change, few = FOUND["leak"], FOUND["rare"], FOUND["change"], MEMORY[100]["steps"][-1]
    half = next(r for r in rare["rows"] if r["limit"] == .5)
    options = ["It remembers its examples", "A column knows the future", "The total hides the rare case", "The world changed", "Nothing: it is as good as it can be"]
    cases = [
        (f"The network is right in {leak['table']}% of the test, and yesterday it was {leak['without']}%. The only change is a new column: the calls of the customer about the parcel. The first week of real use, it says that every parcel is on time.", 1,
         ["Then it would fail in the test too. The test is perfect, and it also has the new column.", f"Customers call after a parcel is late. When you need the answer, there are no calls yet: with that column at 0, it is right in {leak['use']}%.", "It says “on time” to all, and the reason comes before: what does it see on the first day?", "The change was in your data and not in the streets. It fails from the first day.", "Ask why it is perfect. With things that nobody can know, such as rain, 100% is a warning."]),
        (f"It is right in {few['learned']}% of the 100 parcels that it learned from, and in {few['new']}% of new ones.", 0,
         ["The distance between the two numbers is the sign. It learned the surprises of 100 parcels as if they were rules.", "A column like that helps in the test too, because the test has it. Here the test is the one that is low.", "Both numbers are totals, and they are very different from each other.", "Both groups were taken on the same days.", "It can be better: with the same 100 parcels, stopping sooner gave 84%."]),
        (f"One of each ten parcels is late. A program that is right in {rare['always no']:.0f}% goes to the meeting, and somebody asks which late parcels it found.", 2,
         ["You cannot know it from here. First ask what it finds.", "A column like that gives a number near 100.", f"To say “on time” to all is right in {rare['always no']:.0f}%, and finds none. Our network is right in {half['right']:.0f}%, and finds {half['found']} of {rare['late']}.", "Nothing says that the days are different.", "It can be zero late parcels found. The total does not tell you."]),
        (f"During months it was right in {change['before']}%. Since the store has faster bikes, it is right in {change['after']}%.", 3,
         ["It worked for months with new parcels, so it had learned the rule.", "It would have failed from the first day.", "The parts that it finds went down too, and there is a date.", f"The rule that it learned was right, and it is old. Trained again with parcels of now, it goes back to {change['trained again']}%.", "It was better, and nobody touched the model. Look at what changed that week."]),
        ("With 1,000 parcels, it is right in 89% of new ones and in 90% of the ones that it learned from. With 4,000 parcels, in 90% and 92%.", 4,
         ["The two numbers are almost the same, so it did not learn surprises as rules.", "Look for one, as in any model. But that would be near 100%.", "Late parcels are about half here, so the total does not hide them.", "The new parcels are from the same days.", "8% of the results change by luck, so nobody can pass 92%. To improve, you need a column that explains the luck, and not more neurons."]),
    ]
    return {"options": options, "cases": [{"text": text, "right": right, "reasons": reasons} for text, right, reasons in cases]}


def data(name):
    return {"steps": steps, "neurons": neurons, "memory": memory, "suspicious": suspicious}[name]()
