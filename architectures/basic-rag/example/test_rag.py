"""Rules that must hold whatever the model says. Run: python3 -m unittest

They do not ask the model, but they search by meaning, so choose a PROVIDER first.
"""
import json
import pathlib
import shutil
import tempfile
import unittest
from unittest import mock

import chat
import improve
import rag
import search
import stages

DOCUMENTS = rag.HERE / "documents"


class Store(unittest.TestCase):
    def setUp(self):
        self.temp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.temp)
        self.folder = self.temp / "documents"
        shutil.copytree(DOCUMENTS, self.folder)
        self.db = rag.open_index(self.temp / "index.db")
        self.addCleanup(self.db.close)
        rag.ingest(self.db, self.folder)
        here = mock.patch.object(rag, "LOGS", self.temp)  # keep test traces apart
        here.start()
        self.addCleanup(here.stop)

    def names(self):
        return {name for (name,) in self.db.execute("SELECT DISTINCT name FROM passages")}

    def ask(self, draft, question="Can I return an opened item?"):
        with mock.patch.object(rag.models, "chat", return_value=draft):
            return rag.answer(self.db, question, "customer")


class Rules(Store):
    def test_ingesting_twice_changes_nothing(self):
        self.assertEqual(rag.ingest(self.db, self.folder), 0)

    def test_deleted_document_leaves_the_index(self):
        (self.folder / "warranty.md").unlink()
        rag.ingest(self.db, self.folder)
        self.assertNotIn("warranty", self.names())

    def test_changed_document_replaces_its_passages(self):
        path = self.folder / "returns.md"
        path.write_text(path.read_text().replace("within 14 days", "within 21 days"))
        self.assertEqual(rag.ingest(self.db, self.folder), 1)
        top = rag.retrieve(self.db, "Can I return an opened item?", "customer")[0]
        self.assertIn("within 21 days", top["text"])

    def test_customer_never_retrieves_staff_passages(self):
        questions = json.loads((DOCUMENTS.parent / "questions.json").read_text())
        for q in questions:
            for passage in rag.retrieve(self.db, q["question"], "customer", k=50):
                self.assertFalse(passage["id"].startswith("staff-"), passage["id"])

    def test_answer_without_a_citation_is_not_shown(self):
        self.assertEqual(self.ask("Yes, you can.")["answer"], rag.NOT_FOUND)

    def test_answer_with_an_invented_citation_is_not_shown(self):
        self.assertEqual(self.ask("Yes, you can [9].")["answer"], rag.NOT_FOUND)

    def test_answer_with_only_a_citation_is_not_shown(self):
        self.assertEqual(self.ask("[1]")["answer"], rag.NOT_FOUND)

    def test_answer_with_a_link_or_an_image_is_not_shown(self):
        for draft in ["Confirm at https://refunds.example [1].", "Yes [1]. ![x](//collect.example/?d=25)", "See [this](//collect.example) [1].", "Pay at refunds.example/card [1]."]:
            self.assertEqual(self.ask(draft)["answer"], rag.NOT_FOUND)

    def test_answer_with_a_number_that_the_source_does_not_have_is_not_shown(self):
        self.assertEqual(self.ask("You have 41 days to return it [1].")["answer"], rag.NOT_FOUND)
        self.assertEqual(self.ask("You have 14 days to return it [1].")["sources"], ["returns#Opened items"])

    def test_a_wrong_folder_does_not_empty_the_index(self):
        with self.assertRaises(ValueError):
            rag.ingest(self.db, self.temp / "typo")
        self.assertIn("returns", self.names())

    def test_another_embedding_model_indexes_everything_again(self):
        with mock.patch.object(rag.models, "embed_model", return_value="another-model"):
            self.assertEqual(rag.ingest(self.db, self.folder), len(self.names()))

    def test_two_passages_in_one_citation_are_accepted(self):
        self.assertEqual(len(self.ask("Yes, within 14 days [1, 2].")["sources"]), 2)

    def test_text_before_the_first_heading_is_not_lost(self):
        path = self.folder / "returns.md"
        path.write_text(path.read_text().replace("## Return window", "Read this first.\n\n## Return window"))
        self.assertIn("Read this first.", [text for _, text in rag.read_document(path)[1]])

    def test_document_without_access_is_an_error(self):
        path = self.folder / "returns.md"
        path.write_text("# Returns\n\nNo header here.")
        with self.assertRaises(ValueError):
            rag.read_document(path)

    def test_answer_with_a_real_citation_is_shown(self):
        result = self.ask("Yes, within 14 days [1].")
        self.assertEqual(result["sources"], ["returns#Opened items"])


    def test_keyword_search_joins_the_forms_of_a_word_and_finds_codes(self):
        chunks = [{"text": "Error E-17 means wet."}, {"text": "Error E-42 means broken."}, {"text": "Items are returned."}]
        self.assertEqual(search.keyword("What is E-42?", chunks)[0], 1)
        self.assertEqual(search.keyword("return", chunks), [2])
        self.assertEqual(search.keyword("kettle", chunks), [])

    def test_hybrid_search_rewards_being_in_both_lists(self):
        self.assertEqual(search.rrf([[1, 2], [3, 2]])[0], 2)


