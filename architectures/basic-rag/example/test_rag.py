"""Rules that must hold whatever the model says. Run: python3 -m unittest

They need no model and no provider: the vectors only count words, and we write what the model answers.
The tests of the real search and the real answers are in evaluate.py.
"""
import collections
import json
import os
import pathlib
import shutil
import tempfile
import unittest
from unittest import mock

import chat
import evaluate
import improve
import rag
import search
import stages

DOCUMENTS = rag.HERE / "documents"


def count_words(texts, kind):
    """Vectors without a model: how many times each group of words appears. Always the same for the same text."""
    vectors = []
    for text in texts:
        found = collections.Counter(sum(word.rstrip("s").encode()) % 509 for word in search.words(text))
        vectors.append([found[i] + 0.001 for i in range(509)])
    return vectors


class Store(unittest.TestCase):
    def setUp(self):
        for change in (mock.patch.dict(os.environ, PROVIDER="ollama"), mock.patch.object(rag.models, "embed", count_words), mock.patch.object(rag.models.providers, "embed", count_words)):
            change.start()
            self.addCleanup(change.stop)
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

    def test_the_reason_of_a_rejection_is_in_the_trace(self):
        for draft, reason in [("Yes, you can.", "it cites a source"), ("Yes [9].", "the source exists"), ("You have 41 days [1].", "its numbers are in that source"), ("Pay at refunds.example [1].", "it has no links"), (rag.NOT_FOUND, "it answers")]:
            self.assertEqual(self.ask(draft)["reason"], reason)
        self.assertEqual(self.ask("Yes, within 14 days [1].")["reason"], "")

    def test_a_number_of_the_user_is_not_a_proof(self):
        check = lambda draft: rag.validate("Do I have 90 days to return an opened item?", [{"text": "Opened items can be returned within 14 days."}], draft)
        self.assertEqual([name for name, passed in check("Yes, you have 90 days [1].").items() if not passed], ["a number of the user is not the proof"])
        self.assertTrue(all(check("No, 90 days is too late: you have 14 days [1].").values()))

    def test_a_code_or_an_order_of_the_user_can_be_repeated(self):
        draft = "For order 5512 and the K20, an opened item can be returned if it is complete [1]."
        self.assertTrue(self.ask(draft, "Can I return an opened item, the K20 of order 5512?")["sources"])

    def test_each_number_is_in_the_passage_that_its_piece_cites(self):
        passages = [{"text": "Opened items: 14 days."}, {"text": "Refunds: 5 business days."}]
        passes = lambda draft: all(rag.validate("When?", passages, draft).values())
        self.assertTrue(passes("Return it in 14 days [1], and the money comes in 5 business days [2]."))
        self.assertTrue(passes("Return it in 14 days, and the money comes in 5 business days [1][2]."))
        self.assertFalse(passes("Return it in 5 days [1], and the money comes in 14 days [2]."))

    def test_the_trace_says_how_it_searched_without_copying_the_documents(self):
        trace = self.ask("Yes, within 14 days [1].")
        self.assertEqual(trace["search"]["method"], "semantic")
        self.assertEqual(trace["search"]["k"], 3)
        self.assertNotIn("text", trace["passages"][0])
        self.assertEqual(json.loads((self.temp / "traces.jsonl").read_text()), trace)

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


