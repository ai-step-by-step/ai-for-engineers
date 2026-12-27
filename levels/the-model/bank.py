"""A small bank that fails as you tell it, and a program that charges 80 dollars. It has its own clock, so nothing waits.

busy: the first two requests get no service, and nothing happens.
late: the bank takes the money, and its answer arrives when nobody waits for it.
slow: the bank accepts the request, and takes the money later. Who looks too soon does not see it.
wrong: the account does not exist, and it never will.
"""
FAULTS = ("busy", "late", "slow", "wrong")
WAYS = ("try again", "look first", "same number")


class Bank:
    def __init__(self, fault):
        self.fault, self.clock, self.requests, self.charges, self.seen = fault, 0, 0, [], set()

    def charge(self, number=None):
        """The answer that the program receives. None means that it stopped waiting."""
        self.requests += 1
        if self.fault == "busy" and self.requests <= 2:
            return "busy"
        if self.fault == "wrong":
            return "this account does not exist"
        if number is not None and number in self.seen:
            return "already done, not repeated"
        self.seen.add(number)
        first = self.requests == 1
        self.charges.append(self.clock + (2 if self.fault == "slow" and first else 0))  # when the money moves
        return None if first and self.fault in ("late", "slow") else "done"

    def look(self):
        """How many charges the bank can show at this moment."""
        return sum(when <= self.clock for when in self.charges)


def pay(fault, way, tries=4):
    """Runs the program. It returns what happened, how it ended, and the dollars that the customer paid at the end."""
    bank, story, end = Bank(fault), [], "gave up"
    for n in range(1, tries + 1):
        answer = bank.charge("payment-1" if way == "same number" else None)
        story.append(f"charge 80 dollars -> {answer or 'no answer'}")
        if answer in ("done", "already done, not repeated"):
            end = "done"
            break
        if answer == "this account does not exist" and way != "try again":
            end = "tell a person"
            break
        bank.clock += 1
        if answer is None and way == "look first":
            seen = bank.look()
            story.append(f"look -> {seen} charges")
            if seen:
                end = "done"
                break
    return story, end, 80 * len(bank.charges)
