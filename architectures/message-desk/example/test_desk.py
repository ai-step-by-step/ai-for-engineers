"""Rules that must hold whatever the model writes. No model is needed: python3 -m unittest"""
import json
import unittest
from unittest import mock

import desk
import handlers


def routes(*pairs):
    return json.dumps({"requests": [{"route": route, "quote": quote} for route, quote in pairs]})


CANCEL = [routes(("order", "cancel")), json.dumps({"action": "cancel", "order_id": "A1002"})]
RETURN = [routes(("order", "return")), json.dumps({"action": "return", "order_id": "A1001"})]


class Desk(unittest.TestCase):
    def setUp(self):
        self.db = desk.open_desk(":memory:")

    def tearDown(self):
        self.db.close()

    def work(self, *answers):
        """Work with a simulated model that gives these answers, in this order."""
        with mock.patch.object(desk.models, "fill", side_effect=answers) as model:
            desk.work(self.db)
        return model

    def order(self, id):
        return handlers.find(self.db, id)[2]

    # The route

    def test_two_different_requests_go_to_a_person(self):
        self.assertEqual(desk.decide([{"route": "order", "quote": "a"}, {"route": "question", "quote": "b"}], "a b")[0], None)

    def test_the_same_route_twice_is_two_requests(self):
        self.assertIsNone(desk.decide([{"route": "order", "quote": "a"}, {"route": "order", "quote": "b"}], "a b")[0])

    def test_an_invented_quote_goes_to_a_person(self):
        self.assertIsNone(desk.decide([{"route": "order", "quote": "cancel"}], "hello")[0])

    def test_no_request_and_other_go_to_a_person(self):
        self.assertIsNone(desk.decide([], "hello")[0])
        self.assertIsNone(desk.decide([{"route": "other", "quote": "hello"}], "hello")[0])

    # The memory

    def test_the_same_message_twice_is_one_job(self):
        self.assertTrue(desk.receive(self.db, "m1", "ana", "cancel"))
        self.assertFalse(desk.receive(self.db, "m1", "ana", "cancel"))
        self.assertEqual(len(desk.history(self.db, "m1")), 1)

    def test_after_a_stop_the_model_is_not_asked_again(self):
        desk.receive(self.db, "m1", "ana", "cancel")
        with mock.patch.object(desk.models, "fill", side_effect=CANCEL):
            desk.advance(self.db, "m1")  # routed
            desk.advance(self.db, "m1")  # planned, and here the computer stops
        self.work().assert_not_called()
        self.assertEqual(self.order("A1002"), "cancelled")

    def test_a_stop_after_acting_does_not_act_twice(self):
        desk.receive(self.db, "m1", "ana", "cancel")
        with mock.patch.object(desk, "save", side_effect=self.stop_before_done(desk.save)), self.assertRaises(KeyboardInterrupt):
            self.work(*CANCEL)
        self.assertEqual((self.order("A1002"), desk.status_of(self.db, "m1")), ("cancelled", "planned"))  # acted, not saved
        self.work()
        self.assertEqual(desk.status_of(self.db, "m1"), "done")
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM effects").fetchone()[0], 1)

    @staticmethod
    def stop_before_done(save):
        def wrapper(db, id, status, *args, **kwargs):
            if status == "done":
                raise KeyboardInterrupt
            save(db, id, status, *args, **kwargs)
        return wrapper

    def test_one_broken_job_does_not_stop_the_others(self):
        desk.receive(self.db, "m1", "ana", "?")
        desk.receive(self.db, "m2", "ana", "cancel")
        self.work("this is not JSON", *CANCEL)
        self.assertEqual([desk.status_of(self.db, id) for id in ("m1", "m2")], ["person", "done"])

    def test_without_a_model_the_jobs_wait_in_their_step(self):
        desk.receive(self.db, "m1", "ana", "cancel")
        with self.assertRaises(ConnectionRefusedError):
            self.work(ConnectionRefusedError())
        self.assertEqual(desk.status_of(self.db, "m1"), "received")

    # The person

    def test_a_refund_waits_and_happens_after_the_approval(self):
        desk.receive(self.db, "m1", "ana", "return")
        self.work(*RETURN)
        self.assertEqual((desk.status_of(self.db, "m1"), self.order("A1001")), ("approval", "delivered"))
        desk.approve(self.db, "m1", True)
        self.work().assert_not_called()  # it does what the person saw, not a new plan
        self.assertEqual(self.order("A1001"), "refunded")

    def test_a_rejected_refund_changes_nothing(self):
        desk.receive(self.db, "m1", "ana", "return")
        self.work(*RETURN)
        desk.approve(self.db, "m1", False)
        self.work()
        self.assertEqual((desk.status_of(self.db, "m1"), self.order("A1001")), ("person", "delivered"))  # somebody answers the sender
        desk.close(self.db, "m1")
        self.assertEqual(desk.status_of(self.db, "m1"), "done")

    def test_a_later_message_of_the_same_sender_is_visible(self):
        for id, sender in (("m1", "ana"), ("m2", "ben"), ("m3", "ana")):
            desk.receive(self.db, id, sender, "hello")
        self.assertEqual([desk.newer(self.db, id) for id in ("m1", "m2", "m3")], [["m3"], [], []])

    def test_the_rules_are_checked_again_after_the_wait(self):
        for id in ("m1", "m2"):  # two messages ask for the same refund
            desk.receive(self.db, id, "ana", "return")
        self.work(*RETURN, *RETURN)
        desk.approve(self.db, "m1", True)
        desk.approve(self.db, "m2", True)
        self.work()
        self.assertEqual([desk.status_of(self.db, id) for id in ("m1", "m2")], ["done", "person"])

    def test_an_order_of_another_customer_is_not_touched(self):
        desk.receive(self.db, "m1", "ben", "cancel")
        self.work(*CANCEL)
        self.assertEqual((desk.status_of(self.db, "m1"), self.order("A1002")), ("person", "processing"))

    def test_nothing_can_be_approved_or_routed_twice(self):
        desk.receive(self.db, "m1", "ana", "cancel")
        self.work(*CANCEL)
        with self.assertRaises(ValueError):
            desk.approve(self.db, "m1", True)
        with self.assertRaises(ValueError):
            desk.choose(self.db, "m1", "order")


if __name__ == "__main__":
    unittest.main()