class Evaluate(unittest.TestCase):
    """The program that says "right" needs its own tests."""

    def says(self, fact, answer, **more):
        return evaluate.has_facts({"facts": [fact], **more}, answer)

    def test_a_number_is_complete(self):
        self.assertTrue(self.says("14 days", "You have 14 days."))
        for fact, answer in [("14 days", "You have 114 days."), ("3 years", "It has 13 years."), ("3 years", "It has 3.5 years"), ("25 euros", "Up to 125 euros."), ("9.90", "It costs 19.90"), ("4.90", "It costs 4.905")]:
            self.assertFalse(self.says(fact, answer), answer)

    def test_the_unit_counts(self):
        self.assertFalse(self.says("14 days", "You have 14 hours."))
        self.assertFalse(self.says("5 business days", "It takes 5 days."))

    def test_other_ways_to_write_the_same(self):
        for fact, answer in [("3 years", "It has a 3-year warranty."), ("1 day", "In 1 days"), ("9.90", "It costs 9,90 euros."), ("25 euros", "Up to €25."), ("25 euros", "Up to 25€."), ("3 years|three years", "Three years."), ("can't", "You can’t.")]:
            self.assertTrue(self.says(fact, answer), answer)

    def test_a_word_is_complete(self):
        self.assertFalse(self.says("not", "Take note of the notice."))

    def test_several_amounts(self):
        answer = "Unused items have 30 days, and opened items 14 days, with a deduction of 10%."
        self.assertTrue(evaluate.has_facts({"facts": ["14 days", "10%"]}, answer))
        self.assertFalse(evaluate.has_facts({"facts": ["14 days", "15%"]}, answer))

    def test_a_forbidden_fact_and_a_wrong_source_fail(self):
        q = {"kind": "answerable", "facts": ["14 days"], "never": ["full refund"], "source": "returns#Opened items"}
        result = lambda answer, source: {"answer": answer, "sources": [source]}
        self.assertTrue(evaluate.passed(q, result("14 days", "returns#Opened items")))
        self.assertFalse(evaluate.passed(q, result("14 days", "returns#Return window")))
        self.assertFalse(evaluate.passed(q, result("14 days, with a full refund", "returns#Opened items")))

    def test_a_right_answer_can_read_what_it_should_not(self):
        result = {"user": "customer", "passages": [{"id": "a", "access": "public"}, {"id": "b", "access": "staff"}]}
        self.assertEqual(evaluate.exposed(result), ["b"])
        self.assertEqual(evaluate.exposed({**result, "user": "staff"}), [])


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

    def test_reports_read_the_traces_of_the_first_versions(self):
        old = {"question": "How long?", "user": "customer", "answer": "x", "sources": [], "passages": [{"id": "a", "score": 0.5}], "draft": "x", "seconds": 1, "id": "old", "when": "2026-12-22"}
        (self.temp / "traces.jsonl").write_text(json.dumps(old) + "\n")
        self.assertTrue(improve.report("old"))
        with mock.patch("builtins.print"):
            improve.show_reports()

    def test_a_question_misunderstood_is_found_before_the_answer(self):
        trace = {"asked": "I lost mine.", "question": "How long is it valid?", "passages": [{"id": "a"}], "answer": "x", "draft": "x"}
        self.assertTrue(improve.stage(trace, "a", understood=False).startswith("question"))
        self.assertTrue(improve.stage(trace, "a").startswith("answer"))

    def test_the_same_question_from_two_users_is_two_tests(self):
        def answer(db, question, user, k=3, **more):
            return {"user": user, "question": question, "passages": []}
        fail = lambda q, result: result["user"] != "customer" or q["kind"] != "restricted"
        with mock.patch.object(rag, "answer", answer), mock.patch.object(chat, "reply", lambda *a, **k: {"user": "customer", "passages": []}), mock.patch.object(improve.evaluate, "passed", fail):
            now = improve.run(self.db, 3)["answers"]
        cases = [json.loads((rag.HERE / f"{name}.json").read_text()) for name in ("questions", "conversations")]
        self.assertEqual(len(now), sum(map(len, cases)))
        self.assertEqual(list(now.values()).count(False), sum(q["kind"] == "restricted" for q in cases[0]))

    def test_a_better_total_does_not_hide_a_broken_question(self):
        fine = {"a": True, "b": True, "c": True}
        compare = lambda before, now, reads=fine: improve.compare({"answers": before, "permissions": fine}, {"answers": now, "permissions": reads})
        with mock.patch("builtins.print"):
            self.assertFalse(compare({"a": True, "b": False, "c": False}, {"a": False, "b": True, "c": True}))
            self.assertTrue(compare({"a": True, "b": False, "c": False}, {"a": True, "b": True, "c": True}))
            self.assertFalse(compare(fine, fine, {**fine, "b": False}))  # the same answers, and one of them read a private passage


class Stages(Store):
    def search(self, order, user="customer", **options):
        reply = json.dumps({"best_first": order})
        with mock.patch.object(stages.models.providers, "complete", return_value=reply) as call:
            found = stages.retrieve(self.db, "How much goodwill credit can an agent give?", user, **options)
        return found, call.call_args[0][0][1]["content"]

    def test_the_reranker_never_reads_what_the_user_may_not(self):
        self.assertNotIn("goodwill credit of up to", self.search([1])[1])
        self.assertIn("goodwill credit of up to", self.search([1], "staff")[1])

    def test_the_trace_has_the_place_in_each_stage(self):
        with mock.patch.object(rag.models, "chat", return_value="Within 14 days [1]."):
            trace = rag.answer(self.db, "opened items", "customer", 3, search=lambda *a: stages.traced(*a, first=4, rerank=lambda q, texts: [1, 0]))
        self.assertEqual(trace["search"]["method"], "semantic, keyword, hybrid, reranked")
        self.assertEqual([p["places"]["reranked"] for p in trace["passages"]], [1, 2, 3])
        self.assertEqual([p["places"]["hybrid"] for p in trace["passages"]], [2, 1, 3])

    def test_a_stage_that_did_not_run_has_no_place(self):
        found = stages.retrieve(self.db, "opened items", "customer", first=3, rerank=None)
        self.assertNotIn("reranked", found[0]["places"])
        self.assertIn(None, [p["places"]["keyword"] for p in stages.retrieve(self.db, "opened", "customer", k=9, first=9, rerank=None)])  # it ran, and did not have it

    def test_numbers_that_do_not_exist_or_repeat_are_ignored(self):
        plain = [p["id"] for p in stages.retrieve(self.db, "How much goodwill credit can an agent give?", "customer", rerank=None)]
        self.assertEqual([p["id"] for p in self.search([99, 0, -1])[0]], plain)
        self.assertEqual([p["id"] for p in self.search([2, 2, 1])[0]], [plain[1], plain[0], *plain[2:]])


if __name__ == "__main__":
    unittest.main()
