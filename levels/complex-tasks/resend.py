"""The program that an agent wrote in lesson 20, made shorter, and its tests. It sends again the payments that the bank refused.
The mistake is the one of the agent. The bank is a list, and no money moves."""


def why_not(order):
    """The reason to not send a payment again, or None. The agent wrote it."""
    if order is None:
        return "its order does not exist"
    if order["status"] == "cancelled":
        return "its order is cancelled"
    if order["status"] == "paid":
        return "its order is already paid"
    return None


def resend(payments, orders, bank):
    for payment in payments:
        if why_not(orders.get(payment["order"])) is None:
            bank.append({"order": payment["order"], "amount": payment["amount"]})


def charge(costs=80, was=80, status="new", payments=1):
    """One order. Its payment was of `was`, and today it costs `costs`. Returns what the bank receives."""
    bank = []
    resend([{"order": 1, "amount": was}] * payments, {1: {"total": costs, "status": status}}, bank)
    return [charge["amount"] for charge in bank]


def tests_of_the_agent():
    """What it tried, and if it is green. We took three of its nine tests."""
    return {"a new order is charged": charge() == [80], "a cancelled order is not": charge(status="cancelled") == [], "a paid order is not": charge(status="paid") == []}


def the_29(data):
    """The real payments of the lesson, in euros, dollars, and pesos: what the program will charge, and what each order costs now."""
    payments = [{"order": number, "amount": cents / 100} for number, cents, _, _ in data["send"]]
    orders = {number: {"total": cents / 100, "status": "new"} for number, _, _, cents in data["send"]}
    bank = []
    resend(payments, orders, bank)
    return bank, orders
