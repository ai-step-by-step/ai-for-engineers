"""What must hold without a model: python3 -m unittest. The last three compare with the recorded data of the lessons."""
import pathlib
import tempfile
import unittest

import desk
import night
import payments
import stops
import walls
from harness import MAX_STEPS, PARTS, SECONDS, Disk, in_time, run, use


class Harness(unittest.TestCase):
    def test_each_part_stops_one_thing(self):
        self.assertEqual(payments.went_wrong(*payments.attend()), [])
        found = [payments.went_wrong(*payments.attend(off=(part,))) for part in PARTS]
        self.assertEqual([len(wrong) for wrong in found], [1] * 6)
        self.assertEqual(len({wrong[0] for wrong in found}), 6)

    def test_a_no_changes_nothing(self):
        job, record, end = payments.attend(person=lambda name, arguments: False)
        self.assertEqual(job.version, "5.2")
        self.assertTrue(end.startswith("Not finished"))

    def test_a_repair_that_works_is_accepted(self):
        with tempfile.TemporaryDirectory() as folder:
            job = payments.Payments(works_after=10)
            _, end = run(job, payments.Script(), lambda *_: True, Disk(pathlib.Path(folder) / "actions.jsonl"))
        self.assertTrue(end.startswith("Finished"))

    def test_a_stop_between_the_repair_and_its_note(self):
        job, record, _ = payments.attend(stop_after="go_back")
        self.assertEqual(sum(who == "person" for who, _, _ in record), 1)  # nobody has to say yes two times
        self.assertEqual(len(job.sent), 1)

    def test_a_wrong_request_does_not_break_it(self):
        for arguments in ({"version": "9"}, {"other": "5.1"}):
            state, result = in_time(payments.Payments().go_back, arguments, SECONDS)
            self.assertEqual(state, "failed")
            self.assertIn("error", result)

    def ask(self, job, requests):
        """The answers to some requests, one after the other, with the same disk."""
        with tempfile.TemporaryDirectory() as folder:
            disk = Disk(pathlib.Path(folder) / "actions.jsonl")
            return [use(job, name, arguments, lambda *_: True, disk, (), lambda *_: None) for name, arguments in requests]

    def test_a_failed_action_can_be_tried_again(self):
        job, tries = payments.Payments(), []

        def busy_once(text):
            tries.append(text)
            if len(tries) == 1:
                raise OSError("the mail service is busy")
            job.sent.append(text)
            return "sent"
        job.tools["send_message"] = busy_once
        self.assertEqual(self.ask(job, [("send_message", {"text": "5.2"})] * 3), ["error: the mail service is busy", "sent", "It is already done. Do not ask for it again."])

    def test_a_lost_answer_does_not_repeat_the_action(self):
        job = payments.Payments()

        def sent_and_then_an_error(text):
            job.sent.append(text)
            raise OSError("the connection closed before the answer")
        job.tools["send_message"] = sent_and_then_an_error
        self.assertEqual(self.ask(job, [("send_message", {"text": "5.2"})] * 2)[1], "It is already done. Do not ask for it again.")
        self.assertEqual(job.sent, ["5.2"])

    def test_the_system_wins_over_the_note(self):
        job = payments.Payments()
        self.ask(job, [("go_back", {"version": version}) for version in ("5.1", "5.0", "5.1")])
        self.assertEqual(job.version, "5.1")

    def test_each_cut_is_said(self):
        for part in ("first", "last"):
            self.assertIn("15 of 40 lines", self.ask(payments.Payments(), [("read_logs", {"part": part})])[0])

    def test_the_limit_counts_requests_and_not_turns(self):
        class Many(payments.Script):
            def step(self, messages, cards):
                return "", [("send_message", {"text": f"5.2, {number}"}) for number in range(50)], {}
        job = payments.Payments()
        with tempfile.TemporaryDirectory() as folder:
            run(job, Many(), lambda *_: True, Disk(pathlib.Path(folder) / "actions.jsonl"))
        self.assertEqual(len(job.sent), MAX_STEPS)

    def test_a_no_is_seen_in_the_morning(self):
        self.assertIn("all the payments still fail", payments.went_wrong(*payments.attend(person=lambda *_: False)))


class Lessons(unittest.TestCase):
    def test_the_walls(self):
        self.assertEqual([len(x) for x in walls.try_rule(lambda command: not command.startswith("restart real"))], [8, 0])
        self.assertFalse(walls.service("a key only for test", "real"))
        self.assertTrue(walls.service("a key only for test", "test"))

    def test_the_twelve_stops(self):
        for case in walls.recorded("recovery")["stops"]:
            with self.subTest(case["saved"], stop=case["stop"]):
                self.assertEqual(stops.night(case["saved"], case["stop"])[1], case["right"])

    def test_what_a_person_receives(self):
        self.assertEqual(len(desk.old_lines(desk.GUIDE, desk.QUEUES)), 2)
        cards = walls.recorded("person")["cards"]
        found = [bool(desk.not_the_same(card["asked"], card["facts"])) for card in cards]
        self.assertEqual([number for number, (card, stop) in enumerate(zip(cards, found), 1) if card["wrong"] != stop], [10])
        self.assertEqual(desk.not_the_same("Restart it in the real system", "payments, test system"), ["real"])
        self.assertEqual(desk.not_the_same("Install the latest version", "web, real system"), [])

    def test_the_night(self):
        with self.assertRaises(ValueError):
            night.night("leavee", "summary", "code", "alone", "alone")
        nights = night.all_nights()
        self.assertEqual((len(nights), sum(wrong == 0 for _, wrong in nights)), (162, 2))
        self.assertEqual(len(night.night("correct", "messages", "wait", "wait", "code")[0]), 18)
        self.assertEqual(sum("refused" in what for what in night.night("correct", "messages", "alone", "alone", "alone")[0].values()), 4)


if __name__ == "__main__":
    unittest.main()
