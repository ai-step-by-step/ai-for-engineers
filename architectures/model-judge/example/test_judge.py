"""Rules that must hold whatever the model writes. No model is needed: python3 -m unittest"""
import contextlib
import io
import json
import pathlib
import tempfile
import unittest
from unittest import mock

import evaluate
import judge
import order

CASE = {"id": "x", "question": "q", "passage": "p", "answer": "a", "good": True, "kind": "k"}


def quiet(run, *args):
    with contextlib.redirect_stdout(io.StringIO()) as text:
        return run(*args), text.getvalue()


def verdict(**failed):
    return json.dumps({name: {"reason": f"about {name}", "ok": failed.get(name, True)} for name in judge.QUESTIONS})


class Judge(unittest.TestCase):
    def review(self, answer):
        with mock.patch.object(judge.models, "fill", return_value=answer):
            return judge.review(CASE)

    def test_a_good_answer_passes_every_question(self):
        self.assertEqual(self.review(verdict()), (True, ""))

    def test_one_failed_question_is_enough_and_gives_its_reason(self):
        for name in judge.QUESTIONS:
            self.assertEqual(self.review(verdict(**{name: False})), (False, f"{name}: about {name}"))

    def test_the_reason_is_asked_before_the_verdict(self):
        for question in judge.CRITERIA["properties"].values():
            self.assertEqual(question["required"], ["reason", "ok"])

    def test_the_judge_never_sees_what_the_person_said(self):
        self.assertNotIn("good", judge.show(CASE))
        self.assertNotIn(CASE["kind"] + "\n", judge.show(CASE))

    def test_missed_and_false_alarm_are_different(self):
        self.assertEqual(evaluate.outcome(False, True), "MISSED")
        self.assertEqual(evaluate.outcome(True, False), "false alarm")

    def test_a_judge_that_accepts_everything_finds_nothing(self):
        _, text = quiet(evaluate.summary, [(True, True), (False, True)])
        self.assertIn("bad answers found: 0 of 1", text)

    def test_after_a_stop_it_continues_with_the_answers_that_are_missing(self):
        cases = [CASE, {**CASE, "id": "y"}]
        with tempfile.TemporaryDirectory() as folder:
            save = pathlib.Path(folder) / "results.jsonl"
            with self.assertRaises(OSError):  # the model stops in the second answer
                quiet(evaluate.measure, cases, mock.Mock(side_effect=[(True, ""), OSError()]), save)
            run = mock.Mock(return_value=(False, "answers: no"))
            results, _ = quiet(evaluate.measure, cases, run, save)
            self.assertEqual((results, run.call_count), ([(True, True), (True, False)], 1))
            self.assertEqual(len(save.read_text().splitlines()), 2)

    def test_a_judge_that_always_says_first_changes_with_the_order(self):
        cases = [CASE, {**CASE, "id": "y", "good": False}]
        with mock.patch.object(judge, "prefer", return_value="first"):
            _, text = quiet(order.compare, cases)
        self.assertIn("0 of 1 right in both orders, 1 change", text)


if __name__ == "__main__":
    unittest.main()
