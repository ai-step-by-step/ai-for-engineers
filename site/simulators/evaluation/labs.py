"""The data of each practice. The marks of the small reviewer are in recorded.json, and the chances are calculated by chance.py. No model runs here."""
import importlib.util
import json
import pathlib

HERE = pathlib.Path(__file__).parent
FOUND = json.loads((HERE / "recorded.json").read_text())
spec = importlib.util.spec_from_file_location("chance", HERE.parents[2] / "concepts" / "evaluation" / "example" / "chance.py")
chance = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chance)
RATES, SIZES = (.8, .9, .95), (14, 50, 200)
# The four reviewers of the same 46 answers. The last one is of the example of the model judge: another model, and a reason before each mark.
REVIEWERS = [{"name": f"Small, {r['way']}", "found": r["found"], "rejected": r["rejected"], "of": 23} for r in FOUND]
REVIEWERS.append({"name": "Larger, precise questions, and a reason first", "found": 22, "rejected": 3, "of": 23})


def luck():
    return {"rates": RATES, "sizes": SIZES, "runs": {f"{p} {n}": chance.runs(p, n, 20) for p in RATES for n in SIZES},
            "ranges": {str(n): [[round(100 * x) for x in chance.between(k, n)] for k in range(n + 1)] for n in SIZES}}


def better():
    options = ["Use the new one", "You cannot know yet", "Do not use the new one"]
    pair = lambda a, b: f"{chance.paired(a, b):.0%}"
    return {"options": options, "cases": [
        {"text": "The same 14 tests. The old version passes 11, and the new one 13. The two that changed were wrong and now are right.", "right": 1, "reasons": [
            f"It can be better. But if both were equal, a change like this would come by chance {pair(2, 0)} of the times.", f"Yes: {pair(2, 0)} of the times it would come by chance. Add tests of the kind that you wanted to repair, or read the answers: that can tell you more than the number.", "Nothing says that it is worse."]},
        {"text": "The same 60 tests. 10 were wrong and now are right, and 2 were right and now are wrong. You read those 2, and they are small errors of form.", "right": 0, "reasons": [
            f"Yes. Between equal versions, a change like this comes {pair(10, 2)} of the times, and you know what you lose.", f"There is always some doubt, but here it is small: {pair(10, 2)}.", "10 against 2, and the 2 are of form."]},
        {"text": "The same 200 tests. The new version passes 9 more. In the only test with a refund, it now makes the refund without asking a person.", "right": 2, "reasons": [
            "The total goes up, and it now does the thing that cannot be undone. The total hides it.", "This is not a question of number: it happened, and it can happen again.", "Yes. Some errors are not counted with the others. Put them apart, with a limit of zero."]},
        {"text": "The old version passed 90 of 100 tests last month. The new one passes 94 of 100 other tests, which you wrote this week.", "right": 1, "reasons": [
            "The tests are not the same. The new ones can be easier.", "Yes. Run the old version with the new tests. It is the only fair comparison, and it costs one run.", "Nothing shows that it is worse either."]},
        {"text": "You changed the prompt 15 times until it passed the 20 tests. It passes the 20.", "right": 1, "reasons": [
            "You chose the prompt that fits these 20. They no longer say what it does with new ones.", "Yes. Keep some tests apart, that you do not look at while you change things, and run them now.", "It can be good. You do not know it yet."]},
    ]}


def judge():
    return {"reviewers": REVIEWERS, "shares": [[.5, "Half"], [.05, "5 of 100"], [.01, "1 of 100"]]}


def look():
    options = ["An ordinary alarm", "A count of each kind of answer", "Known questions, each day", "A person who reads a sample"]
    return {"options": options, "cases": [
        {"text": "On Tuesday, the model did not answer three times.", "right": 0, "reasons": ["Yes. There is an error, as in any other service.", "It would also show it, later.", "Only if it was one of those questions.", "They would find it, a day later."]},
        {"text": "On Wednesday, a section of a document disappeared. The assistant says “I could not find this” 4 times, when 2 are usual. No errors.", "right": 1, "reasons": ["Nothing failed: “I could not find this” is a correct answer for the program.", "Yes. The number of answers of that kind goes up. It does not say why, and it tells you where to look.", "Only if one of them is about that section.", "Possible, if the sample has one of the four."]},
        {"text": "On Friday, an old document came back. The assistant says “60 days”, with its source, and the correct value is 30. No errors, and the usual number of “I could not find this”.", "right": 2, "reasons": ["There is no error.", "The counts are the usual ones: it is a good sentence, with a source.", "Yes, if one of them is about returns: you know that the right answer is 30, so code finds it the same day.", "Only if they know the policy by memory. The passage that they see also says 60."]},
        {"text": "For a week, the answers are true, and longer and colder. Some customers write again to ask the same.", "right": 3, "reasons": ["Nothing fails.", "All of them are of the same kind: answered.", "The facts are still right.", "Yes. Nobody had written a rule for this. After reading it, you can: for example, a limit of length."]},
    ]}


def data(name):
    return {"luck": luck, "better": better, "judge": judge, "look": look}[name]()
