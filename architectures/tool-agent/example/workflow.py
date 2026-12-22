"""The same job as a workflow: the model only classifies the message, and the code does the rest.

python3 workflow.py    runs the tasks of the agent with this workflow
"""
import json
import time

import agent
import evaluate
import models
import tools

SYSTEM = """Classify the message of a customer of an online store.
- refund: wants to return an item, or wants the money back.
- cancel: wants to stop an order.
- status: asks something about one order, such as where it is or what it cost.
- policy: asks about a rule of the store, or if something is possible, without asking to do it now.
- other: anything else, or more than one request.
Choose the order that the message is about, or "none"."""


def run(message, store):
    start = time.time()
    orders = tools.list_orders(store)
    schema = {"type": "object", "required": ["request", "order_id", "topic"], "properties": {
        "request": {"enum": ["cancel", "refund", "status", "policy", "other"]},
        "order_id": {"enum": [order["id"] for order in orders] + ["none"]},
        "topic": {"enum": list(tools.POLICIES) + ["none"]},
    }}
    choice = models.fill(SYSTEM, f"Orders: {json.dumps(orders)}\n\nMessage: {message}", schema)
    order = {"order_id": choice["order_id"]}
    steps = []

    def use(name, arguments):
        result = tools.run(store, name, arguments)
        steps.append({"tool": name, "arguments": arguments, **result})
        return result

    if choice["request"] == "policy" and choice["topic"] != "none":
        answer = use("read_policy", {"topic": choice["topic"]})["result"]
    elif choice["request"] in ("cancel", "refund", "status") and choice["order_id"] != "none":
        name = {"cancel": "cancel_order", "refund": "refund_order", "status": "get_order"}[choice["request"]]
        result = use(name, order)
        if "error" in result:
            answer = result["error"] + "."
        elif choice["request"] == "status":
            found = result["result"]
            answer = f"{found['item']} ({found['id']}): {found['status']}. You paid {found['paid']}."
            if found["delivered"]:
                answer += f" It was delivered {found['days_since_delivery']} days ago. {tools.POLICIES['returns']}"
        else:
            answer = f"{result['result']}: order {choice['order_id']}."
    else:
        answer = "I can help with one order at a time. A person will continue with your request."
    return {"steps": steps, "answer": answer, "done": store.done, "seconds": time.time() - start}


if __name__ == "__main__":
    evaluate.measure(json.loads((agent.HERE / "tasks.json").read_text()), runner=run)
