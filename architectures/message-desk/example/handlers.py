"""What happens after the route. Each handler is small here: in a complete system, it can be a whole application.

- question: see the basic RAG example.      - order: see the tool agent example.
- invoice: see the data extraction example.

Each route has two parts. PLAN uses the model and changes nothing. `act` changes things and uses no model.
"""
import json

import models

RULES = """Returns: within 30 days of delivery. The refund goes to the original payment method.
Delivery: 3 to 5 business days. Free over 60 euros, 4.90 euros below that amount.
Warranty: 3 years for kitchen appliances, 2 years for other products."""
ORDERS = [
    ("A1001", "ana", "blue mug", 18, "delivered"),
    ("A1002", "ana", "desk lamp", 45, "processing"),
    ("B2001", "ben", "toaster", 60, "delivered"),
    ("B2002", "ben", "tea set", 35, "processing"),
]
TABLES = """
CREATE TABLE IF NOT EXISTS orders (id TEXT PRIMARY KEY, customer TEXT, item TEXT, paid INTEGER, status TEXT);
CREATE TABLE IF NOT EXISTS effects (key TEXT PRIMARY KEY, result TEXT);
""" + "".join(f"INSERT OR IGNORE INTO orders VALUES {order};\n" for order in ORDERS)

ACTION = {
    "type": "object",
    "required": ["action", "order_id"],
    "properties": {
        "action": {"enum": ["information", "cancel", "return"]},
        "order_id": {"anyOf": [{"type": "string"}, {"type": "null"}]},
    },
}


NEED_APPROVAL = {"refund"}


class NeedsPerson(Exception):
    """The desk cannot continue alone. The text is the reason."""


# PLAN: the model proposes. Nothing changes here.


def question(db, sender, text):
    reply = models.fill([
        {"role": "system", "content": f"Answer the customer of a store in one or two sentences, only with these rules. If they do not contain the answer, write only UNKNOWN.\n{RULES}"},
        {"role": "user", "content": text}])
    if "UNKNOWN" in reply:
        raise NeedsPerson("the rules do not answer this")
    return {"do": "reply", "text": reply}


def order(db, sender, text):
    mine = db.execute("SELECT id, item, status FROM orders WHERE customer = ?", (sender,)).fetchall()
    wanted = json.loads(models.fill([
        {"role": "system", "content": f"What does the customer want to do, and with which of their orders? Use null if it is not clear. Orders: {mine}"},
        {"role": "user", "content": text}], ACTION))
    if wanted["order_id"] not in [id for id, _, _ in mine]:
        raise NeedsPerson("it is not clear which order")
    id, item, status, euros = find(db, wanted["order_id"])
    if wanted["action"] == "information":
        return {"do": "reply", "text": f"Order {id} ({item}) is {status}."}
    plan = {"do": "cancel" if wanted["action"] == "cancel" else "refund", "order": id, "item": item, "euros": euros}
    check(db, plan)
    return plan


def invoice(db, sender, text):
    return {"do": "send to accounting"}


PLAN = {"question": question, "order": order, "invoice": invoice}


def describe(plan):
    """What a person reads before they approve. The facts come from the data, not from the model."""
    if "order" in plan:
        return f"{plan['do']} {plan['order']} ({plan['item']}), {plan['euros']} euros"
    return plan.get("text", plan["do"])


# ACT: the code changes things, one time.


def find(db, id):
    return db.execute("SELECT id, item, status, paid FROM orders WHERE id = ?", (id,)).fetchone()


def check(db, plan):
    status = find(db, plan["order"])[2]
    if status != {"cancel": "processing", "refund": "delivered"}[plan["do"]]:
        raise NeedsPerson(f"cannot {plan['do']} order {plan['order']}: it is {status}")


def act(db, key, plan):
    """The key is the id of the message. If the work stopped after acting, the second time returns the first result."""
    before = db.execute("SELECT result FROM effects WHERE key = ?", (key,)).fetchone()
    if before:
        return before[0]
    if "order" in plan:
        check(db, plan)  # again: the order can change while a person decides
    result = describe(plan)
    with db:  # the change and its key together. With an external service, send it the key
        if "order" in plan:
            status = "cancelled" if plan["do"] == "cancel" else "refunded"
            db.execute("UPDATE orders SET status = ? WHERE id = ?", (status, plan["order"]))
        db.execute("INSERT INTO effects VALUES (?, ?)", (key, result))
    return result
