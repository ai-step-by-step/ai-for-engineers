"""Level 2: a conversation. The search does not see the history, so each question is completed first.

python3 chat.py                  talk in the terminal
python3 chat.py measure          search with the question as it is, joined with the one before, joined with all, and completed
python3 chat.py measure --answers   also the complete answers
Add --questions conversations-fresh.json for the ones that were not used to improve the instructions.
Add --between to put a question about another topic before the last one, as in a longer conversation.
"""
import argparse
import json
import pathlib
import time

import models
import rag

TURNS = 3  # how much of the conversation the model reads to complete a question

COMPLETE = """Rewrite the last question so that a person who did not read the conversation can understand it.
- Keep what the last question asks, with its own words. Add only what is missing: what "it" or "that one" refers to, or the topic.
- For example, after "When does the museum open?", the question "And how much is it for two?" becomes "How much is the museum for two?".
- If the last question is already clear alone, or starts another topic, copy it without changes.
- Do not answer it, and do not add details that the user did not mention.
- Use the language of the last question.
Write only the question."""


def talk(history):
    return "\n".join(f"User: {turn['question']}\nSystem: {turn['answer']}" for turn in history[-TURNS:])


def complete(history, question):
    """The question with what it needs from the conversation. If the result is not safe to use, the question as it is."""
    if not history:
        return question
    text = models.chat(COMPLETE, f"Conversation:\n{talk(history)}\n\nLast question: {question}").strip()
    # The completed question counts as evidence in rag.answer(), so it may not bring a number that nobody said.
    safe = 0 < len(text) < 300 and "\n" not in text and rag.numbers(text) <= rag.numbers(talk(history) + question)
    return text if safe else question


def reply(db, history, question, user, **options):
    """One turn. The answer comes only from the documents: the model that answers does not read the history."""
    result = rag.answer(db, complete(history, question), user, asked=question, **options)
    history.append({"question": result["question"], "answer": result["answer"]})
    return result


def between(cases):
    """The same conversations, with another topic just before the last question. Only the ones that need their history."""
    topics = [{"question": "How do I delete my account?", "answer": "Go to Settings, then Privacy [1]."}, {"question": "Do you deliver to Spain?", "answer": "Yes, we deliver to Spain [1]."}]
    return [{**c, "history": c["history"] + [topics["account" in c["history"][-1]["question"]]]} for c in cases if c["kind"] == "depends"]


def measure(db, cases, answers):
    import evaluate
    ways = {
        "as it is": lambda c: c["question"],
        "joined": lambda c: f"{c['history'][-1]['question']} {c['question']}",
        "all joined": lambda c: " ".join([turn["question"] for turn in c["history"]] + [c["question"]]),
        "completed": lambda c: complete(c["history"], c["question"]),
    }
    questions, places = {}, {}
    for way, change in ways.items():
        start = time.time()
        questions[way] = [change(c) for c in cases]
        seconds = (time.time() - start) / len(cases)
        places[way] = []
        for c, question in zip(cases, questions[way]):
            found = [p["id"] for p in rag.retrieve(db, question, "customer", 50)]
            places[way].append(found.index(c["source"]) + 1)
        print(f"{way:<10}", *(f"recall@{k}: {sum(place <= k for place in places[way])} of {len(cases)}" for k in (1, 3)), f"{seconds:.2f} s for each question", sep="   ")
    print("\nplace of the right chunk: as it is, joined, all joined, completed")
    for i, c in enumerate(cases):
        print(c["id"], *(places[way][i] for way in ways), f"  {c['question']}\n             {questions['completed'][i]}")
    if answers:
        for way in ways:
            good = 0
            for c, question in zip(cases, questions[way]):
                result = rag.answer(db, question, "customer")
                ok = evaluate.passed({**c, "kind": "answerable"}, result)
                good += ok
                if not ok and way == "completed":
                    print("  FAIL", c["id"], question, "\n      ", result["draft"], result["sources"])
            print(f"right answers, {way}: {good} of {len(cases)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("command", nargs="?", choices=["measure"])
    parser.add_argument("--answers", action="store_true")
    parser.add_argument("--between", action="store_true")
    parser.add_argument("--questions", type=pathlib.Path, default=rag.HERE / "conversations.json")
    args = parser.parse_args()
    db, history = rag.open_index(), []
    rag.ingest(db)
    if args.command:
        cases = json.loads(args.questions.read_text())
        measure(db, between(cases) if args.between else cases, args.answers)
    while not args.command:
        question = input("> ").strip()
        if not question:
            break
        result = reply(db, history, question, "customer")
        print(f"  (searched: {result['question']})\n{result['answer']} {', '.join(result['sources'])}\n")
