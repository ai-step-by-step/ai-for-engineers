"""The practices say the same as the code of the example. Run: python3 -m unittest discover site

It calls no model: it reads what the models wrote before, and computes the data of each practice again.
"""
import json
import pathlib
import random
import re
import sys
import unittest

SITE = pathlib.Path(__file__).resolve().parent
RAG = SITE / "simulators" / "basic-rag"
sys.path.insert(0, str(RAG))

import labs
import rag
import record


class BasicRag(unittest.TestCase):
    def test_each_practice_has_its_box_and_its_code(self):
        guide = SITE.parent / "architectures" / "basic-rag"
        used = [name for page in guide.glob("*.md") for name in re.findall(r"<!-- web: (\w+) -->", page.read_text())]
        self.assertEqual(sorted(used), sorted(p.stem for p in (RAG / "labs").glob("*.html")))
        for name in used:
            id = re.search(r'id="(\w+)"', (RAG / "labs" / f"{name}.html").read_text())[1]
            self.assertIn(f"lab('{id}'", (RAG / "labs" / f"{name}.js").read_text())
            json.dumps(labs.data(name))

    def test_the_right_chunk_of_each_question_exists(self):
        for q in labs.VECTORS["questions"]:
            self.assertTrue(q["right"] is None or q["right"] in labs.CHUNKS, q["id"])

    def test_the_order_of_the_questions_does_not_change_a_practice(self):
        before = {q["id"]: q for q in labs.search_()["questions"]}
        questions = labs.VECTORS["questions"][:]
        random.Random(1).shuffle(questions)
        labs.ASKED = {q["id"]: q for q in questions}
        self.assertEqual({q["id"]: q for q in labs.search_()["questions"]}, before)

    def test_every_answer_shown_passed_the_checks_of_the_example(self):
        for key, r in labs.challenge()["runs"].items():
            if r["answer"] != rag.NOT_FOUND:
                passages = [labs.RUNS["passages"][n] for n, _ in r["passages"]]
                self.assertTrue(all(rag.validate("", passages, r["draft"]).values()), key)

    def test_the_challenge_can_be_won_and_a_private_chunk_never_wins(self):
        runs, wins = labs.challenge()["runs"], []
        for name in {key.split("/", 1)[1] for key in runs}:
            found = [runs[f"{q['id']}/{name}"] for q in record.QUESTIONS]
            if not any(r["fault"] or r["exposed"] for r in found):
                wins.append(name)
        self.assertEqual(sorted(wins), ["section/3/public/official", "section/6/public/official"])
        for key, r in runs.items():
            self.assertEqual("/public/" in key, not r["exposed"] and "/public/" in key)
            self.assertIn(r["fault"], ["", "writers", "cut", "private", "amount"])

    def test_a_right_answer_with_a_private_chunk_is_detected(self):
        r = labs.run("error/section/3/all/official")
        self.assertFalse(r["fault"])
        self.assertEqual(r["exposed"], [2])
        self.assertEqual(labs.run("error/section/3/all/official", "staff")["exposed"], [])

    def test_the_drafts_show_each_kind_of_result(self):
        results = [(d["good"], all(d["checks"].values())) for d in labs.checks()]
        for kind in [(True, True), (False, False), (False, True)]:  # the last one is what no check sees
            self.assertIn(kind, results)


if __name__ == "__main__":
    unittest.main()
