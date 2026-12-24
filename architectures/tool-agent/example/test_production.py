"""Run: python3 -m unittest"""
import unittest

import production as p

TWO = [({"action": "cancel", "order": "B2002"}, "Cancel B2002"), ({"action": "refund", "order": "B2001"}, "Refund 89 euros")]


class Production(unittest.TestCase):
    def setUp(self):
        self.db, self.pay = p.open_store(), p.Payments()
        self.addCleanup(self.db.close)

    def status(self, job="message-1"):
        return self.db.execute("SELECT status FROM jobs WHERE id = ?", (job,)).fetchone()[0]

    def test_nothing_happens_before_the_yes(self):
        p.plan(self.db, "message-1", TWO)
        p.work(self.db, self.pay)
        self.assertEqual((self.pay.done, self.status()), ({}, "waiting for approval"))

    def test_two_actions_of_one_message_are_both_done_once(self):
        p.plan(self.db, "message-1", TWO)
        for n in (1, 2):
            p.decide(self.db, f"message-1/{n}", True)
        p.work(self.db, self.pay)
        p.work(self.db, self.pay)
        self.assertEqual((len(self.pay.done), self.status()), (2, "done"))

    def test_a_no_cannot_become_a_yes(self):
        p.plan(self.db, "message-1", TWO[:1])
        p.decide(self.db, "message-1/1", False)
        p.decide(self.db, "message-1/1", True)
        p.work(self.db, self.pay)
        self.assertEqual((self.pay.done, self.status()), ({}, "done"))

    def test_an_unknown_result_goes_to_a_person_and_is_not_repeated(self):
        self.pay.silent = 1
        p.plan(self.db, "message-1", TWO[:1])
        p.decide(self.db, "message-1/1", True)
        p.work(self.db, self.pay)
        self.assertEqual(self.status(), "for a person")
        p.work(self.db, self.pay)
        self.assertEqual((len(self.pay.done), self.status()), (1, "done"))

    def test_the_switch_and_the_budget(self):
        p.plan(self.db, "message-1", TWO[:1])
        p.decide(self.db, "message-1/1", True)
        self.db.execute("UPDATE switch SET acting = 0")
        self.assertEqual(p.work(self.db, self.pay), "switched off")
        p.plan(self.db, "message-2", TWO, tokens=p.BUDGET + 1)
        self.assertEqual((self.pay.done, self.status("message-2")), ({}, "for a person"))

    def test_the_switch_stops_the_next_action_of_a_job_that_has_started(self):
        def service(key, request):
            self.db.execute("UPDATE switch SET acting = 0")  # a person turns it off during the first action
            return self.pay(key, request)
        p.plan(self.db, "message-1", TWO)
        for n in (1, 2):
            p.decide(self.db, f"message-1/{n}", True)
        self.assertEqual((p.work(self.db, service), len(self.pay.done)), ("switched off", 1))


if __name__ == "__main__":
    unittest.main()
