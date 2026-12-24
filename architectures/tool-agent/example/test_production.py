"""Run: python3 -m unittest"""
import os
import tempfile
import unittest

import production as p

TWO = [{"action": "cancel", "order": "B2002"}, {"action": "refund", "order": "B2001", "euros": 89}]


class Production(unittest.TestCase):
    def setUp(self):
        self.db, self.pay, self.clock = p.open_store(), p.Payments(), 1000.0
        self.addCleanup(lambda: self.db.close())

    def approved(self, job="message-1", requests=TWO):
        p.receive(self.db, job, "the message")
        p.propose(self.db, job, requests, "asked")
        for n in range(1, len(requests) + 1):
            p.decide(self.db, f"{job}/{n}", True)

    def work(self, service=None, check=lambda request: None, later=0):
        self.clock += later
        return p.work(self.db, service or self.pay, check, now=lambda: self.clock)

    def status(self, key="message-1/1"):
        return self.db.execute("SELECT status FROM actions WHERE key = ?", (key,)).fetchone()[0]

    def test_nothing_happens_before_the_yes(self):
        p.receive(self.db, "message-1", "...")
        p.propose(self.db, "message-1", TWO, "asked")
        self.work()
        self.assertEqual((self.pay.calls, p.state(self.db, "message-1")), (0, "waiting for approval"))

    def test_two_actions_of_one_message_are_both_done_once(self):
        self.approved()
        self.work()
        self.work(later=999)
        self.assertEqual((self.pay.calls, len(self.pay.done), p.state(self.db, "message-1")), (2, 2, "done"))

    def test_the_same_message_twice_is_one_job(self):
        self.assertEqual([p.receive(self.db, "message-1", "..."), p.receive(self.db, "message-1", "...")], [True, False])

    def test_a_no_cannot_become_a_yes(self):
        p.receive(self.db, "message-1", "...")
        p.propose(self.db, "message-1", TWO[:1], "asked")
        p.decide(self.db, "message-1/1", False)
        p.decide(self.db, "message-1/1", True)
        self.work()
        self.assertEqual((self.pay.calls, self.status()), (0, "rejected"))

    def test_the_rules_are_checked_after_the_yes(self):
        self.approved()
        def check(request):
            if request["action"] == "refund":
                raise p.Refused("it was refunded this morning")
        self.work(check=check)
        self.assertEqual((list(self.pay.done), self.status("message-1/2")), (["message-1/1"], "refused"))
        self.assertEqual(p.for_a_person(self.db)[0]["message"], "the message")

    def test_no_answer_is_asked_again_later_with_the_same_key(self):
        self.pay.silent = 1
        self.approved(requests=TWO[:1])
        self.work()
        self.work()  # too soon
        self.assertEqual((self.pay.calls, self.status()), (1, "sent"))
        self.work(later=p.AGAIN + 1)
        self.assertEqual((self.pay.calls, len(self.pay.done), self.status()), (2, 1, "done"))

    def test_after_some_tries_a_person_closes_it_and_nobody_sends_it_again(self):
        self.pay.silent = 99
        self.approved(requests=TWO[:1])
        for _ in range(9):
            self.work(later=p.AGAIN + 1)
        self.assertEqual((self.pay.calls, self.status()), (p.TRIES, "unknown"))
        p.close(self.db, "message-1/1", "it was done, I called them")
        self.work(later=p.AGAIN + 1)
        self.assertEqual((self.pay.calls, self.status(), p.state(self.db, "message-1")), (p.TRIES, "closed", "done"))

    def test_an_old_key_is_not_used_again(self):
        self.pay.silent = 1
        self.approved(requests=TWO[:1])
        self.work()
        self.work(later=p.KEY_LIFE + 1)
        self.assertEqual((self.pay.calls, self.status()), (1, "unknown"))

    def test_a_failure_of_one_job_does_not_stop_the_others(self):
        def service(key, request):
            if key.startswith("message-1"):
                raise ConnectionError
            self.pay(key, request)
        self.approved()
        self.approved("message-2")
        self.work(service)
        self.assertEqual(list(self.pay.done), ["message-2/1", "message-2/2"])

    def test_a_definite_no_of_the_service_goes_to_a_person(self):
        def service(key, request):
            raise p.Refused("the card has expired")
        self.approved(requests=TWO[:1])
        self.work(service)
        self.assertEqual((self.status(), p.state(self.db, "message-1")), ("refused", "for a person"))

    def test_a_second_worker_during_the_call_does_not_send_it(self):
        def service(key, request):
            self.pay(key, request)
            self.work()  # another copy starts now
        self.approved()
        self.work(service)
        self.assertEqual((self.pay.calls, self.status("message-1/1"), self.status("message-1/2")), (2, "done", "done"))

    def test_a_stop_in_the_middle_and_another_process_continues(self):
        path = os.path.join(tempfile.mkdtemp(), "store.db")
        self.db.close()
        self.db = p.open_store(path)
        self.approved(requests=TWO[:1])
        def service(key, request):
            self.pay(key, request)
            raise SystemExit  # the computer stops: done, and nobody wrote it
        with self.assertRaises(SystemExit):
            self.work(service)
        self.db.close()
        self.db = p.open_store(path)
        self.work(later=p.AGAIN + 1)
        self.assertEqual((len(self.pay.done), self.status()), (1, "done"))

    def test_the_switch_stops_the_next_action_of_a_job_that_has_started(self):
        def service(key, request):
            self.db.execute("UPDATE switch SET acting = 0")  # a person turns it off during the first action
            self.pay(key, request)
        self.approved()
        self.assertEqual((self.work(service), self.pay.calls), ("switched off", 1))

    def test_a_message_lost_before_the_plan_reaches_a_person(self):
        p.receive(self.db, "message-1", "Cancel the apron", now=lambda: 0)  # and the computer stops here
        self.assertEqual([p.state(self.db, "message-1", now=lambda: t) for t in (1, p.LOST + 1)], ["working", "for a person"])
        self.assertEqual(p.for_a_person(self.db, now=lambda: p.LOST + 1)[0]["message"], "Cancel the apron")

    def test_the_budget_counts_each_call(self):
        p.receive(self.db, "message-1", "...")
        half = p.BUDGET // 2
        self.assertEqual([p.spend(self.db, "message-1", n) for n in (half, half, 1)], [True, True, False])
        self.assertEqual(p.state(self.db, "message-1"), "for a person")


if __name__ == "__main__":
    unittest.main()
