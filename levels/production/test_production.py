"""What must hold without a model: python3 -m unittest"""
import unittest

import agent
import alerts
import cost
import gate
import lessons


def rows(which):
    return dict(zip(alerts.BY_ID, map(bool, lessons.recorded("changes")["runs"][which][0])))


class Alerts(unittest.TestCase):
    def test_they_are_the_ones_of_the_lesson(self):
        recorded = lessons.recorded("changes")["cases"]
        self.assertEqual([(a["alert"], a["right"], a["waiting"]) for a in alerts.ALERTS], [(c["alert"], c["right"], c["waiting"]) for c in recorded])
        for alert, case in zip(alerts.ALERTS, recorded):
            self.assertIn(alerts.in_words(alert["errors"]), case["sees"])


class Gate(unittest.TestCase):
    def test_the_total_hides_it(self):
        changed = gate.compare(rows("A"), rows("B"))
        self.assertEqual((len(changed["repaired"]), len(changed["broken"])), (4, 5))
        self.assertEqual((sum(rows("A").values()), sum(rows("C").values())), (16, 16))
        self.assertEqual(gate.stops(rows("A"), rows("C"), never_break=["c01", "c02", "c03"]), [])
        self.assertTrue(gate.stops(rows("A"), rows("C"), most_broken=0))

    def test_a_case_that_nobody_ran_is_an_error(self):
        with self.assertRaises(ValueError):
            gate.stops(rows("A"), rows("B"), never_break=["z99"])
        with self.assertRaises(ValueError):
            gate.compare({"a01": True}, {"a02": True})


class Cost(unittest.TestCase):
    def test_the_sizes_of_the_lesson(self):
        sizes = lessons.recorded("model")["tokens"]
        self.assertEqual(cost.tokens_read(1, sizes["start"], sizes["short"]), 2 * 555 + 94)
        self.assertEqual(cost.tokens_read(4, sizes["start"], sizes["long"]), 5 * 555 + 2477 * 10)


class Agent(unittest.TestCase):
    def attend(self, turns, **options):
        turns = iter(turns)

        def step(talk, tools):
            calls = next(turns)
            return ("", calls, {}) if isinstance(calls, list) else (calls, [], {})
        return agent.attend(alerts.BY_ID["c01"], agent.BASE, step, lambda turn, calls, results: [], "a script", **options)

    def test_the_trace_shows_what_our_program_removed(self):
        def cut(answer):
            del answer["orders_waiting"]
            return answer
        trace = self.attend([[("look", {"system": "payments"})], [("close", {"why": "it stopped"})]], our_program=cut)
        looked = trace["steps"][1]
        self.assertEqual((looked["returned"]["orders_waiting"], "orders_waiting" in looked["given"], trace["end"]), (14, False, "close"))

    def test_a_tool_written_as_text_and_a_model_that_never_ends(self):
        self.assertEqual(self.attend(['close{"why": "it stopped"}'])["end"], "close")
        self.assertEqual(self.attend(["I will close it."] * agent.TURNS)["end"], "nothing")

    def test_the_version_changes_with_each_piece(self):
        numbers = {agent.version("a", "m"), agent.version("b", "m"), agent.version("a", "n"), agent.version("a", "m", unit="ms"), agent.version("a", "m", tools=[])}
        self.assertEqual(len(numbers), 5)


if __name__ == "__main__":
    unittest.main()
