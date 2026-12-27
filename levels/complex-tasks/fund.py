"""The challenge of level 5: 24 letters and 9,500 euros. An agent can read the letters. The rules of the money are code, in one place."""
import itertools

MONEY, MOST = 9500, 1200
# What a careful reader takes out of each letter, besides the amount. We wrote it, and you can check it with the letters.
LAST_YEAR = {2, 9, 12, 23}              # they say that they received money last year
NOT_HERE, BOUGHT, NO_QUOTE = {5, 21}, {8}, {6, 16}


def who_signs(text):
    return text.rsplit(". ", 1)[-1].split(",")[0]


def read(letters):
    """One note for each letter: only what this letter says. It can be done in parts, by several agents."""
    return [{"letter": number, "signed": who_signs(text), "euros": euros, "last year": number in LAST_YEAR,
             "here": number not in NOT_HERE, "bought": number in BOUGHT, "quote": number not in NO_QUOTE} for number, text, euros, _, _ in letters]


def decide(notes, money=MONEY):
    """The rules that need all the notes: one letter for each group, and one bag of money. The same person signs: we take it as the same group, and a person should ask."""
    result, signed, valid = {}, set(), []
    for note in sorted(notes, key=lambda note: note["letter"]):
        if note["signed"] in signed:
            result[note["letter"]] = "no"
            continue
        signed.add(note["signed"])
        if not note["here"] or note["bought"] or note["euros"] > MOST:
            result[note["letter"]] = "no"
        elif not note["quote"]:
            result[note["letter"]] = "ask"
        else:
            valid.append(note)
    for note in sorted(valid, key=lambda note: (note["last year"], note["letter"])):
        fits = note["euros"] <= money
        result[note["letter"]] = "pay" if fits else "no"
        money -= note["euros"] if fits else 0
    return result


def must_wait(notes):
    """The payments that can change when a missing price arrives, if it is the one that the letter says."""
    now, waiting = decide(notes), [note["letter"] for note in notes if not note["quote"]]
    wait = set()
    for size in range(1, len(waiting) + 1):
        for arrived in itertools.combinations(waiting, size):
            then = decide([{**note, "quote": note["quote"] or note["letter"] in arrived} for note in notes])
            wait |= {letter for letter in now if now[letter] == "pay" != then[letter]}
    return sorted(wait)


def paid_twice(result, notes):
    """The people who sign two letters that are paid."""
    paid = [note["signed"] for note in notes if result[note["letter"]] == "pay"]
    return sorted({name for name in paid if paid.count(name) > 1})


def euros(result, letters):
    return sum(euros for number, _, euros, _, _ in letters if result[number] == "pay")