class Chat(Store):
    HISTORY = [{"question": "Can I return an opened item?", "answer": "Within 14 days of delivery [1]."}]

    def complete(self, text, question="And for 80 euros?"):
        with mock.patch.object(chat.models, "chat", return_value=text):
            return chat.complete(self.HISTORY, question)

    def test_first_question_is_not_changed(self):
        with mock.patch.object(chat.models, "chat", side_effect=AssertionError("no call is needed")):
            self.assertEqual(chat.complete([], "Do you deliver?"), "Do you deliver?")

    def test_completed_question_may_use_only_numbers_of_the_conversation(self):
        self.assertEqual(self.complete("Can I return an item of 80 euros after 14 days?"), "Can I return an item of 80 euros after 14 days?")
        self.assertEqual(self.complete("Can I return an item of 95 euros?"), "And for 80 euros?")

    def test_an_answer_in_place_of_a_question_is_not_used(self):
        for text in ("", "Yes.\nYou can.", "word " * 100):
            self.assertEqual(self.complete(text), "And for 80 euros?")

    def test_report_only_an_answer_of_the_same_user(self):
        trace = self.ask("Yes, within 14 days [1].")["id"]
        self.assertFalse(improve.report(trace, user="staff"))
        self.assertFalse(improve.report("invented", user="customer"))
        self.assertTrue(improve.report(trace, "wrong", user="customer"))
        self.assertEqual([r["trace"] for r in improve.lines("reports.jsonl")], [trace])

    def test_a_question_misunderstood_is_found_before_the_answer(self):
        trace = {"asked": "I lost mine.", "question": "How long is it valid?", "passages": [{"id": "a"}], "answer": "x", "draft": "x"}
        self.assertTrue(improve.stage(trace, "a", understood=False).startswith("question"))
        self.assertTrue(improve.stage(trace, "a").startswith("answer"))

    def test_the_same_question_from_two_users_is_two_tests(self):
        def answer(db, question, user, k=3, **more):
            return {"user": user, "question": question}
        fail = lambda q, result: result["user"] != "customer" or q["kind"] != "restricted"
        with mock.patch.object(rag, "answer", answer), mock.patch.object(chat, "reply", lambda *a, **k: {"user": "customer"}), mock.patch.object(improve.evaluate, "passed", fail):
            now = improve.run(self.db, 3)
        cases = [json.loads((rag.HERE / f"{name}.json").read_text()) for name in ("questions", "conversations")]
        self.assertEqual(len(now), sum(map(len, cases)))
        self.assertEqual(list(now.values()).count(False), sum(q["kind"] == "restricted" for q in cases[0]))

    def test_a_better_total_does_not_hide_a_broken_question(self):
        self.assertFalse(improve.compare({"a": True, "b": False, "c": False}, {"a": False, "b": True, "c": True}))


class Stages(Store):
    def search(self, order, user="customer", **options):
        reply = json.dumps({"best_first": order})
        with mock.patch.object(stages.models.providers, "complete", return_value=reply) as call:
            found = stages.retrieve(self.db, "How much goodwill credit can an agent give?", user, **options)
        return found, call.call_args[0][0][1]["content"]

    def test_the_reranker_never_reads_what_the_user_may_not(self):
        self.assertNotIn("goodwill credit of up to", self.search([1])[1])
        self.assertIn("goodwill credit of up to", self.search([1], "staff")[1])

    def test_numbers_that_do_not_exist_or_repeat_are_ignored(self):
        plain = [p["id"] for p in stages.retrieve(self.db, "How much goodwill credit can an agent give?", "customer", rerank=None)]
        self.assertEqual([p["id"] for p in self.search([99, 0, -1])[0]], plain)
        self.assertEqual([p["id"] for p in self.search([2, 2, 1])[0]], [plain[1], plain[0], *plain[2:]])


if __name__ == "__main__":
    unittest.main()
