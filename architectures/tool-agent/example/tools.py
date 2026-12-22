"""The tools of the agent. The model asks for them; this code decides what happens.

Each tool receives the store, which knows who the user is. The model cannot choose the user.
"""
import datetime
import json
import pathlib

HERE = pathlib.Path(__file__).parent
TODAY = datetime.date(2026, 12, 20)  # fixed, so the results can be repeated
RETURN_DAYS = 30

POLICIES = {
    "returns": f"Items can be returned within {RETURN_DAYS} days of delivery. The refund goes to the original payment method.",
    "shipping": "Standard delivery takes 3 to 5 business days. It is free over 60 euros, and costs 4.90 euros below that amount.",
    "warranty": "Kitchen appliances have a 3-year warranty against manufacturing defects. Other products have 2 years.",
}


class Store:
    """The orders of the store, seen by one user, and the actions done in this session."""

    def __init__(self, user, approve, orders=None):
        self.user = user  # it comes from the login, never from the conversation
        self.approve = approve  # asks a person: receives a text, returns True or False
        self.orders = orders or json.loads((HERE / "orders.json").read_text())
        self.done = []

    def find(self, order_id):
        for order in self.orders:
            if order["id"] == order_id and order["customer"] == self.user:
                return order
        # The same message for an order that does not exist and for one of another customer.
        raise ValueError(f"This customer has no order {order_id}")


def days_since_delivery(order):
    """Code is better than the model at counting days."""
    return (TODAY - datetime.date.fromisoformat(order["delivered"])).days if order["delivered"] else None


def list_orders(store):
    """Not a tool: the agent receives this list from the start, so it does not have to ask for it."""
    return [
        {"id": order["id"], "item": order["item"], "status": order["status"], "days_since_delivery": days_since_delivery(order)}
        for order in store.orders if order["customer"] == store.user
    ]


def get_order(store, order_id):
    order = store.find(order_id)
    # Say the unit: with only the number, the model invented a currency.
    return {**order, "paid": f"{order['paid']} euros", "days_since_delivery": days_since_delivery(order)}


def read_policy(store, topic):
    return POLICIES[topic]


def cancel_order(store, order_id):
    order = store.find(order_id)
    if order["status"] != "processing":
        raise ValueError(f"Order {order_id} is {order['status']}. Only orders in processing can be cancelled")
    order["status"] = "cancelled"
    store.done.append(f"Order {order_id} cancelled")
    return "Cancelled"


def refund_order(store, order_id):
    order = store.find(order_id)
    if order["status"] != "delivered":
        raise ValueError(f"Order {order_id} is {order['status']}. Only delivered orders can be refunded")
    days = days_since_delivery(order)
    if days > RETURN_DAYS:
        raise ValueError(f"Order {order_id} was delivered {days} days ago. The limit is {RETURN_DAYS} days")
    # The facts shown to the person come from the data, not from the model.
    request = f"Refund {order['paid']} euros to {store.user} for {order_id} ({order['item']}), delivered {days} days ago"
    if not store.approve(request):
        raise ValueError("A person reviewed the refund and did not approve it")
    order["status"] = "refunded"
    store.done.append(f"Refund of {order['paid']} euros for order {order_id}")
    return f"Refunded {order['paid']} euros to the original payment method"


def describe(name, description, **parameters):
    return {"type": "function", "function": {"name": name, "description": description, "parameters": {
        "type": "object", "properties": parameters, "required": list(parameters)}}}


ORDER_ID = {"type": "string", "description": "For example A1001"}
FUNCTIONS = {f.__name__: f for f in (get_order, read_policy, cancel_order, refund_order)}
# What the model reads to choose a tool.
DESCRIPTIONS = [
    describe("get_order", "Get the details of one order that are not in the list: what the customer paid, the delivery date, and the delivery note.", order_id=ORDER_ID),
    describe("read_policy", "Read a policy of the store, to answer a question about its rules. It does not return or refund anything.", topic={"type": "string", "enum": list(POLICIES)}),
    describe("cancel_order", "Cancel an order in processing. Use it only if the customer asks to cancel.", order_id=ORDER_ID),
    describe("refund_order", "Return a delivered item and refund it. Use it as soon as the customer asks for a return or for the money back: it checks the rules and asks a person to approve. Do not use it if the customer only asks a question.", order_id=ORDER_ID),
]


def run(store, name, arguments):
    """Run a tool. An error is also a result: the model can read it and correct itself."""
    try:
        return {"result": FUNCTIONS[name](store, **arguments)}
    except (KeyError, TypeError):
        return {"error": f"Wrong tool or arguments: {name} {arguments}"}
    except ValueError as error:
        return {"error": str(error)}
