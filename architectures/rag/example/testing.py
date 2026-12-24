"""What each kind of test sees in the same answers. No model runs: it uses the saved answers of answers.py.

python3 testing.py
"""
import answers
import chunks

QUESTIONS = [q["question"] for q in chunks.QUESTIONS]


def found(question):
    """Did the search bring everything that the answer needs?"""
    needs = next(q["needs"] for q in chunks.QUESTIONS if q["question"] == question)
    texts = answers.documents(question)
    return all(any(need in text for text in texts) for need in needs)


def stages(prompt):
    """Where each question ends: the search did not bring it, or the answer was right, wrong, a false “not found”, or stopped by the code."""
    end = answers.ends(prompt)
    return {q: end[q] if found(q) or end[q] == "right" else "search" for q in QUESTIONS}


def with_words(prompt):
    """The cheap test: the answer has the words that we expected, and it did not say no."""
    end = answers.ends(prompt)
    return {q: end[q] not in ("no", "stopped") and answers.has_the_words(i, answers.SAID[prompt][q]) for i, q in enumerate(QUESTIONS)}


def compare(before, now):
    """Question by question. A total hides this."""
    a, b = answers.ends(before), answers.ends(now)
    return {"repaired": [q for q in QUESTIONS if a[q] != "right" and b[q] == "right"], "broken": [q for q in QUESTIONS if a[q] == "right" and b[q] != "right"],
            "wrong before, and now it says no": [q for q in QUESTIONS if a[q] == "wrong" and b[q] in ("no", "stopped")]}


if __name__ == "__main__":
    print("what the search brings:", sum(found(q) for q in QUESTIONS), "of", len(QUESTIONS))
    for prompt in answers.PROMPTS:
        ends = list(stages(prompt).values())
        words, read = with_words(prompt), answers.ends(prompt)
        print(f"\n{prompt}: " + ", ".join(f"{kind} {ends.count(kind)}" for kind in ("right", "wrong", "no", "stopped", "search")))
        print(f"  right for the words: {sum(words.values())}. Right when we read them: {sum(read[q] == 'right' for q in QUESTIONS)}")
        print("  the words say right, and it is wrong:", [q for q in QUESTIONS if words[q] and read[q] == "wrong"])
    print("\nfrom “free” to “exit”")
    for kind, some in compare("free", "exit").items():
        print(f"  {kind}: {len(some)}")
        for q in some:
            print("   ", q)
