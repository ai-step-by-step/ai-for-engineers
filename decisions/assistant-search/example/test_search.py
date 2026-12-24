"""What must hold in the example. No model runs here. Run: python3 -m unittest"""
import json
import unittest

import assistant
import search

ALL = [q for questions in search.SETS.values() for q in questions]


class Search(unittest.TestCase):
    def test_a_code_is_found_in_any_case_and_an_unknown_one_is_not(self):
        self.assertEqual(search.exact("gw-1009 in the logs"), ["gw-1009"])
        self.assertEqual(search.exact("What does AUTH-4099 mean?"), [])

    def test_a_filter_leaves_no_document_of_another_version_or_service(self):
        for q in ALL:
            if q["kind"] == "service":
                for id in search.filtered(q["question"]):
                    self.assertIn(search.BY_ID[id]["service"], q["question"])
                    self.assertTrue(search.BY_ID[id]["version"] is None or search.BY_ID[id]["version"] in q["question"])
        self.assertEqual(search.filtered("payment-service 2.9.0 rejects every card"), [])

    def test_every_question_has_an_answer_that_exists_or_none(self):
        for q in ALL:
            self.assertEqual(q["right"] is None, q["kind"] == "nothing", q["question"])
            self.assertTrue(q["right"] is None or q["right"] in search.BY_ID or q["right"] in assistant.STATUS, q["question"])

    def test_the_vectors_are_of_these_documents_and_questions(self):
        self.assertEqual((set(search.VECTORS["documents"]), set(search.VECTORS["symptoms"])), (set(search.BY_ID),) * 2)
        self.assertEqual(set(search.VECTORS["questions"]), {q["question"] for q in ALL})

    def test_the_saved_notebook_has_the_numbers_of_now(self):
        cells = json.loads((search.HERE / "level-1-decide.ipynb").read_text())["cells"]
        printed = "".join("".join(o.get("text", [])) for c in cells for o in c.get("outputs", []))
        for symptoms in (False, True):
            for kind, counts in search.table(search.measure(search.SETS["test"], symptoms), 3).items():
                self.assertRegex(printed, kind + r"\s+" + r"\s+".join(map(str, counts.values())))
        self.assertIn(str(assistant.total(assistant.evaluate(assistant.AGENT, search.SETS["test"]))), printed)


class Assistant(unittest.TestCase):
    def test_the_state_of_now_comes_only_from_the_tool(self):
        for q in ALL:
            if q["kind"] == "status":
                self.assertEqual([way for way in (*search.WAYS, "limit", "tool", "model") if assistant.answer(q, way, "ask")["end"] == "right"], ["tool"])

    def test_a_question_with_no_answer_is_right_only_if_nothing_is_said(self):
        q = {"question": "What does AUTH-4099 mean?", "kind": "nothing", "right": None}
        self.assertEqual([assistant.answer(q, "exact", nothing)["end"] for nothing in ("ask", "closest", "model")], ["right", "unsupported", "unsupported"])

    def test_a_table_and_a_tool_call_no_model(self):
        self.assertEqual(assistant.answer(search.SETS["test"][0], "exact", "ask")["calls"], 0)
        self.assertEqual(assistant.answer(search.SETS["test"][0], "hybrid", "ask")["calls"], 2)


if __name__ == "__main__":
    unittest.main()
