"""What must hold in the example. No model runs here. Run: python3 -m unittest"""
import json
import pathlib
import unittest

import search

HERE = pathlib.Path(__file__).parent


class Search(unittest.TestCase):
    def test_a_part_number_is_found_by_words_in_any_case(self):
        for question in ("Price of an SC-5020, please", "fs-0503"):
            right = [q["right"] for q in search.QUESTIONS if q["question"] == question][0]
            self.assertEqual(search.keyword(question)[0], right[0])

    def test_the_rule_uses_words_only_with_a_part_number(self):
        for q in search.QUESTIONS:
            expected = search.keyword if q["kind"] == "code" else search.semantic
            self.assertEqual(search.by_rule(q["question"]), expected(q["question"]), q["question"])

    def test_every_question_has_a_right_part_that_exists(self):
        ids = {p["id"] for p in search.PARTS}
        for q in search.QUESTIONS:
            self.assertTrue(q["right"] and set(q["right"]) <= ids, q["question"])

    def test_the_vectors_are_of_these_parts_and_questions(self):
        ids = {p["id"] for p in search.PARTS}
        self.assertEqual((set(search.VECTORS["parts"]), set(search.VECTORS["signs"])), (ids, ids))
        self.assertEqual(set(search.VECTORS["questions"]), {q["question"] for q in search.QUESTIONS})

    def test_the_saved_notebook_has_the_numbers_of_now(self):
        cells = json.loads((HERE / "level-1-decide.ipynb").read_text())["cells"]
        printed = "".join("".join(o.get("text", [])) for c in cells for o in c.get("outputs", []))
        for signs in (False, True):
            counts = search.table(search.measure([q for q in search.QUESTIONS if q["set"] == "test"], signs), 3)["all"]
            self.assertRegex(printed, r"all\s+" + r"\s+".join(map(str, counts.values())))


if __name__ == "__main__":
    unittest.main()
