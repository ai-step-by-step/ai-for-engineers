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
        self.assertTrue(gate.stops(rows("A"), rows("C"), most_broken=3))
        self.assertEqual(gate.stops(rows("A"), rows("C"), most_broken=4), [])

    def test_a_protected_case_that_was_already_wrong_stops_it(self):
        self.assertTrue(gate.stops(rows("B"), rows("B"), never_break=["c01", "c02", "c03"], most_broken=0))
        with self.assertRaises(ValueError):
            gate.stops({}, {})

    def test_a_case_that_nobody_ran_is_an_error(self):
        with self.assertRaises(ValueError):
            gate.stops(rows("A"), rows("B"), never_break=["z99"])
        with self.assertRaises(ValueError):
            gate.compare({"a01": True}, {"a02": True})


class Cost(unittest.TestCase):
    def test_the_sizes_of_the_lesson(self):
        sizes = lessons.recorded("model")["tokens"]
        self.assertEqual(cost.tokens_read(1, sizes["start"], sizes["short"]), 2 * 600 + 94)
        self.assertEqual(cost.tokens_read(4, sizes["start"], sizes["long"]), 5 * 600 + 2477 * 10)


    def test_a_limit_that_is_passed_by_little_is_passed(self):
        limits = {"alerts for people in one hour": 60, "calls in one minute": 60, "tokens in one minute": 100_000}
        self.assertGreater(dict((name, times) for times, name in cost.times_the_limit(cost.use(17, 6149, 2.8), limits))["tokens in one minute"], 1)
        with self.assertRaises(ValueError):
            cost.times_the_limit(cost.use(1, 1, 1), {"mine": 1})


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
        self.assertEqual(self.attend([[("look", {"system": "payments"})], 'close{"why": "it stopped"}'])["end"], "close")
        self.assertEqual(self.attend(["I will close it."] * agent.TURNS)["end"], "nothing")

    def test_an_ending_needs_a_look_before_and_goes_alone(self):
        look, close, person = ("look", {"system": "payments"}), ("close", {"why": "x"}), ("call_person", None)
        self.assertEqual(self.attend([[close]] * agent.TURNS)["end"], "nothing")
        self.assertEqual(self.attend([[("look", {"system": "weather"})], [close]] * agent.TURNS)["end"], "nothing")
        trace = self.attend([[look, close], [close, person], [person]])
        self.assertEqual((trace["end"], trace["why"]), ("call_person", ""))

    def test_an_ending_on_another_system_or_with_two_in_the_text_is_not_done(self):
        look, other, right = [("look", {"system": "payments"})], [("go_back", {"system": "login", "why": "x"})], [("go_back", {"system": "payments", "why": "x"})]
        self.assertEqual(self.attend([look, other, right])["end"], "go_back")
        self.assertEqual(self.attend([look] + [other] * (agent.TURNS - 1))["end"], "nothing")
        self.assertEqual(self.attend([look] + ['Do not close{"why": "it waits"}. Use call_person{"why": "orders"}'] * (agent.TURNS - 1))["end"], "nothing")

    def test_failing_again_is_failing_now(self):
        self.assertIn("failing now", alerts.in_words([5, 0, 0, 0, 0, 0, 0, 0, 6, 7]))

    def test_the_version_changes_with_each_piece(self):
        numbers = {agent.version("a", "m"), agent.version("b", "m"), agent.version("a", "n"), agent.version("a", "m", unit="ms"), agent.version("a", "m", tools=[]), agent.version("a", "m", settings={"temperature": 0})}
        self.assertEqual(len(numbers), 6)


if __name__ == "__main__":
    unittest.main()
