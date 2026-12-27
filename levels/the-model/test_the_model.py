"""What must hold with any model, and the numbers of the lessons: python3 -m unittest. It needs no model."""
import unittest

import bank
import gate
import lessons


class Gate(unittest.TestCase):
    REPORT = "14:05 login: new version installed\n14:06 login: error, users cannot sign in"

    def form(self, action="go back", line="14:06 login: error, users cannot sign in", system="login"):
        return f'```json\n{{"system": "{system}", "action": "{action}", "line": "{line}"}}\n```'

    def test_each_check_stops_what_it_must(self):
        self.assertIsNone(gate.why_not(self.form(), self.REPORT))
        for answer, reason in (("It is the login.", "not JSON"), ("[1]", "not JSON"), ('{"system": "login"}', "other names"), (self.form(system="other"), "system is not"), (self.form(action="wait"), "action is not"), (self.form(line="all is normal"), "line is not")):
            self.assertIn(reason, gate.why_not(answer, self.REPORT))

    def test_the_line_without_its_hour(self):
        answer = self.form(line="login: error, users cannot sign in")
        self.assertIsNotNone(gate.why_not(answer, self.REPORT))
        self.assertIsNone(gate.why_not(answer, self.REPORT, exact=False))

    def test_the_rule_of_the_new_version(self):
        self.assertIsNone(gate.broken_rule(self.form(), self.REPORT))
        self.assertIsNotNone(gate.broken_rule(self.form(), "11:20 payments: a customer was charged two times"))
        self.assertIsNone(gate.broken_rule("not a form", self.REPORT))

    def test_the_day_and_the_hour(self):
        logs = lessons.recorded("why-it-invents")["logs"]
        self.assertEqual([gate.other_day(logs[k], lessons.ALERT_DAY) for k in ("nothing", "today", "yesterday")], [True, False, True])


class Numbers(unittest.TestCase):
    """The numbers of the lessons and of the notebook."""

    def count(self, way, exact=True):
        data = lessons.recorded("formats")
        rows = [(gate.why_not(a, r, exact) is None, (gate.read(a)["system"], gate.read(a)["action"]) == tuple(w)) for a, r, w in zip(data["answers"][way], data["reports"], data["wanted"])]
        return sum(p for p, _ in rows), sum(g for _, g in rows), sum(p and g for p, g in rows)

    def test_the_forms(self):
        self.assertEqual(self.count("fields"), (6, 2, 1))
        self.assertEqual(self.count("actions"), (4, 7, 2))
        self.assertEqual(self.count("actions", exact=False), (11, 7, 6))

    def test_the_bank_ends_as_the_real_runs_of_the_lesson(self):
        for run in lessons.recorded("failures")["payment"]:
            _, end, paid = bank.pay(run["fault"], run["way"])
            self.assertEqual((paid, end), (run["charged"], run["end"]), (run["fault"], run["way"]))

    def test_the_hotel(self):
        data = lessons.recorded("challenge")
        both = lambda v: (data["marks"][v].count("0"), sum(m == "0" and gate.wrong_hour(r) for m, r in zip(data["marks"][v], data["says"][v])))
        self.assertEqual((both("first version"), both("hour first, example")), ((6, 6), (2, 1)))

    def test_the_window(self):
        data = lessons.recorded("context")
        there = lambda start: data["lines"]["clear"] in lessons.day(data["day"], start)
        self.assertEqual([there(s) for s in ("14:20", "14:10", "00:00")], [False, True, True])
        self.assertEqual(data["ways"]["00:00"]["marks"].count("o"), 9)


if __name__ == "__main__":
    unittest.main()
