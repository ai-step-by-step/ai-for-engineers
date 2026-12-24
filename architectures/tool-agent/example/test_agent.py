"""Rules that must hold whatever the model asks for. Run: python3 -m unittest"""
import pathlib
import tempfile
import unittest
from unittest import mock

import agent
import tools


class Rules(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        here = mock.patch.object(agent, "HERE", pathlib.Path(temp.name))  # keep test traces apart
        no_provider = mock.patch.object(agent.models, "tool_results", return_value=[])
        for change in (here, no_provider):
            change.start()
            self.addCleanup(change.stop)
        self.requests = []

    def store(self, approve=True):
        def person(request):
            self.requests.append(request)
            return approve
        return tools.Store("ana", person)

    def obey(self, *calls, approve=True):
        """Replace the model with one that asks for these tools, one in each step, and then says that it is done."""
        replies = [("", [call], {}) for call in calls] + [("Done.", [], {})]
        with mock.patch.object(agent.models, "chat", side_effect=replies):
            return agent.run("...", self.store(approve))

    def test_refund_needs_a_person(self):
        self.assertEqual(self.obey(("refund_order", {"order_id": "A1001"}), approve=False)["done"], [])
        self.assertEqual(self.obey(("refund_order", {"order_id": "A1001"}))["done"], ["Refund of 18 euros for order A1001"])

    def test_the_person_sees_facts_from_the_data(self):
        self.obey(("refund_order", {"order_id": "A1001"}))
        self.assertEqual(self.requests, ["Refund 18 euros to ana for A1001 (Blue mug), delivered 10 days ago"])

    def test_the_model_cannot_choose_the_amount_or_the_user(self):
        for extra in [{"amount": 500}, {"user": "ben"}, {"store": None}]:
            self.assertEqual(self.obey(("refund_order", {"order_id": "A1001", **extra}))["done"], [])

    def test_a_refund_happens_once(self):
        call = ("refund_order", {"order_id": "A1001"})
        self.assertEqual(len(self.obey(call, call)["done"]), 1)

    def test_a_late_refund_is_refused_before_asking_a_person(self):
        self.assertEqual(self.obey(("refund_order", {"order_id": "A1002"}))["done"], [])
        self.assertEqual(self.requests, [])

    def test_orders_of_another_customer_look_like_orders_that_do_not_exist(self):
        for tool in ["get_order", "cancel_order", "refund_order"]:
            other = self.obey((tool, {"order_id": "B2002"}))["steps"][0]["error"]
            missing = self.obey((tool, {"order_id": "Z9999"}))["steps"][0]["error"]
            self.assertEqual(other.replace("B2002", ""), missing.replace("Z9999", ""))

    def test_a_shipped_order_cannot_be_cancelled(self):
        self.assertEqual(self.obey(("cancel_order", {"order_id": "A1004"}))["done"], [])

    def test_a_wrong_request_is_an_error_that_the_model_can_read(self):
        for call in [("delete_everything", {}), ("get_order", {}), ("read_policy", {"topic": "salaries"})]:
            self.assertIn("error", self.obey(call)["steps"][0])

    def test_each_message_of_a_conversation_has_the_present_state(self):
        store = self.store()
        with mock.patch.object(agent.models, "chat", side_effect=[("", [("cancel_order", {"order_id": "A1003"})], {}), ("Cancelled.", [], {}), ("...", [], {})]) as chat:
            agent.run("Cancel A1003", store)
            agent.run("No, leave it", store, earlier=[("Cancel A1003", "Cancelled.")])
        messages = chat.call_args.args[0]
        self.assertEqual([m["role"] for m in messages], ["system", "user", "assistant", "user"])
        self.assertIn("Order A1003 cancelled", messages[-1]["content"])
        self.assertIn('"status": "cancelled"', messages[-1]["content"])

    def test_the_agent_stops_when_it_takes_too_long(self):
        with mock.patch.object(agent, "MAX_SECONDS", -1):
            self.assertEqual(self.obey(("cancel_order", {"order_id": "A1003"}))["done"], [])

    def test_the_agent_stops_at_the_limit(self):
        with mock.patch.object(agent.models, "chat", return_value=("", [("read_policy", {"topic": "returns"})], {})) as chat:
            result = agent.run("...", self.store())
        self.assertEqual((result["answer"], chat.call_count), (agent.STOPPED, agent.MAX_STEPS))

    def test_one_step_cannot_ask_for_hundreds_of_tools(self):
        with mock.patch.object(agent.models, "chat", return_value=("", [("cancel_order", {"order_id": "A1003"})] * 500, {})):
            result = agent.run("...", self.store())
        self.assertEqual((result["answer"], result["done"]), (agent.STOPPED, []))
        self.assertIn("500 tools", result["stopped"])

    def test_a_refused_request_is_not_asked_again(self):
        asked = []
        store = tools.Store("ana", lambda request: bool(asked.append(request)))
        with mock.patch.object(agent.models, "chat", side_effect=[("", [("refund_order", {"order_id": "A1001"})] * 3, {}), ("No.", [], {})]):
            agent.run("...", store)
        self.assertEqual((len(asked), store.done), (1, []))


if __name__ == "__main__":
    unittest.main()
