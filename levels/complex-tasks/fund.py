"""The challenge of level 5: 24 letters and 9,500 euros. An agent can read the letters. The rules of the money are code, in one place."""
MONEY, MOST = 9500, 1200
# What a careful reader takes out of each letter, besides the amount. We wrote it, and you can check it with the letters.
SAME_GROUP = {13: 1, 17: 2, 22: 4}      # the second letter, and the first one of that group
LAST_YEAR = {2, 9, 12, 17, 23}          # they received money last year
NOT_HERE, BOUGHT, NO_QUOTE = {5, 21}, {8}, {6, 16}


def read(letters):
    """One note for each letter: only what this letter says. It can be done in parts, by several agents."""
    return [{"letter": number, "group": SAME_GROUP.get(number, number), "euros": euros, "last year": number in LAST_YEAR,
             "here": number not in NOT_HERE, "bought": number in BOUGHT, "quote": number not in NO_QUOTE} for number, _, euros, _, _ in letters]


def decide(notes, money=MONEY):
    """The rules that need all the notes: one letter for each group, and one bag of money."""
    result, groups, valid = {}, set(), []
    for note in sorted(notes, key=lambda note: note["letter"]):
        if note["group"] in groups:
            result[note["letter"]] = "no"
            continue
        groups.add(note["group"])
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


def euros(result, letters):
    return sum(euros for number, _, euros, _, _ in letters if result[number] == "pay")
